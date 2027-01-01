# SPDX-License-Identifier: Apache-2.0
"""Controlli del protocollo indipendenti dai dispositivi presenti."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tale.canale import Canale, CanaleInterrotto


class ProveCanale(unittest.TestCase):
    def programma(self, corpo):
        cartella = tempfile.TemporaryDirectory()
        self.addCleanup(cartella.cleanup)
        percorso = Path(cartella.name) / "programma di prova"
        percorso.write_text(f"""#!{sys.executable}
import sys
from struct import unpack
leggi = sys.stdin.buffer.read
def numero():
    return unpack('<I', leggi(4))[0]
{corpo}
""", encoding="utf-8")
        percorso.chmod(0o755)
        return percorso

    def test_scambio_con_scritture_e_letture_concorrenti(self):
        programma = self.programma("""
assert leggi(numero()) == b'istruzioni'
while True:
    for _ in range(numero() // 256):
        sys.stderr.buffer.write(b'nota di servizio\\n' * 1024)
        dati = leggi(4096)
        sys.stdout.buffer.write(dati[:2048])
        sys.stdout.buffer.flush()
""")
        with Canale(programma, b"istruzioni") as canale:
            processo = canale.processo
            for ripetizioni in (0, 64, 1):
                ingresso = (b"a" * 2048 + b"b" * 2048) * ripetizioni
                self.assertEqual(canale.esegui(ingresso), b"a" * (2048 * ripetizioni))
        self.assertIsNotNone(processo.poll())
        with self.assertRaisesRegex(ValueError, "chiuso"):
            canale.esegui(b"")

    def test_atomi_e_riduzioni_dopo_un_trasferimento_spezzato(self):
        programma = self.programma("""
for _ in range(3):
    assert numero() == 1
    riga = leggi(40)
    sys.stdout.buffer.write(riga + riga[:24])
    sys.stdout.buffer.flush()
""")
        # La prima domanda si interrompe durante la scrittura, la
        # seconda dopo il primo campo della risposta. La terza è intera.
        scrivi, leggi = os.write, os.read
        with Canale(programma, ingressi=5, uscite=8) as canale:
            def verifica(inizio):
                riga = bytes(range(inizio, inizio + 40))
                self.assertEqual(canale.esegui(riga), riga + riga[:24])

            with patch("tale.canale.os.write", lambda fd, dati: scrivi(fd, dati[:11])):
                verifica(0)
            with patch("tale.canale.os.read", lambda fd, n: leggi(fd, min(n, 8))):
                verifica(1)
            with patch("tale.canale.selectors.DefaultSelector",
                       side_effect=AssertionError("Selettore superfluo")):
                verifica(2)

    def test_scrittura_interrotta_chiude_il_canale_con_una_diagnosi_italiana(self):
        with Canale(self.programma("leggi(4)")) as canale:
            with patch("tale.canale.os.write", side_effect=BrokenPipeError("Broken pipe")):
                with self.assertRaisesRegex(CanaleInterrotto, "ha chiuso il canale durante l’invio"):
                    canale.esegui(bytes(16))
            self.assertIsNone(canale.processo)

    def test_diagnosi_anche_dopo_una_risposta_parziale(self):
        programma = self.programma("""
assert numero() == 1
leggi(16)
sys.stdout.buffer.write(b'abc')
print('errore del dispositivo', file=sys.stderr)
sys.exit(65)
""")
        with Canale(programma) as canale:
            with self.assertRaisesRegex(ValueError, "errore del dispositivo"):
                canale.esegui(bytes(16))
            self.assertIsNone(canale.processo)

    def test_dimensione_prima_dell_invio(self):
        programma = self.programma("""
assert numero() == 1
sys.stdout.buffer.write(leggi(16)[:8])
""")
        with Canale(programma) as canale:
            for lunghezza in (1, 15, 17, 16 * (2**20 + 1)):
                with self.assertRaisesRegex(ValueError, "coppie complete"):
                    canale.esegui(bytes(lunghezza))
            self.assertEqual(canale.esegui(b"0123456789abcdef"), b"01234567")

    def test_conteggio_spezzato_vuoto_e_ripresa(self):
        programma = self.programma("""
import time
for risposta in (b'', b'abcd', b'ok'):
    leggi(numero())
    invio = len(risposta).to_bytes(4, 'little') + risposta
    sys.stdout.buffer.write(invio[:2])
    sys.stdout.buffer.flush()
    time.sleep(0.01)
    sys.stdout.buffer.write(invio[2:])
    sys.stdout.buffer.flush()
""")
        with Canale(programma) as canale:
            for atteso in (b"", b"abcd", b"ok"):
                self.assertEqual(canale.richiesta(b"abc", 4, variabile=True), atteso)

    def test_conteggio_fuori_misura_interrompe_il_canale(self):
        programma = self.programma("""
leggi(numero())
sys.stdout.buffer.write(bytes([255]) * 4)
""")
        with Canale(programma) as canale:
            with self.assertRaisesRegex(ValueError, "oltre la dimensione"):
                canale.richiesta(b"abc", 16, variabile=True)
            self.assertIsNone(canale.processo)

    def test_scadenza_anche_con_diagnosi_continue(self):
        programma = self.programma("""
while True:
    sys.stderr.buffer.write(b'.' * 4096)
""")
        with patch("tale.canale._ATTESA", 0.1), Canale(programma) as canale:
            processo = canale.processo
            with self.assertRaisesRegex(ValueError, "attesa"):
                canale.esegui(bytes(16))
            self.assertIsNotNone(processo.poll())
            self.assertLessEqual(len(canale.diagnosi), 4096)

    def test_eseguibile_assente(self):
        with self.assertRaisesRegex(ValueError, "aprire"):
            with Canale("/percorso/inesistente/programma"):
                self.fail("Apertura inattesa.")

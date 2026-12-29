# SPDX-License-Identifier: Apache-2.0
"""Eseguibili persistenti arm64 con ingresso e uscita binari."""

import platform
import select
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from struct import pack
from unittest.mock import patch

from tale import lotto_nativo
from tale.dimostra import dimostra
from tale.modello import leggi


MASSIMO = Path("esempi/massimo.tale").read_text(encoding="utf-8")
QUADRATO = Path("esempi/quadrato.tale").read_text(encoding="utf-8")


class RiscontroLotto(unittest.TestCase):
    def test_il_riscontro_legge_l_immagine_composta(self):
        originale = lotto_nativo._macho

        def altera(codice):
            dati = originale(codice)
            # Inverti la condizione della scelta dopo aver composto il file.
            posizione = dati.index(bytes.fromhex("60c2959a"), lotto_nativo._PAGINA)
            return dati[:posizione + 1] + b"\xd2" + dati[posizione + 2:]

        with patch.object(lotto_nativo, "_macho", altera):
            with self.assertRaisesRegex(ValueError, "incoerente"):
                lotto_nativo.immagine_lotto(leggi(MASSIMO))


@unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64", "macOS arm64")
class LottoNativo(unittest.TestCase):
    def programma(self, fonte):
        programma = leggi(fonte)
        dimostra(programma)
        cartella = tempfile.TemporaryDirectory()
        self.addCleanup(cartella.cleanup)
        percorso = Path(cartella.name) / "lotto"
        percorso.write_bytes(lotto_nativo.immagine_lotto(programma))
        percorso.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", percorso], check=True)
        subprocess.run(["codesign", "--verify", "--strict", percorso], check=True)
        return percorso

    def test_piu_richieste_e_blocco_incompleto(self):
        programma = self.programma(MASSIMO)
        coppie = [(-2**63, 2**63 - 1), (-5, -12), (13, 13)] * 683
        dati = b"".join(pack("<qq", *coppia) for coppia in coppie)
        atteso = b"".join(pack("<q", max(coppia)) for coppia in coppie)
        # Richiesta vuota, 2049 coppie e un’ultima richiesta senza riavvio.
        ingresso = pack("<II", 0, len(coppie)) + dati + pack("<Iqq", 1, 45, 99)
        esito = subprocess.run([programma], input=ingresso, capture_output=True,
                               timeout=10, check=True)
        self.assertEqual(esito.stdout, atteso + pack("<q", 99))
        self.assertEqual(esito.stderr, b"")

    def test_errori_di_protocollo_e_requisito(self):
        programma = self.programma(QUADRATO)
        for dati in (b"\x01", pack("<I", 1), pack("<Iq", 1, 3), pack("<Iqq", 1, 3, 5),
                     pack("<Iqq", 1, -1, 0), pack("<Iqq", 1, 3037000500, 0)):
            with self.subTest(dati=dati):
                esito = subprocess.run([programma], input=dati, capture_output=True, timeout=5)
                self.assertEqual((esito.returncode, esito.stdout), (65, b""))

    def test_scrittura_frammentata_e_chiamata_privata(self):
        programma = self.programma("""
funzione calcolo(n: Intero) restituisce Intero
    garantisce { risultato == n }
{ n }

pubblica funzione copia(x: Intero) restituisce Intero
    garantisce { risultato == x }
{ calcolo(x) }
""")
        with subprocess.Popen([programma], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as processo:
            try:
                for dato in (-2**63, 0, 2**63 - 1):
                    for byte in pack("<Iqq", 1, dato, 0):
                        processo.stdin.write(bytes([byte]))
                        processo.stdin.flush()
                    self.assertTrue(select.select([processo.stdout], [], [], 5)[0])
                    self.assertEqual(processo.stdout.read(8), pack("<q", dato))
                processo.stdin.close()
                self.assertEqual(processo.wait(timeout=5), 0)
            finally:
                if processo.poll() is None:
                    processo.kill()

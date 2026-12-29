# SPDX-License-Identifier: Apache-2.0
"""Una frase alla volta dal comando pubblico, con lo stato della sessione."""

import io
import os
import selectors
import subprocess
import tempfile
import time
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tale.sessione import Sessione as Ambiente, interagisci


TALEC = Path(__file__).resolve().parents[1] / "talec"


class Sessione(unittest.TestCase):
    @unittest.skipUnless(hasattr(os, "openpty"), "serve uno pseudoterminale")
    def test_completamento_e_cronologia_sul_terminale(self):
        terminale, ingresso = os.openpty()
        self.addCleanup(os.close, terminale)
        self.addCleanup(os.close, ingresso)
        with tempfile.TemporaryDirectory() as cartella, selectors.DefaultSelector() as attesa:
            attesa.register(terminale, selectors.EVENT_READ)

            def risposta(fine=b"tale> "):
                limite = time.monotonic() + 10
                dati = bytearray()
                while not dati.endswith(fine):
                    self.assertTrue(attesa.select(timeout=limite - time.monotonic()), dati)
                    parte = os.read(terminale, 4096)
                    self.assertTrue(parte, dati)
                    dati.extend(parte)
                return dati.splitlines()

            with subprocess.Popen([TALEC], cwd=cartella, stdin=ingresso, stdout=ingresso,
                                  stderr=ingresso, env={**os.environ, "TERM": "xterm"}) as processo:
                try:
                    risposta()
                    for tasti, atteso in [
                        (b"sia lunghezzaLato = 6", b"6"),
                        (b"lunghezzaL\t * 7", b"42"),
                        (b"\x1b[A + 5", b"47"),
                        (b"\x1b[A\x1b[A\x1b[B + 3", b"50"),
                        (b"7*lunghezzaL\t", b"42"),
                    ]:
                        os.write(terminale, tasti + b"\n")
                        self.assertIn(atteso, risposta())
                    os.write(terminale, b":esci\n")
                    # Su macOS libedit attende che il terminale abbia letto l'eco.
                    risposta(b"\n")
                    self.assertEqual(processo.wait(timeout=10), 0)
                finally:
                    if processo.poll() is None:
                        processo.kill()

    def test_nomi_disponibili_e_azzeramento(self):
        ambiente = Ambiente()
        ambiente.esegui("sia metà = 7")
        ambiente.esegui("costante soglia: Intero = 10")
        ambiente.esegui("""funzione copia(x: Intero) restituisce Intero
            garantisce { risultato == x } { x }""")
        self.assertEqual(ambiente.completamenti("met"), ["metà"])
        self.assertEqual(ambiente.completamenti("2*sog"), ["2*soglia"])
        self.assertEqual(ambiente.completamenti("cop"), ["copia"])
        self.assertEqual(ambiente.completamenti(":ai"), [":aiuto"])
        self.assertEqual(ambiente.completamenti("gar"), ["garantisce"])
        ambiente.azzera()
        for prefisso in ("met", "sog", "cop"):
            self.assertEqual(ambiente.completamenti(prefisso), [])

    def test_inviti_sul_terminale(self):
        ingresso = io.StringIO("(1 +\n2)\n:esci\n")
        uscita = io.StringIO()
        with patch("sys.stdin", ingresso), patch.object(ingresso, "isatty", return_value=True), redirect_stdout(uscita):
            self.assertEqual(interagisci(), 0)
        self.assertIn("tale> ... 3\ntale> ", uscita.getvalue())

    def test_risponde_prima_di_fine_ingresso(self):
        with subprocess.Popen([TALEC], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, encoding="utf-8") as processo:
            processo.stdin.write("6 * 7\n")
            processo.stdin.flush()
            with selectors.DefaultSelector() as attesa:
                attesa.register(processo.stdout, selectors.EVENT_READ)
                pronta = attesa.select(timeout=10)
            processo.stdin.close()
            self.assertTrue(pronta, "serve un risultato prima di chiudere l'ingresso")
            self.assertEqual(processo.stdout.readline(), "42\n")
            self.assertEqual(processo.wait(timeout=10), 0, processo.stderr.read())

    def esegui(self, testo, uscita, errori=False):
        with tempfile.TemporaryDirectory() as cartella:
            esito = subprocess.run([TALEC], cwd=cartella, input=testo, capture_output=True,
                                   encoding="utf-8", timeout=30)
            self.assertEqual(esito.returncode, 0, esito.stderr)
            self.assertEqual(esito.stdout, uscita, esito.stderr)
            self.assertNotIn("Traceback", esito.stderr)
            self.assertEqual(bool(esito.stderr), errori, esito.stderr)
            self.assertFalse(list(Path(cartella).iterdir()))
            return esito.stderr

    def test_espressioni_e_legami_fino_a_fine_ingresso(self):
        self.esegui("""
// Una riga di commento
2 + 3 * 4
sia indice = 5 + 1 // Il limite è incluso.
sia almeno_sei = indice >= 6
non almeno_sei
se almeno_sei { indice * 2 } altrimenti { 0 }
""", "14\n6\nvero\nfalso\n12\n")

    def test_errore_preserva_i_valori_e_non_occupa_il_nome(self):
        diagnosi = self.esegui("""
sia lato = 3
sia lato = 4
sia area = 9223372036854775807 + 1
sia area = lato * lato
vero + 1
area + 1
""", "3\n9\n10\n", errori=True)
        self.assertIn("lato", diagnosi)
        self.assertIn("64", diagnosi)

    def test_funzione_su_piu_righe_e_precondizione(self):
        diagnosi = self.esegui("""
funzione doppio(x: Intero) restituisce Intero
    richiede { x >= 0 e x <= 10 }
    garantisce { risultato == 2 * x }
{
    x + x
}
doppio(-1)
doppio(7)
""", "14\n", errori=True)
        self.assertIn("doppio", diagnosi)

    def test_contratto_falso_non_registra_la_funzione(self):
        diagnosi = self.esegui("""
funzione copia(x: Intero) restituisce Intero garantisce { risultato == x } { 0 }
funzione copia(x: Intero) restituisce Intero garantisce { risultato == x } { x }
copia(9)
""", "9\n", errori=True)
        self.assertIn("Controesempio", diagnosi)

    def test_parametro_locale_e_costante_di_sessione(self):
        self.esegui("""costante soglia: Intero = 4
sia x = 10
pubblica funzione copia(x: Intero) restituisce Intero
    garantisce { risultato == x }
{ x }
copia(soglia)
x
""", "10\n4\n10\n")

    def test_errore_di_sintassi_e_continuazione(self):
        self.esegui("3 + // {\n(2 +\n 3) * 4\n", "20\n", errori=True)

    def test_azzera_ed_esci(self):
        diagnosi = self.esegui("sia dato = 3\n:azzera\ndato\nsia dato = 4\n:esci\n5\n",
                               "3\n4\n", errori=True)
        self.assertIn("dato", diagnosi)

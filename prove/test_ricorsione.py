# SPDX-License-Identifier: Apache-2.0
"""Induzione sul contratto, discesa su ogni ramo e profondità della pila."""

from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import unittest

from tale.dimostra import ErroreProva, dimostra
from tale.modello import Errore, leggi


RADICE = Path(__file__).resolve().parents[1]
ESEMPIO = RADICE / "esempi/trasferisci.tale"
FONTE = ESEMPIO.read_text(encoding="utf-8")
PASSO = "trasferisci(origine - 1, destinazione + 1)"


class Ricorsione(unittest.TestCase):
    def test_obblighi_di_induzione(self):
        formule = dimostra(leggi(FONTE))
        discesa = formule.index("Misura ricorsiva non decrescente")
        self.assertLess(formule.index("Precondizione di trasferisci"), discesa)
        self.assertLess(discesa, formule.index("Garanzia violata"))
        esiti = subprocess.check_output(["z3", "-in", "-smt2"], input=formule,
                                         text=True, timeout=10)
        self.assertEqual(esiti.splitlines(), ["unsat"] * formule.count("(check-sat)"))

    def test_ipotesi_induttiva_solo_dopo_la_discesa(self):
        # Un contratto impossibile non può rendere vacua la prova sulla chiamata.
        ciclica = FONTE.replace(PASSO, "trasferisci(origine, destinazione)")
        falsa = ciclica.replace("risultato == origine + destinazione", "risultato != risultato")
        for fonte in (ciclica, falsa):
            with self.subTest(fonte=fonte), self.assertRaisesRegex(ErroreProva, "non decrescente"):
                dimostra(leggi(fonte))

    def test_limiti_dominio_e_garanzie(self):
        for prima, dopo, causa in [
            ("diminuisce { origine }", "diminuisce { origine - 1 }", "negativa.*origine = 0"),
            ("origine - 1", "origine - 2", "Precondizione.*origine = 1"),
            ("destinazione + 1", "destinazione", "Garanzia violata"),
            ("destinazione + 1", "destinazione + 2", "Superamento dei 64 bit"),
        ]:
            with self.subTest(dopo=dopo), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(leggi(FONTE.replace(prima, dopo)))

    def test_una_misura_intera_sui_parametri_e_una_chiamata_in_coda(self):
        for prima, dopo, causa in [
            ("diminuisce { origine }", "", "ciclica"),
            ("diminuisce { origine }", "diminuisce { origine > 0 }", "misura intera"),
            ("diminuisce { origine }", "diminuisce { risultato }", "risultato"),
            ("diminuisce { origine }", f"diminuisce {{ {PASSO} }}", "solo nel corpo"),
            (PASSO, "origine", "richiede una chiamata ricorsiva"),
            (PASSO, "1 - trasferisci(origine - 1, trasferisci(origine - 1, destinazione))", "solo una chiamata"),
            (PASSO, f"trasferisci({PASSO}, destinazione)", "solo una chiamata"),
            (PASSO, "trasferisci(origine)", "due argomenti"),
        ]:
            with self.subTest(dopo=dopo), self.assertRaisesRegex(Errore, causa):
                leggi(FONTE.replace(prima, dopo))

    def test_ricorsione_privata_e_due_rami(self):
        testo = """
pubblica funzione avvia(x: Intero) restituisce Intero
    garantisce { risultato == 0 }
{ azzera(x) }

funzione azzera(n: Intero) restituisce Intero
    diminuisce { se n >= 0 { n } altrimenti { -n } }
    garantisce { risultato == 0 }
{
    se n > 0 { azzera(n - 1) }
    altrimenti { se n == 0 { 0 } altrimenti { azzera(n + 1) } }
}
"""
        # La misura matematica vale 2^63 per il minimo Intero.
        formule = dimostra(leggi(testo))
        self.assertEqual(formule.count("Misura ricorsiva non decrescente"), 2)
        with self.assertRaisesRegex(ErroreProva, "non decrescente"):
            dimostra(leggi(testo.replace("azzera(n + 1)", "azzera(n)")))

    def test_comando_rifiuta_la_misura_costante(self):
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "prova.tale"
            for passo, codice in ((PASSO, 0), ("trasferisci(origine, destinazione)", 1)):
                fonte.write_text(FONTE.replace(PASSO, passo), encoding="utf-8")
                esito = subprocess.run([RADICE / "talec", fonte, "--verifica"],
                                       capture_output=True, text=True, timeout=10)
                self.assertEqual(esito.returncode, codice, esito.stderr)
                if codice:
                    self.assertIn("non decrescente", esito.stderr)
                    self.assertIn("Controesempio", esito.stderr)

    @unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64", "macOS arm64")
    def test_un_milione_di_passi_in_lotto(self):
        esito = subprocess.run([RADICE / "talec", ESEMPIO, "--compila", "--lotto", "-"],
                               input="0 42\n1000000 3\n2 -2\n",
                               capture_output=True, text=True, timeout=30)
        self.assertEqual(esito.returncode, 0, esito.stderr)
        self.assertEqual(esito.stdout, "42\n1000003\n0\n")

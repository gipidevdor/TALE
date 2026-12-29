# SPDX-License-Identifier: Apache-2.0
"""Predicati privati, dalla firma al confronto nativo."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tale.dimostra import ErroreProva, dimostra
from tale.modello import Errore, leggi


INGRESSO = """pubblica funzione cancello(x: Intero) restituisce Intero
    garantisce { risultato == se x > 0 { 1 } altrimenti { 0 } }
{
    se attivo(x) { 1 } altrimenti { 0 }
}
"""
PRIVATA = """funzione attivo(x: Intero) restituisce Logico
    garantisce { risultato == (x > 0) }
    dimostra { non risultato o x > 0 }
{ x > 0 }
"""


class Logico(unittest.TestCase):
    def test_risultato_logico_nel_contratto(self):
        programma = leggi(INGRESSO + PRIVATA)
        self.assertEqual(programma.funzioni[0].ritorno, "Logico")
        formule = dimostra(programma)
        self.assertRegex(formule, r"declare-const esito\d+ Bool")
        self.assertNotRegex(formule, r"entro64 esito\d+")
        dimostra(leggi(INGRESSO + PRIVATA.replace("{ x > 0 }", "{ se x > 0 { vero } altrimenti { falso } }")))

    def test_una_garanzia_debole_non_rivela_il_corpo(self):
        debole = PRIVATA.replace("risultato == (x > 0)", "risultato o non risultato")
        with self.assertRaisesRegex(ErroreProva, "Garanzia violata"):
            dimostra(leggi(INGRESSO + debole))
        with self.assertRaisesRegex(ErroreProva, "x = 0"):
            dimostra(leggi(INGRESSO + PRIVATA.replace("{ x > 0 }", "{ x >= 0 }")))

    def test_rifiuta_conversioni_implicite(self):
        for testo, errore in [
            (PRIVATA.replace("{ x > 0 }", "{ 1 }"), "valore logico"),
            (PRIVATA.replace("risultato == (x > 0)", "risultato == 1"), "intero"),
            (PRIVATA.replace("x: Intero", "x: Logico"), "Intero"),
            (INGRESSO.replace("se attivo(x) { 1 } altrimenti { 0 }", "attivo(x)") + PRIVATA, "intero"),
            (INGRESSO.replace("attivo(x)", "attivo(x) + 1 > 0") + PRIVATA, "intero"),
            (INGRESSO.replace("attivo(x)", "attivo(attivo(x))") + PRIVATA, "argomento"),
            ("pubblica " + PRIVATA, "privata"),
            ("""pubblica funzione avvisi(dati: Sequenza di Intero) restituisce Sequenza di Intero
             { per ogni (dato) in (dati) calcola attivo(dato) }
             """ + PRIVATA, "Intero"),
        ]:
            with self.subTest(testo=testo), self.assertRaisesRegex(Errore, errore):
                leggi(testo if "pubblica" in testo else INGRESSO + testo)

    @unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64",
                         "richiede macOS su Apple Silicon")
    def test_chiamata_nativa_e_circuito_breve(self):
        programma = INGRESSO.replace("se attivo(x)", "se x != 0 e non spento(x)") + PRIVATA.replace(
            "garantisce { risultato == (x > 0) }", """richiede { x != 0 }
    garantisce { risultato == (x > 0) }""") + """
funzione spento(dato: Intero) restituisce Logico
    richiede { dato != 0 }
    garantisce { risultato != (dato > 0) }
{ non attivo(dato) }"""
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "cancello.tale"
            fonte.write_text(programma, encoding="utf-8")
            uscita = fonte.with_suffix("")
            esito = subprocess.run(["./talec", fonte, "-o", uscita], capture_output=True, text=True)
            self.assertEqual(esito.returncode, 0, esito.stderr)
            for x in (-(1 << 63), -1, 0, 1, (1 << 63) - 1):
                esito = subprocess.run([uscita, str(x)], capture_output=True, text=True, timeout=5)
                self.assertEqual(esito.returncode, 0, esito.stderr)
                self.assertEqual(esito.stdout, "1\n" if x > 0 else "0\n")

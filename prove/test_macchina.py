# SPDX-License-Identifier: Apache-2.0
"""La prova sui bit deve poter smentire anche una scelta formalmente valida."""

import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

from tale import macchina, nativo
from tale.dimostra import ErroreProva
from tale.modello import leggi


MASSIMO = Path("esempi/massimo.tale")


class Macchina(unittest.TestCase):
    def test_piano_ripetibile(self):
        piano = subprocess.check_output(["./talec", MASSIMO, "--piano"], text=True)
        self.assertIn("eb15027f 9a95c260", piano)
        self.assertIn("bvsgt", piano)
        self.assertEqual(subprocess.check_output(["z3", "-in", "-smt2"],
                                                  input=piano, text=True).strip(), "unsat")

    def test_inversione_della_scelta(self):
        programma = leggi(MASSIMO.read_text())
        # Si verifica la semantica anche isolando il modello dal riscontro.
        coppia = (0, programma.corpo, 0xEB15027F, 0x9A95D260)
        with self.assertRaisesRegex(ErroreProva, "diverso"):
            macchina.verifica(programma.parametri, [coppia], 2)

    def test_risposta_inconclusa_prima_della_firma(self):
        with patch.object(macchina, "_risolvi", return_value="unknown"):
            with self.assertRaisesRegex(ErroreProva, "inconclusa"):
                nativo.immagine(leggi(MASSIMO.read_text()))

    def test_requisito_e_corpo(self):
        programma = leggi("""pubblica funzione minore(a: Intero, b: Intero) restituisce Intero
    richiede { a != b }
    garantisce { risultato <= a }
{
    se a < b { a } altrimenti { b }
}
""")
        _, _, piano = nativo._prepara(programma)
        self.assertIn("CMP CSET", piano)
        self.assertIn("CMP CSEL", piano)
        self.assertEqual(piano.count("(check-sat)"), 1)

    def test_corpo_senza_scelte(self):
        _, _, piano = nativo._prepara(leggi(Path("esempi/quadrato.tale").read_text()))
        self.assertIn("Nessuna coppia", piano)
        self.assertNotIn("(check-sat)", piano)

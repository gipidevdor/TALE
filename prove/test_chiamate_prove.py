# SPDX-License-Identifier: Apache-2.0
"""Prove modulari dei contratti fra funzioni."""

import subprocess
import unittest

from tale.dimostra import ErroreProva, dimostra
from tale.modello import leggi


RIDUCI = """funzione riduci(x: Intero) restituisce Intero
    richiede { x > 0 }
    garantisce { risultato == x - 1 }
{ x - 1 }
"""
SCENDI = """pubblica funzione scendi(x: Intero) restituisce Intero
    garantisce { risultato >= 0 }
{ se x > 0 { riduci(x) } altrimenti { 0 } }
"""


class ProveChiamate(unittest.TestCase):
    def test_cammino_e_formule_autonome(self):
        programma = leggi(SCENDI + RIDUCI)
        formule = dimostra(programma)
        self.assertEqual(formule, dimostra(programma))
        esito = subprocess.run(["z3", "-in", "-smt2"], input=formule, text=True,
                               capture_output=True, check=True, timeout=15)
        self.assertEqual(esito.stdout.splitlines(), ["unsat"] * 9)
        errato = SCENDI.replace("x > 0", "x >= 0")
        with self.assertRaisesRegex(ErroreProva, "Precondizione di riduci.*x = 0"):
            dimostra(leggi(errato + RIDUCI))

    def test_il_corpo_e_i_lemmi_restano_privati(self):
        debole = """funzione copia(x: Intero) restituisce Intero
    garantisce { risultato >= x }
    dimostra { risultato == x }
{ x }
pubblica funzione leggiDato(x: Intero) restituisce Intero
    garantisce { risultato == x }
{ copia(x) }
"""
        with self.assertRaisesRegex(ErroreProva, "Garanzia violata"):
            dimostra(leggi(debole))
        forte = debole.replace("risultato >= x", "risultato == x")
        dimostra(leggi(forte))
        falso = forte.replace("dimostra { risultato == x }", "dimostra { risultato != x }")
        with self.assertRaisesRegex(ErroreProva, "Passo di prova falso"):
            dimostra(leggi(falso))

    def test_ordine_degli_argomenti_e_chiamate_annidate(self):
        testo = """pubblica funzione scegli(x: Intero, y: Intero) restituisce Intero
    richiede { x > 0 }
    garantisce { risultato == x - 1 }
{ ultimo(y, riduci(x)) }

funzione ultimo(x: Intero, y: Intero) restituisce Intero
    garantisce { risultato == y }
{ y }
""" + RIDUCI
        dimostra(leggi(testo))
        with self.assertRaisesRegex(ErroreProva, "Garanzia violata"):
            dimostra(leggi(testo.replace("ultimo(y, riduci(x))", "ultimo(riduci(x), y)")))

    def test_superamento_negli_argomenti(self):
        errato = SCENDI.replace("riduci(x)", "riduci(x + 1)")
        with self.assertRaisesRegex(ErroreProva, "Superamento.*x = 9223372036854775807"):
            dimostra(leggi(RIDUCI + errato))

    def test_due_chiamate_hanno_risultati_distinti(self):
        testo = """pubblica funzione confronta(x: Intero) restituisce Intero
    richiede { x == 2 }
    garantisce { risultato == 0 }
{ riduci(x) - riduci(1) }
"""
        with self.assertRaisesRegex(ErroreProva, "Garanzia violata.*x = 2"):
            dimostra(leggi(testo + RIDUCI))
        dimostra(leggi(testo.replace("risultato == 0", "risultato == 1") + RIDUCI))

    def test_privata_con_dominio_vuoto(self):
        vuoto = RIDUCI.replace("x > 0", "x != x")
        with self.assertRaisesRegex(ErroreProva, "Nessun valore"):
            dimostra(leggi(vuoto + SCENDI))

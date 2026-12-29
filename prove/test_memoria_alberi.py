# SPDX-License-Identifier: Apache-2.0
"""Celle vive della riduzione, dalla foglia sola alla massima riserva."""

import unittest
from unittest.mock import patch

from tale import memoria_alberi
from tale.alberi import MASSIMO_NODI
from tale.dimostra import ErroreProva, _risolvi


class MemoriaAlberi(unittest.TestCase):
    def test_piano_ripetibile_e_stati_raggiungibili(self):
        modello = memoria_alberi.verifica_memoria(48)
        self.assertEqual(_risolvi(modello).splitlines(), ["unsat", "unsat"])
        ipotesi = memoria_alberi._ALBERI.split("(assert (not (and")[0]
        # La negazione della tesi deve fallire anche se le ipotesi ammettono
        # sia la foglia unica sia due figli all'estremo della riserva.
        for n, stato in ((0, "fine"), (MASSIMO_NODI, "(and nodo (= x25 x28))"),
                         (MASSIMO_NODI, "(and foglia (= celle 0))")):
            with self.subTest(n=n, stato=stato):
                domanda = f"(assert (and (= n {n}) {stato}))\n(check-sat)"
                self.assertEqual(_risolvi(ipotesi + domanda), "sat")

    def test_modello_di_riduzione_alterato(self):
        for prima, dopo in (
            ("(< x25 x28)", "(<= x25 x28)"),
            ("(>= (- x25 x27) 32)", "(>= (- x25 x27) 16)"),
            ("(store scritta i 1)", "(store scritta i 0)"),
            ("(store misure i m)", "(store misure i 0)"),
            ("(store somme (+ i 1) s)", "(store somme i s)"),
            ("(+ sinistra destra 1)", "(+ sinistra destra 2)"),
            ("(* 2 resto)", "resto"),
            ("(* (+ n 1) 16)", "(* n 16)"),
        ):
            alterato = memoria_alberi._ALBERI.replace(prima, dopo)
            self.assertNotEqual(alterato, memoria_alberi._ALBERI)
            with self.subTest(prima=prima), patch.object(memoria_alberi, "_ALBERI", alterato):
                with self.assertRaisesRegex(ErroreProva, "superare"):
                    memoria_alberi.verifica_memoria(32)

    def test_pila_errata_e_risposta_inconclusa(self):
        for temporanei in (-16, 8, 24, 2**64):
            with self.subTest(byte=temporanei), self.assertRaisesRegex(ErroreProva, "allineate"):
                memoria_alberi.verifica_memoria(temporanei)
        with patch.object(memoria_alberi, "_risolvi", return_value="unknown"):
            with self.assertRaisesRegex(ErroreProva, "inconclusa"):
                memoria_alberi.verifica_memoria(16)

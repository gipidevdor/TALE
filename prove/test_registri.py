# SPDX-License-Identifier: Apache-2.0
"""Controlli del modello della convenzione privata AArch64."""

import unittest
from unittest.mock import patch

from tale import registri
from tale.dimostra import ErroreProva, _risolvi


class Registri(unittest.TestCase):
    def test_piano_autonomo(self):
        testo = registri.verifica_chiamate()
        self.assertIn("(set-logic QF_BV)", testo)
        self.assertEqual(_risolvi(testo), "unsat")
        # Ogni sequenza deve ammettere stati iniziali concreti.
        ipotesi = testo.split("(assert (not (and")[0]
        for scelta in ("(not due)", "(and due (not diretta))", "diretta"):
            self.assertEqual(_risolvi(ipotesi + f"(assert {scelta})\n(check-sat)\n"), "sat")

    def test_ripristino_scambiato(self):
        corrotto = registri._MODELLO.replace("(bassa (leggi sp_corpo))", "(alta (leggi sp_corpo))")
        self.assertNotEqual(corrotto, registri._MODELLO)
        with patch.object(registri, "_MODELLO", corrotto):
            with self.assertRaisesRegex(ErroreProva, "chiamata privata"):
                registri.verifica_chiamate()
        esempio = _risolvi(corrotto + "(get-value (x19 x19_finale))\n")
        self.assertTrue(esempio.startswith("sat\n"), esempio)
        self.assertIn("x19_finale", esempio)

    def test_corruzione_della_pila_e_del_ritorno(self):
        for originale, errato in [
            ("(piu16 sp_dati)", "sp_dati"),
            ("(piu16 sp_corpo)", "(piu16 sp_cornice)"),
            ("(concat collegamento x29)", "(concat x30 x29)"),
            ("(ite due espressione2 libero)", "(ite due espressione1 libero)"),
            ("(ite secondo_da19 x19 x21))", "(ite secondo_da19 x21 x19))"),
            ("deposito () Bool (and due (not diretta))", "deposito () Bool due"),
        ]:
            with self.subTest(originale=originale):
                corrotto = registri._MODELLO.replace(originale, errato)
                with patch.object(registri, "_MODELLO", corrotto):
                    with self.assertRaises(ErroreProva):
                        registri.verifica_chiamate()

    def test_solo_unsat_consente_di_proseguire(self):
        for risposta in ("unknown", "", "unsat\nsat"):
            with self.subTest(risposta=risposta):
                with patch.object(registri, "_risolvi", return_value=risposta):
                    with self.assertRaisesRegex(ErroreProva, "inconclusa"):
                        registri.verifica_chiamate()

# SPDX-License-Identifier: Apache-2.0
"""Propriindice verificabili anche su macchine diverse dalla destinazione."""

from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

from tale.dimostra import dimostra, ErroreProva, _risolvi
from tale.modello import leggi, Errore


ESEMPI = Path(__file__).resolve().parents[1] / "esempi"


class Dimostrazioni(unittest.TestCase):
    def test_verifica_in_un_solo_invio_dopo_il_testimone(self):
        programma = leggi((ESEMPI / "quadrato.tale").read_text(encoding="utf-8"))
        with patch("tale.dimostra._risolvi", wraps=_risolvi) as risolvi:
            formule = dimostra(programma)
        self.assertEqual(risolvi.call_count, 3)
        self.assertEqual(risolvi.call_args.args[0], formule)
        risposte = ["unsat"] * formule.count("(check-sat)")
        for variante in (risposte[:-1], risposte + ["unsat"], ["unknown"] + risposte[1:],
                         ["sat"] + risposte[1:]):
            with self.subTest(variante=variante):
                with patch("tale.dimostra._risolvi", side_effect=[
                    "sat", "sat ((dato 0))", "\n".join(variante), "unsat",
                ]):
                    with self.assertRaises(ErroreProva):
                        dimostra(programma)

    def test_passi_in_ordine(self):
        testo = (ESEMPI / "dispari.tale").read_text(encoding="utf-8")
        formule = dimostra(leggi(testo))
        risposte = subprocess.check_output(
            ["z3", "-in", "-smt2"], input=formule, text=True, timeout=10,
        )
        self.assertEqual(risposte.splitlines(), ["unsat"] * 6)
        falso = testo.replace("n * n == 0", "n * n == 1")
        self.assertNotEqual(testo, falso)
        with self.assertRaisesRegex(ErroreProva, "Passo di prova falso alla riga 6"):
            dimostra(leggi(falso))

    def test_garanzia_condizionata_non_restringe_il_dominio(self):
        testo = (ESEMPI / "gradino.tale").read_text(encoding="utf-8")
        falso = testo.replace("se indice < 6", "se indice < 5")
        self.assertNotEqual(testo, falso)
        with self.assertRaisesRegex(ErroreProva, "Garanzia violata alla riga 4.*indice = 5"):
            dimostra(leggi(falso))

    def test_accenti_equivalenti(self):
        testo = (ESEMPI / "gradino.tale").read_text(encoding="utf-8").replace("indice", "unità")
        separato = testo.replace("à", "a\u0300")
        self.assertNotEqual(testo, separato)
        self.assertEqual(dimostra(leggi(testo)), dimostra(leggi(separato)))

    def test_tipo_del_passo_e_dell_ipotesi(self):
        testo = (ESEMPI / "modulo.tale").read_text(encoding="utf-8")
        ipotesi = testo.replace("richiede { x > -9223372036854775808 }", "richiede { x }")
        passo = testo.replace("\n{\n", "\n    dimostra { x }\n{\n")
        for errato, clausola in [(ipotesi, "richiede"), (passo, "dimostra")]:
            with self.subTest(clausola=clausola):
                self.assertNotEqual(testo, errato)
                with self.assertRaisesRegex(Errore, f"«{clausola}»"):
                    leggi(errato)

    def test_la_specifica_usa_interi_matematici(self):
        testo = (ESEMPI / "modulo.tale").read_text(encoding="utf-8")
        dimostra(leggi(testo))
        # Il quadrato nella garanzia può essere molto più grande di 2^63.
        # Negare il minimo nel corpo produrrebbe invece un errore in macchina.
        with self.assertRaisesRegex(ErroreProva, "x = -9223372036854775808"):
            dimostra(leggi(testo.replace("x > -", "x >= -")))

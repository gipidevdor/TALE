# SPDX-License-Identifier: Apache-2.0
"""Discesa, ordine dei figli e memoria della ricorsione con ripresa."""

from dataclasses import replace
from pathlib import Path
import struct
import subprocess
import unittest
from unittest.mock import patch

from tale.dimostra import ErroreProva, dimostra
from tale.interprete import interpreta
from tale.modello import Errore, leggi


ESEMPIO = Path(__file__).resolve().parents[1] / "esempi/fibonacci.tale"
FIBONACCI = ESEMPIO.read_text(encoding="utf-8")
PASSO = "fibonacci(n - 1) + fibonacci(n - 2)"
SINGOLA = """
pubblica funzione risali(n: Intero) restituisce Intero
    richiede { n >= 0 }
    diminuisce { n }
    garantisce { risultato == n }
{
    se n > 0 { 1 + (risali(n - 1) + 0) }
    altrimenti { 0 }
}
"""


def calcola(programma, *valori):
    dati = b"".join(struct.pack("<qq", n, 0) for n in valori)
    return tuple(x for x, in struct.iter_unpack("<q", interpreta(programma, [dati])))


class Sospese(unittest.TestCase):
    def test_due_obblighi_di_discesa_e_ripresa(self):
        programma = leggi(FIBONACCI)
        self.assertEqual(programma.sospese.decrementi, (1, 2))
        formule = dimostra(programma)
        self.assertEqual(formule.count("Precondizione di fibonacci"), 2)
        self.assertEqual(formule.count("Misura ricorsiva non decrescente"), 2)
        self.assertEqual(formule.count("cambia la guardia o il parametro"), 2)
        risposte = subprocess.check_output(["z3", "-in", "-smt2"], input=formule,
                                           text=True, timeout=10)
        self.assertEqual(risposte.splitlines(), ["unsat"] * formule.count("(check-sat)"))
        self.assertEqual(calcola(programma, 0, 1, 2, 5, 10, 15), (0, 1, 1, 5, 55, 610))

    def test_la_seconda_chiamata_richiede_una_base_in_piu(self):
        errato = FIBONACCI.replace("se n <= 1 { n }", "se n == 0 { n }")
        with self.assertRaisesRegex(ErroreProva, "Precondizione di fibonacci.*n = 1"):
            dimostra(leggi(errato))
        with self.assertRaisesRegex(ErroreProva, "Misura ricorsiva negativa"):
            dimostra(leggi(SINGOLA.replace("richiede { n >= 0 }", "")))

    def test_la_garanzia_non_esclude_il_superamento_della_somma(self):
        debole = FIBONACCI.replace("risultato <= quarta * quarta",
                                   "risultato <= quarta * quarta + 9223372036854775807")
        with self.assertRaisesRegex(ErroreProva, "64 bit nel calcolo del risultato"):
            dimostra(leggi(debole))

    def test_l_ordine_dei_due_risultati_conta(self):
        testo = """
pubblica funzione distanza(n: Intero) restituisce Intero
    richiede { n >= 0 e n < 9223372036854775807 }
    diminuisce { n }
    garantisce { risultato == n }
{
    se n <= 1 { n } altrimenti { n - (distanza(n - 2) - distanza(n - 1)) - 1 }
}
"""
        programma = leggi(testo)
        self.assertEqual(programma.sospese.decrementi, (2, 1))
        dimostra(programma)
        self.assertEqual(calcola(programma, 2, 3, 10), (2, 3, 10))
        piano = programma.sospese
        sinistro, uno = piano.passo.argomenti
        n, differenza = sinistro.argomenti
        inversa = replace(differenza, argomenti=differenza.argomenti[::-1])
        alterato = replace(piano.passo, argomenti=(replace(sinistro, argomenti=(n, inversa)), uno))
        for variante, causa in [
            (replace(piano, passo=alterato), "cambia il risultato"),
            (replace(piano, decrementi=(1, 2)), "cambia la guardia o il parametro"),
            (replace(piano, cornice=16), "Cornice"),
        ]:
            with self.subTest(causa=causa), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(replace(programma, sospese=variante))

    def test_profondita_oltre_la_pila_python(self):
        programma = leggi(SINGOLA)
        self.assertEqual(programma.sospese.decrementi, (1,))
        dimostra(programma)
        self.assertEqual(calcola(programma, 0, 10001, 2), (0, 10001, 2))

    def test_riserva_prima_della_visita(self):
        programma = leggi(SINGOLA)
        dimostra(programma)
        with patch("tale.interprete.mmap.mmap") as riserva:
            for n in (-1, 2**58 - 1, 2**63 - 1):
                with self.subTest(n=n), self.assertRaisesRegex(ValueError, "memoria"):
                    calcola(programma, n)
            riserva.assert_not_called()
            riserva.side_effect = OSError("riserva fallita")
            with self.assertRaisesRegex(ValueError, "memoria insufficiente"):
                calcola(programma, 2**58 - 2)
            riserva.assert_called_once_with(-1, (2**58 - 1) * 32)

    def test_corto_circuito_prima_della_discesa(self):
        # A zero anche il secondo operando della guardia supererebbe MAX.
        secondo = "9223372036854775807 - (n - 1) >= 0"
        testo = SINGOLA.replace("n > 0", f"n > 0 e {secondo}")
        testo = testo.replace("altrimenti { 0 }", "altrimenti { 0 * (9223372036854775807 + n) }")
        programma = leggi(testo)
        dimostra(programma)
        self.assertEqual(calcola(programma, 0, 1, 2), (0, 1, 2))
        with self.assertRaisesRegex(ErroreProva, "64 bit"):
            dimostra(leggi(testo.replace(f"n > 0 e {secondo}", f"{secondo} e n > 0")))
        with self.assertRaisesRegex(ErroreProva, "64 bit"):
            dimostra(leggi(testo.replace("0 * (9223372036854775807 + n)",
                                         "0 * (9223372036854775807 + 1)")))

    def test_profili_distinti(self):
        for prima, dopo, causa in [
            (PASSO, "1 + se n == 2 { 0 } altrimenti { fibonacci(n - 1) }", "intero passo"),
        ]:
            with self.subTest(dopo=dopo), self.assertRaisesRegex(Errore, causa):
                leggi(FIBONACCI.replace(prima, dopo))

    def test_la_guardia_deve_rispettare_il_dominio_anche_a_zero(self):
        with self.assertRaisesRegex(ErroreProva, "Precondizione"):
            dimostra(leggi(FIBONACCI.replace("se n <= 1", "se fibonacci(n - 1) == 1")))

    def test_la_prova_decide_se_il_figlio_scende(self):
        for prima, dopo in [("n - 2", "n - n"), ("diminuisce { n }", "diminuisce { n + 1 }")]:
            with self.subTest(dopo=dopo):
                dimostra(leggi(FIBONACCI.replace(prima, dopo)))
        with self.assertRaisesRegex(ErroreProva, "non decrescente"):
            dimostra(leggi(FIBONACCI.replace("n - 2", "n - 0")))

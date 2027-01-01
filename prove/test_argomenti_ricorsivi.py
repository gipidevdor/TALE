# SPDX-License-Identifier: Apache-2.0
"""Argomenti calcolati sulla stessa coppia e ripristino fra fratelli."""

from pathlib import Path
import struct
import unittest
from unittest.mock import patch

from tale.dimostra import ErroreProva, dimostra
from tale.interprete import interpreta
from tale.modello import Errore, leggi


ESEMPI = Path(__file__).resolve().parents[1] / "esempi"
INTERVALLO = (ESEMPI / "intervallo.tale").read_text(encoding="utf-8")
DISTANZA = (ESEMPI / "distanza.tale").read_text(encoding="utf-8")


def calcola(programma, *righe):
    ingressi = b"".join(struct.pack("<qq", *r) for r in righe)
    return [v for v, in struct.iter_unpack("<q", interpreta(programma, [ingressi]))]


class ArgomentiRicorsivi(unittest.TestCase):
    def test_il_numero_di_termini_dimensiona_la_pila(self):
        programma = leggi(INTERVALLO)
        dimostra(programma)
        dati = [(1, 1), (2, 5), (999999, 1000000), (1, 10001)]
        attesi = [sum(range(a, b + 1)) for a, b in dati]
        self.assertEqual(calcola(programma, *dati), attesi)
        with patch("tale.interprete.mmap.mmap") as riserva:
            riserva.side_effect = OSError("riserva fallita")
            with self.assertRaisesRegex(ValueError, "memoria"):
                calcola(programma, (999999, 1000000))
            riserva.assert_called_once_with(-1, 3 * 32)

    def test_il_requisito_precede_la_sottrazione_e_la_riserva(self):
        programma = leggi(DISTANZA)
        dimostra(programma)
        massimo = 2**63 - 1
        self.assertEqual(calcola(programma, (massimo - 4, massimo), (0, 0)), [4, 0])
        with patch("tale.interprete.mmap.mmap") as riserva:
            with self.assertRaisesRegex(ValueError, "precondizione"):
                calcola(programma, (-1, massimo))
            with self.assertRaisesRegex(ValueError, "memoria"):
                calcola(programma, (0, massimo))
            riserva.assert_not_called()
        with self.assertRaisesRegex(ErroreProva, "64 bit prima della chiamata"):
            dimostra(leggi(DISTANZA.replace("inizio >= 0 e ", "")))

    def test_il_secondo_dato_del_padre_serve_dopo_il_ritorno(self):
        testo = INTERVALLO.replace("precedente + 1) + precedente", "precedente + 2) + precedente")
        with self.assertRaisesRegex(ErroreProva, "Precondizione di somma"):
            dimostra(leggi(testo))
        for prima, dopo, causa in [
            ("somma(fine - inizio + 1, inizio - 1)", "somma(fine)", "due argomenti"),
        ]:
            with self.subTest(dopo=dopo), self.assertRaisesRegex(Errore, causa):
                leggi(INTERVALLO.replace(prima, dopo))

    def test_la_misura_e_il_dominio_si_provano_su_tutti_gli_argomenti(self):
        with self.assertRaisesRegex(ErroreProva, "non decrescente"):
            dimostra(leggi(INTERVALLO.replace("diminuisce { n }", "diminuisce { precedente }")))
        with self.assertRaisesRegex(ErroreProva, "Precondizione di somma"):
            dimostra(leggi(INTERVALLO.replace("somma(n - 1, precedente + 1)", "somma(n, precedente + 1)")))

# SPDX-License-Identifier: Apache-2.0
"""Il contratto di una chiamata nella guardia vale soltanto se viene valutata."""

import unittest

from tale.dimostra import ErroreProva, dimostra
from tale.modello import leggi


class ContrattiNelleGuardie(unittest.TestCase):
    def test_precondizione_sul_secondo_operando(self):
        testo = """pubblica funzione indicatore(x: Intero) restituisce Intero
    garantisce { risultato == se CONDIZIONE { 1 } altrimenti { 0 } }
{ se GUARDIA { 1 } altrimenti { 0 } }

funzione copia(n: Intero) restituisce Intero
    richiede { n != 0 }
    garantisce { risultato == n }
{ n }
"""
        for condizione, guardia, errata in (
            ("x >= 0", "x == 0 o copia(x) > 0", "x != 0 o copia(x) > 0"),
            ("x < 0", "x != 0 e copia(x) < 0", "x == 0 e copia(x) < 0"),
        ):
            with self.subTest(guardia=guardia):
                sorgente = testo.replace("CONDIZIONE", condizione)
                dimostra(leggi(sorgente.replace("GUARDIA", guardia)))
                with self.assertRaisesRegex(ErroreProva, "Precondizione di copia.*x = 0"):
                    dimostra(leggi(sorgente.replace("GUARDIA", errata)))

    def test_garanzia_privata_non_esclude_il_ramo_senza_chiamata(self):
        testo = """pubblica funzione scarto(x: Intero) restituisce Intero
    garantisce { risultato == 0 }
{ se x == 0 { 1 } altrimenti { annulla(x) } }

funzione annulla(n: Intero) restituisce Intero
    richiede { n != 0 }
    garantisce { n != 0 e risultato == 0 }
{ 0 }
"""
        with self.assertRaisesRegex(ErroreProva, "Garanzia violata.*x = 0"):
            dimostra(leggi(testo))

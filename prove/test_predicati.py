# SPDX-License-Identifier: Apache-2.0
"""L'espansione di un predicato deve conservare il significato della formula."""

import unittest
from pathlib import Path

from tale.dimostra import dimostra, ErroreProva
from tale.modello import leggi, Errore
from tale.nativo import immagine


TESTO = """costante limite: Intero = 10
predicato sotto(x: Intero, y: Intero) { x <= y }
predicato valido(v: Intero) { sotto(v, limite) e v >= 0 }

pubblica funzione limita(y: Intero, x: Intero) restituisce Intero
    richiede { valido(y) e valido(x) }
    garantisce { valido(risultato) }
    garantisce { sotto(y, x) implica risultato == y }
    garantisce { non sotto(y, x) implica risultato == x }
{
    se sotto(y, x) { y } altrimenti { x }
}
"""


class Predicati(unittest.TestCase):
    def test_sostituzione_senza_cattura_e_stessi_byte(self):
        programma = leggi(TESTO)
        dimostra(programma)
        diretto = "costante limite: Intero = 10\n" + TESTO[TESTO.index("pubblica funzione"):]
        diretto = diretto.replace("sotto(y, x)", "(y <= x)")
        for nome in ("risultato", "y", "x"):
            diretto = diretto.replace(f"valido({nome})", f"({nome} <= limite e {nome} >= 0)")
        dimostra(leggi(diretto))
        self.assertEqual(immagine(programma), immagine(leggi(diretto)))

    def test_il_parametro_assente_non_deve_nascondere_un_nome_sconosciuto(self):
        testo = TESTO.replace("{ x <= y }", "{ x >= 0 }").replace("sotto(y, x)", "sotto(y, ignoto)")
        with self.assertRaisesRegex(Errore, "inutilizzato"):
            leggi(testo)
        with self.assertRaisesRegex(Errore, "distinti"):
            leggi(TESTO.replace("predicato sotto(x:", "predicato sotto(sotto:"))

    def test_definizioni_invalide(self):
        for sostituto, atteso in (("x + y", "condizione"), ("x <= ignoto", "ignoto"),
                                   ("sotto(x, y)", "chiamate"), ("risultato <= x", "risultato")):
            with self.subTest(sostituto=sostituto), self.assertRaisesRegex(Errore, atteso):
                leggi(TESTO.replace("{ x <= y }", f"{{ {sostituto} }}"))
        for errore in ("sotto(1)", "sotto(x + 1, y)", "sotto(non vero, y)"):
            with self.subTest(errore=errore), self.assertRaisesRegex(Errore, "predicato"):
                leggi(TESTO.replace("se sotto(y, x)", "se " + errore))

    def test_la_garanzia_del_passo_e_necessaria(self):
        testo = Path("esempi/traiettoria.tale").read_text(encoding="utf-8")
        testo = testo[:testo.index("funzione passo(")] + """funzione passo(n: Intero) restituisce Intero
    richiede { ammesso(n) }
    garantisce { risultato >= 0 }
{ n }
"""
        with self.assertRaisesRegex(ErroreProva, "Precondizione di passo"):
            dimostra(leggi(testo))

    def test_guardia_sul_corpo(self):
        testa = """predicato attivo(m: Intero) { m > 0 }
pubblica funzione leggiDato(x: Intero) restituisce Intero
    garantisce { risultato >= 0 }
{ se attivo(x) { x } altrimenti { 0 } }
"""
        dimostra(leggi(testa))
        with self.assertRaisesRegex(ErroreProva, "x = -1"):
            dimostra(leggi(testa.replace("m > 0", "m >= -1")))

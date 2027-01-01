# SPDX-License-Identifier: Apache-2.0
"""Gli obblighi di ciascuna visita dipendono solo dalle visite già concluse."""

from dataclasses import replace
import unittest

from tale.dimostra import ErroreProva, dimostra
from tale.modello import leggi


QUOTE = """
struttura Quota { valore: Intero, attiva: Logico }
pubblica funzione conta(n: Intero) restituisce Quota
    richiede { n >= 0 e n <= 10 }
    diminuisce { n }
    garantisce { risultato.valore == n e risultato.attiva == (n > 0) }
{
    se n == 0 { Quota { valore: 0, attiva: falso } }
    altrimenti {
        sia ieri = conta(n - 1)
        sia prima = se ieri.attiva { conta(ieri.valore - 1) } altrimenti { Quota { valore: 0, attiva: falso } }
        Quota { valore: prima.valore + (se ieri.attiva { 2 } altrimenti { 1 }), attiva: vero }
    }
}
"""

ANNIDATA = QUOTE.replace(
    "sia ieri = conta(n - 1)", "sia ieri = conta(conta(n - 1).valore)")


def modifica(programma, **campi):
    padre, = programma.sospese.gruppo
    piano = replace(padre.sospese, **campi)
    gruppo = (replace(padre, sospese=piano),)
    return replace(programma, sospese=replace(piano, gruppo=gruppo))


class InduzionePercorsi(unittest.TestCase):
    def test_il_primo_figlio_decide_per_il_secondo(self):
        programma = leggi(QUOTE)
        piano = programma.sospese
        self.assertEqual(len(piano.origini), 2)
        self.assertIsNone(piano.condizioni[0])
        self.assertEqual(piano.condizioni[1].valore, "figlio2$")
        self.assertEqual(piano.argomenti[1][0].argomenti[0].valore, "figlio1$")
        formule = dimostra(programma)
        self.assertEqual(formule.count("Precondizione di conta"), 2)
        self.assertEqual(formule.count("Misura ricorsiva non decrescente"), 2)
        self.assertEqual(formule.count("cambia la guardia o il parametro"), 2)
        ipotesi = formule.index("(assert (=>")
        self.assertLess(formule.index("La chiamata sospesa 1"), ipotesi)
        self.assertLess(ipotesi, formule.index("La chiamata sospesa 2"))
        self.assertLess(formule.index("La chiamata sospesa 2"), formule.rindex("(assert (=>"))

    def test_il_richiamo_interno_ritorna_prima_di_quello_esterno(self):
        programma = leggi(ANNIDATA)
        piano = programma.sospese
        self.assertGreater(piano.origini[0], piano.origini[1])
        self.assertEqual(piano.argomenti[1][0].valore, "figlio1$")
        self.assertEqual(dimostra(programma).count("Precondizione di conta"), 3)
        with self.assertRaisesRegex(ErroreProva, "Origini"):
            dimostra(modifica(programma, origini=tuple(sorted(piano.origini))))

    def test_il_contratto_precedente_permette_guardie_e_argomenti_equivalenti(self):
        programma = leggi(QUOTE)
        piano = programma.sospese
        prima, seconda = piano.argomenti
        n, uno = prima[0].argomenti
        # Solo dopo il ritorno di ieri si sa che ieri.attiva equivale a n > 1.
        attiva = replace(piano.guardia, op=">", argomenti=(n, uno))
        due = replace(uno, valore=2)
        dati = (prima, (replace(prima[0], argomenti=(n, due)),))
        dimostra(modifica(programma, condizioni=(None, attiva), argomenti=dati))
        # Anche un argomento equivalente nel calcolo matematico può traboccare.
        massimo = replace(uno, valore=2**63 - 1)
        somma = replace(prima[0], op="+", argomenti=(seconda[0], massimo))
        dato = replace(prima[0], argomenti=(somma, massimo))
        with self.assertRaisesRegex(ErroreProva, "64 bit nella chiamata sospesa 2"):
            dimostra(modifica(programma, argomenti=(prima, (dato,))))

    def test_il_ramo_saltato_non_esige_la_precondizione(self):
        # A n = 1 il secondo richiamo riceverebbe -1. La guardia lo salta.
        dimostra(leggi(QUOTE))
        for prima, dopo, causa in [
            ("se ieri.attiva { conta", "se non ieri.attiva { conta", "Precondizione di conta.*n = 1"),
            ("conta(ieri.valore - 1)", "conta(ieri.valore + 1)", "Misura ricorsiva non decrescente"),
            ("conta(ieri.valore - 1)", "conta(9223372036854775807 + ieri.valore)", "64 bit prima"),
        ]:
            with self.subTest(dopo=dopo), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(leggi(QUOTE.replace(prima, dopo)))

    def test_il_piano_non_puo_anticipare_una_parola_o_invertire_un_ramo(self):
        programma = leggi(QUOTE)
        piano = programma.sospese
        prima, seconda = piano.argomenti
        attiva = piano.condizioni[1]
        for campi, causa in [
            (dict(condizioni=()), "cambia la guardia"),
            (dict(condizioni=(None,)), "numero di condizioni"),
            (dict(condizioni=(attiva, None)), "figlio2"),
            (dict(condizioni=(None, replace(attiva, valore="figlio4$"))), "figlio4"),
            (dict(condizioni=(None, replace(attiva, valore="figlio1$"))), "non logica"),
            (dict(condizioni=(None, piano.guardia)), "cambia la guardia"),
            (dict(argomenti=(seconda, prima)), "figlio1"),
            (dict(argomenti=(prima, prima)), "cambia la guardia o il parametro"),
            (dict(argomenti=(prima, (attiva,))), "Argomenti sospesi"),
        ]:
            with self.subTest(causa=causa), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(modifica(programma, **campi))

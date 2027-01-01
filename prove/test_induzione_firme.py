# SPDX-License-Identifier: Apache-2.0
"""Ogni arco usa la firma del figlio, il suo dominio e la sua misura."""

from dataclasses import replace
import subprocess
import unittest

from tale.dimostra import ErroreProva, dimostra, gruppi_di_prova
from tale.modello import leggi


PASSO = "scala(0, 0, 0, 0, numero - 1)"
FIRME = """
pubblica funzione conta(numero: Intero) restituisce Intero
    richiede { numero >= 0 e numero <= 100 }
    diminuisce { numero }
    garantisce { risultato == numero }
{
    se numero == 0 { 0 }
    altrimenti { 1 + scala(0, 0, 0, 0, numero - 1) }
}

funzione scala(a: Intero, b: Intero, c: Intero, d: Intero, residuo: Intero) restituisce Intero
    richiede { a == 0 e b == 0 e c == 0 e d == 0 }
    richiede { residuo >= 0 e residuo <= 100 }
    diminuisce { residuo }
    garantisce { risultato == residuo }
{
    se residuo > 0 { conta(residuo - 1) + 1 } altrimenti { 0 }
}
"""

INGRESSO = """
pubblica funzione avvia(i: Intero, j: Intero, k: Intero, l: Intero, m: Intero, t: Intero) restituisce Intero
    richiede { i == 0 e j == 0 e k == 0 e l == 0 e m >= 0 e m <= 10 e t >= 0 e t <= 10 }
    garantisce { risultato == m + t }
{ scala(i, j, k, l, m + t) }
"""

UNO_E_DUE = """
pubblica funzione conta(n: Intero) restituisce Intero
    richiede { n >= 0 }
    diminuisce { n }
    garantisce { risultato == n }
{ se n == 0 { 0 } altrimenti { 1 + passa(n - 1, 0) } }

funzione passa(m: Intero, base: Intero) restituisce Intero
    richiede { m >= 0 e base == 0 }
    diminuisce { m }
    garantisce { risultato == m }
{ se m > 0 { 1 + conta(m - 1) } altrimenti { base } }
"""


def cambia(programma, indice, **campi):
    """Altera un piano mantenendo concordi la copia del gruppo e la firma esterna."""
    gruppo = list(programma.sospese.gruppo)
    funzione = gruppo[indice]
    gruppo[indice] = replace(funzione, sospese=replace(funzione.sospese, **campi))
    prima, *altre = gruppo
    return replace(prima, funzioni=tuple(altre), sospese=replace(prima.sospese, gruppo=tuple(gruppo)))


class InduzioneFirme(unittest.TestCase):
    def test_il_decremento_immediato_da_solo_non_autorizza_il_profilo_compatto(self):
        programma = leggi(UNO_E_DUE)
        dimostra(programma)
        for funzione in programma.sospese.gruppo:
            self.assertTrue(funzione.sospese.argomenti)
            self.assertFalse(funzione.sospese.decrementi)
        (_, secondo), = programma.sospese.argomenti
        privato = cambia(programma, 1, decrementi=(1,), argomenti=())
        entrambi = cambia(privato, 0, decrementi=(1,), argomenti=(), secondi=(secondo,))
        with self.assertRaisesRegex(ErroreProva, "Argomenti sospesi"):
            dimostra(privato)
        with self.assertRaisesRegex(ErroreProva, "Firme diverse"):
            dimostra(entrambi)

    def test_il_quinto_argomento_del_figlio_decide_la_discesa(self):
        programma = leggi(FIRME)
        entrata, ritorno = programma.sospese.gruppo
        self.assertEqual(len(entrata.sospese.argomenti[0]), 5)
        self.assertEqual(len(ritorno.sospese.argomenti[0]), 1)
        formule = dimostra(programma)
        self.assertEqual(formule.count("Misura ricorsiva non decrescente"), 2)
        self.assertEqual(formule.count("cambia la guardia o il parametro"), 2)
        risposte = subprocess.check_output(["z3", "-in", "-smt2"], input=formule,
                                           text=True, timeout=10)
        self.assertEqual(risposte.splitlines(), ["unsat"] * formule.count("(check-sat)"))
        for prima, dopo, causa in [
            ("numero - 1", "numero", "Misura ricorsiva non decrescente"),
            ("conta(residuo - 1)", "conta(residuo)", "Funzione scala.*non decrescente"),
            ("numero - 1", "numero - 2", "Precondizione di scala.*numero = 1"),
            ("0, numero - 1", "1, numero - 1", "Precondizione di scala"),
            ("residuo - 1", "residuo - 2", "Funzione scala.*Precondizione di conta.*residuo = 1"),
            ("risultato == residuo", "risultato >= 0 e risultato <= residuo", "Garanzia violata"),
        ]:
            with self.subTest(dopo=dopo), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(leggi(FIRME.replace(prima, dopo)))

    def test_la_cornice_comune_e_il_massimo_delle_cornici_locali(self):
        # La prima funzione conserva un parametro e attende quattro figli.
        # La seconda conserva cinque parametri e attende un figlio.
        testo = FIRME.replace(PASSO, PASSO + f" - {PASSO} + {PASSO} - 0 * {PASSO}")
        programma = leggi(testo)
        self.assertEqual([len(f.sospese.destinazioni) for f in programma.sospese.gruppo], [4, 1])
        self.assertEqual([f.sospese.cornice for f in programma.sospese.gruppo], [48, 48])
        self.assertEqual(dimostra(programma).count("Misura ricorsiva non decrescente"), 5)
        for byte in (32, 80):
            with self.subTest(byte=byte), self.assertRaisesRegex(ErroreProva, "Cornice"):
                dimostra(cambia(cambia(programma, 0, cornice=byte), 1, cornice=byte))

    def test_la_pubblica_con_sei_parametri_delega_alla_privata_con_cinque(self):
        testo = INGRESSO + FIRME.replace("pubblica funzione", "funzione")
        programma = leggi(testo)
        nomi = [[f.nome for f in gruppo] for gruppo in gruppi_di_prova(programma)]
        self.assertEqual(nomi, [["scala", "conta"], ["avvia"]])
        self.assertEqual(programma.sospese.cornice, 48)
        *private, ingresso = dimostra(programma).split("(reset)")
        self.assertNotIn("Misura ricorsiva", ingresso)
        self.assertIn("Precondizione di scala", ingresso)
        self.assertEqual(len(private), 2)
        for argomento, causa in [
            ("m - t", "Precondizione di scala"),
            ("m + t + 0 * (9223372036854775807 + t)", "64 bit prima della chiamata a scala"),
            ("m", "Garanzia violata"),
        ]:
            with self.subTest(argomento=argomento), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(leggi(testo.replace("l, m + t)", f"l, {argomento})")))

    def test_il_piano_non_puo_accorciare_o_prolungare_la_firma_di_un_arco(self):
        programma = leggi(FIRME)
        primo, secondo = programma.sospese.gruppo
        cinque, = primo.sospese.argomenti
        uno, = secondo.sospese.argomenti
        for i, campi in [
            (0, dict(argomenti=(cinque[:-1],))),
            (0, dict(argomenti=(cinque + cinque[:1],))),
            (0, dict(destinazioni=("conta",))),
            (0, dict(destinazioni=("ignota",))),
            (1, dict(argomenti=(uno * 5,))),
            (1, dict(destinazioni=("scala",))),
            (1, dict(decrementi=(1,), argomenti=())),
        ]:
            with self.subTest(i=i, campi=campi), self.assertRaisesRegex(ErroreProva, "Argomenti sospesi"):
                dimostra(cambia(programma, i, **campi))

    def test_la_formula_distingue_il_quinto_argomento_dai_precedenti(self):
        programma = leggi(FIRME)
        dati, = programma.sospese.argomenti
        mutato = dati[:4] + (dati[0],)
        with self.assertRaisesRegex(ErroreProva, "sospesa 1 cambia la guardia o il parametro"):
            dimostra(cambia(programma, 0, argomenti=(mutato,)))
        # Il quinto parametro esiste solo nel figlio. Non può essere letto
        # dal padre durante la preparazione della chiamata.
        figlio, = programma.funzioni
        mutato = dati[:4] + (figlio.misura,)
        with self.assertRaisesRegex(ErroreProva, "Argomenti sospesi"):
            dimostra(cambia(programma, 0, argomenti=(mutato,)))

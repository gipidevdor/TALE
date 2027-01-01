# SPDX-License-Identifier: Apache-2.0
"""Misure diverse per funzione e argomenti calcolati nell'ambiente del padre."""

from dataclasses import replace
import subprocess
import unittest

from tale.dimostra import ErroreProva, dimostra
from tale.modello import leggi


TRE = """
pubblica funzione sposta(numero: Intero, saldo: Intero, passo: Intero) restituisce Intero
    richiede { numero >= 0 e numero <= 20 e saldo >= 0 e passo >= 0 e passo <= 2 }
    richiede { saldo <= 100 - numero * passo }
    diminuisce { numero }
    garantisce { risultato == saldo + numero * passo }
{
    se numero == 0 { saldo }
    altrimenti { 0 + (0 + sposta(numero - 1, saldo + passo, passo)) }
}
"""

QUATTRO = """
pubblica funzione sposta(a: Intero, b: Intero, c: Intero, d: Intero) restituisce Intero
    richiede { a >= 0 e b >= 0 e c >= 0 e d >= 0 }
    richiede { a <= 10 e b <= 100 e c <= 100 e d <= 100 e d + b + c <= 100 }
    diminuisce { d }
    garantisce { risultato == a + b + c + d }
{
    se d > 0 { sposta(a, b + 1, c, d - 1) - sposta(a, b, c + 1, d - 1)
               + sposta(a, b, c, d - 1) + 1 }
    altrimenti { a + b + c }
}
"""

COPPIA = """
pubblica funzione andata(n: Intero, m: Intero) restituisce Intero
    richiede { n >= 0 e m >= 0 e n <= 20 e m <= 20 }
    diminuisce { m }
    garantisce { risultato == n + m }
{
    se m > 0 { ritorno(m - 1, n) + 1 } altrimenti { n }
}

funzione ritorno(indice: Intero, stato: Intero) restituisce Intero
    richiede { indice >= 0 e stato >= 0 e indice <= 20 e stato <= 20 }
    diminuisce { indice }
    garantisce { risultato == indice + stato }
{
    se indice == 0 { stato } altrimenti { 1 + andata(stato, indice - 1) }
}
"""

RISERVA = """
pubblica funzione azzera(n: Intero) restituisce Intero
    richiede { n >= 0 }
    diminuisce { n + 1 - 1 }
    garantisce { risultato == 0 }
{
    se n == 0 { 0 } altrimenti { 0 + (0 + azzera(n - 1)) }
}
"""

DELEGA = """
pubblica funzione inizia(livello: Intero) restituisce Intero
    richiede { livello >= 0 e livello < 9223372036854775807 }
    garantisce { risultato == 0 }
{ azzera(livello) }
""" + RISERVA.replace("pubblica funzione", "funzione")


class InduzioneMisure(unittest.TestCase):
    def test_il_destinatario_sceglie_la_misura_con_i_nuovi_argomenti(self):
        programma = leggi(COPPIA)
        formule = dimostra(programma)
        self.assertEqual(formule.count("Misura ricorsiva non decrescente"), 2)
        self.assertEqual(formule.count("cambia la guardia o il parametro"), 2)
        self.assertEqual(formule.count("misura iniziale di andata"), 1)
        self.assertNotIn("misura iniziale di ritorno", formule)
        risposte = subprocess.check_output(["z3", "-in", "-smt2"], input=formule,
                                           text=True, timeout=10)
        self.assertEqual(risposte.splitlines(), ["unsat"] * formule.count("(check-sat)"))
        for prima, dopo, causa in [
            ("ritorno(m - 1, n)", "ritorno(m, n)", "Misura ricorsiva non decrescente"),
            ("andata(stato, indice - 1)", "andata(stato, indice)", "Funzione ritorno.*non decrescente"),
            ("ritorno(m - 1, n)", "ritorno(m - 1, n - 1)", "Precondizione di ritorno"),
        ]:
            with self.subTest(dopo=dopo), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(leggi(COPPIA.replace(prima, dopo)))

    def test_tripla_e_quaterna_con_un_ramo_invertito(self):
        for fonte, figli, byte in [(TRE, 1, 32), (QUATTRO, 3, 64)]:
            with self.subTest(figli=figli):
                programma = leggi(fonte)
                piano = programma.sospese
                self.assertEqual((piano.decrementi, piano.secondi), ((), ()))
                self.assertEqual(piano.cornice, byte)
                formule = dimostra(programma)
                self.assertEqual(formule.count("Misura ricorsiva non decrescente"), figli)
                self.assertEqual(formule.count("cambia la guardia o il parametro"), figli)

    def test_il_piano_non_puo_scambiare_o_perdere_un_argomento(self):
        programma = leggi(TRE)
        piano = programma.sospese
        unico, = piano.argomenti
        primo, secondo, terzo = unico
        for dati, causa in [
            ((primo, terzo, secondo), "cambia la guardia o il parametro"),
            ((primo, secondo), "Argomenti sospesi"),
            ((primo, programma.richiede, terzo), "Argomenti sospesi"),
            ((primo, secondo, replace(terzo, valore="figlio1$")), "Argomenti sospesi"),
            ((primo, secondo, replace(terzo, valore="risultato")), "Argomenti sospesi"),
        ]:
            with self.subTest(causa=causa), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(replace(programma, sospese=replace(piano, argomenti=(dati,))))
        for alterato in (replace(piano, decrementi=(1,)), replace(piano, secondi=(secondo,)),
                         replace(piano, argomenti=()), replace(piano, cornice=16)):
            with self.assertRaises(ErroreProva):
                dimostra(replace(programma, sospese=alterato))

    def test_anche_gli_intermedi_del_piano_devono_rientrare_in_parola(self):
        programma = leggi(TRE)
        piano = programma.sospese
        (primo, secondo, passo), = piano.argomenti
        altro = "saldo + passo, passo + (9223372036854775807 + passo) * 0"
        alterato = leggi(TRE.replace("saldo + passo, passo", altro))
        with self.assertRaisesRegex(ErroreProva, "64 bit prima della chiamata a sposta"):
            dimostra(alterato)
        # L'argomento trasformato è identico su Z, ma il prefisso non è
        # rappresentabile. Anche l'alterazione del solo piano va respinta.
        termine = alterato.sospese.argomenti[0][2]
        mutato = replace(piano, argomenti=((primo, secondo, termine),))
        with self.assertRaisesRegex(ErroreProva, "64 bit alla ripresa"):
            dimostra(replace(programma, sospese=mutato))

    def test_quattro_parametri_esterni_e_tre_parametri_privati(self):
        delega = """
pubblica funzione spostamento(a: Intero, b: Intero, c: Intero, d: Intero) restituisce Intero
    richiede { a >= 0 e a <= 10 e b >= 0 e b <= 10 }
    richiede { c >= 0 e c <= 10 e d >= 0 e d <= 2 }
    garantisce { risultato == c + (a + b) * d }
{ sposta(a + b, c, d) }
""" + TRE.replace("pubblica funzione", "funzione")
        privata, pubblica = dimostra(leggi(delega)).split("(reset)")
        self.assertIn("misura iniziale di sposta", pubblica)
        self.assertNotIn("misura iniziale", privata)
        for terzo, causa in [
            ("d + 1", "Precondizione di sposta"),
            ("d + 9223372036854775807", "64 bit prima della chiamata a sposta"),
            ("0", "Garanzia violata"),
        ]:
            with self.subTest(terzo=terzo), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(leggi(delega.replace("sposta(a + b, c, d)", f"sposta(a + b, c, {terzo})")))

    def test_argomento_calcolato_in_un_solo_ramo(self):
        # Il primo figlio usa il vecchio numero. Il ramo che farebbe
        # traboccare il valore viene evitato quando quel numero è uno.
        espressione = "se numero == 1 { passo } altrimenti { passo + 0 * (9223372036854775807 - (numero - 2)) }"
        fonte = TRE.replace("saldo + passo, passo", f"saldo + passo, {espressione}")
        dimostra(leggi(fonte))
        with self.assertRaisesRegex(ErroreProva, "64 bit prima della chiamata a sposta.*numero = 1"):
            dimostra(leggi(fonte.replace("se numero == 1", "se numero == 2")))

    def test_la_misura_di_ingresso_controlla_anche_gli_intermedi(self):
        with self.assertRaisesRegex(ErroreProva, "64 bit nella misura iniziale di azzera.*n = 9223372036854775807"):
            dimostra(leggi(RISERVA))
        valido = RISERVA.replace("n + 1 - 1", "se n == 9223372036854775807 { n } altrimenti { n + 1 - 1 }")
        dimostra(leggi(valido))
        senza_dominio = RISERVA.replace("n + 1 - 1", "n - 1")
        with self.assertRaisesRegex(ErroreProva, "Misura ricorsiva negativa.*n = 0"):
            dimostra(leggi(senza_dominio))

    def test_la_delega_calcola_solo_la_misura_della_radice_effettiva(self):
        privata, pubblica = dimostra(leggi(DELEGA)).split("(reset)")
        self.assertNotIn("misura iniziale di azzera", privata)
        self.assertIn("Misura ricorsiva non decrescente", privata)
        self.assertLess(pubblica.index("Precondizione di azzera"), pubblica.index("misura iniziale di azzera"))
        with self.assertRaisesRegex(ErroreProva, "64 bit nella misura iniziale di azzera.*livello = "):
            dimostra(leggi(DELEGA.replace("azzera(livello)", "azzera(livello + 1)")))

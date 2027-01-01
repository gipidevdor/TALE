# SPDX-License-Identifier: Apache-2.0
"""L'ingresso pubblico dipende da un gruppo ricorsivo già dimostrato."""

from dataclasses import replace
from pathlib import Path
import subprocess
import unittest

from tale.dimostra import ErroreProva, dimostra, gruppi_di_prova
from tale.modello import leggi


INGRESSO = """
pubblica funzione ingresso(numero: Intero) restituisce Intero
    richiede { numero >= 2 e numero <= 100 }
    garantisce { risultato == numero }
{ andata(numero) }
"""

ESEMPI = Path(__file__).resolve().parents[1] / "esempi"
COPPIA = INGRESSO + (ESEMPI / "andata.tale").read_text(encoding="utf-8").replace(
    "pubblica funzione", "funzione")
SINGOLA = INGRESSO + """
funzione andata(n: Intero) restituisce Intero
    richiede { n >= 0 e n <= 100 }
    diminuisce { n }
    garantisce { risultato == n }
{
    se n == 0 { 0 }
    altrimenti { 1 + (0 + andata(n - 1)) }
}
"""

SOMMA = """
pubblica funzione ingresso(inizio: Intero, fine: Intero) restituisce Intero
    richiede { inizio >= 0 e inizio <= 50 e fine >= 0 e fine <= 50 }
    garantisce { risultato == inizio + fine }
{ andata(inizio + fine) }
""" + SINGOLA[len(INGRESSO):]

BINARIA = """
pubblica funzione ingresso(inizio: Intero, fine: Intero) restituisce Intero
    richiede { inizio >= 0 e inizio <= 10 e fine >= 0 e fine <= 10 }
    garantisce { risultato == fine + 2 * inizio }
{ andata(fine + inizio, inizio) }

funzione andata(n: Intero, saldo: Intero) restituisce Intero
    richiede { n >= 0 e saldo >= 0 e saldo <= 100 - n }
    diminuisce { n }
    garantisce { risultato == saldo + n }
{
    se n == 0 { saldo }
    altrimenti { 0 + (0 + andata(n - 1, saldo + 1)) }
}
"""

TRE = """ritorno(n - 1, saldo + 1) - andata(n - 1, saldo) + ritorno(n - 1, saldo)"""
RECIPROCA = BINARIA.replace("0 + (0 + andata(n - 1, saldo + 1))", TRE) + """
funzione ritorno(indice: Intero, totale: Intero) restituisce Intero
    richiede { indice >= 0 e totale >= 0 e totale <= 100 - indice }
    diminuisce { indice }
    garantisce { risultato == indice + totale }
{
    se indice > 0 { andata(indice - 1, totale + 1) } altrimenti { totale }
}
"""


class InduzioneIngresso(unittest.TestCase):
    def test_due_argomenti_calcolati_nell_ambiente_pubblico(self):
        for fonte in (BINARIA, RECIPROCA):
            ingresso = dimostra(leggi(fonte)).split("(reset)")[-1]
            self.assertNotIn("Misura ricorsiva", ingresso)
            self.assertIn("Precondizione di andata", ingresso)
            unaria = fonte.replace("inizio: Intero, fine", "fine").replace(
                "inizio >= 0 e inizio <= 10 e ", "").replace("fine + 2 * inizio", "fine + 1")
            dimostra(leggi(unaria.replace("fine + inizio, inizio", "fine, 1")))
            for dato, causa in [
                ("fine, inizio", "Garanzia violata"),
                ("fine + inizio, inizio - 1", "Precondizione di andata"),
                ("fine + inizio, inizio + 9223372036854775807", "64 bit prima della chiamata a andata"),
            ]:
                with self.subTest(dato=dato), self.assertRaisesRegex(ErroreProva, causa):
                    dimostra(leggi(fonte.replace("fine + inizio, inizio", dato)))

    def test_solo_il_primo_parametro_misura_la_discesa(self):
        programma = leggi(RECIPROCA)
        andata, ritorno = programma.funzioni
        self.assertEqual(andata.sospese.cornice, 48)
        self.assertEqual(ritorno.sospese.cornice, 48)
        formule = dimostra(programma)
        self.assertEqual(formule.count("cambia il secondo parametro"), 4)
        self.assertEqual(formule.count("Misura ricorsiva non decrescente"), 4)
        # La stessa funzione può anche costituire l'ingresso ricorsivo pubblico.
        autonoma = "pubblica " + BINARIA[BINARIA.index("funzione andata"):]
        programma = leggi(autonoma)
        self.assertIsNone(programma.sospese.ingresso)
        self.assertIn("cambia il secondo parametro", dimostra(programma))

    def test_il_secondo_dato_del_figlio_ha_un_proprio_obbligo_di_sicurezza(self):
        for dopo, causa in [
            ("saldo + 2", "Precondizione di ritorno"),
            ("saldo", "Garanzia violata"),
            ("saldo + 1 + 0 * (9223372036854775807 + saldo)", "64 bit prima della chiamata a ritorno"),
        ]:
            with self.subTest(dopo=dopo), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(leggi(RECIPROCA.replace("saldo + 1)", dopo + ")", 1)))

    def test_piano_binario_con_secondi_argomenti_scambiati(self):
        programma = leggi(RECIPROCA)
        pubblica, altra = programma.funzioni
        piano = pubblica.sospese
        primo, secondo, terzo = piano.secondi
        for alterato, causa in [
            (replace(piano, secondi=(secondo, primo, terzo)), "sospesa 1 cambia il secondo parametro"),
            (replace(piano, secondi=(primo, secondo)), "Secondi argomenti"),
            (replace(piano, secondi=(primo, pubblica.richiede, terzo)), "Secondi argomenti"),
            (replace(piano, secondi=(primo, programma.corpo, terzo)), "Secondi argomenti"),
        ]:
            gruppo = (replace(pubblica, sospese=alterato), altra)
            esterno = replace(alterato, gruppo=gruppo, ingresso=pubblica.nome)
            with self.subTest(causa=causa), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(replace(programma, sospese=esterno, funzioni=gruppo))

    def test_il_gruppo_precede_la_pubblica_senza_ipotesi_di_discesa(self):
        for fonte, nomi in [(SINGOLA, ["andata"]), (COPPIA, ["andata", "ritorno"])]:
            with self.subTest(nomi=nomi):
                programma = leggi(fonte)
                gruppi = [[f.nome for f in g] for g in gruppi_di_prova(programma)]
                self.assertEqual(gruppi, [nomi, ["ingresso"]])
                formule = dimostra(programma)
                *private, pubblica = formule.split("(reset)")
                self.assertEqual(len(private), len(nomi))
                for privata in private:
                    self.assertIn("Misura ricorsiva non decrescente", privata)
                self.assertNotIn("Misura ricorsiva", pubblica)
                self.assertNotIn("chiamata sospesa", pubblica)
                self.assertIn("Precondizione di andata", pubblica)
                self.assertIn("Garanzia violata", pubblica)
                risposte = subprocess.check_output(["z3", "-in", "-smt2"], input=formule,
                                                   text=True, timeout=10)
                self.assertEqual(risposte.splitlines(), ["unsat"] * formule.count("(check-sat)"))

    def test_la_pubblica_deve_chiamare_nel_dominio_della_privata(self):
        for fonte in (SINGOLA, COPPIA):
            ingresso = fonte.replace("numero >= 2", "numero >= -1")
            with self.assertRaisesRegex(ErroreProva, "Precondizione di andata.*numero = -1"):
                dimostra(leggi(ingresso))

    def test_il_parametro_calcolato_apre_il_dominio_della_privata(self):
        private, ingresso = dimostra(leggi(SOMMA)).split("(reset)")
        self.assertIn("Misura ricorsiva non decrescente", private)
        self.assertNotIn("Misura ricorsiva", ingresso)
        self.assertLess(ingresso.index("64 bit prima della chiamata a andata"),
                        ingresso.index("Precondizione di andata"))
        self.assertLess(ingresso.index("Precondizione di andata"), ingresso.index("Garanzia violata"))
        for prima, dopo, causa in [
            ("andata(inizio + fine)", "andata(inizio - fine)", "Precondizione di andata"),
            ("inizio <= 50", "inizio <= 51", "Precondizione di andata"),
            ("inizio + fine }", "inizio - fine }", "Garanzia violata"),
        ]:
            with self.subTest(dopo=dopo), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(leggi(SOMMA.replace(prima, dopo)))

    def test_un_operando_fuori_limite_blocca_anche_se_il_risultato_rientra(self):
        # L'espressione matematica vale numero, ma il primo addendo calcolato
        # supererebbe il massimo Intero prima della sottrazione.
        massimo = 2**63 - 1
        testo = COPPIA.replace("andata(numero)", "andata(numero + 1 - 1)")
        testo = testo.replace("numero <= 100", f"numero <= {massimo - 1}")
        dimostra(leggi(testo))
        alterato = testo.replace(str(massimo - 1), str(massimo))
        with self.assertRaisesRegex(ErroreProva, f"64 bit prima della chiamata a andata.*numero = {massimo}"):
            dimostra(leggi(alterato))

    def test_l_argomento_condizionale_salva_le_operazioni_non_eseguite(self):
        argomento = "se numero == 100 { 100 } altrimenti { numero + 0 * (9223372036854775708 + numero) }"
        esatto = SINGOLA.replace("andata(numero)", f"andata({argomento})")
        dimostra(leggi(esatto))
        with self.assertRaisesRegex(ErroreProva, "64 bit prima della chiamata a andata.*numero = 100"):
            dimostra(leggi(esatto.replace("se numero == 100", "se numero == 99")))

    def test_la_discesa_della_privata_non_usa_il_dominio_ridotto_della_pubblica(self):
        testo = SINGOLA.replace("andata(numero)", "andata(numero - 1)")
        testo = testo.replace("risultato == numero", "risultato == numero - 1")
        dimostra(leggi(testo))
        with self.assertRaisesRegex(ErroreProva, "Funzione andata.*Precondizione di andata.*n = 1"):
            dimostra(leggi(testo.replace("andata(n - 1)", "andata(n - 2)")))

    def test_la_pubblica_conosce_solo_le_garanzie_dichiarate(self):
        debole = SINGOLA.replace("risultato == n }", "risultato >= n e risultato <= n + 1 }")
        with self.assertRaisesRegex(ErroreProva, "Garanzia violata.*numero = "):
            dimostra(leggi(debole))
        dimostra(leggi(debole.replace("risultato == numero", "risultato >= numero")))

    def test_il_dominio_pubblico_non_nasconde_il_caso_base_privato(self):
        for fonte, nome, parametro in [(SINGOLA, "andata", "n"), (COPPIA, "ritorno", "m")]:
            errata = fonte.replace(f"se {parametro} == 0 {{ 0 }}", f"se {parametro} == 0 {{ 1 }}")
            with self.subTest(nome=nome), self.assertRaisesRegex(
                    ErroreProva, f"Funzione {nome}.*Garanzia violata.*{parametro} = 0"):
                dimostra(leggi(errata))

    def test_la_pubblica_dimostra_anche_le_proprie_promesse(self):
        with self.assertRaisesRegex(ErroreProva, "Garanzia violata.*numero = 2"):
            dimostra(leggi(COPPIA.replace("risultato == numero", "risultato > 2")))
        vuoto = COPPIA.replace("numero <= 100", "numero <= 1")
        with self.assertRaisesRegex(ErroreProva, "Nessun valore di ingresso"):
            dimostra(leggi(vuoto))

    def test_non_provare_una_delega_diversa_dal_piano(self):
        programma = leggi(COPPIA)
        piano = programma.sospese
        corpo = programma.corpo
        for alterato in [
            replace(programma, sospese=replace(piano, ingresso="ritorno")),
            replace(programma, sospese=replace(piano, gruppo=piano.gruppo[::-1])),
            replace(programma, sospese=replace(piano, cornice=64)),
            replace(programma, misura=programma.funzioni[0].misura),
            replace(programma, corpo=replace(corpo, valore="ritorno")),
            replace(programma, corpo=replace(corpo, argomenti=(corpo,))),
            replace(programma, corpo=replace(corpo, argomenti=(programma.richiede,))),
            replace(programma, corpo=replace(corpo, argomenti=corpo.argomenti * 2)),
            replace(programma, corpo=replace(corpo, argomenti=(replace(corpo.argomenti[0], valore="n"),))),
        ]:
            with self.assertRaisesRegex(ErroreProva, "Ingresso incoerente"):
                dimostra(alterato)

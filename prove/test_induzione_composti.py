# SPDX-License-Identifier: Apache-2.0
"""Un'ipotesi induttiva per visita, comune a tutti i campi del figlio."""

from dataclasses import replace
from pathlib import Path
import subprocess
import unittest

from tale.dimostra import ErroreProva, dimostra
from tale.modello import leggi


ESEMPI = Path(__file__).resolve().parents[1] / "esempi"
CONSEGNA = (ESEMPI / "consegna.tale").read_text(encoding="utf-8")
STATO = """
struttura Stato { indice: Intero, pronto: Logico }
pubblica funzione calcola(n: Intero) restituisce Stato
    richiede { n >= 0 e n <= 20 }
    diminuisce { n }
    garantisce { risultato.indice == n }
    garantisce { risultato.pronto == (n > 0) }
{
    se n == 0 { Stato { indice: 0, pronto: falso } }
    altrimenti { Stato { indice: calcola(n - 1).indice + 1, pronto: vero } }
}
"""

DELEGA = STATO.replace("pubblica funzione", "funzione") + """
pubblica funzione avvia(livello: Intero) restituisce Stato
    richiede { livello >= 0 e livello < 20 }
    garantisce { risultato.indice == livello + 1 e risultato.pronto }
{ calcola(livello + 1) }
"""

# La proiezione logica compare prima nel testo ma occupa la seconda parola
# del padre. La prima visita riceve n - 2, la seconda n - 1.
DOPPIO = STATO.replace("n == 0 { Stato { indice: 0, pronto: falso }",
                       "n <= 1 { Stato { indice: n, pronto: n > 0 }").replace(
    "indice: calcola(n - 1).indice + 1, pronto: vero",
    "pronto: calcola(n - 2).pronto o n == 2, indice: calcola(n - 1).indice + 1")

MISTO = """
struttura Riga { livello: Intero, eco: Intero, positivo: Logico }
""" + DOPPIO.replace("calcola(n - 2).pronto", "controlla(n - 2).positivo") + """
funzione controlla(k: Intero) restituisce Riga
    richiede { k >= 0 e k <= 20 }
    diminuisce { k }
    garantisce { risultato.livello == k e risultato.eco == k }
    garantisce { risultato.positivo == (k > 0) }
{
    se k > 0 { Riga { livello: calcola(k - 1).indice + 1, eco: k, positivo: vero } }
    altrimenti { Riga { livello: 0, eco: 0, positivo: falso } }
}
"""


LISTA = """
variante Lista fino a 1 { Fine, Nodo(Passo) }
struttura Passo { testa: Intero, coda: Lista }
pubblica funzione scegli(n: Intero) restituisce Lista
    richiede { n >= 0 e n <= 3 }
    diminuisce { n }
    garantisce { esamina risultato { caso Fine { n <= 1 } caso Nodo(p) { p.testa == n e n > 1 } } }
{
    se n < 2 { Lista.Fine }
    altrimenti {
        sia ieri = scegli(n - 1)
        sia prima = scegli(n - 2)
        sia due = esamina prima { caso Fine { 0 } caso Nodo(q) { q.testa } }
        sia valore = esamina ieri { caso Fine { 2 } caso Nodo(p) { p.testa + 1 } }
        Lista.Nodo(Passo { testa: valore + due, coda: prima })
    }
}
"""


def modifica(programma, **campi):
    """Conserva una sola versione del piano anche quando cambia la copia interna."""
    padre, *resto = programma.sospese.gruppo
    piano = replace(padre.sospese, **campi)
    gruppo = (replace(padre, sospese=piano), *resto)
    return replace(programma, sospese=replace(piano, gruppo=gruppo))


class InduzioneComposti(unittest.TestCase):
    def test_la_capienza_riguarda_il_figlio_scelto_solo_nel_passo(self):
        # A n = 2 e n = 3 la seconda visita restituisce Fine. A n = 3
        # la prima restituisce già Nodo, che in coda supererebbe il limite.
        formule = dimostra(leggi(LISTA))
        self.assertEqual(formule.count("Precondizione di scegli"), 2)
        self.assertEqual(formule.count("Profondità ricorsiva superata"), 1)
        for prima, dopo, esempio in [
            ("coda: prima", "coda: ieri", "n = 3"),
            ("n <= 3", "n <= 4", "n = 4"),
        ]:
            with self.subTest(dopo=dopo), self.assertRaisesRegex(
                    ErroreProva, "Profondità ricorsiva superata.*" + esempio):
                dimostra(leggi(LISTA.replace(prima, dopo)))

    def test_le_visite_seguono_il_sorgente_e_non_l_ordine_dei_campi(self):
        programma = leggi(DOPPIO)
        piano = programma.sospese
        self.assertEqual(len(piano.origini), 2)
        self.assertLess(piano.origini[0], piano.origini[1])
        self.assertEqual(piano.passi[0].argomenti[0].valore, "figlio3$")
        self.assertEqual(piano.passi[1].argomenti[0].valore, "figlio2$")
        formule = dimostra(programma)
        self.assertEqual(formule.count("Precondizione di calcola"), 2)
        self.assertEqual(formule.count("Misura ricorsiva non decrescente"), 2)
        self.assertEqual(formule.count("cambia la guardia o il parametro"), 2)
        self.assertEqual(formule.count("cambia il risultato alla parola"), 2)
        for incompleto in (piano.origini[::-1], piano.origini[:1], piano.origini[:1] * 2):
            with self.subTest(origini=incompleto), self.assertRaisesRegex(ErroreProva, "Origini"):
                dimostra(modifica(programma, origini=incompleto))

    def test_due_chiamate_uguali_scritte_in_due_punti_distinti(self):
        testo = STATO.replace("calcola(n - 1).indice + 1, pronto: vero",
                              "calcola(0).indice + n, pronto: non calcola(0).pronto")
        formule = dimostra(leggi(testo))
        self.assertEqual(formule.count("Precondizione di calcola"), 2)
        self.assertEqual(formule.count("Misura ricorsiva non decrescente"), 2)

    def test_il_secondo_figlio_ha_un_proprio_dominio_e_una_propria_discesa(self):
        for richiamo, causa in [
            ("calcola(n)", "Misura ricorsiva non decrescente"),
            ("calcola(n - 3)", "Precondizione di calcola.*n = 2"),
            ("calcola(n - 1 + 0 * (9223372036854775807 + n))", "64 bit prima della chiamata a calcola"),
        ]:
            with self.subTest(richiamo=richiamo), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(leggi(DOPPIO.replace("calcola(n - 1)", richiamo)))

    def test_la_larghezza_del_primo_figlio_sposta_tutte_le_parole_del_secondo(self):
        programma = leggi(MISTO)
        piano = programma.sospese
        self.assertEqual(piano.destinazioni, ("controlla", "calcola"))
        self.assertEqual(piano.passi[0].argomenti[0].valore, "figlio4$")
        self.assertEqual(piano.passi[1].argomenti[0].valore, "figlio3$")
        formule = dimostra(programma)
        self.assertEqual(formule.count("Misura ricorsiva non decrescente"), 3)
        self.assertEqual(formule.count("cambia il risultato alla parola"), 5)
        for campo, valore, causa in [
            ("destinazioni", piano.destinazioni[::-1], "Ripresa composta incoerente"),
            ("argomenti", piano.argomenti[::-1], "guardia o il parametro"),
            ("passi", (piano.passo, replace(piano.passi[1], argomenti=(
                replace(piano.passi[1].argomenti[0], valore="figlio4$"), piano.passi[1].argomenti[1]))),
             "qui serve una condizione"),
        ]:
            with self.subTest(campo=campo), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(modifica(programma, **{campo: valore}))

    def test_un_ipotesi_per_arco_anche_con_varianti_e_risultati_di_larghezza_diversa(self):
        programma = leggi(CONSEGNA)
        formule = dimostra(programma)
        self.assertEqual(formule.count("Misura ricorsiva non decrescente"), 2)
        self.assertEqual(formule.count("cambia la guardia o il parametro"), 2)
        self.assertEqual(formule.count("cambia il risultato alla parola"), 6)
        for contesto in formule.split("(reset)"):
            for obbligo in ("Precondizione di", "Misura ricorsiva non decrescente"):
                self.assertEqual(contesto.count(obbligo), 1)
                self.assertLess(contesto.index(obbligo), contesto.index("(assert (=>"))
        risposte = subprocess.check_output(["z3", "-in", "-smt2"], input=formule,
                                           text=True, timeout=10)
        self.assertEqual(risposte.splitlines(), ["unsat"] * formule.count("(check-sat)"))

    def test_anche_la_sola_seconda_proiezione_esige_dominio_e_discesa(self):
        testo = STATO.replace("calcola(n - 1).indice + 1, pronto: vero",
                              "n, pronto: calcola(n - 1).pronto o n == 1")
        dimostra(leggi(testo))
        for prima, dopo, causa in [
            ("calcola(n - 1)", "calcola(n)", "Misura ricorsiva non decrescente"),
            ("calcola(n - 1)", "calcola(n - 2)", "Precondizione di calcola.*n = 1"),
            ("n == 1", "n == 2", "Garanzia violata.*n = 1"),
            ("pronto: falso", "pronto: vero", "Garanzia violata.*n = 0"),
        ]:
            with self.subTest(dopo=dopo), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(leggi(testo.replace(prima, dopo)))

    def test_induzione_reciproca_sui_dati_della_destinazione(self):
        for prima, dopo, causa in [
            ("dato.passi - 1", "dato.passi", "Misura ricorsiva non decrescente"),
            ("dato.passi - 1", "dato.passi - 2", "Precondizione di inoltra"),
            ("p.passi }", "0 }", "Funzione inoltra.*Misura ricorsiva non decrescente"),
            ("p.passi >= 0", "p.passi > 0", "Precondizione di inoltra"),
        ]:
            with self.subTest(dopo=dopo), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(leggi(CONSEGNA.replace(prima, dopo, 1)))

    def test_la_garanzia_di_un_campo_non_anticipa_quella_del_successivo(self):
        with self.assertRaisesRegex(ErroreProva, "Garanzia violata"):
            dimostra(leggi(STATO.replace("pronto: vero", "pronto: falso")))
        con_rischio = "pronto: 9223372036854775807 + n > 0"
        with self.assertRaisesRegex(ErroreProva, "64 bit nel calcolo del risultato"):
            dimostra(leggi(STATO.replace("pronto: vero", con_rischio)))
        # La stessa operazione nel solo caso n == 0 è sicura.
        dimostra(leggi(STATO.replace("pronto: falso", "pronto: 9223372036854775807 + n < 0")))

    def test_la_delega_usa_un_contratto_congiunto_solo_dopo_la_prova_privata(self):
        privata, pubblica = dimostra(leggi(DELEGA)).split("(reset)")
        self.assertEqual(privata.count("Misura ricorsiva non decrescente"), 1)
        self.assertNotIn("Misura ricorsiva", pubblica)
        self.assertEqual(pubblica.count("Precondizione di calcola"), 1)
        self.assertEqual(pubblica.count("misura iniziale di calcola"), 1)
        self.assertLess(pubblica.index("Precondizione di calcola"), pubblica.index("misura iniziale di calcola"))
        for prima, dopo, causa in [
            ("livello < 20", "livello <= 20", "Precondizione di calcola.*livello = 20"),
            ("pronto: falso", "pronto: vero", "Funzione calcola.*Garanzia violata.*n = 0"),
            ("risultato.pronto == (n > 0)", "vero", "Garanzia violata.*livello = "),
        ]:
            with self.subTest(dopo=dopo), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(leggi(DELEGA.replace(prima, dopo)))
        programma = leggi(DELEGA)
        with self.assertRaisesRegex(ErroreProva, "Ingresso incoerente"):
            dimostra(replace(programma, componenti=(programma.corpo,)))

    def test_prova_anche_base_e_passo_dell_ultima_parola(self):
        programma = leggi(STATO)
        piano = programma.sospese
        errato = piano.basi[1]
        for campi, causa in [
            (dict(passi=(piano.passo, errato)), "risultato alla parola 2"),
            (dict(basi=(piano.base, piano.passi[1])), "risultato alla parola 2"),
            (dict(passi=(piano.passo,)), "Componenti"),
            (dict(passi=(piano.passo, piano.passo)), "Tipo errato"),
            (dict(guardia=replace(piano.guardia, op="!=")), "Guardia"),
            (dict(argomenti=((piano.argomenti[0][0].argomenti[0],),)), "cambia la guardia o il parametro"),
            (dict(cornice=48), "Cornice"),
        ]:
            with self.subTest(causa=causa), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(modifica(programma, **campi))

# SPDX-License-Identifier: Apache-2.0
"""Entrambi i sottoalberi devono poter usare il contratto per induzione."""

import subprocess
import unittest

from tale.alberi import MASSIMO_NODI
from tale.dimostra import ErroreProva, dimostra
from tale.modello import Errore, leggi


ALBERO = """
variante Albero[T] { Vuoto, Nodo(Ramo[T]) }
struttura Ramo[T] { primo: Albero[T], dato: T, secondo: Albero[T] }

pubblica funzione conta(dati: Albero[Intero]) restituisce Intero
    richiede { nodi(dati) <= 4096 }
    garantisce { risultato == nodi(dati) }
{
    esamina dati {
        caso Vuoto { 0 }
        caso Nodo(ramo) { conta(ramo.primo) + 1 + conta(ramo.secondo) }
    }
}
"""


class InduzioneAlberi(unittest.TestCase):
    def test_la_misura_esplicita_scende_su_entrambi_i_figli(self):
        def misura(testo):
            return leggi(ALBERO.replace("    garantisce", "    diminuisce { " + testo + " }\n    garantisce"))
        dimostra(misura("2 * nodi(dati)"))
        for testo, diagnosi in [("nodi(dati) - 1", "negativa"), ("42", "non decrescente")]:
            with self.subTest(testo=testo), self.assertRaisesRegex(ErroreProva, diagnosi):
                dimostra(misura(testo))
        with self.assertRaisesRegex(Errore, "misura intera"):
            misura("nodi(dati) > 0")

    def test_il_testimone_deve_stare_nella_memoria_indirizzabile(self):
        clausola = "nodi(dati) <= 4096"
        # La precondizione può calcolare lo spazio di tutte le celle,
        # inclusa la prima foglia, senza rischio per l'ultima misura valida.
        spazio = "(nodi(dati) + 1) * 16 > 0"
        dimostra(leggi(ALBERO.replace(clausola, spazio)))
        fuori = ALBERO.replace(clausola, f"nodi(dati) > {MASSIMO_NODI}")
        with self.assertRaisesRegex(ErroreProva, "Nessun albero"):
            dimostra(leggi(fuori))

    def test_due_figli_distinti_e_una_radice(self):
        # La relazione fra le tre misure è necessaria anche quando il ramo
        # usa i due risultati in ordine inverso e la testa non è presente.
        differenza = "(nodi(dati) - nodi(ramo.primo) - nodi(ramo.secondo))"
        testo = ALBERO.replace(", dato: T", "").replace(" + 1 + ", f" + {differenza} + ")
        testo = testo.replace("conta(ramo.primo) +", "conta(ramo.secondo) +")
        testo = testo.replace("+ conta(ramo.secondo)", "+ conta(ramo.primo)")
        formule = dimostra(leggi(testo))
        for lato in ("sinistro", "destro"):
            discesa = formule.index(f"Misura non decrescente nel figlio {lato}")
            dominio = formule.index(f"Precondizione violata sul figlio {lato}")
            self.assertLess(discesa, dominio)
            self.assertLess(dominio, formule.index("Garanzia violata"))
        risposte = subprocess.check_output(["z3", "-in", "-smt2"], input=formule,
                                           text=True, timeout=10)
        self.assertEqual(risposte.splitlines(), ["unsat"] * formule.count("(check-sat)"))

    def test_il_requisito_del_padre_non_basta_per_i_figli(self):
        # Con due nodi sono possibili entrambi gli sbilanciamenti (1,0) e
        # (0,1). Un figlio di misura 1 non è ammesso dal dominio discontinuo.
        fonte = ALBERO.replace("nodi(dati) <= 4096", "nodi(dati) == 0 o nodi(dati) == 2")
        with self.assertRaisesRegex(ErroreProva, "Precondizione violata sul figlio"):
            dimostra(leggi(fonte))
        # Una garanzia impossibile non giustifica il primo richiamo.
        falsa = fonte.replace("risultato == nodi(dati)", "risultato != risultato")
        with self.assertRaisesRegex(ErroreProva, "Precondizione violata sul figlio"):
            dimostra(leggi(falsa))

    def test_base_passo_lemmi_e_contratto(self):
        for prima, dopo, causa in [
            ("Vuoto { 0 }", "Vuoto { 1 }", "Garanzia violata.*nodi.* = 0"),
            ("ramo.primo", "ramo.secondo", "Garanzia violata"),
            (" + 1 + ", " + 2 + ", "Garanzia violata"),
            ("risultato == nodi(dati)", "risultato != risultato", "Garanzia violata"),
            ("nodi(dati) <= 4096", "nodi(dati) < 0", "Nessun albero"),
        ]:
            with self.subTest(dopo=dopo), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(leggi(ALBERO.replace(prima, dopo)))
        fonte = ALBERO.replace("\n{\n", "\n    dimostra { risultato > nodi(dati) }\n{\n")
        with self.assertRaisesRegex(ErroreProva, "Passo di prova falso"):
            dimostra(leggi(fonte))

    def test_rischi_solo_lungo_il_percorso_effettivo(self):
        minimo = "-9223372036854775808"
        protetto = f"se ramo.dato == {minimo} {{ 1 }} altrimenti {{ 1 + 0 * (ramo.dato - 1) }}"
        dimostra(leggi(ALBERO.replace(" + 1 + ", " + " + protetto + " + ")))
        for prima, dopo, causa in [
            (" + 1 + ", " + 1 + 0 * (ramo.dato - 1) + ", "64 bit dopo le chiamate"),
            ("Vuoto { 0 }", "Vuoto { 0 * (9223372036854775807 + 1) }", "64 bit nel caso"),
            ("nodi(dati) <= 4096", "nodi(dati) + 9223372036854775807 > 0", "64 bit nella precondizione"),
        ]:
            with self.subTest(dopo=dopo), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(leggi(ALBERO.replace(prima, dopo)))

    def test_richiamo_solo_su_un_figlio_diretto(self):
        for prima, dopo in [
            ("ramo.primo", "dati"),
            ("ramo.primo", "ramo.dato"),
            ("ramo.primo", "ramo.ignoto"),
            ("caso Vuoto { 0 }", ""),
            ("caso Vuoto { 0 }", "caso Vuoto { conta(dati) }"),
            ("caso Nodo(ramo)", "caso Nodo"),
            ("primo: Albero[T]", "primo: Albero[Logico]"),
            ("dato: T", "dato: Logico"),
            ("dato: T", "dato: T, peso: Intero"),
            ("risultato == nodi(dati)", "risultato == conta(dati)"),
        ]:
            with self.subTest(dopo=dopo), self.assertRaises(Errore):
                leggi(ALBERO.replace(prima, dopo))

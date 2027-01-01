# SPDX-License-Identifier: Apache-2.0
"""Gli indici si misurano sulla vista corrente anche quando passano fra funzioni."""

import unittest
from unittest.mock import patch

from tale.dimostra import ErroreProva, dimostra
from tale.modello import Errore, leggi
from tale.indici import calcola


PARTE = """
funzione parte(dati: Vista, i: Intero) restituisce Vista
{
    osserva dati[i, i + 1]
}
"""


def programma(corpo):
    return f"""pubblica funzione prova(n: Intero) restituisce Intero
    richiede {{ 0 <= n e n <= 1 }}
    garantisce {{ risultato == n }}
{{
    sia dati = spazio(4)
    {corpo.strip()}
}}
"""


class IndiciViste(unittest.TestCase):
    def test_il_parametro_si_specializza_a_ogni_chiamata(self):
        testo = programma("""
    scrivi dati[2] = n
    scrivi dati[3] = 1 - n
    sia primo = parte(dati, 1 + 1)
    sia secondo = parte(dati, 3)
    primo[0] + secondo[0] - (1 - n)
    """) + PARTE
        dimostra(leggi(testo))
        with self.assertRaisesRegex(Errore, "fuori dai limiti"):
            leggi(testo.replace("parte(dati, 3)", "parte(dati, 3 + 1)"))
        with self.assertRaisesRegex(Errore, "inizializzato"):
            leggi(testo.replace("parte(dati, 1 + 1)", "parte(dati, 1)"))

    def test_gli_indici_delle_viste_nidificate_sono_relativi_alla_madre(self):
        testo = programma("""
    sia inizio = 1 + 1
    sia fascia = modifica dati[inizio - 1, 2 * inizio]
    sia coda = modifica fascia[inizio - 1, inizio + 1]
    scrivi coda[inizio - 1] = n
    dati[1 + inizio]
    """)
        dimostra(leggi(testo))
        for prima, dopo in (("inizio + 1", "inizio + 2"), ("coda[inizio - 1]", "coda[inizio]")):
            with self.subTest(dopo=dopo), self.assertRaisesRegex(Errore, "fuori dai limiti"):
                leggi(testo.replace(prima, dopo))

    def test_una_sola_posizione_in_comune_basta_a_vietare_la_scrittura(self):
        testo = programma("""
    scrivi dati[2] = n
    sia campione = parte(dati, 2)
    scrivi dati[1 + 2] = 0
    campione[0]
    """) + PARTE
        dimostra(leggi(testo))
        with self.assertRaisesRegex(Errore, "conflitto.*ultimo uso"):
            leggi(testo.replace("1 + 2", "1 + 1"))

    def test_il_rientro_nel_limite_non_cancella_un_superamento_intermedio(self):
        testo = programma("""
    scrivi dati[0] = n
    dati[9223372036854775807 + 1 - 1 - 9223372036854775807]
    """)
        with self.assertRaisesRegex(Errore, "64 bit"):
            leggi(testo)

    def test_la_garanzia_copre_entrambi_gli_indici_della_vista_restituita(self):
        testo = programma("""
    scrivi dati[1] = 0
    scrivi dati[2] = 1
    sia fascia = osserva dati[1, 3]
    sia campione = parte(fascia, n)
    campione[0]
    """) + PARTE
        dimostra(leggi(testo))
        with self.assertRaisesRegex(ErroreProva, "n = 1"):
            dimostra(leggi(testo.replace("risultato == n", "risultato == 0")))
        # Il blocco contiene anche il byte 3, ma la fascia termina prima.
        with self.assertRaisesRegex(Errore, "fuori dai limiti"):
            dimostra(leggi(testo.replace("n <= 1", "n <= 2")))

    def test_la_scrittura_attraverso_un_indice_variabile_raggiunge_il_byte_giusto(self):
        testo = programma("""
    sia posto = n + 1
    scrivi dati[posto] = n
    dati[1 + n]
    """)
        dimostra(leggi(testo))
        with self.assertRaisesRegex(Errore, "inizializzato"):
            dimostra(leggi(testo.replace("dati[1 + n]", "dati[2 - n]")))

    def test_il_conflitto_puo_riguardare_solo_l_ultimo_indice_ammesso(self):
        testo = programma("""
    scrivi dati[1] = 0
    scrivi dati[2] = 1
    sia campione = parte(dati, 1 + n)
    scrivi dati[3] = 0
    campione[0]
    """) + PARTE
        dimostra(leggi(testo))
        with self.assertRaisesRegex(Errore, "conflitto.*ultimo uso.*n = 1"):
            leggi(testo.replace("scrivi dati[3]", "scrivi dati[2]"))

    def test_anche_due_indici_validi_possono_indicare_il_byte_sbagliato(self):
        testo = programma("""
    scrivi dati[0] = 0
    scrivi dati[1] = 0
    dati[1 - n]
    """).replace("risultato == n", "risultato == 0")
        dimostra(leggi(testo))
        # Il valore e la garanzia sono identici anche scegliendo sempre il primo.
        def alterato(nodo, ingressi):
            valore = calcola(nodo, ingressi)
            return 0 if nodo.op == "-" else valore

        with patch("tale.blocchi.calcola", side_effect=alterato):
            errato = leggi(testo)
        with self.assertRaisesRegex(ErroreProva, "Specializzazione errata"):
            dimostra(errato)

    def test_due_coordinate_con_limiti_invertiti_e_stretti(self):
        testo = programma("""
    sia posto = 2 * n + colonna
    scrivi dati[posto] = n
    dati[posto]
    """).replace("prova(n: Intero)", "prova(n: Intero, colonna: Intero)").replace(
            "n <= 1", "n <= 1 e 2 > colonna e colonna > -1")
        dati = leggi(testo)
        self.assertEqual(len(dati.memoria.percorsi), 4)
        dimostra(dati)
        with self.assertRaisesRegex(Errore, "n = 1, colonna = 2"):
            leggi(testo.replace("2 > colonna", "3 > colonna"))

    def test_il_limite_di_percorsi_comprende_indici_e_bivi(self):
        testo = programma("""
    sia blocco = spazio(64)
    scrivi blocco[n] = n
    blocco[n]
    """).replace("n <= 1", "n <= 63")
        self.assertEqual(len(leggi(testo).memoria.percorsi), 64)
        with self.assertRaisesRegex(Errore, "64 percorsi"):
            leggi(testo.replace("    blocco[n]\n", "    se n == 0 { 0 } altrimenti { blocco[n] }\n"))
        for variante in ("n <= 64", "n < 9223372036854775807", "n >= 0"):
            with self.subTest(limite=variante), self.assertRaisesRegex(Errore, "64 valori"):
                leggi(testo.replace("n <= 63", variante))

    def test_il_risolutore_controlla_che_la_specializzazione_copra_tutti_gli_ingressi(self):
        testo = programma("""
    scrivi dati[0] = 0
    scrivi dati[1] = 1
    dati[n]
    """)
        dimostra(leggi(testo))
        # La garanzia sarebbe ancora vera sul solo caso rimasto.
        with patch("tale.blocchi.valori_ammessi", return_value=range(1)):
            incompleto = leggi(testo)
        with self.assertRaisesRegex(ErroreProva, "Copertura.*n = 1"):
            dimostra(incompleto)

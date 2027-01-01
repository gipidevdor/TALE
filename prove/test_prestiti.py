# SPDX-License-Identifier: Apache-2.0
"""Prestiti locali. Ogni traccia descrive un solo percorso della funzione."""

import unittest

from tale.dimostra import dimostra
from tale.modello import Errore, _Parola, leggi
from tale.prestiti import Evento, controlla


def percorso(*operazioni):
    return tuple(Evento(op, _Parola(op, riga, 3), *dati)
                 for riga, (op, *dati) in enumerate(operazioni, 1))


DATI = ("spazio", "dati", "", 0, 8)
SPOSTA = ("sposta", "nuovo", "dati")
LETTURA = ("osserva", "lettere", "dati", 0, 4)
SCRITTURA = ("modifica", "cifre", "dati", 4, 8)

SCELTA = """
pubblica funzione scegli(n: Intero) restituisce Intero
    richiede { n >= 0 e n <= 255 }
    garantisce { risultato == n }
{
    sia dati = spazio(2)
    scrivi dati[0] = n
    sia v = osserva dati[0, 1]
    se n == 0 {
        sia altro = sposta dati
        altro[0]
    } altrimenti {
        v[0]
    }
}
"""


class Prestiti(unittest.TestCase):
    def test_il_ramo_che_sposta_il_blocco_non_usa_piu_la_vista(self):
        dimostra(leggi(SCELTA))
        with self.assertRaisesRegex(Errore, "spostare «dati».*prestito «v».*ultimo uso"):
            leggi(SCELTA.replace("altro[0]", "altro[0] + v[0]"))

    def test_intervalli_adiacenti_e_sovrapposizione_di_un_solo_byte(self):
        passi = (
            ("scrivi", "dati", "", 3, 4), LETTURA, SCRITTURA,
            ("scrivi", "cifre", "", 0, 1), ("leggi", "lettere", "", 3, 4),
            ("leggi", "dati", "", 4, 5),
        )
        controlla(percorso(DATI, *passi))
        sovrapposta = ("modifica", "cifre", "dati", 3, 8)
        with self.assertRaisesRegex(Errore, "Riga 4, colonna 3.*conflitto.*lettere.*riga 3.*riga 6"):
            controlla(percorso(DATI, *passi[:2], sovrapposta, *passi[3:]))

    def test_permessi_compatibili_sulla_stessa_regione(self):
        iniziali = (DATI, ("scrivi", "dati", "", 1, 2), LETTURA)
        usi = (("leggi", "dati", "", 1, 2), ("leggi", "lettere", "", 1, 2))
        controlla(percorso(*iniziali, ("osserva", "altra", "dati", 1, 3),
                           *usi, ("leggi", "altra", "", 0, 1)))
        for evento in [("modifica", "altra", "dati", 1, 3), ("scrivi", "dati", "", 1, 2)]:
            with self.subTest(evento=evento), self.assertRaisesRegex(Errore, "conflitto.*lettere"):
                controlla(percorso(*iniziali, evento, *usi))
        for evento in [("modifica", "altra", "lettere", 1, 2), ("scrivi", "lettere", "", 1, 2)]:
            with self.subTest(evento=evento), self.assertRaisesRegex(Errore, "sola lettura"):
                controlla(percorso(*iniziali, evento))

    def test_la_scrittura_esclusiva_esclude_anche_le_letture_esterne(self):
        primi = (DATI, ("scrivi", "dati", "", 4, 5), SCRITTURA)
        for evento in [("leggi", "dati", "", 4, 5), ("scrivi", "dati", "", 4, 5),
                       ("modifica", "altra", "dati", 4, 5), ("osserva", "altra", "dati", 4, 5)]:
            with self.subTest(evento=evento), self.assertRaisesRegex(Errore, "conflitto.*cifre"):
                controlla(percorso(*primi, evento, ("leggi", "cifre", "", 0, 1)))

    def test_una_derivata_sospende_solo_gli_accessi_incompatibili_della_madre(self):
        primi = (DATI, SCRITTURA, ("modifica", "coppia", "cifre", 1, 3),
                 ("scrivi", "coppia", "", 1, 2), ("osserva", "unita", "coppia", 1, 2))
        ultimi = (("leggi", "unita", "", 0, 1), ("scrivi", "dati", "", 6, 7))
        controlla(percorso(*primi, ("scrivi", "cifre", "", 0, 1), *ultimi))
        for accesso in [("scrivi", "cifre", "", 2, 3), ("leggi", "cifre", "", 2, 3),
                        ("scrivi", "coppia", "", 1, 2), ("scrivi", "dati", "", 6, 7)]:
            with self.subTest(accesso=accesso), self.assertRaisesRegex(Errore, "conflitto"):
                controlla(percorso(*primi, accesso, *ultimi))
        with self.assertRaisesRegex(Errore, "scade.*riga 7"):
            controlla(percorso(*primi, ("scade", "cifre"), *ultimi))

    def test_il_trasferimento_conserva_solo_i_byte_inizializzati(self):
        primi = (DATI, SCRITTURA, ("scrivi", "cifre", "", 1, 2), SPOSTA,
                 ("scade", "cifre"), ("sposta", "ultimo", "nuovo"))
        controlla(percorso(*primi, ("leggi", "ultimo", "", 5, 6), ("rilascia", "ultimo")))
        for nome in ("dati", "nuovo"):
            for evento in [("leggi", nome, "", 5, 6), ("rilascia", nome), ("sposta", "terzo", nome)]:
                with self.subTest(evento=evento), self.assertRaisesRegex(Errore, "spostato"):
                    controlla(percorso(*primi, evento))
        with self.assertRaisesRegex(Errore, "byte 4.*non è inizializzato"):
            controlla(percorso(*primi, ("leggi", "ultimo", "", 4, 5)))

    def test_un_uso_futuro_nega_il_trasferimento_solo_sul_percorso_che_lo_contiene(self):
        primi = (DATI, ("scrivi", "dati", "", 0, 1), LETTURA)
        termina = (("scade", "lettere"), ("rilascia", "nuovo"))
        controlla(percorso(*primi, SPOSTA, *termina))
        with self.assertRaisesRegex(Errore, "Riga 4.*spostare.*lettere.*riga 3.*riga 5"):
            controlla(percorso(*primi, SPOSTA, ("leggi", "lettere", "", 0, 1), *termina))
        with self.assertRaisesRegex(Errore, "rilasciare.*lettere"):
            controlla(percorso(*primi, ("rilascia", "dati"), ("leggi", "lettere", "", 0, 1)))

    def test_intervalli_vuoti_e_limiti_relativi(self):
        for capienza in (0, 4097):
            with self.subTest(capienza=capienza), self.assertRaisesRegex(Errore, "da 1 a 4096 byte"):
                controlla(percorso(("spazio", "dati", "", 0, capienza)))
        controlla(percorso(DATI, SCRITTURA, ("modifica", "vuota", "dati", 5, 5),
                           ("scrivi", "cifre", "", 1, 2)))
        for evento in [("osserva", "v", "cifre", -1, 2), ("modifica", "v", "cifre", 3, 2),
                       ("osserva", "v", "cifre", 0, 5), ("scrivi", "cifre", "", 4, 5)]:
            with self.subTest(evento=evento), self.assertRaisesRegex(Errore, "fuori dai limiti"):
                controlla(percorso(DATI, SCRITTURA, evento))
        with self.assertRaisesRegex(Errore, "fuori dai limiti"):
            controlla(percorso(DATI, ("osserva", "vuota", "dati", 8, 8), ("leggi", "vuota", "", 0, 1)))

    def test_solo_il_proprietario_corrente_puo_rilasciare_il_blocco(self):
        for evento, diagnosi in [
            (("rilascia", "ignoto"), "non esiste"),
            (("rilascia", "cifre"), "proprietario"),
            (("sposta", "altro", "cifre"), "proprietario"),
            (("scade", "dati"), "serve una vista"),
            (("spazio", "dati", "", 0, 1), "nome nuovo"),
        ]:
            with self.subTest(evento=evento), self.assertRaisesRegex(Errore, diagnosi):
                controlla(percorso(DATI, SCRITTURA, evento))
        with self.assertRaisesRegex(Errore, "rilasciato"):
            controlla(percorso(DATI, ("rilascia", "dati"), ("rilascia", "dati")))

    def test_due_blocchi_con_gli_stessi_indici_sono_indipendenti(self):
        altri = ("spazio", "altri", "", 0, 8)
        attivi = (DATI, altri, SCRITTURA, ("scrivi", "altri", "", 4, 5))
        controlla(percorso(*attivi, ("scrivi", "cifre", "", 0, 1)))
        with self.assertRaisesRegex(Errore, "non è inizializzato"):
            controlla(percorso(*attivi, ("leggi", "cifre", "", 0, 1)))

# SPDX-License-Identifier: Apache-2.0
"""Una chiamata applica gli effetti del corpo, mentre i contratti osservano soltanto."""

import unittest
from pathlib import Path

from tale.dimostra import ErroreProva, dimostra
from tale.modello import Errore, leggi


CONTRATTO = """
pubblica funzione prova(n: Intero) restituisce Intero
    garantisce { risultato == 7 }
{
    sia dati = spazio(1)
    leggi(dati)
}

funzione leggi(d: Vista modificabile) restituisce Intero
    richiede { inizializza(d) == 7 }
{
    d[0]
}

funzione inizializza(m: Vista modificabile) restituisce Intero
{
    scrivi m[0] = 7
    m[0]
}
"""

ARGOMENTO = """
pubblica funzione prova(n: Intero) restituisce Intero
    garantisce { risultato == 7 }
{
    sia dati = spazio(1)
    scrivi dati[0] = 7
    leggi(dati, n)
}
funzione leggi(d: Vista, k: Intero) restituisce Intero
{
    d[0]
}
"""

AMBITO = """
pubblica funzione prova(n: Intero) restituisce Intero
    richiede { 0 <= n e n <= 255 }
    garantisce { risultato == n }
{
    sia dati = spazio(1)
    scrivi dati[0] = n
    leggi(dati, 0)
}
funzione leggi(d: Vista, k: Intero) restituisce Intero
    richiede { k == 0 }
    garantisce { risultato == d[0] }
{
    d[0]
}
"""

ORDINE = """
pubblica funzione prova(n: Intero) restituisce Intero
    richiede { 0 <= n e n <= 6 }
    garantisce { risultato == 100 * n + 10 * (n + 1) + (n + 3) }
{
    sia dati = spazio(1)
    scrivi dati[0] = n
    unisci(dati, avanza(dati, 1), avanza(dati, 2))
}
funzione unisci(d: Vista, primo: Intero, secondo: Intero) restituisce Intero
{
    100 * primo + 10 * secondo + d[0]
}

funzione avanza(m: Vista modificabile, passo: Intero) restituisce Intero
{
    sia prima = m[0]
    scrivi m[0] = prima + passo
    prima
}
"""

FASCE = """
pubblica funzione copia(n: Intero) restituisce Intero
    richiede { 0 <= n e n <= 255 }
    garantisce { risultato == n }
{
    sia dati = spazio(4)
    scrivi dati[1] = n
    sia primo = osserva dati[0, 2]
    sia secondo = modifica dati[2, 4]
    trasferisci(primo, secondo)
}

funzione trasferisci(sorgente: Vista, termine: Vista modificabile) restituisce Intero
{
    scrivi termine[0] = sorgente[1]
    termine[0]
}
"""


class EffettiViste(unittest.TestCase):
    def test_le_viste_temporanee_durano_anche_durante_la_garanzia(self):
        testo = (Path(__file__).resolve().parents[1] / "esempi/viste.tale").read_text(encoding="utf-8")
        prima, resto = testo.split("    sia fascia =", 1)
        _, dopo = resto.split("    scrivi dati[2]", 1)
        testo = prima + "    sia originale = leggi(campiona(dati, tono))\n    scrivi dati[2]" + dopo
        testo += """
funzione campiona(blocco: Vista modificabile, n: Intero) restituisce Vista
    garantisce { risultato[0] == n }
{
    parte(cambia(blocco, n))
}
"""
        dimostra(leggi(testo))
        with self.assertRaisesRegex(ErroreProva, "Garanzia di campiona"):
            dimostra(leggi(testo.replace("risultato[0] == n", "risultato[0] == n + 1")))

    def test_il_prestito_di_ritorno_mantiene_solo_il_secondo_parametro(self):
        testo = FASCE.replace("trasferisci(primo, secondo)", """sia fetta = scegli(primo, secondo)
    scrivi dati[0] = 7
    fetta[0]""").replace("funzione trasferisci", "funzione scegli").replace(
            "restituisce Intero\n{\n    scrivi termine", "restituisce Vista\n{\n    scrivi termine"
        ).replace("    termine[0]\n}", "    termine\n}")
        dimostra(leggi(testo))
        with self.assertRaisesRegex(Errore, "ultimo uso"):
            leggi(testo.replace("scrivi dati[0] = 7", "scrivi dati[2] = 7"))

    def test_il_contratto_non_inizializza_il_byte_che_deve_proteggere(self):
        # La stessa scrittura è ammessa nel corpo, prima della lettura.
        corpo = CONTRATTO.replace("    richiede { inizializza(d) == 7 }\n", "")
        dimostra(leggi(corpo.replace("    d[0]", "    inizializza(d)")))
        for fase in ("richiede", "garantisce"):
            testo = CONTRATTO.replace("richiede", fase)
            if fase == "garantisce":
                testo = testo.replace("    d[0]", "    7")
            with self.subTest(fase=fase), self.assertRaisesRegex(Errore, "contratto.*puro"):
                leggi(testo)

    def test_anche_un_ramo_del_contratto_deve_essere_privo_di_scritture(self):
        sorgente, _ = CONTRATTO.split("funzione inizializza")
        condizione = """se vero {
        scrivi d[0] = 7
        vero
    } altrimenti {
        scrivi d[0] = 7
        vero
    }"""
        with self.assertRaisesRegex(Errore, "contratto.*puro"):
            leggi(sorgente.replace("inizializza(d) == 7", condizione))

    def test_un_parametro_inutilizzato_richiede_comunque_un_intero_valido(self):
        dimostra(leggi(ARGOMENTO))
        with self.assertRaisesRegex(Errore, "intero"):
            leggi(ARGOMENTO.replace("leggi(dati, n)", "leggi(dati, n == n)"))
        with self.assertRaisesRegex(ErroreProva, "64 bit"):
            dimostra(leggi(ARGOMENTO.replace("leggi(dati, n)", "leggi(dati, 9223372036854775807 + 1)")))

    def test_una_costante_non_puo_sostituire_un_parametro_nella_garanzia(self):
        with self.assertRaisesRegex(Errore, "«k».*costante"):
            leggi("costante k: Intero = 0\n" + AMBITO)

    def test_la_privata_non_cattura_il_parametro_pubblico(self):
        dimostra(leggi(AMBITO))
        for prima, dopo in [
            ("k == 0", "n == n"),
            ("risultato == d[0]", "risultato == n"),
            ("    d[0]\n}", "    n\n}"),
        ]:
            with self.subTest(dopo=dopo), self.assertRaisesRegex(Errore, "«n».*funzione privata"):
                leggi(AMBITO.replace(prima, dopo))

    def test_gli_argomenti_scalari_osservano_le_scritture_da_sinistra_a_destra(self):
        # Il primo incremento restituisce n, il secondo n + 1. Il prestito
        # di sola lettura di unisci si apre sul dato finale n + 3.
        dimostra(leggi(ORDINE))
        prima = "avanza(dati, 1), avanza(dati, 2)"
        dopo = "avanza(dati, 2), avanza(dati, 1)"
        with self.assertRaisesRegex(ErroreProva, "Garanzia violata"):
            dimostra(leggi(ORDINE.replace(prima, dopo)))

    def test_i_parametri_di_vista_si_confrontano_sui_byte_del_blocco_comune(self):
        dimostra(leggi(FASCE))
        for testo in (FASCE.replace("dati[2, 4]", "dati[1, 4]"),
                      FASCE.replace("trasferisci(primo, secondo)", "trasferisci(dati, dati)")):
            with self.subTest(testo=testo), self.assertRaisesRegex(Errore, "sovrappongono.*trasferisci"):
                leggi(testo)

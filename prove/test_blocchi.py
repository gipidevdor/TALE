# SPDX-License-Identifier: Apache-2.0
"""Dal permesso sul sorgente all'equivalenza con il valore scalare."""

from dataclasses import replace
import unittest

from tale.dimostra import ErroreProva, dimostra
from tale.modello import Errore, leggi


def fonte(corpo, garanzia="risultato == n"):
    return f"""pubblica funzione prova(n: Intero) restituisce Intero
    richiede {{ n >= 0 e n <= 255 }}
    garantisce {{ {garanzia} }}
{{
    {corpo.strip()}
}}"""


BIVIO = """
    sia dati = spazio(16)
    sia lato = modifica dati[8, 16]
    sia angolo = modifica lato[3, 5]
    sia cifra = se n == 0 { 0 } altrimenti { 1 }
    scrivi angolo[1] = se n == 0 { 0 } altrimenti { n }
    dati[12] + cifra - cifra
"""


class BlocchiLocali(unittest.TestCase):
    def test_salta_la_scrittura_quando_il_primo_confronto_decide(self):
        codice = fonte("""
        sia dati = spazio(1)
        scrivi dati[0] = 0
        se n == 0 o (se n > 0 {
            scrivi dati[0] = n
            vero
        } altrimenti {
            scrivi dati[0] = 256
            falso
        }) { dati[0] } altrimenti { 0 }
        """)
        dimostra(leggi(codice))
        with self.assertRaisesRegex(ErroreProva, "n = 0"):
            dimostra(leggi(codice.replace("n == 0 o", "n != 0 o")))

    def test_una_vista_non_puo_uscire_dal_ramo(self):
        codice = fonte("""
        se n == 0 { 0 } altrimenti {
            sia dati = spazio(1)
            sia vista = osserva dati
            vista
        }
        """)
        with self.assertRaisesRegex(Errore, "ambito"):
            leggi(codice)
        with self.assertRaisesRegex(Errore, "inizializzato"):
            leggi(codice.replace("            vista\n", "            vista[0]\n"))

    def test_indici_di_scrittura_nidificati_preservano_la_vecchia_copia(self):
        programma = leggi(fonte("""
        sia dati = spazio(2)
        sia v = modifica dati
        scrivi v[1] = n
        sia nuova = sposta dati
        scrivi nuova[0] = nuova[1]
        scrivi nuova[1] = 0
        nuova[0]
        """))
        dimostra(programma)

    def test_il_riscontro_ricostruisce_la_base_delle_viste_nidificate(self):
        programma = leggi(fonte(BIVIO))
        dimostra(programma)
        self.assertEqual(len(programma.memoria.percorsi), 4)
        for segno in ("leggi", "scrivi"):
            percorsi = list(programma.memoria.percorsi)
            nonzero = percorsi[-1]
            percorsi[-1] = tuple(replace(e, dato=replace(e.dato, op="numero", argomenti=(), valore=0))
                                 if e.op == segno else e for e in nonzero)
            guasto = replace(programma.memoria, percorsi=tuple(percorsi))
            with self.subTest(segno=segno), self.assertRaisesRegex(ErroreProva, "ultima scrittura"):
                dimostra(replace(programma, memoria=guasto))

    def test_un_byte_inizializzato_solo_in_un_ramo_non_supera_il_bivio(self):
        dati = """
        sia dati = spazio(8)
        se n == 0 { 0 } altrimenti {
            sia lettura = osserva dati
            lettura[0]
        }
        """
        with self.assertRaisesRegex(Errore, "inizializzato"):
            leggi(fonte(dati))
        with self.assertRaisesRegex(Errore, "lettura"):
            leggi(fonte(dati.replace("lettura[0]", "scrivi lettura[0] = n\n            n")))

    def test_una_copia_scalare_sopravvive_al_rilascio_del_blocco_interno(self):
        dati = """
        sia dati = spazio(2)
        scrivi dati[0] = n
        se n == 0 {
            sia locale = spazio(2)
            scrivi locale[1] = dati[0]
            sia parte = osserva locale
            parte[1]
        } altrimenti { dati[0] }
        """
        programma = leggi(fonte(dati))
        dimostra(programma)
        self.assertEqual([[e.nome for e in percorso if e.op == "rilascia"]
                          for percorso in programma.memoria.percorsi], [["locale", "dati"], ["dati"]])
        for nome in ("locale", "parte"):
            with self.subTest(nome=nome), self.assertRaisesRegex(Errore, "ambito"):
                leggi(fonte(dati.replace("parte[1]", nome)))

    def test_una_lettura_copia_il_byte_prima_della_scrittura_successiva(self):
        programma = leggi(fonte("""
        sia dati = spazio(1)
        scrivi dati[0] = n
        sia vista = osserva dati
        sia prima = vista[0]
        scrivi dati[0] = 255 - n
        prima + dati[0]
        """, "risultato == 255"))
        dimostra(programma)

    def test_controlla_capienza_indice_e_intervallo_anche_con_costanti(self):
        dichiarazione = "costante limite: Intero = 4096\n"
        testo = dichiarazione + fonte("""
        sia dati = spazio(limite)
        sia fine = modifica dati[4095, limite]
        scrivi fine[0] = n
        dati[4095]
        """)
        dimostra(leggi(testo))
        for prima, dopo in (("4096", "4097"), ("4096", "0"), ("fine[0]", "fine[1]"),
                            ("4095, limite", "4095, 4097"), ("dati[4095]", "dati[n]")):
            with self.subTest(dopo=dopo), self.assertRaises(Errore):
                leggi(testo.replace(prima, dopo))

    def test_scrittura_morta_richiede_anche_la_prova_aritmetica(self):
        codice = fonte("""
        sia dati = spazio(1)
        scrivi dati[0] = 9223372036854775807 + n - 9223372036854775807
        n
        """)
        with self.assertRaisesRegex(ErroreProva, "64 bit"):
            dimostra(leggi(codice))

    def test_una_funzione_ordinaria_di_nome_spazio_resta_chiamabile(self):
        codice = fonte("sia valore = spazio(n)\n    valore")
        codice += """funzione spazio(x: Intero) restituisce Intero
    garantisce { risultato == x }
{ x }
"""
        dimostra(leggi(codice))

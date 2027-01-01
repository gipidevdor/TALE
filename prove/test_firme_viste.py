# SPDX-License-Identifier: Apache-2.0
"""Le firme private precedono l'espansione senza consumare il corpo pubblico."""

import unittest

from tale.firme_viste import controlla_usi, separa
from tale.modello import Errore, _lessico, leggi


PUBBLICA = """pubblica funzione primo(n: Intero) restituisce Intero
    richiede { 0 <= n e n <= 255 }
    garantisce { risultato == n }
{
    sia dati = spazio(4)
    sia ritaglio = cambia(dati, n)
    leggi(ritaglio)
}
"""

CAMBIA = """funzione cambia(dati: Vista modificabile, n: Intero) restituisce Vista modificabile
    richiede { 0 <= n }
    richiede { n <= 255 }
{
    scrivi dati[0] = n
    modifica dati[0, 1]
}
"""

LEGGI = """funzione leggi(dati: Vista) restituisce Intero
    garantisce { risultato == dati[0] }
{
    se dati[0] == 0 { 0 } altrimenti { dati[0] }
}
"""


def parole(testo):
    return list(_lessico(testo, False))


class FirmeViste(unittest.TestCase):
    def test_il_corpo_conserva_graffe_annidate_righe_e_colonne(self):
        dati = parole(PUBBLICA + CAMBIA + LEGGI)
        resto, viste = separa(dati)
        self.assertEqual(resto[:-1], parole(PUBBLICA)[:-1])
        self.assertIs(resto[-1], dati[-1])
        self.assertEqual(tuple(viste), ("cambia", "leggi"))
        cambio, lettura = viste.values()
        self.assertFalse(cambio.pubblica)
        self.assertEqual(cambio.parametri, (("dati", "Vista modificabile"), ("n", "Intero")))
        self.assertEqual(cambio.ritorno, "Vista modificabile")
        self.assertEqual([[p.testo for p in r] for r in cambio.richiede], [["0", "<=", "n"], ["n", "<=", "255"]])
        self.assertFalse(cambio.garantisce)
        self.assertEqual(lettura.parametri, (("dati", "Vista"),))
        self.assertEqual(lettura.ritorno, "Intero")
        self.assertEqual([p.testo for p in lettura.garantisce[0]], ["risultato", "==", "dati", "[", "0", "]"])
        self.assertEqual(lettura.corpo, dati[-1 - len(lettura.corpo):-1])
        self.assertEqual(lettura.corpo[0].testo, "{")
        self.assertEqual(lettura.corpo[-1].testo, "}")
        self.assertEqual((lettura.corpo[1].riga, lettura.corpo[1].colonna), (19, 5))

    def test_anche_una_privata_anteriore_puo_usare_una_firma_successiva(self):
        parte = "funzione parte(dati: Vista) restituisce Vista { osserva dati[0, 1] }\n"
        lettura = LEGGI.replace("se dati[0] == 0 { 0 } altrimenti { dati[0] }",
                                "sia prima = parte(dati)\n    prima[0]")
        resto, viste = separa(parole(lettura + PUBBLICA + CAMBIA + parte))
        self.assertEqual(resto[0].testo, "pubblica")
        self.assertEqual(viste["parte"].ritorno, "Vista")
        controlla_usi(viste, {"leggi", "cambia", "parte"})
        with self.assertRaisesRegex(Errore, "parte.*non è usata"):
            controlla_usi(viste, {"leggi", "cambia"})

    def test_vista_resta_un_nome_valido_per_un_calcolo_scalare(self):
        scalare = """funzione Vista(modificabile: Intero) restituisce Intero
    garantisce { risultato == modificabile }
{ modificabile }
"""
        testo = scalare + """pubblica funzione primo(n: Intero) restituisce Intero
    garantisce { risultato == n }
{ Vista(n) }
"""
        self.assertEqual(separa(parole(testo)), (parole(testo), {}))
        self.assertEqual(leggi(testo).corpo.valore, "Vista")
        resto, viste = separa(parole(scalare + LEGGI))
        self.assertEqual(tuple(viste), ("leggi",))
        self.assertEqual(resto[:-1], parole(scalare)[:-1])

    def test_firme_rifiutate_prima_di_espandere_i_corpi(self):
        for testo, causa in [
            ("pubblica " + CAMBIA, "privata"),
            ("funzione vuota() restituisce Vista { dato }", "almeno un parametro"),
            (CAMBIA.replace("Vista modificabile, n", "Intero, n"), "almeno un parametro"),
            (CAMBIA.replace("n: Intero", "dati: Intero"), "dati.*già dichiarato"),
            (CAMBIA.replace("n: Intero", "n: Logico"), "Intero, Vista"),
            (CAMBIA.replace("n: Intero", "n: Intero modificabile"), "solo una Vista"),
            (LEGGI.replace("restituisce Intero", "restituisce Logico"), "Intero, Vista"),
            (LEGGI.replace("garantisce", "diminuisce"), "solo.*richiede"),
            (LEGGI.rstrip()[:-1], "manca «}»"),
            (LEGGI + LEGGI, "leggi.*già dichiarata"),
            (PUBBLICA + LEGGI.replace("funzione leggi", "funzione primo"), "primo.*già dichiarata"),
        ]:
            with self.subTest(causa=causa), self.assertRaisesRegex(Errore, causa):
                separa(parole(testo))

    def test_la_durata_non_puo_dipendere_da_un_ciclo_di_espansioni(self):
        prima = "funzione una(d: Vista) restituisce Vista { due(d) }\n"
        seconda = "funzione due(d: Vista) restituisce Vista { una(d) }\n"
        for testo in (prima + seconda, prima.replace("due(d)", "una(d)")):
            with self.assertRaisesRegex(Errore, "ciclico.*una"):
                separa(parole(testo))

    def test_il_limite_di_firme_comprende_quelle_estratte(self):
        private = "".join(f"funzione guarda{i}(d: Vista) restituisce Vista {{ osserva d }}\n"
                          for i in range(16))
        self.assertEqual(len(separa(parole(private))[1]), 16)
        with self.assertRaisesRegex(Errore, "limite di 16 funzioni"):
            separa(parole(PUBBLICA + private))

# SPDX-License-Identifier: Apache-2.0
"""Il credito di una vista attraversa il ritorno solo tramite il parametro indicato."""

from dataclasses import replace
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from tale.dimostra import ErroreProva, _risolvi
from tale.durate import Attestazione, _modello, piano_durate
from tale.prestiti import Evento, controlla


def passi(*voci):
    return tuple(Evento(op, SimpleNamespace(riga=i, colonna=4), *valori)
                 for i, (op, *valori) in enumerate(voci, 1))


def cambia(eventi, riga, **campi):
    return (*eventi[:riga - 1], replace(eventi[riga - 1], **campi), *eventi[riga:])


def ritorno(firma):
    """Sostituisci entrambe le attestazioni: il controllo di coppia, da solo, non basta."""
    return passi(("spazio", "area", "", 0, 7),
                 ("modifica", "corpo", "area", 1, 7),
                 ("modifica", "$1$a", "corpo", 0, 6, firma),
                 ("modifica", "$1$madre", "$1$a", 1, 6),
                 ("modifica", "$1$fetta", "$1$madre", 2, 4),
                 ("scade", "$1$fetta"), ("scade", "$1$madre"), ("scade", "$1$a"),
                 ("modifica", "presa", "corpo", 3, 5, firma),
                 ("scrivi", "corpo", "", 0, 1),  # fuori dalla vista riaperta
                 ("scrivi", "presa", "", 0, 1),
                 ("scade", "presa"), ("scade", "corpo"), ("rilascia", "area"))


FIRMA = Attestazione("taglio", "modifica", "modifica", "corpo", "$1$a", "$1$fetta", "presa")


class Durate(unittest.TestCase):
    def accetta(self, eventi):
        controlla(eventi)
        piano = piano_durate(eventi)
        self.assertEqual(piano.count("(check-sat)"), 1)
        self.assertEqual(_risolvi(piano), "unsat")
        return piano

    def rifiuta(self, eventi):
        with self.assertRaises(ErroreProva):
            piano_durate(eventi)

    def test_il_formale_e_scaduto_ma_la_porzione_riaperta_ha_gli_stessi_estremi(self):
        originale = ritorno(FIRMA)
        self.accetta(originale)
        for i, alterazione in ((3, dict(inizio=1)), (5, dict(inizio=1)),
                               (9, dict(inizio=2)), (9, dict(fine=6)), (9, dict(origine="area")),
                               (9, dict(op="osserva")), (3, dict(dato="taglio")), (9, dict(dato=None))):
            with self.subTest(riga=i, campi=alterazione):
                self.rifiuta(cambia(originale, i, **alterazione))

    def test_due_formali_con_lo_stesso_indirizzo_non_sono_intercambiabili(self):
        firma = Attestazione("leggiDue", "osserva", "osserva", "area", "$1$x", "$1$prodotta", "esito")
        validi = passi(("spazio", "area", "", 0, 3), ("scrivi", "area", "", 1, 2),
                       ("osserva", "$1$x", "area", 0, 3, firma),
                       ("osserva", "$1$y", "area", 0, 3, "leggiDue"),
                       ("osserva", "$1$prodotta", "$1$x", 1, 2),
                       ("scade", "$1$prodotta"), ("scade", "$1$y"), ("scade", "$1$x"),
                       ("osserva", "esito", "area", 1, 2, firma),
                       ("leggi", "esito", "", 0, 1), ("scade", "esito"), ("rilascia", "area"))
        self.accetta(validi)
        self.rifiuta(cambia(validi, 4, dato="altraFunzione"))
        self.rifiuta(cambia(validi, 10, inizio=1, fine=2))
        mutante = cambia(validi, 5, origine="$1$y")
        controlla(mutante)  # La storia puramente locale è identica.
        self.rifiuta(mutante)
        ipotesi = _modello(mutante).split("(check-sat)")[0]
        self.assertEqual(_risolvi(ipotesi + "(assert (= parametro 3))\n(check-sat)"), "sat")
        self.assertEqual(_risolvi(ipotesi + "(assert (distinct parametro 3))\n(check-sat)"), "unsat")

    def test_due_cessioni_non_autorizzano_la_chiusura_anticipata_del_terzo_nome(self):
        traccia = passi(("spazio", "p", "", 0, 3), ("scrivi", "p", "", 0, 1),
                        ("sposta", "q", "p"), ("sposta", "ultimo", "q"),
                        ("osserva", "$1$d", "ultimo", 0, 3, "leggi"),
                        ("leggi", "$1$d", "", 0, 1), ("scade", "$1$d"), ("rilascia", "ultimo"))
        self.accetta(traccia)
        self.rifiuta((*traccia[:5], traccia[7], traccia[5], traccia[6]))
        self.rifiuta(cambia(traccia, 4, origine="p"))
        self.rifiuta(cambia(traccia, 8, nome="q"))
        self.rifiuta((*traccia, traccia[7]))
        self.rifiuta(traccia[:-1])

    def test_un_proprietario_locale_e_una_sua_vista_non_possono_uscire(self):
        formato = Attestazione("prendi", "osserva", "osserva", "a", "$1$v", "$1$parte", "fuori")
        dati = passi(("spazio", "a", "", 0, 8), ("osserva", "$1$v", "a", 0, 8, formato),
                     ("spazio", "$1$nuovo", "", 0, 8),
                     ("osserva", "$1$parte", "$1$nuovo", 1, 4),
                     ("scade", "$1$parte"), ("rilascia", "$1$nuovo"), ("scade", "$1$v"),
                     ("osserva", "fuori", "a", 1, 4, formato), ("scade", "fuori"), ("rilascia", "a"))
        controlla(dati)
        self.rifiuta(dati)
        falso = replace(formato, prodotta="$1$nuovo")
        self.rifiuta(cambia(cambia(dati, 2, dato=falso), 8, dato=falso))

    def test_due_chiamate_riaprono_la_vista_senza_tenere_in_vita_i_nomi_privati(self):
        grande = Attestazione("prima", "modifica", "osserva", "a", "$1$n", "$1$m", "r")
        piccola = Attestazione("seconda", "modifica", "modifica", "$1$n", "$2$n", "$2$m", "$1$m")
        traccia = passi(("spazio", "a", "", 0, 8), ("scrivi", "a", "", 1, 2),
                        ("modifica", "$1$n", "a", 0, 8, grande),
                        ("modifica", "$2$n", "$1$n", 0, 8, piccola),
                        ("modifica", "$2$m", "$2$n", 1, 3),
                        ("scade", "$2$m"), ("scade", "$2$n"),
                        ("modifica", "$1$m", "$1$n", 1, 3, piccola),
                        ("scade", "$1$m"), ("scade", "$1$n"),
                        ("osserva", "r", "a", 1, 3, grande),
                        ("osserva", "figlia", "r", 0, 1),
                        ("leggi", "figlia", "", 0, 1),
                        ("sposta", "b", "a"), ("rilascia", "b"), ("scade", "figlia"), ("scade", "r"))
        self.accetta(traccia)
        for indice, modifica in ((4, dict(dato="seconda")), (8, dict(dato=grande)),
                                  (11, dict(dato=replace(grande, funzione="seconda"))),
                                  (13, dict(op="scrivi")), (12, dict(op="modifica"))):
            with self.subTest(fase=indice, campi=modifica):
                self.rifiuta(cambia(traccia, indice, **modifica))
        # Il vecchio proprietario sarebbe consumato fra apertura e lettura.
        self.rifiuta((*traccia[:12], traccia[13], traccia[12], *traccia[14:]))
        self.rifiuta((*traccia[:12], traccia[14], traccia[12], *traccia[15:]))

    def test_la_vista_puo_essere_il_formale_stesso_o_un_intervallo_vuoto(self):
        firma = Attestazione("uguale", "modifica", "osserva", "a", "$1$x", "$1$x", "y")
        for inizio, fine in ((0, 1), (0, 0), (1, 1)):
            dati = passi(("spazio", "a", "", 0, 1),
                         ("modifica", "$1$x", "a", 0, 1, firma), ("scade", "$1$x"),
                         ("osserva", "y", "a", inizio, fine, firma), ("scade", "y"), ("rilascia", "a"))
            if not inizio and fine:
                self.accetta(dati)
            else:
                self.rifiuta(dati)
                vuota = replace(firma, prodotta="$1$fine")
                traccia = passi(("spazio", "a", "", 0, 1),
                                ("modifica", "$1$x", "a", 0, 1, vuota),
                                ("osserva", "$1$fine", "$1$x", inizio, fine),
                                ("scade", "$1$fine"), ("scade", "$1$x"),
                                ("osserva", "y", "a", inizio, fine, vuota),
                                ("scade", "y"), ("rilascia", "a"))
                self.accetta(traccia)

    def test_la_firma_e_il_prestito_prodotto_possono_solo_ridurre_i_permessi(self):
        for modo in ("osserva", "modifica"):
            firma = replace(FIRMA, ingresso=modo)
            dati = cambia(ritorno(firma), 3, op=modo)
            dati = cambia(dati, 5, op="osserva")
            self.rifiuta(dati)
        dati = passi(("spazio", "a", "", 0, 2), ("osserva", "$8$solo", "a", 0, 2, "calcola"),
                     ("scade", "$8$solo"), ("rilascia", "a"))
        self.accetta(dati)
        self.rifiuta(cambia(dati, 2, inizio=1))
        self.rifiuta(cambia(dati, 2, dato=None))
        self.rifiuta(cambia(dati, 2, op="modifica", origine="$8$solo"))

    def test_z3_smaschera_durate_interrotte_e_origini_incoerenti(self):
        modello = self.accetta(ritorno(FIRMA))
        for prima, dopo in (
            ("(= parametro 5) discende4", "(= parametro 5) discende2"),
            ("(+ base2 3)", "(+ base2 2)"),
            ("(< istante 14)", "(< istante 11)"),
            ("(< 8 9 13)", "(< 8 9 9)"),
            ("(= base9 base5)", "(= base9 (+ base5 1))"),
            ("(= blocco2 blocco3 blocco5 blocco9)", "(= blocco2 blocco3 blocco5 42)"),
        ):
            alterato = modello.replace(prima, dopo)
            with self.subTest(alterazione=prima):
                self.assertNotEqual(alterato, modello, prima)
                self.assertEqual(_risolvi(alterato), "sat")

    def test_risultato_non_deciso_blocca_la_riduzione(self):
        for risposta in ("unknown", "", "sat", "unsat\nsat"):
            with self.subTest(risposta=risposta), patch("tale.durate._risolvi", return_value=risposta):
                with self.assertRaises(ErroreProva):
                    piano_durate(ritorno(FIRMA))

# SPDX-License-Identifier: Apache-2.0
"""Confronta la prova sul byte arbitrario con tracce valide e falsificate."""

from dataclasses import replace
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from tale.dimostra import ErroreProva, _risolvi
from tale.memoria_locale import _modello, piano_memoria
from tale.modello import leggi
from tale.prestiti import Evento, controlla


def passi(*istruzioni):
    return tuple(Evento(op, SimpleNamespace(riga=i, colonna=4), *resto)
                 for i, (op, *resto) in enumerate(istruzioni, 1))


def spazio(nome="area", capacita=17):
    return "spazio", nome, "", 0, capacita


def accesso(op, nome, indice):
    return op, nome, "", indice, indice + 1


def chiudi(*viste, nome="area"):
    return (*(("scade", v) for v in viste), ("rilascia", nome))


RAMI = """pubblica funzione chiudi(n: Intero) restituisce Intero
    richiede { 0 <= n e n <= 1 }
    garantisce { risultato == 5 }
{
    sia area = spazio(4)
    sia intera = modifica area[0, 4]
    sia prima = modifica intera[0, 2]
    sia seconda = modifica intera[2, 4]
    scrivi prima[1] = 2
    scrivi seconda[0] = 3
    se n == 0 {
        sia dopo = sposta area
        dopo[1] + dopo[2]
    } altrimenti { prima[1] + seconda[0] }
}
"""


class MemoriaLocale(unittest.TestCase):
    def accetta(self, eventi):
        controlla(eventi)
        piano = piano_memoria(eventi)
        self.assertEqual(piano.count("(check-sat)"), 1)
        self.assertEqual(_risolvi(piano), "unsat")
        return piano

    def rifiuta(self, eventi):
        # Il lettore può sbagliare: porta direttamente al secondo controllo
        # anche la traccia che il controllo ordinario ha già scartato.
        with self.assertRaises(ValueError):
            controlla(eventi)
        with self.assertRaises(ErroreProva):
            piano_memoria(eventi)

    def test_solamente_il_ramo_che_sposta_cambia_il_nome_del_rilascio(self):
        sinistra, destra = leggi(RAMI).memoria.percorsi
        for percorso, titolo in ((sinistra, "dopo"), (destra, "area")):
            with self.subTest(titolo=titolo):
                self.accetta(percorso)
                self.assertEqual([e.nome for e in percorso if e.op == "rilascia"], [titolo])
        # Rimane un uso della vista nel ramo che sposta: gli altri
        # percorsi non possono allungare o accorciare quel prestito.
        for modifica in (dict(nome="prima", inizio=1, fine=2), dict(nome="area")):
            traccia = list(sinistra)
            indice = next(i for i, evento in enumerate(traccia) if evento.op == "leggi")
            traccia[indice] = replace(traccia[indice], **modifica)
            self.rifiuta(tuple(traccia))
        self.accetta(destra)

    def test_il_limite_locale_non_impone_di_inizializzare_tutto_il_blocco(self):
        for capacita in (1, 17, 4096):
            with self.subTest(capacita=capacita):
                traccia = passi(spazio(capacita=capacita),
                                accesso("scrivi", "area", capacita - 1),
                                accesso("leggi", "area", capacita - 1), *chiudi())
                piano = self.accetta(traccia)
                self.assertLess(len(piano), 4600)
                for indice in (-1, capacita):
                    self.rifiuta(passi(spazio(capacita=capacita), accesso("scrivi", "area", indice), *chiudi()))
        for capacita in (0, 4097):
            with self.assertRaises(ErroreProva):
                piano_memoria(passi(spazio(capacita=capacita), *chiudi()))

    def test_sotto_viste_relative_e_due_lettori_sullo_stesso_byte(self):
        traccia = passi(spazio(), ("modifica", "coda", "area", 8, 17),
                        ("modifica", "due", "coda", 7, 9),
                        accesso("scrivi", "due", 1),
                        ("osserva", "primo", "due", 1, 2),
                        ("osserva", "secondo", "due", 1, 2),
                        accesso("leggi", "primo", 0), accesso("leggi", "secondo", 0),
                        accesso("leggi", "area", 16),
                        *chiudi("secondo", "primo", "due", "coda"))
        self.accetta(traccia)
        for i, alterato in ((2, dict(fine=10)), (3, dict(inizio=0, fine=1)),
                            (4, dict(origine="area")), (4, dict(op="modifica")),
                            (6, dict(inizio=0, fine=2)), (7, dict(op="scrivi"))):
            with self.subTest(passo=i):
                self.rifiuta((*traccia[:i], replace(traccia[i], **alterato), *traccia[i + 1:]))

    def test_una_derivata_prolunga_la_madre_solo_fino_al_proprio_ultimo_accesso(self):
        def esempio(i, j):
            return passi(spazio(), ("modifica", "madre", "area", 1, 16),
                         ("modifica", "figlia", "madre", 5, 7),
                         ("modifica", "vicina", "area", i, j),
                         accesso("scrivi", "figlia", 0), accesso("scrivi", "vicina", 0),
                         accesso("scrivi", "area", 1),
                         *chiudi("figlia", "madre", "vicina"))
        self.accetta(esempio(16, 17))
        # La nipote non usa affatto il byte 1 ma la madre lo controlla ancora.
        self.rifiuta(esempio(1, 2))
        self.rifiuta(esempio(15, 17))
        self.rifiuta(esempio(6, 8))
        self.accetta(passi(spazio(), ("modifica", "intera", "area", 0, 17),
                           ("modifica", "sinistra", "intera", 0, 8),
                           ("modifica", "destra", "intera", 8, 17),
                           accesso("scrivi", "sinistra", 7), accesso("scrivi", "destra", 0),
                           accesso("leggi", "intera", 7), accesso("leggi", "intera", 8),
                           *chiudi("sinistra", "destra", "intera")))

    def test_le_viste_vuote_richiedono_un_permesso_anche_senza_byte(self):
        self.accetta(passi(spazio(), ("modifica", "a", "area", 17, 17),
                           ("modifica", "b", "area", 17, 17),
                           ("osserva", "c", "a", 0, 0), *chiudi("c", "b", "a")))
        self.rifiuta(passi(spazio(), ("osserva", "a", "area", 1, 1),
                           ("modifica", "b", "a", 0, 0), *chiudi("b", "a")))
        self.rifiuta(passi(spazio(), ("modifica", "a", "area", 0, 0), ("sposta", "b", "area"),
                           ("osserva", "c", "a", 0, 0), *chiudi("c", "a", nome="b")))

    def test_la_cessione_conserva_i_byte_e_consuma_il_nome_del_proprietario(self):
        self.accetta(passi(spazio(), accesso("scrivi", "area", 4), ("osserva", "a", "area", 4, 5),
                           accesso("leggi", "a", 0), ("sposta", "nuovo", "area"),
                           accesso("leggi", "nuovo", 4), ("rilascia", "nuovo"), ("scade", "a")))
        self.rifiuta(passi(spazio(), ("sposta", "nuovo", "area"), accesso("scrivi", "area", 0),
                           ("rilascia", "nuovo")))
        self.rifiuta(passi(spazio(), ("osserva", "v", "area", 0, 2), ("rilascia", "area"),
                           ("osserva", "t", "v", 0, 1), ("scade", "t"), ("scade", "v")))
        self.rifiuta(passi(spazio(), ("modifica", "m", "area", 1, 4), ("osserva", "c", "m", 1, 2),
                           ("scade", "m"), accesso("leggi", "c", 0), *chiudi("c")))
        for fine in ((), (("rilascia", "area"), ("rilascia", "area")),
                     (("scade", "area"),), (("rilascia", "area"), accesso("scrivi", "area", 0))):
            with self.subTest(fine=fine), self.assertRaises(ErroreProva):
                piano_memoria(passi(spazio(), *fine))

    def test_trova_un_testimone_anche_se_viene_omessa_una_sola_scrittura(self):
        # La posizione 16 è scritta nel secondo blocco ma manca nel primo.
        debole = passi(spazio(), spazio("altro"), accesso("scrivi", "altro", 16),
                       accesso("leggi", "area", 16), ("rilascia", "altro"), *chiudi())
        self.rifiuta(debole)
        modello = _modello(debole).split("(check-sat)")[0]
        self.assertEqual(_risolvi(modello + "(assert (and (= blocco 1) (= posizione 16)))\n(check-sat)"), "sat")
        for fuori in ("(distinct blocco 1)", "(distinct posizione 16)"):
            self.assertEqual(_risolvi(modello + f"(assert {fuori})\n(check-sat)"), "unsat")

    def test_la_prova_resiste_ai_mutanti_di_limite_sospensione_e_rilascio(self):
        traccia = passi(spazio(), ("modifica", "a", "area", 0, 8), ("modifica", "b", "area", 8, 17),
                        accesso("scrivi", "a", 7), accesso("scrivi", "b", 0), accesso("leggi", "area", 8),
                        ("sposta", "altro", "area"), *chiudi("a", "b", nome="altro"))
        piano = self.accetta(traccia)
        for origine, nuovo in (
            ("(< posizione a)", "(<= posizione a)"),
            ("(+ base3 0)", "(+ base3 1)"),
            ("(or inizializzato4 zona5)", "inizializzato4"),
            ("(ite (= blocco 1) 7 titolare1)", "(ite (= blocco 1) 1 titolare1)"),
            ("(ite (= blocco 1) 0 titolare7)", "titolare7"),
            ("(<= 1 (- 4 2) (- 6 2))", "(<= 1 (- 4 2) (- 3 2))"),
        ):
            with self.subTest(mutante=origine):
                falso = piano.replace(origine, nuovo, 1)
                self.assertNotEqual(falso, piano)
                self.assertEqual(_risolvi(falso), "sat")

    def test_una_risposta_parziale_non_autorizza_la_riduzione(self):
        for risposta in ("unknown", "", "sat", "unsat\nsat"):
            with self.subTest(risposta=risposta), patch("tale.memoria_locale._risolvi", return_value=risposta):
                with self.assertRaises(ErroreProva):
                    piano_memoria(passi(spazio(), *chiudi()))

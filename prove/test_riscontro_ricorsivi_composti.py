# SPDX-License-Identifier: Apache-2.0
"""Ogni parola passa dal figlio al padre e poi al canale pubblico nell'ordine originario."""

from dataclasses import replace
from pathlib import Path
from struct import iter_unpack, pack_into
import unittest

from tale.dimostra import ErroreProva, _risolvi, dimostra
from tale.memoria_sospese import verifica_memoria
from tale.modello import leggi
from tale.riscontro import testo_immagine
from tale.riscontro_sospese import controlla_sospese
from tale.sospese_native import prepara_sospese


CONSEGNA = (Path(__file__).resolve().parents[1] / "esempi/consegna.tale").read_text(encoding="utf-8")
STATO = """struttura Stato { indice: Intero, pronto: Logico }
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


DOPPIA = STATO.replace(
    "Stato { indice: calcola(n - 1).indice + 1, pronto: vero }",
    """sia sinistro = calcola(n - 1)
        sia destro = calcola(n - 1)
        Stato { indice: sinistro.indice + 1, pronto: destro.pronto o n == 1 }""")


class RiscontroRicorsiviComposti(unittest.TestCase):
    def test_il_sorgente_precede_l_ordine_fisico_dei_campi(self):
        invertita = STATO.replace(
            "indice: calcola(n - 1).indice + 1, pronto: vero",
            "pronto: calcola(n - 1).pronto o n == 1, indice: calcola(n - 1).indice + 1")
        funzione, _, _ = self.controlla(invertita)
        indice, pronto = funzione.sospese.passi
        self.assertEqual(indice.argomenti[0].valore, "figlio3$")
        self.assertEqual(pronto.argomenti[0].valore, "figlio2$")
        stessa = DOPPIA.replace("sia destro = calcola(n - 1)", "sia destro = sinistro")
        funzione, _, _ = self.controlla(stessa)
        self.assertEqual(len(funzione.sospese.origini), 1)
        self.assertEqual(funzione.sospese.passi[1].argomenti[0].valore, "figlio2$")

    def test_tre_fratelli_e_il_ritorno_da_una_firma_diversa(self):
        sorgente = (Path(__file__).resolve().parents[1] / "esempi/turni.tale").read_text(encoding="utf-8")
        programma, dati, parole = self.controlla(sorgente)
        padre, altra = programma.sospese.gruppo
        self.assertEqual(padre.sospese.destinazioni, ("turni", "presenza", "turni"))
        self.assertEqual(altra.sospese.destinazioni, ("turni",))
        self.assertEqual(padre.sospese.cornice, 64)
        seconda = parole.index(0xD2800036)
        terza = parole.index(0xD2800056)
        self.mutanti(programma, dati, parole, (
            ("salta la destinazione privata", seconda, 0xD2800056),
            ("lega un richiamo alla fase della firma privata", terza, 0xD2800076),
            ("scrive la variante sul primo fratello", terza - 1, 0xF9000F20),
            ("perde il secondo campo della terza chiamata", parole.index(0xF9001F20), 0xF9001B20),
        ))

    def test_due_visite_con_gli_stessi_dati_hanno_due_esiti_completi(self):
        programma, dati, parole = self.controlla(DOPPIA)
        firma = programma.sospese
        self.assertEqual(firma.destinazioni, ("calcola", "calcola"))
        self.assertEqual(len(set(firma.origini)), 2)
        self.assertEqual(firma.cornice, 48)
        self.assertEqual(firma.passi[0].argomenti[0].valore, "figlio1$")
        self.assertEqual(firma.passi[1].argomenti[0].valore, "figlio4$")
        fase = parole.index(0xD2800036)
        self.mutanti(programma, dati, parole, (
            ("omette una parola del primo figlio", fase - 1, 0xD503201F),
            ("aggiorna la fase prima della fine del primo", fase - 1, 0xF9000336),
            ("ricalcola il primo fratello", fase, 0xD2800016),
            ("scrive la fase sul primo esito", fase + 1, 0xF9000B36),
            ("sospende fuori dalla cornice controllata", fase + 2, 0x91010339),
            ("confonde il fratello col padre", fase + 3, 0xF9400680),
            ("cancella il primo esito", parole.index(0xF9001320), 0xF9000B20),
            ("copia oltre la fine", parole.index(0xF9001720), 0xF9001B20),
            ("legge la quarta parola dal primo figlio", parole.index(0xF9401280), 0xF9400A80),
        ))

    def test_le_coordinate_decidono_anche_se_le_chiamate_sono_identiche(self):
        programma = leggi(DOPPIA)
        dati = testo_immagine(prepara_sospese(programma)[0])
        funzione, = programma.sospese.gruppo
        firma = funzione.sospese
        a, b = firma.origini
        for falso in ((b, a), (a,), (a, a), (a, (b[0], b[1] + 1))):
            mutante = replace(firma, origini=falso)
            privata = replace(funzione, sospese=mutante)
            ingresso = replace(privata, sospese=replace(mutante, gruppo=(privata,)))
            with self.subTest(origini=falso), self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                controlla_sospese(dati, ingresso)

    def test_il_secondo_risultato_non_cancella_un_campo_del_primo(self):
        modello = verifica_memoria(64, 80, (3,), (2,), generale=True, pubblici=2,
                                   esiti=((2, 4, 1),), uscite=2).split("(reset)")[-1]
        self.assertEqual(_risolvi(modello), "unsat")
        ipotesi = modello.split("(assert (not (and")[0]
        for fase, parole in enumerate((2, 4, 1)):
            stato = f"(and (not riporto) (> profondita 0) (= fase {fase}) (= campo_figlio {parole-1}))"
            self.assertEqual(_risolvi(ipotesi + f"(assert {stato})\n(check-sat)"), "sat")
        for prima, dopo in (
            ("(* precedenti 8) (* j 8)", "(* precedenti 4) (* j 8)"),
            ("(= precedenti 2)", "(= precedenti 1)"),
            ("(= precedenti 6)", "(= precedenti 7)"),
            ("(store risultati (posto cima) (+ fase 1))", "(store risultati (+ (posto cima) 24) (+ fase 1))"),
            ("(+ costo2 2 futuri)", "(+ costo2 1 futuri)"),
        ):
            with self.subTest(mutante=prima):
                falso = modello.replace(prima, dopo)
                self.assertNotEqual(falso, modello, prima)
                self.assertEqual(_risolvi(falso), "sat")

    def controlla(self, sorgente):
        programma = leggi(sorgente)
        dimostra(programma)
        immagine, piano = prepara_sospese(programma)
        self.assertEqual(_risolvi(piano).splitlines(), ["unsat"] * piano.count("(check-sat)"))
        dati = testo_immagine(immagine)
        return programma, dati, [p for p, in iter_unpack("<I", dati)]

    def mutanti(self, programma, dati, parole, prove):
        for caso, indice, valore in prove:
            self.assertNotEqual(parole[indice], valore, caso)
            falso = bytearray(dati)
            pack_into("<I", falso, 4 * indice, valore)
            with self.subTest(caso=caso), self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                controlla_sospese(falso, programma)

    def test_un_ingresso_e_due_parole_in_uscita_anche_senza_chiamata_nella_seconda(self):
        programma, dati, parole = self.controlla(STATO)
        self.assertEqual(programma.tipi_uscita, ("Intero", "Logico"))
        copia = parole.index(0xF9400BE0)
        stampa = parole.index(0xF9002BE0)
        self.mutanti(programma, dati, parole, (
            ("deposito base sopra il parametro", parole.index(0xF9000BE0), 0xF90003E0),
            ("perde il secondo campo della base", parole.index(0xF9000FE0), 0xF9000BE0),
            ("legge il dato di ingresso come risultato", copia, 0xF94003E0),
            ("sovrascrive il padre", copia + 1, 0xF9000720),
            ("riusa il primo campo", copia + 2, 0xF9400BE0),
            ("invade la cornice successiva", copia + 3, 0xF9001320),
            ("legge la guardia come esito", copia + 4, 0xF9400280),
            ("sovrascrive un campo del passo", parole.index(0xF9000FE0, copia), 0xF9000BE0),
            ("legge il secondo al posto del primo", stampa - 1, 0xF9400FE0),
            ("sovrappone le due uscite", stampa + 2, 0xF9002BE0),
        ))

    def test_il_discriminante_della_variante_non_puo_essere_un_dato_del_padre(self):
        programma, dati, parole = self.controlla(CONSEGNA)
        self.assertEqual(tuple(len(f.tipi_uscita) for f in programma.sospese.gruppo), (4, 2))
        self.assertEqual(programma.sospese.cornice, 80)
        self.mutanti(programma, dati, parole, (
            ("blocco dati privo dell'area risultati", parole.index(0xD10103FF), 0xD10083FF),
            ("discriminante sopra il codice", parole.index(0xF90013E0), 0xF90003E0),
            ("ultima parola privata scambiata", parole.index(0xF9002320), 0xF9001F20),
            ("ultima uscita nella prima", parole.index(0xF90047E0), 0xF9003BE0),
            ("lettura oltre le quattro parole", parole.index(0xF9401FE0), 0xF94023E0),
        ))

    def test_il_piano_non_puo_scambiare_le_proiezioni_anche_con_byte_concordi(self):
        programma = leggi(STATO)
        dati = testo_immagine(prepara_sospese(programma)[0])
        funzione, = programma.sospese.gruppo
        piano = funzione.sospese
        for mutante in (replace(piano, passi=piano.passi[::-1], passo=piano.passi[1]),
                        replace(piano, basi=piano.basi[::-1], base=piano.basi[1]),
                        replace(piano, passi=piano.passi[:1]),
                        replace(piano, destinazioni=piano.destinazioni * 2)):
            falsa = replace(funzione, sospese=mutante)
            ingresso = replace(falsa, sospese=replace(mutante, gruppo=(falsa,)))
            with self.subTest(mutante=mutante), self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                controlla_sospese(dati, ingresso)

    def test_la_copia_della_parola_arbitraria_non_sovrascrive_il_blocco_dati(self):
        piano = verifica_memoria(64, 80, (1, 1), (2, 4), generale=True, pubblici=2,
                                 esiti=(2, 4), uscite=4)
        self.assertEqual(_risolvi(piano).splitlines(), ["unsat", "unsat"])
        modello = piano.split("(reset)")[-1]
        ipotesi = modello.split("(assert (not (and")[0]
        for origine, campo in ((0, 1), (1, 3)):
            stato = f"(and (not riporto) (> profondita 0) (= origine {origine}) (= campo_figlio {campo}))"
            self.assertEqual(_risolvi(ipotesi + f"(assert {stato})\n(check-sat)"), "sat")
        for prima, dopo in (
            ("(+ fondo 32 (* j 8))", "(+ fondo 0 (* j 8))"),
            ("(+ (posto cima) 8 (* parametri 8) (* precedenti 8) (* j 8))",
             "(+ (posto cima) (* parametri 8) (* j 8))"),
            ("(* j 8)", "(* j 16)"),
            ("(+ fondo 112 (* j 8))", "(+ fondo 32 (* j 8))"),
            ("(store ingresso (provvisorio parola) x0)", "(store ingresso (deposito parola) x0)"),
        ):
            with self.subTest(modifica=prima):
                falso = modello.replace(prima, dopo)
                self.assertNotEqual(falso, modello, prima)
                self.assertEqual(_risolvi(falso), "sat")
        with self.assertRaisesRegex(ErroreProva, "blocco di appoggio"):
            verifica_memoria(32, 80, (1, 1), (2, 4), generale=True, pubblici=2, esiti=(2, 4), uscite=4)

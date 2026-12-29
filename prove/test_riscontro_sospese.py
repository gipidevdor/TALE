# SPDX-License-Identifier: Apache-2.0
"""Guasti nei collegamenti fra parametro corrente, celle e stato di ripresa."""

from dataclasses import replace
from pathlib import Path
from struct import iter_unpack, pack_into
import unittest
from unittest.mock import patch

from tale import memoria_sospese, nativo, sospese_native
from tale.dimostra import ErroreProva, _risolvi, dimostra
from tale.modello import leggi
from tale.riscontro import testo_immagine


FONTE = (Path(__file__).resolve().parents[1] / "esempi/fibonacci.tale").read_text(encoding="utf-8")


class RiscontroSospese(unittest.TestCase):
    def test_ordine_dei_due_esiti(self):
        programma = leggi(FONTE)
        dimostra(programma)
        piano = programma.sospese
        sinistra, destra = piano.passo.argomenti
        scambiato = replace(piano.passo, argomenti=(destra, sinistra))
        # Il lettore riparte dal sorgente, anche se il generatore riceve
        # l'ordine errato e produce byte coerenti con quel piano errato.
        for nuovo in (replace(piano, decrementi=(2, 1)), replace(piano, passo=scambiato)):
            with self.subTest(piano=nuovo), self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                sospese_native.prepara_sospese(replace(programma, sospese=nuovo))

    def test_cornice_fase_e_destinazione(self):
        programma = leggi(FONTE)
        dati = testo_immagine(sospese_native.prepara_sospese(programma)[0])
        parole = [p for p, in iter_unpack("<I", dati)]
        prima, seconda = [i for i, p in enumerate(parole) if p == 0xEB000273]
        spazio = parole.index(0xCB190380)
        riserva = parole.index(0xD28018B0)
        ripresa = parole.index(0xF9400B36)
        uscita = parole.index(0xD2800930)
        alterazioni = [
            ("n parole invece di n+1", parole.index(0x91000678), 0x91000278),
            ("riserva dimezzata", parole.index(0xD37BEB18), 0xD37CEF18),
            ("argomento di mmap", riserva - 5, 0xAA1903E1),
            ("errore di mmap ignorato", riserva + 2, parole[riserva + 2] ^ 1),
            ("riporto del limite ignorato", riserva + 6, parole[riserva + 6] ^ 1),
            ("spazio calcolato a ritroso", spazio, 0xCB1C0320),
            ("bastano sedici byte", spazio + 1, 0xF100401F),
            ("parametro scambiato", spazio + 3, 0xA8817F35),
            ("fase non inizializzata", spazio + 4, 0xA8817F33),
            ("prima discesa dimezzata", prima - 1, 0xD2800040),
            ("decremento invertito", prima, 0xEB130013),
            ("controllo con segno", prima + 1, parole[prima + 1] ^ 8),
            ("ripresa dentro la guardia", prima + 2, parole[prima + 2] + 1),
            ("rientro a pila vuota", parole.index(0xF100003F) + 1,
             parole[parole.index(0xF100003F) + 1] ^ 1),
            ("estrazione dimezzata", ripresa - 2, 0xD1004339),
            ("padre scambiato col primo esito", ripresa - 1, 0xA9404F35),
            ("legge la fase dalla cornice libera", ripresa, 0xF9401336),
            ("salta il secondo calcolo", ripresa + 2, parole[ripresa + 2] ^ 1),
            ("sovrascrive il padre", ripresa + 3, 0xF9000320),
            ("fase immutata", ripresa + 4, 0xD2800016),
            ("fase fuori cella", ripresa + 5, 0xF9001336),
            ("ripresa senza deposito", ripresa + 6, 0x91000339),
            ("stessa chiamata due volte", seconda - 1, parole[prima - 1]),
            ("secondo decremento invertito", seconda, 0xEB130013),
            ("secondo prestito ignorato", seconda + 1, parole[seconda + 1] ^ 1),
            ("cancella il primo esito", seconda + 3, 0xAA0003F5),
            ("rilascio dalla cima", uscita - 2, 0xAA1903E0),
            ("riserva dimezzata in uscita", uscita - 1, 0xAA1503E1),
            ("rilegge dopo il rilascio", uscita + 3, 0xF9400360),
        ]
        completa = nativo._Codice.completa
        for caso, indice, nuova in alterazioni:
            def altera(codice):
                testo = bytearray(completa(codice))
                self.assertEqual(testo, dati)
                self.assertNotEqual(parole[indice], nuova)
                pack_into("<I", testo, 4 * indice, nuova)
                return bytes(testo)

            with self.subTest(caso=caso), patch.object(nativo._Codice, "completa", altera):
                with self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                    sospese_native.prepara_sospese(programma)

    def test_misura_e_memoria_rifiutano_le_alterazioni(self):
        piano = memoria_sospese.verifica_memoria(16)
        self.assertEqual(_risolvi(piano).splitlines(), ["unsat", "unsat"])
        originale = memoria_sospese._SOSPENSIONI
        ipotesi = originale.split("(assert (not (and")[0]
        for stato in ("(and passo due)", "(and passo (not due))", "(and (> profondita 0) riprende)"):
            self.assertEqual(_risolvi(ipotesi + f"(assert {stato})\n(check-sat)"), "sat")
        for prima, dopo in (
            ("(* (+ radice 1) 32)", "(* radice 32)"),
            ("(store padri profondita n)", "(store padri profondita 0)"),
            ("(store fasi cima 1)", "(store fasi cima 0)"),
            ("(+ costo2 2)", "(+ costo2 1)"),
            ("(- padre secondo)", "padre"),
            ("(- n primo)", "n"),
        ):
            alterato = originale.replace(prima, dopo)
            self.assertNotEqual(alterato, originale)
            with self.subTest(modifica=prima), patch.object(memoria_sospese, "_SOSPENSIONI", alterato):
                with self.assertRaisesRegex(ErroreProva, "può perdere"):
                    memoria_sospese.verifica_memoria(16)
        programma = leggi(FONTE)
        with patch.object(memoria_sospese, "_risolvi", return_value="unknown"):
            with self.assertRaisesRegex(ErroreProva, "inconclusa"):
                sospese_native.prepara_sospese(programma)

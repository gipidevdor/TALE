# SPDX-License-Identifier: Apache-2.0
"""Ricorsione non in coda, equivalenza e limiti del parametro sintetico."""

from dataclasses import replace
from pathlib import Path
import platform
import struct
import subprocess
import sys
import unittest

from tale.dimostra import ErroreProva, dimostra
from tale.interprete import interpreta
from tale.modello import Errore, leggi


ESEMPIO = Path(__file__).resolve().parents[1] / "esempi/somma.tale"
SOMMA = ESEMPIO.read_text(encoding="utf-8")
PASSO = "n + somma(n - 1)"
PRODOTTO = """
pubblica funzione raddoppia(n: Intero) restituisce Intero
    richiede { n >= 0 e n <= 4 }
    diminuisce { n }
    garantisce { risultato == se n == 0 { 1 } altrimenti se n == 1 { 2 }
        altrimenti se n == 2 { 4 } altrimenti se n == 3 { 8 } altrimenti { 16 } }
{
    se n == 0 { 1 } altrimenti { 2 * raddoppia(n - 1) }
}
"""


def calcola(testo, *valori):
    programma = leggi(testo)
    dimostra(programma)
    dati = b"".join(struct.pack("<qq", x, 0) for x in valori)
    return tuple(v for v, in struct.iter_unpack("<q", interpreta(programma, [dati])))


class RicorsioneEspressioni(unittest.TestCase):
    def test_somma_in_entrambi_gli_ordini_e_differenza(self):
        for corpo in (PASSO, "somma(n - 1) + n", "somma(n - 1) - -n"):
            with self.subTest(corpo=corpo):
                self.assertEqual(calcola(SOMMA.replace(PASSO, corpo), 0, 1, 10001),
                                 (0, 1, 50015001))

    def test_prodotto_con_uno_come_elemento_neutro(self):
        self.assertEqual(calcola(PRODOTTO, 0, 1, 2, 3, 4), (1, 2, 4, 8, 16))

    def test_discesa_e_contratto_del_corpo_originale(self):
        for nuovo, causa in (("n + somma(n)", "non decrescente"),
                             ("1 + somma(n - 1)", "Garanzia violata"),
                             ("n + somma(n - 2)", "Precondizione di somma")):
            with self.subTest(nuovo=nuovo), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(leggi(SOMMA.replace(PASSO, nuovo)))

    def test_riassociazione_non_sicura(self):
        # La sorgente calcola MAX + (1 + (-1)). L'accumulatore arriverebbe
        # prima a MAX + 1, quindi il programma non può essere firmato.
        testo = """
pubblica funzione oscilla(n: Intero) restituisce Intero
    richiede { n >= 0 e n <= 2 }
    diminuisce { n }
    garantisce { risultato == se n == 2 { 9223372036854775807 } altrimenti { n - 1 } }
{
    se n == 0 { -1 } altrimenti {
        oscilla(n - 1) + se n == 2 { 9223372036854775807 } altrimenti { 1 }
    }
}
"""
        with self.assertRaisesRegex(ErroreProva, "64 bit nel calcolo dell'accumulatore"):
            dimostra(leggi(testo))

    def test_alterazioni_del_piano(self):
        programma = leggi(SOMMA)
        piano = programma.accumulazione
        guardia, base, richiamo = piano.corpo.argomenti
        dato, nuovo = richiamo.argomenti
        accumulato, termine = nuovo.argomenti
        for figlio, causa in [
            (replace(richiamo, argomenti=(termine, nuovo)), "argomenti"),
            (replace(richiamo, argomenti=(dato, accumulato)), "cambia il risultato"),
        ]:
            corpo = replace(piano.corpo, argomenti=(guardia, base, figlio))
            errato = replace(programma, accumulazione=replace(piano, corpo=corpo))
            with self.subTest(causa=causa), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(errato)

    def test_forme_con_ripresa(self):
        for passo in ("n - somma(n - 1)", PASSO + " + 1", "somma(n - 1) + somma(n - 1)"):
            with self.subTest(passo=passo):
                programma = leggi(SOMMA.replace(PASSO, passo))
                self.assertIsNotNone(programma.sospese)
                self.assertIsNone(programma.accumulazione)
                with self.assertRaisesRegex(ErroreProva, "Garanzia violata|64 bit"):
                    dimostra(programma)

    def test_la_prova_controlla_anche_i_richiami_non_lineari(self):
        for passo in ("n - somma(n - 1) + somma(n - 2) + somma(n)", "n - somma(n - n)"):
            with self.subTest(passo=passo), self.assertRaises(ErroreProva):
                dimostra(leggi(SOMMA.replace(PASSO, passo)))

    def test_forme_senza_abbassamento(self):
        for passo in ("somma(somma(n - 1)) + 1", "se n == 1 { somma(n - 1) } altrimenti { 1 } + somma(n - 1)"):
            with self.subTest(passo=passo), self.assertRaises(Errore):
                leggi(SOMMA.replace(PASSO, passo))

    @unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64", "macOS arm64")
    def test_lotto_arm64_a_pila_costante(self):
        esito = subprocess.run(["./talec", ESEMPIO, "--compila", "--lotto", "-"],
                               input="0\n1000000\n5\n", capture_output=True, text=True, timeout=30)
        self.assertEqual(esito.returncode, 0, esito.stderr)
        self.assertEqual(esito.stdout, "0\n500000500000\n15\n")

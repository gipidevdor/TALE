# SPDX-License-Identifier: Apache-2.0
"""Confronta l'immagine completa dell'arena fra interprete del passo e nastro ARM64."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from struct import Struct

from tale.canale import Canale, RifiutoLotto
from tale.dimostra import ErroreProva, _risolvi, dimostra
from tale.interprete import interpreta
from tale.lotto_nativo import prepara_lotto, prepara_nastro
from tale.modello import leggi
from tale.riscontro_nastro import verifica_nastro


FONTE = Path(__file__).resolve().parents[1] / "compilatore/arena.tale"
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"
CELLA = Struct("<4q")
VUOTA = (0, 0, 0, 0)
MASSIMO = 2**63 - 1
FOGLIA = (1, -2**63, 1, 0)


def nastro(*comandi):
    return [(len(comandi), 0, 0, 0), *comandi, *([VUOTA] * len(comandi))]


def codifica(celle):
    return b"".join(CELLA.pack(*cella) for cella in celle)


def immagini():
    yield nastro(FOGLIA), [(1, 0, 1, 0), FOGLIA, FOGLIA]
    # L'ultimo arco occupa la cella subito prima della radice.
    dati = nastro(FOGLIA, (126, 0, 4, 1), (0, 1, 0, 0))
    yield dati, [(2, 1, 3, 0), *dati[1:4], (6, 0, 5, 1), (126, 0, 4, 4), FOGLIA]
    # Due visite alla stessa foglia e tre archi di un secondo padre.
    dati = nastro(FOGLIA, (61, MASSIMO, 7, 2), (0, 1, 0, 0), (0, 1, 0, 0),
                  (63, -1, 9, 3), (0, 2, 0, 0), (0, 1, 0, 0), (0, 2, 0, 0))
    yield dati, [
        (3, 5, 8, 0), *dati[1:9],
        (16, 10, 15, 1), (16, 0, 15, 2),
        (15, 12, 14, 1), (16, 13, 14, 2), (15, 0, 14, 3),
        (63, -1, 9, 11), (61, MASSIMO, 7, 9), FOGLIA,
    ]


def rifiuti():
    yield [VUOTA]
    yield [(0, 0, 0, 0), FOGLIA, VUOTA]
    yield [(1, 0, 1, 0), FOGLIA, VUOTA]
    yield nastro(FOGLIA)[:-1]
    yield nastro(FOGLIA) + [VUOTA]
    yield [(65536, 0, 0, 0)]
    yield nastro((0, 1, 0, 0))
    yield nastro((-1, 0, 1, 0))
    yield nastro((1, 0, 0, 0))
    yield nastro((1, 0, 1, -1))
    yield nastro((1, 0, 1, 1))
    yield nastro(FOGLIA, (2, 0, 2, 2), (0, 1, 0, 0))
    # Il secondo nodo può puntare solo al primo, mai a se stesso o al terzo.
    for indice in (-1, 0, 2, 3, MASSIMO):
        yield nastro(FOGLIA, (2, 0, 2, 1), (0, indice, 0, 0), FOGLIA)
    for figlio in ((1, 1, 0, 0), (0, 1, 1, 0), (0, 1, 0, 1)):
        yield nastro(FOGLIA, (2, 0, 2, 1), figlio)


class Arena(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.testo = FONTE.read_text(encoding="utf-8")
        cls.programma = leggi(cls.testo)
        cls.obblighi = dimostra(cls.programma)

    def test_il_nastro_verifica_il_passo_e_i_limiti_della_memoria(self):
        immagine, piano = prepara_nastro(self.programma)
        self.assertTrue(immagine)
        _, lotto = prepara_lotto(self.programma)
        calcolo, separatore, canale = piano.rpartition("(reset)")
        self.assertTrue(separatore)
        self.assertEqual(calcolo, lotto.rpartition("(reset)")[0])
        self.assertEqual(canale.strip(), verifica_nastro(len(self.programma.parametri) - 5).strip())
        for formule in (self.obblighi, piano):
            numero = formule.count("(check-sat)")
            self.assertGreater(numero, 0)
            self.assertEqual(_risolvi(formule).splitlines(), ["unsat"] * numero)

    def test_il_contratto_esclude_un_arco_che_resta_su_se_stesso(self):
        prima = "indirizzo + 1"
        self.assertEqual(self.testo.count(prima), 1)
        errato = leggi(self.testo.replace(prima, "indirizzo"))
        with self.assertRaisesRegex(ErroreProva, "Funzione arco: Garanzia violata.*Controesempio"):
            dimostra(errato)

    def simula(self, dati):
        celle = list(dati)
        parole = len(self.programma.parametri) - 5
        passo = Struct(f"<{parole + 5}q")
        risposta = Struct(f"<{parole + 6}q")
        memoria = (0,) * parole
        indice = 0
        # Un passo per l'intestazione, uno per comando e uno per chiudere.
        for _ in range(len(celle) // 2 + 2):
            self.assertIn(indice, range(len(celle)))
            ingresso = passo.pack(*memoria, *celle[indice], len(celle))
            esito = risposta.unpack(interpreta(self.programma, [ingresso]))
            memoria = esito[:parole]
            indice, scrivi = esito[parole:parole + 2]
            if scrivi != -1:
                self.assertIn(scrivi, range(len(celle)))
                celle[scrivi] = esito[-4:]
            if indice == -1:
                self.assertEqual(scrivi, 0)
                return celle
        self.fail("Il passo non ha concluso la lettura del nastro.")

    def test_il_passo_conserva_i_comandi_e_collega_i_figli_condivisi(self):
        for dati, atteso in immagini():
            with self.subTest(lunghezza=len(dati)):
                self.assertEqual(self.simula(dati), atteso)

    def test_il_passo_rifiuta_anche_un_riferimento_al_padre(self):
        for dati in rifiuti():
            with self.subTest(ingresso=dati):
                with self.assertRaisesRegex(ValueError, "precondizione"):
                    self.simula(dati)

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_il_nastro_firmato_riparte_dalla_prima_cella(self):
        with tempfile.TemporaryDirectory() as cartella:
            uscita = Path(cartella) / "arena"
            subprocess.run([FONTE.parents[1] / "talec", FONTE, "--nastro", "-o", uscita],
                           check=True, capture_output=True, timeout=30)
            subprocess.run(["/usr/bin/codesign", "--verify", "--strict", uscita], check=True)
            with Canale(uscita, ingressi=4, uscite=4) as canale:
                for dati, atteso in immagini():
                    self.assertEqual(canale.esegui(codifica(dati)), codifica(atteso))
                n = 65535
                dati = [(n, 0, 0, 0), *([FOGLIA] * n), *([VUOTA] * n)]
                atteso = [(n, 0, n, 0), *([FOGLIA] * (2 * n))]
                self.assertEqual(canale.esegui(codifica(dati)), codifica(atteso))
            for dati in rifiuti():
                with self.subTest(ingresso=dati), Canale(uscita, ingressi=4, uscite=4) as canale:
                    with self.assertRaises(RifiutoLotto):
                        canale.esegui(codifica(dati))

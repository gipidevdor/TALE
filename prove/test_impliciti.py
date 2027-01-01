# SPDX-License-Identifier: Apache-2.0
"""Dalla forma implicita alla coppia di nodi, inclusi i riferimenti locali."""

import platform
import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path
from struct import pack, pack_into, unpack_from
from unittest.mock import patch

from tale import comando
from tale.canale import Canale, RifiutoLotto
from tale.dimostra import ErroreProva, dimostra
from tale.interprete import interpreta
from tale.modello import leggi
from tale.moduli import leggi_modulo


FONTE = Path(__file__).resolve().parents[1] / "compilatore/impliciti.tale"
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"
MASSIMO = (1 << 63) - 1
VUOTO = (0, 0, 0, 0)


def casi():
    # Una sola disposizione ammessa per ogni forma. Gli indici diversi
    # distinguono lo scambio dei figli anche quando entrambe le forme sono valide.
    for a, b, c, d in ((17, 5, 23, 11), (MASSIMO, MASSIMO, MASSIMO, MASSIMO)):
        ammessi = {
            (1, 0, 0, 0, 0): (1, 0, 0, 0, 61, -1, -1, 0),
            (2, 0, 0, 0, 0): (1, 0, 0, 0, 33, -1, -1, 0),
            (3, 0, 0, 0, 0): (1, 0, 0, 0, 61, -1, -1, 0),
            (4, a, b, 0, 0): (101, a, b, 0) + VUOTO,
            (5, a, b, c, d): (61, a, b, 0, 63, -1, c, d),
            (6, a, 0, 0, 0): (2, a, 0, 0) + VUOTO,
            (7, a, b, 0, 0): (110, a, 0, 0, 111, -1, b, 0),
        }
        for riga in product((-(1 << 63), 0, 1, 2, 3, 4, 5, 6, 7, 8, MASSIMO),
                            (0, a), (0, b), (0, c), (0, d)):
            yield riga, ammessi.get(riga, VUOTO + VUOTO)


class Impliciti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dati = FONTE.read_bytes()
        cls.programma, _ = leggi_modulo(FONTE, cls.dati)
        cls.obblighi = dimostra(cls.programma)
        cls.ingresso = b"".join(pack("<5q", *riga) for riga, _ in casi())
        cls.atteso = b"".join(pack("<8q", *esito) for _, esito in casi())

    def test_forme_e_disposizioni_dei_quattro_riferimenti(self):
        self.assertEqual(interpreta(self.programma, [self.ingresso]), self.atteso)

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_il_lettore_rifiuta_lo_scambio_dei_rami_di_esamina(self):
        testo = """pubblica funzione prova(x: Intero) restituisce Intero
    garantisce { risultato == se x == 7 { 2 } altrimenti { 3 } }
{ esamina x { caso 7 { 2 } altrimenti { 3 } } }
"""
        esegui = Canale.esegui

        def altera(canale, dati):
            risposta = esegui(canale, dati)
            if canale.percorso.name != "impliciti":
                return risposta
            self.assertEqual(len(dati), 7 * 40)
            self.assertEqual(len(risposta), 7 * 64)
            indice = 5 - 1
            self.assertEqual(unpack_from("<5q", dati, indice * 40), (5, 1, 2, 3, 4))
            self.assertEqual(unpack_from("<8q", risposta, indice * 64), (61, 1, 2, 0, 63, -1, 3, 4))
            alterata = bytearray(risposta)
            pack_into("<8q", alterata, indice * 64, 61, 1, 2, 0, 63, -1, 4, 3)
            return bytes(alterata)

        with comando.strumenti() as (scansiona, _):
            self.assertEqual(leggi(testo, scansiona=scansiona), leggi(testo))
        with patch.object(Canale, "esegui", altera), self.assertRaisesRegex(ValueError, "impliciti"):
            with comando.strumenti() as (scansiona, _):
                leggi(testo, scansiona=scansiona)

    def test_la_garanzia_rileva_un_corpo_alterato_per_ogni_forma(self):
        testo = self.dati.decode()
        for prima, dopo, forma in (
            ("sia confronto = se forma == 2", "sia confronto = se forma == 1 o forma == 2", "1"),
            ("sia confronto = se forma == 2", "sia confronto = se falso", "2"),
            ("altrimenti { forma >= 1 e forma <= 3 }", "altrimenti { forma >= 1 e forma <= 2 }", "3"),
            ("codice: 101, sinistro: a, destro: b", "codice: 101, sinistro: b, destro: a", "4"),
            ("destro: c, terzo: d", "destro: d, terzo: c", "5"),
            ("codice: 2, sinistro: a", "codice: 2, sinistro: 0", "6"),
            ("codice: 111, sinistro: -1", "codice: 111, sinistro: 0", "7"),
        ):
            with self.subTest(variante=dopo):
                contratto, separatore, corpo = testo.rpartition(prima)
                self.assertTrue(separatore)
                alterato = leggi(contratto + dopo + corpo)
                with self.assertRaisesRegex(ErroreProva, rf"Garanzia violata.*Controesempio: forma = {forma}\b"):
                    dimostra(alterato)

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_rilettura_obblighi_immagine_e_lotto_firmato(self):
        immagine, piano = comando.prepara_lotto(self.programma)
        with comando.strumenti() as (scansiona, seleziona):
            riletto, materiale = leggi_modulo(FONTE, self.dati, scansiona)
            self.assertEqual((riletto, materiale), (self.programma, self.dati))
            self.assertEqual(dimostra(riletto), self.obblighi)
            self.assertEqual(comando.prepara_lotto(riletto, seleziona=seleziona), (immagine, piano))
        with tempfile.TemporaryDirectory() as cartella:
            programma = Path(cartella) / "impliciti"
            comando.pubblica(programma, immagine, eseguibile=True)
            with Canale(programma, ingressi=5, uscite=8) as canale:
                self.assertEqual(canale.esegui(self.ingresso), self.atteso)
            # Ciascun rifiuto della precondizione termina il processo del lotto.
            for indice in range(1, 5):
                riga = [5, 1, 2, 3, 4]
                riga[indice] = -1
                with self.subTest(indice=indice), Canale(programma, ingressi=5, uscite=8) as canale:
                    with self.assertRaises(RifiutoLotto):
                        canale.esegui(pack("<5q", *riga))

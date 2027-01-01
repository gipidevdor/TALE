# SPDX-License-Identifier: Apache-2.0
"""Dal postordine ai registri virtuali, prima della scelta dei registri fisici."""

import platform
import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path
from struct import Struct

from tale.arena import CODICI
from tale.canale import Canale, RifiutoLotto
from tale.comando import pubblica
from tale.dimostra import ErroreProva, dimostra
from tale.interprete import interpreta
from tale.lotto_nativo import immagine_lotto
from tale.modello import leggi


FONTE = Path(__file__).resolve().parents[1] / "compilatore/operazioni.tale"
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"
EVENTO = Struct("<7q")
PASSO = Struct("<5q")
MASSIMO = 2**63 - 1


class Operazioni(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.testo = FONTE.read_text(encoding="utf-8")
        cls.programma = leggi(cls.testo)
        dimostra(cls.programma, nucleo=True)
        if NATIVO:
            spazio = tempfile.TemporaryDirectory()
            cls.addClassCleanup(spazio.cleanup)
            cls.binario = Path(spazio.name) / "operazioni"
            pubblica(cls.binario, immagine_lotto(cls.programma), eseguibile=True)

    def test_il_contratto_blocca_lo_scambio_e_la_scelta_anticipata(self):
        for prima, dopo in (("primo: sx, secondo: dx", "primo: dx, secondo: sx"),
                            ("caso 63 { se confronto == 1 e diretto == 1", "caso 63 { se confronto == 1")):
            alterato = self.testo.replace(prima, dopo)
            self.assertNotEqual(alterato, self.testo)
            with self.subTest(modifica=dopo), self.assertRaisesRegex(ErroreProva, "Garanzia violata"):
                dimostra(leggi(alterato), nucleo=True)

    def test_tutte_le_scelte_in_un_lotto(self):
        righe = bytearray()
        atteso = bytearray()

        def aggiungi(nome, indice, sx, dx, terzo, diretto, confronto, operazione):
            righe.extend(EVENTO.pack(CODICI[nome], indice, sx, dx, terzo, diretto, confronto))
            atteso.extend(PASSO.pack(operazione, indice, sx, dx, terzo))

        aggiungi("numero", 1, 0, 0, 0, 0, 0, 1)
        aggiungi("nome", 2, 0, 0, 0, 0, 0, 2)
        aggiungi("neg", 3, 2, 0, 0, 1, 0, 3)
        aggiungi("non", 4, 3, 0, 0, 0, 0, 4)
        for nome, operazione in (("+", 5), ("-", 6), ("e", 13), ("o", 14)):
            aggiungi(nome, 5, 3, 1, 0, 0, 0, operazione)
        for diretto in (0, 1):
            aggiungi("*", 8, 2, 1, 0, diretto, 0, 8 if diretto else 7)
            for nome in ("=", "!=", "<", ">", "<=", ">="):
                aggiungi(nome, MASSIMO, MASSIMO - 1, 1, 0, diretto, 0, 10 if diretto else 9)
            for arita in (1, 2, 3, 256):
                aggiungi("chiamata", 8, 2, 0 if arita == 1 else 1, arita, diretto, 0,
                         16 if arita == 2 and diretto else 15)
        for diretto, confronto in product((0, 1), repeat=2):
            aggiungi("se", 7, 4, 6, 5, diretto, confronto, 12 if diretto and confronto else 11)
        self.assertEqual(interpreta(self.programma, [righe]), atteso)
        if NATIVO:
            with Canale(self.binario, ingressi=7, uscite=5) as canale:
                self.assertEqual(canale.esegui(righe), atteso)

    def test_un_evento_non_valido_annulla_il_lotto(self):
        prima = EVENTO.pack(1, 1, 0, 0, 0, 0, 0)
        errori = (
            (0, 1, 0, 0, 0), (1, 0, 0, 0, 0), (3, 2, 1, 0, 0),
            (126, 2, 0, 0, 0), (110, 2, 1, 1, 0), (45, 3, 1, 0, 0),
            (45, 3, 1, 3, 0), (45, 3, 4, 1, 0), (42, 3, 2, 1, 1),
            (63, 4, 1, 2, 0), (63, 4, 1, 2, 4), (2, 3, 1, 0, 0),
            (2, 3, 1, 2, 1), (2, 3, 1, 0, 2), (2, 3, 1, 2, 257),
        )
        righe = [(*campi, 0, 0) for campi in errori]
        righe.extend(((63, 4, 1, 2, 3, 2, 0), (63, 4, 1, 2, 3, 1, -1)))
        for riga in righe:
            dati = prima + EVENTO.pack(*riga)
            with self.subTest(riga=riga):
                with self.assertRaisesRegex(ValueError, "riga 2.*precondizione"):
                    interpreta(self.programma, [dati])
                if NATIVO:
                    with Canale(self.binario, ingressi=7, uscite=5) as canale:
                        with self.assertRaises(RifiutoLotto):
                            canale.esegui(dati)

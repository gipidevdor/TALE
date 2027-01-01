# SPDX-License-Identifier: Apache-2.0
"""Dagli eventi del lettore ai comandi dell'arena, inclusi gli indici condivisi."""

import platform
import sys
import tempfile
import unittest
from pathlib import Path
from struct import Struct

from tale.canale import Canale, RifiutoLotto
from tale.comando import pubblica
from tale.dimostra import ErroreProva, dimostra
from tale.interprete import interpreta
from tale.lotto_nativo import immagine_nastro
from tale.modello import leggi


FONTE = Path(__file__).resolve().parents[1] / "compilatore/richieste.tale"
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"
CELLA = Struct("<4q")
VUOTA = (0, 0, 0, 0)
MASSIMO = 2**63 - 1
FOGLIA = (1, -2**63, 1, 1)
PRIMA = (1, -2**63, 2**32 + 1, 0)


def codifica(celle):
    return b"".join(CELLA.pack(*cella) for cella in celle)


def immagini():
    yield [VUOTA, FOGLIA], [(1, 0, 0, 0), PRIMA]
    yield [VUOTA, FOGLIA, (MASSIMO, MASSIMO, 65537, 65537)], [
        (2, 0, 0, 0), PRIMA, (MASSIMO, MASSIMO, 65537 * 2**32 + 65537, 0),
    ]
    # La seconda definizione usa due volte la prima. Il terzo nodo richiama
    # la seconda per indice di nodo, anche dopo i due eventi di figlio.
    yield [
        VUOTA, FOGLIA, (43, 0, 4, 17), (1, 0, 0, 0), (1, 0, 0, 0),
        (63, -1, 7, 3), (2, 0, 0, 0), (1, 0, 0, 0), (2, 0, 0, 0),
    ], [
        (8, 0, 0, 0), PRIMA, (43, 0, 4 * 2**32 + 17, 2), (0, 1, 0, 0), (0, 1, 0, 0),
        (63, -1, 7 * 2**32 + 3, 3), (0, 2, 0, 0), (0, 1, 0, 0), (0, 2, 0, 0),
    ]


def rifiuti():
    yield [VUOTA]
    for campo in range(4):
        intestazione = list(VUOTA)
        intestazione[campo] = 1
        yield [tuple(intestazione), FOGLIA]
    yield [VUOTA, (1, 0, 0, 0)]
    for codice in (0, -1):
        yield [VUOTA, (codice, 0, 1, 1)]
    for coordinata in (-1, 0, 65538, MASSIMO):
        yield [VUOTA, FOGLIA, (2, 0, coordinata, 1)]
        yield [VUOTA, FOGLIA, (2, 0, 1, coordinata)]
    # Il secondo nodo non è concluso. Anche il terzo, pur presente, è futuro.
    for indice in (-1, 0, 2, 3, MASSIMO):
        yield [VUOTA, FOGLIA, (126, 0, 3, 1), (indice, 0, 0, 0), FOGLIA]
    yield [VUOTA, FOGLIA, (126, 0, 3, 1), (1, 1, 0, 0)]


class Richieste(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.testo = FONTE.read_text(encoding="utf-8")
        cls.programma = leggi(cls.testo)
        dimostra(cls.programma)

    def simula(self, dati):
        celle = list(dati)
        parole = len(self.programma.parametri) - 5
        ingresso = Struct(f"<{parole + 5}q")
        uscita = Struct(f"<{parole + 6}q")
        memoria = (0,) * parole
        leggi_da = 0
        # La cella zero viene letta due volte, all'avvio e alla chiusura.
        for indice in (*range(len(celle)), 0):
            self.assertEqual(leggi_da, indice)
            self.assertIn(leggi_da, range(len(celle)))
            riga = ingresso.pack(*memoria, *celle[leggi_da], len(celle))
            risposta = uscita.unpack(interpreta(self.programma, [riga]))
            memoria = risposta[:parole]
            leggi_da, scrivi = risposta[parole:parole + 2]
            if scrivi != -1:
                self.assertIn(scrivi, range(len(celle)))
                celle[scrivi] = risposta[-4:]
            if leggi_da == -1:
                self.assertEqual(indice, 0)
                return celle
        self.fail("Il passo non si ferma dopo l'ultimo evento.")

    def test_il_passo_conserva_i_dati_e_conta_i_figli_fino_alla_fine(self):
        for dati, atteso in immagini():
            with self.subTest(lunghezza=len(dati)):
                self.assertEqual(self.simula(dati), atteso)

    def test_il_passo_rifiuta_anche_un_riferimento_al_nodo_aperto(self):
        for dati in rifiuti():
            with self.subTest(dati=dati), self.assertRaisesRegex(ValueError, "precondizione"):
                self.simula(dati)

    def test_il_contratto_esclude_la_riga_al_posto_della_colonna(self):
        prima = "sia posizione = r.c * 4294967296 + r.d"
        self.assertEqual(self.testo.count(prima), 1)
        alterato = leggi(self.testo.replace(prima, "sia posizione = r.c * 4294967296 + r.c"))
        with self.assertRaisesRegex(ErroreProva, "Garanzia violata.*Controesempio"):
            dimostra(alterato)

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_il_nastro_firmato_gestisce_il_limite_e_riparte(self):
        with tempfile.TemporaryDirectory() as cartella:
            uscita = Path(cartella) / "richieste"
            pubblica(uscita, immagine_nastro(self.programma), eseguibile=True)
            with Canale(uscita, ingressi=4, uscite=4) as canale:
                n = 65535
                # Il nodo finale ha la massima arità ammessa, con un figlio condiviso.
                dati = CELLA.pack(*VUOTA) + CELLA.pack(*FOGLIA) * 2 + CELLA.pack(1, 0, 0, 0) * (n - 2)
                atteso = (CELLA.pack(n, 0, 0, 0) + CELLA.pack(*PRIMA)
                          + CELLA.pack(*PRIMA[:3], n - 2) + CELLA.pack(0, 1, 0, 0) * (n - 2))
                self.assertEqual(canale.esegui(dati), atteso)
                for dati, atteso in immagini():
                    self.assertEqual(canale.esegui(codifica(dati)), codifica(atteso))
            for dati in rifiuti():
                with self.subTest(ingresso=dati), Canale(uscita, ingressi=4, uscite=4) as canale:
                    with self.assertRaises(RifiutoLotto):
                        canale.esegui(codifica(dati))
            with Canale(uscita, ingressi=4, uscite=4) as canale:
                with self.assertRaises(RifiutoLotto):
                    canale.esegui(CELLA.pack(*VUOTA) + CELLA.pack(*FOGLIA) * 65536)

# SPDX-License-Identifier: Apache-2.0
"""Accettare, esigere e avanzare con vincoli di riga indipendenti."""

import platform
import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path
from struct import pack

from tale import comando
from tale.canale import Canale, RifiutoLotto
from tale.dimostra import ErroreProva, dimostra
from tale.interprete import interpreta
from tale.modello import leggi
from tale.moduli import leggi_modulo


FONTE = Path(__file__).resolve().parents[1] / "compilatore/delimitatori.tale"
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"


def atteso(letto, atteso, obbligo, fine, fuori_costante, fuori_legame):
    # Riproduce l'ordine osservabile del lettore al primo avvio.
    if obbligo in (0, 1) and (fine or letto != atteso):
        return 0, obbligo
    if fuori_costante:
        return 0, 2
    if fuori_legame:
        return 0, 3
    if fine:
        return 0, 4
    return 1, 0


def lotto(letti, attesi):
    dati, risultati = bytearray(), bytearray()
    for riga in product(letti, attesi, range(3), range(2), range(2), range(2)):
        dati.extend(pack("<6q", *riga))
        risultati.extend(pack("<2q", *atteso(*riga)))
    return bytes(dati), bytes(risultati)


def fuori_dominio():
    for indice, (minimo, massimo) in enumerate(((0, 63), (1, 63), (0, 2), (0, 1), (0, 1), (0, 1))):
        for valore in (minimo - 1, massimo + 1):
            riga = [1, 1, 0, 0, 0, 0]
            riga[indice] = valore
            yield tuple(riga)


class Delimitatori(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dati = FONTE.read_bytes()
        cls.programma, _ = leggi_modulo(FONTE, cls.dati)
        cls.obblighi = dimostra(cls.programma)

    def test_uguaglianza_assenza_estremi_e_tutti_i_conflitti(self):
        ingresso, esito = lotto((0, 1, 2, 63), (1, 2, 63))
        self.assertEqual(interpreta(self.programma, [ingresso]), esito)
        valida = pack("<6q", 1, 1, 1, 0, 0, 0)
        for riga in fuori_dominio():
            with self.subTest(riga=riga), self.assertRaisesRegex(ValueError, "riga 2.*precondizione"):
                interpreta(self.programma, [valida + pack("<6q", *riga)])

    def test_il_contratto_esclude_il_consumo_a_fine_testo_e_la_precedenza_invertita(self):
        testo = self.dati.decode()
        for prima, dopo, esempio in (
            ("letto != atteso o fine == 1", "letto != atteso", "fine = 1"),
            ("se obbligo < 2 e", "se obbligo <= 2 e", "obbligo = 2"),
            ("se fuori_costante != 0", "se fuori_costante != 0 e fuori_legame == 0",
             "fuori_costante = 1, fuori_legame = 1"),
            ("se fuori_legame != 0", "se fuori_legame != 0 e fine == 0",
             "fine = 1, fuori_costante = 0, fuori_legame = 1"),
            ("passo: 1, errore: 0", "passo: 0, errore: 0", "fine = 0"),
            ("passo: 0, errore: 4", "passo: 1, errore: 0", "obbligo = 2, fine = 1"),
        ):
            with self.subTest(variante=dopo):
                self.assertEqual(testo.count(prima), 1)
                programma = leggi(testo.replace(prima, dopo))
                with self.assertRaisesRegex(ErroreProva, f"Garanzia violata.*Controesempio.*{esempio}"):
                    dimostra(programma)

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_il_lotto_firmato_copre_tutto_il_dominio(self):
        immagine, piano = comando.prepara_lotto(self.programma)
        with comando.strumenti() as (scansiona, seleziona):
            riletto, materiale = leggi_modulo(FONTE, self.dati, scansiona)
            self.assertEqual((riletto, materiale), (self.programma, self.dati))
            self.assertEqual(dimostra(riletto), self.obblighi)
            self.assertEqual(comando.prepara_lotto(riletto, seleziona=seleziona), (immagine, piano))
        ingresso, esito = lotto(range(64), range(1, 64))
        with tempfile.TemporaryDirectory() as cartella:
            programma = Path(cartella) / "delimitatori"
            comando.pubblica(programma, immagine, eseguibile=True)
            with Canale(programma, ingressi=6, uscite=2) as canale:
                self.assertEqual(canale.esegui(ingresso), esito)
            valida = pack("<6q", 1, 1, 1, 0, 0, 0)
            # Una pagina da 16 KiB contiene 256 transizioni (6 + 2 parole).
            # Il canale deve scartare anche il primo blocco già ricevuto.
            with Canale(programma, ingressi=6, uscite=2) as canale:
                with self.assertRaises(RifiutoLotto):
                    canale.esegui(valida * 256 + pack("<6q", 0, 0, 2, 1, 0, 0))
                self.assertIsNone(canale.processo)
            for riga in fuori_dominio():
                with self.subTest(riga=riga), Canale(programma, ingressi=6, uscite=2) as canale:
                    with self.assertRaises(RifiutoLotto):
                        canale.esegui(valida + pack("<6q", *riga))

# SPDX-License-Identifier: Apache-2.0
"""Verifica i riferimenti ai figli e l'ordine dei nodi prodotti per ogni operatore."""

import platform
import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path
from struct import iter_unpack, pack, unpack
from unittest.mock import patch

from tale.canale import Canale, RifiutoLotto
from tale.comando import pubblica, strumenti
from tale.dimostra import ErroreProva, dimostra
from tale.interprete import interpreta
from tale.lotto_nativo import immagine_lotto
from tale.modello import leggi


FONTE = Path(__file__).resolve().parents[1] / "compilatore/nodi.tale"
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"
MASSIMO = 2**63 - 1


def attesi(primo, secondo, sinistro, destro):
    segno = chr(primo) + (chr(secondo) if secondo else "")
    if not destro:
        codice = {"-": 126, "no": 110}.get(segno)
    elif segno == "im":
        # A implica B equivale a (non A) o B. -1 richiama il nodo appena emesso.
        return (110, sinistro, 0, 111, -1, destro)
    elif segno in ("+", "-", "*", "<", ">", "e", "o"):
        codice = primo
    else:
        codice = {"==": 61, "!=": 33, "<=": 316, ">=": 318}.get(segno)
    if codice is None:
        return (0,) * 6
    return (codice, sinistro, destro, 0, 0, 0)


class Nodi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.testo = FONTE.read_text(encoding="utf-8")
        cls.programma = leggi(cls.testo)
        dimostra(cls.programma)
        if NATIVO:
            cartella = tempfile.TemporaryDirectory()
            cls.addClassCleanup(cartella.cleanup)
            cls.eseguibile = Path(cartella.name) / "nodi"
            pubblica(cls.eseguibile, immagine_lotto(cls.programma), eseguibile=True)

    def test_implica_deve_riferirsi_alla_negazione_appena_emessa(self):
        errato = self.testo.replace("radice: Nodo { codice: 111, sinistro: -1",
                                    "radice: Nodo { codice: 111, sinistro: sinistro", 1)
        self.assertNotEqual(errato, self.testo)
        with self.assertRaisesRegex(ErroreProva, "Garanzia violata.*primo = 105.*secondo = 109"):
            dimostra(leggi(errato))

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_il_lettore_rifiuta_figli_invertiti_e_riferimento_locale_errato(self):
        testo = """pubblica funzione prova(x: Intero) restituisce Intero
    garantisce { vero implica non falso }
{ x - 3 }
"""
        esegui = Canale.esegui

        def altera(canale, dati):
            risposta = esegui(canale, dati)
            if canale.percorso.name != "nodi":
                return risposta
            riga = unpack("<4q", dati)
            if riga[:2] != coppia:
                return risposta
            esito = unpack("<6q", risposta)
            self.assertEqual(esito, attesi(*riga))
            codice, sinistro, destro, radice, riferimento, figlio = esito
            if riferimento == -1:
                return pack("<6q", codice, sinistro, destro, radice, sinistro, figlio)
            self.assertNotEqual(sinistro, destro)
            return pack("<6q", codice, destro, sinistro, radice, riferimento, figlio)

        with strumenti() as (scansiona, _):
            self.assertEqual(leggi(testo, scansiona=scansiona), leggi(testo))
            for coppia in ((45, 0), (110, 111), (105, 109)):
                with self.subTest(coppia=coppia), patch.object(Canale, "esegui", altera):
                    with self.assertRaisesRegex(ValueError, "nodi"):
                        leggi(testo, scansiona=scansiona)

    def test_prefissi_infissi_e_coppie_estranee(self):
        codici = [*range(128), ord("≠"), ord("−"), 0x10FFFF]
        righe = [(primo, secondo, 7, destro)
                 for primo, secondo in product(codici, repeat=2) for destro in (0, 13)]
        for sinistro, destro in ((1, 1), (MASSIMO, 0), (1, MASSIMO), (MASSIMO, 1)):
            for primo, secondo in ((45, 0), (110, 111), (105, 109), (60, 61)):
                righe.append((primo, secondo, sinistro, destro))
        dati = b"".join(pack("<4q", *riga) for riga in righe)
        risposta = interpreta(self.programma, [dati])
        self.assertEqual(len(risposta), 48 * len(righe))
        for riga, esito in zip(righe, iter_unpack("<6q", risposta)):
            self.assertEqual(esito, attesi(*riga), riga)
        if NATIVO:
            with Canale(self.eseguibile, ingressi=4, uscite=6) as canale:
                self.assertEqual(canale.esegui(dati), risposta)

    def test_codici_e_riferimenti_fuori_dominio_annullano_il_lotto(self):
        valido = pack("<4q", 105, 109, 1, 2)
        for riga in ((105, 109, 0, 1), (105, 109, -1, 1), (105, 109, 1, -1),
                     (-1, 0, 1, 2), (0x110000, 0, 1, 2), (60, -1, 1, 2), (60, 0x110000, 1, 2)):
            dati = valido + pack("<4q", *riga)
            with self.subTest(riga=riga):
                with self.assertRaisesRegex(ValueError, "riga 2.*precondizione"):
                    interpreta(self.programma, [dati])
                if NATIVO:
                    with Canale(self.eseguibile, ingressi=4, uscite=6) as canale:
                        with self.assertRaises(RifiutoLotto):
                            canale.esegui(dati)

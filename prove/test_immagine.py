# SPDX-License-Identifier: Apache-2.0
"""Il caricatore deve vedere esattamente il testo sottoposto al riscontro."""

from pathlib import Path
from struct import pack_into
import unittest
from unittest.mock import patch

from tale import nativo, lotto_nativo
from tale.modello import leggi
from tale.riscontro import controlla_salti


class Immagine(unittest.TestCase):
    def setUp(self):
        self.programma = leggi(Path("esempi/massimo.tale").read_text(encoding="utf-8"))

    def test_ingresso_spostato_con_calcolo_intatto(self):
        originale = nativo._macho

        def sposta(codice):
            dati = bytearray(originale(codice))
            indice = dati.index(bytes.fromhex("2800008018000000"))
            pack_into("<Q", dati, indice + 8, 16388)
            return bytes(dati)

        for modulo, genera in ((nativo, nativo.immagine), (lotto_nativo, lotto_nativo.immagine_lotto)):
            with self.subTest(modulo=modulo.__name__), patch.object(modulo, "_macho", sposta):
                with self.assertRaisesRegex(ValueError, "Mach-O"):
                    genera(self.programma)

    def test_salti_fuori_sezione_e_dentro_le_diagnosi(self):
        codice = nativo.testo_immagine(nativo.immagine(self.programma))
        messaggio = codice.index(b"Attendevo") // 4
        for parola in (0x17FFFFFF, 0x94000000 | (len(codice) // 4),
                       0x54FFFFE0, 0x14000000 | messaggio, 0x54000001 | (messaggio << 5)):
            with self.subTest(parola=hex(parola)), self.assertRaisesRegex(ValueError, "Salto"):
                controlla_salti(parola.to_bytes(4, "little") + codice[4:], messaggi=True)

    def test_lunghezza_della_diagnosi_e_indirizzo_del_testo(self):
        codice = nativo.testo_immagine(nativo.immagine(self.programma))
        posizione = codice.index(b"Attendevo")
        for indice in (posizione - 28, posizione - 24, posizione - 4):
            alterato = bytearray(codice)
            alterato[indice] ^= 1
            with self.subTest(indice=indice), self.assertRaisesRegex(ValueError, "Mach-O"):
                controlla_salti(alterato, messaggi=True)

    def test_nessuna_istruzione_estranea_prima_del_calcolo(self):
        originale = nativo._macho

        def sostituisci(codice):
            return originale(bytes.fromhex("1f2003d5") + codice[4:])

        with patch.object(nativo, "_macho", sostituisci):
            with self.assertRaisesRegex(ValueError, "Mach-O"):
                nativo.immagine(self.programma)

    def test_profilo_e_limiti(self):
        dati = nativo.immagine(self.programma)
        # Comandi, sezioni e caricatore del profilo TALE, indicizzati dal file.
        for dove in (0, 4, 12, 16, 20, 24, 32, 36, 104, 108, 128, 136, 144, 152,
                     160, 164, 168, 176, 192, 208, 216, 224, 240, 256, 280, 288,
                     296, 312, 340, 376, 424, 440, 448, 456, 464, 16383, len(dati)-1):
            with self.subTest(posizione=dove):
                copia = bytearray(dati)
                copia[dove] ^= 1
                with self.assertRaisesRegex(ValueError, "Mach-O"):
                    nativo.testo_immagine(copia)
        for taglio in (0, 31, 32, 463, 16384, len(dati)-1):
            with self.subTest(taglio=taglio), self.assertRaisesRegex(ValueError, "Mach-O"):
                nativo.testo_immagine(dati[:taglio])

    def test_dimensione_esatta_anche_su_due_pagine(self):
        for byte in (4, 16380, 16384, 16388):
            codice = b"\\x1f\\x20\\x03\\xd5" * (byte // 4)
            self.assertEqual(nativo.testo_immagine(nativo._macho(codice)), codice)

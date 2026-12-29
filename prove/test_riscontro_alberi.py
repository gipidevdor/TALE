# SPDX-License-Identifier: Apache-2.0
"""Le letture e la riduzione devono restare fra le guardie e il rilascio."""

from pathlib import Path
from struct import iter_unpack, pack_into
import unittest
from unittest.mock import patch

from tale import albero_nativo, nativo
from tale.dimostra import dimostra
from tale.modello import leggi
from tale.riscontro import testo_immagine


class RiscontroAlberi(unittest.TestCase):
    def test_isolamento_delle_celle_e_rilascio(self):
        fonte = Path(__file__).resolve().parents[1] / "esempi/cardinalità.tale"
        programma = leggi(fonte.read_text(encoding="utf-8"))
        dimostra(programma)
        albero = programma.catena
        dati = testo_immagine(albero_nativo.prepara_albero(albero)[0])
        parole = [p for p, in iter_unpack("<I", dati)]
        riserva = parole.index(0xD28018B0)
        limite = parole.index(0xAB01137C)
        foglia = parole.index(0xEB1C033F)
        figli = parole.index(0xF100801F)
        passo = parole.index(0xD1008339)
        rilascio = parole.index(0xD2800930)
        interventi = [
            ("manca la prima foglia", riserva - 6, 0x91000301),
            ("area eseguibile", riserva - 4, 0xD28000E2),
            ("area condivisa", riserva - 3, 0xD2820023),
            ("mmap fallita ignorata", riserva + 2, parole[riserva + 2] ^ 1),
            ("puntatore iniziale errato", limite - 2, 0xAA0103F9),
            ("limite raddoppiato", limite, 0xAB01177C),
            ("riporto ignorato", limite + 1, parole[limite + 1] ^ 1),
            ("oltre la capienza", foglia + 1, parole[foglia + 1] ^ 10),  # HS diventa HI
            ("basta un figlio", figli, 0xF100401F),
            ("salta il controllo dei figli", figli + 1, parole[figli + 1] + 32),
            ("riduce dal secondo", passo, 0xD1004339),
            ("scambia i risultati", passo + 1, 0xA9403335),
            ("legge dopo l'ultimo", passo + 2, 0xA9423735),
            ("misura destra due volte", passo + 3, 0x8B0D01AE),
            ("misura senza radice", passo + 4, 0x910001CE),
            ("saltano due celle", parole.index(0xA8813B20), 0xA8823B20),
            ("radice assente", parole.index(0xF100403F), 0xF100003F),
            ("legge la radice dalla cella libera", rilascio - 3, 0xF9400333),
            ("rilascio dall'indirizzo errato", rilascio - 2, 0xAA1903E0),
            ("lunghezza troncata", rilascio - 1, 0xCB190381),
            ("rilettura dopo il rilascio", rilascio + 3, 0xF9400360),
        ]
        completa = nativo._Codice.completa
        for caso, posizione, nuova in interventi:
            def altera(codice):
                testo = bytearray(completa(codice))
                self.assertEqual(testo, dati)
                self.assertNotEqual(parole[posizione], nuova)
                pack_into("<I", testo, 4 * posizione, nuova)
                return bytes(testo)

            with self.subTest(caso=caso), patch.object(nativo._Codice, "completa", altera):
                with self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                    albero_nativo.prepara_albero(albero)

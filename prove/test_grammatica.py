# SPDX-License-Identifier: Apache-2.0
"""Gli esempi completi delle guide devono superare la verifica dei contratti."""

import json
import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tale.dimostra import dimostra
from tale.lotto_nativo import immagine_lotto
from tale.moduli import leggi_modulo
from tale.nativo import immagine


RADICE = Path(__file__).resolve().parents[1]


class Grammatica(unittest.TestCase):
    def test_programmi_delle_guide(self):
        manuale = RADICE / "manuale"
        edizioni = json.loads((manuale / "edizioni.json").read_text(encoding="utf-8"))
        edizione = manuale / edizioni[-1]
        for capitolo in ("lingua", "sintassi", "espressioni", "funzioni", "ricorsione", "scansione"):
            testo = (edizione / (capitolo + ".md")).read_text(encoding="utf-8")
            esempi = re.findall(r"^```tale\n(.*?)^```$", testo, re.M | re.S)
            self.assertTrue(esempi, capitolo)
            with TemporaryDirectory() as cartella:
                for fonte in esempi:
                    with self.subTest(capitolo=capitolo, inizio=fonte.splitlines()[0]):
                        # Ogni direttiva «usa» risolve una funzione già presentata
                        # nello stesso capitolo, come nella verifica del manuale.
                        firma = re.search(r"^pubblica funzione (\w+)", fonte, re.M)
                        self.assertIsNotNone(firma)
                        file = Path(cartella) / (firma[1] + ".tale")
                        file.write_text(fonte, encoding="utf-8")
                        programma, _ = leggi_modulo(file, file.read_bytes())
                        dimostra(programma)
                        genera = immagine_lotto if programma.sequenza else immagine
                        self.assertTrue(genera(programma))

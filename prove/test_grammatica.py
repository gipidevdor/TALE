# SPDX-License-Identifier: Apache-2.0
"""Gli esempi completi delle guide devono superare la verifica dei contratti."""

import re
import unittest
from pathlib import Path

from tale.dimostra import dimostra
from tale.lotto_nativo import immagine_lotto
from tale.moduli import leggi_modulo
from tale.nativo import immagine


RADICE = Path(__file__).resolve().parents[1]


class Grammatica(unittest.TestCase):
    def test_programmi_delle_guide(self):
        for guida in ("lingua.md", "sintassi.md"):
            testo = (RADICE / "docs" / guida).read_text(encoding="utf-8")
            programmi = re.findall(r"^```tale\n(.*?)^```$", testo, re.M | re.S)
            completi = [fonte for fonte in programmi if "pubblica funzione" in fonte]
            self.assertTrue(completi, guida)
            for fonte in completi:
                with self.subTest(guida=guida, inizio=fonte.splitlines()[0]):
                    # La guida colloca i moduli importati accanto agli esempi.
                    percorso = RADICE / "esempi" / "guida.tale"
                    programma, _ = leggi_modulo(percorso, fonte.encode("utf-8"))
                    dimostra(programma)
                    genera = immagine_lotto if programma.sequenza else immagine
                    self.assertTrue(genera(programma))

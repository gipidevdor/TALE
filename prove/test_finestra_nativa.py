# SPDX-License-Identifier: Apache-2.0
"""La finestra scelta durante l’esecuzione protegge un byte della fascia."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tale.riscontro import testo_immagine


RADICE = Path(__file__).resolve().parents[1]
FINESTRA = RADICE / "esempi/finestra.tale"
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"


class FinestraNativa(unittest.TestCase):
    def talec(self, fonte, *argomenti, dati="", codice=0):
        esito = subprocess.run([RADICE / "talec", fonte, *argomenti], input=dati, cwd=fonte.parent,
                               text=True, capture_output=True, timeout=30)
        self.assertEqual(esito.returncode, codice, esito.stderr)
        return esito

    def test_il_primo_byte_resta_libero_per_entrambe_le_scelte(self):
        casi = [(tono, posizione) for tono in range(256) for posizione in (1, 2)]
        dati = "".join(f"{tono} {posizione}\n" for tono, posizione in casi)
        atteso = "".join(f"{tono if posizione == 1 else 255 - tono}\n" for tono, posizione in casi)
        modi = ("--interpreta", "--compila") if NATIVO else ("--interpreta",)
        for modo in modi:
            with self.subTest(modo=modo):
                esito = self.talec(FINESTRA, modo, "--lotto", "-", dati=dati)
                self.assertEqual(esito.stdout, atteso)

    @unittest.skipUnless(NATIVO, "macOS arm64")
    def test_lo_stesso_codice_arm64_della_scelta_diretta(self):
        testo = FINESTRA.read_text(encoding="utf-8")
        firma = testo.split("    sia dati =", 1)[0]
        diretto = firma + "    se posizione < 2 { tono } altrimenti { 255 - tono }\n}\n"
        immagini = []
        with tempfile.TemporaryDirectory() as area:
            fonte = Path(area) / FINESTRA.name
            binario = fonte.with_suffix("")
            for sorgente in (testo, diretto):
                fonte.write_text(sorgente, encoding="utf-8")
                self.talec(fonte, "-o", binario)
                immagini.append(testo_immagine(binario.read_bytes(), firmata=True))
                for posizione, atteso in ((1, "63\n"), (2, "192\n")):
                    valore = subprocess.check_output([binario, "63", str(posizione)], text=True, timeout=10)
                    self.assertEqual(valore, atteso)
        self.assertEqual(immagini[0], immagini[1])

    def test_basta_una_posizione_illegale_per_fermare_la_compilazione(self):
        testo = FINESTRA.read_text(encoding="utf-8")
        varianti = (
            ("posizione <= 2", "posizione <= 3", "[3, 4) fuori dai limiti di «fascia» [0, 3)"),
            ("scrivi dati[1] = 0", "scrivi dati[2] = 0", "[2, 3) è in conflitto con [2, 3)"),
        )
        with tempfile.TemporaryDirectory() as area:
            fonte = Path(area) / FINESTRA.name
            for prima, dopo, motivo in varianti:
                with self.subTest(dopo=dopo):
                    self.assertEqual(testo.count(prima), 1)
                    fonte.write_text(testo.replace(prima, dopo), encoding="utf-8")
                    errore = self.talec(fonte, "--verifica", codice=1)
                    self.assertEqual(errore.stdout, "")
                    self.assertIn(str(fonte), errore.stderr)
                    self.assertIn(motivo, errore.stderr)

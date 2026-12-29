# SPDX-License-Identifier: Apache-2.0
"""Dai due byte ASCII al prefisso decimale attraverso due chiamate ad accumula."""

import platform
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


RADICE = Path(__file__).resolve().parents[1]
FONTE = RADICE / "compilatore/coppia.tale"
ACCUMULA = RADICE / "compilatore/accumula.tale"


class Cifre(unittest.TestCase):
    def test_ogni_byte_deve_essere_una_cifra(self):
        subprocess.run(["./talec", FONTE, "--verifica"], check=True, capture_output=True)
        with tempfile.TemporaryDirectory() as cartella:
            shutil.copyfile(ACCUMULA, Path(cartella) / ACCUMULA.name)
            variante = Path(cartella) / "oltre.tale"
            for limite, valore in (("primo >= 48", "primo >= 47"), ("secondo <= 57", "secondo <= 58")):
                with self.subTest(valore=valore):
                    variante.write_text(FONTE.read_text(encoding="utf-8").replace(limite, valore),
                                        encoding="utf-8")
                    esito = subprocess.run(["./talec", variante, "--verifica"], capture_output=True,
                                           text=True, timeout=15)
                    self.assertEqual(esito.returncode, 1)
                    self.assertIn("Precondizione di accumula", esito.stderr)

    @unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64",
                         "richiede macOS su Apple Silicon")
    def test_tutte_le_coppie_native_e_i_due_confini(self):
        with tempfile.TemporaryDirectory() as cartella:
            programma = Path(cartella) / "coppia"
            subprocess.run(["./talec", FONTE, "-o", programma], check=True, capture_output=True)
            for valore in range(100):
                cifre = f"{valore:02d}".encode("ascii")
                with self.subTest(cifre=cifre):
                    uscita = subprocess.check_output([programma, *map(str, cifre)], timeout=5)
                    self.assertEqual(uscita, f"{-valore}\n".encode("ascii"))

            for coppia in (b"/0", b"0/", b":9", b"9:"):
                with self.subTest(coppia=coppia):
                    esito = subprocess.run([programma, *map(str, coppia)], capture_output=True, timeout=5)
                    self.assertEqual(esito.returncode, 65)
                    self.assertEqual(esito.stdout, b"")
                    self.assertIn(b"precondizione", esito.stderr)

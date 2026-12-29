# SPDX-License-Identifier: Apache-2.0
"""Confronta la parola calcolata in TALE con quella emessa per una scelta."""

import platform
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tale.modello import leggi
from tale.nativo import _prepara


RADICE = Path(__file__).resolve().parents[1]
FONTE = RADICE / "compilatore/seleziona.tale"


class Seleziona(unittest.TestCase):
    def test_condizione_invertita(self):
        # LE al posto di GT cambia la scelta anche a registri invariati.
        testo = FONTE.read_text(encoding="utf-8").replace("12 * 4096", "13 * 4096")
        with tempfile.TemporaryDirectory() as cartella:
            variante = Path(cartella) / "errata.tale"
            variante.write_text(testo, encoding="utf-8")
            prova = subprocess.run(["./talec", variante, "--verifica"], capture_output=True,
                                   text=True, timeout=15)
            self.assertEqual(prova.returncode, 1)
            self.assertIn("Controesempio", prova.stderr)

    @unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64",
                         "richiede macOS su Apple Silicon")
    def test_parola_del_generatore(self):
        massimo = (RADICE / "esempi/massimo.tale").read_text(encoding="utf-8")
        # Scambiando i parametri nella firma si scambiano anche i registri.
        invertito = massimo.replace("primo: Intero, secondo: Intero",
                                    "secondo: Intero, primo: Intero")
        with tempfile.TemporaryDirectory() as cartella:
            programma = Path(cartella) / "seleziona"
            subprocess.run(["./talec", FONTE, "-o", programma], check=True, capture_output=True)

            def esegui(vero, falso):
                return subprocess.run([programma, str(vero), str(falso)], capture_output=True,
                                      text=True, timeout=5)

            for testo, vero, falso in ((massimo, 19, 21), (invertito, 21, 19)):
                with self.subTest(vero=vero, falso=falso):
                    _, corpo, _ = _prepara(leggi(testo))
                    # Isola CSEL senza usare i campi dei registri o la condizione.
                    scelte = [parola for parola, in struct.iter_unpack("<I", corpo)
                              if parola & 0xFFE00C00 == 0x9A800000]
                    esito = esegui(vero, falso)
                    self.assertEqual(esito.returncode, 0, esito.stderr)
                    self.assertEqual(scelte, [int(esito.stdout)])

            for vero, falso in ((0, 0), (30, 30)):
                esito = esegui(vero, falso)
                self.assertEqual(esito.returncode, 0, esito.stderr)
                self.assertEqual(int(esito.stdout), 0x9A80C000 + falso * 65536 + vero * 32)
            for escluso in (-1, 18, 31):
                for coppia in ((escluso, 0), (0, escluso)):
                    with self.subTest(coppia=coppia):
                        esito = esegui(*coppia)
                        self.assertEqual(esito.returncode, 65)
                        self.assertIn("precondizione", esito.stderr)
                        self.assertEqual(esito.stdout, "")

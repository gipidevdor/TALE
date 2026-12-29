# SPDX-License-Identifier: Apache-2.0
"""La prima differenza di lunghezza ferma la lettura dei lotti."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


RADICE = Path(__file__).resolve().parents[1]
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"


@unittest.skipUnless(NATIVO, "serve un Mac arm64")
class Serie(unittest.TestCase):
    def test_dimensione_del_secondo_lotto_prima_di_aprire_il_terzo(self):
        with tempfile.TemporaryDirectory() as cartella:
            primo = Path(cartella) / "primo.txt"
            secondo = Path(cartella) / "secondo.txt"
            terzo = Path(cartella) / "inesistente.txt"
            secondo.write_text("3 7\n")
            for dati, attese in (("12 7\n0 4\n", 2), ("", 0)):
                with self.subTest(attese=attese):
                    primo.write_text(dati)
                    esito = subprocess.run(
                        [RADICE / "talec", RADICE / "esempi/sequenza.tale",
                         "--lotto", primo, "--lotto", secondo, "--lotto", terzo],
                        text=True, capture_output=True, timeout=30,
                    )
                    self.assertEqual((esito.returncode, esito.stdout), (1, ""), esito.stderr)
                    self.assertIn(f"Lotto 2 ({secondo})", esito.stderr)
                    self.assertIn("stessa dimensione", esito.stderr)
                    self.assertIn(f"Righe attese: {attese}, righe lette: 1.", esito.stderr)
                    self.assertNotIn(str(terzo), esito.stderr)

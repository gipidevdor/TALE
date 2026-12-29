# SPDX-License-Identifier: Apache-2.0
"""Esecuzione persistente con preferenza Neural Engine controllata nel piano."""

import platform
from pathlib import Path
from struct import pack
import subprocess
import sys
import tempfile
import unittest

from tale.modello import leggi
from tale.rete import configurazione


@unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64"
                     and tuple(map(int, platform.mac_ver()[0].split(".")[:2])) >= (14, 4),
                     "serve macOS 14.4 o successivo su Apple Silicon")
class Neurale(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cartella = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cartella.cleanup)
        cls.binario = Path(cartella.name) / "neurale"
        subprocess.run(["swiftc", "-O", "strumenti/neurale.swift", "-o", cls.binario],
                       check=True, timeout=90)

    def test_piano_e_lotti_successivi(self):
        programma = leggi(Path("esempi/campioni.tale").read_text(encoding="utf-8"))
        coppie = [(i % 1001 - 500, (i * 43) % 1001 - 500) for i in range(65539)]
        blocco = b"".join(pack("<qq", x, y) for x, y in coppie)
        configurata = configurazione(programma, blocco)
        with subprocess.Popen([self.binario], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE) as processo:
            try:
                processo.stdin.write(pack("<I", len(configurata)) + configurata)
                processo.stdin.flush()
                piano = processo.stderr.readline().decode()
                if "Neural Engine non disponibile: indisponibile" in piano:
                    self.skipTest("Il piano Core ML non preferisce il Neural Engine.")
                self.assertIn("preferenza Neural Engine per affine", piano)
                for quanti in (len(coppie), 7):
                    processo.stdin.write(pack("<I", quanti) + blocco[:16 * quanti])
                    processo.stdin.flush()
                    esiti = processo.stdout.read(8 * quanti)
                    attesi = b"".join(pack("<q", max(0, 2*x - y + 3)) for x, y in coppie[:quanti])
                    self.assertEqual(esiti, attesi)
                processo.stdin.write(pack("<Iqq", 1, -(2**63), 0))
                processo.stdin.flush()
                self.assertEqual(processo.wait(timeout=10), 65)
                self.assertEqual(processo.stdout.read(), b"")
            finally:
                if processo.poll() is None:
                    processo.kill()

    def test_rifiuta_una_specifica_fuori_limite(self):
        dati = b'{"a":2049,"b":0,"c":0}'
        esito = subprocess.run([self.binario], input=pack("<I", len(dati)) + dati,
                               capture_output=True, timeout=10)
        self.assertEqual(esito.returncode, 65)
        self.assertEqual(esito.stdout, b"")

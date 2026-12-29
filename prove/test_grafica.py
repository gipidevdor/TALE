# SPDX-License-Identifier: Apache-2.0
"""Protocollo a lotti e calcolo effettivo sulla GPU del Mac."""

import platform
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


RADICE = Path(__file__).resolve().parents[1]
NUCLEO = b"""
#include <metal_stdlib>
using namespace metal;
kernel void calcola(device const long2* dati [[buffer(0)]],
                    device long* risultati [[buffer(1)]],
                    uint i [[thread_position_in_grid]]) {
    long x = dati[i].x, y = dati[i].y;
    risultati[i] = x > y ? x * y + x : y - x;
}
"""


def intestazione(testo):
    return struct.pack("<I", len(testo)) + testo


@unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64"
                     and shutil.which("swiftc"), "richiede Apple Silicon, Metal e swiftc")
class Grafica(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cartella = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cartella.cleanup)
        cls.programma = Path(cartella.name) / "grafica"
        subprocess.run(["swiftc", "-O", RADICE / "strumenti/grafica.swift", "-o", cls.programma],
                       check=True, timeout=90)

    def test_piu_lotti_con_interi_a_64_bit(self):
        ingresso = bytearray(intestazione(NUCLEO))
        attesi = bytearray()
        for lotto in ([(0, 0)], [], [(2**63 - 1, 0), (-2**63, -1), (2**32, 7)],
                      [(i - 600, 500 - i) for i in range(1201)]):
            ingresso.extend(struct.pack("<I", len(lotto)))
            for x, y in lotto:
                ingresso.extend(struct.pack("<qq", x, y))
                attesi.extend(struct.pack("<q", x * y + x if x > y else y - x))
        esito = subprocess.run([self.programma], input=ingresso, capture_output=True, timeout=20)
        self.assertEqual(esito.returncode, 0, esito.stderr)
        self.assertEqual(esito.stdout, attesi)

    def test_rifiuta_flusso_incompleto_o_errato(self):
        for dati in (b"", b"\x01", intestazione(b"\xff"), intestazione(b"// nessun nucleo"),
                     intestazione(NUCLEO) + b"\x01", intestazione(NUCLEO) + struct.pack("<Iq", 1, 5)):
            with self.subTest(byte=len(dati)):
                esito = subprocess.run([self.programma], input=dati, capture_output=True, timeout=20)
                self.assertNotEqual(esito.returncode, 0)
                self.assertEqual(esito.stdout, b"")
                self.assertIn(b"Grafica:", esito.stderr)

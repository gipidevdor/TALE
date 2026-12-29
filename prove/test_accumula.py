# SPDX-License-Identifier: Apache-2.0
"""Lo stesso passo decimale nel lettore delle costanti e nel programma nativo."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tale.modello import Errore, leggi


RADICE = Path(__file__).resolve().parents[1]
FONTE = RADICE / "compilatore/accumula.tale"
SOGLIA = -922337203685477580
MINIMO = -(1 << 63)


def costante(testo):
    funzione = f"""pubblica funzione prova(x: Intero) restituisce Intero
        garantisce {{ risultato == x }}
        {{ {testo} }}"""
    return leggi(funzione).corpo.valore


class Accumula(unittest.TestCase):
    def setUp(self):
        cartella = tempfile.TemporaryDirectory()
        self.addCleanup(cartella.cleanup)
        self.base = Path(cartella.name)

    def test_contratto_e_ultima_cifra(self):
        obblighi = self.base / "accumula.smt2"
        subprocess.run(["./talec", FONTE, "--verifica"], check=True, capture_output=True)
        subprocess.run(["./talec", FONTE, "--obblighi", obblighi], check=True, capture_output=True)
        prova = subprocess.run(["z3", "-smt2", obblighi], check=True, capture_output=True,
                               text=True, timeout=15)
        self.assertEqual(prova.stdout.splitlines(), ["unsat"] * 5)

        # Ammettere il nove al confine rende la sottrazione impossibile.
        variante = self.base / "troppo.tale"
        variante.write_text(FONTE.read_text(encoding="utf-8").replace("cifra <= 8", "cifra <= 9"),
                            encoding="utf-8")
        errore = subprocess.run(["./talec", variante, "--verifica"], capture_output=True, text=True)
        self.assertEqual(errore.returncode, 1)
        self.assertIn(f"Controesempio: prefisso = {SOGLIA}, cifra = 9", errore.stderr)

    def test_segno_delle_costanti(self):
        self.assertEqual(costante("9223372036854775807"), -MINIMO - 1)
        self.assertEqual(costante("-9223372036854775808"), MINIMO)
        for valore in ("9223372036854775808", "-9223372036854775809"):
            with self.subTest(valore=valore), self.assertRaisesRegex(Errore, "64 bit"):
                costante(valore)

    @unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64",
                         "richiede macOS su Apple Silicon")
    def test_accumulo_nativo_e_lettura_delle_costanti(self):
        programma = self.base / "accumula"
        subprocess.run(["./talec", FONTE, "-o", programma], capture_output=True, check=True)

        def esegui(prefisso, cifra):
            return subprocess.run([programma, str(prefisso), str(cifra)], text=True,
                                  capture_output=True, timeout=5)

        for prefisso in (0, -12, SOGLIA + 1, SOGLIA, SOGLIA - 1, MINIMO):
            for cifra in range(10):
                with self.subTest(prefisso=prefisso, cifra=cifra):
                    testo = f"-{abs(prefisso)}{cifra}"
                    esito = esegui(prefisso, cifra)
                    try:
                        valore = costante(testo)
                    except Errore:
                        self.assertLess(int(testo), MINIMO)
                        self.assertEqual(esito.returncode, 65)
                        self.assertIn("precondizione", esito.stderr)
                        self.assertEqual(esito.stdout, "")
                    else:
                        self.assertEqual(valore, int(testo))
                        self.assertEqual(esito.returncode, 0, esito.stderr)
                        self.assertEqual(esito.stdout, f"{valore}\n")

        for prefisso, cifra in ((1, 0), (0, -1), (0, 10)):
            with self.subTest(prefisso=prefisso, cifra=cifra):
                esito = esegui(prefisso, cifra)
                self.assertEqual(esito.returncode, 65)
                self.assertIn("precondizione", esito.stderr)
                self.assertEqual(esito.stdout, "")

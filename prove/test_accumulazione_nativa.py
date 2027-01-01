# SPDX-License-Identifier: Apache-2.0
"""Passo privato a tre valori e neutro del prodotto su ARM64."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tale.dimostra import ErroreProva, dimostra
from tale.modello import leggi
from tale.nativo import _prepara


PRIVATA = """
funzione differenza(n: Intero, x: Intero) restituisce Intero
    richiede { n >= 0 e n <= 10000000 e x >= -10000000 e x <= 0 }
    diminuisce { n }
    garantisce { risultato == x - n }
{ se n == 0 { x } altrimenti { differenza(n - 1, x) - 1 } }

pubblica funzione ingresso(a: Intero, b: Intero) restituisce Intero
    richiede { a >= 0 e a <= 10000000 e b >= -10000000 e b <= 0 }
    garantisce { risultato == b }
{ differenza(a, b) + a }
"""

# La delega diretta è candidata anche al percorso con chiamate sospese.
DELEGA = PRIVATA.replace("differenza(a, b) + a", "differenza(a, b)").replace(
    "risultato == b }", "risultato == b - a }")

PRODOTTO = """
pubblica funzione prodotto(n: Intero) restituisce Intero
    richiede { n >= 0 }
    diminuisce { n }
    garantisce { risultato == se n == 0 { 1 } altrimenti { 2 } }
{
    se n == 0 { 1 }
    altrimenti { (se n == 1 { 2 } altrimenti { 1 }) * prodotto(n - 1) }
}
"""


class AccumulazioneNativa(unittest.TestCase):
    def test_piano_privato_e_registro_supplementare(self):
        programma = leggi(PRIVATA)
        dimostra(programma)
        piano = _prepara(programma)[2]
        # 48 per la cornice che salva anche x22 e 48 per le espressioni.
        self.assertIn("; Pila massima: 96 byte", piano)
        self.assertIn("ricorsione con accumulatore", piano)
        self.assertIn("x19, x2, x21, x22.", piano)

    def test_delega_diretta_conserva_accumulatore_e_misura(self):
        programma = leggi(DELEGA)
        self.assertIsNone(programma.sospese)
        privata, = programma.funzioni
        self.assertIsNotNone(privata.accumulazione)
        dimostra(programma)
        ferma = DELEGA.replace("differenza(n - 1, x)", "differenza(n, x)")
        with self.assertRaisesRegex(ErroreProva, "Misura ricorsiva non decrescente"):
            dimostra(leggi(ferma))

    @unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64", "macOS arm64")
    def test_passi_con_accumulatore_neutro_e_ripristino_del_chiamante(self):
        for fonte, dati, attesi in (
            (PRIVATA, "0 -7\n17 0\n1000000 -13\n", "-7\n0\n-13\n"),
            (DELEGA, "0 -7\n17 -4\n1000000 -13\n", "-7\n-21\n-1000013\n"),
            (PRODOTTO, "0\n1\n1000000\n", "1\n2\n2\n"),
        ):
            with self.subTest(fonte=fonte), tempfile.TemporaryDirectory() as spazio:
                sorgente = Path(spazio) / "ingresso.tale"
                sorgente.write_text(fonte, encoding="utf-8")
                esito = subprocess.run(["./talec", sorgente, "--compila", "--lotto", "-"],
                                       input=dati, text=True, capture_output=True, timeout=30)
                self.assertEqual((esito.returncode, esito.stdout), (0, attesi), esito.stderr)

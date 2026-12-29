# SPDX-License-Identifier: Apache-2.0
"""Scelta della macchina e ripetibilità delle prove parallele."""

import unittest
from pathlib import Path
from struct import pack
from unittest.mock import patch

from tale.dimostra import dimostra, gruppi_di_prova
from tale.modello import leggi
from tale.nativo import _prepara
from tale.unita import piano_unita


class Unita(unittest.TestCase):
    def test_scelta_e_registri(self):
        _, _, piano = _prepara(leggi(Path("esempi/massimo.tale").read_text()))
        self.assertIn("CPU scalare", piano)
        self.assertIn("salti condizionati 0", piano)
        self.assertIn("selezioni 1", piano)
        self.assertIn("Letture esplicite: NZCV, x19, x21.", piano)
        self.assertIn("Scritture esplicite: NZCV, x0.", piano)
        self.assertIn("GPU Metal", piano)
        self.assertIn("Neural Engine", piano)

    def test_corpo_fuori_modello(self):
        for parola in (0xAA1203E0, 0xAA1303F2, 0xFFFFFFFF):
            with self.subTest(parola=parola), self.assertRaises(ValueError):
                piano_unita(pack("<I", parola))

    def test_gruppi_indipendenti(self):
        sorgente = """pubblica funzione ingresso(x: Intero) restituisce Intero
    garantisce { risultato == x }
{ copia(replica(x)) }

funzione copia(n: Intero) restituisce Intero
    garantisce { risultato == n }
{ n }

funzione replica(y: Intero) restituisce Intero
    garantisce { risultato == y }
{ y }
"""
        programma = leggi(sorgente)
        gruppi = [[f.nome for f in gruppo] for gruppo in gruppi_di_prova(programma)]
        self.assertEqual(gruppi, [["replica", "copia"], ["ingresso"]])
        with patch("tale.dimostra.os.cpu_count", return_value=1):
            serie = dimostra(programma)
        with patch("tale.dimostra.os.cpu_count", return_value=10):
            self.assertEqual(serie, dimostra(programma))

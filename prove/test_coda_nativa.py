# SPDX-License-Identifier: Apache-2.0
"""Ricorsione privata con scambio e chiamate che usano la pila."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from struct import pack
from unittest.mock import patch

from tale import registri
from tale.dimostra import ErroreProva, _risolvi, dimostra
from tale.modello import leggi
from tale.nativo import _prepara
from tale.unita import piano_unita


FONTE = """
funzione passo(n: Intero) restituisce Intero
    richiede { n > 0 }
    garantisce { risultato == n - 1 }
{ n - 1 }

funzione distanza(a: Intero, b: Intero) restituisce Intero
    richiede { a >= 0 e b >= 0 }
    diminuisce { a }
    garantisce { risultato == se a <= b { b - a } altrimenti { a - b } }
{
    se a == 0 { b }
    altrimenti se a > b { distanza(b, a) }
    altrimenti { distanza(passo(a), passo(b)) }
}

pubblica funzione ingresso(x: Intero, y: Intero) restituisce Intero
    richiede { x >= 0 e y >= 0 }
    garantisce { risultato == se x <= y { y } altrimenti { x } }
{ distanza(x, y) + se x <= y { x } altrimenti { y } }
"""


class CodaNativa(unittest.TestCase):
    def test_pila_indipendente_dai_passi(self):
        programma = leggi(FONTE)
        dimostra(programma)
        piano = _prepara(programma)[2]
        # 16 per il sinistro della somma, 32 per distanza, 16 per
        # il primo argomento e 32 per la chiamata a passo sul secondo.
        self.assertIn("; Pila massima: 96 byte", piano)
        self.assertIn("riprese 2", piano)
        self.assertIn("x19, x21.", piano)
        self.assertIn(registri.verifica_coda(), piano)

    def test_modello_alterato(self):
        modello = registri.verifica_coda()
        for modo in ("(not due)", "diretta", "deposito"):
            ipotesi = modello.split("(assert (not (and")[0]
            self.assertEqual(_risolvi(ipotesi + f"(assert {modo})\n(check-sat)"), "sat")
        for prima, dopo in (("(bvadd base (_ bv16 64))", "base"),
                            ("(ite due x1 x21)", "(ite due x0 x21)"),
                            ("(store dati base primo)", "(store dati sp primo)")):
            with self.subTest(alterazione=prima):
                errato = modello.replace(prima, dopo)
                self.assertNotEqual(errato, modello)
                with patch.object(registri, "_CODA", errato), self.assertRaises(ErroreProva):
                    registri.verifica_coda()
        with patch.object(registri, "_risolvi", return_value="unknown"):
            with self.assertRaisesRegex(ErroreProva, "inconclusa"):
                registri.verifica_coda()

    def test_solo_i_trasferimenti_previsti_possono_cambiare_i_parametri(self):
        for parola in (0xAA0003F3, 0xAA0103F5):
            dato = pack("<I", parola)
            with self.assertRaises(ValueError):
                piano_unita(dato)
            piano_unita(dato, ricorsiva=True)
            with self.assertRaises(ValueError):
                piano_unita(pack("<I", parola ^ (1 << 16)), ricorsiva=True)

    @unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64", "macOS arm64")
    def test_ramo_annidato_e_ripristino_del_chiamante(self):
        with tempfile.TemporaryDirectory() as cartella:
            sorgente = Path(cartella) / "ingresso.tale"
            sorgente.write_text(FONTE, encoding="utf-8")
            programma = sorgente.with_suffix("")
            subprocess.run(["./talec", sorgente, "-o", programma], capture_output=True,
                           text=True, timeout=30, check=True)
            for x, y in ((0, 0), (1, 0), (7, 4), (5, 11), (1000001, 1000000), (2**63 - 1, 1)):
                with self.subTest(x=x, y=y):
                    esito = subprocess.run([programma, str(x), str(y)], capture_output=True,
                                           text=True, timeout=5)
                    self.assertEqual((esito.returncode, esito.stdout), (0, f"{max(x, y)}\n"))

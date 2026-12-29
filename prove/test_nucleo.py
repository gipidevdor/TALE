# SPDX-License-Identifier: Apache-2.0
"""Ricontrollo della derivazione aritmetica senza risolutore nel PATH."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


RADICE = Path(__file__).resolve().parents[1]
SORGENTE = (RADICE / "esempi/dispari.tale").read_text(encoding="utf-8")
PROVA = (RADICE / "esempi/dispari.prova").read_text(encoding="utf-8")


class Nucleo(unittest.TestCase):
    def controlla(self, sorgente, prova, codice, motivo="Prova respinta"):
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "programma.tale"
            passi = Path(cartella) / "programma.prova"
            fonte.write_text(sorgente, encoding="utf-8")
            passi.write_text(prova, encoding="utf-8")
            esito = subprocess.run(
                [sys.executable, "-B", "-m", "tale.nucleo", fonte, passi],
                cwd=RADICE, env={**os.environ, "PATH": ""}, capture_output=True,
                text=True, timeout=10,
            )
        self.assertEqual(esito.returncode, codice, esito.stderr)
        if codice:
            self.assertEqual(esito.stdout, "")
            self.assertIn(motivo, esito.stderr)
            self.assertNotIn("Traceback", esito.stderr)

    def test_derivazione_senza_risolutore(self):
        self.controlla(SORGENTE, PROVA, 0)
        altro = PROVA.replace("testimone 1", "testimone 2")
        self.assertNotEqual(altro, PROVA)
        self.controlla(SORGENTE, altro, 0)

    def test_quadrato_fuori_dai_limiti_anche_con_dominio_concorde(self):
        esteso = SORGENTE.replace("3037000499", "3037000500")
        self.assertNotEqual(esteso, SORGENTE)
        # Aggiorniamo tutti i limiti: solo la somma finale supera Intero.
        n = 3037000500
        limiti = iter((n, n - 1, n - 1, (n - 1) ** 2, 2 * n, 2 * n - 1, n ** 2))
        righe = PROVA.splitlines()
        for indice, riga in enumerate(righe):
            if riga.startswith(("dominio ", "calcolo ")):
                righe[indice] = f"{riga.rsplit(' ', 1)[0]} {next(limiti)}"
        self.assertIsNone(next(limiti, None))
        self.controlla(esteso, "\n".join(righe) + "\n", 1, "fuori dai 64 bit")

    def test_ultimo_dispari_errato(self):
        errato = SORGENTE.replace("(2 * n - 1)", "(2 * n + 1)")
        self.assertNotEqual(errato, SORGENTE)
        self.controlla(errato, PROVA, 1)

    def test_prova_di_un_altra_funzione(self):
        altra = SORGENTE.replace("funzione dispari(", "funzione somma(")
        self.assertNotEqual(altra, SORGENTE)
        self.controlla(altra, PROVA, 1)

    def test_manca_la_giustificazione_di_un_calcolo(self):
        righe = PROVA.splitlines(keepends=True)
        righe.remove("calcolo n 1 - : 0 3037000498\n")
        self.controlla(SORGENTE, "".join(righe), 1)

    def test_testimone_escluso_e_assioma_estraneo(self):
        for prova in (PROVA.replace("testimone 1", "testimone 0"), PROVA + "assioma vero\n"):
            with self.subTest(prova=prova):
                self.assertNotEqual(prova, PROVA)
                self.controlla(SORGENTE, prova, 1)

    def test_il_corpo_senza_operazioni_identifica_il_programma(self):
        sorgente = """pubblica funzione copia(x: Intero) restituisce Intero
            richiede { x >= 0 e x <= 2 }
            garantisce { x == x }
            { x }"""
        prova = """aritmetica 1
funzione copia x
testimone 0
dominio 0 2
corpo x
garanzia x = x : 0 1 0
"""
        self.controlla(sorgente, prova, 0)
        self.controlla(sorgente.replace("{ x }", "{ 1 }"), prova, 1)
        self.controlla(sorgente, prova.replace("aritmetica 1", "aritmetica 2"), 1)

    def test_una_garanzia_falsa_anche_se_la_prova_la_riporta(self):
        sorgente = SORGENTE.replace("risultato == n * n", "risultato == n * n + 1")
        prova = PROVA.replace("garanzia risultato = n n * :", "garanzia risultato = n n * 1 + :")
        self.controlla(sorgente, prova, 1, "Identità non dimostrata")

    def test_rifiuta_un_intermedio_anche_se_si_annulla(self):
        sorgente = """pubblica funzione identità(x: Intero) restituisce Intero
            richiede { x >= 0 e x <= 1 }
            garantisce { risultato == x }
            { x + 9223372036854775807 - 9223372036854775807 }"""
        prova = """aritmetica 1
funzione identità x
testimone 0
dominio 0 1
calcolo x 9223372036854775807 + : 9223372036854775807 9223372036854775808
calcolo x 9223372036854775807 + 9223372036854775807 - : 0 1
corpo x 9223372036854775807 + 9223372036854775807 -
garanzia risultato = x : 0 1 0
"""
        self.controlla(sorgente, prova, 1, "fuori dai 64 bit")

    def test_intervallo_a_cavallo_dello_zero_e_segno_del_lemma(self):
        sorgente = """pubblica funzione doppio(x: Intero) restituisce Intero
            richiede { x >= -3 e x <= 2 }
            garantisce { risultato == x + x }
            dimostra { risultato - x == x }
            { 2 * x }"""
        prova = """aritmetica 1
funzione doppio x
testimone -3
dominio -3 2
calcolo 2 x * : -6 4
corpo 2 x *
lemma risultato x - = x : 0 1 0
garanzia risultato = x x + : 0 2 0
"""
        self.controlla(sorgente, prova, 0)
        self.controlla(sorgente, prova.replace("-6 4", "-5 4"), 1)
        self.controlla(sorgente, prova.replace("0 1 0", "0 -1 0"), 1)
        self.controlla(sorgente.replace("risultato - x", "risultato + x"),
                       prova.replace("risultato x -", "risultato x +"), 1, "Identità non dimostrata")

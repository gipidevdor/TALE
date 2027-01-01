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
    def esegui_nucleo(self, *argomenti):
        return subprocess.run(
            [sys.executable, "-B", "-m", "tale.nucleo", *argomenti],
            cwd=RADICE, env={**os.environ, "PATH": ""}, capture_output=True,
            text=True, timeout=10,
        )

    def controlla(self, sorgente, prova, codice, motivo="Prova respinta"):
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "programma.tale"
            passi = Path(cartella) / "programma.prova"
            fonte.write_text(sorgente, encoding="utf-8")
            passi.write_text(prova, encoding="utf-8")
            esito = self.esegui_nucleo(fonte, passi)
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

    def test_prova_del_quadrato_senza_risolutore(self):
        esito = self.esegui_nucleo("esempi/quadrato.tale", "esempi/quadrato.prova")
        self.assertEqual(esito.returncode, 0, esito.stderr)
        self.assertIn("Prova controllata per quadrato", esito.stdout)

    def test_quadrato_con_segno_e_fattori_distinti_con_gli_stessi_estremi(self):
        sorgente = (RADICE / "esempi/quadrato.tale").read_text(encoding="utf-8")
        sorgente = sorgente.replace("lato >= 0", "lato >= -3037000499")
        prova = (RADICE / "esempi/quadrato.prova").read_text(encoding="utf-8")
        prova = prova.replace("dominio 0", "dominio -3037000499").replace("calcolo lato", "quadrato lato")
        self.controlla(sorgente, prova, 0)
        self.controlla(sorgente, prova.replace("quadrato lato lato * : 0", "quadrato lato lato * : 1"), 1)

        # L’intervallo simmetrico è identico per lato e 0 - lato, ma il prodotto è negativo a 1.
        opposto = sorgente.replace("lato * lato", "lato * (0 - lato)")
        falsa = prova.replace("lato lato *", "lato 0 lato - *").replace(
            "quadrato lato 0", "calcolo 0 lato - : -3037000499 3037000499\nquadrato lato 0")
        self.controlla(opposto, falsa, 1, "Atteso «calcolo lato 0 lato - *")

    def test_controesempio_puntuale_con_due_ingressi_e_somma_che_si_annulla(self):
        from tale.nucleo import verifica_controesempio

        sorgente = """pubblica funzione somma(x: Intero, y: Intero) restituisce Intero
            richiede { x >= 0 e y > 0 }
            garantisce { risultato == x }
            { x + y - y }"""
        massimo = str(2**63 - 1)
        self.assertIn(f"{massimo} + 1 = {2**63}", verifica_controesempio(sorgente, [massimo, "1"]))
        for dati in ([massimo], [massimo, "0"], [massimo, "01"], [str(2**63), "1"]):
            with self.subTest(dati=dati), self.assertRaises(ValueError):
                verifica_controesempio(sorgente, dati)

    def test_controesempio_al_minimo_e_prodotto_con_fattori_dipendenti(self):
        from tale.nucleo import verifica_controesempio

        sorgente = """pubblica funzione differenza(x: Intero) restituisce Intero
            garantisce { risultato == x - 1 }
            { x - 1 }"""
        minimo = -(2**63)
        self.assertIn(str(minimo - 1), verifica_controesempio(sorgente, [str(minimo)]))
        with self.assertRaisesRegex(ValueError, "resta nei 64 bit"):
            verifica_controesempio(sorgente, [str(minimo + 1)])
        sicuro = sorgente.replace("x - 1", "x * (3037000500 - x)")
        with self.assertRaisesRegex(ValueError, "resta nei 64 bit"):
            verifica_controesempio(sicuro, ["1518500250"])

    def test_controesempio_del_quadrato_senza_risolutore(self):
        originale = (RADICE / "esempi/quadrato.tale").read_text(encoding="utf-8")
        esteso = originale.replace("3037000499", "3037000500")
        self.assertNotEqual(esteso, originale)
        with tempfile.TemporaryDirectory() as cartella:
            copia = Path(cartella) / "copia.tale"
            copia.write_text(esteso, encoding="utf-8")
            esito = self.esegui_nucleo(copia, "--controesempio", "3037000500")
            self.assertEqual(esito.returncode, 0, esito.stderr)
            self.assertIn("Controesempio controllato per quadrato", esito.stdout)
            self.assertIn(str(3037000500 ** 2), esito.stdout)

            sicuro = esteso.replace("lato * lato", "lato * 1")
            self.assertNotEqual(sicuro, esteso)
            for testo, lato in ((esteso, 3037000499), (originale, 3037000500), (sicuro, 3037000500)):
                with self.subTest(lato=lato, testo=testo):
                    copia.write_text(testo, encoding="utf-8")
                    esito = self.esegui_nucleo(copia, "--controesempio", str(lato))
                    self.assertEqual(esito.returncode, 1, esito.stderr)
                    self.assertEqual(esito.stdout, "")
                    self.assertNotIn("Traceback", esito.stderr)

    def test_prova_e_controesempio_sono_alternativi(self):
        esito = self.esegui_nucleo("esempi/quadrato.tale", "esempi/quadrato.prova",
                                   "--controesempio", "3037000500")
        self.assertEqual(esito.returncode, 2, esito.stderr)
        self.assertEqual(esito.stdout, "")
        self.assertIn("--controesempio", esito.stderr)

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

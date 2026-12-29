# SPDX-License-Identifier: Apache-2.0
"""Esecuzione dei sorgenti verificati senza generazione nativa."""

import io
import platform
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tale import comando


RADICE = Path(__file__).resolve().parents[1]
ESEMPI = RADICE / "esempi"


class Interprete(unittest.TestCase):
    @unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64", "serve macOS arm64")
    def test_equivalenza_con_il_lotto_nativo(self):
        for nome, dati, codice in [
            ("sequenza", "12 7\n-3 5\n", 0),
            ("sequenza", "12 7\n501 0\n", 1),
            ("area", "0\n100\n", 0),
            ("esito", "-7 1\n-7 0\n", 0),
        ]:
            with self.subTest(nome=nome, dati=dati):
                sorgente = ESEMPI / f"{nome}.tale"
                letto = self.esegui(sorgente, dati, codice=codice)
                nativo = subprocess.run([RADICE / "talec", sorgente, "--compila", "--lotto", "-"], input=dati,
                                        capture_output=True, encoding="utf-8", timeout=30)
                self.assertEqual((nativo.returncode, nativo.stdout),
                                 (letto.returncode, letto.stdout), nativo.stderr)

    def esegui(self, sorgente, dati, *opzioni, codice=0):
        esito = subprocess.run(
            [RADICE / "talec", sorgente, *opzioni],
            input=dati, capture_output=True, encoding="utf-8", timeout=30,
        )
        self.assertEqual(esito.returncode, codice, esito.stderr)
        if codice:
            self.assertEqual(esito.stdout, "")
            self.assertNotIn("Traceback", esito.stderr)
        else:
            self.assertEqual(esito.stderr, "")
        return esito

    def test_senza_avvio_nativo_ne_firma(self):
        sorgente = ESEMPI / "quadrato.tale"
        uscita = io.StringIO()
        with patch.object(sys, "argv", ["talec", str(sorgente)]), \
                patch.object(sys, "stdin", io.TextIOWrapper(io.BytesIO(b"3\n0\n"))), \
                patch.object(comando, "strumenti", side_effect=AssertionError), \
                patch.object(comando, "pubblica", side_effect=AssertionError), redirect_stdout(uscita):
            self.assertEqual(comando.principale(), 0)
        self.assertEqual(uscita.getvalue(), "9\n0\n")

    def test_verifica_anche_per_un_ingresso_che_rispetta_la_garanzia(self):
        with tempfile.TemporaryDirectory() as cartella:
            sorgente = Path(cartella) / "prova.tale"
            sorgente.write_text("""pubblica funzione prova(x: Intero) restituisce Intero
    richiede { x >= 0 e x <= 1 }
    garantisce { risultato == x }
{ 0 }
""", encoding="utf-8")
            esito = self.esegui(sorgente, "0\n", codice=1)
            self.assertIn("Controesempio", esito.stderr)
            self.assertFalse(sorgente.with_suffix("").exists())

    def test_sequenza_e_valori_composti(self):
        esito = self.esegui(ESEMPI / "sequenza.tale", "12 7\n-3 5\n")
        self.assertEqual(esito.stdout, "20\n0\n")
        esito = self.esegui(ESEMPI / "esito.tale", "-7 1\n-7 0\n")
        self.assertEqual(esito.stdout, "0 -7\n1 0\n")

    def test_liste_di_lunghezze_diverse(self):
        sorgente = ESEMPI / "conta.tale"
        dati = "0 0\n42 3 2 7 11\n"
        self.assertEqual(self.esegui(sorgente, dati).stdout, "0\n45\n")
        errore = self.esegui(sorgente, dati + "42 3 2 7\n", codice=1)
        self.assertIn("riga 3", errore.stderr.lower())

    def test_ricorsione_in_coda_oltre_la_pila_python(self):
        esito = self.esegui(ESEMPI / "trasferisci.tale", "4096 -1\n0 -9223372036854775808\n")
        self.assertEqual(esito.stdout, "4095\n-9223372036854775808\n")

    def test_errore_alla_seconda_riga_senza_risultati_parziali(self):
        for nome, dati in [
            ("quadrato", "3\n-1\n"),
            ("quadrato", "3\n9223372036854775808\n"),
            ("sequenza", "12 7\n501 0\n"),
            ("esito", "0 1\n0 2\n"),
            ("esito", "0 1\n101 1\n"),
        ]:
            with self.subTest(nome=nome, dati=dati):
                esito = self.esegui(ESEMPI / f"{nome}.tale", dati, codice=1)
                self.assertIn("riga 2", esito.stderr.lower())

    def test_alias_e_lotti_interpretati_senza_uscita_parziale(self):
        sorgente = ESEMPI / "quadrato.tale"
        self.assertEqual(self.esegui(sorgente, "3\n", "--interpreta").stdout, "9\n")
        with tempfile.TemporaryDirectory() as cartella:
            file = Path(cartella) / "dati"
            opzioni = ("--lotto", "-", "--lotto", file)
            file.write_text("4\n")
            self.assertEqual(self.esegui(sorgente, "3\n", *opzioni).stdout, "9\n16\n")
            file.write_text("-1\n")
            errore = self.esegui(sorgente, "3\n", *opzioni, codice=1)
            self.assertIn("Lotto 2, riga 1", errore.stderr)

    def test_modi_incompatibili(self):
        with tempfile.TemporaryDirectory() as cartella:
            sorgente = Path(cartella) / "prova.tale"
            sorgente.write_bytes((ESEMPI / "quadrato.tale").read_bytes())
            for opzioni in [("--compila",), ("-o", sorgente.with_suffix("")), ("--verifica",),
                            ("--piano",), ("--scansione",)]:
                with self.subTest(opzioni=opzioni):
                    self.esegui(sorgente, "3\n", "--interpreta", *opzioni, codice=2)
            self.assertFalse(sorgente.with_suffix("").exists())

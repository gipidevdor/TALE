# SPDX-License-Identifier: Apache-2.0
"""Prove del comando pubblico, con sorgenti e destinazioni isolati."""

import hashlib
import os
import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


RADICE = Path(__file__).resolve().parents[1]
MINIMO = -(2**63)
MASSIMO = 2**63 - 1
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"


def funzione(corpo="x", dominio="x == x", promessa="risultato == x"):
    return f"""pubblica funzione prova(x: Intero) restituisce Intero
    richiede {{ {dominio} }}
    garantisce {{ {promessa} }}
{{ {corpo} }}
"""


class Tale(unittest.TestCase):
    def setUp(self):
        cartella = tempfile.TemporaryDirectory()
        self.addCleanup(cartella.cleanup)
        self.base = Path(cartella.name)
        self.fonte = self.base / "prova.tale"
        self.uscita = self.base / "prova"
        self.fonte.write_text(funzione(), encoding="utf-8")

    def talec(self, *argomenti, codice=0, ambiente=None):
        esito = subprocess.run(
            [RADICE / "talec", self.fonte, *argomenti], cwd=self.base,
            capture_output=True, encoding="utf-8", timeout=30, env=ambiente,
        )
        self.assertEqual(esito.returncode, codice, esito.stderr)
        if codice:
            self.assertEqual(esito.stdout, "")
            self.assertIn(str(self.fonte), esito.stderr)
            self.assertNotIn("Traceback", esito.stderr)
        else:
            self.assertEqual(esito.stderr, "")
        return esito

    def test_esempi(self):
        for esempio in sorted((RADICE / "esempi").glob("*.tale")):
            with self.subTest(esempio=esempio):
                self.fonte.write_bytes(esempio.read_bytes())
                self.assertIn(esempio.stem, self.talec("--verifica").stdout)
                self.assertFalse(self.uscita.exists())

    def test_rifiuta_contratti_e_preserva_destinazione(self):
        self.uscita.write_bytes(b"precedente")
        casi = [
            (funzione(dominio="x > x"), "Nessun valore"),
            (funzione(promessa="risultato > x"), "Garanzia violata alla riga 3"),
            (funzione(dominio="x + 1 > x"), f"precondizione. Controesempio: x = {MASSIMO}"),
            (funzione("-x"), f"calcolo del risultato. Controesempio: x = {MINIMO}"),
            (funzione("x + 1 - 1"), f"calcolo del risultato. Controesempio: x = {MASSIMO}"),
        ]
        for testo, diagnosi in casi:
            self.fonte.write_text(testo, encoding="utf-8")
            for modo in ("-o", "--obblighi"):
                with self.subTest(testo=testo, modo=modo):
                    errore = self.talec(modo, self.uscita, codice=1).stderr
                    self.assertIn(diagnosi, errore)
                    self.assertEqual(self.uscita.read_bytes(), b"precedente")
                    self.assertFalse(list(self.base.glob(".talec-*")))

    def test_continuo_riapre_il_canale_e_attende_un_invio_completo(self):
        from contextlib import contextmanager, redirect_stderr
        from io import StringIO
        from types import SimpleNamespace
        from unittest.mock import patch
        from tale.canale import CanaleInterrotto
        from tale.comando import _continuo

        eventi = []

        @contextmanager
        def strumenti():
            eventi.append("apri")
            try:
                yield object()
            finally:
                eventi.append("chiudi")

        def compila(argomenti, *, canali):
            eventi.append("compila")
            if len(eventi) == 2:
                raise CanaleInterrotto("Risposta incompleta.")

        errori = StringIO()
        with patch("tale.comando.strumenti", strumenti), patch("tale.comando.compila", compila):
            with patch("sys.stdin", StringIO("\nrevisione")), redirect_stderr(errori):
                self.assertEqual(_continuo(SimpleNamespace(sorgente=self.fonte)), 0)
        self.assertIn("Risposta incompleta", errori.getvalue())
        self.assertEqual(eventi, ["apri", "compila", "chiudi"] * 2)

    def test_continuo_rifiuta_le_modalita_senza_eseguibile(self):
        for modo in (("--verifica",), ("--interpreta",), ("--obblighi", self.uscita),
                     ("--piano",), ("--lotto", "-"), ("--compila", "--lotto", "-")):
            with self.subTest(modo=modo):
                esito = subprocess.run([RADICE / "talec", self.fonte, "--continuo", *modo],
                                       input=b"", capture_output=True, timeout=10)
                self.assertEqual(esito.returncode, 2, esito.stderr)
                self.assertFalse(self.uscita.exists())

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_continuo_segnala_utf8_e_termina_con_l_ultimo_errore(self):
        self.fonte.write_bytes(b"a\xff")
        uscita = self.base / "scelto"
        uscita.write_bytes(b"precedente")
        esito = subprocess.run([RADICE / "talec", self.fonte, "--continuo", "-o", uscita],
                               input="", capture_output=True, encoding="utf-8", timeout=30)
        self.assertEqual(esito.returncode, 1)
        self.assertIn("UTF-8 non valido al byte 1.", esito.stderr)
        self.assertEqual(esito.stdout, "")
        self.assertEqual(uscita.read_bytes(), b"precedente")

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_continuo_rilegge_la_misura_e_preserva_la_firma(self):
        from prove.test_induzione_guardie import INTERI
        import select

        self.fonte.unlink()
        with subprocess.Popen([RADICE / "talec", self.fonte, "--continuo"], cwd=self.base,
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, encoding="utf-8") as processo:
            def risposta():
                self.assertTrue(select.select([processo.stdout], [], [], 30)[0])
                return processo.stdout.readline()

            try:
                self.assertIn("serve un file .tale leggibile", risposta())
                self.fonte.write_text(INTERI, encoding="utf-8")
                processo.stdin.write("\n")
                processo.stdin.flush()
                self.assertIn("Eseguibile creato", risposta())
                precedente = self.uscita.read_bytes()
                self.fonte.write_text(INTERI.replace("conta(n - 1)", "conta(n)"), encoding="utf-8")
                processo.stdin.write("\n")
                processo.stdin.flush()
                self.assertIn("Misura ricorsiva non decrescente", risposta())
                self.assertEqual(self.uscita.read_bytes(), precedente)
                self.fonte.write_text(INTERI.replace("n <= 10", "n <= 9"), encoding="utf-8")
                processo.stdin.write("\n")
                processo.stdin.flush()
                self.assertIn("Eseguibile creato", risposta())
                self.assertNotEqual(self.uscita.read_bytes(), precedente)
                self.esegui(9, 9)
                self.esegui(10, errore="precondizione")
            finally:
                processo.stdin.close()
                processo.wait(timeout=10)
            self.assertEqual(processo.returncode, 0)

    def test_destinazione_protetta(self):
        originale = self.fonte.read_bytes()
        collegamento = self.base / "alias"
        collegamento.symlink_to(self.fonte)
        duplicato = self.base / "stesso"
        os.link(self.fonte, duplicato)
        for percorso in (self.fonte, collegamento, duplicato, self.base):
            with self.subTest(percorso=percorso):
                self.talec("--obblighi", percorso, codice=1)
                self.assertEqual(self.fonte.read_bytes(), originale)
        self.assertTrue(collegamento.is_symlink())

    def test_risposta_inconclusa_del_risolutore(self):
        sostituto = self.base / "z3"
        sostituto.write_text("#!/bin/sh\ncat >/dev/null\necho unknown\n", encoding="utf-8")
        sostituto.chmod(0o755)
        ambiente = dict(os.environ, PATH=str(self.base) + os.pathsep + os.environ["PATH"])
        esito = self.talec("--obblighi", self.uscita, codice=1, ambiente=ambiente)
        self.assertIn("unknown", esito.stderr)
        self.assertFalse(self.uscita.exists())

    def test_diagnostica(self):
        for dati, diagnosi in [
            (b"a\xff", "UTF-8 non valido al byte 1"),
            (b" " * 65537, "65536"),
            (funzione("ignoto").encode(), "Riga 4, colonna 3"),
            (funzione("x >= 0").encode(), "deve restituire un intero"),
            (funzione("risultato").encode(), "solo in «garantisce»"),
            (funzione(str(MASSIMO + 1)).encode(), "Riga 4"),
        ]:
            with self.subTest(diagnosi=diagnosi):
                self.fonte.write_bytes(dati)
                self.assertIn(diagnosi, self.talec("--verifica", codice=1).stderr)

    def test_obblighi_ripetibili_e_autonomi(self):
        self.fonte.write_bytes((RADICE / "esempi/gradino.tale").read_bytes())
        impronta = hashlib.sha256(self.fonte.read_bytes()).hexdigest()
        self.talec("--obblighi", self.uscita)
        dati = self.uscita.read_bytes()
        self.assertTrue(dati.startswith(f"; SHA-256 del sorgente: {impronta}\n".encode()))
        self.talec("--obblighi", self.uscita)
        self.assertEqual(self.uscita.read_bytes(), dati)
        prova = subprocess.run(["z3", "-smt2", self.uscita], check=True,
                               capture_output=True, text=True, timeout=15)
        self.assertEqual(prova.stdout.splitlines(), ["unsat"] * 6)

    def test_rami_pigri(self):
        self.fonte.write_text(funzione(
            "se x == 9223372036854775807 { x } altrimenti { x + 1 }",
            "x == 9223372036854775807 o x + 1 > x",
            "risultato >= x",
        ), encoding="utf-8")
        self.talec("--verifica")
        if NATIVO:
            self.talec("--compila")
            self.esegui(MASSIMO, MASSIMO)
            self.esegui(MINIMO, MINIMO + 1)
        self.fonte.write_text(funzione(
            dominio="x > -9223372036854775808 e x - 1 < x",
        ), encoding="utf-8")
        self.talec("--verifica")
        if NATIVO:
            self.talec("--compila")
            self.esegui(MINIMO, errore="precondizione")
            self.esegui(MINIMO + 1, MINIMO + 1)

    def esegui(self, dato, valore=None, errore=None):
        esito = subprocess.run([self.uscita], input=f"{dato}\n", capture_output=True,
                               encoding="utf-8", timeout=5)
        if errore:
            self.assertEqual(esito.returncode, 65)
            self.assertIn(errore, esito.stderr)
            self.assertEqual(esito.stdout, "")
        else:
            self.assertEqual(esito.returncode, 0, esito.stderr)
            self.assertEqual(esito.stdout, f"{valore}\n")
            self.assertEqual(esito.stderr, "")

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_interi_nativi_e_determinismo(self):
        self.talec("--compila")
        immagine = self.uscita.read_bytes()
        self.talec("-o", self.uscita)
        self.assertEqual(self.uscita.read_bytes(), immagine)
        for dato in (MINIMO, -1, 0, MASSIMO):
            self.esegui(dato, dato)
        for dato in (MINIMO - 1, MASSIMO + 1, "12x", ""):
            self.esegui(dato, errore="numero intero")

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_argomenti_nativi(self):
        self.fonte.write_bytes((RADICE / "esempi/quadrato.tale").read_bytes())
        self.talec("--compila")
        for argomenti, codice, previsto in (
            (["7"], 0, "49\n"), (["0001"], 0, "1\n"), (["-5"], 65, ""),
            (["3x"], 65, ""), ([""], 65, ""), (["2", "3"], 65, ""),
        ):
            with self.subTest(argomenti=argomenti):
                r = subprocess.run([self.uscita, *argomenti], capture_output=True,
                                   input="10\n", text=True, timeout=3)
                self.assertEqual((r.returncode, r.stdout), (codice, previsto))

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_esempi_nativi(self):
        for nome, casi in [
            ("gradino", [(0, 0), (5, 0), (6, 7), (17, 7), (18, 12), (120, 12)]),
            ("modulo", [(-MASSIMO, MASSIMO), (-2, 2), (0, 0), (3, 3)]),
            ("quadrato", [(0, 0), (3037000499, 3037000499**2)]),
        ]:
            with self.subTest(nome=nome):
                self.fonte.write_bytes((RADICE / f"esempi/{nome}.tale").read_bytes())
                self.talec("--compila")
                for dato, atteso in casi:
                    self.esegui(dato, atteso)
                self.esegui(MINIMO, errore="precondizione")

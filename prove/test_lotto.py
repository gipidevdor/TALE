# SPDX-License-Identifier: Apache-2.0
"""L’unità viene ammessa soltanto dopo il riscontro sull’intero lotto."""

import io
import platform
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from tale import lotto
from tale.grafica import nucleo
from tale.modello import leggi


RADICE = Path(__file__).resolve().parents[1]
SEQUENZA = RADICE / "esempi/sequenza.tale"
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"


class Lotto(unittest.TestCase):
    def test_il_limite_delle_basi_va_dimostrato_per_ogni_riga(self):
        from tale import registri
        from tale.dimostra import ErroreProva

        # Con 1024 righe di due parole l'ultimo esito parte dal byte 16376.
        # Restringere l'intervallo nella conclusione deve dare un controesempio.
        limite = "(bvult x26 (_ bv16384 64))"
        self.assertIn(limite, registri.verifica_lotto(1, 1))
        alterato = registri._LOTTO.replace(limite, "(bvult x26 (_ bv16376 64))")
        with patch.object(registri, "_LOTTO", alterato), self.assertRaisesRegex(ErroreProva, "lotto"):
            registri.verifica_lotto(1, 1)

    def test_modo_predefinito_e_scelte_esplicite(self):
        from tale.comando import opzioni

        for opzioni_fonte, atteso in (
            ([], [Path("-")]),
            (["--lotto", "dati"], [Path("dati")]),
            (["--lotto", "dati", "--lotto", "-"], [Path("dati"), Path("-")]),
            (["--verifica"], None), (["--piano"], None), (["--obblighi", "prova.smt2"], None),
            (["--compila", "--scansione"], None), (["--compila"], None), (["-o", "programma"], None),
            (["--compila", "--lotto", "-"], [Path("-")]),
        ):
            with self.subTest(opzioni=opzioni_fonte), patch.object(
                    sys, "argv", ["talec", str(SEQUENZA), *opzioni_fonte]):
                self.assertEqual(opzioni().lotto, atteso)

    def test_modi_incompatibili(self):
        for modi in (["--scansione"], ["--scansione", "--lotto", "-"], ["--verifica", "--lotto", "-"]):
            with self.subTest(modi=modi):
                esito = subprocess.run([RADICE / "talec", SEQUENZA, *modi],
                                       input="", text=True, capture_output=True, timeout=10)
                self.assertEqual((esito.returncode, esito.stdout), (2, ""))

    def test_interprete_predefinito_preserva_leseguibile(self):
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "quadrato.tale"
            fonte.write_bytes((RADICE / "esempi/quadrato.tale").read_bytes())
            esplicito = subprocess.run([RADICE / "talec", fonte, "--lotto", "-"],
                                       input="9", text=True, capture_output=True, timeout=30)
            self.assertEqual((esplicito.returncode, esplicito.stdout), (0, "81\n"), esplicito.stderr)
            precedente = fonte.with_suffix("")
            self.assertFalse(precedente.exists())
            precedente.write_bytes(b"precedente")
            for dati, codice, previsto in (("9", 0, "81\n"), ("", 0, ""),
                                           ("9\n-1\n", 1, ""), ("9\nabc\n", 1, "")):
                with self.subTest(dati=dati):
                    r = subprocess.run([RADICE / "talec", fonte], input=dati, text=True,
                                       capture_output=True, timeout=30)
                    self.assertEqual((r.returncode, r.stdout), (codice, previsto), r.stderr)
                    self.assertEqual(precedente.read_bytes(), b"precedente")

    def test_colonne_e_limiti(self):
        valori = lotto.leggi_lotto(io.BytesIO(b"-9223372036854775808\n9223372036854775807"), 1)
        self.assertEqual(struct.unpack("<qqqq", valori), (-2**63, 0, 2**63 - 1, 0))
        self.assertEqual(lotto.leggi_lotto(io.BytesIO(), 2), b"")
        for testo in (b"\n", b"42\n", b"x 1", b"42 9223372036854775808", b"0 " * 130):
            with self.subTest(testo=testo), self.assertRaisesRegex(ValueError, "Riga 1"):
                lotto.leggi_lotto(io.BytesIO(testo), 2)

    def test_mediana_e_priorita(self):
        self.assertEqual(lotto._scegli({"CPU": [2, 2, 1], "GPU": [2, 2, 2]}), "CPU")
        self.assertEqual(lotto._scegli({"CPU": [20, 10, 12], "GPU": [1, 1, 900]}), "GPU")
        self.assertEqual(lotto._scegli({"CPU": [9], "GPU": [8], "Neurale": [5]}), "Neurale")

    def test_errore_di_un_solo_elemento(self):
        class Difforme:
            def esegui(self, dati):
                return bytes(15) + bytes([1])
        with self.assertRaisesRegex(ValueError, "differisce"):
            lotto._misura(Difforme(), bytes(32), bytes(16))

    def test_metal_usa_nomi_interni(self):
        programma = leggi(SEQUENZA.read_text(encoding="utf-8"))
        codice = nucleo(programma)
        self.assertIn(b"kernel void calcola", codice)
        self.assertIn(b"f0(x, y)", codice)
        for parola in (programma.nome, *programma.parametri, programma.funzioni[0].nome):
            self.assertNotIn(parola.encode(), codice)

    def test_riuso_controllato_sui_nuovi_dati(self):
        dati = struct.pack("<qq", 3, 5) * 2
        atteso = struct.pack("<q", 4) * 2
        riferimento = Mock()
        riferimento.esegui.return_value = atteso
        vincitore = Mock()
        vincitore.esegui.return_value = bytes(16)
        canali = {lotto._CPU: riferimento, lotto._GPU: vincitore}
        uscita, nome, motivo = lotto._serie_successiva(None, canali, lotto._GPU, dati)
        self.assertEqual((uscita, nome), (atteso, lotto._CPU))
        self.assertIn("differisce", motivo)
        riferimento.esegui.assert_called_once_with(dati)
        vincitore.esegui.assert_called_once_with(dati)
        programma = leggi(SEQUENZA.read_text(encoding="utf-8"))
        # Una coppia nuova può superare il limite di rappresentabilità.
        with patch.object(lotto, "configurazione", side_effect=ValueError("fuori precisione")):
            canali[lotto._NEURALE] = vincitore
            _, nome, nota = lotto._serie_successiva(programma, canali, lotto._NEURALE, dati)
            self.assertEqual(nome, lotto._CPU)
            self.assertIn("precisione", nota)
            self.assertEqual(vincitore.esegui.call_count, 1)
        with self.assertRaisesRegex(ValueError, "stessa dimensione"):
            lotto.esegui_lotto(programma, dati, b"", None, [dati[:16]])

    @unittest.skipUnless(NATIVO, "serve un Mac arm64")
    def test_riuso_e_pubblicazione_dei_lotti_in_ordine(self):
        comando = ["./talec", SEQUENZA, "--compila", "--lotto", "-", "--lotto"]
        with tempfile.TemporaryDirectory() as cartella:
            altro = Path(cartella) / "dati.txt"
            altro.write_text("0 1\n500 -500\n")
            esito = subprocess.run(comando + [altro], input="3 7\n0 4\n",
                                   text=True, capture_output=True, timeout=100)
            self.assertEqual(esito.returncode, 0, esito.stderr)
            self.assertEqual(esito.stdout, "2\n0\n2\n1503\n")
            self.assertIn("Lotto 2", esito.stderr)
            self.assertEqual(esito.stderr.count("Unità scelta a regime"), 1)
            altro.write_text("501 0\n")
            esito = subprocess.run(comando + [altro], input="3 7\n",
                                   text=True, capture_output=True, timeout=15)
            self.assertEqual(esito.returncode, 1)
            self.assertFalse(esito.stdout)

    @unittest.skipUnless(NATIVO, "serve un Mac arm64")
    def test_ingresso_pubblico(self):
        def esegui(dati):
            return subprocess.run(["./talec", SEQUENZA, "--compila", "--lotto", "-"], input=dati, text=True,
                                  capture_output=True, timeout=100)

        for dati, atteso in [("", ""), ("3 7", "2\n"),
                             ("3 7\n0 4\n500 -500\n", "2\n0\n1503\n")]:
            esito = esegui(dati)
            self.assertEqual(esito.returncode, 0, esito.stderr)
            self.assertEqual(esito.stdout, atteso)
            if dati.count("\n") > 1:
                self.assertIn("Unità scelta a regime", esito.stderr)
                self.assertIn("CPU ARM64", esito.stderr)
                self.assertIn("GPU Metal", esito.stderr)
                self.assertIn("Neural Engine", esito.stderr)
        esito = esegui("3 7\n501 0\n")
        self.assertEqual(esito.returncode, 1)
        self.assertFalse(esito.stdout)
        self.assertIn("precondizioni", esito.stderr)

    @unittest.skipUnless(NATIVO, "serve un Mac arm64")
    def test_assenza_di_acceleratori(self):
        from tale.comando import pubblica
        from tale.dimostra import dimostra
        from tale.lotto_nativo import immagine_lotto
        programma = leggi(SEQUENZA.read_text(encoding="utf-8"))
        dimostra(programma)
        dati = struct.pack("<qqqq", 3, 7, 0, 4)
        with patch.object(lotto, "_costruisci", side_effect=OSError("acceleratore assente")), \
                patch.object(lotto.neon, "costruisci", side_effect=OSError("SIMD assente")):
            risposta, note = lotto.esegui_lotto(programma, dati, immagine_lotto(programma), pubblica)
        self.assertEqual(risposta, struct.pack("<qq", 2, 0))
        self.assertIn("CPU ARM64", note[-1])

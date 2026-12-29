# SPDX-License-Identifier: Apache-2.0
"""Ordine dei figli, recupero del parametro e rifiuto prima della firma."""

import platform
import subprocess
import sys
import tempfile
import unittest
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch

from tale import comando, memoria_sospese
from tale.dimostra import ErroreProva


RADICE = Path(__file__).resolve().parents[1]
MAC = sys.platform == "darwin" and platform.machine() == "arm64"

ALTERNA = """
pubblica funzione alterna(n: Intero) restituisce Intero
    richiede { n >= 0 }
    diminuisce { n }
    garantisce { risultato >= 0 e risultato <= n }
{ se n > 0 { n - alterna(n - 1) } altrimenti { 0 } }
"""

OSCILLA = """
pubblica funzione oscilla(n: Intero) restituisce Intero
    richiede { n >= 0 e n <= 5 }
    diminuisce { n }
    garantisce { risultato == se n == 0 o n == 5 { 1 }
        altrimenti se n == 1 o n == 4 { 0 } altrimenti { -1 } }
{ se n <= 1 { 1 - n } altrimenti { oscilla(n - 1) - oscilla(n - 2) } }
"""


class SospeseNative(unittest.TestCase):
    def setUp(self):
        spazio = tempfile.TemporaryDirectory()
        self.addCleanup(spazio.cleanup)
        self.sorgente = Path(spazio.name) / "ingresso.tale"
        self.eseguibile = self.sorgente.with_suffix("")

    def esegui(self, *argomenti, ingresso=""):
        return subprocess.run(argomenti, input=ingresso, capture_output=True, text=True,
                              cwd=RADICE, timeout=30)

    @unittest.skipUnless(MAC, "macOS arm64")
    def test_incertezza_di_memoria_blocca_la_pubblicazione(self):
        self.sorgente.write_text(ALTERNA, encoding="utf-8")
        self.eseguibile.write_bytes(b"precedente")
        with patch.object(sys, "argv", ["talec", str(self.sorgente), "-o", str(self.eseguibile)]):
            opzioni = comando.opzioni()
        with patch.object(comando, "strumenti", return_value=nullcontext((None, None))), \
                patch.object(memoria_sospese, "_risolvi", return_value="unknown"), \
                patch.object(comando, "pubblica") as pubblica:
            with self.assertRaisesRegex(ErroreProva, "memoria"):
                comando.compila(opzioni)
            pubblica.assert_not_called()
        self.assertEqual(self.eseguibile.read_bytes(), b"precedente")

    @unittest.skipUnless(MAC, "macOS arm64")
    def test_un_milione_di_padri_e_limiti_della_riserva(self):
        # La guardia terminale è nel ramo falso. Dopo il ritorno serve il
        # parametro salvato di ogni padre, anche nella cella più profonda.
        self.sorgente.write_text(ALTERNA, encoding="utf-8")
        esito = self.esegui("./talec", self.sorgente, "-o", self.eseguibile)
        self.assertEqual(esito.returncode, 0, esito.stderr)
        for n in (0, 1, 2, 3, 1000001, -1, 2**58 - 1, 2**63 - 1):
            atteso = (0, f"{(n + 1) // 2}\n") if 0 <= n < 2**58 - 1 else (65, "")
            for argomenti, dati in (([str(n)], ""), ([], f"{n}\n")):
                with self.subTest(n=n, dati=dati):
                    esito = self.esegui(self.eseguibile, *argomenti, ingresso=dati)
                    self.assertEqual((esito.returncode, esito.stdout), atteso, esito.stderr)

    def test_la_sottrazione_distingue_i_due_rientri(self):
        self.sorgente.write_text(OSCILLA, encoding="utf-8")
        # Fibonacci ammetterebbe anche i risultati in ordine inverso.
        for modo in ("--interpreta", "--compila") if MAC else ("--interpreta",):
            with self.subTest(modo=modo):
                comando_lotto = ("./talec", self.sorgente, modo, "--lotto", "-")
                esito = self.esegui(*comando_lotto, ingresso="0\n1\n2\n3\n4\n5\n")
                self.assertEqual((esito.returncode, esito.stdout), (0, "1\n0\n-1\n-1\n0\n1\n"), esito.stderr)
                errore = self.esegui(*comando_lotto, ingresso="2\n5\n6\n")
                self.assertEqual((errore.returncode, errore.stdout), (1, ""), errore.stderr)

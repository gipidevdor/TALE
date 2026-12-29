# SPDX-License-Identifier: Apache-2.0
"""Liste finite di dimensione scelta all’ingresso, sia decimali sia in lotto."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


RADICE = Path(__file__).resolve().parents[1]
CONTA = RADICE / "esempi/conta.tale"
MASSIMO = 2**63 - 1


@unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64", "macOS arm64")
class CateneNative(unittest.TestCase):
    def esegui(self, *argomenti, ingresso=""):
        return subprocess.run(argomenti, input=ingresso, text=True, capture_output=True,
                              cwd=RADICE, timeout=30)

    def test_lista_in_argomenti_e_in_riga(self):
        with tempfile.TemporaryDirectory() as cartella:
            programma = Path(cartella) / "conta"
            crea = self.esegui("./talec", CONTA, "-o", programma)
            self.assertEqual(crea.returncode, 0, crea.stderr)
            for riga, atteso in (("0 0", "0\n"), ("42 3 2 7 11", "45\n"),
                                 (f"{MASSIMO - 1} 1 {-2**63}", f"{MASSIMO}\n"),
                                 ("0", ""), ("0 -1", ""), ("0 0 0", ""), ("0 1", ""),
                                 ("0 2 1", ""), ("0 1 4 5", ""), ("0 1 1x", ""),
                                 (f"0 {MASSIMO} 0", ""), (f"{MASSIMO} 1 0", ""),
                                 (f"0 1 {MASSIMO + 1}", "")):
                for argomenti, ingresso in ((riga.split(), ""), ([], riga + "\n")):
                    with self.subTest(riga=riga, ingresso=ingresso):
                        esito = self.esegui(programma, *argomenti, ingresso=ingresso)
                        self.assertEqual((esito.returncode, esito.stdout),
                                         (0 if atteso else 65, atteso), esito.stderr)

    def test_lotto_con_lunghezze_diverse(self):
        quanti = 10001
        dati = f"0 0\n42 3 2 7 11\n-1 {quanti}" + " 0" * quanti + "\n"
        esito = self.esegui("./talec", CONTA, "--compila", "--lotto", "-", ingresso=dati)
        self.assertEqual((esito.returncode, esito.stdout), (0, "0\n45\n10000\n"), esito.stderr)
        for coda in ("1 2 3\n", "1 0 2\n", "1 -1\n", f"{MASSIMO} 1 3\n", "\n"):
            with self.subTest(coda=coda):
                esito = self.esegui("./talec", CONTA, "--compila", "--lotto", "-", ingresso=dati + coda)
                self.assertEqual((esito.returncode, esito.stdout), (1, ""), esito.stderr)

    def test_il_passo_legge_la_testa_e_la_lunghezza_prima_del_consumo(self):
        fonte = CONTA.read_text(encoding="utf-8")
        # L'ultimo elemento decide il risultato. Prima di consumarlo resta
        # esattamente un nodo. I due rami tengono conto del limite di Intero.
        fonte = fonte.replace("totale + 1", "se passo.testa > lunghezza(dati) { 1 } altrimenti { 0 }")
        fonte = fonte.replace("totale <= 9223372036854775807 - lunghezza(dati)", "totale >= 0 e totale <= 1")
        fonte = fonte.replace("risultato == totale + lunghezza(dati)", "risultato >= 0 e risultato <= 1")
        with tempfile.TemporaryDirectory() as cartella:
            sorgente = Path(cartella) / "soglia.tale"
            sorgente.write_text(fonte, encoding="utf-8")
            esito = self.esegui("./talec", sorgente, "--compila", "--lotto", "-",
                                ingresso="1 0\n0 2 1 2\n1 2 3 1\n")
            self.assertEqual((esito.returncode, esito.stdout), (0, "1\n1\n0\n"), esito.stderr)

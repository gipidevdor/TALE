# SPDX-License-Identifier: Apache-2.0
"""Ordine dei figli, capienza e lettura atomica degli alberi postfissi."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


RADICE = Path(__file__).resolve().parents[1]
CONTA = RADICE / "esempi/cardinalità.tale"
MAC = sys.platform == "darwin" and platform.machine() == "arm64"
MODI = ("--interpreta", "--compila") if MAC else ("--interpreta",)
MASSIMO = 2**59 - 2
RIGHE = (
    "0 0", "1 0 0 1 -9223372036854775808", "2 0 0 1 4 0 1 -1",
    "2 0 0 0 1 4 1 -1", "3 0 0 1 2 0 0 1 3 1 9223372036854775807",
)
ERRATE = (
    "-1 0", "0", "0 0 0", "0 1 5", "1 0", "1 0 1 7", "1 0 0 1",
    "1 0 0 2 5", "1 0 0 0 1 2", "1 0 0 1 7 0", "1 0 0 1 9223372036854775808",
    "1 0 0 1 -9223372036854775809", "2 0 0 1 7", "1 0 0 1 7x",
    f"{MASSIMO + 1} 0", f"{2**63 - 1} 0",
)


class AlberiNativi(unittest.TestCase):
    def esegui(self, *argomenti, ingresso=""):
        return subprocess.run(argomenti, input=ingresso, text=True, capture_output=True,
                              cwd=RADICE, timeout=30)

    def lotto(self, modo, *, dati, atteso, esempio=CONTA):
        esito = self.esegui("./talec", esempio, modo, "--lotto", "-", ingresso=dati)
        self.assertEqual((esito.returncode, esito.stdout), (0 if atteso else 1, atteso),
                         esito.stderr)
        return esito

    def test_foglia_con_valore_e_ordine_delle_parole(self):
        esempio = RADICE / "esempi/positivi.tale"
        for modo in MODI:
            with self.subTest(modo=modo):
                self.lotto(modo, esempio=esempio,
                           dati="0 0 -7\n1 0 42 0 0 1\n2 0 -1 0 9 0 1 1 1\n",
                           atteso="0\n1\n2\n")
                for troncata in ("0 0", "1 0 1 0", "0 0 1 1", "1 0 0 0 1 1 2"):
                    with self.subTest(troncata=troncata):
                        self.lotto(modo, esempio=esempio, dati="0 0 8\n" + troncata + "\n", atteso="")

    def test_sbilanciamento_nelle_due_direzioni(self):
        # A destra tutti i casi vuoti sono presenti prima della prima riduzione.
        n = 10001
        sinistra = f"{n} 0" + " 0 1 -3" * n
        destra = f"{n}" + " 0" * (n + 1) + " 1 8" * n
        dati = "\n".join((*RIGHE, sinistra, destra))
        for modo in MODI:
            with self.subTest(modo=modo):
                self.lotto(modo, dati=dati, atteso=f"0\n1\n2\n2\n3\n{n}\n{n}\n")

    def test_lotto_respinto_in_blocco(self):
        for modo in MODI:
            for errore in ("1 0 0 1", f"{MASSIMO + 1} 0", "1 0 0 0 1 8"):
                with self.subTest(modo=modo, errore=errore):
                    esito = self.lotto(modo, dati=f"0 0\n{errore}\n", atteso="")
                    self.assertIn("riga 2", esito.stderr)

    def test_senza_valore_non_si_legge_una_parola_in_piu(self):
        fonte = CONTA.read_text(encoding="utf-8").replace("valore: Intero, ", "")
        with tempfile.TemporaryDirectory() as cartella:
            esempio = Path(cartella) / "forma.tale"
            esempio.write_text(fonte, encoding="utf-8")
            for modo in MODI:
                with self.subTest(modo=modo):
                    self.lotto(modo, esempio=esempio, dati="0 0\n1 0 0 1\n2 0 0 0 1 1",
                                atteso="0\n1\n2\n")
                    self.lotto(modo, esempio=esempio, dati="0 0\n1 0 0 1 7", atteso="")

    @unittest.skipUnless(MAC, "macOS arm64")
    def test_immagine_firmata_in_argomenti_e_in_riga(self):
        with tempfile.TemporaryDirectory() as cartella:
            programma = Path(cartella) / "conta"
            crea = self.esegui("./talec", CONTA, "-o", programma)
            self.assertEqual(crea.returncode, 0, crea.stderr)
            for riga in (*RIGHE, *ERRATE):
                atteso = (0, riga.split()[0] + "\n") if riga in RIGHE else (65, "")
                for argomenti, ingresso in ((riga.split(), ""), ([], riga + "\n")):
                    with self.subTest(riga=riga, ingresso=ingresso):
                        esito = self.esegui(programma, *argomenti, ingresso=ingresso)
                        self.assertEqual((esito.returncode, esito.stdout), atteso, esito.stderr)

    def test_il_valore_del_padre_seleziona_il_figlio(self):
        # La cardinalità da sola non distingue i figli scambiati. Solo un
        # nodo negativo con ramo sinistro più grande prosegue da quel lato.
        fonte = CONTA.read_text(encoding="utf-8")
        fonte = fonte.replace("risultato == nodi(dati)", "risultato >= 0 e risultato <= nodi(dati)")
        fonte = fonte.replace("cardinalità(ramo.sinistro) + cardinalità(ramo.destro) + 1",
                              "se ramo.valore < 0 e nodi(ramo.sinistro) > nodi(ramo.destro) "
                              "{ cardinalità(ramo.sinistro) + 1 } "
                              "altrimenti { cardinalità(ramo.destro) + 1 }")
        with tempfile.TemporaryDirectory() as cartella:
            esempio = Path(cartella) / "altezza.tale"
            esempio.write_text(fonte, encoding="utf-8")
            for modo in MODI:
                with self.subTest(modo=modo):
                    dati = (*RIGHE, "2 0 0 1 4 0 1 1", "2 0 0 0 1 4 1 1")
                    self.lotto(modo, esempio=esempio, dati="\n".join(dati), atteso="0\n1\n2\n2\n2\n1\n2\n")

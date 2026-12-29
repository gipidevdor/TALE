# SPDX-License-Identifier: Apache-2.0
"""Prove induttive e consumo della sola coda di un valore dinamico."""

from pathlib import Path
import subprocess
import unittest

from tale.dimostra import dimostra, ErroreProva
from tale.modello import leggi, Errore


RADICE = Path(__file__).resolve().parents[1]
CONTA = (RADICE / "esempi/conta.tale").read_text(encoding="utf-8")
NATURALE = (RADICE / "esempi/naturale.tale").read_text(encoding="utf-8")


class Catene(unittest.TestCase):
    def test_misura_su_coda_e_accumulatore(self):
        def misura(testo):
            return leggi(CONTA.replace("    garantisce", "    diminuisce { " + testo + " }\n    garantisce"))
        dimostra(misura("lunghezza(dati)"))
        with self.assertRaisesRegex(ErroreProva, "non decrescente"):
            dimostra(misura("9223372036854775807 - lunghezza(dati)"))

    def test_induzione_controllabile_anche_senza_limite(self):
        for testo in (CONTA, NATURALE):
            formule = dimostra(leggi(testo))
            self.assertLess(formule.index("Misura"), formule.index("Garanzia"))
            risposte = subprocess.check_output(["z3", "-in", "-smt2"], input=formule,
                                               text=True, timeout=10)
            self.assertEqual(risposte.splitlines(), ["unsat"] * formule.count("(check-sat)"))

    def test_coda_obbligatoria_e_casi_totali(self):
        for prima, dopo in (("passo.coda", "dati"), ("passo.coda", "passo.testa"),
                            ("caso Fine { totale }", ""), ("totale + 1", "passo.coda"),
                            ("totale + 1", "conta(passo.coda, totale)"),
                            ("totale + 1", "passo.inesistente"), ("variante Lista[T]", "variante Lista[T] fino a 0")):
            with self.subTest(dopo=dopo), self.assertRaises(Errore):
                leggi(CONTA.replace(prima, dopo))
        with self.assertRaisesRegex(Errore, "diminuisce"):
            leggi(NATURALE.replace("naturale(precedente,", "naturale(numero,"))

    def test_la_garanzia_non_giustifica_un_passo_pericoloso(self):
        for prima, dopo, errore in (
            ("totale + 1", "totale + 0", "Garanzia"),
            ("Fine { totale }", "Fine { 0 }", "Garanzia"),
            ("totale + 1", "totale + passo.testa", "64 bit"),
            ("totale + 1", "totale + 2", "64 bit"),
            ("totale <=", "totale == 0 e totale <=", "sulla coda"),
            ("totale <=", "totale != totale e totale <=", "Nessun valore"),
        ):
            with self.subTest(dopo=dopo), self.assertRaisesRegex(ErroreProva, errore):
                dimostra(leggi(CONTA.replace(prima, dopo)))

    def test_esecuzione_con_misura_implicita(self):
        for esempio, ingresso, previsto in (
            ("conta", "0 0\n42 3 2 7 11\n", "0\n45\n"),
            ("naturale", "-2 0\n-2 10001\n", "-2\n9999\n"),
            ("conta", "0 0\n0 2 1\n", ""),
            ("naturale", "0 0\n0 2 1\n", ""),
        ):
            esito = subprocess.run([RADICE / "talec", RADICE / "esempi" / (esempio + ".tale"), "--interpreta"],
                                   input=ingresso, text=True, capture_output=True, timeout=10)
            self.assertEqual((esito.returncode, esito.stdout), (0 if previsto else 1, previsto), esito.stderr)

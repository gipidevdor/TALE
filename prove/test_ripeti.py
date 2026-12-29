# SPDX-License-Identifier: Apache-2.0
"""Una ripetizione genera un obbligo distinto per ciascuna invocazione."""

import subprocess
import unittest
from pathlib import Path

from tale.dimostra import dimostra, ErroreProva
from tale.modello import leggi, Errore
from tale.grafica import nucleo


RADICE = Path(__file__).resolve().parents[1]
PERCORSO = RADICE / "esempi/traiettoria.tale"
FONTE = PERCORSO.read_text(encoding="utf-8")
PASSO = """funzione passo(n: Intero) restituisce Intero
    richiede { n >= 0 e n <= 100 }
    garantisce { risultato == n + 1 }
{ n + 1 }
"""


def prova(corpo):
    return f"""pubblica funzione prova(x: Intero) restituisce Intero
    richiede {{ x == 99 }}
    garantisce {{ risultato == 101 }}
{{ {corpo} }}
""" + PASSO


class Ripeti(unittest.TestCase):
    def test_il_terzo_passo_esce_dal_dominio(self):
        programma = leggi(prova("ripeti 2 volte da x applica passo"))
        self.assertEqual(dimostra(programma).count("Precondizione di passo"), 2)
        with self.assertRaisesRegex(ErroreProva, "Precondizione di passo.*x = 99"):
            dimostra(leggi(prova("ripeti 3 volte da x applica passo")))

    def test_ripetizione_finita(self):
        for corpo in ("ripeti x volte da x applica passo", "ripeti 0 volte da x applica passo",
                      "ripeti 48 volte da x applica passo", "ripeti 2 volte da x applica ignota",
                      "ripeti 2 volte da vero applica passo", "ripeti 2 volte da x passo"):
            with self.subTest(corpo=corpo), self.assertRaises(Errore):
                leggi(prova(corpo))

    def test_prova_per_ciascuna_iterazione(self):
        programma = leggi(FONTE)
        self.assertTrue(programma.sequenza)
        self.assertEqual(nucleo(programma).count(b"f0("), 33)
        self.assertEqual(dimostra(programma).count("Precondizione di passo"), 32)
        esito = subprocess.run([RADICE / "talec", PERCORSO, "--piano"], text=True,
                               check=True, capture_output=True, timeout=30)
        self.assertIn("chiamate 32", esito.stdout)
        self.assertIn("Pila massima: 80 byte", esito.stdout)

    def test_implicazione_pigra_e_associata_a_destra(self):
        testo = """pubblica funzione calcolo(x: Intero) restituisce Intero
    garantisce { vero implica falso implica falso }
    garantisce { risultato == 1 }
{ se x >= 0 implica passo(0) == 1 { 1 } altrimenti { 0 } }
""" + PASSO
        dimostra(leggi(testo.replace("vero implica falso implica falso", "falso implica vero implica falso")))
        dimostra(leggi(testo.replace("passo(0)", "passo(-1)").replace("x >= 0", "x < x")))
        with self.assertRaisesRegex(ErroreProva, "Precondizione di passo"):
            dimostra(leggi(testo.replace("passo(0)", "passo(-1)")))
        with self.assertRaises(Errore):
            leggi(testo.replace("vero implica", "4 implica"))

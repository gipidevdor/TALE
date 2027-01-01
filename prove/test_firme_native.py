# SPDX-License-Identifier: Apache-2.0
"""Le firme ricorsive condividono la cornice e conservano i dati di ogni padre."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tale.comando import pubblica
from tale.dimostra import dimostra
from tale.modello import leggi
from tale.sospese_native import prepara_sospese


RADICE = Path(__file__).resolve().parents[1]
MAC = sys.platform == "darwin" and platform.machine() == "arm64"

RISALITA = """
pubblica funzione risalita(n: Intero, a: Intero, b: Intero, c: Intero, d: Intero) restituisce Intero
    richiede { n >= 0 e n <= 1000000 e d >= 0 e d <= 100 }
    diminuisce { n }
    garantisce { risultato >= 0 e risultato <= 100 }
{
    se n == 0 { d }
    altrimenti { 100 - risalita(n - 1, a, b, c, d) }
}
"""

MISTA = """
pubblica funzione andata(n: Intero) restituisce Intero
    richiede { n >= 0 e n <= 20 }
    diminuisce { n }
    garantisce { risultato == n }
{
    se n == 0 { 0 }
    altrimenti { ritorno(n - 1, 1, 1, 1, 1) - ritorno(n - 1, 0, 0, 0, 0) + n - 1 }
}

funzione ritorno(m: Intero, a: Intero, b: Intero, c: Intero, d: Intero) restituisce Intero
    richiede { m >= 0 e m <= 20 e d >= 0 e d <= 1 }
    diminuisce { m }
    garantisce { risultato == m + d }
{
    se m == 0 { d }
    altrimenti { andata(m - 1) + d + 1 }
}
"""


def delega(quanti):
    firma = ", ".join(f"dato{i}: Intero" for i in range(quanti))
    return f"""
pubblica funzione ingresso({firma}) restituisce Intero
    richiede {{ dato0 >= 0 e dato0 <= 1000000 e dato255 >= 0 e dato255 <= 100 }}
    garantisce {{ risultato >= 0 e risultato <= 100 }}
{{ risalita(dato0, dato1, dato2, dato3, dato255) }}
""" + RISALITA.replace("pubblica funzione", "funzione")


class FirmeNative(unittest.TestCase):
    @unittest.skipUnless(MAC, "macOS arm64")
    def test_il_primo_figlio_legge_il_padre_anche_dopo_lo_scambio(self):
        scambio = RISALITA.replace("d >= 0", "c >= 0 e c <= 100 e d >= 0").replace(
            "n - 1, a, b, c, d", "n - 1, a, b, d, c")
        with tempfile.TemporaryDirectory() as cartella:
            esempio = Path(cartella) / "scambio.tale"
            esempio.write_text(scambio, encoding="utf-8")
            for sorgente, dati, atteso in ((esempio, "1 0 0 23 71", 77),
                                           (RADICE / "esempi/bilancio.tale", "5 100 8 2 1", 125)):
                for modo in ("--interpreta", "--compila"):
                    with self.subTest(sorgente=sorgente, modo=modo):
                        esito = subprocess.run(["./talec", sorgente, modo, "--lotto", "-"],
                                               input=dati + "\n", cwd=RADICE, text=True,
                                               capture_output=True, timeout=30)
                        self.assertEqual((esito.returncode, esito.stdout), (0, f"{atteso}\n"), esito.stderr)

    def test_intervallo_delle_firme(self):
        for fonte in (RISALITA, MISTA, delega(256)):
            with self.subTest(firma=fonte.splitlines()[1][:48]):
                programma = leggi(fonte)
                dimostra(programma)
                self.assertEqual(programma.sospese.cornice, 48)
                prepara_sospese(programma)

    def test_rifiuta_la_parola_in_eccesso(self):
        with tempfile.TemporaryDirectory() as cartella:
            sorgente = Path(cartella) / "ingresso.tale"
            sorgente.write_text(delega(257), encoding="utf-8")
            esito = subprocess.run(["./talec", sorgente, "--verifica"], cwd=RADICE,
                                   capture_output=True, text=True, timeout=30)
            self.assertEqual((esito.returncode, esito.stdout), (1, ""))
            self.assertIn("256", esito.stderr)

    @unittest.skipUnless(MAC, "macOS arm64")
    def test_delega_estesa_e_due_fratelli_con_firme_diverse_dal_padre(self):
        # Il primo figlio legge dati diversi dal secondo. Al ritorno servono
        # sia il risultato già salvato sia il parametro della firma più corta.
        with tempfile.TemporaryDirectory() as cartella:
            eseguibile = Path(cartella) / "calcolo"
            for fonte, dati, atteso in ((MISTA, (15,), 15),
                                        (RISALITA, (100001, 1, 2, 3, 29), 71),
                                        (delega(256), (2, *range(1, 255), 39), 39)):
                programma = leggi(fonte)
                dimostra(programma)
                pubblica(eseguibile, prepara_sospese(programma)[0], eseguibile=True)
                ingressi = tuple(map(str, dati))
                for argomenti, riga in ((ingressi, ""), ((), " ".join(ingressi) + "\n")):
                    with self.subTest(quanti=len(dati), canale="argomenti" if argomenti else "riga"):
                        esito = subprocess.run([eseguibile, *argomenti], input=riga,
                                               text=True, capture_output=True, timeout=30)
                        self.assertEqual((esito.returncode, esito.stdout), (0, f"{atteso}\n"), esito.stderr)

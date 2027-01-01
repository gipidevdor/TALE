# SPDX-License-Identifier: Apache-2.0
"""La fase deve riprendere la funzione esatta e mantenere l'ordine dei termini."""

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
ALTERNANZA = RADICE / "esempi/andata.tale"
TRE = RADICE / "esempi/tribonacci.tale"
MAC = sys.platform == "darwin" and platform.machine() == "arm64"


def riprese(figli):
    # Ogni coppia di risultati consecutivi dà 1. Un figlio rimasto
    # da solo vale n - figli. L'ordine è osservabile anche con 12 figli.
    coppie = [f"(scala(n - {i}) - scala(n - {i + 1}))" for i in range(1, figli, 2)]
    ultimo = f"scala(n - {figli})" if figli % 2 else "n"
    correzione = (figli + 1) // 2 if figli % 2 else -(figli // 2)
    passo = " + ".join((*coppie, ultimo, str(correzione)))
    return f"""
pubblica funzione scala(n: Intero) restituisce Intero
    richiede {{ n >= 0 e n <= 30 }}
    diminuisce {{ n }}
    garantisce {{ risultato == n }}
{{
    se n < {figli} {{ n }} altrimenti {{ {passo} }}
}}
"""


class GruppiNativi(unittest.TestCase):
    def esegui(self, *argomenti, ingresso=""):
        return subprocess.run(argomenti, input=ingresso, text=True, capture_output=True,
                              cwd=RADICE, timeout=30)

    def test_il_numero_dei_figli_determina_il_passo_della_pila(self):
        for figli, byte in ((3, 32), (4, 48), (6, 64), (9, 80), (12, 112)):
            with self.subTest(figli=figli), tempfile.TemporaryDirectory() as spazio:
                programma = leggi(riprese(figli))
                dimostra(programma)
                self.assertEqual(programma.sospese.cornice, byte)
                immagine, piano = prepara_sospese(programma)
                self.assertIn(f"{byte} ×", piano)
                if MAC:
                    binario = Path(spazio) / "scala"
                    pubblica(binario, immagine, eseguibile=True)
                    for n in (figli - 1, figli, figli + 5):
                        esito = self.esegui(binario, str(n))
                        self.assertEqual((esito.returncode, esito.stdout), (0, f"{n}\n"), esito.stderr)

    @unittest.skipUnless(MAC, "macOS arm64")
    def test_rientri_mutui_e_risultati_della_terza_chiamata(self):
        for sorgente, dati, attesi in (
            (ALTERNANZA, "0\n1\n2\n100001\n", "0\n1\n2\n100001\n"),
            (TRE, "0\n2\n3\n5\n10\n", "0\n2\n3\n11\n230\n"),
        ):
            for modo in ("--interpreta", "--compila"):
                with self.subTest(sorgente=sorgente, modo=modo):
                    esito = self.esegui("./talec", sorgente, modo, "--lotto", "-", ingresso=dati)
                    self.assertEqual((esito.returncode, esito.stdout), (0, attesi), esito.stderr)

    @unittest.skipUnless(MAC, "macOS arm64")
    def test_tre_firme_con_la_pubblica_al_centro_del_sorgente(self):
        # La prima funzione dichiarata si chiama per ultima. Ogni salto deve
        # rispettare il grafo anche se cambiano ordine, misura e nome del dato.
        ponte = """
funzione ponte(k: Intero) restituisce Intero
    richiede { k >= 0 }
    diminuisce { k }
    garantisce { risultato == k }
{ se k > 0 { andata(k - 1) + 1 } altrimenti { 0 } }
"""
        testo = ALTERNANZA.read_text(encoding="utf-8").replace("andata(m - 1)", "ponte(m - 1)")
        with tempfile.TemporaryDirectory() as cartella:
            esempio = Path(cartella) / "giro.tale"
            esempio.write_text(ponte + testo, encoding="utf-8")
            esito = self.esegui("./talec", esempio, "--compila", "--lotto", "-",
                                ingresso="0\n1\n2\n3\n4\n5\n10001\n")
            self.assertEqual((esito.returncode, esito.stdout), (0, "0\n1\n2\n3\n4\n5\n10001\n"), esito.stderr)

    @unittest.skipUnless(MAC, "macOS arm64")
    def test_memoria_della_privata_piu_ampia_e_rifiuto_atomico(self):
        # La pubblica conserva una sola destinazione. La privata alterna
        # destinazioni pubbliche e private e richiede cinque risultati.
        testo = ALTERNANZA.read_text(encoding="utf-8").replace(
            "-andata(m - 1) - 1",
            "-andata(m - 1) + andata(m - 1) + ritorno(m - 1) "
            "- ritorno(m - 1) - andata(m - 1) - 1",
        )
        with tempfile.TemporaryDirectory() as cartella:
            esempio = Path(cartella) / "riprendi.tale"
            esempio.write_text(testo, encoding="utf-8")
            programma = esempio.with_suffix("")
            self.assertEqual(leggi(testo).sospese.cornice, 48)
            creato = self.esegui("./talec", esempio, "-o", programma)
            self.assertEqual(creato.returncode, 0, creato.stderr)
            for n in (0, 1, 2, 3, 5, 6, 9):
                with self.subTest(n=n):
                    esito = self.esegui(programma, ingresso=f"{n}\n")
                    self.assertEqual((esito.returncode, esito.stdout), (0, f"{n}\n"), esito.stderr)
            primo_escluso = (2**63 - 1) // 48
            esito = self.esegui(programma, str(primo_escluso))
            self.assertEqual((esito.returncode, esito.stdout), (65, ""), esito.stderr)
            lotto = self.esegui("./talec", esempio, "--compila", "--lotto", "-",
                                ingresso=f"3\n{primo_escluso}\n")
            self.assertEqual((lotto.returncode, lotto.stdout), (1, ""), lotto.stderr)

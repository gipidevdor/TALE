# SPDX-License-Identifier: Apache-2.0
"""Riscontro delle garanzie di massimo sotto le due ipotesi di ramo."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tale.nucleo import verifica


ESEMPI = Path(__file__).resolve().parents[1] / "esempi"
SORGENTE = (ESEMPI / "massimo.tale").read_text(encoding="utf-8")
PROVA = (ESEMPI / "massimo.prova").read_text(encoding="utf-8")


def cambia_confronto(vero, falso, motivo_secondo):
    sorgente = SORGENTE.replace("se primo > secondo", f"se primo {vero} secondo")
    prova = PROVA.replace("primo > secondo", f"primo {vero} secondo")
    prova = prova.replace("primo <= secondo", f"primo {falso} secondo")
    prova = prova.replace("risultato secondo >= : >", f"risultato secondo >= : {vero}")
    prova = prova.replace("risultato primo >= : >=", f"risultato primo >= : {motivo_secondo}")
    return sorgente, prova


class Massimo(unittest.TestCase):
    def esegui_nucleo(self, *argomenti):
        return subprocess.run(
            [sys.executable, "-B", "-m", "tale.nucleo", *argomenti],
            cwd=ESEMPI.parent, env={**os.environ, "PATH": ""}, capture_output=True,
            text=True, timeout=10,
        )

    def test_comando_senza_risolutore(self):
        esito = self.esegui_nucleo("esempi/massimo.tale", "esempi/massimo.prova")
        self.assertEqual(esito.returncode, 0, esito.stderr)
        self.assertIn("massimo", esito.stdout)

    def test_genera_la_prova_di_ordine_senza_risolutore(self):
        esito = self.esegui_nucleo("esempi/massimo.tale", "--genera-ordine")
        self.assertEqual(esito.returncode, 0, esito.stderr)
        self.assertEqual(esito.stdout, PROVA)

    def test_il_confronto_invertito_produce_un_controesempio_controllabile(self):
        invertito = SORGENTE.replace("se primo > secondo", "se primo < secondo")
        self.assertNotEqual(invertito, SORGENTE)
        with tempfile.TemporaryDirectory() as cartella:
            copia = Path(cartella) / "copia.tale"
            copia.write_text(invertito, encoding="utf-8")
            ricerca = self.esegui_nucleo(copia, "--genera-ordine")
            self.assertEqual(ricerca.returncode, 1, ricerca.stderr)
            self.assertEqual(ricerca.stdout, "")
            controllo = self.esegui_nucleo(copia, "--controesempio", "1", "0")
            self.assertEqual(controllo.returncode, 0, controllo.stderr)
            self.assertIn("Controesempio controllato per massimo", controllo.stdout)
            for messaggio in (ricerca.stderr, controllo.stdout):
                self.assertIn("Garanzia violata alla riga 2", messaggio)
                self.assertIn("primo = 1, secondo = 0", messaggio)

            for fonte, secondo in (("esempi/massimo.tale", "0"), (copia, "1")):
                with self.subTest(fonte=fonte, secondo=secondo):
                    esito = self.esegui_nucleo(fonte, "--controesempio", "1", secondo)
                    self.assertEqual(esito.returncode, 1, esito.stderr)
                    self.assertEqual(esito.stdout, "")
                    self.assertNotIn("Traceback", esito.stderr)

    def test_testimoni_uguali_e_agli_estremi(self):
        minimo, massimo = -(2 ** 63), 2 ** 63 - 1
        for coppia in ("0 0", f"{minimo} {massimo}", f"{massimo} {minimo}"):
            with self.subTest(coppia=coppia):
                prova = PROVA.replace("testimone 0 0", f"testimone {coppia}")
                self.assertIn(f"testimone {coppia}\n", prova)
                self.assertEqual(verifica(SORGENTE, prova), "massimo")

    def test_testimone_fuori_da_intero(self):
        for coppia in (f"{-(2 ** 63) - 1} 0", f"0 {2 ** 63}"):
            with self.subTest(coppia=coppia), self.assertRaises(ValueError):
                verifica(SORGENTE, PROVA.replace("testimone 0 0", f"testimone {coppia}"))

    def test_parita_nel_ramo_vero(self):
        sorgente, prova = cambia_confronto(">=", "<", ">")
        self.assertNotEqual(sorgente, SORGENTE)
        self.assertEqual(verifica(sorgente, prova), "massimo")

    def test_confronto_invertito_anche_con_ipotesi_aggiornate(self):
        sorgente, prova = cambia_confronto("<", ">=", "<=")
        self.assertNotEqual(sorgente, SORGENTE)
        with self.assertRaisesRegex(ValueError, "Garanzia non dimostrata"):
            verifica(sorgente, prova)

    def test_la_garanzia_stretta_fallisce_solo_a_parita(self):
        sorgente = SORGENTE.replace("risultato == primo o risultato == secondo",
                                    "risultato > primo o risultato > secondo")
        passo = "garanzia risultato primo = risultato secondo = o : "
        stretta = "garanzia risultato primo > risultato secondo > o : "
        prova = PROVA.replace(passo + "sinistra =", stretta + "destra >")
        prova = prova.replace(passo + "destra =", stretta + "sinistra >=")
        self.assertNotEqual(sorgente, SORGENTE)
        with self.assertRaisesRegex(ValueError, "Garanzia non dimostrata"):
            verifica(sorgente, prova)

    def test_ogni_passo_dei_due_rami_e_necessario(self):
        righe = PROVA.splitlines(keepends=True)
        inizio = righe.index("ramo vero primo > secondo\n")
        for indice in range(inizio, len(righe)):
            with self.subTest(omessa=righe[indice]), self.assertRaises(ValueError):
                verifica(SORGENTE, "".join(righe[:indice] + righe[indice + 1:]))

    def test_motivazioni_del_ramo_opposto_e_caso_di_parita(self):
        for prima, dopo in (("ramo falso primo <= secondo", "ramo falso primo < secondo"),
                            ("corpo primo", "corpo secondo"),
                            ("sinistra =", "destra ="),
                            ("destra =", "sinistra ="),
                            ("risultato primo >= : >=", "risultato primo >= : >"),
                            ("risultato secondo >= : >", "risultato secondo >= : >=")):
            with self.subTest(passo=prima):
                prova = PROVA.replace(prima, dopo)
                self.assertNotEqual(prova, PROVA)
                with self.assertRaises(ValueError):
                    verifica(SORGENTE, prova)

    def test_rifiuta_un_requisito_con_calcolo_anche_se_tautologico(self):
        sorgente = SORGENTE.replace("    garantisce", "    richiede { primo * primo == primo * primo }\n    garantisce", 1)
        with self.assertRaisesRegex(ValueError, "dominio"):
            verifica(sorgente, PROVA)

    def test_controlla_anche_il_lato_non_usato_della_disgiunzione(self):
        sorgente = SORGENTE.replace("risultato == secondo", "risultato == secondo + 0")
        with self.assertRaisesRegex(ValueError, "Operando fuori profilo"):
            verifica(sorgente, PROVA)

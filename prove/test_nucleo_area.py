# SPDX-License-Identifier: Apache-2.0
"""La chiamata può usare solo il contratto dimostrato di quadrato."""

import os
import subprocess
import sys
import unittest
from pathlib import Path

from tale.nucleo import verifica


ESEMPI = Path(__file__).resolve().parents[1] / "esempi"
SORGENTE = (ESEMPI / "area.tale").read_text(encoding="utf-8")
PROVA = (ESEMPI / "area.prova").read_text(encoding="utf-8")


class Area(unittest.TestCase):
    def test_comando_senza_risolutore(self):
        esito = subprocess.run(
            [sys.executable, "-B", "-m", "tale.nucleo", "esempi/area.tale", "esempi/area.prova"],
            cwd=ESEMPI.parent, env={**os.environ, "PATH": ""}, capture_output=True,
            text=True, timeout=10,
        )
        self.assertEqual(esito.returncode, 0, esito.stderr)
        self.assertIn("area", esito.stdout)

    def test_sostituzione_con_nomi_diversi_e_argomento_errato(self):
        def rinomina(testo):
            return testo.replace("quadrato", "prodotto").replace("lato", "x").replace("misura", "y")

        sorgente, prova = rinomina(SORGENTE), rinomina(PROVA)
        self.assertEqual(verifica(sorgente, prova), "area")
        with self.assertRaises(ValueError):
            verifica(sorgente, prova.replace("risultato y y * =", "risultato x x * ="))
        with self.assertRaisesRegex(ValueError, "parametro del chiamante"):
            verifica(sorgente.replace("prodotto(y)", "prodotto(y + 1)"), prova)

    def test_corpo_equivalente_conserva_la_derivazione_pubblica(self):
        sorgente = SORGENTE.replace("    lato * lato\n", "    lato * lato + 0\n")
        prova = PROVA.replace("corpo lato lato *", "calcolo lato lato * 0 + : 0 9223372030926249001\n"
                              "corpo lato lato * 0 +")
        with self.assertRaises(ValueError):
            verifica(sorgente, PROVA)
        self.assertEqual(verifica(sorgente, prova), "area")

    def test_il_requisito_passa_ma_il_risultato_supera_la_garanzia(self):
        sorgente = SORGENTE.replace("misura <= 100", "misura <= 101")
        prova = PROVA.replace("dominio 0 100", "dominio 0 101")
        prova = prova.replace("requisito 0 100 entro", "requisito 0 101 entro")
        prova = prova.replace("ritorno 0 10000", "ritorno 0 10201")
        with self.assertRaisesRegex(ValueError, "Garanzia del chiamante"):
            verifica(sorgente, prova)

    def test_il_dominio_pubblico_deve_entrare_in_quello_privato(self):
        self.assertEqual(verifica(SORGENTE, PROVA), "area")
        sorgente = SORGENTE.replace("misura <= 100", "misura <= 3037000500")
        prova = PROVA.replace("dominio 0 100", "dominio 0 3037000500")
        with self.assertRaisesRegex(ValueError, "Requisito di chiamata"):
            verifica(sorgente, prova)

    def test_il_contratto_privato_deve_valere_per_il_corpo(self):
        sorgente = SORGENTE.replace("    lato * lato\n", "    lato + lato\n")
        prova = PROVA.replace("calcolo lato lato * : 0 9223372030926249001",
                              "calcolo lato lato + : 0 6074000998")
        prova = prova.replace("corpo lato lato *", "corpo lato lato +")
        self.assertNotEqual(sorgente, SORGENTE)
        with self.assertRaisesRegex(ValueError, "Identità non dimostrata"):
            verifica(sorgente, prova)

    def test_identita_del_risultato_non_descrive_il_valore_restituito(self):
        sorgente = SORGENTE.replace("risultato == lato * lato", "risultato == risultato")
        prova = PROVA.replace("garanzia risultato = lato lato * : 0 0 1",
                              "garanzia risultato = risultato : 0 0 1")
        prova = prova.replace("contratto quadrato risultato misura misura * =",
                              "contratto quadrato risultato risultato =")
        self.assertNotEqual(sorgente, SORGENTE)
        with self.assertRaisesRegex(ValueError, "solo dal parametro e dalle costanti"):
            verifica(sorgente, prova)

    def test_il_lemma_privato_non_fornisce_il_limite_superiore_al_chiamante(self):
        sorgente = SORGENTE.replace("garantisce { risultato == lato * lato }",
                                    "garantisce { risultato >= 0 }\n    dimostra { risultato == lato * lato }")
        prova = PROVA.replace("garanzia risultato = lato lato * : 0 0 1",
                              "lemma risultato = lato lato * : 0 0 1\n"
                              "garanzia risultato 0 >= : 0 9223372030926249001")
        prova = prova.replace("contratto quadrato risultato misura misura * =",
                              "contratto quadrato risultato 0 >=")
        prova = prova.replace("ritorno 0 10000", "ritorno 0 9223372036854775807")
        with self.assertRaisesRegex(ValueError, "Garanzia del chiamante"):
            verifica(sorgente, prova)

        # Con la sola promessa di non negatività la stessa chiamata è giustificata.
        sorgente = sorgente.replace(" e risultato <= 10000", "")
        prova = prova.replace("risultato 0 >= risultato 10000 <= e", "risultato 0 >=")
        self.assertEqual(verifica(sorgente, prova), "area")
        scaduta = prova.replace("contratto quadrato risultato 0 >=",
                                "contratto quadrato risultato misura misura * =")
        self.assertNotEqual(scaduta, prova)
        with self.assertRaises(ValueError):
            verifica(sorgente, scaduta)

    def test_ogni_passo_della_derivazione_e_necessario(self):
        righe = PROVA.splitlines(keepends=True)
        for indice, riga in enumerate(righe):
            with self.subTest(omessa=riga), self.assertRaises(ValueError):
                verifica(SORGENTE, "".join(righe[:indice] + righe[indice + 1:]))

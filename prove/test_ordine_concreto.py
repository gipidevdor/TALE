# SPDX-License-Identifier: Apache-2.0
"""Ricontrollo puntuale delle scelte fra due parametri Intero."""

import unittest
from pathlib import Path

from tale.nucleo import genera_ordine, verifica, verifica_controesempio


MASSIMO = (Path(__file__).resolve().parents[1] / "esempi/massimo.tale").read_text(encoding="utf-8")


class OrdineConcreto(unittest.TestCase):
    def test_le_due_alternative_coprono_separatamente_parita_e_ordine_stretto(self):
        testo = MASSIMO.replace("risultato >= primo", "primo < risultato o risultato == primo")
        prova = genera_ordine(testo)
        self.assertIn("garanzia primo risultato < risultato primo = o : insieme <=", prova)
        self.assertEqual(verifica(testo, prova), "massimo")
        with self.assertRaises(ValueError):
            verifica(testo, prova.replace("insieme <=", "sinistra >="))
        # Senza la parità entrambe le alternative sono false per 0 e 0.
        errato = testo.replace("risultato == primo }", "primo > secondo }")
        with self.assertRaisesRegex(ValueError, "primo = 0, secondo = 0"):
            genera_ordine(errato)
        falsa = prova.replace("primo risultato < risultato primo = o",
                              "primo risultato < primo secondo > o").replace("destra =", "destra >", 1)
        with self.assertRaisesRegex(ValueError, "Garanzia non dimostrata"):
            verifica(errato, falsa)

    def test_guardia_a_operandi_scambiati_ed_estremi_in_ordine_di_firma(self):
        minimo, massimo = str(-(2**63)), str(2**63 - 1)
        errato = MASSIMO.replace("se primo > secondo", "se secondo >= primo")
        casi = [(["1", "0"], 2, "0"), ([minimo, massimo], 3, minimo), ([massimo, minimo], 2, minimo)]
        for dati, riga, risultato in casi:
            with self.subTest(dati=dati):
                esito = verifica_controesempio(errato, dati)
                self.assertIn(f"Garanzia violata alla riga {riga}", esito)
                self.assertIn(f"risultato = {risultato}", esito)
                with self.assertRaises(ValueError):
                    verifica_controesempio(MASSIMO, dati)
        with self.assertRaises(ValueError):
            verifica_controesempio(errato, ["1", "1"])

    def test_a_parita_entrambe_le_alternative_strette_sono_false(self):
        testo = MASSIMO.replace("risultato == primo o risultato == secondo",
                                "primo < risultato o secondo < risultato")
        esito = verifica_controesempio(testo, ["-3", "-3"])
        self.assertIn("Garanzia violata alla riga 4", esito)
        self.assertIn("risultato = -3", esito)
        for dati in (["1", "0"], ["0", "1"]):
            with self.subTest(dati=dati), self.assertRaises(ValueError):
                verifica_controesempio(testo, dati)

    def test_rifiuta_anche_il_ramo_non_percorso_fuori_profilo(self):
        errato = MASSIMO.replace("se primo > secondo", "se primo < secondo")
        fuori = errato.replace("\n        primo\n", "\n        primo + 0\n")
        self.assertNotEqual(fuori, errato)
        with self.assertRaises(ValueError):
            verifica_controesempio(fuori, ["1", "0"])

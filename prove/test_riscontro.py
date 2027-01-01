# SPDX-License-Identifier: Apache-2.0
"""Alterazioni mirate fra la chiusura dei salti e la firma del Mach-O."""

import unittest
from unittest.mock import patch

from tale import nativo
from tale.modello import leggi


def sorgente(calcolo):
    return leggi(f"""pubblica funzione scelta(x: Intero) restituisce Intero
    richiede {{ x >= 0 e x <= 100 }}
    garantisce {{ risultato >= 0 }}
{{
    {calcolo}
}}
""")


class Riscontro(unittest.TestCase):
    def test_il_lettore_indica_la_prima_parola_errata_e_rifiuta_la_coda_troncata(self):
        from tale.riscontro import _Lettura, controlla_salti

        dati = bytes.fromhex("1f2003d5 1f2003d5")
        with self.assertRaisesRegex(ValueError, "incompleta"):
            controlla_salti(dati[:-1], messaggi=False)
        lettura = _Lettura(dati, 0, 1, 2, ("x",))
        with self.assertRaisesRegex(ValueError, "istruzione 0"):
            lettura.attendi(0)
        with self.assertRaisesRegex(ValueError, "istruzione 1"):
            lettura.attendi(0xD503201F, 0xD503201F)

    def altera(self, espressione, parola, sostituta):
        # Si corrompe una parola nella sezione di testo del file già composto.
        compone = nativo._macho

        def modifica(codice):
            dati = compone(codice)
            originale = parola.to_bytes(4, "little")
            posizione = dati.index(originale, nativo._PAGINA)
            self.assertEqual(posizione % 4, 0)
            return dati[:posizione] + sostituta.to_bytes(4, "little") + dati[posizione + 4:]

        programma = sorgente(espressione)
        nativo.immagine(programma)
        with patch.object(nativo, "_macho", modifica):
            with self.assertRaisesRegex(ValueError, "incoerente"):
                nativo.immagine(programma)

    def test_due_corpi_condividono_solo_la_formula_letta(self):
        from tale import macchina
        from tale.dimostra import ErroreProva

        testo = """pubblica funzione scegli(a: Intero, b: Intero) restituisce Intero
    garantisce { risultato == a o risultato == b }
{ se a < b { a } altrimenti { b } }
funzione copia(a: Intero, b: Intero) restituisce Intero
    garantisce { risultato == a o risultato == b }
{ se a < b { a } altrimenti { b } }
"""
        with patch.object(macchina, "_risolvi", wraps=macchina._risolvi) as invia:
            _, _, piano = nativo._prepara(leggi(testo))
            self.assertEqual(piano.count("· CMP CSEL"), 2)
            self.assertEqual(invia.call_count, 1)
        # Cambia il predicato di un solo corpo. L'altro resta valido.
        diverso = testo.replace("a < b", "a > b", 1)
        with patch.object(macchina, "_risolvi", side_effect=["unsat", "unknown"]) as invia:
            with self.assertRaisesRegex(ErroreProva, "inconclusa"):
                nativo.immagine(leggi(diverso))
            self.assertEqual(invia.call_count, 2)

    def test_anche_le_prove_parallele_conservano_il_contesto_incrementale(self):
        from tale.dimostra import _esegui_z3, prove_incrementali

        programma = leggi("""pubblica funzione scegli(a: Intero, b: Intero) restituisce Intero
    garantisce { risultato == a o risultato == b }
{ copia(a, b) }
funzione copia(a: Intero, b: Intero) restituisce Intero
    garantisce { risultato == a o risultato == b }
{ se a < b { a } altrimenti { b } }
""")
        with prove_incrementali(), patch("tale.dimostra._esegui_z3", wraps=_esegui_z3) as invia:
            prima = nativo._prepara(programma)
            self.assertGreater(invia.call_count, 1)
            invia.reset_mock()
            self.assertEqual(nativo._prepara(programma), prima)
            invia.assert_not_called()

    def test_sottrazione_scambiata_per_somma(self):
        self.altera("100 - x", 0xEB000020, 0xAB000020)

    def test_salto_spostato_di_una_parola(self):
        # B +2 deve oltrepassare la costante nel ramo alternativo.
        self.altera("se x < 3 { 1 } altrimenti { 0 }", 0x14000002, 0x14000001)

    def test_prodotto_con_meta_alta_errata(self):
        self.altera("(x + 1) * x", 0x9B407C22, 0x9B407C02)

    def test_costante_alterata(self):
        self.altera("54321", 0xD2800000 | (54321 << 5), 0xD2800000 | (54320 << 5))

    def test_confronto_con_segno_invertito(self):
        self.altera("x", 0x9A9FB7E0, 0x9A9FA7E0)

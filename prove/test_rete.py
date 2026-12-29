# SPDX-License-Identifier: Apache-2.0
"""Ammissione al calcolo esatto tramite rete affine e rettifica."""

from dataclasses import replace
import json
from pathlib import Path
from struct import pack
import unittest

from tale.modello import leggi
from tale.rete import configurazione


CAMPIONI = Path("esempi/campioni.tale").read_text(encoding="utf-8")


def funzione(corpo):
    return leggi(f"""pubblica funzione taglia(x: Intero) restituisce Intero
    garantisce {{ risultato >= 0 }}
{{ {corpo} }}
""")


class Rete(unittest.TestCase):
    def test_sequenza_con_nomi_locali_diversi(self):
        sorgente = """pubblica funzione filtra(fondo: Sequenza di Intero, segnale: Sequenza di Intero)
    restituisce Sequenza di Intero
{ per ogni (x, y) in (fondo, segnale) calcola campioni(x, y) }
""" + CAMPIONI.replace("pubblica funzione", "funzione")
        programma = leggi(sorgente)
        dati = pack("<qq", 12, 31)
        self.assertEqual(configurazione(programma, dati), configurazione(leggi(CAMPIONI), dati))
        invertita = replace(programma.corpo, argomenti=programma.corpo.argomenti[::-1])
        with self.assertRaisesRegex(ValueError, "ordine"):
            configurazione(replace(programma, corpo=invertita), dati)

    def test_campioni(self):
        dati = pack("<4q", -500, 500, 500, -500)
        self.assertEqual(json.loads(configurazione(leggi(CAMPIONI), dati)), {"a": 2, "b": -1, "c": 3})

    def test_ramo_inverso_e_confine(self):
        programma = funzione("se 0 >= x * 2 { 0 } altrimenti { x + x }")
        dati = pack("<4q", -1024, 0, 1024, 0)
        self.assertEqual(json.loads(configurazione(programma, dati)), {"a": 2, "b": 0, "c": 0})
        with self.assertRaisesRegex(ValueError, "Coppia 2"):
            configurazione(programma, pack("<4q", 0, 0, 1025, 0))

    def test_dati_non_rappresentabili(self):
        programma = funzione("se x > 0 { x } altrimenti { 0 }")
        for dati in (b"", b"corto", pack("<qq", 0, 1), pack("<qq", -(2**63), 0)):
            with self.subTest(dati=dati), self.assertRaises(ValueError):
                configurazione(programma, dati)
        ignora = leggi(CAMPIONI.replace("2 * segnale - fondo + 3", "segnale"))
        with self.assertRaisesRegex(ValueError, "2048"):
            configurazione(ignora, pack("<qq", 0, 2049))

    def test_cancellazione_eccessiva(self):
        programma = funzione("se x - 1 > 0 { x - 1 } altrimenti { 0 }")
        with self.assertRaisesRegex(ValueError, "2048"):
            configurazione(programma, pack("<qq", 2048, 0))

    def test_calcoli_estranei(self):
        for corpo in ("x", "se x > 1 { x } altrimenti { 0 }",
                      "se x > 0 { x * x } altrimenti { 0 }",
                      "se x > 0 { x } altrimenti { 1 }",
                      "se x > 0 { 2049 * x } altrimenti { 0 }"):
            with self.subTest(corpo=corpo), self.assertRaises(ValueError):
                configurazione(funzione(corpo), pack("<qq", 1, 0))
        with self.assertRaises(ValueError):
            configurazione(leggi(Path("esempi/area.tale").read_text()), pack("<qq", 1, 0))

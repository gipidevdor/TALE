# SPDX-License-Identifier: Apache-2.0
"""Ordine degli operandi, scelte dirette e riscontro del nucleo di avvio."""

import platform
import sys
import unittest
from pathlib import Path
from struct import iter_unpack, pack
from unittest.mock import patch

from tale.comando import strumenti
from tale.intermedio import abbassa
from tale.modello import Nodo, leggi
from tale.nativo import _prepara


ESEMPI = Path(__file__).resolve().parents[1] / "esempi"
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"
RAMI = """pubblica funzione rami(x: Intero, y: Intero) restituisce Intero
    richiede { x >= 0 e x <= 10 e y >= 0 e y <= 10 }
    garantisce { risultato >= 0 e risultato <= 110 }
{
    se x > y { (x - y) * (x + 1) } altrimenti { (y - x) * (y + 1) }
}
"""


def esempio(nome):
    return leggi((ESEMPI / f"{nome}.tale").read_text(encoding="utf-8"))


class Intermedio(unittest.TestCase):
    def test_sottrazione_prima_del_prodotto_e_ordine_dei_rami(self):
        passi = abbassa(leggi(RAMI).corpo, {"x": 19, "y": 21})
        condizione, vero, falso = passi[-1].argomenti
        self.assertEqual(passi[-1].op, "se")
        self.assertEqual(passi[condizione - 1].op, "confronto_diretto")
        self.assertEqual(passi[condizione - 1].valore, ">")
        for ramo, nomi in ((vero, ("x", "y")), (falso, ("y", "x"))):
            prodotto = passi[ramo - 1]
            self.assertEqual(prodotto.op, "*")
            differenza, somma = (passi[i - 1] for i in prodotto.argomenti)
            self.assertEqual((differenza.op, somma.op), ("-", "+"))
            self.assertEqual(tuple(passi[i - 1].valore for i in differenza.argomenti), nomi)
            self.assertEqual(tuple(passi[i - 1].valore for i in somma.argomenti), (nomi[0], 1))

    def test_i_parametri_in_memoria_escludono_le_forme_dirette(self):
        for nome, diretta, ordinaria in (("quadrato", "prodotto_diretto", "*"),
                                          ("massimo", "scelta_diretta", "se")):
            with self.subTest(nome=nome):
                programma = esempio(nome)
                registri = dict(zip(programma.parametri, (19, 21)))
                self.assertEqual(abbassa(programma.corpo, registri)[-1].op, diretta)
                self.assertEqual(abbassa(programma.corpo, {})[-1].op, ordinaria)

    def test_la_chiamata_interna_produce_il_secondo_argomento(self):
        passi = abbassa(esempio("scegli").corpo, {"x": 19, "y": 21})
        self.assertEqual([(p.op, p.valore) for p in passi],
                         [("nome", "y"), ("nome", "x"), ("chiamata", "riduci"), ("chiamata", "ultimo")])
        self.assertEqual(passi[2].argomenti, (2,))
        self.assertEqual(passi[3].argomenti, (1, 3))

    def test_gli_argomenti_dopo_il_secondo_restano_in_ordine(self):
        figli = tuple(Nodo("numero", (), i, 1, 1) for i in range(4))
        corpo = Nodo("chiamata", figli, "quattro", 1, 1)

        def esegui(dati):
            eventi = list(iter_unpack("<7q", dati))
            self.assertEqual(eventi[-1][1:5], (5, 1, 2, 4))
            return b"".join(pack("<5q", 1, i, 0, 0, 0) for i in range(1, 5)) + pack("<5q", 15, 5, 1, 2, 4)

        passi = abbassa(corpo, {}, esegui)
        self.assertEqual(passi[-1].argomenti, (1, 2, 3, 4))
        self.assertEqual(passi, abbassa(corpo, {}))

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_passi_immagine_e_piano_coincidono_con_il_primo_avvio(self):
        with strumenti() as (_, seleziona):
            esegui = seleziona.operazioni
            for nome in ("quadrato", "massimo", "area", "scegli", "rami"):
                with self.subTest(nome=nome):
                    programma = leggi(RAMI) if nome == "rami" else esempio(nome)
                    registri = dict(zip(programma.parametri, (19, 21)))
                    attesi = abbassa(programma.corpo, registri)
                    self.assertEqual(abbassa(programma.corpo, registri, esegui), attesi)
                    with patch.object(seleziona, "operazioni", wraps=esegui) as operazioni:
                        nativo = _prepara(programma, seleziona)
                        operazioni.assert_called()
                    self.assertEqual(nativo, _prepara(programma))

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_rifiuta_anche_un_solo_campo_alterato_nella_risposta(self):
        corpo = leggi(RAMI).corpo
        with strumenti() as (_, seleziona):
            def altera(dati):
                risposta = seleziona.operazioni(dati)
                if campo is None:
                    return risposta[:-1]
                righe = list(iter_unpack("<5q", risposta))
                ultima = list(righe[-1])
                ultima[campo] += 1
                return risposta[:-40] + pack("<5q", *ultima)

            for campo in (None, 0, 1, 2, 3, 4):
                with self.subTest(campo=campo), self.assertRaises(ValueError):
                    abbassa(corpo, {"x": 19, "y": 21}, altera)

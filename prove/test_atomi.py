# SPDX-License-Identifier: Apache-2.0
"""Confronta le azioni del lettore con il vocabolario e i ruoli delle parole."""

import platform
import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path
from struct import iter_unpack, pack, pack_into, unpack_from
from unittest.mock import patch

from tale.canale import Canale, RifiutoLotto
from tale.comando import pubblica, strumenti
from tale.dimostra import ErroreProva, dimostra
from tale.interprete import interpreta
from tale.lotto_nativo import immagine_lotto
from tale.modello import leggi
from tale.moduli import leggi_modulo


FONTE = Path(__file__).resolve().parents[1] / "compilatore/atomi.tale"
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"
PROVA = """pubblica funzione prova(x: Intero) restituisce Intero
    richiede { 0 <= x e x <= 10 }
    garantisce { risultato == 1 - x }
{ -x + 1 }
"""


def attesi(parola, ruolo, seguito):
    # Per ciascun ruolo le due colonne distinguono un nome da una chiamata.
    if parola in ("nome", "risultato", "vero", "falso"):
        libero = {"vero": 13, "falso": 14}.get(parola, 9)
        azioni = ((libero, 10), (9, 10), (11, 18), (12, 19), (20, 15), (16, 16), (17, 17))
        return azioni[ruolo][seguito == 1], 0
    if ruolo == 5 and parola in (".", "{"):
        return (21 if parola == "." else 22), 0
    if parola == "-" and seguito == 2:
        return 8, 0
    return {"(": (1, 0), "ripeti": (2, 0), "esamina": (3, 0), "se": (4, 6),
            "non": (5, 3), "-": (6, 6), "cifre": (7, 0)}.get(parola, (0, 0))


class Atomi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.testo = FONTE.read_text(encoding="utf-8")
        cls.programma = leggi(cls.testo)
        dimostra(cls.programma)
        if NATIVO:
            cartella = tempfile.TemporaryDirectory()
            cls.addClassCleanup(cartella.cleanup)
            cls.eseguibile = Path(cartella.name) / "atomi"
            pubblica(cls.eseguibile, immagine_lotto(cls.programma), eseguibile=True)

    def test_tutte_le_parole_in_ogni_ruolo_e_con_ogni_seguito(self):
        avvio = FONTE.with_name("avvio.tale")
        parole = leggi_modulo(avvio, avvio.read_bytes())[0].ciclo.parole
        grafie = ("", *parole, "(", "-", "cifre", "nome", ".", "{")
        self.assertEqual(len(grafie), 54)
        righe = list(product(range(54), range(7), range(3)))
        dati = b"".join(pack("<3q", *riga) for riga in righe)
        risposta = interpreta(self.programma, [dati])
        self.assertEqual(len(risposta), 16 * len(righe))
        for (codice, ruolo, seguito), esito in zip(righe, iter_unpack("<2q", risposta)):
            parola = grafie[codice]
            self.assertEqual(esito, attesi(parola, ruolo, seguito), (parola, ruolo, seguito))
        if NATIVO:
            with Canale(self.eseguibile, ingressi=3, uscite=2) as canale:
                self.assertEqual(canale.esegui(dati), risposta)

    def test_fuori_dominio_annulla_il_lotto(self):
        valida = pack("<3q", 49, 0, 2)
        for riga in ((-1, 0, 0), (54, 0, 0), (51, -1, 0), (51, 7, 0), (49, 0, -1), (49, 0, 3)):
            dati = valida + pack("<3q", *riga)
            with self.subTest(riga=riga):
                with self.assertRaisesRegex(ValueError, "riga 2.*precondizione"):
                    interpreta(self.programma, [dati])
                if NATIVO:
                    with Canale(self.eseguibile, ingressi=3, uscite=2) as canale:
                        with self.assertRaises(RifiutoLotto):
                            canale.esegui(dati)

    def test_il_meno_prefisso_deve_legare_prima_della_somma(self):
        errato = self.testo.replace("azione: 6, livello: 6", "azione: 6, livello: 4", 1)
        self.assertNotEqual(errato, self.testo)
        with self.assertRaisesRegex(ErroreProva, "Garanzia violata.*parola = 49"):
            dimostra(leggi(errato))
        programma = leggi(PROVA)
        dimostra(programma)
        self.assertEqual(programma.corpo.op, "+")
        self.assertEqual(programma.corpo.argomenti[0].op, "neg")
        # Con livello 4 la somma entra nell'operando del meno.
        diverso = leggi(PROVA.replace("-x + 1", "-(x + 1)"))
        self.assertEqual(diverso.corpo.op, "neg")
        self.assertEqual(diverso.corpo.argomenti[0].op, "+")
        with self.assertRaisesRegex(ErroreProva, "Garanzia violata"):
            dimostra(diverso)

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_il_lettore_rifiuta_il_livello_alterato_del_meno(self):
        esegui = Canale.esegui

        def altera(canale, dati):
            risposta = esegui(canale, dati)
            if canale.percorso.name != "atomi":
                return risposta
            self.assertEqual(len(dati), 54 * 7 * 3 * 24)
            self.assertEqual(len(risposta), 54 * 7 * 3 * 16)
            indice = 49 * 7 * 3
            self.assertEqual(unpack_from("<3q", dati, indice * 24), (49, 0, 0))
            self.assertEqual(unpack_from("<2q", risposta, indice * 16), (6, 6))
            alterata = bytearray(risposta)
            pack_into("<2q", alterata, indice * 16, 6, 4)
            return bytes(alterata)

        with strumenti() as (scansiona, _):
            self.assertEqual(leggi(PROVA, scansiona=scansiona), leggi(PROVA))
        with patch.object(Canale, "esegui", altera), self.assertRaisesRegex(ValueError, "atomi"):
            with strumenti() as (scansiona, _):
                leggi(PROVA, scansiona=scansiona)

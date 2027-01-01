# SPDX-License-Identifier: Apache-2.0
"""Il riferimento e la dichiarazione hanno priorità diverse sulla stessa grafia."""

import platform
import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path
from struct import pack

from tale.canale import Canale, RifiutoLotto
from tale import comando
from tale.dimostra import ErroreProva, dimostra
from tale.interprete import interpreta
from tale.lettura import Ruolo
from tale.modello import leggi
from tale.moduli import leggi_modulo


FONTE = Path(__file__).resolve().parents[1] / "compilatore/ruoli.tale"
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"


def attesi(tipo, generica, costante, legame, predicato, parametro, identificatore, riservata):
    # Il primo avvio consulta prima i tipi, poi i nomi del lettore semplice.
    ruoli = ((tipo, Ruolo.TIPO), (generica, Ruolo.GENERICA), (costante, Ruolo.COSTANTE),
             (legame and not parametro, Ruolo.LEGAME), (predicato, Ruolo.PREDICATO),
             (parametro, Ruolo.PARAMETRO))
    ruolo = next((codice for presente, codice in ruoli if presente), Ruolo.LIBERO)
    errore = 1 if predicato else 2 if costante else 3 if not identificatore or riservata else 0
    return ruolo, errore


class Ruoli(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dati = FONTE.read_bytes()
        cls.testo = cls.dati.decode()
        cls.programma, _ = leggi_modulo(FONTE, cls.dati)
        cls.obblighi = dimostra(cls.programma)
        if NATIVO:
            cls.immagine, cls.piano = comando.prepara_lotto(cls.programma)
            cartella = tempfile.TemporaryDirectory()
            cls.addClassCleanup(cartella.cleanup)
            cls.eseguibile = Path(cartella.name) / "ruoli"
            comando.pubblica(cls.eseguibile, cls.immagine, eseguibile=True)

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_il_lettore_nativo_conserva_ruoli_obblighi_e_immagine_prima_della_firma(self):
        with comando.strumenti() as (scansiona, seleziona):
            riletto, materiale = leggi_modulo(FONTE, self.dati, scansiona)
            self.assertEqual((riletto, materiale), (self.programma, self.dati))
            self.assertEqual(dimostra(riletto), self.obblighi)
            self.assertEqual(comando.prepara_lotto(riletto, seleziona=seleziona), (self.immagine, self.piano))

    def test_tutte_le_combinazioni_anche_quando_i_nomi_coincidono(self):
        righe = tuple(product((0, 1), repeat=8))
        dati = b"".join(pack("<8q", *riga) for riga in righe)
        atteso = b"".join(pack("<2q", *attesi(*riga)) for riga in righe)
        self.assertEqual(interpreta(self.programma, [dati]), atteso)
        if NATIVO:
            with Canale(self.eseguibile, ingressi=8, uscite=2) as canale:
                self.assertEqual(canale.esegui(dati), atteso)

    def test_ogni_bit_fuori_dominio_annulla_anche_la_prima_riga(self):
        valida = pack("<8q", 0, 0, 0, 0, 0, 0, 1, 0)
        for posizione, valore in product(range(8), (-1, 2)):
            riga = [0] * 8
            riga[posizione] = valore
            dati = valida + pack("<8q", *riga)
            with self.subTest(posizione=posizione, valore=valore):
                with self.assertRaisesRegex(ValueError, "riga 2.*precondizione"):
                    interpreta(self.programma, [dati])
                if NATIVO:
                    with Canale(self.eseguibile, ingressi=8, uscite=2) as canale:
                        with self.assertRaises(RifiutoLotto):
                            canale.esegui(dati)

    def test_il_contratto_esclude_priorita_invertite_e_nomi_riservati(self):
        for prima, dopo, esempio in (
            ("sia riferimento = se tipo == 1", "sia riferimento = se tipo == 1 e generica == 0",
             "tipo = 1, generica = 1"),
            ("sia locale = se legame == 1 e parametro == 0", "sia locale = se legame == 1",
             "legame = 1, predicato_noto = [01], parametro = 1"),
            ("sia rifiuto = se predicato_noto == 1", "sia rifiuto = se predicato_noto == 1 e costante_nota == 0",
             "costante_nota = 1, legame = [01], predicato_noto = 1"),
            ("sia libero = se identificatore == 1 e riservata == 0", "sia libero = se identificatore == 1",
             "identificatore = 1, riservata = 1"),
        ):
            with self.subTest(variante=dopo):
                alterato = self.testo.replace(prima, dopo)
                self.assertNotEqual(alterato, self.testo)
                with self.assertRaisesRegex(ErroreProva, f"Garanzia violata.*{esempio}"):
                    dimostra(leggi(alterato))

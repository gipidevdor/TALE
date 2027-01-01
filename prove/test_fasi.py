# SPDX-License-Identifier: Apache-2.0
"""Confronta il raggruppamento e l'ordine delle clausole con il primo avvio."""

import platform
import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path
from struct import iter_unpack, pack
from unittest.mock import patch

from tale import comando
from tale.canale import Canale, RifiutoLotto
from tale.dimostra import ErroreProva, dimostra
from tale.interprete import interpreta
from tale.modello import leggi
from tale.moduli import leggi_modulo


FONTE = Path(__file__).resolve().parents[1] / "compilatore/fasi.tale"
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"
DISCESA = """pubblica funzione scegli(n: Intero) restituisce Intero
    richiede { n >= 0 }
    richiede { n <= 10 }
    diminuisce { n }
    garantisce { risultato >= 0 }
    garantisce { risultato == n }
    dimostra { n >= 0 }
    dimostra { n <= 10 }
{ se n == 0 { 0 } altrimenti { scegli(n - 1) + 1 } }
"""
LEGAME = """pubblica funzione confronto(x: Intero) restituisce Intero
    garantisce { risultato == 14 }
{
    sia valore = 4
    -2 + valore * 4
}
"""

# Una riga per fase delle clausole. La coppia dà l'azione e lo stato successivo.
_CLAUSOLE = {
    1: {1: (2, 1), 2: (3, 2), 3: (4, 3)},
    2: {3: (4, 3)},
    3: {3: (4, 3), 4: (5, 4)},
    4: {4: (5, 4)},
}


def atteso(fase, simbolo, minimo, oltre):
    if fase == 0:
        return int(not oltre and simbolo >= minimo), 0
    arresto = 6 if fase in (1, 2) else 0
    return _CLAUSOLE[fase].get(simbolo, (arresto, fase))


class Fasi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dati = FONTE.read_bytes()
        cls.programma = leggi(cls.dati.decode())
        dimostra(cls.programma)
        cls.righe = tuple(product(range(5), range(-1, 6), range(7), range(2)))
        cls.ingresso = b"".join(pack("<4q", *riga) for riga in cls.righe)
        if NATIVO:
            immagine, _ = comando.prepara_lotto(cls.programma)
            cartella = tempfile.TemporaryDirectory()
            cls.addClassCleanup(cartella.cleanup)
            cls.eseguibile = Path(cartella.name) / "fasi"
            comando.pubblica(cls.eseguibile, immagine, eseguibile=True)

    def test_il_dominio_completo_del_lotto(self):
        self.assertEqual(len(self.righe), 490)
        risposte = interpreta(self.programma, [self.ingresso])
        self.assertEqual(len(risposte), 16 * len(self.righe))
        for riga, risposta in zip(self.righe, iter_unpack("<2q", risposte)):
            self.assertEqual(risposta, atteso(*riga), riga)
        if NATIVO:
            with Canale(self.eseguibile, ingressi=4, uscite=2) as canale:
                self.assertEqual(canale.esegui(self.ingresso), risposte)

    def test_il_primo_valore_oltre_ciascun_limite_annulla_il_lotto(self):
        valida = pack("<4q", 0, 0, 0, 0)
        for campo, limiti in enumerate(((-1, 5), (-2, 6), (-1, 7), (-1, 2))):
            for valore in limiti:
                riga = [0] * 4
                riga[campo] = valore
                dati = valida + pack("<4q", *riga)
                with self.subTest(riga=riga):
                    with self.assertRaisesRegex(ValueError, "riga 2.*precondizione"):
                        interpreta(self.programma, [dati])
                    if NATIVO:
                        with Canale(self.eseguibile, ingressi=4, uscite=2) as canale:
                            with self.assertRaises(RifiutoLotto):
                                canale.esegui(dati)

    def test_il_contratto_esclude_la_perdita_del_confine_e_il_ritorno_alle_garanzie(self):
        testo = self.dati.decode()
        for prima, dopo in (("minimo > simbolo", "minimo >= simbolo"),
                            ("fase < 4", "fase <= 4"),
                            ("azione: 3, prossima: 2", "azione: 3, prossima: 1")):
            with self.subTest(alterazione=dopo):
                errato = testo.replace(prima, dopo, 1)
                self.assertNotEqual(errato, testo)
                with self.assertRaisesRegex(ErroreProva, "Garanzia violata.*Controesempio"):
                    dimostra(leggi(errato))


@unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
class LettoreFasi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        strumenti = comando.strumenti()
        scansiona, seleziona = strumenti.__enter__()
        cls.addClassCleanup(strumenti.__exit__, None, None, None)
        cls.scansiona = staticmethod(scansiona)
        cls.seleziona = staticmethod(seleziona)

    def test_il_lettore_associa_ogni_riga_alla_sua_decisione(self):
        for riga in product(range(5), range(-1, 6), range(7), range(2)):
            self.assertEqual(self.scansiona.fasi(*riga), atteso(*riga), riga)

    def test_rilettura_albero_obblighi_e_immagine_prima_della_firma(self):
        for testo in (FONTE.read_text(encoding="utf-8"), DISCESA, LEGAME):
            with self.subTest(inizio=testo.splitlines()[0]):
                iniziale, dati = leggi_modulo(FONTE, testo.encode())
                riletto, materiale = leggi_modulo(FONTE, testo.encode(), self.scansiona)
                self.assertEqual((riletto, materiale), (iniziale, dati))
                self.assertEqual(dimostra(riletto), dimostra(iniziale))
                self.assertEqual(comando.prepara_lotto(riletto, seleziona=self.seleziona),
                                 comando.prepara_lotto(iniziale))

    def test_il_lettore_rifiuta_azione_o_fase_alterate(self):
        fasi = self.scansiona.fasi
        for fase, campo in product(range(5), range(2)):
            def altera(stato, simbolo, minimo, oltre):
                risposta = list(fasi(stato, simbolo, minimo, oltre))
                if stato == fase:
                    risposta[campo] ^= 1
                return tuple(risposta)

            with self.subTest(fase=fase, campo=campo), patch.object(self.scansiona, "fasi", altera):
                with self.assertRaisesRegex(ValueError, "fasi"):
                    leggi(LEGAME if fase == 0 else DISCESA, self.scansiona)

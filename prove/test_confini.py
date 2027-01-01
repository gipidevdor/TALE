# SPDX-License-Identifier: Apache-2.0
"""Corrispondenza delle graffe sul nastro, anche per moduli ancora incompleti."""

import platform
import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path
from struct import Struct

from tale import comando
from tale.canale import Canale, RifiutoLotto
from tale.dimostra import ErroreProva, _risolvi, dimostra
from tale.interprete import interpreta
from tale.lotto_nativo import prepara_nastro
from tale.modello import leggi
from tale.moduli import leggi_modulo


FONTE = Path(__file__).resolve().parents[1] / "compilatore/confini.tale"
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"
CELLA = Struct("<4q")
INGRESSO = Struct("<10q")
USCITA = Struct("<11q")


def codifica(celle):
    return b"".join(CELLA.pack(*cella) for cella in celle)


def immagini(segni):
    # Una pila esterna di indici dà l'oracolo indipendente dal campo d.
    n = len(segni)
    dati = [(n, 0, 0, 0)]
    atteso = [None]
    pila = []
    for i, segno in enumerate(segni, 1):
        dati.append((segno, 0, 0, 0))
        prima = len(pila)
        if segno == 1:
            pila.append(i)
        elif segno == 2 and pila:
            origine = pila.pop()
            atteso[origine] = (prima - 1, prima, i, 0)
        atteso.append((prima, len(pila), 0, 0))
    atteso[0] = (n, len(pila), 0, 0)
    return dati, atteso


def rifiuti():
    yield [(0, 0, 0, 0)]
    yield [(65537, 0, 0, 0)]
    yield [(2, 0, 0, 0), (1, 0, 0, 0)]
    yield [(1, 1, 0, 0), (1, 0, 0, 0)]
    for cella in ((-1, 0, 0, 0), (3, 0, 0, 0), (1, 1, 0, 0), (0, 0, 1, 0), (2, 0, 0, 1)):
        yield [(2, 0, 0, 0), (1, 0, 0, 0), cella]


class Confini(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.testo = FONTE.read_text(encoding="utf-8")
        cls.programma = leggi(cls.testo)
        cls.obblighi = dimostra(cls.programma)
        cls.immagine, cls.piano = prepara_nastro(cls.programma)

    def simula(self, dati):
        celle = list(dati)
        memoria = (0,) * 5
        indice = 0
        # Intestazione, una visita per parola, una per apertura e chiusura del nastro.
        for _ in range(2 * len(celle)):
            self.assertIn(indice, range(len(celle)))
            riga = INGRESSO.pack(*memoria, *celle[indice], len(celle))
            uscita = USCITA.unpack(interpreta(self.programma, [riga]))
            memoria = uscita[:5]
            indice, scrivi = uscita[5:7]
            if scrivi != -1:
                self.assertIn(scrivi, range(len(celle)))
                celle[scrivi] = uscita[7:]
            if indice == -1:
                self.assertEqual(scrivi, 0)
                return celle
        self.fail("Più di due visite per parola e due per l'intestazione.")

    def test_tutte_le_sequenze_fino_a_cinque_parole(self):
        for n in range(1, 6):
            for segni in product(range(3), repeat=n):
                dati, atteso = immagini(segni)
                self.assertEqual(self.simula(dati), atteso, segni)
        for dati in rifiuti():
            with self.subTest(dati=dati), self.assertRaisesRegex(ValueError, "precondizione"):
                self.simula(dati)

    def test_obblighi_del_passo_e_riscontro_del_nastro(self):
        for formule in (self.obblighi, self.piano):
            numero = formule.count("(check-sat)")
            self.assertGreater(numero, 0)
            self.assertEqual(_risolvi(formule).splitlines(), ["unsat"] * numero)

    def test_un_indice_anticipato_o_una_madre_persa_violano_il_contratto(self):
        for prima, dopo in (("n: m.n, i: i, profondita: dopo", "n: m.n, i: m.i, profondita: dopo"),
                            ("sia termine = se m.chiudi == 1 { m.i }", "sia termine = se m.chiudi == 1 { m.i - 1 }"),
                            ("sia madre = se segno == 1 { m.cima }", "sia madre = se segno == 1 { 0 }")):
            with self.subTest(variante=dopo):
                self.assertEqual(self.testo.count(prima), 1)
                programma = leggi(self.testo.replace(prima, dopo))
                with self.assertRaisesRegex(ErroreProva, "Garanzia violata.*Controesempio"):
                    dimostra(programma)

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_nastro_firmato_al_limite_e_ripresa_su_un_documento_diverso(self):
        dati = self.testo.encode()
        with comando.strumenti() as (scansiona, seleziona):
            riletto, materiale = leggi_modulo(FONTE, dati, scansiona)
            self.assertEqual((riletto, materiale), (self.programma, dati))
            self.assertEqual(dimostra(riletto), self.obblighi)
            self.assertEqual(prepara_nastro(riletto, seleziona), (self.immagine, self.piano))
        with tempfile.TemporaryDirectory() as cartella:
            programma = Path(cartella) / "confini"
            comando.pubblica(programma, self.immagine, eseguibile=True)
            with Canale(programma, ingressi=4, uscite=4) as canale:
                for segni in ((2, 1, 1, 0, 2, 2, 2, 1), [1] * 65536, [1] * 32768 + [2] * 32768,
                              (1, 2), (2,), (0,), (1, 1, 2)):
                    dati, atteso = immagini(segni)
                    risposta = canale.esegui(codifica(dati))
                    self.assertEqual(risposta, codifica(atteso))
            for dati in rifiuti():
                with self.subTest(dati=dati), Canale(programma, ingressi=4, uscite=4) as canale:
                    with self.assertRaises(RifiutoLotto):
                        canale.esegui(codifica(dati))

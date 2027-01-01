# SPDX-License-Identifier: Apache-2.0
"""Dalla firma pubblica ai valori composti letti e scritti dal processo arm64."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tale.dimostra import ErroreProva, dimostra
from tale.modello import Errore, leggi


RADICE = Path(__file__).resolve().parents[1]
ESITO = (RADICE / "esempi/esito.tale").read_text(encoding="utf-8")
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"
MINIMO = -(1 << 63)
MASSIMO = (1 << 63) - 1

SCAMBIO = """struttura Coppia[T, U] { prima: T, seconda: U }
variante Scelta[T] { Dato(T), Nessuno, Livello(Intero) }

funzione copia[T](dato: T) restituisce T
    garantisce { risultato == dato }
{ dato }

funzione inoltra(x: Scelta[Coppia[Intero, Logico]]) restituisce Scelta[Coppia[Intero, Logico]]
    garantisce { risultato == x }
{ copia[Scelta[Coppia[Intero, Logico]]](x) }

pubblica funzione scambio(x: Scelta[Coppia[Intero, Logico]], y: Intero)
    restituisce Scelta[Coppia[Intero, Logico]]
    garantisce { risultato == x }
{ inoltra(x) }
"""


def specchio(quanti):
    campi = ", ".join(f"c{i}: Intero" for i in range(quanti))
    return f"""struttura Riga {{ {campi} }}

pubblica funzione specchio(a: Riga, b: Riga) restituisce Riga
    garantisce {{ risultato == b }}
{{ b }}
"""


class Pubblici(unittest.TestCase):
    def setUp(self):
        cartella = tempfile.TemporaryDirectory()
        self.addCleanup(cartella.cleanup)
        self.cartella = Path(cartella.name)
        self.fonte = self.cartella / "sorgente.tale"
        self.binario = self.cartella / "programma"

    def compila(self, testo, *opzioni, codice=0):
        self.fonte.write_text(testo, encoding="utf-8")
        esito = subprocess.run([RADICE / "talec", self.fonte, *opzioni], capture_output=True,
                               text=True, timeout=30)
        self.assertEqual(esito.returncode, codice, esito.stderr)
        self.assertNotIn("Traceback", esito.stderr)
        return esito

    def test_promessa_sul_caso_e_sul_dato(self):
        self.compila(ESITO, "--verifica")
        for errato in ("v != misura.dato", "v == 1"):
            with self.subTest(errato=errato), self.assertRaisesRegex(ErroreProva, "Controesempio"):
                dimostra(leggi(ESITO.replace("v == misura.dato", errato)))
        with self.assertRaisesRegex(ErroreProva, "Controesempio"):
            dimostra(leggi(ESITO.replace("non misura.acceso", "misura.acceso")))

    def test_chiamata_privata_con_risultato_composto(self):
        dimostra(leggi(SCAMBIO))
        alterato = SCAMBIO.replace("risultato == x", "risultato != x", 1)
        with self.assertRaisesRegex(ErroreProva, "Controesempio"):
            dimostra(leggi(alterato))

    def test_il_chiamante_dipende_dal_contratto_completo(self):
        debole = SCAMBIO.replace("risultato == dato", "vero")
        with self.assertRaisesRegex(ErroreProva, "Funzione inoltra.*Controesempio"):
            dimostra(leggi(debole))
        # L'ultimo campo va controllato anche se il primo è sempre corretto.
        testo = """struttura Punto { x: Intero, y: Intero }
funzione sposta(p: Punto) restituisce Punto
    garantisce { risultato.x == p.x }
{ Punto { x: p.x, y: p.y + 1 } }
pubblica funzione passa(dato: Punto) restituisce Punto
    garantisce { risultato.x == dato.x }
{ sposta(dato) }
"""
        with self.assertRaisesRegex(ErroreProva, rf"p\.y = {MASSIMO}"):
            dimostra(leggi(testo))

    def test_copia_privata_di_sedici_campi_e_ingressi_logici(self):
        privata = """funzione copia[T](dato: T) restituisce T
    garantisce { risultato == dato }
{ dato }
"""
        testo = specchio(16).replace("pubblica funzione", privata + "pubblica funzione")
        dimostra(leggi(testo.replace("{ b }", "{ copia[Riga](b) }")))
        dimostra(leggi(specchio(16).replace(": Intero", ": Logico")))

    def test_firma_concreta(self):
        dimostra(leggi(ESITO.replace("misura: Misura", "misura: Misura, x: Intero, y: Intero")))
        for testo in (
            ESITO.replace("funzione esito(", "funzione esito[T]("),
            ESITO.replace("Esito[Intero]", "Esito"),
            ESITO.replace("Esito[Intero]", "Esito[Inesistente]"),
            ESITO.replace("misura: Misura", "misura: T"),
            ESITO.replace("misura: Misura", "misura: Logico"),
            ESITO.replace("Esito[Intero]", "Esito[Intero, Intero]"),
        ):
            with self.subTest(firma=testo.partition("pubblica funzione")[2][:90]), self.assertRaisesRegex(Errore, "Riga"):
                leggi(testo)

    def calcola(self, parole, atteso=None):
        for canale in ("argomenti", "ingresso ordinario"):
            with self.subTest(canale=canale, parole=parole):
                dati = [str(n) for n in parole]
                argomenti = dati if canale == "argomenti" else []
                ingresso = "" if argomenti else " ".join(dati) + "\n"
                esito = subprocess.run([self.binario, *argomenti], input=ingresso,
                                       capture_output=True, text=True, timeout=5)
                if atteso is None:
                    self.assertEqual(esito.returncode, 65, esito.stderr)
                    self.assertEqual(esito.stdout, "")
                else:
                    self.assertEqual(esito.returncode, 0, esito.stderr)
                    self.assertEqual(esito.stdout, " ".join(map(str, atteso)) + "\n")

    @unittest.skipUnless(NATIVO, "serve un Mac arm64")
    def test_limiti_della_misura_e_precondizione(self):
        self.compila(ESITO, "-o", self.binario)
        for valore in (-100, 0, 100):
            self.calcola((valore, 1), (0, valore))
            self.calcola((valore, 0), (1, 0))
        for dati in [(-101, 0), (101, 1), (0, 2), (0, -1), (10,), (3, 0, 0), ("3a", 1)]:
            self.calcola(dati)

    @unittest.skipUnless(NATIVO, "serve un Mac arm64")
    def test_alternative_inattive_e_dato_annidato(self):
        self.compila(SCAMBIO, "-o", self.binario)
        for dati in [(0, MINIMO, 1, 0), (0, MASSIMO, 0, 0), (1, 0, 0, 0), (2, 0, 0, -11)]:
            self.calcola((*dati, -4), dati)
        for dati in [(-1, 0, 0, 0), (3, 0, 0, 0), (1, 1, 0, 0), (1, 0, 1, 0),
                     (0, 1, 1, 1), (0, 1, 2, 0), (2, 1, 0, 1), (2, 0, 1, 1)]:
            self.calcola((*dati, 0))

    @unittest.skipUnless(NATIVO, "serve un Mac arm64")
    def test_trentadue_parole_e_sedici_risultati(self):
        self.compila(specchio(16), "-o", self.binario)
        coda = (MINIMO, *range(-7, 7), MASSIMO)
        dati = tuple(range(16)) + coda
        self.calcola(dati, coda)
        self.calcola(dati[:-1])
        self.calcola(dati + (0,))
        self.calcola(dati[:-1] + (MASSIMO + 1,))

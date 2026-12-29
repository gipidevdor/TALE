# SPDX-License-Identifier: Apache-2.0
"""Una vista del sorgente usa posizioni assolute in byte anche dopo un errore."""

import platform
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path

from tale import comando
from tale.modello import Errore, leggi
from tale.moduli import leggi_modulo


RADICE = Path(__file__).resolve().parents[1]
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"


class VistaDecimale(unittest.TestCase):
    def test_lessico_dopo_usa_e_normalizzazione(self):
        principale = """usa copia // ignora 77
pubblica funzione prova(unita\u0300: Intero) restituisce Intero
    richiede { unità >= -0010 e unità <= 99 }
    garantisce { risultato == unità-34+56 }
{ copia(unita\u0300-34)+56 }
"""
        privata = """pubblica funzione copia(x: Intero) restituisce Intero
    garantisce { risultato == x }
{ x+0 }
"""
        richieste = []

        def scansiona(testo):
            self.fail(f"Richiesta senza vista per {testo}")

        @contextmanager
        def sorgente(dati):
            def leggi(inizio):
                numero = re.compile(rb"[+-]?[0-9]+").match(dati, inizio)
                self.assertIsNotNone(numero, (inizio, dati[inizio:inizio + 10]))
                richieste.append(numero[0])
                return int(numero[0]), numero.end()

            yield leggi

        scansiona.sorgente = sorgente
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "prova.tale"
            fonte.with_name("copia.tale").write_text(privata, encoding="utf-8")
            dati = principale.encode("utf-8")
            atteso = leggi_modulo(fonte, dati)
            self.assertEqual(leggi_modulo(fonte, dati, scansiona=scansiona), atteso)
        self.assertEqual(richieste, [b"-0010", b"99", b"-34", b"+56", b"-34", b"+56", b"+0"])

    def test_il_successo_richiede_almeno_una_cifra(self):
        from tale.dimostra import ErroreProva, dimostra

        fonte = RADICE / "compilatore/avvio.tale"
        dati = fonte.read_bytes().replace(b"accetta { byte >= 48", b"accetta { byte >= 49")
        with self.assertRaisesRegex(ErroreProva, "Garanzia violata"):
            dimostra(leggi_modulo(fonte, dati)[0])

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_viste_annidate_e_rilascio(self):
        with comando.strumenti() as (scansiona, seleziona):
            with scansiona.sorgente(b"a-0012)") as prima:
                self.assertEqual(prima(1), (-12, 6))
                with scansiona.sorgente(b"b+34;") as seconda:
                    self.assertEqual(seconda(1), (34, 4))
                self.assertEqual(prima(1), (-12, 6))
                self.assertEqual(scansiona("15"), 15)
                self.assertEqual(prima(1), (-12, 6))
                seleziona(0, 0)
                self.assertEqual(prima(1), (-12, 6))
            for leggi in (prima, seconda):
                with self.assertRaises(ValueError):
                    leggi(1)

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_il_meno_binario_non_estende_il_limite_positivo(self):
        modello = """pubblica funzione prova(x: Intero) restituisce Intero
    garantisce { risultato == x }
{ x--9223372036854775808 }
"""
        with comando.strumenti() as (scansiona, _):
            self.assertEqual(leggi(modello, scansiona=scansiona), leggi(modello))
            with self.assertRaisesRegex(Errore, "Riga 3, colonna 5.*64 bit"):
                leggi(modello.replace("x--", "x-"), scansiona=scansiona)

    def test_comando_al_limite_negativo(self):
        modello = """// unità
pubblica funzione limite(x: Intero) restituisce Intero
    garantisce { risultato <= x o risultato > x }
{ -922337203685477580CIFRA }
"""
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "limite.tale"
            for cifra, codice in (("8", 0), ("9", 1)):
                with self.subTest(cifra=cifra):
                    fonte.write_text(modello.replace("CIFRA", cifra), encoding="utf-8")
                    esito = subprocess.run([RADICE / "talec", fonte, "--verifica"],
                                           capture_output=True, text=True, timeout=30)
                    self.assertEqual(esito.returncode, codice, esito.stderr)
                    if codice:
                        self.assertRegex(esito.stderr, "Riga 4, colonna 3.*64 bit")

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_posizioni_assolute_e_separatori(self):
        dati = "unità = -007,+000;-9223372036854775808→9223372036854775807 12-34".encode()
        with comando.strumenti() as (scansiona, _):
            with scansiona.sorgente(dati) as leggi:
                for numero in re.finditer(rb"[+-]?[0-9]+", dati):
                    with self.subTest(inizio=numero.start()):
                        self.assertEqual(leggi(numero.start()), (int(numero[0]), numero.end()))

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_ripresa_dopo_segno_isolato_e_superamento(self):
        with comando.strumenti() as (scansiona, _):
            for errato, errore in ((b"x", ValueError), (b"+", ValueError), (b"-", ValueError),
                                   (b"--1", ValueError), (b"+9223372036854775808", OverflowError),
                                   (b"-9223372036854775809", OverflowError)):
                with self.subTest(errato=errato):
                    dati = errato + b";-42"
                    with scansiona.sorgente(dati) as leggi:
                        with self.assertRaises(errore):
                            leggi(0)
                        self.assertEqual(leggi(len(errato) + 1), (-42, len(dati)))
                        with self.assertRaises(ValueError):
                            leggi(len(dati))
            for segno in (b"+", b"-"):
                with scansiona.sorgente(b"1;" + segno) as leggi:
                    with self.assertRaises(ValueError):
                        leggi(2)
                    self.assertEqual(leggi(0), (1, 1))

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_ultimo_byte_della_vista_massima(self):
        with comando.strumenti() as (scansiona, _):
            dati = b"-" + b"0" * 65516 + b"9223372036854775808"
            with scansiona.sorgente(dati) as leggi:
                self.assertEqual(leggi(0), (-(1 << 63), 65536))
                self.assertEqual(leggi(65535), (8, 65536))
                with self.assertRaises(OverflowError):
                    leggi(1)
                self.assertEqual(leggi(65534), (8, 65536))

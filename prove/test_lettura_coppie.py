# SPDX-License-Identifier: Apache-2.0
"""Il nucleo riceve un numero intero per richiesta e conserva i confini fra richieste."""

import platform
import sys
import unittest
from unittest.mock import Mock

from tale import comando
from tale.modello import Errore, leggi


FONTE = """pubblica funzione leggiNumero(x: Intero) restituisce Intero
    garantisce { risultato == risultato }
{ NUMERO }
"""
MINIMO = -(1 << 63)
MASSIMO = (1 << 63) - 1
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"


class LetturaNumeri(unittest.TestCase):
    def test_una_richiesta_con_la_grafia_originale(self):
        for numero in ("-0000", "７", "007", "-0012304", "123405", "990099",
                       str(MINIMO), str(MASSIMO)):
            with self.subTest(numero=numero):
                spia = Mock(side_effect=int)
                testo = FONTE.replace("NUMERO", numero)
                programma = leggi(testo, scansiona=spia)
                spia.assert_called_once_with(numero)
                self.assertEqual(programma.corpo.valore, int(numero))
                self.assertEqual(programma, leggi(testo))

    def test_segno_esplicito_nella_costante(self):
        testo = "costante limite: Intero = +00071\n" + FONTE.replace("NUMERO", "limite")
        spia = Mock(side_effect=int)
        self.assertEqual(leggi(testo, scansiona=spia).corpo.valore, 71)
        spia.assert_called_once_with("+00071")

    def test_superamento_segnalato_all_origine(self):
        for numero in (str(MASSIMO + 1), str(MINIMO - 1), "1" * 20):
            with self.subTest(numero=numero):
                spia = Mock(side_effect=OverflowError)
                with self.assertRaisesRegex(Errore, "Riga 3, colonna 3.*64 bit"):
                    leggi(FONTE.replace("NUMERO", numero), scansiona=spia)
                spia.assert_called_once_with(numero)


@unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
class ScansioneNativa(unittest.TestCase):
    def test_segno_e_ultima_cifra_dopo_un_prefisso_di_zeri(self):
        with comando.strumenti() as (scansiona, _):
            for segno in ("", "+", "-"):
                for cifra in ("6", "7", "8", "9"):
                    cifre = "922337203685477580" + cifra
                    atteso = int(segno + cifre)
                    for lunghezza in (65535, 65536):
                        with self.subTest(segno=segno, cifra=cifra, lunghezza=lunghezza):
                            testo = segno + cifre.zfill(lunghezza - len(segno))
                            if MINIMO <= atteso <= MASSIMO:
                                self.assertEqual(scansiona(testo), atteso)
                            else:
                                with self.assertRaises(OverflowError):
                                    scansiona(testo)
                            self.assertEqual(scansiona("0"), 0)

    def test_segno_fuori_posto_e_lunghezza_eccessiva(self):
        with comando.strumenti() as (scansiona, _):
            for segno in ("+", "-"):
                for testo in (segno + "0" * 65536, "0" * 65535 + segno,
                              segno + "0" * 65533 + segno + "1"):
                    with self.subTest(segno=segno, lunghezza=len(testo), fine=testo[-2:]):
                        with self.assertRaises(ValueError):
                            scansiona(testo)
                        self.assertEqual(scansiona(segno + "01"), int(segno + "01"))

    def test_confronto_con_il_lettore_di_avvio(self):
        with comando.strumenti() as (scansiona, _):
            for numero in ("0", "-000", "７", "-0012304", "123405", "990099",
                           str(MINIMO), str(MASSIMO), "-000" + str(-MINIMO)):
                with self.subTest(numero=numero):
                    testo = FONTE.replace("NUMERO", numero)
                    self.assertEqual(leggi(testo, scansiona=scansiona), leggi(testo))
            self.assertEqual(scansiona("+00071"), 71)
            self.assertEqual(scansiona("-" + "0" * 65516 + str(-MINIMO)), MINIMO)
            self.assertEqual(scansiona("0" * 65535 + "7"), 7)

    def test_rifiuto_e_richiesta_successiva(self):
        with comando.strumenti() as (scansiona, seleziona):
            for numero in (str(MASSIMO + 1), str(MINIMO - 1), "9" * 65536):
                with self.subTest(numero=numero[:20]):
                    with self.assertRaises(OverflowError):
                        scansiona(numero)
                    self.assertEqual(scansiona("-42"), -42)
            for numero in ("", "-", "+", "12a", "1 2", "4\n7", "8\x009", "--3"):
                with self.subTest(numero=numero):
                    with self.assertRaises(ValueError):
                        scansiona(numero)
                    self.assertEqual(scansiona("15"), 15)
                    self.assertEqual(seleziona(21, 19), 0x9A93C2A0)

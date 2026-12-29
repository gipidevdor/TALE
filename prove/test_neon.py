# SPDX-License-Identifier: Apache-2.0
"""Confronto fra lotti ARM64 scalari, coppie NEON e coda dispari."""

import platform
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from struct import pack
from unittest.mock import Mock, patch

from tale.canale import Canale
from tale.comando import pubblica
from tale.dimostra import dimostra
from tale.lotto import _misura
from tale.lotto_nativo import immagine_lotto
from tale.modello import leggi
from tale import neon
from tale.neon import costruisci


MINIMO = -(1 << 63)
MASSIMO = (1 << 63) - 1


class Confronto(unittest.TestCase):
    def test_lemmi_e_alterazioni(self):
        neon.verifica_corsie()
        for nome, prima, dopo in (("_PRODOTTO", "(* a d)", "(* a c)"),
                                   ("_SCELTA", "bvnot maschera", "bvnot a")):
            formula = getattr(neon, nome)
            self.assertIn(prima, formula)
            with self.subTest(nome=nome), patch.object(neon, nome, formula.replace(prima, dopo)):
                with self.assertRaises(neon.ErroreProva):
                    neon.verifica_corsie()

    def test_prova_inconclusa_esclude_il_candidato(self):
        with patch.object(neon, "_risolvi", return_value="unknown"), \
                patch.object(neon.subprocess, "run") as compila:
            with self.assertRaises(neon.ErroreProva):
                costruisci(None, None)
            compila.assert_not_called()

    def test_rifiuta_anche_un_solo_bit_alterato_nella_coda(self):
        dati = pack("<qq", 3, 5) * 1025
        atteso = pack("<q", 5) * 1025
        canale = Mock()
        canale.esegui.return_value = atteso[:-1] + b"\x80"
        with self.assertRaisesRegex(ValueError, "differisce"):
            _misura(canale, dati, atteso)
        canale.esegui.assert_called_once_with(dati)


@unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64"
                     and shutil.which("clang"), "richiede macOS arm64 e clang")
class Neon(unittest.TestCase):
    def setUp(self):
        spazio = tempfile.TemporaryDirectory()
        self.addCleanup(spazio.cleanup)
        self.cartella = Path(spazio.name)

    def confronta(self, sorgente, coppie, calcolo, dimensioni):
        programma = leggi(sorgente)
        dimostra(programma)
        cpu = self.cartella / "riferimento"
        pubblica(cpu, immagine_lotto(programma), eseguibile=True)
        vettore = costruisci(programma, self.cartella)
        with Canale(cpu) as scalare, Canale(vettore) as neon:
            for n in dimensioni:
                with self.subTest(righe=n):
                    righe = [coppie[i % len(coppie)] for i in range(n)]
                    dati = b"".join(pack("<qq", x, y) for x, y in righe)
                    atteso = b"".join(pack("<q", calcolo(x, y)) for x, y in righe)
                    riferimento = scalare.esegui(dati)
                    self.assertEqual(riferimento, atteso)
                    self.assertEqual(neon.esegui(dati), riferimento)

    def test_confronto_con_segno_e_richieste_successive(self):
        fonte = Path("esempi/massimo.tale").read_text(encoding="utf-8")
        coppie = [(MINIMO, MASSIMO), (-8, -9), (0, 0), (MASSIMO, MINIMO),
                  (MINIMO, MINIMO), (1, -3), (0, 1 << 40)]
        self.confronta(fonte, coppie, max, (0, 1, 2, 3, 1023, 1024, 1025, 65539, 7))

    def test_prodotti_con_meta_alta_e_segni_opposti(self):
        fonte = """pubblica funzione prodotto(x: Intero, y: Intero) restituisce Intero
    richiede { x >= -1099511627776 e x <= 1099511627776 }
    richiede { y >= -8388607 e y <= 8388607 }
    garantisce { risultato == x * y }
{ x * y }
"""
        coppie = [(1 << 40, -8388607), (-(1 << 40), -8388607),
                  (-(1 << 40) + 1, 17), ((1 << 34) + 5, 65537), (-7, 0)]
        self.confronta(fonte, coppie, lambda x, y: x * y, (5, 2049))

    def test_sequenza_con_chiamata_privata_e_legame(self):
        fonte = Path("esempi/sequenza.tale").read_text(encoding="utf-8")
        coppie = [(0, 4), (1, 5), (500, -500), (-500, 500), (2, 1)]
        self.confronta(fonte, coppie, lambda x, y: max(0, 2 * x - y + 3), (7, 1025))

    def test_legame_valutato_solo_nel_ramo_ammesso(self):
        fonte = """pubblica funzione riduci(x: Intero) restituisce Intero
    garantisce { risultato <= x }
{
    sia precedente = x - 1
    se x <= 0 { x } altrimenti { precedente }
}
"""
        coppie = [(x, 0) for x in (MINIMO, 1, MASSIMO, 0, -1)]
        self.confronta(fonte, coppie, lambda x, y: x if x <= 0 else x - 1, (5, 1))

    def test_maschere_logiche_con_valori_estremi(self):
        fonte = """pubblica funzione scegli(x: Intero, y: Intero) restituisce Intero
    garantisce { risultato == x o risultato == y }
{
    se non (x != y) o (x <= 0 e y >= 0) { x } altrimenti { y }
}
"""
        coppie = [(MINIMO, MASSIMO), (MASSIMO, MINIMO), (5, 5), (1, 0), (0, 2)]
        self.confronta(fonte, coppie, lambda x, y: x if x == y or x <= 0 <= y else y,
                       (5, 1025))

    @unittest.skipUnless(shutil.which("otool"), "richiede otool")
    def test_istruzioni_a_due_corsie(self):
        programma = leggi(Path("esempi/sequenza.tale").read_text(encoding="utf-8"))
        dimostra(programma)
        binario = costruisci(programma, self.cartella)
        testo = subprocess.check_output(["otool", "-tvV", binario], text=True, timeout=10)
        self.assertRegex(testo, r"\bld2(?:\.2d|\s+\{\s*v[0-9]+\.2d)")
        self.assertRegex(testo, r"\b(?:add|sub|cmgt)(?:\.2d|\s+v[0-9]+\.2d)")

    def test_traiettorie_indipendenti(self):
        def avanza(n, _):
            for _ in range(32):
                n = 2 * n if n <= 500 else n - 501
            return n

        fonte = Path("esempi/traiettoria.tale").read_text(encoding="utf-8")
        self.confronta(fonte, [(n, 0) for n in range(1001)], avanza, (1001, 2003))

    def test_protocollo_troncato_o_troppo_lungo(self):
        programma = leggi(Path("esempi/massimo.tale").read_text(encoding="utf-8"))
        dimostra(programma)
        binario = costruisci(programma, self.cartella)
        for dati in (b"\x01", pack("<I", 1), pack("<Iq", 1, 3), pack("<I", (1 << 20) + 1)):
            with self.subTest(dati=dati):
                esito = subprocess.run([binario], input=dati, capture_output=True, timeout=5)
                self.assertEqual((esito.returncode, esito.stdout), (65, b""))

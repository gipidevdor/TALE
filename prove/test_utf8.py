# SPDX-License-Identifier: Apache-2.0
"""La decodifica indica il primo byte della sequenza errata, anche nei moduli."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unicodedata import normalize
from unittest.mock import patch

from tale import comando
from tale.canale import Canale
from tale.dimostra import ErroreProva, dimostra
from tale.modello import Errore, leggi
from tale.moduli import leggi_modulo


RADICE = Path(__file__).resolve().parents[1]
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"
PRINCIPALE = """// città
usa copia
pubblica funzione prova(x: Intero) restituisce Intero
    garantisce { risultato == x }
{ copia(x) }
""".encode()
COPIA = """pubblica funzione copia(x: Intero) restituisce Intero
    garantisce { risultato == x }
{ x }
""".encode()


class ContrattoUTF8(unittest.TestCase):
    def test_il_corpo_deve_rispettare_il_contratto_di_decodifica(self):
        testo = (RADICE / "compilatore/utf8.tale").read_text(encoding="utf-8")
        dimostra(leggi(testo))
        # Le soglie dei corpi usano confronti diversi da quelli delle garanzie.
        for prima, dopo in (("a < 194", "a < 193"),
                            ("a == 237 e b >= 160", "a == 237 e b > 160"),
                            ("a == 244 e b >= 144", "a == 244 e b > 144"),
                            ("restanti < 4", "restanti < 3"),
                            ("* 64 + d - 128", "* 64 + d - 127")):
            with self.subTest(variante=dopo):
                self.assertEqual(testo.count(prima), 1)
                programma = leggi(testo.replace(prima, dopo))
                with self.assertRaisesRegex(ErroreProva, "Garanzia violata.*Controesempio"):
                    dimostra(programma)


@unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
class LetturaUTF8(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        strumenti = comando.strumenti()
        cls.scansiona = staticmethod(strumenti.__enter__()[0])
        cls.addClassCleanup(strumenti.__exit__, None, None, None)

    def confronta(self, dati):
        try:
            atteso = dati.decode("utf-8")
        except UnicodeDecodeError as avvio:
            with self.assertRaises(UnicodeDecodeError) as nativo:
                self.scansiona.unicode(dati)
            self.assertEqual(nativo.exception.start, avvio.start)
        else:
            composto, vista = self.scansiona.unicode(dati)
            self.assertEqual(composto, normalize("NFC", atteso))
            self.assertEqual(len(vista), len(dati))

    def test_il_troncamento_raggiunge_il_canale_unicode(self):
        richiesta = Canale.richiesta
        invii = []

        def osserva(canale, dati, attesi, **opzioni):
            if canale.percorso.name == "utf8":
                invii.append(len(dati))
            return richiesta(canale, dati, attesi, **opzioni)

        with patch.object(Canale, "richiesta", osserva):
            for dati in (b"prefisso:\xe2\x82", b"prefisso:\xe2\x82\xac"):
                with self.subTest(dati=dati):
                    invii.clear()
                    self.confronta(dati)
                    self.assertTrue(any(invii))
            # Il chiamante ASCII lascia al solo modulo la richiesta Unicode.
            with tempfile.TemporaryDirectory() as cartella:
                fonte = Path(cartella) / "prova.tale"
                fonte.with_name("copia.tale").write_bytes(COPIA + b"// \xf0\x90")
                chiamante = b"\n" + PRINCIPALE.partition(b"\n")[2]
                invii.clear()
                with self.assertRaisesRegex(Errore, "Riga 2, copia.tale: UTF-8"):
                    leggi_modulo(fonte, chiamante, self.scansiona)
                self.assertTrue(any(invii))

    def test_tutti_i_byte_iniziali_e_le_seconde_posizioni_critiche(self):
        prefisso = "à𐐀\t".encode()
        for primo in range(256):
            with self.subTest(primo=primo):
                self.confronta(prefisso + bytes([primo]) + b"\x80" * 3)
        # E0 e F0 escludono le grafie troppo lunghe. ED esclude i
        # surrogati, F4 gli scalari oltre U+10FFFF.
        for primo, resto in ((0xc2, b""), (0xdf, b""), (0xe0, b"\x80"),
                            (0xe1, b"\x80"), (0xed, b"\x80"), (0xef, b"\x80"),
                            (0xf0, b"\x80\x80"), (0xf1, b"\x80\x80"), (0xf4, b"\x80\x80")):
            for secondo in range(256):
                with self.subTest(primo=primo, secondo=secondo):
                    self.confronta(prefisso + bytes((primo, secondo)) + resto)

    def test_interruzione_e_ripresa_dopo_ogni_prefisso(self):
        prefisso = "citta\u0300𐐀".encode()
        for carattere in ("\u0080", "\u07ff", "\u0800", "\ud7ff", "\ue000",
                          "\uffff", "\U00010000", "\U0010ffff"):
            intero = carattere.encode()
            self.confronta(prefisso + intero)
            for lunghezza in range(1, len(intero)):
                for indice, coda in enumerate((b"", b"X", b"\xff", b"\xc2\x80")):
                    with self.subTest(codice=ord(carattere), lunghezza=lunghezza, coda=coda):
                        self.confronta(prefisso + intero[:lunghezza] + coda)
                        # Una coda diversa evita il riuso della risposta precedente.
                        self.confronta(intero + bytes((48 + lunghezza, 48 + indice)))

    def test_fine_esatta_a_65536_byte(self):
        for carattere in ("\x7f", "¢", "€", "\U0010ffff"):
            with self.subTest(codice=ord(carattere)):
                dati = carattere.encode().rjust(65536, b" ")
                self.confronta(dati)
                self.confronta(dati[:-1] + b"\xff")
        for manca in (1, 2, 3):
            with self.subTest(manca=manca):
                self.confronta(b"\xf0\x90\x80\x80"[:-manca].rjust(65536, b" "))
        with self.assertRaises(ValueError):
            self.scansiona.unicode(b"x" * 65537)
        self.confronta(b"\xef\xbb\xbf\x00")

    def test_talec_segnala_il_byte_nel_file_giusto(self):
        prefisso = "// città\r\n// 𐐀 ".encode()
        corretto = prefisso + b"\xe2\x82\xac\n"
        errato = prefisso + b"\xe2\x82\x7f\n"
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "prova.tale"
            privata = fonte.with_name("copia.tale")
            programma = fonte.with_suffix("")
            fonte.write_bytes(PRINCIPALE)
            privata.write_bytes(corretto + COPIA)
            compila = [RADICE / "talec", fonte, "--compila"]
            subprocess.run(compila, check=True, capture_output=True, timeout=30)
            precedente = programma.read_bytes()
            for file, contenuto, contesto in (
                (privata, errato + COPIA, "Riga 2, copia.tale: "),
                (fonte, errato + PRINCIPALE, ""),
            ):
                with self.subTest(file=file.name):
                    privata.write_bytes(corretto + COPIA)
                    file.write_bytes(contenuto)
                    esito = subprocess.run(compila, capture_output=True, text=True, timeout=30)
                    self.assertEqual(esito.returncode, 1, esito.stderr)
                    diagnosi = f"{fonte}: {contesto}UTF-8 non valido al byte {len(prefisso)}."
                    self.assertEqual(esito.stderr.strip(), diagnosi)
                    self.assertEqual(file.read_bytes(), contenuto)
                    self.assertEqual(programma.read_bytes(), precedente)

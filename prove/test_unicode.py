# SPDX-License-Identifier: Apache-2.0
"""Confronta il passo nativo con la banca dati Unicode del primo avvio."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unicodedata import decomposition, normalize
from unittest.mock import patch

from tale import comando
from tale.dimostra import ErroreProva, dimostra
from tale.modello import Errore, _lessico, leggi
from tale.moduli import leggi_modulo


RADICE = Path(__file__).resolve().parents[1]
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"
UNITA = """pubblica funzione unita\u0300(misura: Intero) restituisce Intero
    garantisce { risultato == misura }
{ misura }
"""
PRINCIPALE = """usa unita\u0300
pubblica funzione prova(citta\u0300: Intero) restituisce Intero
    garantisce { risultato == città }
{ unità(citta\u0300) }
"""


def _proietta(vista, base, gruppo, composto):
    """I confini delle grafie equivalenti coincidono nella forma decomposta."""

    # L'unità si può restringere (jamo coreani) o espandere (U+0344).
    origini = []
    estensione = base
    for carattere in gruppo:
        origini.extend([estensione] * len(normalize("NFD", carattere)))
        estensione += len(carattere.encode())
    origini.append(estensione)
    passo = 0
    for carattere in composto:
        passo += len(normalize("NFD", carattere))
        fine = max(base + 1, origini[passo])
        vista[base] = _testa(carattere)
        vista[base + 1:fine] = b"\x80" * (fine - base - 1)
        base = fine
    if base != estensione:
        raise ValueError("Vista NFC non allineata al sorgente originale.")
    return base


def vista_avvio(dati):
    """Una testa per scalare NFC. Le code conservano la lunghezza originale."""
    if dati.isascii():
        return dati
    import re

    testo = dati.decode()
    vista = bytearray(dati)
    extra = 0
    # Includi l'eventuale testa ASCII che può ricevere un accento.
    # I tratti ASCII fra due gruppi restano intatti, inclusi i cambi di riga.
    for parte in re.finditer(r"[\x00-\x7f]?[^\x00-\x7f]+", testo):
        gruppo = parte[0]
        composto = normalize("NFC", gruppo)
        posizione = parte.start() + extra
        if composto != gruppo:
            posizione = _proietta(vista, posizione, gruppo, composto)
        else:
            for carattere in gruppo:
                if not carattere.isascii():
                    vista[posizione] = _testa(carattere)
                posizione += 1
                while posizione < len(dati) and 128 <= dati[posizione] < 192:
                    vista[posizione] = 128
                    posizione += 1
        extra = posizione - parte.end()
    return bytes(vista)


def _testa(carattere):
    """Classi libere nella vista. I byte di continuazione valgono tutti 128."""
    if carattere.isascii():
        return ord(carattere)
    if carattere.isspace():
        return 193
    if carattere.isdecimal():
        return 245
    if carattere.isalnum():
        return 194
    return 192


def lettura(testo, scansiona=None):
    """Conserva anche i nomi già emessi prima della prima diagnosi."""
    parole = []
    try:
        for parola in _lessico(normalize("NFC", testo), False, scansiona, testo.encode()):
            parole.append((parola.testo, parola.riga, parola.colonna))
    except Errore as errore:
        return parole, str(errore)
    return parole, None


class ContrattoUnicode(unittest.TestCase):
    def test_il_corpo_deve_rispettare_il_blocco_e_il_confine_della_vista(self):
        testo = (RADICE / "compilatore/unicode.tale").read_text(encoding="utf-8")
        dimostra(leggi(testo))
        firma, apertura, corpo = testo.partition("\n{\n")
        for prima, dopo in (("memoria.ultima < dato.classe", "memoria.ultima <= dato.classe"),
                            ("altrimenti { indice + 1 }", "altrimenti { indice + 2 }"),
                            ("parte != 0 e non compatibile", "parte != 0 o non compatibile"),
                            ("non spazio e decimale { 245 }", "non spazio e decimale { 194 }")):
            with self.subTest(variante=dopo):
                self.assertIn(prima, corpo)
                errata = firma + apertura + corpo.replace(prima, dopo, 1)
                with self.assertRaisesRegex(ErroreProva, "Garanzia violata.*Controesempio"):
                    dimostra(leggi(errata))


@unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
class Unicode(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        strumenti = comando.strumenti()
        cls.scansiona = staticmethod(strumenti.__enter__()[0])
        cls.addClassCleanup(strumenti.__exit__, None, None, None)

    def confronta(self, testo):
        dati = testo.encode()
        composto, vista = self.scansiona.unicode(dati)
        self.assertIsInstance(composto, str)
        self.assertIsInstance(vista, bytes)
        self.assertEqual(composto, normalize("NFC", testo))
        self.assertEqual(len(vista), len(dati))
        self.assertEqual(vista, vista_avvio(dati))

    def test_il_passo_rilegge_se_stesso_e_ricostruisce_il_lotto(self):
        fonte = RADICE / "compilatore/unicode.tale"
        dati = fonte.read_bytes()
        iniziale, _ = leggi_modulo(fonte, dati)
        obblighi = dimostra(iniziale)
        immagine, piano = comando.prepara_lotto(iniziale)
        # Avvia anche il nastro dei confini delle strutture. Il suo sorgente
        # usa ancora il lettore Python di avvio. Il commento distingue questa
        # preparazione dai byte da rileggere senza normalizzazione Python.
        avvio = dati + b"\n// Avvio dei canali\n"
        self.assertEqual(leggi_modulo(fonte, avvio, self.scansiona), (iniziale, avvio))
        blocco = AssertionError("Normalizzazione del primo lettore")
        with patch("tale.modello.normalize", side_effect=blocco), patch("tale.moduli.normalize", side_effect=blocco):
            for _ in range(2):
                riletto, materiale = leggi_modulo(fonte, dati, self.scansiona)
                self.assertEqual((riletto, materiale), (iniziale, dati))
                self.assertEqual(dimostra(riletto), obblighi)
                self.assertEqual(comando.prepara_lotto(riletto), (immagine, piano))

    def test_nfc_e_vista_dei_byte_originali(self):
        for testo in (
            "", "intero +007\r\n", "città e citta\u0300", "Å A\u030a\u0301", "a\u0315\u0300",
            "e\u030b\u0301", "A\u0344", "\u0344", "\u0f43", "\U0001d15e",
            "\u1100\u1161\u11a8", "\uac00\u11a8", "\u1100\u11a8", "K ſe ※",
            "α_٣ 𐐀\u00a0😃\u2003x\n", "１２٣ ² Ⅷ", "==\u0338", "a\x00b",
            "x" * 65533 + "a\u0300", "\u0344" * 32768,
        ):
            with self.subTest(inizio=testo[:15], lunghezza=len(testo)):
                self.confronta(testo)

    def test_decomposizioni_canoniche_e_sillabe_coreane(self):
        # Ricava i casi dalla versione Unicode di Python, senza consultare
        # la tabella delle coppie del nucleo. Lo spazio separa i gruppi.
        originali = []
        for codice in range(0x110000):
            forma = decomposition(chr(codice))
            if forma and not forma.startswith("<"):
                originali.append(chr(codice))
        self.confronta(" ".join(originali))
        self.confronta(normalize("NFD", " ".join(originali)))
        # Hangul usa una regola aritmetica al posto della tabella.
        for primo in range(0xac00, 0xd7a4, 4096):
            with self.subTest(primo=primo):
                sillabe = "".join(map(chr, range(primo, min(primo + 4096, 0xd7a4))))
                self.confronta(normalize("NFD", sillabe))

    def test_ingresso_non_valido_e_ripresa(self):
        for dati in (b"\x80", b"a\xc0\x80", b"\xe2\x82", b"\xed\xa0\x80",
                     b"\xf4\x90\x80\x80", b"x" * 65537):
            with self.subTest(inizio=dati[:4], lunghezza=len(dati)):
                with self.assertRaises(ValueError):
                    self.scansiona.unicode(dati)
                self.assertEqual(self.scansiona.unicode(b"a\xcc\x80"), ("à", b"\xc2\x80\x80"))

    def test_il_nome_termina_dentro_un_gruppo_ricomposto(self):
        for testo in ("\u0f43+7", "a\u0315\u0300+7", "A\u0344+1", "e\u030b\u0301-1"):
            with self.subTest(testo=testo):
                atteso, errore = lettura(testo)
                self.assertRegex(errore, "Riga 1, colonna 2")
                self.assertEqual(lettura(testo, self.scansiona), (atteso, errore))

    def test_equivalenza_canonica_e_nomi_distinti(self):
        for dichiarazione, uso in (("citta\u0300", "città"), ("K", "K"), ("ſe", "ſe"),
                                   ("\u1100\u1161\u11a8", "각"), ("\uac00\u11a8", "각")):
            with self.subTest(nome=dichiarazione):
                testo = UNITA.replace("misura:", dichiarazione + ":").replace("misura", uso)
                programma = leggi(testo, scansiona=self.scansiona)
                self.assertEqual(programma, leggi(testo))
                self.assertEqual(programma.parametri, (uso,))
                self.assertEqual(programma.corpo.valore, uso)

    def test_usa_conserva_i_byte_originali_del_modulo(self):
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "prova.tale"
            privata = fonte.with_name("unità.tale")
            privata.write_bytes(UNITA.encode())
            dati = PRINCIPALE.encode()
            atteso = leggi_modulo(fonte, dati)
            with patch("tale.moduli.normalize", side_effect=AssertionError("Direttiva di avvio in uso")):
                programma, impronta = leggi_modulo(fonte, dati, self.scansiona)
                canonico, altra = leggi_modulo(fonte, normalize("NFC", PRINCIPALE).encode(), self.scansiona)
                with self.assertRaisesRegex(Errore, "Riga 2.*unità.*riga 1"):
                    leggi_modulo(fonte, "usa unità\n".encode() + dati, self.scansiona)
            self.assertEqual((programma, impronta), atteso)
            self.assertEqual(programma, canonico)
            self.assertNotEqual(impronta, altra)
            self.assertIn(dati, impronta)
            self.assertTrue(impronta.endswith(UNITA.encode()))

    def test_una_grafia_errata_preserva_il_programma_pubblicato(self):
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "prova.tale"
            privata = fonte.with_name("unità.tale")
            privata.write_bytes(UNITA.encode())
            comando_pubblico = [RADICE / "talec", fonte, "--compila"]
            fonte.write_bytes(PRINCIPALE.encode())
            subprocess.run(comando_pubblico, capture_output=True, check=True, timeout=30)
            programma = fonte.with_suffix("")
            precedente = programma.read_bytes()
            self.assertEqual(subprocess.check_output([programma, "-15"], timeout=5), b"-15\n")
            errata = PRINCIPALE.replace("citta\u0300)", "citta\u0301)").encode()
            fonte.write_bytes(errata)
            esito = subprocess.run(comando_pubblico, capture_output=True, text=True, timeout=30)
            self.assertEqual(esito.returncode, 1, esito.stderr)
            self.assertRegex(esito.stderr, "Riga 4, colonna 9.*«cittá»")
            self.assertEqual(fonte.read_bytes(), errata)
            self.assertEqual(privata.read_bytes(), UNITA.encode())
            self.assertEqual(programma.read_bytes(), precedente)

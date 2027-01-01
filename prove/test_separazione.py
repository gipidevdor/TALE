# SPDX-License-Identifier: Apache-2.0
"""Confronta parole, posizioni e diagnosi con il lettore del primo avvio."""

import platform
import subprocess
import sys
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from struct import pack
from unicodedata import normalize
from unittest.mock import patch

from tale import comando
from tale.canale import Canale
from tale.modello import Errore, _lessico, leggi


RADICE = Path(__file__).resolve().parents[1]
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"
MODERNO = """pubblica funzione scegli(x: Intero) restituisce Intero
    garantisce { risultato == se x >= 0 { 1 } altrimenti { -1 } }
{
    // # @ 0042 )
    se x<=-1 { -1 } altrimenti { 1 }
}// fine"""
STORICO = """; 34 // ignora il resto
La funzione identità riceve un intero x.
Richiede che x sia uguale a x.
Garantisce che il risultato sia uguale a x.
Restituisce x.
"""


def separa(testo, scansiona=None, storico=False):
    parole = []
    try:
        for parola in _lessico(normalize("NFC", testo), storico, scansiona, testo.encode()):
            parole.append((parola.testo, parola.riga, parola.colonna))
    except Errore as errore:
        return parole, str(errore)
    return parole, None


@contextmanager
def osserva_canale():
    scambi = []
    richiesta = Canale.richiesta

    def osserva(canale, dati, attesi, **opzioni):
        risposta = richiesta(canale, dati, attesi, **opzioni)
        if canale.percorso.name == "avvio":
            scambi.append((dati, opzioni.get("numero"), risposta))
        return risposta

    with patch.object(Canale, "richiesta", osserva):
        yield scambi


class RecordSegni(unittest.TestCase):
    def test_rifiuta_record_troncati_o_di_lunghezza_errata(self):
        semplice = 8192 + ord("<")
        doppio = semplice + 256
        for dati in (pack("<HH", 65535, semplice), pack("<HHHH", 65535, semplice, 0, 1),
                     pack("<HHHH", 65535, doppio, 0, 0), pack("<HHHH", 65535, doppio, 1, 2),
                     pack("<HHHH", 65535, 8448 + ord("$"), 0, 1)):
            with self.subTest(dati=dati), self.assertRaises(ValueError):
                comando._intervalli(dati, 2)


class ContrattoSeparazione(unittest.TestCase):
    def test_il_commento_non_consuma_il_ritorno_a_capo(self):
        from tale.dimostra import ErroreProva, dimostra
        from tale.moduli import leggi_modulo

        fonte = RADICE / "compilatore/avvio.tale"
        dati = fonte.read_bytes()
        for prima, dopo in (
            (b"byte != 10", b"byte != 13"),
            (b"byte == 47", b"byte == 32"),
            (b"byte == 61", b"byte >= 61"),
            (b"separa(byte, 0) == 3", b"separa(byte, 0) >= 3"),
        ):
            with self.subTest(dopo=dopo):
                errato = dati.replace(prima, dopo, 1)
                self.assertNotEqual(dati, errato)
                with self.assertRaisesRegex(ErroreProva, "Relazione del passo"):
                    dimostra(leggi_modulo(fonte, errato)[0])


@unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
class Separazione(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        strumenti = comando.strumenti()
        cls.scansiona = staticmethod(strumenti.__enter__()[0])
        cls.addClassCleanup(strumenti.__exit__, None, None, None)

    def test_operatori_adiacenti_e_suffissi(self):
        for testo in (
            "== != <= >= < > = >== <== === !==",
            "(){}:,<>+-*=.[]", "x1<=y_2 e y_2>=3 o x1!=4", "prezzo+34-56",
            "x+3se x--4+-2", "-9223372036854775808 x-9223372036854775808",
            "12_3", "12nome", "9.81", "a\t==\tb\r\n\t+003",
            "a!=!", "x/ /y", "x;", "_interno", "a\x00b", "x≠y", "x−3", "x//\ny+17",
            "nome_2!=6se", "segno==+4", "+", "-", "-/", "///\n\tvalore",
            "x/-1", "x<<=y", "x! ==y", "7<=//nessuna cifra\n+2", "x+-3==4",
            "a+_b", "a++b", "a+-", "a===b", "x-1//-2//-3\n+9", "x=+007//",
        ):
            with self.subTest(testo=testo):
                self.assertEqual(separa(testo, self.scansiona), separa(testo))

    def test_commenti_e_posizioni_nfc(self):
        for testo in ("//", "///", "a//b+2", "a// @ 77\n\nb==12//", "// 7\r\n\tvalore",
                      "citta\u0300_2 // quantità +3\n\tmetà>=-4",
                      "=\u0338", "<\u0338=", ">=\u0338", "a==\u0338b",
                      "// à\n\ncitta\u0300/2", "α\u00a0<=\u20093//𐐀\nβ_2"):
            with self.subTest(testo=testo):
                self.assertEqual(separa(testo, self.scansiona), separa(testo))
        parole, diagnosi = separa("// à\n\ncitta\u0300/2", self.scansiona)
        self.assertEqual(parole, [("città", 3, 1)])
        self.assertRegex(diagnosi, "Riga 3, colonna 6.*«/»")

    def test_grammatica_storica(self):
        self.assertEqual(leggi(STORICO, scansiona=self.scansiona), leggi(STORICO))
        for testo in (STORICO, "L'Intero e l’intero; fine", "x//segue", "x!=2", "x; -8\nPiù 9."):
            with self.subTest(testo=testo):
                self.assertEqual(separa(testo, self.scansiona, True), separa(testo, storico=True))

    def test_un_solo_scambio_senza_ricerca_regex(self):
        testo = "esito_7<=-42// salta 9\n\tprezzo!=0 e prezzo>=+11\n9223372036854775808"
        atteso = separa(testo)
        with osserva_canale() as scambi:
            with patch("tale.modello.re.compile", side_effect=AssertionError("Ricerca nel primo lettore")):
                self.assertEqual(separa(testo, self.scansiona), atteso)
        self.assertEqual([(dati, codice) for dati, codice, _ in scambi],
                         [(testo.encode(), 262144 + len(testo))])

    def test_record_dei_segni_e_dei_numeri(self):
        def segno(base, testo):
            return pack("<HHHH", 65535, 8192 + testo[0] + 256 * (len(testo) == 2),
                        base, base + len(testo) - 1)

        dati = b"<= >= == != // !\n/+3-4"
        atteso = b"".join(segno(dati.index(op), op) + pack("<HH", 0, dati.index(op)) for op in (b"<=", b">=", b"==", b"!="))
        atteso += segno(dati.rindex(b"/"), b"/") + pack("<HH", 1, 0)
        for numero in (b"+3", b"-4"):
            base = dati.index(numero)
            atteso += pack("<HHHHq", 65535, 0, base, base + 1, int(numero))
            colonna = base - dati.rindex(b"/")
            atteso += pack("<HHHH", 1, colonna, 1, colonna + 1)
        atteso += pack("<II", 2, 6)
        with osserva_canale() as scambi:
            with self.scansiona.sorgente(dati) as lettore:
                lettore.unita()
        self.assertEqual(scambi, [(dati, 262144 + len(dati), atteso)])

    def test_segno_nell_ultimo_byte_dopo_un_commento(self):
        dati = b"//" + b"!" * 65532 + b"\n>"
        with osserva_canale() as scambi:
            self.assertEqual(separa(dati.decode(), self.scansiona),
                             ([(">", 2, 1), ("", 2, 2)], None))
        record = pack("<HHHHHHII", 65535, 8192 + ord(">"), 65535, 65535, 1, 0, 2, 2)
        self.assertEqual(scambi, [(dati, 262144 + 65536, record)])

    def test_comando_con_un_solo_carattere_di_differenza(self):
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "scegli.tale"
            for finale, codice in (("// fine", 0), ("/ fine", 1)):
                fonte.write_text(MODERNO.replace("// fine", finale), encoding="utf-8")
                esito = subprocess.run([RADICE / "talec", fonte, "--compila"],
                                       capture_output=True, text=True, timeout=30)
                self.assertEqual(esito.returncode, codice, esito.stderr)
                if codice:
                    self.assertRegex(esito.stderr, "Riga 6, colonna 2.*«/»")
                else:
                    programma = fonte.with_suffix("")
                    self.assertEqual(subprocess.check_output([programma, "-1"], timeout=5), b"-1\n")

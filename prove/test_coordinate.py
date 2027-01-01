# SPDX-License-Identifier: Apache-2.0
"""Le posizioni si contano nel testo NFC anche quando la vista usa i byte originali."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from struct import pack
from unicodedata import normalize
from unittest.mock import patch

from tale import comando
from tale.canale import Canale
from tale.modello import Errore, FineInattesa, _lessico, leggi
from tale.moduli import leggi_modulo


RADICE = Path(__file__).resolve().parents[1]
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"
COPIA = """// Café 𐐀
pubblica funzione copia(citta\u0300: Intero) restituisce Intero
    garantisce { risultato == città }
{\tcitta\u0300 } // fine
"""


def posizioni(testo, scansiona=None):
    parole = _lessico(normalize("NFC", testo), False, scansiona, testo.encode())
    return [(p.testo, p.riga, p.colonna) for p in parole]


@unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
class Coordinate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        strumenti = comando.strumenti()
        cls.scansiona = staticmethod(strumenti.__enter__()[0])
        cls.addClassCleanup(strumenti.__exit__, None, None, None)

    def test_colonne_dopo_composizioni_e_caratteri_supplementari(self):
        for riga in ("+１２>=nome٢", "città\t!=𐐀+7", "citta\u0300\t!=𐐀+7", "o\u0308\u0304<=-12", "𐐀_3\t==42",
                     "\u1100\u1161\u11a8+42", "𐐀_1\u2003==\u00a0+7"):
            for separatore in ("\n", "\r\n"):
                with self.subTest(riga=riga, separatore=separatore):
                    testo = separatore.join(("// à\t𐐀", "", "\t" + riga + "// €", "fine"))
                    self.assertEqual(posizioni(testo, self.scansiona), posizioni(testo))

    def test_moderno_senza_ricalcolo_delle_posizioni_utf8(self):
        atteso = leggi(COPIA)
        with patch("tale.modello._posizioni_utf8", create=True,
                   side_effect=AssertionError("Posizioni ricalcolate dal primo lettore")):
            programma = leggi(COPIA, scansiona=self.scansiona)
        self.assertEqual(programma, atteso)
        self.assertEqual((programma.corpo.riga, programma.corpo.colonna), (4, 3))

    def test_intervalli_originali_e_colonne_normalizzate(self):
        dati = "// 𐐀\r\n\tcitta\u0300+7".encode()
        with self.scansiona.sorgente(dati) as lettore:
            unita = lettore.unita()
            self.assertIsInstance(unita, dict)
            self.assertEqual(unita, {10: (17, None), 17: (19, (False, 7))})
            self.assertEqual(lettore.coordinate(), {10: (2, 2), 17: (2, 7), 18: (2, 8), 19: (2, 9)})
            self.assertEqual(lettore(18), (7, 19))
            for inizio in (-1, len(dati), len(dati) + 1):
                with self.subTest(inizio=inizio), self.assertRaises(ValueError):
                    lettore(inizio)
        with self.assertRaises(ValueError):
            lettore.coordinate()

    def test_prima_cifra_con_segno_e_superamento(self):
        for numero, valore in ((b"+7", 7), (b"-7", -7), (b"-9223372036854775808", -(1 << 63)),
                               (b"+9223372036854775808", None), (b"-9223372036854775809", None)):
            with self.subTest(numero=numero):
                dati = b"\n\t" + numero
                with self.scansiona.sorgente(dati) as lettore:
                    self.assertEqual(lettore.unita(), {2: (len(dati), (numero[0] == 45, valore))})
                    self.assertEqual(lettore.coordinate(), {2: (2, 2), 3: (2, 3), len(dati): (2, len(dati))})
                    if valore is None:
                        with self.assertRaises(OverflowError) as errore:
                            lettore(2)
                        self.assertEqual(errore.exception.fine, len(dati))
                    else:
                        self.assertEqual(lettore(2), (valore, len(dati)))
        with self.scansiona.sorgente(b"- 7") as lettore:
            self.assertEqual(lettore.coordinate(), {0: (1, 1), 2: (1, 3), 3: (1, 4)})

    def test_il_meno_binario_indica_la_prima_cifra_nel_testo_nfc(self):
        fonte = """pubblica funzione limite(citta\u0300: Intero) restituisce Intero
    richiede { città == 0 }
    garantisce { risultato <= città }
{\tcitta\u0300-9223372036854775807 }"""
        atteso = leggi(fonte)
        programma = leggi(fonte, scansiona=self.scansiona)
        self.assertEqual(programma, atteso)
        cifra = programma.corpo.argomenti[1]
        self.assertEqual((cifra.riga, cifra.colonna), (4, 9))
        fuori = fonte.replace("5807", "5808")
        for lettore in (None, self.scansiona):
            with self.assertRaisesRegex(Errore, "Riga 4, colonna 9.*64 bit"):
                leggi(fuori, scansiona=lettore)

    def test_lettura_puntuale_dopo_un_cambio_di_documento(self):
        with self.scansiona.sorgente(b"\n\tvalore12") as prima:
            self.assertEqual(prima.coordinate(), {2: (2, 2), 10: (2, 10)})
            with self.scansiona.sorgente(b"99") as seconda:
                self.assertEqual(seconda.coordinate(), {0: (1, 1), 2: (1, 3)})
                self.assertEqual(prima(8), (12, 10))
                self.assertEqual(seconda(1), (9, 2))
                self.assertEqual(prima.identificatore(3), (3, 10))
            self.assertEqual(prima.coordinate(), {2: (2, 2), 10: (2, 10)})

    def test_protocollo_con_65536_byte(self):
        scambi = []
        richiesta = Canale.richiesta

        def osserva(canale, dati, attesi, **opzioni):
            risposta = richiesta(canale, dati, attesi, **opzioni)
            if canale.percorso.name == "avvio":
                scambi.append((opzioni.get("numero"), risposta))
            return risposta

        # Una vista breve esclude il riuso dell'ultima vista da 65536 byte.
        with self.scansiona.sorgente(b"spazio") as lettore:
            lettore.unita()
        for dati, corpo in (
            (b"\n" * 65536, pack("<II", 65537, 1)),
            (b" " * 65535 + b"x", pack("<HHHHII", 65535, 65535, 0, 65535, 1, 65537)),
            (b"\n" * 65535 + b"x", pack("<HHHHII", 65535, 65535, 65535, 0, 65536, 2)),
            (b" " * 65534 + b"+7",
             pack("<HHHHqHHHHII", 65535, 0, 65534, 65535, 7, 0, 65534, 0, 65535, 1, 65537)),
            (b" " * 65516 + b"-9223372036854775809",
             pack("<HHHHHHHHII", 65535, 1, 65516, 65535, 0, 65516, 0, 65517, 1, 65537)),
            (b"0 " * 32768, b"".join(pack("<HHHHqHH", 65535, 0, i, i, 0, 0, i)
                                      for i in range(0, 65536, 2)) + pack("<II", 1, 65537)),
            (b"-1" * 32768, b"".join(pack("<HHHHqHHHH", 65535, 0, i, i + 1, -1, 0, i, 0, i + 1)
                                     for i in range(0, 65536, 2)) + pack("<II", 1, 65537)),
        ):
            with self.subTest(inizio=dati[:4], fine=dati[-4:]):
                with patch.object(Canale, "richiesta", osserva):
                    with self.scansiona.sorgente(dati) as lettore:
                        unita = lettore.unita()
                        cifre = {i + 1 for i, (_, forma) in unita.items()
                                 if isinstance(forma, tuple) and dati[i] in b"+-"}
                        self.assertEqual(set(lettore.coordinate()), set(unita) | cifre | {len(dati)})
                self.assertEqual([codice for codice, _ in scambi], [262144 + len(dati)])
                self.assertEqual(len(scambi[0][1]), len(corpo))
                self.assertEqual(scambi[0][1], corpo)
                scambi.clear()
        with self.assertRaises(ValueError), self.scansiona.sorgente(b" " * 65537):
            pass

    def test_fine_dopo_spazi_commenti_e_righe_vuote(self):
        for testo, fine in (("", (1, 1)), ("\t", (1, 2)), ("x\r\n\t// a\r\n\t", (3, 2)),
                            ("//𐐀", (1, 4)), ("citta\u0300\n", (2, 1)), ("x\n\n", (3, 1)),
                            (" " * 65535 + "x", (1, 65537)), ("\n" * 65536, (65537, 1))):
            with self.subTest(inizio=testo[:10], lunghezza=len(testo)):
                native = posizioni(testo, self.scansiona)
                self.assertEqual(native, posizioni(testo))
                self.assertEqual(native[-1], ("", *fine))

    def test_diagnosi_e_corpo_incompleto(self):
        for testo in ("// à\r\n\tcitta\u0300+𐐀@", "a\u0301\u0300", "==\u0338 6", "𐐀+1\n\t🙂"):
            with self.subTest(testo=testo):
                with self.assertRaises(Errore) as avvio:
                    posizioni(testo)
                with self.assertRaises(Errore) as nativo:
                    posizioni(testo, self.scansiona)
                self.assertEqual(str(nativo.exception), str(avvio.exception))
        incompleto = COPIA.partition("} // fine")[0]
        for coda in ("", "// manca la graffa", "\r\n", "\n\n"):
            with self.subTest(coda=coda):
                with self.assertRaises(FineInattesa) as avvio:
                    leggi(incompleto + coda)
                with self.assertRaises(FineInattesa) as nativo:
                    leggi(incompleto + coda, scansiona=self.scansiona)
                self.assertEqual(str(nativo.exception), str(avvio.exception))

    def test_usa_conserva_le_coordinate_dei_due_file(self):
        principale = """// prima
\tusa unita\u0300 // città
// dopo

pubblica funzione prova(quantita\u0300: Intero) restituisce Intero
    garantisce { risultato == quantità }
{\tunità(quantita\u0300) }
""".replace("\n", "\r\n").encode()
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "prova.tale"
            privata = COPIA.replace("copia", "unità").replace("\n", "\r\n")
            fonte.with_name("unità.tale").write_bytes(privata.encode())
            atteso = leggi_modulo(fonte, principale)
            esito = leggi_modulo(fonte, principale, scansiona=self.scansiona)
            self.assertEqual(esito, atteso)
            chiamata = esito[0].corpo
            self.assertEqual((chiamata.riga, chiamata.colonna), (7, 3))
            self.assertEqual(chiamata.argomenti[0].colonna, 9)
            errore = principale.replace("unità(".encode(), b"ignota(")
            for lettore in (None, self.scansiona):
                with self.assertRaisesRegex(Errore, "Riga 7, colonna 3.*ignota"):
                    leggi_modulo(fonte, errore, scansiona=lettore)

    def test_comando_con_un_solo_carattere_di_differenza(self):
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "copia.tale"
            for finale, codice in (("// fine", 0), ("/ fine", 1)):
                testo = COPIA.replace("// fine", finale).replace("\n", "\r\n")
                fonte.write_bytes(testo.encode())
                esito = subprocess.run([RADICE / "talec", fonte, "--compila"],
                                       capture_output=True, text=True, timeout=30)
                self.assertEqual(esito.returncode, codice, esito.stderr)
                if codice:
                    self.assertRegex(esito.stderr, "Riga 4, colonna 11.*«/»")
                else:
                    programma = fonte.with_suffix("")
                    self.assertEqual(subprocess.check_output([programma, "-15"], timeout=5), b"-15\n")

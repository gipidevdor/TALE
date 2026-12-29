# SPDX-License-Identifier: Apache-2.0
"""Chiamate annidate, collegamento dei registri e ritorno al chiamante."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from struct import iter_unpack
from unittest.mock import patch

from tale import nativo
from tale.modello import leggi


FONTE = """
funzione maggiore(x: Intero, y: Intero) restituisce Intero
    garantisce { risultato >= x e risultato >= y }
    garantisce { risultato == x o risultato == y }
{ se x > y { x } altrimenti { y } }

funzione identita(n: Intero) restituisce Intero
    garantisce { risultato == n }
{ n }

pubblica funzione distanza(a: Intero, b: Intero) restituisce Intero
    richiede { a >= -100 e a <= 100 e b >= -100 e b <= 100 }
    garantisce { risultato >= 0 }
{
    maggiore(identita(a), identita(b)) - b
}
"""


PRODOTTO = """
pubblica funzione prodotto(x: Intero, y: Intero) restituisce Intero
    garantisce { risultato == x * y }
{ x * y }
"""


class ProdottoDiretto(unittest.TestCase):
    def test_quattro_istruzioni_senza_pila(self):
        for fattori in ("x * x", "x * y", "y * x", "y * y"):
            with self.subTest(fattori=fattori):
                programma = leggi(PRODOTTO.replace("x * y", fattori))
                _, corpo, piano = nativo._prepara(programma)
                self.assertEqual(len(corpo), 16)
                self.assertIn("accessi alla pila 0.", piano)

    def test_rifiuta_fattori_e_controlli_alterati(self):
        programma = leggi(PRODOTTO)
        compone = nativo._macho
        _, corpo, _ = nativo._prepara(programma)
        # Cambia separatamente ciascun registro sorgente, lo spostamento
        # del segno e la condizione del salto verso il gestore del limite.
        for posizione in (0, 2, 4, 6, 9, 12):
            def altera(testo):
                dati = bytearray(compone(testo))
                dati[nativo._PAGINA + testo.index(corpo) + posizione] ^= 1
                return bytes(dati)

            with self.subTest(posizione=posizione), patch.object(nativo, "_macho", altera):
                with self.assertRaisesRegex(ValueError, "incoerente"):
                    nativo.immagine(programma)

    @unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64", "macOS arm64")
    def test_limiti_del_prodotto_con_segno(self):
        # Esercita direttamente il controllo difensivo della macchina.
        # Il comando pubblico rifiuta già in prova il prodotto senza limiti.
        with tempfile.TemporaryDirectory() as cartella:
            programma = Path(cartella) / "prodotto"
            programma.write_bytes(nativo.immagine(leggi(PRODOTTO)))
            programma.chmod(0o755)
            subprocess.run(["codesign", "-s", "-", programma], check=True)
            for x, y in ((-2**63, 1), (-2**63, -1), (2**63 - 1, 1), (2**63 - 1, 2),
                         (-3037000499, 3037000499), (-3037000500, 3037000500), (0, -2**63)):
                with self.subTest(x=x, y=y):
                    esito = subprocess.run([programma, str(x), str(y)], capture_output=True,
                                           text=True, timeout=5)
                    if -2**63 <= x * y < 2**63:
                        self.assertEqual((esito.returncode, esito.stdout), (0, f"{x * y}\n"))
                    else:
                        self.assertEqual((esito.returncode, esito.stdout), (65, ""))
                        self.assertIn("limiti", esito.stderr)


class ChiamateNative(unittest.TestCase):
    def test_argomenti_nei_registri_e_pila_massima(self):
        semplice = FONTE.replace("maggiore(identita(a), identita(b)) - b", "maggiore(b, a)")
        programma = leggi(semplice)
        _, corpo, piano = nativo._prepara(programma)
        parole = [p for p, in iter_unpack("<I", corpo)]
        self.assertEqual(len(parole), 3)
        self.assertEqual(parole[:2], [0xAA1503E0, 0xAA1303E1])
        self.assertEqual(parole[2] >> 26, 0b100101)
        self.assertIn("; Pila massima: 32 byte\n", piano)
        # La seconda identità si esegue con il primo dato ancora salvato.
        # La cornice della chiamata successiva riusa lo spazio liberato.
        self.assertIn("; Pila massima: 48 byte\n", nativo._prepara(leggi(FONTE))[2])
        annidata = FONTE.replace("{ n }", "{ maggiore(n, n) }")
        self.assertIn("; Pila massima: 80 byte\n", nativo._prepara(leggi(annidata))[2])

        compone = nativo._macho
        with patch.object(nativo, "_macho", lambda testo: compone(
                testo.replace(bytes.fromhex("e10313aa"), bytes.fromhex("e10315aa"), 1))):
            with self.assertRaisesRegex(ValueError, "incoerente"):
                nativo.immagine(programma)

    def test_piano_e_codifica_della_scelta(self):
        richieste = []

        def seleziona(vero, falso):
            richieste.append((vero, falso))
            return 0x9A95C260

        programma = leggi(FONTE)
        dati, corpo, piano = nativo._prepara(programma, seleziona=seleziona)
        self.assertEqual(richieste, [(19, 21)])
        self.assertEqual(dati, nativo.immagine(programma))
        chiamate = [p for p, in iter_unpack("<I", corpo) if p >> 26 == 0b100101]
        self.assertEqual(len(chiamate), 3)
        for nome in ("maggiore", "identita", "distanza"):
            self.assertIn(f"; Funzione {nome}\n", piano)
        with self.assertRaisesRegex(ValueError, "incoerente"):
            nativo.immagine(programma, seleziona=lambda vero, falso: 0x9A95C260 ^ 32)

    def test_alterazioni_della_chiamata(self):
        programma = leggi(FONTE)
        originale = nativo._macho
        # Un BL spostato di una parola salterebbe il salvataggio della cornice.
        alterazioni = (
            0xA9BF7BFD, 0x910003FD, 0xA9BF57F3, 0xAA0003F3, 0xAA0103F5,
            0xA8C157F3, 0xA8C17BFD, 0xD65F03C0, 0xAA0003E1, 0xF84107E0,
        )
        for bersaglio in (*alterazioni, None):
            def altera(testo):
                dati = bytearray(originale(testo))
                for i, (parola,) in enumerate(iter_unpack("<I", testo)):
                    cerca = parola >> 26 == 0b100101 if bersaglio is None else parola == bersaglio
                    if cerca:
                        dati[nativo._PAGINA + i * 4] ^= 1
                        return bytes(dati)
                self.fail("Istruzione da alterare assente.")

            with self.subTest(bersaglio=bersaglio), patch.object(nativo, "_macho", altera):
                with self.assertRaisesRegex(ValueError, "incoerente"):
                    nativo.immagine(programma)

    @unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64", "macOS arm64")
    def test_ritorno_e_ripristino_dei_parametri(self):
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "distanza.tale"
            fonte.write_text(FONTE, encoding="utf-8")
            programma = fonte.with_suffix("")
            subprocess.run(["./talec", fonte, "-o", programma], check=True, capture_output=True)
            for a, b in ((99, -10), (-50, 20), (3, 3)):
                esito = subprocess.run([programma, str(a), str(b)], check=True,
                                       capture_output=True, text=True, timeout=5)
                self.assertEqual(esito.stdout, f"{max(a, b) - b}\n")

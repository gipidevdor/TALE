# SPDX-License-Identifier: Apache-2.0
"""Funzioni con due parametri, dal contratto all'esecuzione."""

import operator
import platform
import struct
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tale import nativo
from tale.modello import leggi


RADICE = Path(__file__).resolve().parents[1]
MASSIMO = (RADICE / "esempi/massimo.tale").read_text(encoding="utf-8")
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"


class Sintassi(unittest.TestCase):
    def setUp(self):
        cartella = tempfile.TemporaryDirectory()
        self.addCleanup(cartella.cleanup)
        self.base = Path(cartella.name)
        self.fonte = self.base / "scelta.tale"
        self.programma = self.base / "scelta"

    def compila(self, testo, *opzioni, codice=0):
        self.fonte.write_text(testo, encoding="utf-8")
        esito = subprocess.run(
            [RADICE / "talec", self.fonte, *opzioni], cwd=self.base,
            capture_output=True, encoding="utf-8", timeout=30,
        )
        self.assertEqual(esito.returncode, codice, esito.stderr)
        if codice:
            self.assertEqual(esito.stdout, "")
            self.assertIn(str(self.fonte), esito.stderr)
            self.assertNotIn("Traceback", esito.stderr)
        else:
            self.assertEqual(esito.stderr, "")
        return esito

    def test_massimo(self):
        self.assertIn("massimo", self.compila(MASSIMO, "--verifica").stdout)
        formule = self.base / "massimo.smt2"
        self.compila(MASSIMO, "--obblighi", formule)
        prova = subprocess.run(["z3", "-smt2", formule], check=True,
                               capture_output=True, text=True, timeout=15)
        self.assertEqual(prova.stdout.splitlines(), ["unsat"] * 6)

    def test_controesempio(self):
        errato = MASSIMO.replace("primo > secondo", "primo < secondo")
        errore = self.compila(errato, "--verifica", codice=1).stderr
        self.assertIn("Garanzia violata alla riga 2", errore)
        coppia = re.search(r"Controesempio: primo = (-?\d+), secondo = (-?\d+)\.", errore)
        self.assertIsNotNone(coppia, errore)
        primo, secondo = map(int, coppia.groups())
        self.assertLess(min(primo, secondo), primo)

    def test_la_terza_garanzia_esclude_un_valore_estraneo(self):
        firma, calcolo = MASSIMO.split("\n{\n", 1)
        alterato = (firma + "\n{\n    se primo == 3 e secondo == 7 { 8 } altrimenti {\n"
                    + calcolo + "}\n")
        errore = self.compila(alterato, "--verifica", codice=1).stderr
        self.assertIn("Garanzia violata alla riga 4. Controesempio: primo = 3, secondo = 7.", errore)

    def test_forma_precedente_isolata(self):
        storico = """La funzione identità riceve un intero x.
Richiede che x sia uguale a x.
Garantisce che il risultato sia uguale a x.
Restituisce x.
"""
        self.compila(storico, "--verifica")
        self.compila(storico.replace("x sia uguale a x", "x == x"), "--verifica", codice=1)
        self.compila(MASSIMO.replace("primo > secondo", "primo è maggiore di secondo"),
                     "--verifica", codice=1)

    def test_firma_italiana(self):
        for sostituto in ("->", "ritorna", ""):
            with self.subTest(sostituto=sostituto):
                r = self.compila(MASSIMO.replace("restituisce", sostituto), "--verifica", codice=1)
                self.assertIn("«restituisce»", r.stderr)

    def test_due_requisiti_in_ordine_e_argomenti_asimmetrici(self):
        testo = """pubblica funzione scarto(prima: Intero, dopo: Intero) restituisce Intero
    richiede { prima >= 0 e dopo >= 0 }
    richiede { dopo >= prima }
    garantisce { risultato >= 0 }
    garantisce { prima + risultato == dopo }
{
    dopo - prima
}
"""
        self.compila(testo, "--verifica")
        if NATIVO:
            self.compila(testo, "-o", self.programma)
            self.esegui(5, 12, atteso=7)
            self.esegui(0, 2**63 - 1, atteso=2**63 - 1)
            for dati in ((12, 5), (-1, 2)):
                with self.subTest(dati=dati):
                    r = subprocess.run([self.programma, *map(str, dati)], capture_output=True,
                                       text=True, timeout=5)
                    self.assertEqual((r.returncode, r.stdout), (65, ""))
                    self.assertIn("precondizione", r.stderr)
        senza_ordine = testo.replace("    richiede { dopo >= prima }\n", "")
        self.assertIn("Garanzia violata", self.compila(senza_ordine, "--verifica", codice=1).stderr)

    def test_guardia_sul_secondo_ingresso(self):
        # Al minimo, la sottrazione dopo il primo controllo non viene eseguita.
        testo = """pubblica funzione estrai(cifra: Intero, limite: Intero) restituisce Intero
    richiede { limite > -9223372036854775808 }
    richiede { cifra == limite - 1 }
    garantisce { risultato == cifra }
{
    limite - 1
}
"""
        self.compila(testo, "--verifica")
        invertito = testo.replace("    richiede { limite > -9223372036854775808 }\n", "")
        errore = self.compila(invertito, "--verifica", codice=1).stderr
        self.assertIn("precondizione", errore)
        self.assertIn("limite = -9223372036854775808", errore)

    def test_dominio_vuoto(self):
        testo = MASSIMO.replace("    garantisce", "    richiede { primo < secondo }\n"
                                "    richiede { secondo <= primo }\n    garantisce", 1)
        self.assertIn("Nessun valore", self.compila(testo, "--verifica", codice=1).stderr)

    def test_errori_localizzati(self):
        for prima, dopo, diagnosi in [
            ("secondo: Intero", "primo: Intero", "già dichiarato"),
            ("secondo: Intero", "secondo: Intero, terzo: Intero", "al massimo due"),
            ("primo: Intero", "primo Intero", "«:»"),
            ("primo: Intero", "primo: Numero", "«Intero»"),
            ("primo > secondo", "primo > terzo", "«terzo»"),
            ("primo > secondo", "primo", "serve una condizione"),
            ("risultato >= secondo", "secondo", "deve esprimere una condizione"),
            ("altrimenti {", "altrimenti", "«{»"),
            ("se primo", "se risultato", "solo in"),
            ("primo\n    }", "primo == secondo\n    }", "stesso tipo"),
        ]:
            with self.subTest(dopo=dopo):
                errore = self.compila(MASSIMO.replace(prima, dopo), "--verifica", codice=1).stderr
                self.assertRegex(errore, r"Riga \d+, colonna \d+")
                self.assertIn(diagnosi, errore)

    def verifica_alterazione(self, testo, originale, errata):
        programma = leggi(testo)
        immagine = nativo.immagine(programma)
        posizione = immagine.index(originale.to_bytes(4, "little"), nativo._PAGINA)
        self.assertEqual(posizione % 4, 0)
        alterata = bytearray(immagine)
        alterata[posizione:posizione + 4] = errata.to_bytes(4, "little")
        with patch.object(nativo, "_macho", return_value=bytes(alterata)):
            with self.assertRaisesRegex(ValueError, "incoerente"):
                nativo.immagine(programma)

    def test_registri_distinti(self):
        _, corpo, _ = nativo._prepara(leggi(MASSIMO))
        # CMP x19, x21 e CSEL x0, x19, x21, GT.
        self.assertEqual(struct.unpack("<II", corpo), (0xEB15027F, 0x9A95C260))
        for originale, errata in [
            (0xAA0A03F5, 0xAA0A03F3),  # secondo ingresso scritto nel primo
            (0xEB15027F, 0xEB13027F),  # confronto del primo con se stesso
            (0x9A95C260, 0x9A93C260),  # secondo sostituito dal primo
            (0x9A95C260, 0x9A95C240),  # lettura di x18
            (0x9A95C260, 0x14000001),  # salto al posto della scelta
            (0x9A95C260, 0x9A95D260),  # LE anziché GT
        ]:
            with self.subTest(originale=hex(originale), errata=hex(errata)):
                self.verifica_alterazione(MASSIMO, originale, errata)

    def test_relazioni(self):
        minimo = -(2**63)
        massimo = 2**63 - 1
        for simbolo, confronto, codice in [
            ("==", operator.eq, 0), ("!=", operator.ne, 1),
            (">=", operator.ge, 10), ("<", operator.lt, 11),
            (">", operator.gt, 12), ("<=", operator.le, 13),
        ]:
            for vero, falso in [("primo", "secondo"), ("secondo", "primo")]:
                with self.subTest(simbolo=simbolo, vero=vero):
                    testo = f"""pubblica funzione scegli(primo: Intero, secondo: Intero) restituisce Intero
    garantisce {{ risultato == primo o risultato == secondo }}
{{
    se primo {simbolo} secondo {{ {vero} }} altrimenti {{ {falso} }}
}}
"""
                    _, corpo, _ = nativo._prepara(leggi(testo))
                    cmp, scelta = struct.unpack("<II", corpo)
                    self.assertEqual(cmp, 0xEB15027F)
                    base = 0x9A950260 if vero == "primo" else 0x9A9302A0
                    self.assertEqual(scelta, base | (codice << 12))
                    if NATIVO:
                        self.compila(testo, "-o", self.programma)
                        for a, b in [(minimo, massimo), (massimo, minimo), (-4, -7), (-1, -1)]:
                            scegli_primo = confronto(a, b) == (vero == "primo")
                            self.esegui(a, b, atteso=a if scegli_primo else b)

    def test_salto_protegge_la_somma(self):
        # Con secondo al massimo la somma traboccherebbe se anticipata.
        testo = """pubblica funzione limita(primo: Intero, secondo: Intero) restituisce Intero
    garantisce { risultato <= primo }
{
    se primo > secondo { secondo + 1 } altrimenti { primo }
}
"""
        _, corpo, _ = nativo._prepara(leggi(testo))
        parole = [parola for parola, in struct.iter_unpack("<I", corpo)]
        self.assertEqual(parole[:3], [0xEB15027F, 0x9A9FD7E0, 0xF100001F])
        self.assertEqual(parole[3] & 0xFF00001F, 0x54000000)  # B.EQ
        self.assertEqual(parole[-2], 0x14000002)
        self.assertEqual(parole[-1], 0xAA1303E0)
        self.verifica_alterazione(testo, 0x9A9FD7E0, 0x9A9FC7E0)
        if NATIVO:
            self.compila(testo, "-o", self.programma)
            self.esegui(-1, 2**63 - 1, atteso=-1)
            self.esegui(-3, -8, atteso=-7)

    def esegui(self, *argomenti, ingresso="", atteso=None):
        esito = subprocess.run([self.programma, *map(str, argomenti)], input=ingresso,
                               capture_output=True, encoding="utf-8", timeout=5)
        if atteso is None:
            self.assertEqual(esito.returncode, 65)
            self.assertEqual(esito.stdout, "")
            self.assertIn("due numeri interi", esito.stderr)
        else:
            self.assertEqual(esito.returncode, 0, esito.stderr)
            self.assertEqual(esito.stdout, f"{atteso}\n")
            self.assertEqual(esito.stderr, "")

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_ingressi(self):
        self.compila(MASSIMO, "-o", self.programma)
        minimo = -(2**63)
        for primo, secondo in [(minimo, minimo + 1), (-2, -19), (0, 0), (2**63 - 1, minimo)]:
            with self.subTest(primo=primo, secondo=secondo):
                self.esegui(primo, secondo, atteso=max(primo, secondo))
        self.esegui(ingresso="-3 12\n", atteso=12)
        self.esegui(ingresso="21\n-6\n", atteso=21)
        for dati in ["", "8\n", "1 x\n", "3 4 5\n", f"{minimo - 1} 0\n"]:
            with self.subTest(dati=dati):
                self.esegui(ingresso=dati)
        self.esegui(4)
        self.esegui(1, 2, 3)
        self.esegui(1, 2**63)
        self.esegui("3 4", 5)

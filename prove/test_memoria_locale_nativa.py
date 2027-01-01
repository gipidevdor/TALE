# SPDX-License-Identifier: Apache-2.0
"""Dall'ultimo uso delle viste al contratto e all'immagine ARM64 firmata."""

import platform
import subprocess
import sys
import tempfile
import unittest
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch

from tale import comando, memoria_locale
from tale.dimostra import ErroreProva
from tale.riscontro import testo_immagine


RADICE = Path(__file__).resolve().parents[1]
PRESTITO = RADICE / "esempi/prestito.tale"
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"

ABBINA = """
pubblica funzione abbina(n: Intero) restituisce Intero
    richiede { 0 <= n e n <= 255 }
    garantisce { risultato == 2 * n }
{
    sia dati = spazio(8)
    scrivi dati[3] = n
    sia prima = osserva dati[0, 4]
    sia copia = prima[3]
    sia seconda = modifica dati[3, 8]
    scrivi seconda[0] = copia
    sia ultimo = seconda[0]
    se n == 0 {
        scrivi dati[3] = ultimo + 1
        dati[3] - 1
    } altrimenti {
        scrivi dati[3] = ultimo
        dati[3] + copia
    }
}
"""

RITAGLIA = """
pubblica funzione ritaglia(n: Intero) restituisce Intero
    richiede { 0 <= n e n <= 255 }
    garantisce { risultato == n }
{
    sia dati = spazio(8)
    scrivi dati[0] = n + 1
    n
}
"""


class MemoriaLocaleNativa(unittest.TestCase):
    def setUp(self):
        cartella = tempfile.TemporaryDirectory()
        self.addCleanup(cartella.cleanup)
        self.base = Path(cartella.name)
        self.fonte = self.base / "prestito.tale"
        self.immagine = self.base / "prestito"
        self.esempio = PRESTITO.read_text(encoding="utf-8")
        self.fonte.write_text(self.esempio, encoding="utf-8")

    def talec(self, *argomenti, dati="", codice=0):
        esito = subprocess.run([RADICE / "talec", self.fonte, *argomenti], input=dati, cwd=self.base,
                               capture_output=True, text=True, timeout=30)
        self.assertEqual(esito.returncode, codice, esito.stderr)
        if codice:
            self.assertEqual(esito.stdout, "")
            self.assertIn(str(self.fonte), esito.stderr)
            self.assertNotIn("Traceback", esito.stderr)
        return esito

    def test_il_negativo_per_tutti_i_toni_e_il_rifiuto_della_riga_errata(self):
        dati = "".join(f"{n}\n" for n in range(256))
        atteso = "".join(f"{255 - n}\n" for n in range(256))
        modi = ("--interpreta", "--compila") if NATIVO else ("--interpreta",)
        for modo in modi:
            with self.subTest(modo=modo):
                lotto = self.talec(modo, "--lotto", "-", dati=dati)
                self.assertEqual(lotto.stdout, atteso)
                errore = self.talec(modo, "--lotto", "-", dati="0\n256\n", codice=1)
                self.assertRegex(errore.stderr, r"\bprecondizion[ei]\b")
                if modo == "--interpreta":
                    self.assertIn("riga 2", errore.stderr)

    def test_due_viste_sullo_stesso_byte_scadono_prima_di_entrambi_i_rami(self):
        # La stessa posizione ha indice 0 nella seconda vista e 3 nel blocco.
        intera = (ABBINA.replace("osserva dati[0, 4]", "osserva dati")
                  .replace("modifica dati[3, 8]", "modifica dati")
                  .replace("seconda[0]", "seconda[3]"))
        modi = ("--interpreta", "--compila") if NATIVO else ("--interpreta",)
        for vista, testo in (("intervallo", ABBINA), ("intera", intera)):
            self.fonte.write_text(testo, encoding="utf-8")
            for modo in modi:
                with self.subTest(vista=vista, modo=modo):
                    esito = self.talec(modo, "--lotto", "-", dati="0\n1\n255\n")
                    self.assertEqual(esito.stdout, "0\n2\n510\n")

    def test_anche_una_scrittura_senza_lettori_richiede_la_prova_del_byte(self):
        self.fonte.write_text(RITAGLIA, encoding="utf-8")
        errore = self.talec("--verifica", codice=1)
        self.assertIn("n = 255", errore.stderr)
        self.fonte.write_text(RITAGLIA.replace("n <= 255", "n <= 254"), encoding="utf-8")
        self.talec("--verifica")

    def test_il_piano_pubblica_entrambi_i_percorsi_verificabili_con_z3(self):
        destinazione = self.base / "prestito.smt2"
        self.talec("--obblighi", destinazione)
        obblighi = destinazione.read_text(encoding="utf-8").split("\n", 1)[1]
        # Entrambi i percorsi leggono il tono e poi la parola di uscita.
        # Solo il ramo nero riscrive il byte prima di osservarlo dal blocco.
        self.assertEqual(obblighi.count("; Lettura diversa dall’ultima scrittura"), 4)
        percorsi = obblighi.split("; Memoria locale TALE")[1:]
        self.assertEqual(len(percorsi), 2)
        self.assertEqual(sorted(p.count(". scrivi\n") for p in percorsi), [2, 3])
        for percorso in percorsi:
            self.assertEqual(percorso.count(". scade\n"), 2)
            self.assertEqual(percorso.count(". rilascia\n"), 1)
        piano = self.talec("--piano").stdout
        self.assertIn(obblighi, piano)
        self.assertIn("nessuna riserva fisica", piano)
        for nome, testo in (("obblighi", obblighi), ("piano", piano)):
            with self.subTest(nome=nome):
                prova = subprocess.run(["z3", "-in", "-smt2"], input=testo, capture_output=True,
                                       text=True, timeout=15)
                self.assertEqual(prova.returncode, 0, prova.stderr)
                controlli = testo.count("(check-sat)")
                self.assertGreaterEqual(controlli, 16)
                self.assertEqual(prova.stdout.splitlines(), ["unsat"] * controlli)

    @unittest.skipUnless(NATIVO, "macOS arm64")
    def test_il_controesempio_sul_secondo_percorso_impedisce_la_firma(self):
        self.immagine.write_bytes(b"precedente")
        with patch.object(sys, "argv", ["talec", str(self.fonte), "-o", str(self.immagine)]):
            opzioni = comando.opzioni()
        with patch.object(comando, "strumenti", return_value=nullcontext((None, None))), \
                patch.object(memoria_locale, "_risolvi", side_effect=("unsat", "sat")), \
                patch.object(comando, "pubblica") as pubblica:
            with self.assertRaises(ErroreProva):
                comando.compila(opzioni)
            pubblica.assert_not_called()
        self.assertEqual(self.immagine.read_bytes(), b"precedente")

    @unittest.skipUnless(NATIVO, "macOS arm64")
    def test_i_rifiuti_preservano_la_firma_e_il_calcolo_precedenti(self):
        self.talec("-o", self.immagine)
        precedente = self.immagine.read_bytes()
        casi = (
            ("byte inutilizzato", RITAGLIA, "n = 255"),
            ("dominio vuoto", self.esempio.replace("0 <= tono", "256 <= tono"), "Nessun valore"),
            ("garanzia falsa", self.esempio.replace("risultato == 255", "risultato == 254"), "Garanzia violata"),
            ("sola lettura", self.esempio.replace("uscita = modifica", "uscita = osserva"), "lettura"),
            ("oltre il blocco", self.esempio.replace("scrivi blocco[4]", "scrivi blocco[8]"), "indice 8"),
            ("dopo lo spostamento", self.esempio.replace("osserva blocco", "osserva dati"), "spostat"),
            ("vista ancora viva", ABBINA.replace("dati[3] + copia", "dati[3] + prima[3]"), "prima"),
        )
        for caso, testo, diagnosi in casi:
            with self.subTest(caso=caso):
                self.fonte.write_text(testo, encoding="utf-8")
                errore = self.talec("-o", self.immagine, codice=1)
                self.assertIn(diagnosi, errore.stderr)
                self.assertEqual(self.immagine.read_bytes(), precedente)
                self.assertFalse(list(self.base.glob(".talec-*")))
        subprocess.run(["/usr/bin/codesign", "--verify", "--strict", self.immagine], check=True, timeout=10)
        for tono in (0, 1, 128, 255):
            with self.subTest(tono=tono):
                valore = subprocess.check_output([self.immagine, str(tono)], text=True, timeout=10)
                self.assertEqual(valore, f"{255 - tono}\n")
        errore = subprocess.run([self.immagine], input="-1\n", text=True, capture_output=True, timeout=10)
        self.assertEqual((errore.returncode, errore.stdout), (65, ""))
        self.assertIn("precondizione", errore.stderr)

    @unittest.skipUnless(NATIVO, "macOS arm64")
    def test_l_immagine_e_il_costo_cpu_coincidono_con_il_calcolo_diretto(self):
        diretto = self.esempio.split("    sia dati =", 1)[0]
        diretto += "    se tono == 0 { 255 } altrimenti { 255 - tono }\n}\n"
        immagini = []
        misure = []
        for testo in (self.esempio, diretto):
            self.fonte.write_text(testo, encoding="utf-8")
            self.talec("-o", self.immagine)
            dati = self.immagine.read_bytes()
            immagini.append((len(dati), testo_immagine(dati, firmata=True)))
            piano = self.talec("--piano").stdout
            misure.append([riga for riga in piano.splitlines()
                           if riga.startswith(("; Pila massima", "; Corpo ", "; CPU arm64 "))])
        self.assertEqual(immagini[0], immagini[1])
        self.assertEqual(len(misure[0]), 3)
        self.assertEqual(misure[0], misure[1])

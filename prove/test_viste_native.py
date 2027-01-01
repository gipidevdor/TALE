# SPDX-License-Identifier: Apache-2.0
"""Le coordinate restano relative alla vista fino all'ultimo uso attraverso una chiamata."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tale.riscontro import testo_immagine


RADICE = Path(__file__).resolve().parents[1]
VISTE = RADICE / "esempi/viste.tale"
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"


class VisteNative(unittest.TestCase):
    def setUp(self):
        area = tempfile.TemporaryDirectory()
        self.addCleanup(area.cleanup)
        self.base = Path(area.name)
        self.fonte = self.base / "viste.tale"
        self.binario = self.base / "viste"
        self.testo = VISTE.read_text(encoding="utf-8")
        self.fonte.write_text(self.testo, encoding="utf-8")

    def talec(self, *argomenti, dati="", codice=0):
        esito = subprocess.run([RADICE / "talec", self.fonte, *argomenti], input=dati, cwd=self.base,
                               capture_output=True, text=True, timeout=30)
        self.assertEqual(esito.returncode, codice, esito.stderr)
        if codice:
            self.assertEqual(esito.stdout, "")
            self.assertIn(str(self.fonte), esito.stderr)
            self.assertNotIn("Traceback", esito.stderr)
        return esito

    def test_l_indice_zero_della_seconda_vista_raggiunge_il_byte_due_del_blocco(self):
        dati = "".join(f"{n}\n" for n in range(256))
        atteso = "".join(f"{255 - n}\n" for n in range(256))
        modi = ("--interpreta", "--compila") if NATIVO else ("--interpreta",)
        for modo in modi:
            with self.subTest(modo=modo):
                lotto = self.talec(modo, "--lotto", "-", dati=dati)
                self.assertEqual(lotto.stdout, atteso)
                errore = self.talec(modo, "--lotto", "-", dati="7\n256\n", codice=1)
                self.assertRegex(errore.stderr, r"\bprecondizion[ei]\b")

    def test_il_piano_contiene_le_prove_di_lettura_e_di_scrittura(self):
        destinazione = self.base / "viste.smt2"
        self.talec("--obblighi", destinazione)
        obblighi = destinazione.read_text(encoding="utf-8").split("\n", 1)[1]
        piano = self.talec("--piano").stdout
        self.assertIn(obblighi, piano)
        # La stessa misura copre i due percorsi. A ciascuna traccia di
        # memoria corrisponde una prova separata dei prestiti fra funzioni.
        self.assertEqual(piano.count("; Memoria locale TALE"), 2)
        self.assertEqual(piano.count("; Durata delle viste fra funzioni"), 2)
        self.assertIn("identità, intervalli e ultimo uso", piano)
        self.assertIn("nessuna riserva fisica", piano)
        self.assertIn("Precondizione di cambia violata", obblighi)
        self.assertIn("Garanzia di leggi violata", obblighi)
        # La prima scrittura avviene nella privata, la seconda nel chiamante.
        self.assertEqual(obblighi.count("Valore fuori dall’intervallo di un byte"), 2)
        self.assertIn("Lettura diversa dall’ultima scrittura", obblighi)
        prova = subprocess.run(["z3", "-in", "-smt2"], input=piano, capture_output=True,
                               text=True, timeout=15)
        self.assertEqual(prova.returncode, 0, prova.stderr)
        richieste = piano.count("(check-sat)")
        self.assertGreaterEqual(richieste, 23)
        self.assertEqual(prova.stdout.splitlines(), ["unsat"] * richieste)

    def mutanti(self):
        # La prima scrittura errata viene coperta dalla successiva. Il suo
        # obbligo deve sopravvivere anche se nessun byte ne conserva il dato.
        locale = """sia copia = spazio(4)
    scrivi copia[2] = dati[1]
    sia interna = osserva copia[1, 4]
    osserva interna[1, 3]"""
        return (
            ("scrittura coperta", "scrivi dati[2] = n",
             "scrivi dati[2] = n + 1\n    scrivi dati[2] = n", "tono = 255"),
            ("requisito privato", "0 <= n e n <= 255", "1 <= n e n <= 255", "tono = 0"),
            ("promessa privata", "risultato == dati[0]", "risultato == dati[0] + 1", "Garanzia di leggi violata"),
            ("lettura tardiva", "    dati[2]\n}", "    leggi(campione)\n}", "ultimo uso"),
            ("fuori dalla fascia", "osserva dati[1, 3]", "osserva dati[1, 5]", "fuori dai limiti"),
            ("byte adiacente", "osserva dati[1, 3]", "osserva dati[0, 2]", "inizializzato"),
            ("origine locale", "osserva dati[1, 3]", locale, "locale"),
            ("scrittura senza permesso", "cambia(dati: Vista modificabile", "cambia(dati: Vista", "lettura"),
        )

    @unittest.skipUnless(NATIVO, "macOS arm64")
    def test_i_controesempi_impediscono_la_sostituzione_del_programma_firmato(self):
        self.talec("-o", self.binario)
        prima = self.binario.read_bytes()
        for caso, origine, nuovo, diagnosi in self.mutanti():
            with self.subTest(caso=caso):
                self.assertEqual(self.testo.count(origine), 1)
                self.fonte.write_text(self.testo.replace(origine, nuovo), encoding="utf-8")
                errore = self.talec("-o", self.binario, codice=1)
                self.assertIn(diagnosi, errore.stderr)
                self.assertEqual(self.binario.read_bytes(), prima)
                self.assertFalse(list(self.base.glob(".talec-*")))
        subprocess.run(["/usr/bin/codesign", "--verify", "--strict", self.binario],
                       check=True, capture_output=True, timeout=10)
        for tono in (0, 1, 127, 255):
            lettura = subprocess.check_output([self.binario, str(tono)], text=True, timeout=10)
            self.assertEqual(lettura, f"{255 - tono}\n")
        esito = subprocess.run([self.binario], input="-1\n", text=True, capture_output=True, timeout=10)
        self.assertEqual((esito.returncode, esito.stdout), (65, ""))
        self.assertIn("precondizione", esito.stderr)

    @unittest.skipUnless(NATIVO, "macOS arm64")
    def test_il_prestito_non_costa_istruzioni_rispetto_al_calcolo_diretto(self):
        diretto = self.testo.split("    sia dati =", 1)[0] + "    255 - tono\n}\n"
        immagini = []
        misure = []
        for fonte in (self.testo, diretto):
            self.fonte.write_text(fonte, encoding="utf-8")
            self.talec("-o", self.binario)
            dati = self.binario.read_bytes()
            immagini.append((len(dati), testo_immagine(dati, firmata=True)))
            piano = self.talec("--piano").stdout
            misure.append([riga for riga in piano.splitlines()
                           if riga.startswith(("; Pila massima", "; Corpo ", "; CPU arm64 "))])
        self.assertEqual(immagini[0], immagini[1])
        self.assertEqual(len(misure[0]), 3)
        self.assertEqual(misure[0], misure[1])

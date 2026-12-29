# SPDX-License-Identifier: Apache-2.0
"""Dai tipi dichiarati ai contratti, fino alla scelta nativa di una variante."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tale.dimostra import ErroreProva, dimostra
from tale.modello import Errore, leggi


LETTURA = Path("esempi/lettura.tale").read_text(encoding="utf-8")
COPPIA = """
struttura Coppia { primo: Intero, secondo: Intero }

funzione differenza(dati: Coppia) restituisce Intero
    richiede { dati.primo >= -90 e dati.primo <= 90 }
    richiede { dati.secondo >= -90 e dati.secondo <= 90 }
    garantisce { risultato == dati.primo - dati.secondo }
{ dati.primo - dati.secondo }

pubblica funzione sottrai(minuendo: Intero, sottraendo: Intero) restituisce Intero
    richiede { minuendo >= 0 e minuendo <= 90 e sottraendo >= 0 e sottraendo <= 90 }
    garantisce { risultato == minuendo - sottraendo }
{
    sia dati = Coppia { primo: minuendo, secondo: sottraendo }
    differenza(dati)
}
"""


class Tipi(unittest.TestCase):
    def test_il_contratto_di_una_variante_restituita_copre_anche_il_dato(self):
        testo = """variante Esito[T] { Valore(T), Vuoto }

funzione separa(n: Intero) restituisce Esito[Intero]
    garantisce { esamina risultato { caso Valore(x) { x == n e x >= 0 } caso Vuoto { n < 0 } } }
{ se n >= 0 { Esito[Intero].Valore(n) } altrimenti { Esito[Intero].Vuoto } }

pubblica funzione prova(n: Intero) restituisce Intero
    garantisce { risultato == se n >= 0 { n } altrimenti { 0 } }
{
    esamina separa(n) { caso Valore(v) { v } caso Vuoto { 0 } }
}"""
        dimostra(leggi(testo))
        with self.assertRaisesRegex(ErroreProva, "Controesempio: n = 0"):
            dimostra(leggi(testo.replace("x == n", "x != n")))

    def test_il_dato_logico_inattivo_ha_rappresentazione_canonica(self):
        testo = """variante Esito[T] { Valore(T), Vuoto }

funzione leggi(dato: Esito[Logico]) restituisce Intero
    garantisce { esamina dato { caso Valore(v) { risultato == se v { 1 } altrimenti { 0 } } caso Vuoto { risultato == -1 } } }
{ esamina dato { caso Valore(v) { se v { 1 } altrimenti { 0 } } caso Vuoto { -1 } } }

pubblica funzione prova(n: Intero) restituisce Intero
    garantisce { risultato == se n >= 0 { se n == 0 { 0 } altrimenti { 1 } } altrimenti { -1 } }
{
    leggi(se n >= 0 { Esito[Logico].Valore(n > 0) } altrimenti { Esito[Logico].Vuoto })
}"""
        dimostra(leggi(testo))
        with self.assertRaisesRegex(ErroreProva, "Controesempio"):
            dimostra(leggi(testo.replace("Valore(n > 0)", "Valore(n >= 0)")))

    def test_due_specializzazioni_della_stessa_funzione(self):
        guardia = "codice >= cifre.minimo e codice <= cifre.massimo"
        testo = LETTURA.replace(guardia, f"identità[Logico]({guardia})")
        self.assertNotEqual(testo, LETTURA)
        programma = leggi(testo)
        self.assertEqual(len(programma.funzioni), 2)
        self.assertNotEqual(programma.funzioni[0].nome, programma.funzioni[1].nome)
        dimostra(programma)
        with self.assertRaisesRegex(Errore, "Logico"):
            leggi(testo.replace("identità[Logico]", "identità[Intero]"))

    def test_lettura_e_obblighi_autonomi(self):
        for testo in (LETTURA, COPPIA):
            with self.subTest(sorgente=testo):
                formule = dimostra(leggi(testo))
                esito = subprocess.run(["z3", "-in", "-smt2"], input=formule, text=True,
                                       capture_output=True, check=True, timeout=15)
                self.assertGreater(formule.count("(check-sat)"), 0)
                self.assertEqual(esito.stdout.splitlines(), ["unsat"] * formule.count("(check-sat)"))

    def test_il_valore_assente_ha_un_proprio_obbligo(self):
        falso = LETTURA.replace("caso Vuoto { -1 }", "caso Vuoto { 0 }")
        self.assertNotEqual(falso, LETTURA)
        with self.assertRaisesRegex(ErroreProva, "Controesempio"):
            dimostra(leggi(falso))

    def test_il_contratto_privato_vincola_anche_un_campo(self):
        ristretto = COPPIA.replace("dati.secondo <= 90", "dati.secondo <= 89")
        with self.assertRaisesRegex(ErroreProva, "differenza.*sottraendo = 90"):
            dimostra(leggi(ristretto))

    def test_campi_distinti_e_completi(self):
        for prima, dopo in (
            ("minimo: 48, massimo: 57", "minimo: 48"),
            ("massimo: 57", "minimo: 57"),
            ("massimo: 57", "limite: 57"),
            ("minimo: 48", "minimo: codice > 0"),
            ("cifre.massimo", "cifre.ignoto"),
            ("massimo: Intero", "minimo: Intero"),
        ):
            with self.subTest(dopo=dopo), self.assertRaisesRegex(Errore, "Riga"):
                self.assertIn(prima, LETTURA)
                leggi(LETTURA.replace(prima, dopo))

    def test_struttura_finita_e_firma_privata_estesa(self):
        with self.assertRaisesRegex(Errore, "ciclica"):
            leggi(COPPIA.replace("secondo: Intero", "secondo: Coppia"))
        estesa = COPPIA.replace("secondo: Intero", "secondo: Intero, terzo: Intero")
        estesa = estesa.replace("secondo: sottraendo", "secondo: sottraendo, terzo: 0")
        dimostra(leggi(estesa))
        with self.assertRaisesRegex(ErroreProva, "Controesempio"):
            dimostra(leggi(estesa.replace("secondo: sottraendo, terzo: 0", "secondo: 0, terzo: sottraendo")))

    def test_casi_esaustivi_e_tipo_del_valore(self):
        for prima, dopo in (
            ("caso Vuoto { -1 }", ""),
            ("caso Vuoto { -1 }", "caso Vuoto { -1 } caso Vuoto { 1 }"),
            ("caso Vuoto { -1 }", "caso Ignoto { -1 }"),
            ("caso Vuoto { -1 }", "caso Vuoto { v }"),
            ("caso Vuoto { -1 }", "caso Vuoto { codice == 0 }"),
            ("caso Vuoto { -1 }", "caso Vuoto(v) { v }"),
            ("caso Valore(v)", "caso Valore"),
            (".Valore(codice - cifre.minimo)", ".Valore(codice == 0)"),
            ("Esito[Intero].Vuoto", "Esito[Intervallo].Vuoto"),
            ("identità[Intero](v)", "identità[Intervallo](v)"),
            ("identità[Intero](v)", "identità[Ignoto](v)"),
        ):
            with self.subTest(dopo=dopo), self.assertRaisesRegex(Errore, "Riga"):
                self.assertIn(prima, LETTURA)
                leggi(LETTURA.replace(prima, dopo))

    def test_diagnosi_pubblica_prima_della_firma(self):
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "lettura.tale"
            fonte.write_text(LETTURA.replace("caso Vuoto { -1 }", ""), encoding="utf-8")
            esito = subprocess.run(["./talec", fonte], text=True, capture_output=True, timeout=15)
            self.assertEqual(esito.returncode, 1)
            self.assertIn("Vuoto", esito.stderr)
            self.assertFalse(fonte.with_suffix("").exists())

    @unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64", "macOS arm64")
    def test_ramificazione_e_ordine_dei_campi_su_mac(self):
        with tempfile.TemporaryDirectory() as cartella:
            for nome, testo, casi in (
                ("lettura", LETTURA, [((n,), n - 48 if 48 <= n <= 57 else -1)
                                      for n in (-2**63, 47, 48, 53, 57, 58, 2**63 - 1)]),
                ("sottrai", COPPIA, [((90, 2), 88), ((2, 90), -88), ((3, 3), 0)]),
            ):
                fonte = Path(cartella) / f"{nome}.tale"
                fonte.write_text(testo, encoding="utf-8")
                programma = fonte.with_suffix("")
                esito = subprocess.run(["./talec", fonte, "-o", programma], capture_output=True,
                                       text=True, timeout=20)
                self.assertEqual(esito.returncode, 0, esito.stderr)
                for dati, atteso in casi:
                    with self.subTest(nome=nome, dati=dati):
                        r = subprocess.run([programma, *map(str, dati)], check=True,
                                           capture_output=True, text=True, timeout=3)
                        self.assertEqual(r.stdout, f"{atteso}\n")

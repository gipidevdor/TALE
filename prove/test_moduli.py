# SPDX-License-Identifier: Apache-2.0
"""Unità di compilazione locali e riproducibilità delle prove."""

import hashlib
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from tale.modello import Errore
from tale.moduli import leggi_modulo


COPIA = """pubblica funzione copia(x: Intero) restituisce Intero
    garantisce { risultato == x }
{ x }
"""
PRINCIPALE = """// La prima dichiarazione segue due righe di apertura.
usa copia // importazione diretta
pubblica funzione prova(x: Intero) restituisce Intero
    garantisce { risultato == x }
{ copia(x) }
"""


class Moduli(unittest.TestCase):
    def setUp(self):
        cartella = tempfile.TemporaryDirectory()
        self.addCleanup(cartella.cleanup)
        self.radice = Path(cartella.name)
        self.fonte = self.radice / "prova.tale"
        self.copia = self.radice / "copia.tale"
        self.copia.write_text(COPIA, encoding="utf-8")

    def leggi(self, testo):
        return leggi_modulo(self.fonte, testo.encode("utf-8"))

    def test_posizione_e_rinomina_privata(self):
        programma, _ = self.leggi(PRINCIPALE)
        self.assertEqual(programma.nome, "prova")
        self.assertEqual(programma.corpo.riga, 5)
        self.assertEqual([f.nome for f in programma.funzioni], ["copia"])
        self.assertEqual(programma.funzioni[0].corpo.riga, 3)
        with self.assertRaisesRegex(Errore, "Riga 5"):
            self.leggi(PRINCIPALE.replace("copia(x)", "ignota(x)"))

    def test_impronta_e_ordine(self):
        dati = COPIA.replace("\n", "\r\n").encode()
        self.assertEqual(leggi_modulo(self.fonte, dati)[1], dati)
        nome = "unità"
        privata = COPIA.replace("copia", nome).encode()
        (self.radice / f"{nome}.tale").write_bytes(privata)
        altro = "usa unita\u0300\n" + PRINCIPALE
        programma, prima = self.leggi(altro)
        self.assertEqual([f.nome for f in programma.funzioni], ["copia", nome])
        self.assertIn(altro.encode(), prima)
        self.assertTrue(prima.endswith(COPIA.encode()))
        self.copia.write_bytes(COPIA.encode() + b"// A")
        _, seconda = self.leggi(altro)
        self.copia.write_bytes(COPIA.encode() + b"// B")
        _, terza = self.leggi(altro)
        self.assertNotEqual(seconda, terza)
        with self.assertRaisesRegex(Errore, "già richiesto"):
            self.leggi("usa unità\n" + altro)

    def test_nome_semplice_e_apertura(self):
        for nome in ("", "2x", "a.b", "../copia", "/tmp/file", "a b", "a\\b", "a\0b", "_"):
            with self.subTest(nome=nome), self.assertRaisesRegex(Errore, "nome semplice"):
                self.leggi(f"usa {nome}\n" + COPIA)
        with self.assertRaisesRegex(Errore, "Riga 4"):
            self.leggi(COPIA + "usa copia\n")
        with self.assertRaisesRegex(Errore, "copia_2.tale"):
            self.leggi(PRINCIPALE.replace("usa copia", "usa copia\nusa copia_2"))

    def test_sorgente_storico_solo(self):
        precedente = """La funzione copia riceve un intero dato.
Richiede che il dato sia almeno 0.
Garantisce che il risultato sia uguale al dato.
Restituisce il dato.
"""
        programma, materiale = self.leggi(precedente)
        self.assertEqual(programma.nome, "copia")
        self.assertEqual(materiale, precedente.encode())
        with self.assertRaisesRegex(Errore, "sintassi attuale"):
            self.leggi("usa copia\n" + precedente)

    def test_collegamento_e_file_speciale(self):
        self.copia.unlink()
        self.copia.symlink_to("reale.tale")
        (self.radice / "reale.tale").write_text(COPIA, encoding="utf-8")
        with self.assertRaisesRegex(Errore, "simbolici"):
            self.leggi(PRINCIPALE)
        self.copia.unlink()
        os.mkfifo(self.copia)
        with self.assertRaisesRegex(Errore, "ordinario"):
            self.leggi(PRINCIPALE)

    def test_una_sola_funzione_con_nome_atteso(self):
        for fonte, atteso in (
            (COPIA.replace("copia", "altra"), "altra"),
            (COPIA.replace("pubblica ", ""), "pubblica"),
            (COPIA + COPIA, "una sola funzione"),
            ("// testo\nusa altra\n" + COPIA, "direttive"),
            ("La funzione copia riceve un intero x.", "pubblica"),
        ):
            self.copia.write_text(fonte, encoding="utf-8")
            with self.subTest(fonte=fonte), self.assertRaisesRegex(Errore, atteso):
                self.leggi(PRINCIPALE)
        self.copia.write_bytes(b"\xff")
        with self.assertRaisesRegex(Errore, "copia.tale: UTF-8"):
            self.leggi(PRINCIPALE)

    def test_limiti_complessivi(self):
        spazio = 65536 - len(PRINCIPALE.encode())
        self.copia.write_bytes(COPIA.encode().ljust(spazio, b" "))
        self.leggi(PRINCIPALE)
        with self.assertRaisesRegex(Errore, "65536"):
            self.leggi(PRINCIPALE + " ")
        sedici = "".join(f"usa nome{i}\n" for i in range(16))
        with self.assertRaisesRegex(Errore, "15 funzioni"):
            self.leggi(sedici + COPIA)

    def test_obblighi_e_fallimento_del_contratto(self):
        self.fonte.write_bytes(PRINCIPALE.encode())
        uscita = self.radice / "prove.smt2"
        comando = ["./talec", self.fonte, "--obblighi", uscita]
        subprocess.run(comando, check=True, capture_output=True, timeout=15)
        materiale = self.leggi(PRINCIPALE)[1]
        precedente = uscita.read_bytes()
        self.assertIn(hashlib.sha256(materiale).hexdigest().encode(), precedente)
        self.copia.write_text(COPIA.replace("{ x }", "{ 0 }"), encoding="utf-8")
        esito = subprocess.run(comando, capture_output=True, text=True, timeout=15)
        self.assertEqual(esito.returncode, 1)
        self.assertIn("copia", esito.stderr)
        self.assertEqual(uscita.read_bytes(), precedente)

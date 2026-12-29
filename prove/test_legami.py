# SPDX-License-Identifier: Apache-2.0
"""Legami locali, visibilità nei rami e dimensione dopo la sostituzione."""

import subprocess
import tempfile
import unittest
from pathlib import Path

from tale.modello import Errore, leggi


def prova(corpo):
    return f"""pubblica funzione prova(x: Intero) restituisce Intero
    garantisce {{ risultato == x }}
{{ {corpo} }}
"""


IDENTITÀ = """funzione identità(y: Intero) restituisce Intero
    garantisce { risultato == y }
{ y }"""


class Legami(unittest.TestCase):
    def test_valutazione_nel_ramo_di_uso(self):
        testo = """pubblica funzione riduci(x: Intero) restituisce Intero
    garantisce {
        sia piccolo = x <= 0
        non piccolo o risultato == x
    }
    garantisce { risultato >= 1 o x <= 1 }
{
    sia precedente = x - 1 // valido solo nel ramo positivo
    se x <= 0 { x } altrimenti se x == 1 { 1 } altrimenti {
        sia valore = precedente
        valore
    }
}"""
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "riduci.tale"
            fonte.write_text(testo, encoding="utf-8")
            esito = subprocess.run(["./talec", fonte, "--verifica"], capture_output=True, text=True)
            self.assertEqual(esito.returncode, 0, esito.stderr)
            fonte.write_text(testo.replace("x <= 0 { x }", "x <= 0 { precedente }"),
                              encoding="utf-8")
            esito = subprocess.run(["./talec", fonte, "--verifica"], capture_output=True, text=True)
            self.assertEqual(esito.returncode, 1)
            self.assertIn("Controesempio: x = -9223372036854775808", esito.stderr)

    def test_ambito_e_raggruppamento(self):
        corpo = leggi(prova("sia dato = x + 1\n-dato * dato")).corpo
        self.assertEqual(corpo.op, "*")
        self.assertEqual(corpo.argomenti[0].op, "neg")
        self.assertEqual(corpo.argomenti[1].op, "+")
        leggi(prova("se x < 0 { sia valore = x\n valore } altrimenti { sia valore = x\n valore }"))
        for testo in ("sia x = 1\nx", "sia dato = x\nsia dato = 1\ndato",
                      "sia dato = x\nx", "sia dato = x dato", "sia dato =\nx\ndato",
                      "sia dato = dato\ndato", "sia dato = altro\nsia altro = x\ndato",
                      "se x < 0 { sia dato = x\n dato } altrimenti { dato }"):
            with self.subTest(testo=testo), self.assertRaisesRegex(Errore, "Riga"):
                leggi(prova(testo))

    def test_chiamata_usata_una_volta(self):
        testo = prova("sia valore = identità(x)\nsia copia = valore\ncopia") + IDENTITÀ
        self.assertEqual(leggi(testo).corpo.op, "chiamata")
        with self.assertRaisesRegex(Errore, "chiamata"):
            leggi(testo.replace("copia }", "copia + copia }"))
        with self.assertRaisesRegex(Errore, "solo nel corpo"):
            leggi(testo.replace("risultato == x", "sia dato = identità(x)\nrisultato == dato"))
        with self.assertRaisesRegex(Errore, "funzione"):
            leggi(prova("sia identità = x\nidentità") + IDENTITÀ)

    def test_espansione_limitata(self):
        for op, ragione in (("x + ", "annidata"), ("v{i} + ", "256 nodi")):
            parti = ["sia v0 = x"]
            for i in range(50):
                parti.append(f"sia v{i+1} = {op.format(i=i)}v{i}")
            with self.assertRaisesRegex(Errore, ragione):
                leggi(prova("\n".join(parti + ["v50"])))


class Sequenze(unittest.TestCase):
    def test_sostituzione_simultanea(self):
        testo = """pubblica funzione filtra(y: Sequenza di Intero, x: Sequenza di Intero)
    restituisce Sequenza di Intero
{ per ogni (dato, limite) in (y, x) calcola taglia(dato, limite) }
funzione taglia(x: Intero, y: Intero) restituisce Intero
    richiede { x >= 0 }
    garantisce { risultato <= y }
{ se x > y { y } altrimenti { x } }
"""
        programma = leggi(testo)
        self.assertTrue(programma.sequenza)
        self.assertEqual(programma.parametri, ("y", "x"))
        self.assertEqual(programma.richiede.argomenti[0].valore, "y")
        self.assertEqual(programma.garantisce[0].argomenti[1].valore, "x")
        self.assertEqual(programma.corpo.op, "chiamata")
        self.assertEqual(tuple(a.valore for a in programma.corpo.argomenti), ("y", "x"))
        self.assertFalse(programma.funzioni[0].sequenza)
        for prima, dopo in (("y: Sequenza di", "y:"), ("(dato, limite)", "(dato, dato)"),
                            ("(y, x)", "(x, y)"), ("taglia(dato, limite)", "taglia(limite, dato)"),
                            ("calcola taglia", "calcola filtra"), ("calcola taglia", "calcola ignota"),
                            ("calcola taglia", "calcola 1 + taglia"),
                            ("pubblica funzione", "funzione")):
            with self.subTest(dopo=dopo), self.assertRaisesRegex(Errore, "Riga"):
                leggi(testo.replace(prima, dopo))

    def test_una_sequenza(self):
        testo = """pubblica funzione copia(dati: Sequenza di Intero) restituisce Sequenza di Intero
{ per ogni (dato) in (dati) calcola identità(dato) }
"""
        self.assertTrue(leggi(testo + IDENTITÀ).sequenza)
        with self.assertRaisesRegex(Errore, "parametro per ogni sequenza"):
            leggi(testo + IDENTITÀ.replace("y: Intero", "y: Intero, z: Intero"))


class Esame(unittest.TestCase):
    def test_scelta_intera_e_logica(self):
        testo = """pubblica funzione segno(x: Intero) restituisce Intero
    garantisce { se x == 0 { risultato == 0 } altrimenti { risultato != 0 } }
    garantisce { se risultato < 0 { x < 0 } altrimenti { vero } }
    garantisce { esamina x { caso -1 { risultato == -1 } altrimenti { non falso } } }
{
    esamina x {
        caso -1 { -1 }
        caso 0 { 0 }
        altrimenti { se x < 0 { -1 } altrimenti { 1 } }
    }
}"""
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "segno.tale"
            fonte.write_text(testo, encoding="utf-8")
            verifica = subprocess.run(["./talec", fonte, "--verifica"], capture_output=True, text=True)
            self.assertEqual(verifica.returncode, 0, verifica.stderr)
            fonte.write_text(testo.replace("caso 0 { 0 }", "caso 0 { 1 }"), encoding="utf-8")
            errore = subprocess.run(["./talec", fonte, "--verifica"], capture_output=True, text=True)
            self.assertEqual(errore.returncode, 1)
            self.assertIn("Controesempio: x = 0", errore.stderr)

    def test_costanti_e_nomi(self):
        leggi(prova("sia vero = x\nvero"))
        leggi(prova("x").replace("x", "falso"))
        leggi(prova("se vero e non falso { x } altrimenti { 0 }"))
        leggi(prova("esamina x { caso -9223372036854775808 { x } altrimenti { x } }"))
        leggi(prova("esamina identità(x) { caso 0 { 0 } altrimenti { x } }") + IDENTITÀ)

    def test_rifiuta_esame_ambiguo_o_incompleto(self):
        for corpo, motivo in [
            ("esamina x { altrimenti { 0 } }", "caso"),
            ("esamina x { caso 1 { x } }", "altrimenti"),
            ("esamina x { caso 0 { x } caso -0 { x } altrimenti { x } }", "già presente"),
            ("esamina x { caso -1 { x } caso -01 { x } altrimenti { x } }", "già presente"),
            ("esamina x { caso x { 0 } altrimenti { x } }", "costante"),
            ("esamina x { caso 0 { vero } altrimenti { x } }", "stesso tipo"),
            ("esamina falso { caso 0 { 1 } altrimenti { x } }", "intero"),
            ("esamina identità(x) { caso 0 { 0 } caso 1 { 1 } altrimenti { x } }", "chiamata"),
            ("esamina x { " + "".join(f"caso {i} {{ x }}" for i in range(50)) +
             "altrimenti { x } }", "annidata"),
        ]:
            with self.subTest(motivo=motivo), self.assertRaisesRegex(Errore, motivo):
                leggi(prova(corpo) + IDENTITÀ)

# SPDX-License-Identifier: Apache-2.0
"""Le costanti hanno la portata del testo e il significato di un numero."""

import subprocess
import tempfile
import unittest
from pathlib import Path

from tale.dimostra import dimostra
from tale.modello import Errore, leggi
from tale.moduli import leggi_modulo


RADICE = Path(__file__).resolve().parents[1]
FONTE = """costante soglia: Intero = 123
pubblica funzione limita(valore: Intero) restituisce Intero
    garantisce { risultato <= soglia }
    garantisce { risultato == valore o risultato == soglia }
{
    se valore > soglia { soglia } altrimenti { valore }
}
"""


class Costanti(unittest.TestCase):
    def test_comando_e_variante_errata(self):
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "limita.tale"
            for testo, codice in [(FONTE, 0), (FONTE.replace("123", "120 + 3"), 1)]:
                fonte.write_text(testo, encoding="utf-8")
                esito = subprocess.run([RADICE / "talec", fonte, "--verifica"], text=True,
                                       capture_output=True, timeout=30)
                self.assertEqual(esito.returncode, codice, esito.stderr)
                if codice:
                    self.assertIn("Riga 1", esito.stderr)
                    self.assertNotIn("Traceback", esito.stderr)

    def test_posizione_di_uso_e_formule(self):
        programma = leggi(FONTE)
        uso = programma.corpo.argomenti[1]
        self.assertEqual((uso.op, uso.valore, uso.riga, uso.colonna), ("numero", 123, 6, 26))
        esplicita = FONTE.partition("\n")[2].replace("soglia", "123")
        self.assertEqual(dimostra(programma), dimostra(leggi("\n" + esplicita)))

    def test_limiti_e_accumulo_unico(self):
        def scansiona(testo):
            passi.append(testo)
            valore = int(testo)
            if not -(1 << 63) <= valore < 1 << 63:
                raise OverflowError
            return valore

        for valore in ("-9223372036854775808", "+9223372036854775807", "-0", "007"):
            passi = []
            programma = leggi(FONTE.replace("123", valore), scansiona)
            self.assertEqual(programma.corpo.argomenti[1].valore, int(valore))
            self.assertEqual(passi, [valore])
        for valore in ("-9223372036854775809", "+9223372036854775808"):
            passi = []
            with self.assertRaisesRegex(Errore, "64 bit"):
                leggi(FONTE.replace("123", valore), scansiona)
            self.assertEqual(passi, [valore])

    def test_dichiarazioni_errate(self):
        for testo in [
            FONTE.replace("123", "soglia"), FONTE.replace("123", "12\n3"),
            FONTE.replace("123", "-\n123"), FONTE.replace("123", "123 " + FONTE.splitlines()[0]),
            FONTE.replace("Intero", "Logico", 1), FONTE.replace("soglia", "valore", 1),
            FONTE.replace("soglia", "limita", 1), FONTE.replace("soglia", "risultato", 1),
            FONTE.replace("se valore", "sia soglia = valore\n    se valore"),
            FONTE.replace("{ soglia }", "{ soglia(valore) }"),
            FONTE + "costante altra: Intero = 1\n",
            FONTE.splitlines()[0] + "\n" + FONTE,
        ]:
            with self.subTest(testo=testo), self.assertRaises(Errore):
                leggi(testo)

    def test_costante_come_caso(self):
        testo = FONTE.replace("se valore > soglia { soglia } altrimenti { valore }",
                              "esamina valore { caso soglia { soglia } altrimenti { 0 } }")
        dimostra(leggi(testo.replace("risultato == valore", "risultato == 0")))
        with self.assertRaisesRegex(Errore, "123"):
            leggi(testo.replace("caso soglia", "caso 123 { 0 } caso soglia"))

    def test_due_moduli_due_valori(self):
        testo = """usa limite
costante soglia: Intero = 123
pubblica funzione misura(x: Intero) restituisce Intero
    garantisce { risultato == soglia - 7 }
{ soglia - limite(x) }
"""
        altra = """costante soglia: Intero = 7
pubblica funzione limite(x: Intero) restituisce Intero
    garantisce { risultato == soglia }
{ soglia }
"""
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "misura.tale"
            privata = fonte.with_name("limite.tale")
            privata.write_text(altra, encoding="utf-8")
            programma, _ = leggi_modulo(fonte, testo.encode())
            dimostra(programma)
            privata.write_text(altra.partition("\n")[2], encoding="utf-8")
            with self.assertRaisesRegex(Errore, "soglia"):
                leggi_modulo(fonte, testo.encode())

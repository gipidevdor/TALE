# SPDX-License-Identifier: Apache-2.0
"""Lo stesso sorgente deve attraversare le stesse fasi al primo avvio e con TALE."""

import platform
import sys
import unittest
from pathlib import Path
from unicodedata import normalize

from tale import comando
from tale.dimostra import ErroreProva, dimostra
from tale.modello import Errore
from tale.moduli import leggi_modulo


NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"
FONTE = Path("fasi.tale")
FIRMA = "pubblica funzione prova(città: Intero) restituisce Intero\n"
PRIMA = "    garantisce { risultato == 11 - città }\n"
SECONDA = "    garantisce { risultato >= 1 }\n"
PASSI = """    dimostra { città >= 0 }
    dimostra { città <= 10 }
"""
CORPO = """{
    sia metà = città - 7 - 2 * 2 // la negazione seguente apre il corpo
    -metà
}
"""
COMPLETA = FIRMA + """    richiede { città >= 0 }
    richiede { città <= 10 }
""" + PRIMA + SECONDA + PASSI + CORPO

RICORSIVA = """pubblica funzione prova(n: Intero) restituisce Intero
    richiede { n >= 0 }
    richiede { n <= 10 }
    diminuisce { n }
    garantisce { risultato == 0 }
    garantisce { risultato <= n }
    dimostra { n >= 0 }
{ se n == 0 { 0 } altrimenti { prova(n - 1) } }
"""

GENERICA = """funzione copia[T](dato: T) restituisce T
    garantisce { risultato == dato }
    garantisce { dato == risultato }
{ dato }

pubblica funzione prova(x: Intero) restituisce Intero
    garantisce { risultato == x }
{ copia[Intero](x) }
"""

STORICA = """La funzione copia riceve un intero x.
Richiede che x sia uguale a x.
Garantisce che il risultato sia uguale a x.
Se x sia uguale a 1, garantisce che il risultato sia uguale a 1.
Restituisce x.
Dimostra che x sia uguale a x.
Dimostra che il risultato sia uguale a x.
"""


@unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
class RiletturaFasi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        strumenti = comando.strumenti()
        scansiona, _ = strumenti.__enter__()
        cls.addClassCleanup(strumenti.__exit__, None, None, None)
        cls.scansiona = staticmethod(scansiona)

    def confronta(self, testo):
        dati = testo.encode()
        avvio, materiale = leggi_modulo(FONTE, dati)
        riletto, originali = leggi_modulo(FONTE, dati, self.scansiona)
        self.assertEqual((riletto, originali), (avvio, materiale))
        self.assertEqual(dimostra(riletto), dimostra(avvio))
        return riletto

    def rifiuta(self, testo):
        dati = testo.encode()
        with self.assertRaises(Errore) as avvio:
            leggi_modulo(FONTE, dati)
        with self.assertRaises(Errore) as nativo:
            leggi_modulo(FONTE, dati, self.scansiona)
        self.assertIs(type(nativo.exception), type(avvio.exception))
        self.assertEqual(str(nativo.exception), str(avvio.exception))
        self.assertRegex(str(avvio.exception), r"^Riga [0-9]+, colonna [0-9]+: .+")
        return str(avvio.exception)

    def test_il_primo_vincolo_e_il_corpo_sulla_riga_successiva(self):
        for testo in (COMPLETA, normalize("NFD", COMPLETA).replace("\n", "\r\n")):
            with self.subTest(byte=len(testo.encode())):
                programma = self.confronta(testo)
                self.assertEqual(programma.richiede.op, "e")
                self.assertEqual([g.riga for g in programma.garantisce], [4, 5])
                self.assertEqual([p.riga for p in programma.passi], [6, 7])
                self.assertEqual(programma.corpo.op, "neg")
                differenza = programma.corpo.argomenti[0]
                self.assertEqual(differenza.op, "-")
                self.assertEqual([figlio.op for figlio in differenza.argomenti], ["-", "*"])
        # Spostando il meno sulla riga di «sia» si ha una sottrazione.
        unita = COMPLETA.replace(" // la negazione seguente apre il corpo\n    ", " ")
        self.assertEqual(self.rifiuta(unita), "Riga 10, colonna 1: qui serve un'espressione.")
        self.assertIn("vai a capo", self.rifiuta(COMPLETA.replace("    -metà", "    sia fine = metà fine")))

    def test_la_prima_garanzia_e_obbligatoria_e_deve_essere_verificata(self):
        singola = self.confronta(COMPLETA.replace(PRIMA, ""))
        self.assertEqual(len(singola.garantisce), 1)
        self.assertEqual(singola.garantisce[0].op, ">=")
        errore = self.rifiuta(COMPLETA.replace(PRIMA + SECONDA, ""))
        self.assertEqual(errore, "Riga 4, colonna 5: serve almeno una clausola «garantisce».")
        dati = COMPLETA.replace("11 - città", "12 - città").encode()
        for lettore in (None, self.scansiona):
            programma, _ = leggi_modulo(FONTE, dati, lettore)
            with self.assertRaisesRegex(ErroreProva, "Garanzia violata alla riga 4.*Controesempio"):
                dimostra(programma)

    def test_implicazione_destra_clausole_annidate_e_nuova_dichiarazione(self):
        implicazione = FIRMA + """    garantisce { falso implica vero implica falso }
{ città }
"""
        formula = self.confronta(implicazione).garantisce[0]
        self.assertEqual((formula.op, formula.argomenti[1].op), ("o", "o"))
        ricorsiva = self.confronta(RICORSIVA)
        self.assertEqual(ricorsiva.misura.riga, 4)
        self.assertEqual(len(ricorsiva.garantisce), 2)
        self.confronta(GENERICA)
        self.confronta(COMPLETA.replace("città", "diminuisce"))
        storico = self.confronta(STORICA)
        self.assertEqual((len(storico.garantisce), len(storico.passi)), (2, 2))

    def test_stessa_prima_diagnosi_anche_su_una_fase_interrotta(self):
        for testo in (
            FIRMA, FIRMA + "richiede", FIRMA + PRIMA, FIRMA + PRIMA + "{}", FIRMA + "{ città }",
            COMPLETA.replace(PRIMA, "    garantisce { }\n"),
            COMPLETA.replace(SECONDA, "    richiede { vero }\n"),
            COMPLETA.replace(SECONDA, "    diminuisce { città }\n"),
            COMPLETA.replace(PASSI, PASSI + PRIMA),
            COMPLETA.replace(CORPO, "{ città } { città }"),
            COMPLETA.replace("città - 7", "città -\n    7"),
            COMPLETA.replace("-metà", "+ metà"),
            COMPLETA.replace("città <= 10", "città <= }"),
            RICORSIVA.replace("diminuisce { n }", "diminuisce { n } diminuisce { n }"),
            RICORSIVA.replace("diminuisce { n }", "diminuisce { }"),
            RICORSIVA.replace("altrimenti { prova(n - 1) }", "altrimenti {"),
            GENERICA.replace("garantisce { risultato == dato }", "dimostra { dato == dato }"),
            GENERICA.replace("copia[Intero](x)", "copia[Intero](x"),
            STORICA.replace("Restituisce x.", "Restituisce x"),
            STORICA + "Garantisce che x sia uguale a x.",
        ):
            with self.subTest(testo=testo):
                self.rifiuta(testo)

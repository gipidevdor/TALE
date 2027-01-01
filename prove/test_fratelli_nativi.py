# SPDX-License-Identifier: Apache-2.0
"""Gli esiti dei fratelli restano leggibili anche in ordine inverso alla visita."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tale.dimostra import dimostra
from tale.modello import leggi
from tale.sospese_native import prepara_sospese


RADICE = Path(__file__).resolve().parents[1]
MAC = sys.platform == "darwin" and platform.machine() == "arm64"

QUADRO = """
struttura Quadro { indice: Intero, totale: Intero }
variante Prova { Assente, Dato(Intero), Scarto(Intero) }

pubblica funzione quadro(n: Intero) restituisce Quadro
    richiede { 0 <= n e n <= 20 }
    diminuisce { n }
    garantisce { risultato.indice == n e risultato.totale == 2 * n }
{
    se n < 2 { Quadro { indice: n, totale: 2 * n } }
    altrimenti {
        sia remoto = quadro(n - 2)
        sia esito = valore(n - 1)
        sia vicino = quadro(n - 1)
        sia uno = esamina esito { caso Assente { 0 } caso Dato(v) { v } caso Scarto(v) { -v } }
        Quadro { indice: vicino.indice + uno, totale: remoto.totale + 4 + (vicino.totale - 2 * vicino.indice) }
    }
}

funzione valore(m: Intero) restituisce Prova
    richiede { 0 <= m e m <= 20 }
    diminuisce { m }
    garantisce { risultato == Prova.Dato(1) }
{
    se m == 0 { Prova.Dato(1) }
    altrimenti {
        sia precedente = quadro(m - 1)
        Prova.Dato(1 + (precedente.indice - (m - 1)))
    }
}
"""


class FratelliNativi(unittest.TestCase):
    def test_il_primo_campo_legge_il_terzo_figlio(self):
        programma = leggi(QUADRO)
        dimostra(programma)
        piano = programma.sospese
        self.assertEqual(piano.destinazioni, ("quadro", "valore", "quadro"))
        self.assertEqual(tuple(riga for riga, _ in piano.origini), (12, 13, 14))
        # Fase, un parametro e sette parole di esito, allineate a 16 byte.
        self.assertEqual(piano.cornice, 80)
        self.assertEqual(piano.passi[0].argomenti[0].valore, "figlio6$")
        self.assertEqual(piano.passi[1].argomenti[0].argomenti[0].valore, "figlio2$")
        prepara_sospese(programma)

    @unittest.skipUnless(MAC, "macOS arm64")
    def test_una_variante_a_tre_parole_fra_due_strutture_di_due(self):
        with tempfile.TemporaryDirectory() as cartella:
            sorgente = Path(cartella) / "quadro.tale"
            sorgente.write_text(QUADRO, encoding="utf-8")
            programma = Path(cartella) / "quadro"
            crea = subprocess.run(["./talec", sorgente, "-o", programma], cwd=RADICE,
                                  text=True, capture_output=True, timeout=30)
            self.assertEqual(crea.returncode, 0, crea.stderr)
            for n in (0, 1, 2, 3, 10, 20):
                with self.subTest(n=n):
                    esito = subprocess.run([programma, str(n)], text=True, capture_output=True, timeout=30)
                    self.assertEqual((esito.returncode, esito.stdout), (0, f"{n} {2 * n}\n"), esito.stderr)
            # La prima ripresa non pubblica dati se il dominio d'ingresso è violato.
            rifiuto = subprocess.run([programma], input="21\n", text=True, capture_output=True, timeout=30)
            self.assertEqual((rifiuto.returncode, rifiuto.stdout), (65, ""))
            self.assertIn("precondizione", rifiuto.stderr)

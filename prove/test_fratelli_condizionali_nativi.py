# SPDX-License-Identifier: Apache-2.0
"""Le guardie dei fratelli precedono anche il calcolo dei loro argomenti."""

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

# Per n = 1 il valore di prima.indice è zero. La somma interna eccederebbe
# l'intervallo degli interi, ma il campo logico esclude l'intera visita.
AVANZA = """
struttura Stato { indice: Intero, attivo: Logico }
pubblica funzione avanza(n: Intero) restituisce Stato
    richiede { 0 <= n e n <= 20 }
    diminuisce { n }
    garantisce { risultato.indice == n e risultato.attivo == (n > 0) }
{
    se n == 0 { Stato { indice: 0, attivo: falso } }
    altrimenti {
        sia prima = avanza(n - 1)
        sia seconda = se prima.attivo { avanza(9223372036854775807 - (9223372036854775807 + (1 - prima.indice))) } altrimenti { Stato { indice: -1, attivo: falso } }
        Stato { indice: seconda.indice + 2, attivo: vero }
    }
}
"""

SPOSTA = """
struttura Quota { numero: Intero, attiva: Logico }
pubblica funzione sposta(n: Intero) restituisce Quota
    richiede { 0 <= n e n <= 12 }
    diminuisce { n }
    garantisce { risultato.numero == n e risultato.attiva == (n > 0) }
{
    se n == 0 { Quota { numero: 0, attiva: falso } }
    altrimenti {
        sia remoto = se n > 1 { sposta(n - 2) } altrimenti { Quota { numero: -1, attiva: falso } }
        sia vicino = sposta(remoto.numero + 1)
        Quota { numero: vicino.numero + 1, attiva: vero }
    }
}
"""


class FratelliCondizionaliNativi(unittest.TestCase):
    def test_il_riscontro_legge_la_guardia_sulla_parola_logica(self):
        programma = leggi(AVANZA)
        dimostra(programma)
        prima, seconda = programma.sospese.condizioni
        self.assertIsNone(prima)
        self.assertEqual(seconda.valore, "figlio2$")
        prepara_sospese(programma)

    @unittest.skipUnless(MAC, "macOS arm64")
    def test_salta_il_calcolo_fuori_dominio_prima_e_dopo_un_fratello(self):
        with tempfile.TemporaryDirectory() as cartella:
            for nome, testo in (("avanza", AVANZA), ("sposta", SPOSTA)):
                sorgente = Path(cartella) / f"{nome}.tale"
                sorgente.write_text(testo, encoding="utf-8")
                for modo in ("--interpreta", "--compila"):
                    with self.subTest(nome=nome, modo=modo):
                        esito = subprocess.run(["./talec", sorgente, modo, "--lotto", "-"],
                                               input="0\n1\n2\n3\n10\n", cwd=RADICE,
                                               capture_output=True, text=True, timeout=30)
                        self.assertEqual((esito.returncode, esito.stdout),
                                         (0, "0 0\n1 1\n2 1\n3 1\n10 1\n"), esito.stderr)

    def test_forzare_la_seconda_visita_espone_il_superamento(self):
        with tempfile.TemporaryDirectory() as cartella:
            sorgente = Path(cartella) / "avanza.tale"
            sorgente.write_text(AVANZA.replace("se prima.attivo", "se vero"), encoding="utf-8")
            esito = subprocess.run(["./talec", sorgente, "--verifica"], cwd=RADICE,
                                   capture_output=True, text=True, timeout=30)
            self.assertEqual((esito.returncode, esito.stdout), (1, ""))
            self.assertIn("64 bit", esito.stderr)
            self.assertIn("n = 1", esito.stderr)

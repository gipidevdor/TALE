# SPDX-License-Identifier: Apache-2.0
"""Le misure sono proprietà degli ingressi, indipendenti dall’ordine dei registri."""

from io import BytesIO
from pathlib import Path
import platform
import subprocess
import sys
import unittest
from unittest.mock import patch

from tale.dimostra import ErroreProva, dimostra
from tale.interprete import interpreta
from tale.lotto import leggi_lotto
from tale.modello import Errore, leggi


RADICE = Path(__file__).resolve().parents[1]
SEGMENTO = (RADICE / "esempi/segmento.tale").read_text(encoding="utf-8")
CAMMINO = (RADICE / "esempi/cammino.tale").read_text(encoding="utf-8")
SIMMETRIA = """
pubblica funzione simmetria(punto: Intero) restituisce Intero
    richiede { -20000 <= punto e punto <= 20000 }
    diminuisce { se punto < 0 { -punto } altrimenti { punto } }
    garantisce { risultato == se punto < 0 { -punto } altrimenti { punto } }
{
    se punto == 0 { 0 }
    altrimenti { 1 - (-simmetria(se punto < 0 { punto + 1 } altrimenti { punto - 1 })) }
}
"""


class Misure(unittest.TestCase):
    def test_lo_spazio_usa_la_distanza_anche_con_estremi_grandi(self):
        for testo, dati, spazio in [
            (SEGMENTO, b"999998 1000000 11", 32),
            (CAMMINO, b"999998 1000000 11 23", 48),
        ]:
            programma = leggi(testo)
            dimostra(programma)
            lotto = leggi_lotto(BytesIO(dati), len(programma.parametri))
            with self.subTest(dati=dati), patch("tale.interprete.mmap.mmap", side_effect=OSError) as riserva:
                with self.assertRaisesRegex(ValueError, "memoria"):
                    interpreta(programma, [lotto])
                riserva.assert_called_once_with(-1, spazio * 3)

    def test_un_passo_puo_crescere_a_sinistra_e_calare_a_destra(self):
        programma = leggi(SIMMETRIA)
        dimostra(programma)
        dati = leggi_lotto(BytesIO(b"-10000\n0\n10000\n"), 1)
        self.assertEqual(list(memoryview(interpreta(programma, [dati])).cast("q")), [10000, 0, 10000])
        with self.assertRaisesRegex(ErroreProva, "non decrescente|Precondizione"):
            dimostra(leggi(SIMMETRIA.replace("punto + 1", "punto")))

    def test_un_arco_che_lascia_immutata_la_distanza_non_termina(self):
        testo = SEGMENTO.replace("inizio + 1, fine, somma + 1", "inizio, fine, somma")
        with self.assertRaisesRegex(ErroreProva, "non decrescente"):
            dimostra(leggi(testo))
        with self.assertRaisesRegex(Errore, "tre argomenti"):
            leggi(SEGMENTO.replace("inizio + 1, fine, somma + 1", "inizio, fine"))

    @unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64", "macOS arm64")
    def test_stesse_colonne_con_interprete_e_lotto_firmato(self):
        for esempio, dati, attesi in [
            ("segmento", "1 5 2\n999999 1000000 3\n", "10\n5\n"),
            ("cammino", "1 5 2 3\n2 5 4 2\n", "14\n10\n"),
        ]:
            for modo in ("--interpreta", "--compila"):
                with self.subTest(esempio=esempio, modo=modo):
                    esito = subprocess.run(
                        ["./talec", f"esempi/{esempio}.tale", modo, "--lotto", "-"],
                        input=dati, text=True, capture_output=True, cwd=RADICE, timeout=30)
                    self.assertEqual((esito.returncode, esito.stdout), (0, attesi), esito.stderr)

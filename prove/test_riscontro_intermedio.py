# SPDX-License-Identifier: Apache-2.0
"""Il lettore ARM64 confronta le istruzioni con il sorgente anche se i passi sono validi."""

import unittest
from pathlib import Path
from unittest.mock import patch

from tale import nativo
from tale.modello import leggi


class RiscontroIntermedio(unittest.TestCase):
    def altera(self, testo, prima, dopo):
        programma = leggi(testo)
        variante = leggi(testo.replace(prima, dopo))
        self.assertNotEqual(programma.corpo, variante.corpo)
        # Anche il corpo alterato genera istruzioni valide per il proprio albero.
        nativo.immagine(programma)
        nativo.immagine(variante)
        abbassa = nativo.abbassa

        def sostituisci(nodo, registri, esegui=None):
            if nodo is programma.corpo:
                nodo = variante.corpo
            return abbassa(nodo, registri, esegui)

        with patch.object(nativo, "abbassa", sostituisci):
            with self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                nativo.immagine(programma)

    def test_secondo_fattore_sostituito_con_il_primo(self):
        testo = """pubblica funzione prodotto(x: Intero, y: Intero) restituisce Intero
    richiede { x >= 0 e x <= 10 e y >= 0 e y <= 10 }
    garantisce { risultato >= 0 }
{ x * y }
"""
        self.altera(testo, "x * y", "x * x")

    def test_scambio_dei_rami_con_e_senza_salto(self):
        for rami in ("{ x } altrimenti { y }", "{ 1 } altrimenti { 0 }"):
            with self.subTest(rami=rami):
                testo = f"""pubblica funzione scegli(x: Intero, y: Intero) restituisce Intero
    garantisce {{ risultato == x o risultato == y o risultato == 0 o risultato == 1 }}
{{ se x > y {rami} }}
"""
                vero, falso = rami.split(" altrimenti ")
                self.altera(testo, rami, f"{falso} altrimenti {vero}")

    def test_scambio_degli_argomenti_con_chiamata_annidata(self):
        fonte = Path(__file__).resolve().parents[1] / "esempi" / "scegli.tale"
        self.altera(fonte.read_text(encoding="utf-8"), "ultimo(y, riduci(x))", "ultimo(riduci(x), y)")

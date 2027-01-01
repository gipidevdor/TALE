# SPDX-License-Identifier: Apache-2.0
"""La dimensione della cornice e l'indirizzo di una parola hanno limiti diversi su ARM64."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tale.comando import pubblica
from tale.dimostra import dimostra
from tale.modello import leggi
from tale.sospese_native import prepara_sospese


NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"


def tavola(visite, larghezza):
    """Una variante vuota mantiene il numero di parole del caso più ampio."""
    campi = ", ".join(f"c{i}: Intero" for i in range(larghezza - 3))
    termini = []
    # Ogni visita interna restituisce indice zero. Ogni termine esterno
    # restituisce la marca. Raggrupparli evita di superare i 48 livelli
    # del lettore prima di raggiungere 65 visite da 128 parole.
    while visite:
        quanti = min(visite, 12)
        dati = "passo(" * quanti + "0" + ", marca).indice" * (quanti - 1)
        dati += ", marca).valore"
        termini.append(dati)
        visite -= quanti
    formula = " + ".join(termini)
    if len(termini) > 1:
        formula += f" - {len(termini) - 1} * marca"
    return f"""struttura Campi {{ {campi} }}
variante Dettaglio {{ Vuoto, Dati(Campi) }}
struttura Riga {{ indice: Intero, valore: Intero, resto: Dettaglio }}
pubblica funzione passo(n: Intero, marca: Intero) restituisce Riga
    richiede {{ n >= 0 e 0 <= marca e marca <= 100 }}
    diminuisce {{ n }}
    garantisce {{ risultato.indice == 0 e risultato.valore == marca }}
{{
    se n == 0 {{ Riga {{ indice: 0, valore: marca, resto: Dettaglio.Vuoto }} }}
    altrimenti {{ Riga {{ indice: 0, valore: {formula}, resto: Dettaglio.Vuoto }} }}
}}"""


class CorniciGrandiNative(unittest.TestCase):
    def test_il_primo_byte_fuori_dall_immediato_e_le_parole_oltre_4095(self):
        # 1 fase, 2 argomenti, 4 × 127 parole. Il blocco allineato misura
        # esattamente 4096 byte. A 65 × 128 serve anche la parte alta di x26.
        for visite, larghezza, byte in ((4, 127, 4096), (65, 128, 66592)):
            with self.subTest(visite=visite):
                programma = leggi(tavola(visite, larghezza))
                dimostra(programma)
                self.assertEqual(len(programma.sospese.origini), visite)
                self.assertEqual(programma.sospese.cornice, byte)
                immagine, piano = prepara_sospese(programma)
                self.assertIn(f"{byte} × (misura iniziale + 1)", piano)
                if NATIVO:
                    self.controlla_esecuzione(immagine, larghezza, byte)

    def controlla_esecuzione(self, immagine, larghezza, byte):
        with tempfile.TemporaryDirectory() as cartella:
            programma = Path(cartella) / "passo"
            pubblica(programma, immagine, eseguibile=True)
            for n, marca in ((0, 7), (1, 23), (2, 91)):
                esito = subprocess.run([programma, str(n), str(marca)], text=True,
                                       capture_output=True, timeout=30)
                atteso = [0, marca] + [0] * (larghezza - 2)
                self.assertEqual((esito.returncode, esito.stdout),
                                 (0, " ".join(map(str, atteso)) + "\n"), esito.stderr)
            # La prima misura che farebbe cambiare segno a (n + 1) × byte
            # soddisfa il contratto. Il programma deve rifiutarla prima di mmap.
            fuori = (2**63 - 1) // byte
            esito = subprocess.run([programma], input=f"{fuori} 9\n", text=True,
                                   capture_output=True, timeout=30)
            self.assertEqual((esito.returncode, esito.stdout), (65, ""))
            self.assertIn("memoria", esito.stderr)

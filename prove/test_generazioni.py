# SPDX-License-Identifier: Apache-2.0
"""Ricostruzione delle immagini, con differenze introdotte una fase alla volta."""

import platform
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tale import comando
from tale.generazioni import Generazione, ricostruisci
from tale.modello import leggi


FONTI = Path(__file__).resolve().parents[1] / "compilatore"
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"


class Confronto(unittest.TestCase):
    def test_il_lettore_successivo_non_puo_sostituire_il_corpo(self):
        fonte = FONTI / "fasi.tale"
        prima = Generazione(FONTI)
        prima.leggi(fonte)
        passo = Generazione(FONTI, precedente=prima)
        altro = leggi((FONTI / "delimitatori.tale").read_text(encoding="utf-8"))
        with patch("tale.generazioni.leggi_modulo", return_value=(altro, prima.letture["fasi"][1])), \
                self.assertRaisesRegex(ValueError, "fasi.*albero"):
            passo.leggi(fonte)
        self.assertNotIn("fasi", passo.letture)

    def test_il_materiale_comprende_anche_le_dipendenze(self):
        with tempfile.TemporaryDirectory() as cartella:
            radice = Path(cartella)
            for nome in ("accumula.tale", "coppia.tale"):
                (radice / nome).write_bytes((FONTI / nome).read_bytes())
            fonte = radice / "coppia.tale"
            iniziale = Generazione(radice)
            iniziale.leggi(fonte)
            privata = radice / "accumula.tale"
            privata.write_bytes(privata.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "coppia.*importazioni"):
                Generazione(radice, precedente=iniziale).leggi(fonte)

    def test_anche_un_solo_byte_o_un_obbligo_diverso_interrompe_la_costruzione(self):
        prima = Generazione(FONTI)
        dopo = Generazione(FONTI, precedente=prima)
        prima.registra("fasi", "(check-sat)\n")
        prima.immagini["fasi"] = b"testo\0", "piano"
        with self.assertRaisesRegex(ValueError, "obblighi"):
            dopo.registra("fasi", "(assert false)\n(check-sat)\n")
        for dati, piano, motivo in ((b"testo\1", "piano", "immagine"), (b"testo\0", "pian0", "piano")):
            with self.subTest(motivo=motivo), self.assertRaisesRegex(ValueError, motivo):
                dopo.genera("fasi", None, lambda programma, seleziona: (dati, piano))
        self.assertFalse(dopo.obblighi)
        self.assertFalse(dopo.immagini)

    def test_manca_una_sola_immagine(self):
        insieme = Generazione(FONTI)
        for sorgente in FONTI.glob("*.tale"):
            insieme.letture[sorgente.stem] = None
            insieme.registra(sorgente.stem, "")
            insieme.immagini[sorgente.stem] = b"", ""
        del insieme.immagini["confini"]
        with self.assertRaisesRegex(ValueError, "incompleta.*confini"):
            insieme.controlla()

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_le_immagini_firmate_ricostruiscono_due_volte_i_nuclei(self):
        pubblica = comando.pubblica
        destinazioni = []

        def osserva(percorso, dati, eseguibile=False):
            pubblica(percorso, dati, eseguibile)
            self.assertTrue(eseguibile)
            destinazioni.append(percorso)

        with patch.object(comando, "pubblica", osserva):
            immagini = ricostruisci()
        self.assertEqual(set(immagini), {f.stem for f in FONTI.glob("*.tale")})
        self.assertEqual(len(destinazioni), 3 * (len(immagini) + 1))
        self.assertEqual(len(set(destinazioni)), len(destinazioni))
        self.assertTrue(all(not p.exists() for p in destinazioni))

# SPDX-License-Identifier: Apache-2.0
"""Contratti delle trasformazioni Unicode e riscontro del passo sul nastro."""

import platform
from pathlib import Path
from struct import pack, unpack
import subprocess
import sys
import tempfile
import unittest

from tale.canale import Canale
from tale.dimostra import ErroreProva, _risolvi, dimostra
from tale.lotto_nativo import prepara_lotto, prepara_nastro
from tale.modello import leggi
from tale.riscontro_nastro import verifica_nastro


COMPILATORE = Path(__file__).resolve().parents[1] / "compilatore"


class TrasformazioniNastro(unittest.TestCase):
    def test_una_firma_scalare_non_puo_diventare_un_nastro(self):
        with self.assertRaisesRegex(ValueError, "Il nastro richiede"):
            prepara_nastro(leggi((COMPILATORE / "carattere.tale").read_text(encoding="utf-8")))

    @unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64", "richiede Apple Silicon")
    def test_il_comando_firma_il_ciclo_e_azzera_lo_stato_al_riavvio(self):
        with tempfile.TemporaryDirectory() as cartella:
            uscita = Path(cartella) / "decodifica"
            subprocess.run([COMPILATORE.parent / "talec", COMPILATORE / "utf8.tale",
                            "--nastro", "-o", uscita], check=True, capture_output=True)
            subprocess.run(["/usr/bin/codesign", "--verify", "--strict", uscita], check=True)
            with Canale(uscita, ingressi=4, uscite=4) as canale:
                dati = pack("<8q", 195, 160, 0, 0, 160, 0, 0, 0)
                for _ in range(2):
                    self.assertEqual(unpack("<8q", canale.esegui(dati)),
                                     (224, 2, -1, 0, 160, 0, 0, 0))
                self.assertEqual(unpack("<4q", canale.esegui(pack("<4q", 240, 0, 0, 0))),
                                 (-1, 0, -1, 0))

    def test_il_nastro_conserva_le_prove_del_calcolo_e_dimostra_gli_indirizzi(self):
        for nome in ("espandi", "ordina", "componi"):
            with self.subTest(modulo=nome):
                programma = leggi((COMPILATORE / f"{nome}.tale").read_text(encoding="utf-8"))
                obblighi = dimostra(programma)
                _, piano = prepara_nastro(programma)
                _, lotto = prepara_lotto(programma)
                # Cambia il canale finale. Le prove del passo ARM64 coincidono.
                calcolo, separatore, canale = piano.rpartition("(reset)")
                self.assertTrue(separatore)
                self.assertEqual(calcolo, lotto.rpartition("(reset)")[0])
                self.assertEqual(canale.strip(), verifica_nastro(len(programma.parametri) - 5).strip())
                for origine, formule in (("sorgente", obblighi), ("ARM64", piano)):
                    with self.subTest(origine=origine):
                        numero = formule.count("(check-sat)")
                        self.assertGreater(numero, 0)
                        self.assertEqual(_risolvi(formule).splitlines(), ["unsat"] * numero)

    def rifiuta(self, nome, originale, alterato, funzione):
        corpo = (COMPILATORE / f"{nome}.tale").read_text(encoding="utf-8")
        self.assertEqual(corpo.count(originale), 1)
        programma = leggi(corpo.replace(originale, alterato))
        with self.assertRaisesRegex(ErroreProva, f"Funzione {funzione}: Garanzia violata.*Controesempio"):
            dimostra(programma)

    def test_ordine_rifiuta_la_ripetizione_della_stessa_classe(self):
        self.rifiuta("ordina", "classe - 1", "classe", "prosegui")

    def test_espansione_rifiuta_scrittura_nella_prima_cella_del_dizionario(self):
        self.rifiuta("espandi", "posto >= m.base", "posto > m.base", "emetti")

    def test_espansione_rifiuta_la_perdita_del_secondo_termine_in_attesa(self):
        self.rifiuta("espandi", "prima: pila.seconda", "prima: pila.terza", "riordina")

    def test_composizione_rifiuta_la_ricerca_bloccata_da_classe_uguale(self):
        self.rifiuta("componi", "sia libera = m.ultima == 0 o m.ultima < r.b",
                     "sia libera = m.ultima == 0 o m.ultima <= r.b", "considera")

    def test_composizione_rifiuta_la_fusione_sulla_posizione_del_segno(self):
        self.rifiuta("componi", "scrivi: m.posizione", "scrivi: m.indice", "fondi")

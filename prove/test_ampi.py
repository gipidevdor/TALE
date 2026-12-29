# SPDX-License-Identifier: Apache-2.0
"""I limiti si applicano separatamente alle dichiarazioni e alle parole appiattite."""

import subprocess
import tempfile
import unittest
from pathlib import Path
from struct import iter_unpack

from prove.test_pubblici import MASSIMO, MINIMO, NATIVO, specchio
from tale.dimostra import dimostra
from tale.modello import Errore, leggi
from tale.nativo import _prepara, immagine


def opzionale(quanti):
    variante = "variante Scelta { Primo(Riga), Secondo(Riga), Assente }\n"
    return specchio(quanti).replace("pubblica funzione", variante + "pubblica funzione").replace(
        "a: Riga,", "a: Scelta,")


class Ampi(unittest.TestCase):
    def test_strutture_oltre_sedici_parole(self):
        for quanti in (17, 64, 127, 128):
            with self.subTest(quanti=quanti):
                programma = leggi(specchio(quanti))
                self.assertEqual(len(programma.parametri), quanti * 2)
                self.assertEqual(1 + len(programma.componenti), quanti)
                dimostra(programma)
                immagine(programma)

    def test_somma_delle_parole_di_tutti_i_casi(self):
        # Un discriminante e due carichi disgiunti da 63 parole.
        programma = leggi(opzionale(63))
        self.assertEqual(len(programma.parametri), 127 + 63)
        with self.assertRaisesRegex(Errore, "128 parole"):
            leggi(opzionale(64))

    def test_campi_e_parole_si_contano_separatamente(self):
        with self.assertRaisesRegex(Errore, "128 componenti"):
            leggi(specchio(129))
        coppia = "struttura Coppia { primo: Intero, secondo: Intero }\n"
        testo = coppia + specchio(128).replace("c127: Intero", "c127: Coppia")
        with self.assertRaisesRegex(Errore, "128 parole"):
            leggi(testo)

    def test_i_128_collegamenti_all_indietro_con_256_argomenti(self):
        privata = """funzione scegli(uno: Riga, due: Riga) restituisce Riga
    garantisce { risultato == due }
{ due }
"""
        testo = specchio(128).replace("pubblica funzione", privata + "pubblica funzione")
        programma = leggi(testo.replace("{ b }", "{ scegli(a, b) }"))
        self.assertEqual(len(programma.funzioni), 128)
        # Qui interessa la portata dei salti dopo l’emissione. Il riscontro
        # controlla anche che ogni BL raggiunga la proiezione corretta.
        _, corpo, piano = _prepara(programma)
        chiamate = [p for p, in iter_unpack("<I", corpo) if p >> 26 == 0b100101]
        self.assertEqual(len(chiamate), 128)
        self.assertTrue(all(p & (1 << 25) for p in chiamate))
        self.assertIn("; Pila massima: 2080 byte", piano)

    @unittest.skipUnless(NATIVO, "macOS arm64")
    def test_due_blocchi_da_128_parole_e_ultimo_logico(self):
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "specchio.tale"
            eseguibile = fonte.with_suffix("")
            for tipo in ("Intero", "Logico"):
                fonte.write_text(specchio(128).replace(": Intero", ": " + tipo), encoding="utf-8")
                compilato = subprocess.run(["./talec", fonte, "-o", eseguibile], text=True,
                                            capture_output=True, timeout=30)
                self.assertEqual(compilato.returncode, 0, compilato.stderr)
                if tipo == "Intero":
                    dati = list(range(128)) + [MINIMO, *range(-126, 0), MASSIMO]
                else:
                    dati = [0] * 128 + [1, 0] * 63 + [1, 1]
                parole = list(map(str, dati))
                atteso = " ".join(parole[128:]) + "\n"
                for canale in ("argomenti", "tastiera"):
                    with self.subTest(tipo=tipo, canale=canale):
                        argomenti = parole if canale == "argomenti" else []
                        ingresso = "" if argomenti else " ".join(parole) + "\n"
                        r = subprocess.run([eseguibile, *argomenti], input=ingresso, text=True,
                                           capture_output=True, timeout=10)
                        self.assertEqual((r.returncode, r.stdout), (0, atteso), r.stderr)
                parole[-1] = "2" if tipo == "Logico" else str(MASSIMO + 1)
                r = subprocess.run([eseguibile, *parole], capture_output=True, timeout=5)
                self.assertEqual((r.returncode, r.stdout), (65, b""))

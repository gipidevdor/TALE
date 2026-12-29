# SPDX-License-Identifier: Apache-2.0
"""Solo il programma riscontrato e firmato può sostituire la destinazione."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tale.comando import pubblica
from tale.modello import leggi
from tale.nativo import immagine


def trasla(passo):
    return immagine(leggi(f"""pubblica funzione trasla(lato: Intero) restituisce Intero
    richiede {{ lato >= 0 e lato <= 100 }}
    garantisce {{ risultato == lato + {passo} }}
{{ lato + {passo} }}
"""))


@unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64",
                     "richiede macOS su Apple Silicon")
class Firma(unittest.TestCase):
    def setUp(self):
        cartella = tempfile.TemporaryDirectory()
        self.addCleanup(cartella.cleanup)
        self.uscita = Path(cartella.name) / "trasla"
        self.uscita.write_bytes(b"precedente")
        self.dati = trasla(1)

    def test_sostituzione_con_eseguibile_firmato(self):
        pubblica(self.uscita, self.dati, eseguibile=True)
        subprocess.run(["/usr/bin/codesign", "--verify", "--strict", self.uscita],
                       check=True, timeout=10)
        self.assertEqual(subprocess.check_output([self.uscita, "5"], timeout=5), b"6\n")

    def rifiuta(self, azione, diagnosi):
        with patch("tale.comando.subprocess.run", side_effect=azione):
            with self.assertRaisesRegex(ValueError, diagnosi):
                pubblica(self.uscita, self.dati, eseguibile=True)
        self.assertEqual(self.uscita.read_bytes(), b"precedente")
        self.assertEqual(list(self.uscita.parent.iterdir()), [self.uscita])

    def test_firma_fallita(self):
        esegui = subprocess.run

        def interrompi(comando, **opzioni):
            if "--sign" in comando:
                Path(comando[-1]).unlink()
            return esegui(comando, **opzioni)

        self.rifiuta(interrompi, "firma locale")

    def test_firma_valida_di_un_altro_calcolo(self):
        # L'immagine sostituita supera davvero entrambi i comandi di codesign.
        esegui = subprocess.run
        diversa = trasla(2)
        self.assertNotEqual(self.dati, diversa)

        def sostituisci(comando, **opzioni):
            esito = esegui(comando, **opzioni)
            if "--sign" in comando:
                self.assertEqual(esito.returncode, 0, esito.stderr)
                altro = Path(comando[-1]).with_name("altro")
                altro.write_bytes(diversa)
                altro.chmod(0o755)
                esegui([*comando[:-1], str(altro)], check=True, **opzioni)
                altro.replace(comando[-1])
            return esito

        self.rifiuta(sostituisci, "Mach-O")

    def test_alterazione_dopo_la_verifica_della_firma(self):
        esegui = subprocess.run

        def altera(comando, **opzioni):
            esito = esegui(comando, **opzioni)
            if "--verify" in comando:
                self.assertEqual(esito.returncode, 0, esito.stderr)
                with Path(comando[-1]).open("r+b") as pronto:
                    pronto.write(b"\0")
            return esito

        self.rifiuta(altera, "Mach-O")

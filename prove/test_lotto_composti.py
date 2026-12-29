# SPDX-License-Identifier: Apache-2.0
"""Lotti composti, dal testo alla firma binaria e al processo persistente."""

import io
import platform
import struct
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tale.canale import Canale, LIMITE_BYTE
from tale.lotto import leggi_lotto, stampa


RADICE = Path(__file__).resolve().parents[1]
ESITO = RADICE / "esempi/esito.tale"
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"
CAMPI = """struttura Quaterna { a: Intero, b: Intero, c: Intero, d: Intero }
pubblica funzione scegli(q: Quaterna, altro: Intero) restituisce Quaterna
    garantisce { risultato.a == altro }
    garantisce { risultato.b == q.c }
    garantisce { risultato.c == q.b }
    garantisce { risultato.d == q.a }
{ Quaterna { a: altro, b: q.c, c: q.b, d: q.a } }
"""


class LottoComposti(unittest.TestCase):
    def test_protocollo_conteggio_e_dimensioni(self):
        for ingressi, uscite in [(1, 3), (3, 1), (256, 128)]:
            with self.subTest(ingressi=ingressi, uscite=uscite):
                testo = (" ".join(["-9223372036854775808"] * ingressi) + "\n") * 3
                dati = leggi_lotto(io.BytesIO(testo.encode()), ingressi, aggregati=True, uscite=uscite)
                self.assertEqual(dati, struct.pack("<q", -(1 << 63)) * (3 * ingressi))
                canale = Canale("prova", ingressi=ingressi, uscite=uscite)
                with patch.object(canale, "processo", object()), patch.object(canale, "richiesta") as scambio:
                    canale.esegui(dati)
                    scambio.assert_called_once_with(dati, 3 * uscite * 8, numero=3)
                    with self.assertRaisesRegex(ValueError, "completa"):
                        canale.esegui(dati[:-1])

    def test_limite_di_uscita_e_di_ingresso(self):
        self.assertEqual(LIMITE_BYTE, 16 * 1024 * 1024)
        canale = Canale("prova", ingressi=1, uscite=128)
        with patch.object(canale, "processo", object()), patch.object(canale, "richiesta") as scambio:
            with self.assertRaisesRegex(ValueError, "16 MiB"):
                canale.esegui(bytes(8 * (16384 + 1)))
            scambio.assert_not_called()
        # Con una sola parola in ingresso è il risultato a esaurire lo spazio.
        with self.assertRaisesRegex(ValueError, "Riga 16385"):
            leggi_lotto(io.BytesIO(b"0\n" * 16385), 1, aggregati=True, uscite=128)
        for dati, motivo in [(b"1 0\n2 1\n", "Riga 2"), (b"1 0\n1 -9223372036854775809", "parola 2"),
                             (b"1 0\n+3 0", "parola 1"), (b"1 0\n2", "attesi 2")]:
            with self.subTest(dati=dati), self.assertRaisesRegex(ValueError, motivo):
                leggi_lotto(io.BytesIO(dati), 2, aggregati=True, limite=1 if motivo == "Riga 2" else 2)

    def test_stampa_righe_intere_a_cavallo_del_blocco(self):
        uscita = io.StringIO()
        with redirect_stdout(uscita):
            stampa(struct.pack("<qqq", -10, 23, 9) * 3000, 3)
        self.assertEqual(uscita.getvalue(), "-10 23 9\n" * 3000)

    def esegui(self, sorgente, dati, *altri, codice=0):
        opzioni = ["--compila", "--lotto", "-"]
        for file in altri:
            opzioni.extend(["--lotto", file])
        esito = subprocess.run([RADICE / "talec", sorgente, *opzioni], input=dati, text=True,
                               capture_output=True, timeout=30)
        self.assertEqual(esito.returncode, codice, esito.stderr)
        self.assertNotIn("Traceback", esito.stderr)
        if codice:
            self.assertEqual(esito.stdout, "")
        return esito

    @unittest.skipUnless(NATIVO, "serve un Mac arm64")
    def test_riuso_e_dominio(self):
        with tempfile.TemporaryDirectory() as cartella:
            altro = Path(cartella) / "altro.txt"
            dati = "0 1\n0 0\n"
            altro.write_text("-100 1\n100 1\n", encoding="utf-8")
            esito = self.esegui(ESITO, dati, altro)
            self.assertEqual(esito.stdout, "0 0\n1 0\n0 -100\n0 100\n")
            self.assertIn("CPU ARM64", esito.stderr)
            for nome in ("NEON", "Metal", "Core ML"):
                self.assertNotIn(nome, esito.stderr)
            for riga in ("0 2", "101 1", "3 0 1", "0 +1", "0 9223372036854775808"):
                altro.write_text("-100 1\n" + riga + "\n", encoding="utf-8")
                with self.subTest(riga=riga):
                    errore = self.esegui(ESITO, dati, altro, codice=1)
                    self.assertIn("Lotto 2", errore.stderr)
                    self.assertIn("riga 2", errore.stderr.lower())
            altro.write_text("0 1\n", encoding="utf-8")
            self.assertIn("stessa dimensione", self.esegui(ESITO, dati, altro, codice=1).stderr)
            self.assertEqual(self.esegui(ESITO, "").stdout, "")

    @unittest.skipUnless(NATIVO, "serve un Mac arm64")
    def test_cinque_ingressi_e_quattro_uscite(self):
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "scelta.tale"
            fonte.write_text(CAMPI, encoding="utf-8")
            dati = "-9223372036854775808 22 33 44 9223372036854775807\n"
            atteso = "9223372036854775807 33 22 -9223372036854775808\n"
            self.assertEqual(self.esegui(fonte, dati * 1027).stdout, atteso * 1027)

    @unittest.skipUnless(NATIVO, "serve un Mac arm64")
    def test_errore_dopo_un_blocco_completo(self):
        dati = "1 1\n" * 1024 + "1 2\n" + "0 1\n" * 1024
        errore = self.esegui(ESITO, dati, codice=1)
        self.assertIn("riga 1025", errore.stderr.lower())

# SPDX-License-Identifier: Apache-2.0
"""Dal testo ai lotti, una fase è interpretata secondo il padre che la scrive."""

import io
from pathlib import Path
import platform
import struct
import subprocess
import sys
import unittest

from prove.test_firme_native import MISTA, delega
from prove.test_riscontro_firme import mista
from tale.dimostra import ErroreProva, dimostra
from tale.interprete import interpreta
from tale.lotto import leggi_lotto
from tale.modello import Errore, leggi
from tale.nativo import _prepara


RADICE = Path(__file__).resolve().parents[1]
BILANCIO = RADICE / "esempi/bilancio.tale"
FONTE = BILANCIO.read_text(encoding="utf-8")
MAC = sys.platform == "darwin" and platform.machine() == "arm64"


def esegui(programma, righe):
    dati = leggi_lotto(io.BytesIO(righe), len(programma.parametri), aggregati=programma.aggregati)
    return [dato for dato, in struct.iter_unpack("<q", interpreta(programma, [dati]))]


class FirmeMiste(unittest.TestCase):
    def test_il_padre_riconosce_la_propria_firma_al_ritorno(self):
        programma = leggi(FONTE)
        dimostra(programma)
        self.assertEqual(programma.sospese.cornice, 48)
        self.assertEqual(esegui(programma, b"0 19 8 3 2\n1 19 8 3 2\n2 19 8 3 2\n10001 19 8 3 2"),
                         [19, 22, 25, 30022])
        self.assertEqual(esegui(leggi(MISTA), b"1\n3\n8\n15"), [1, 3, 8, 15])

    def test_la_firma_della_cima_precede_la_lettura_dei_parametri(self):
        programma = leggi(mista(256, 28))
        # Il ritorno attraverso il membro unario non può usare il passo
        # della funzione con 256 parametri per recuperare gli esiti.
        dati = " ".join(["2", *map(str, range(1, 256))])
        self.assertEqual(esegui(programma, dati.encode("ascii")), [0])
        self.assertEqual(esegui(leggi(delega(256)), dati.replace(" 255", " 45").encode("ascii")), [45])

    def test_ogni_arco_richiede_la_firma_del_destinatario(self):
        for prima, dopo, causa in [
            ("residuo(periodi - 1, netto)", "residuo(periodi - 1)", "due argomenti"),
            ("bilancio(restanti - 1, 0, importo, 0, 0)", "bilancio(restanti - 1, 0)", "5 argomenti"),
        ]:
            with self.subTest(dopo=dopo), self.assertRaisesRegex(Errore, causa):
                leggi(FONTE.replace(prima, dopo))
        for prima, dopo in (("periodi - 1", "periodi"), ("restanti - 1", "restanti")):
            with self.subTest(origine=prima), self.assertRaisesRegex(ErroreProva, "non decrescente"):
                dimostra(leggi(FONTE.replace(prima, dopo)))

    def test_la_funzione_ordinaria_passa_tutti_i_dati_alla_privata(self):
        testo = """
pubblica funzione scegli(a: Intero, b: Intero, c: Intero, d: Intero, f: Intero, g: Intero) restituisce Intero
    garantisce { risultato == g }
{ ultima(f, d, c, b, a, g) }

funzione ultima(u: Intero, v: Intero, w: Intero, x: Intero, y: Intero, z: Intero) restituisce Intero
    garantisce { risultato == z }
{ z }
"""
        programma = leggi(testo)
        dimostra(programma)
        _prepara(programma)
        self.assertEqual(esegui(programma, b"1 2 3 4 5 6\n-1 0 0 0 7 9"), [6, 9])

    def test_il_formato_con_tipi_rispetta_le_parole_dopo_espansione(self):
        testo = """
struttura Quota { dato: Intero }

pubblica funzione scegli(primo: Quota, secondo: Intero, terzo: Intero, quarto: Intero, quinto: Intero) restituisce Intero
    garantisce { risultato == quinto }
{ ultimo[Intero](primo.dato, secondo, terzo, quarto, quinto) }

funzione ultimo[T](a: T, b: T, c: T, d: T, f: T) restituisce T
    garantisce { risultato == f }
{ f }
"""
        programma = leggi(testo)
        dimostra(programma)
        _prepara(programma)
        self.assertEqual(esegui(programma, b"1 2 3 4 5"), [5])
        campi = ", ".join(f"dato{i}: Intero" for i in range(52))
        parametri = ", ".join(f"x{i}: Quota" for i in range(5))
        fonte = f"""
struttura Quota {{ {campi} }}
pubblica funzione scegli({parametri}) restituisce Intero
    garantisce {{ risultato == x4.dato51 }}
{{ x4.dato51 }}
"""
        with self.assertRaisesRegex(Errore, "256 parole"):
            leggi(fonte)

    def test_i_nodi_di_calcolo_restano_limitati_anche_nelle_firme_estese(self):
        dati = ", ".join(f"p{i}: Intero" for i in range(256))
        espressione = " + ".join(["p0"] * 21)
        # I legami raddoppiano il numero di nodi, anche quando il lettore
        # condivide materialmente i due sottoalberi.
        corpo = f"sia riga = {espressione}\nsia blocco = riga + riga\nsia blocchi = blocco + blocco\nblocchi + blocchi"
        fonte = f"""pubblica funzione prova({dati}) restituisce Intero
            garantisce {{ risultato == p0 }}
        {{ {corpo} }}
        """
        with self.assertRaisesRegex(Errore, "256 nodi"):
            leggi(fonte)

    @unittest.skipUnless(MAC, "macOS arm64")
    def test_lotto_con_cinque_colonne_incluso_il_rifiuto_atomico(self):
        for modo in ("--interpreta", "--compila"):
            for extra, codice, risultato in [("", 0, "110\n125\n"), ("1 2 3 4\n", 1, ""),
                                               ("1 2 3 4 5\n", 1, "")]:
                with self.subTest(modo=modo, extra=extra):
                    prova = subprocess.run(["./talec", BILANCIO, modo, "--lotto", "-"], cwd=RADICE,
                                           input="2 100 8 2 1\n5 100 8 2 1\n" + extra,
                                           text=True, capture_output=True, timeout=30)
                    self.assertEqual((prova.returncode, prova.stdout), (codice, risultato), prova.stderr)

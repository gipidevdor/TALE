# SPDX-License-Identifier: Apache-2.0
"""Funzioni con parametri distinti e più risultati in attesa per ciascun padre."""

from pathlib import Path
import struct
import unittest
from unittest.mock import patch

from tale.dimostra import ErroreProva, dimostra
from tale.interprete import interpreta
from tale.modello import Errore, leggi


ESEMPI = Path(__file__).resolve().parents[1] / "esempi"
ALTERNANZA = (ESEMPI / "andata.tale").read_text(encoding="utf-8")
TRE = (ESEMPI / "tribonacci.tale").read_text(encoding="utf-8")


def valori(programma, *ingressi):
    dati = b"".join(struct.pack("<qq", n, 0) for n in ingressi)
    return [v for v, in struct.iter_unpack("<q", interpreta(programma, [dati]))]


class Gruppi(unittest.TestCase):
    def test_il_ritorno_ripristina_il_chiamante(self):
        programma = leggi(ALTERNANZA)
        dimostra(programma)
        self.assertEqual(valori(programma, 0, 1, 2, 10001), [0, 1, 2, 10001])
        attesi = [0, 1, 2]
        for _ in range(8):
            attesi.append(sum(attesi[-3:]))
        self.assertEqual(valori(leggi(TRE), *range(11)), attesi)

    def test_cinque_risultati_con_due_destinazioni(self):
        testo = ALTERNANZA.replace("1 - ritorno(n - 1)",
            "1 - ritorno(n - 1) + (andata(n - 1) + ritorno(n - 1)) "
            "- (ritorno(n - 1) + andata(n - 1))")
        programma = leggi(testo)
        dimostra(programma)
        self.assertEqual(programma.sospese.cornice, 48)
        self.assertEqual(valori(programma, 1, 2, 4, 6), [1, 2, 4, 6])
        with patch("tale.interprete.mmap.mmap") as riserva:
            with self.assertRaisesRegex(ValueError, "memoria"):
                valori(programma, (2**63 - 1) // 48)
            riserva.assert_not_called()

    def test_tre_membri_in_ordine_diverso_dalle_chiamate(self):
        testo = ALTERNANZA.replace("-andata(m - 1) - 1", "-ponte(m - 1) - 1")
        ponte = """
funzione ponte(k: Intero) restituisce Intero
    richiede { k >= 0 }
    diminuisce { k }
    garantisce { risultato == k }
{
    se k == 0 { 0 } altrimenti { andata(k - 1) + 1 }
}
"""
        programma = leggi(ponte + testo)
        dimostra(programma)
        self.assertEqual(valori(programma, 0, 1, 2, 3, 1000), [0, 1, 2, 3, 1000])

    def test_ingresso_privato_scelto_dal_corpo(self):
        testo = (ESEMPI / "percorso.tale").read_text(encoding="utf-8")
        testo = testo.replace("andata(passi)", "ritorno(passi)").replace(
            "risultato == passi", "risultato == -passi")
        programma = leggi(testo)
        dimostra(programma)
        self.assertEqual(programma.sospese.ingresso, "ritorno")
        self.assertEqual(valori(programma, 0, 1, 2, 13), [0, -1, -2, -13])
        with self.assertRaisesRegex(ValueError, "percorso"):
            valori(programma, 1000001)
        with self.assertRaisesRegex(ErroreProva, "Precondizione di ritorno"):
            dimostra(leggi(testo.replace("ritorno(passi)", "ritorno(passi - 1)")))

    def test_ogni_arco_ha_una_misura_e_una_firma(self):
        for prima, dopo, causa in [
            ("diminuisce { m }", "", "ciclica"),
            ("ritorno(n - 1)", "ritorno(n - 1, n)", "un argomento"),
        ]:
            with self.subTest(dopo=dopo), self.assertRaisesRegex(Errore, causa):
                leggi(ALTERNANZA.replace(prima, dopo))

    def test_la_misura_del_destinatario_deve_scendere(self):
        for prima, dopo in [
            ("andata(m - 1)", "andata(m)"),
            ("diminuisce { m }", "diminuisce { m + 1 }"),
        ]:
            with self.subTest(dopo=dopo), self.assertRaisesRegex(ErroreProva, "non decrescente"):
                dimostra(leggi(ALTERNANZA.replace(prima, dopo)))

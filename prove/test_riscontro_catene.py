# SPDX-License-Identifier: Apache-2.0
"""Le guardie sull'ingresso e il trasferimento della coda si riconoscono dai byte."""

from pathlib import Path
from struct import iter_unpack, pack_into
import subprocess
import unittest
from unittest.mock import patch

from tale import catena_nativa, nativo, riscontro_catene
from tale.dimostra import ErroreProva, dimostra
from tale.modello import leggi
from tale.riscontro import testo_immagine


CONTA = (Path(__file__).resolve().parents[1] / "esempi/conta.tale").read_text(encoding="utf-8")


class RiscontroCatene(unittest.TestCase):
    def test_senza_testa_il_passo_non_legge_altri_argomenti(self):
        programma = leggi("""
variante Naturale { Zero, Successore(Naturale) }
pubblica funzione somma(numero: Naturale, totale: Intero) restituisce Intero
    richiede { totale <= 9223372036854775807 - lunghezza(numero) }
    garantisce { risultato == totale + lunghezza(numero) }
{
    esamina numero {
        caso Zero { totale }
        caso Successore(prima) { somma(prima, totale + 1) }
    }
}
""")
        dimostra(programma)
        dati = testo_immagine(catena_nativa.prepara_catena(programma.catena)[0])
        parole = [p for p, in iter_unpack("<I", dati)]
        ripresa = parole.index(0xF100031F) + 2
        # La prima istruzione del passo va eseguita prima di ridurre il contatore.
        with self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
            alterati = bytearray(dati)
            pack_into("<I", alterati, ripresa * 4, parole[ripresa] + 1)
            riscontro_catene.controlla_catena(alterati, programma.catena)

    def test_scambi_e_ripresa_indebita(self):
        programma = leggi(CONTA.replace("totale + 1", "totale + (lunghezza(dati) - lunghezza(dati)) + 1"))
        dimostra(programma)
        catena = programma.catena
        testo = testo_immagine(catena_nativa.prepara_catena(catena)[0])
        parole = [p for p, in iter_unpack("<I", testo)]
        successivo = parole.index(0xAB1A02FF)
        termine = parole.index(0xAB1A02FF, successivo + 1)
        alterazioni = [
            ("lettura oltre argv", parole.index(0xF84086D4), 0xF84086D4 + (8 << 12)),
            ("contatore fermo", parole.index(0xF10006F7), 0xF10002F7),
            ("cursore fermo", parole.index(0x38401688), 0x39400288),
            ("accumulatore iniziale saltato", 0, 0x92800018),
            ("misura da testa", parole.index(0xAA1803E0), 0xAA1303E0),
            ("nessun consumo", parole.index(0xD1000718), 0xD1000318),
            ("nodo mancante", successivo + 1, parole[successivo + 1] ^ 1),
            ("nodo ulteriore", termine + 1, parole[termine + 1] ^ 1),
            ("argv senza controllo", successivo + 3, parole[successivo + 3] ^ 1),
            ("ripresa senza separatore", successivo + 4, parole[successivo + 4] + 1),
            ("stampa fuori pila", parole.index(0x91007FE1), 0x910083E1),
        ]
        completa = nativo._Codice.completa
        for caso, posizione, nuova in alterazioni:
            def altera(codice):
                dati = bytearray(completa(codice))
                self.assertEqual(dati, testo)
                pack_into("<I", dati, posizione * 4, nuova)
                return bytes(dati)

            with self.subTest(caso=caso), patch.object(nativo._Codice, "completa", altera):
                with self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                    catena_nativa.prepara_catena(catena)

    def test_piano_e_rifiuto_se_la_prova_manca(self):
        catena = leggi(CONTA).catena
        _, modello = catena_nativa.prepara_catena(catena)
        risposte = subprocess.check_output(["z3", "-in", "-smt2"], input=modello, text=True, timeout=10)
        self.assertIn("Pila massima: 64 byte", modello)
        self.assertIn("(define-fun x22", modello)
        self.assertEqual(risposte.splitlines(), ["unsat"] * modello.count("(check-sat)"))
        with patch.object(riscontro_catene, "_risolvi", return_value="unknown"):
            with self.assertRaisesRegex(ErroreProva, "inconclusa"):
                catena_nativa.prepara_catena(catena)

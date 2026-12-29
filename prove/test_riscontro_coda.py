# SPDX-License-Identifier: Apache-2.0
"""Al rientro la pila, la guardia e i parametri devono essere quelli dimostrati."""

from dataclasses import replace
from struct import iter_unpack, pack_into
import unittest
from unittest.mock import patch

from tale import lotto_nativo, nativo, registri
from tale.dimostra import ErroreProva, dimostra
from tale.modello import leggi
from tale.riscontro import testo_immagine


SCAMBIO = """
pubblica funzione ordina(a: Intero, b: Intero) restituisce Intero
    richiede { a >= 0 e b >= 0 }
    diminuisce { a }
    garantisce { risultato <= a e risultato <= b }
{ se a > b { ordina(b, a) } altrimenti { a } }
"""

CONTO = """
funzione sposta(n: Intero, totale: Intero) restituisce Intero
    richiede { n >= 0 e totale >= 0 e totale <= 10000000 - n }
    diminuisce { n }
    garantisce { risultato == n + totale }
{ se n == 0 { totale } altrimenti { sposta(n - 1, totale + 1) } }

pubblica funzione conta(n: Intero) restituisce Intero
    richiede { n >= 0 e n <= 10000000 }
    garantisce { risultato == n }
{ sposta(n, 0) }
"""


class RiscontroCoda(unittest.TestCase):
    def test_accumulatore_privato_e_due_depositi(self):
        programma = leggi(CONTO.replace("sposta(n - 1, totale + 1)", "sposta(n - 1, totale) + 1"))
        dimostra(programma)
        immagine, _, piano = nativo._prepara(programma)
        self.assertIn("; Pila massima: 96 byte", piano)
        self.assertIn(registri.verifica_accumulazione(), piano)
        dati = testo_immagine(immagine)
        parole = [p for p, in iter_unpack("<I", dati)]
        terzo = parole.index(0xAA0203F6)
        inizio = parole.index(0xD2800016)
        alterazioni = [
            ("salva x21 anziché x22", inizio - 1, 0xA9BF7FF5),
            ("parte da uno", inizio, 0xD2800036),
            ("carica da x1", terzo - 5, 0xAA0103E2),
            ("inverte i parametri", terzo - 4, 0xF84107E0),
            ("lascia viva una cella", terzo - 3, 0xF94003E0),
            ("perde il terzo", terzo, 0xAA0103F6),
            ("azzera a ogni giro", terzo + 1, parole[terzo + 1] - 1),
            ("ripristina x21", parole.index(0xA8C17FF6), 0xA8C17FF5),
        ]
        completa = nativo._Codice.completa
        for caso, posizione, nuova in alterazioni:
            def altera(codice):
                testo = bytearray(completa(codice))
                self.assertEqual(testo, dati)
                pack_into("<I", testo, posizione * 4, nuova)
                return bytes(testo)

            with self.subTest(caso=caso), patch.object(nativo._Codice, "completa", altera):
                with self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                    nativo.immagine(programma)

        # L'immagine e l'albero trasformato concordano sullo stesso errore.
        privata, = programma.funzioni
        scorretto = replace(privata.accumulazione, iniziale=1)
        with self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
            nativo.immagine(replace(programma, funzioni=(replace(privata, accumulazione=scorretto),)))

    def test_prova_dei_depositi_alterata(self):
        modello = registri.verifica_accumulazione()
        for origine, modifica in (("(select memoria seconda)", "(select memoria prima)"),
                                  ("(store dati corpo x22)", "(store dati sp x22)"),
                                  ("(piu16 dopo_uno)", "dopo_uno")):
            alterato = modello.replace(origine, modifica)
            self.assertNotEqual(alterato, modello)
            with self.subTest(modifica=modifica), patch.object(registri, "_ACCUMULAZIONE", alterato):
                with self.assertRaises(ErroreProva):
                    registri.verifica_accumulazione()
        with patch.object(registri, "_risolvi", return_value="unknown"):
            with self.assertRaisesRegex(ErroreProva, "inconclusa"):
                registri.verifica_accumulazione()

    def test_ripresa_e_parametri(self):
        completa = nativo._Codice.completa
        for fonte, massimo in ((SCAMBIO, 16), (CONTO, 64)):
            programma = leggi(fonte)
            dimostra(programma)
            self.assertIn(f"; Pila massima: {massimo} byte", nativo._prepara(programma)[2])
            for genera in (nativo.immagine, lotto_nativo.immagine_lotto):
                testo = testo_immagine(genera(programma))
                parole = [p for p, in iter_unpack("<I", testo)]
                # L'ingresso privato assegna gli stessi registri. Solo la
                # ripresa è seguita da un salto diretto verso il corpo.
                salto, = [i for i in range(2, len(parole))
                          if parole[i-2:i] == [0xAA0003F3, 0xAA0103F5] and parole[i] >> 26 == 5]
                alterazioni = [
                    ("scavalca la guardia", salto, parole[salto] + 1),
                    ("ripete il prologo", salto, parole[salto] - 1),
                    ("perde il ritorno", salto, parole[salto] | 1 << 31),
                    ("primo da x1", salto - 2, 0xAA0103F3),
                    ("secondo da x0", salto - 1, 0xAA0003F5),
                ]
                if fonte == CONTO:
                    # Anche il mancato ripristino di 16 byte accumulerebbe
                    # una nuova cella a ogni iterazione.
                    alterazioni.append(("pila non ripristinata", salto - 3, 0xF94003E0))
                else:
                    alterazioni.append(("perde il vecchio a", salto - 3, 0xAA1503E1))
                for caso, indice, nuova in alterazioni:
                    def altera(codice):
                        dati = bytearray(completa(codice))
                        self.assertEqual(dati, testo)
                        pack_into("<I", dati, indice * 4, nuova)
                        return bytes(dati)

                    with self.subTest(caso=caso, formato=genera.__name__, funzione=programma.nome):
                        with patch.object(nativo._Codice, "completa", altera):
                            with self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                                genera(programma)

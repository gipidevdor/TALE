# SPDX-License-Identifier: Apache-2.0
"""Il lettore conserva la condivisione e controlla ogni indirizzo dell'arena."""

import platform
import sys
import unittest
from struct import Struct
from unittest.mock import patch

from tale.canale import Canale
from tale.comando import strumenti
from tale.modello import leggi


NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"
CELLA = Struct("<4q")
DOPPIO = """pubblica funzione doppio(x: Intero) restituisce Intero
    richiede { -10 <= x e x <= 10 }
    garantisce { risultato == 2 * (x + 1) }
{
    sia y = x + 1
    y + y
}
"""
LIMITE = """pubblica funzione limite(x: Intero) restituisce Intero
    richiede { x > -9223372036854775808 }
    garantisce { risultato == -x }
{ -x }
"""


@unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
class ArenaLettore(unittest.TestCase):
    def test_il_lettore_conserva_figli_condivisi_valori_e_coordinate(self):
        richieste = []
        esegui = Canale.esegui

        def osserva(canale, dati):
            risposta = esegui(canale, dati)
            if canale.percorso.name == "arena":
                richieste.append(len(dati))
            return risposta

        with strumenti() as (scansiona, _), patch.object(Canale, "esegui", osserva):
            for testo in (DOPPIO, LIMITE):
                with self.subTest(sorgente=testo.splitlines()[0]):
                    richieste.clear()
                    primo = leggi(testo)
                    nativo = leggi(testo, scansiona=scansiona)
                    self.assertTrue(richieste)
                    self.assertEqual(primo, nativo)
                    if testo == DOPPIO:
                        sinistro, destro = nativo.corpo.argomenti
                        self.assertIs(sinistro, destro)
                        self.assertEqual((sinistro.op, sinistro.riga, sinistro.colonna), ("+", 5, 15))
                        uno = sinistro.argomenti[1]
                        self.assertEqual((uno.valore, uno.riga, uno.colonna), (1, 5, 17))
                    else:
                        minimo = nativo.richiede.argomenti[1]
                        self.assertEqual((minimo.op, minimo.valore, minimo.riga, minimo.colonna),
                                         ("numero", -(1 << 63), 2, 20))
                        self.assertEqual((nativo.corpo.op, nativo.corpo.riga, nativo.corpo.colonna),
                                         ("neg", 4, 3))

    def test_espansioni_di_predicati_su_piu_nastri(self):
        righe = ["predicato p0(x: Intero) { x == x }"]
        for i in range(1, 7):
            righe.append(f"predicato p{i}(x: Intero) {{ p{i-1}(x) e p{i-1}(x) }}")
        righe.extend(f"predicato p{i}(x: Intero) {{ p6(x) }}" for i in range(7, 183))
        righe.append("pubblica funzione prova(x: Intero) restituisce Intero "
                     "garantisce { p182(x) } { x }")
        testo = "\n".join(righe)
        with strumenti() as (scansiona, _):
            self.assertEqual(leggi(testo, scansiona=scansiona), leggi(testo))

    def test_richiesta_alterata_ferma_il_lettore_prima_dell_allocazione(self):
        with strumenti() as (scansiona, _):
            prepara = scansiona.richieste

            def altera(eventi):
                comandi = prepara(eventi)
                celle = list(CELLA.iter_unpack(comandi))
                nodo = next(i for i, c in enumerate(celle) if c[3] >= 2)
                if campo == "lunghezza":
                    return comandi[:-1]
                if campo == "figlio":
                    # Scambia due figli entrambi validi della stessa operazione.
                    self.assertNotEqual(celle[nodo + 1], celle[nodo + 2])
                    celle[nodo + 1], celle[nodo + 2] = celle[nodo + 2], celle[nodo + 1]
                else:
                    indice = 0 if campo == "conteggio" else nodo
                    parole = list(celle[indice])
                    parole[parola] ^= 1
                    celle[indice] = tuple(parole)
                return b"".join(CELLA.pack(*cella) for cella in celle)

            for campo, parola in (("lunghezza", 0), ("conteggio", 0), ("codice", 0), ("dato", 1),
                                  ("posizione", 2), ("arità", 3), ("figlio", 1)):
                with self.subTest(campo=campo), patch.object(scansiona, "richieste", altera), \
                        patch.object(scansiona, "arena") as alloca:
                    with self.assertRaisesRegex(ValueError, "arena"):
                        leggi(DOPPIO, scansiona=scansiona)
                    alloca.assert_not_called()

    def test_una_sola_parola_alterata_blocca_la_lettura(self):
        esegui = Canale.esegui

        def altera(canale, dati):
            risposta = esegui(canale, dati)
            if canale.percorso.name != "arena":
                return risposta
            celle = list(CELLA.iter_unpack(risposta))
            nodi, archi, n, _ = celle[0]
            radice = len(celle) - nodi
            if campo == "conteggio":
                indice, parola, nuovo = 0, 0, nodi + 1
            elif campo == "comando":
                indice, parola, nuovo = 1, 1, celle[1][1] ^ 1
            elif campo == "valore":
                indice, parola, nuovo = len(celle) - 1, 1, celle[-1][1] ^ 1
            elif campo in ("riga", "colonna"):
                incremento = 1 << 32 if campo == "riga" else 1
                indice, parola, nuovo = radice, 2, celle[radice][2] + incremento
            elif archi < 2:
                return risposta
            elif campo == "figlio":
                indice, parola, nuovo = n + 1, 0, radice
            elif campo == "seguito":
                indice, parola, nuovo = n + 1, 1, 0
            else:
                indice, parola, nuovo = radice, 3, 0
            cella = list(celle[indice])
            self.assertNotEqual(cella[parola], nuovo)
            cella[parola] = nuovo
            alterata = bytearray(risposta)
            CELLA.pack_into(alterata, indice * CELLA.size, *cella)
            return bytes(alterata)

        with strumenti() as (scansiona, _):
            self.assertEqual(leggi(DOPPIO, scansiona=scansiona), leggi(DOPPIO))
            for campo in ("conteggio", "comando", "valore", "riga", "colonna", "figlio", "seguito", "radice"):
                with self.subTest(campo=campo), patch.object(Canale, "esegui", altera):
                    with self.assertRaisesRegex(ValueError, "arena"):
                        leggi(DOPPIO, scansiona=scansiona)

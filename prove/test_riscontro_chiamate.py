# SPDX-License-Identifier: Apache-2.0
"""Un bersaglio valido per la macchina può violare il contratto della chiamata."""

import unittest
from struct import iter_unpack, pack_into
from unittest.mock import patch

from tale import nativo
from tale.modello import leggi


FONTE = """
funzione primo(x: Intero, y: Intero) restituisce Intero
    garantisce { risultato == x }
{ x }

funzione secondo(x: Intero, y: Intero) restituisce Intero
    garantisce { risultato == y }
{ y }

funzione scambia(x: Intero, y: Intero) restituisce Intero
    garantisce { risultato == y }
{ primo(y, x) }

pubblica funzione scegli(a: Intero, b: Intero) restituisce Intero
    garantisce { risultato == b }
{ se a < b { scambia(a, b) } altrimenti { secondo(a, b) } }
"""


class RiscontroChiamate(unittest.TestCase):
    def test_destinazione_e_ritorno(self):
        programma = leggi(FONTE)
        compone = nativo._macho
        dati = nativo.immagine(programma)
        parole = [p for p, in iter_unpack("<I", dati[nativo._PAGINA:])]
        interna, sinistra, destra = [i for i, p in enumerate(parole) if p >> 26 == 0b100101]

        def devia(origine, altra):
            # Conserva BL e raggiungi l’ingresso di un’altra funzione binaria.
            distanza = (parole[altra] & 0x3FFFFFF) + altra - origine
            return 0x94000000 | (distanza & 0x3FFFFFF)

        alterazioni = (
            ("privata diversa", interna, devia(interna, destra)),
            ("ramo alternativo", destra, devia(destra, interna)),
            ("ritorno perso", sinistra, parole[sinistra] ^ (1 << 31)),  # BL diventa B
            ("argomento scambiato", interna - 1, 0xAA1503E1),  # x1 riceve y invece di x
        )
        for caso, indice, istruzione in alterazioni:
            def altera(codice):
                immagine = bytearray(compone(codice))
                pack_into("<I", immagine, nativo._PAGINA + 4 * indice, istruzione)
                return bytes(immagine)

            with self.subTest(caso=caso), patch.object(nativo, "_macho", altera):
                with self.assertRaisesRegex(ValueError, "incoerente"):
                    nativo.immagine(programma)

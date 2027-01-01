# SPDX-License-Identifier: Apache-2.0
"""Ricorsione reciproca oltre la portata di un salto condizionato ARM64."""

from pathlib import Path
import platform
from struct import unpack_from
import subprocess
import sys
import tempfile
import unittest

from tale.comando import pubblica
from tale.dimostra import _risolvi, dimostra
from tale.modello import leggi
from tale.nativo import _Codice, _EQ, _NE
from tale.riscontro import testo_immagine
from tale.riscontro_sospese import controlla_sospese
from tale.sospese_native import prepara_sospese


NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"


def visite():
    """Un gruppo circolare di 16 funzioni, ciascuna con 54 figli da 128 parole."""
    campi = ", ".join(f"c{i}: Intero" for i in range(126))
    righe = [f"""struttura Campi {{ {campi} }}
variante Dettaglio {{ Vuoto, Dati(Campi) }}
struttura Riga {{ indice: Intero, resto: Dettaglio }}"""]
    # L'albero bilanciato resta entro il limite di profondità del lettore.
    termini = ["tavola(0).indice"] * 54
    while len(termini) > 1:
        coppie = zip(termini[::2], termini[1::2])
        somme = [f"({a} + {b})" for a, b in coppie]
        if len(termini) % 2:
            somme.append(termini[-1])
        termini = somme
    for i in range(16):
        visibilita = "pubblica " if i == 0 else ""
        espressione = termini[0].replace("tavola(0)", f"visita{(i + 1) % 16}(0)")
        righe.append(f"""{visibilita}funzione visita{i}(n: Intero) restituisce Riga
    richiede {{ 0 <= n e n <= 1 }}
    diminuisce {{ n }}
    garantisce {{ risultato.indice == n + 1 }}
{{
    se n == 0 {{ Riga {{ indice: 1, resto: Dettaglio.Vuoto }} }}
    altrimenti {{ Riga {{ indice: {espressione} - 52, resto: Dettaglio.Vuoto }} }}
}}""")
    return "\n".join(righe)


class SaltiEstesi(unittest.TestCase):
    def test_il_secondo_salto_allungato_spinge_il_primo_oltre_il_limite(self):
        massimo = (1 << 18) - 1
        nop = 0xD503201F
        codice = _Codice(estendi=True)
        codice.salta("vicino", _EQ)
        codice.salta("lontano", _NE)
        codice.parole.extend([nop] * (massimo - 2))
        codice.marca("vicino")
        codice.emetti(nop)
        codice.emetti(nop)
        codice.marca("lontano")
        codice.emetti(nop)

        # All'inizio solo il secondo salto eccede di una parola. La B che
        # aggiungiamo si trova anche fra il primo salto e «vicino».
        testo = codice.completa()
        self.assertEqual(unpack_from("<4I", testo),
                         (0x54000041, 0x14040000, 0x54000040, 0x14040000))
        self.assertEqual(codice.etichette, {"vicino": massimo + 2, "lontano": massimo + 4})

    def test_il_gruppo_oltre_un_mebibyte_completa_la_discesa(self):
        programma = leggi(visite())
        piano = programma.sospese
        self.assertEqual(len(piano.gruppo), 16)
        self.assertEqual(piano.cornice, (2 + 54 * 128) * 8)
        formule = dimostra(programma)
        self.assertEqual(formule.count("Misura ricorsiva non decrescente"), 16 * 54)
        immagine, memoria = prepara_sospese(programma)
        self.assertIn(f"{piano.cornice} × (misura iniziale + 1)", memoria)
        self.assertEqual(_risolvi(memoria).splitlines(), ["unsat", "unsat"])
        testo = testo_immagine(immagine)
        self.assertGreater(len(testo), 1 << 20)
        # La condizione inversa scavalca B. La sua destinazione effettiva
        # va misurata dalla seconda parola, oltre i 19 bit di B.cond.
        parole = memoryview(testo).cast("I")
        for esteso in range(len(parole) - 1):
            salto = parole[esteso + 1]
            if (parole[esteso] >> 4 == 0x5400004 and salto >> 26 == 5
                    and 1 << 18 <= (salto & 0x3FFFFFF) < 1 << 25):
                break
        else:
            self.fail("Manca un salto condizionato oltre un MiB.")
        for indice in (esteso, esteso + 1):
            guasto = bytearray(testo)
            guasto[4 * indice] ^= 1
            with self.subTest(parola=indice), self.assertRaises(ValueError):
                controlla_sospese(bytes(guasto), programma)
        if NATIVO:
            self.esegui(immagine)

    def esegui(self, immagine):
        with tempfile.TemporaryDirectory() as cartella:
            eseguibile = Path(cartella) / "visite"
            pubblica(eseguibile, immagine, eseguibile=True)
            for n in (0, 1):
                esito = subprocess.run([eseguibile, str(n)], text=True,
                                       capture_output=True, timeout=30)
                atteso = f"{n + 1}" + " 0" * 127 + "\n"
                self.assertEqual((esito.returncode, esito.stdout), (0, atteso), esito.stderr)

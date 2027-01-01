# SPDX-License-Identifier: Apache-2.0
"""Gli intervalli trasmessi dal nucleo coincidono con le singole letture."""

import platform
import sys
import tempfile
import unittest
from pathlib import Path
from struct import pack, unpack
from unittest.mock import patch

from tale import comando
from tale.canale import Canale
from tale.dimostra import dimostra
from tale.lotto_nativo import immagine_avvio
from tale.moduli import leggi_modulo


RADICE = Path(__file__).resolve().parents[1]
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"


def intervallo(inizio, fine):
    return pack("<HH", inizio, fine - 1)


def segno(inizio, forma):
    return pack("<HH", 65535, 8192 + ord(forma)) + intervallo(inizio, inizio + 1)


def numero(inizio, fine, valore):
    return pack("<I", 65535) + intervallo(inizio, fine) + pack("<q", valore)


class Decodifica(unittest.TestCase):
    def test_rifiuta_ordine_errato_estremi_e_record_troncati(self):
        for corpo in (b"xx", intervallo(1, 3) + intervallo(2, 4), intervallo(1, 6),
                      intervallo(0, 1) * 2, numero(0, 3, 42)[:-4], numero(0, 3, 42)[:4]):
            with self.subTest(corpo=corpo), self.assertRaises(ValueError):
                comando._intervalli(corpo, 5)


@unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
class Intervalli(unittest.TestCase):
    def test_corpi_binari_e_lunghezze(self):
        fonte = RADICE / "compilatore/avvio.tale"
        nucleo, _ = leggi_modulo(fonte, fonte.read_bytes())
        dimostra(nucleo)
        with tempfile.TemporaryDirectory() as cartella:
            binario = Path(cartella) / "avvio"
            comando.pubblica(binario, immagine_avvio(nucleo), eseguibile=True)
            with Canale(binario) as canale:
                # La risposta vuota deve lasciare allineata l'intestazione successiva.
                for dati, atteso in (
                    (b" \t\n// +,-", b""),
                    (b" ;\n+,-", segno(1, ";") + segno(3, "+") + segno(4, ",") + segno(5, "-")),
                    (b"a12=+34", intervallo(0, 3) + segno(3, "=") + numero(4, 7, 34)),
                    (b"9223372036854775808:x", pack("<HH", 65535, 1) + intervallo(0, 19)
                     + segno(19, ":") + intervallo(20, 21)),
                    (b"-9223372036854775808", numero(0, 20, -(1 << 63))),
                    (b"x" * 65536, intervallo(0, 65536)),
                    (b" " * 65535 + b"z", intervallo(65535, 65536)),
                    (b"x " * 32768, b"".join(intervallo(i, i + 1) for i in range(0, 65536, 2))),
                    (b"0 " * 32768, b"".join(numero(i, i + 1, 0) for i in range(0, 65536, 2))),
                ):
                    with self.subTest(lunghezza=len(dati), inizio=dati[:4]):
                        corpo = canale.richiesta(
                            dati, 16 * len(dati), numero=196608 + len(dati), variabile=True,
                        )
                        self.assertEqual(corpo, atteso)

    def test_richiesta_unica_e_riuso_del_documento(self):
        dati = "unità_2 = -007; totale+42".encode()
        vista = dati.replace("à".encode(), b"\xc2\x80")
        scambi = []
        richiesta = Canale.richiesta

        def osserva(canale, dati, attesi, numero=None, variabile=False):
            corpo = richiesta(canale, dati, attesi, numero=numero, variabile=variabile)
            if canale.percorso.name == "avvio":
                scambi.append((dati, attesi, numero, variabile, len(corpo)))
            return corpo

        with comando.strumenti() as (scansiona, _), patch.object(Canale, "richiesta", osserva):
            for _ in range(2):
                with scansiona.sorgente(dati) as leggi:
                    self.assertEqual(leggi.identificatore(0), (0, dati.index(b" ")))
                    self.assertEqual(leggi(dati.index(b"-")), (-7, dati.index(b";")))
                    self.assertEqual(leggi.identificatore(dati.index(b"totale")),
                                     (dati.index(b"totale"), dati.index(b"+")))
                    self.assertEqual(leggi(dati.index(b"+")), (42, len(dati)))
        # Due nomi da quattro byte, due numeri da sedici e due segni da otto.
        # Otto posizioni inclusi i segni adiacenti e otto byte di coda.
        self.assertEqual(scambi, [(vista, 20 * len(dati) + 8, 262144 + len(dati), True, 96)])

    def test_ogni_posizione_anche_interna(self):
        dati = b"a12_3Z?+45//6, _0b -9223372036854775808;9223372036854775808 x"
        with comando.strumenti() as (scansiona, _):
            with scansiona.sorgente(dati) as leggi:
                # Il primo passaggio usa le richieste puntuali. La prima
                # richiesta di un nome costruisce l'indice dell'intera vista.
                def esito(inizio):
                    try:
                        return leggi(inizio)
                    except OverflowError as errore:
                        return OverflowError, errore.fine
                    except ValueError:
                        return ValueError

                puntuali = [esito(i) for i in range(len(dati))]
                self.assertEqual(leggi.identificatore(0), (0, 6))
                # La cifra interna apre un numero. Il trattino basso
                # resta interno e il commento comincia al primo separatore.
                self.assertEqual(leggi(1), (12, 3))
                with self.assertRaises(ValueError):
                    leggi.identificatore(3)
                self.assertEqual(leggi(dati.index(b"+")), (45, dati.index(b"//")))
                for i, atteso in enumerate(puntuali):
                    with self.subTest(inizio=i):
                        self.assertEqual(esito(i), atteso)
                        if chr(dati[i]).isalpha():
                            fine = 6 if i < 6 else i + 1
                            self.assertEqual(leggi.identificatore(i), (i, fine))
                        else:
                            with self.assertRaises(ValueError):
                                leggi.identificatore(i)

# SPDX-License-Identifier: Apache-2.0
"""Lo stesso lettore deve poter alternare documenti ASCII, NFC, NFD e troncati."""

import platform
import sys
import unittest
from unittest.mock import patch
from unicodedata import normalize

from tale import comando
from tale.canale import Canale
from tale.coppie_unicode import coppie
from tale.dimostra import dimostra
from tale.modello import Errore, leggi


SCELTA = """// 𐐀, città e 각
pubblica funzione scegli(quantità: Intero, limite: Intero) restituisce Intero
    garantisce { risultato == quantità o risultato == limite }
{
    sia unità = se quantità < limite { quantità } altrimenti { limite }
    unità
}
"""


class SoloAscii(unittest.TestCase):
    def test_il_tratto_vuoto_e_i_nul_non_richiedono_finestre(self):
        from tale.unicode import decodifica

        for dati in (b"", b"ciao", b"\0\x7f\0"):
            self.assertEqual(decodifica(None, dati), dati.decode("ascii"))


@unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64",
                     "richiede macOS su Apple Silicon")
class EquivalenzaUnicode(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        strumenti = comando.strumenti()
        scansiona, seleziona = strumenti.__enter__()
        cls.scansiona = staticmethod(scansiona)
        cls.seleziona = staticmethod(seleziona)
        cls.addClassCleanup(strumenti.__exit__, None, None, None)

    def test_una_sola_decodifica_per_tratto_e_primo_errore_originale(self):
        richieste = []
        originale = Canale.richiesta

        def osserva(canale, dati, attesi, **opzioni):
            if canale.percorso.name == "utf8":
                richieste.append(len(dati))
            return originale(canale, dati, attesi, **opzioni)

        prefisso = ("è\0è***È " * 120).encode()
        with patch.object(Canale, "richiesta", osserva):
            self.assertEqual(self.scansiona.unicode(prefisso)[0], prefisso.decode())
            # Tre tratti diversi (vuoto, è, È), due separatori e quattro byte.
            self.assertEqual(richieste, [6 * 32])
            for finale in (b"\xe2\x82", b"\xed\xa0\x80", b"\xff"):
                dati = prefisso + finale + b"\x00" + finale
                with self.assertRaises(UnicodeDecodeError) as rifiuto:
                    self.scansiona.unicode(dati)
                self.assertEqual(rifiuto.exception.start, len(prefisso))

    def test_tutte_le_coppie_dirette_contro_il_nastro(self):
        from prove.test_unicode import vista_avvio
        from tale.unicode import Trasduttore

        # Il secondo confronto percorre esplicitamente il ciclo generale
        # su tutti i gruppi separati da una base ASCII di classe zero.
        testo = " ".join("".join(map(chr, coppia)) for coppia in coppie())
        dati = testo.encode()
        atteso = normalize("NFC", testo)
        self.assertEqual(self.scansiona.unicode(dati), (atteso, vista_avvio(dati)))
        prepara = Trasduttore.prepara
        with patch.object(Trasduttore, "prepara", autospec=True, side_effect=prepara) as osserva:
            self.scansiona.unicode(dati + b" ")
        ponte = osserva.call_args.args[0]
        foglie = list(map(ord, normalize("NFD", testo)))
        ponte._carica(foglie)
        self.assertEqual(ponte._normalizza(foglie), list(map(ord, atteso)))

    def test_vista_con_tratti_ascii_variabili(self):
        # Ogni gruppo diventa uno scalare. La coda occupa i byte originali.
        gruppi = (("à", 194), ("a\u0300", 194), ("각", 194), ("각", 194),
                  ("𐐀", 194), ("\u2003", 193), ("٣", 245), ("😃", 192), ("K", 75))
        for distanza in (0, 1, 15, 16, 31, 32, 127, 4096):
            with self.subTest(distanza=distanza):
                spazio = " " * distanza
                testo = spazio.join(gruppo for gruppo, _ in gruppi)
                vista = spazio.encode().join(bytes([testa]) + b"\x80" * (len(gruppo.encode()) - 1)
                                             for gruppo, testa in gruppi)
                self.assertEqual(self.scansiona.unicode(testo.encode()), (normalize("NFC", testo), vista))

    def test_troncamento_prima_di_ascii_e_ripresa(self):
        for prefisso in ("", "à", "à\0𐐀", "a\u0300" + " " * 2048 + "각"):
            for finale in (b"", b" ", b"//", " + città".encode()):
                dati = prefisso.encode() + b"\xf0\x90" + finale
                with self.subTest(lunghezza=len(dati), finale=finale):
                    with self.assertRaises(UnicodeDecodeError) as errore:
                        self.scansiona.unicode(dati)
                    self.assertEqual(errore.exception.start, len(prefisso.encode()))
                    corretto = prefisso + "𐀀" + finale.decode()
                    self.assertEqual(self.scansiona.unicode(corretto.encode())[0], normalize("NFC", corretto))

    def test_stessi_obblighi_e_immagine_anche_con_grafie_miste(self):
        avvio = leggi(SCELTA)
        obblighi = dimostra(avvio)
        immagine = comando.immagine(avvio)
        decomposta = normalize("NFD", SCELTA)
        mista = decomposta.replace("unita\u0300", "unità", 1)
        for testo in (SCELTA, decomposta, mista, SCELTA):
            with self.subTest(dimensione=len(testo.encode())):
                nativo = leggi(testo, scansiona=self.scansiona)
                self.assertEqual(nativo, avvio)
                self.assertEqual(dimostra(nativo), obblighi)
                self.assertEqual(comando.immagine(nativo, seleziona=self.seleziona), immagine)

    def test_rifiuta_come_avvio_alla_stessa_colonna(self):
        for testo in (SCELTA.replace("limite:", "quantita\u0300:"),
                      SCELTA.replace("quantità <", "quantita\u0300 😀"),
                      SCELTA.replace("unità\n", "unita\u0301\n")):
            with self.subTest(testo=testo):
                with self.assertRaises(Errore) as avvio:
                    leggi(testo)
                with self.assertRaises(Errore) as nativo:
                    leggi(testo, scansiona=self.scansiona)
                self.assertEqual(str(nativo.exception), str(avvio.exception))

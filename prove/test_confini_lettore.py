# SPDX-License-Identifier: Apache-2.0
"""Controlla tutte le celle dei confini, anche quando il modulo è incompleto."""

import platform
import sys
import unittest
from pathlib import Path
from struct import Struct
from unittest.mock import Mock, patch

from tale import comando
from tale.confini import confini
from tale.modello import Errore, _lessico, leggi


CELLA = Struct("<4q")
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"
LETTURA = (Path(__file__).resolve().parents[1] / "esempi/lettura.tale").read_text(encoding="utf-8")


class ConfiniLettore(unittest.TestCase):
    def test_indici_relativi_alle_parole_e_fine_inattesa(self):
        parole = list(_lessico("} { città // }\n{ } } {", False))
        richiesta = b"".join(CELLA.pack(n, 0, 0, 0) for n in (7, 2, 1, 0, 1, 2, 2, 1))
        celle = ((7, 1, 0, 0), (0, 0, 0, 0), (0, 1, 6, 0), (1, 1, 0, 0),
                 (1, 2, 5, 0), (2, 1, 0, 0), (1, 0, 0, 0), (0, 1, 0, 0))
        risposta = b"".join(CELLA.pack(*cella) for cella in celle)
        esegui = Mock(return_value=risposta)
        self.assertEqual(confini(parole, esegui), {1: 5, 3: 4, 6: None})
        esegui.assert_called_once_with(richiesta)

        for indice in range(0, len(risposta), 8):
            with self.subTest(cella=indice // 32, campo=indice % 32 // 8):
                alterata = bytearray(risposta)
                alterata[indice] ^= 1
                with self.assertRaisesRegex(ValueError, "confini"):
                    confini(parole, lambda _: bytes(alterata))
        for errata in (risposta[:-1], risposta + bytes(32)):
            with self.subTest(lunghezza=len(errata)), self.assertRaisesRegex(ValueError, "lunghezza"):
                confini(parole, lambda _: errata)

    def test_uno_scambio_di_chiusure_mantiene_le_profondita(self):
        parole = list(_lessico("{{}}", False))
        celle = ((4, 0, 0, 0), (0, 1, 3, 0), (1, 2, 4, 0), (2, 1, 0, 0), (1, 0, 0, 0))
        alterata = b"".join(CELLA.pack(*cella) for cella in celle)
        with self.assertRaisesRegex(ValueError, "confini"):
            confini(parole, lambda _: alterata)

    def test_sentinella_e_lunghezza_oltre_il_limite_non_aprono_il_canale(self):
        esegui = Mock(side_effect=AssertionError("Lunghezza non ammessa sul nastro."))
        self.assertEqual(confini(list(_lessico("", False)), esegui), {})
        parole = list(_lessico("{" * 65537, False))
        with self.assertRaisesRegex(ValueError, "65536"):
            confini(parole, esegui)
        esegui.assert_not_called()


@unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
class Dichiarazioni(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        strumenti = comando.strumenti()
        leggi_numero, _ = strumenti.__enter__()
        cls.addClassCleanup(strumenti.__exit__, None, None, None)
        cls.scansiona = staticmethod(leggi_numero)

    def test_la_prima_lettura_dei_tipi_usa_il_nastro(self):
        with patch.object(self.scansiona, "confini", wraps=self.scansiona.confini) as invia:
            self.assertEqual(leggi(LETTURA, self.scansiona), leggi(LETTURA))
        self.assertEqual(invia.call_count, 1)

    def test_il_sorgente_massimo_raggiunge_il_nastro_con_la_sentinella_separata(self):
        parole = list(_lessico("{" + "}" * 65534 + "{", False))
        self.assertEqual(len(parole), 65537)
        with patch.object(self.scansiona, "confini", wraps=self.scansiona.confini) as invia:
            self.assertEqual(confini(parole, self.scansiona.confini), {0: 1, 65535: None})
        self.assertEqual(len(invia.call_args.args[0]), 65537 * CELLA.size)

    def test_il_corpo_non_puo_terminare_alla_prima_graffa_interna(self):
        esegui = self.scansiona.confini

        def anticipa(dati):
            risposta = bytearray(esegui(dati))
            for indice, (prima, dopo, fine, _) in enumerate(CELLA.iter_unpack(risposta)):
                if prima == 0 and dopo == 1 and fine:
                    for interna in range(indice + 1, fine):
                        if CELLA.unpack_from(risposta, interna * CELLA.size)[2]:
                            CELLA.pack_into(risposta, indice * CELLA.size, prima, dopo, interna, 0)
                            return bytes(risposta)
            self.fail("Manca il blocco annidato nella risposta del nastro.")

        with patch.object(self.scansiona, "confini", anticipa), self.assertRaisesRegex(ValueError, "confini"):
            leggi(LETTURA, self.scansiona)
        self.assertEqual(leggi(LETTURA, self.scansiona), leggi(LETTURA))

    def test_il_lettore_conserva_diagnosi_e_posizione_del_primo_errore(self):
        for testo in (LETTURA.rstrip()[:-1], LETTURA + "}",
                      LETTURA.replace("{ dato }", "{}"), LETTURA.replace("{ dato }", "{ { dato }"),
                      LETTURA.replace("garantisce { risultato == dato }", "garantisce risultato == dato }")):
            with self.subTest(testo=testo):
                self.assertNotEqual(testo, LETTURA)
                with self.assertRaises(Errore) as avvio:
                    leggi(testo)
                with self.assertRaises(type(avvio.exception)) as nativo:
                    leggi(testo, self.scansiona)
                self.assertEqual(str(nativo.exception), str(avvio.exception))

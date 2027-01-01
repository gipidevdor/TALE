# SPDX-License-Identifier: Apache-2.0
"""Ordine, blocco e confini di documento nella composizione canonica."""

from itertools import product
import unittest
from unicodedata import normalize

from prove.test_unicode import NATIVO, vista_avvio
from tale.comando import strumenti


@unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
class CicloNFC(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        servizio = strumenti()
        cls.leggi = staticmethod(servizio.__enter__()[0])
        cls.addClassCleanup(servizio.__exit__, None, None, None)

    def confronta(self, testo):
        dati = testo.encode()
        composto, vista = self.leggi.unicode(dati)
        self.assertEqual(composto, normalize("NFC", testo))
        self.assertEqual(vista, vista_avvio(dati))

    def test_il_riordino_e_stabile_anche_senza_base(self):
        # 232, 230, 202, 230. Un confronto per codice invertirebbe
        # la coppia di classe 230, un riordino globale oltrepasserebbe B.
        ingresso = "\u0315\u0305\u0327\u0301B\u0301\u0305\u0327"
        atteso = "\u0327\u0305\u0301\u0315B\u0327\u0301\u0305"
        self.assertEqual(self.leggi.unicode(ingresso.encode())[0], atteso)
        self.confronta(ingresso)

    def test_una_fusione_riuscita_non_blocca_quella_successiva(self):
        # L'accento acuto ha classe 230. Il tratto soprascritto ha la
        # stessa classe e resta separato. L'anello viene invece assorbito.
        for prima, dopo in (("A\u0305\u0301", "A\u0305\u0301"),
                            ("A\u030a\u0301", "Ǻ"),
                            ("A\u0327\u0301", "Á\u0327"),
                            ("A\u034f\u0301", "A\u034f\u0301"),
                            ("\u09c7\u09be", "\u09cb"),
                            ("\u09c7\u0301\u09be", "\u09c7\u0301\u09be")):
            with self.subTest(scalari=ascii(prima)):
                self.assertEqual(self.leggi.unicode(prima.encode())[0], dopo)

    def test_tutte_le_terne_di_segni_con_ripetizione(self):
        # Tre segni hanno classe 230. U+034F ha classe zero.
        segni = "\u0315\u0305\u0301\u030a\u0327\u034f"
        casi = [base + "".join(terna) for base in ("", "A", "o") for terna in product(segni, repeat=3)]
        self.confronta("\n".join(casi))

    def test_hangul_ultimo_ammesso_e_primo_escluso(self):
        # Attraversa entrambi i confini di L, V e T. U+11A7 è il valore
        # di riferimento del calcolo, la prima coda reale è U+11A8.
        for iniziale, vocale in (("\u1100", "\u1161"), ("\u1112", "\u1175")):
            lv = iniziale + vocale
            for base in (lv, normalize("NFC", lv)):
                for coda in ("\u11a7", "\u11a8", "\u11c2", "\u11c3", "\u0301\u11a8", "\u11a8\u11a8"):
                    with self.subTest(sillaba=ascii(base + coda)):
                        self.confronta(base + coda)
        for primo in (0x10FF, 0x1100, 0x1112, 0x1113):
            for secondo in (0x1160, 0x1161, 0x1175, 0x1176):
                with self.subTest(primo=primo, secondo=secondo):
                    self.confronta(chr(primo) + chr(secondo) + "\u11a8")
        self.confronta("\u1100\u0301\u1161\u11a8")

    def test_ultimo_segno_prima_della_fine_esclusiva(self):
        # L'ultimo accento scavalca 32766 segni e si fonde con A.
        testo = "A" + "\u0315" * 32766 + "\u0301)"
        composto, vista = self.leggi.unicode(testo.encode())
        self.assertEqual(composto, "Á" + "\u0315" * 32766 + ")")
        self.assertEqual(vista, b"\xc2\x80\x80" + b"\xc0\x80" * 32766 + b")")

    def test_riapertura_dopo_una_base_un_blocco_e_un_prefisso_hangul(self):
        # Tra due richieste né la base né il blocco devono attraversare EOF.
        for _ in range(2):
            with strumenti() as (leggi, _):
                for sinistra, destra in (("Å", "\u0301"), ("A\u0305", "A\u0301"),
                                         ("\u1100", "\u1161"), ("\uac00", "\u11a8")):
                    for testo in (sinistra, destra, sinistra + destra):
                        with self.subTest(testo=ascii(testo)):
                            dati = testo.encode()
                            self.assertEqual(leggi.unicode(dati), (normalize("NFC", testo), vista_avvio(dati)))

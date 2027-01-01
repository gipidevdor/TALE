# SPDX-License-Identifier: Apache-2.0
"""Le istruzioni del nastro devono rispettare l'ordine del passo e i suoi limiti."""

from pathlib import Path
from struct import iter_unpack, pack_into
import unittest
from unittest.mock import patch

from tale import lotto_nativo, nativo, riscontro_nastro
from tale.dimostra import ErroreProva, _risolvi
from tale.moduli import leggi_modulo
from tale.riscontro import testo_immagine


class RiscontroNastro(unittest.TestCase):
    def test_il_modello_ammette_entrambi_gli_estremi_dello_stato(self):
        for stato in (1, 122):
            with self.subTest(stato=stato):
                modello = riscontro_nastro.verifica_nastro(stato)
                ipotesi = modello.split("(assert (not (and")[0]
                self.assertEqual(_risolvi(ipotesi + "(check-sat)"), "sat")
                self.assertEqual(_risolvi(modello), "unsat")
        for stato in (0, 123):
            with self.subTest(stato=stato), self.assertRaises(ErroreProva):
                riscontro_nastro.verifica_nastro(stato)

    def test_celle_scambiate_e_prova_inconclusa(self):
        modello = riscontro_nastro.verifica_nastro(122)
        for prima, dopo in (("bvshl n (_ bv5 64)", "bvshl n (_ bv4 64)"),
                            ("(_ bv2048 64)", "(_ bv1008 64)"),
                            ("bvult i x23", "bvule i x23"),
                            ("bvsub x27 (_ bv1 64)", "bvsub x27 (_ bv2 64)"),
                            ("(_ bv131072 64)", "(_ bv131457 64)")):
            alterato = modello.replace(prima, dopo)
            self.assertNotEqual(alterato, modello)
            with self.subTest(modifica=dopo), patch.object(riscontro_nastro, "_NASTRO", alterato):
                with self.assertRaises(ErroreProva):
                    riscontro_nastro.verifica_nastro(122)
        with patch.object(riscontro_nastro, "_risolvi", return_value="unknown"):
            with self.assertRaisesRegex(ErroreProva, "inconclusa"):
                riscontro_nastro.verifica_nastro(122)

    def test_il_canale_riconosce_ogni_istruzione_prima_della_firma(self):
        fonte = Path("compilatore/utf8.tale")
        programma, _ = leggi_modulo(fonte, fonte.read_bytes())
        immagine, piano = lotto_nativo.prepara_nastro(programma)
        self.assertIn("Nastro ARM64", piano)
        testo = testo_immagine(immagine)
        parole = [p for p, in iter_unpack("<I", testo)]
        prima = parole.index(0xD15003FF) - 1  # riserve di 16 KiB e 4 MiB
        completa = nativo._Codice.completa

        def rifiuta(i, nuova, caso):
            def altera(codice):
                dati = bytearray(completa(codice))
                self.assertEqual(dati, testo)
                pack_into("<I", dati, 4 * i, nuova)
                return bytes(dati)

            with self.subTest(caso=caso, indice=i), patch.object(nativo._Codice, "completa", altera):
                self.assertNotEqual(parole[i], nuova)
                with self.assertRaisesRegex(ValueError, "incoerente"):
                    lotto_nativo.prepara_nastro(programma)

        # Sposta la destinazione di ciascun ramo. Per le istruzioni ordinarie
        # cambia il registro di destinazione o una condizione del confronto.
        for i in range(prima, len(parole)):
            parola = parole[i]
            if parola >> 24 == 0x54:
                rifiuta(i, parola ^ 32, "destinazione condizionata spostata")
                rifiuta(i, parola ^ 1, "condizione invertita")
            elif parola >> 26 in (5, 37):
                rifiuta(i, parola ^ 1, "salto o chiamata spostati")
            else:
                rifiuta(i, parola ^ 1, "operando alterato")
                if parola >> 22 in (0x3E4, 0x3E5):
                    rifiuta(i, parola ^ 1024, "campo di memoria scambiato")
                    rifiuta(i, parola ^ 32, "registro base diverso")

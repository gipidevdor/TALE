# SPDX-License-Identifier: Apache-2.0
"""Ricostruzione delle due uscite di un ramo ARM64 dai soli byte."""

from pathlib import Path
from struct import iter_unpack, pack, pack_into
import unittest
from unittest.mock import patch

from tale import nativo, sospese_native
from tale.modello import leggi
from tale.riscontro import _Lettura, controlla_salti, testo_immagine


def diretto(pc, bersaglio):
    return 0x14000000 | ((bersaglio - pc) % (1 << 26))


def coppia(condizione, distanza):
    # La prima istruzione è B.!cond,+8. La seconda usa il proprio PC.
    return 0x54000040 | (condizione ^ 1), diretto(1, distanza)


def lettura(parole, indice=0, estendi=True):
    dati = pack(f"<{len(parole)}I", *parole)
    return _Lettura(dati, indice, len(parole), 0, ("dato",), estendi=estendi)


def soddisfa(condizione, nzcv):
    negativo, zero, riporto, eccesso = (bool(nzcv & bit) for bit in (8, 4, 2, 1))
    return (zero, not zero, riporto, not riporto, negativo, not negativo,
            eccesso, not eccesso, riporto and not zero, not riporto or zero,
            negativo == eccesso, negativo != eccesso,
            not zero and negativo == eccesso, zero or negativo != eccesso)[condizione]


class RiscontroSaltiEstesi(unittest.TestCase):
    def test_il_salto_incondizionato_occupa_una_parola_in_ogni_profilo(self):
        for estendi in (False, True):
            for scarto in (-33554432, -262145, 262145, 33554431):
                istruzione = diretto(0, scarto)
                lettore = lettura((istruzione,), estendi=estendi)
                self.assertEqual(lettore.salto(), scarto)
                self.assertEqual(lettore.indice, 1)
                with self.assertRaises(ValueError):
                    lettura((istruzione | 0x80000000,), estendi=estendi).salto()

    def test_le_due_uscite_per_tutti_gli_stati_dei_flag(self):
        for condizione in range(14):
            prima, seconda = coppia(condizione, 262145)
            lettore = lettura((prima, seconda))
            self.assertEqual(lettore.salto(condizione), 262145)
            self.assertEqual(lettore.indice, 2)
            for nzcv in range(16):
                # Cammino fisico della coppia e predicato TALE sono indipendenti.
                effettivo = 2 if soddisfa(prima & 15, nzcv) else 1 + (seconda & 0x3FFFFFF)
                self.assertEqual(effettivo, 262145 if soddisfa(condizione, nzcv) else 2)

    def test_due_confini_asimmetrici_in_parole_con_segno(self):
        for scarto in (-262144, -1, 0, 1, 2, 262143):
            lettore = lettura((0x5400000B | ((scarto & 0x7FFFF) << 5),))
            self.assertEqual(lettore.salto(11), scarto)
            self.assertEqual(lettore.indice, 1)
        for distanza in (-262145, 262145, 262146):
            parole = (0xD503201F, *coppia(11, distanza))
            lettore = lettura(parole, 1)
            self.assertEqual(lettore.salto(11), 1 + distanza)
            self.assertEqual(lettore.indice, 3)
        # Una coppia in avanti che atterra a +262144 potrebbe accorciarsi:
        # eliminando la seconda parola sposterebbe la meta a +262143.
        for distanza in (-262144, -262143, 0, 1, 2, 3, 262143, 262144):
            with self.subTest(distanza=distanza), self.assertRaises(ValueError):
                lettura(coppia(0, distanza)).salto(0)

    def test_un_ingresso_laterale_e_vietato_in_entrambe_le_direzioni(self):
        for origine, meta in ((1, 262146), (262145, 0)):
            dati = bytearray(4 * 262148)
            pack_into("<II", dati, origine * 4, *coppia(6, meta - origine))
            self.assertEqual(controlla_salti(dati, messaggi=False), [])
            for da in (0, 262147):
                for istruzione in (0x14000000, 0x94000000, 0x54000000):
                    if istruzione == 0x54000000 and not -262144 <= origine + 1 - da < 262144:
                        continue
                    if istruzione == 0x54000000:
                        falsa = istruzione | ((origine + 1 - da) & 0x7FFFF) << 5
                    else:
                        falsa = diretto(da, origine + 1) | istruzione
                    with self.subTest(origine=origine, da=da, istruzione=istruzione):
                        pack_into("<I", dati, da * 4, falsa)
                        with self.assertRaisesRegex(ValueError, "entra in un salto esteso"):
                            controlla_salti(dati, messaggi=False)
                        pack_into("<I", dati, da * 4, 0)

    def test_il_secondo_pc_non_puo_uscire_dal_testo(self):
        for origine, meta in ((0, 262146), (262144, -1)):
            dati = bytearray(4 * 262146)
            pack_into("<II", dati, origine * 4, *coppia(1, meta - origine))
            with self.assertRaisesRegex(ValueError, "fuori dal codice"):
                controlla_salti(dati, messaggi=False)

    def test_una_chiamata_non_equivale_a_un_salto(self):
        prima, seconda = coppia(2, 262145)
        for parola in (prima ^ 8, prima ^ 16, prima - 32, prima + 32, 0x5400004E, 0x5400004F):
            with self.subTest(prima=parola), self.assertRaises(ValueError):
                lettura((parola, seconda)).salto(2)
        for parole in ((prima,), (prima, seconda | 0x80000000), (prima, 0xD61F0000),
                       (prima, 0xD503201F), (prima, 0x54000001)):
            with self.subTest(parole=parole), self.assertRaises(ValueError):
                lettura(parole).salto(2)
        with self.assertRaises(ValueError):
            lettura((prima, seconda), estendi=False).salto(2)

    def test_il_lettore_rifiuta_una_coppia_superflua_prima_della_firma(self):
        sorgente = Path(__file__).resolve().parents[1] / "esempi/fibonacci.tale"
        programma = leggi(sorgente.read_text(encoding="utf-8"))
        immagine = testo_immagine(sospese_native.prepara_sospese(programma)[0])
        parole = [p for p, in iter_unpack("<I", immagine)]
        posto = next(i for i, p in enumerate(parole) if p >> 24 == 0x54)
        condizione = parole[posto] & 15
        meta = posto + ((parole[posto] >> 5) & 0x7FFFF)
        self.assertTrue(posto + 2 < meta < len(parole))
        completa = nativo._Codice.completa

        def altera(codice, *dati, **opzioni):
            letti = bytearray(completa(codice, *dati, **opzioni))
            self.assertEqual(letti, immagine)
            pack_into("<II", letti, 4 * posto, *coppia(condizione, meta - posto))
            return bytes(letti)

        with patch.object(nativo._Codice, "completa", altera):
            with self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                sospese_native.prepara_sospese(programma)

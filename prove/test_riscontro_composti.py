# SPDX-License-Identifier: Apache-2.0
"""Corrompe istruzioni del passaggio dei componenti prima della firma."""

import unittest
from dataclasses import replace
from struct import iter_unpack, pack_into
from unittest.mock import patch

from tale import lotto_nativo, nativo, registri
from tale.dimostra import ErroreProva, _risolvi
from tale.modello import leggi
from tale.riscontro import testo_immagine
from tale.unita import piano_unita


PUNTO = """struttura Punto { x: Intero, y: Intero, z: Intero }
funzione ultimo(p: Punto) restituisce Intero
    garantisce { risultato == p.z }
{ p.z }
pubblica funzione prova(p: Punto) restituisce Punto
    garantisce { risultato == p }
{ Punto { x: p.x, y: p.y, z: ultimo(p) } }
"""


class RiscontroComposti(unittest.TestCase):
    def test_chiamata_privata_con_blocco_massimo(self):
        semplice = leggi("""pubblica funzione ingresso(x: Intero) restituisce Intero
            garantisce { risultato == x } { x }""")
        nomi = tuple(f"d{i}" for i in range(256))
        privato = replace(semplice, nome="ultimo", parametri=nomi,
                          corpo=replace(semplice.corpo, valore=nomi[-1]))
        corpo = replace(semplice.corpo, op="chiamata", valore="ultimo",
                        argomenti=(semplice.corpo,) * 256)
        programma = replace(semplice, corpo=corpo, funzioni=(privato,))
        dati, _, piano = nativo._prepara(programma)
        self.assertIn("Pila massima: 2080 byte", piano)
        for parola in (0xD12003FF, 0xF903FFE0, 0xF943FE80, 0x912003FF):
            with self.subTest(parola=hex(parola)):
                alterata = bytearray(dati)
                inizio = dati.index(parola.to_bytes(4, "little"), nativo._PAGINA)
                pack_into("<I", alterata, inizio, parola ^ (1 << 10))
                with patch.object(nativo, "_macho", return_value=bytes(alterata)):
                    with self.assertRaisesRegex(ValueError, "incoerente"):
                        nativo.immagine(programma)

    def test_confini_delle_firme(self):
        semplice = leggi("""pubblica funzione ingresso(x: Intero) restituisce Intero
            garantisce { risultato == x } { x }""")
        for quanti, uscite in ((33, 17), (255, 127), (256, 128), (257, 128), (256, 129)):
            nomi = tuple(f"d{i}" for i in range(quanti))
            ultimo = replace(semplice.corpo, valore=nomi[-1])
            programma = replace(semplice, parametri=nomi, aggregati=True, corpo=ultimo,
                                componenti=(ultimo,) * (uscite - 1))
            for genera in (nativo.immagine, lotto_nativo.immagine_lotto):
                with self.subTest(quanti=quanti, uscite=uscite, funzione=genera.__name__):
                    if quanti > 256 or uscite > 128:
                        with self.assertRaises(ValueError):
                            genera(programma)
                    else:
                        self.assertTrue(genera(programma))

    def test_lotto_alterato(self):
        programma = leggi(PUNTO)
        dati = lotto_nativo.immagine_lotto(programma)
        parole = [p for p, in iter_unpack("<I", testo_immagine(dati))]
        for parola, errore in (
            (0xD14013FF, 1 << 10),  # spazio del blocco
            (0xD2800096, 1 << 5),   # lunghezza del conteggio
            (0xB94003F7, 1),        # destinazione del conteggio
            (0xF2A00218, 1 << 5),   # limite di righe
            (0xD2802AB8, 1 << 5),   # 341 righe di sei parole
            (0x9A9832F8, 1 << 12),  # minimo fra righe residue e spazio
            (0xCB1802F7, 1 << 16),  # avanzamento fra blocchi
            (0xD2800316, 1 << 5),   # larghezza in ingresso o in uscita
            (0x9B167F16, 1 << 5),   # numero di byte
            (0x8B000294, 1 << 5),   # avanzamento dopo trasferimento parziale
            (0xEB0002D6, 1 << 5),   # byte residui
            (0x910003F9, 1 << 10),  # base di lettura
            (0xAA1403FA, 1 << 16),  # base di scrittura
            (0xAA1803FB, 1),        # numero di iterazioni
            (0xAA1903F4, 1 << 16),  # base della riga corrente
            (0xF9000B40, 1 << 10),  # indirizzo dell'ultima uscita
            (0x91006339, 1 << 10),  # passo fra ingressi
            (0x9100635A, 1 << 10),  # passo fra risultati
            (0xCB160354, 1 << 16),  # indirizzo iniziale della scrittura
            (0xD65F0380, 1 << 5),   # registro di ritorno
        ):
            with self.subTest(parola=hex(parola)):
                self.assertIn(parola, parole)
                for indice, letta in enumerate(parole):
                    if letta != parola:
                        continue
                    alterata = bytearray(dati)
                    pack_into("<I", alterata, nativo._PAGINA + 4 * indice, parola ^ errore)
                    with patch.object(lotto_nativo, "_macho", return_value=bytes(alterata)):
                        with self.assertRaisesRegex(ValueError, "incoerente"):
                            lotto_nativo.immagine_lotto(programma)

    def test_prova_delle_righe(self):
        for ingressi, uscite in ((1, 1), (33, 17), (256, 128)):
            piano = registri.verifica_lotto(ingressi, uscite)
            self.assertEqual(_risolvi(piano), "unsat")
            ipotesi = piano.split("(assert (not (and")[0]
            self.assertEqual(_risolvi(ipotesi + "(check-sat)"), "sat")
        for prima, dopo in (("x20 (byte i)", "x26 (byte i)"),
                            ("x26 (byte j)", "x26 (byte i)"),
                            ("(bvsub fine scritti)", "(bvsub fine letti)"),
                            ("x20 () Parola x25", "x20 () Parola inizio_uscite")):
            guasto = registri._LOTTO.replace(prima, dopo)
            self.assertNotEqual(guasto, registri._LOTTO)
            with self.subTest(prima=prima), patch.object(registri, "_LOTTO", guasto):
                with self.assertRaisesRegex(ErroreProva, "lotto"):
                    registri.verifica_lotto(256, 128)

    def test_scambi_prima_della_firma(self):
        programma = leggi(PUNTO)
        dati = nativo.immagine(programma, ripeti=True)
        parole = [p for p, in iter_unpack("<I", testo_immagine(dati))]
        for parola, alterazione in (
            (0xD10183FF, 1 << 14),  # spazio pubblico ridotto
            (0xD2800075, 1 << 5),   # numero di campi errato
            (0x910083F7, 1),        # indirizzo del primo dato
            (0x91002036, 1 << 10),  # primo argomento spostato
            (0xF84086D4, 1),        # cursore di lettura
            (0xF10006BF, 1 << 10),  # separatore dopo l'ultimo campo
            (0xF80086EA, 1 << 5),   # deposito del valore letto
            (0xF10006B5, 1 << 10),  # passo del contatore
            (0xF10002DF, 1 << 5),   # scelta fra argomenti e ingresso ordinario
            (0x910083F4, 1 << 10),  # base degli ingressi
            (0xA9BF53F3, 1 << 10),  # salvataggio di x20
            (0xAA0003F4, 1 << 16),  # base della chiamata
            (0xF9400A80, 1 << 10),  # lettura del campo sbagliato
            (0xA8C153F3, 1 << 10),  # ripristino di x20
            (0xF90023E0, 1 << 10),  # prima uscita nella posizione della seconda
            (0xD10083FF, 1 << 14),  # riserva prima del BL
            (0xF9000BE0, 1 << 10),  # sovrascrittura del secondo argomento
            (0x910003E0, 1),        # indirizzo passato in x1
            (0x910083FF, 1 << 14),  # rilascio dopo il BL
            (0x910103F7, 1 << 10),  # cursore iniziale della stampa
            (0xF84086E0, 1 << 5),   # indirizzo del risultato da stampare
            (0xD2800407, 1 << 5),   # spazio fra valori
            (0x9A870067, 1 << 12),  # condizione per il ritorno a capo
            (0x39000027, 1),        # sorgente del separatore
            (0xF10002BF, 1 << 10),  # conteggio delle uscite
            (0x910183FF, 1 << 14),  # ripristino della pila prima della ripetizione
        ):
            with self.subTest(parola=hex(parola)):
                self.assertIn(parola, parole)
                for indice, letta in enumerate(parole):
                    if letta != parola:
                        continue
                    alterata = bytearray(dati)
                    pack_into("<I", alterata, nativo._PAGINA + 4 * indice, parola ^ alterazione)
                    with patch.object(nativo, "_macho", return_value=bytes(alterata)):
                        with self.assertRaisesRegex(ValueError, "incoerente"):
                            nativo.immagine(programma, ripeti=True)

    def test_blocco_e_ripristino(self):
        modello = registri.verifica_blocco()
        self.assertEqual(_risolvi(modello), "unsat")
        self.assertEqual(_risolvi(modello.split("(assert (not (and")[0] + "(check-sat)"), "sat")
        for prima, dopo in (("(seconda fondo)", "fondo"), ("x20_corpo distanza", "x20_corpo spazio"),
                            ("(bvadd dopo_ret spazio)", "(bvadd dopo_ret byte)")):
            guasto = modello.replace(prima, dopo)
            self.assertNotEqual(guasto, modello)
            with self.subTest(prima=prima), patch.object(registri, "_BLOCCO", guasto):
                with self.assertRaisesRegex(ErroreProva, "blocco"):
                    registri.verifica_blocco()

    def test_piano_della_firma_pubblica(self):
        modello = registri.verifica_firma_pubblica()
        self.assertIn(modello, nativo._prepara(leggi(PUNTO))[2])
        self.assertEqual(_risolvi(modello.split("(assert (not (and")[0] + "(check-sat)"), "sat")
        for prima, dopo in (("x20 (byte i)", "base (byte i)"),
                            ("posizione (byte j)", "posizione (byte i)"),
                            ("x23 (byte k)", "x23 (byte j)")):
            alterato = modello.replace(prima, dopo)
            self.assertNotEqual(alterato, modello)
            with self.subTest(prima=prima), patch.object(registri, "_PUBBLICA", alterato):
                with self.assertRaisesRegex(ErroreProva, "firma pubblica"):
                    registri.verifica_firma_pubblica()

    def test_registri_dei_componenti(self):
        piano_lotto = piano_unita((0xF9000340 | (127 << 10)).to_bytes(4, "little"))
        self.assertIn("x26", piano_lotto)
        self.assertIn("accessi alla pila 0", piano_lotto)
        for parola in (0xF9400280 | 256 << 10, 0xF9000340 | 128 << 10,
                       0xF90003E0 | 388 << 10, 0xD10003FF | 2064 << 10):
            with self.subTest(parola=hex(parola)), self.assertRaises(ValueError):
                piano_unita(parola.to_bytes(4, "little"))
        piano = piano_unita(bytes.fromhex("800a40f9 e02300f9"))
        self.assertIn("accessi alla pila 2", piano)
        self.assertIn("x20", piano)
        self.assertIn("SP", piano)
        for parola in (0xF9400240, 0xF9400281, 0xF90003E2, 0x910003F2, 0x910083FE):
            with self.subTest(parola=hex(parola)), self.assertRaises(ValueError):
                piano_unita(parola.to_bytes(4, "little"))

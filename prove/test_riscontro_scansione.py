# SPDX-License-Identifier: Apache-2.0
"""Il ciclo deve consumare un byte per passo e usare la guardia del sorgente."""

from pathlib import Path
from struct import iter_unpack, pack_into
import unittest
from unittest.mock import patch

from tale.lotto_nativo import immagine_avvio
from tale.moduli import leggi_modulo
from tale.nativo import _Codice
from tale.riscontro import testo_immagine


class RiscontroScansione(unittest.TestCase):
    def test_prefisso_indice_e_uscita_del_ciclo(self):
        fonte = Path("compilatore/avvio.tale")
        programma, _ = leggi_modulo(fonte, fonte.read_bytes())
        completa = _Codice.completa
        etichette = {}

        def registra(codice):
            etichette.update(codice.etichette)
            return completa(codice)

        with patch.object(_Codice, "completa", registra):
            testo = testo_immagine(immagine_avvio(programma))
        parole = [p for p, in iter_unpack("<I", testo)]
        inizio = etichette["prova_ciclo"]
        fine = etichette["fine_ciclo"]
        invia = etichette["invia"]
        vista = etichette["vista"]
        normale = etichette["normale"]
        iniziale = etichette["iniziale"]
        intervallo = parole.index(0xD1000742, fine, invia)  # sub x2, x26, 1
        stato = parole.index(0xAA1503E1, fine, intervallo)  # mov x1, x21
        intestazione = parole.index(0x91404336, etichette["sorgente"], vista)
        conteggio = parole.index(0xB9000296, intervallo, invia)  # str w22, [x20]
        oltre = etichette["oltre_documento"]
        limite = parole.index(0xEB17035F, vista, normale)  # cmp x26, x23
        confronta = parole.index(0xEB17035F, inizio, fine)  # cmp x26, x23
        carica = parole.index(0x387A6B35, inizio, fine)  # ldrb w21, [x25, x26]
        prefisso = parole.index(0xAA1303E0, carica, fine)  # mov x0, x19
        # Distingui il rifiuto del byte dai salti interni alle espressioni.
        rifiuto, = [i for i in range(carica + 1, prefisso)
                    if parole[i] == 0x54000000 | ((fine - i) << 5)]

        # Anche i salti alterati hanno destinazioni interne al codice.
        alterazioni = (
            ("tabella dimezzata sulla pila", etichette["lotti"] + 1, 0xD14203FF),
            ("manca la riserva per il conteggio", etichette["lotti"] + 2, 0xD10083FF),
            ("ultima base scambiata per un caricamento", oltre + 2, parole[oltre + 2] ^ 1),
            ("documento troppo lungo ammesso", oltre + 5, parole[oltre + 5] ^ 1),
            ("indice di partenza non azzerato", vista - 5, 0xD2800034),
            ("caricamento che salta il primo byte", vista - 1, parole[vista - 1] + 1),
            ("base spostata di un byte", vista + 1, 0xD1000B5A),
            ("vista vuota ammessa", limite + 1, parole[limite + 1] ^ 10),  # HS diventa HI
            ("origine al posto della base", limite + 2, 0xD2800014),
            ("vista che salta la prima lettura", normale - 1, parole[normale - 1] + 1),
            ("primo byte sempre all'origine", iniziale, 0x3940033B),
            ("guardia confrontata con la direzione", confronta, 0xEB18035F),
            ("indice x27 al posto di x26", carica, 0x387B6B35),
            ("guardia invertita", carica - 1, parole[carica - 1] ^ 1),
            ("accettazione invertita", rifiuto, parole[rifiuto] ^ 1),
            ("rifiuto che consuma il separatore", rifiuto, parole[rifiuto] - (2 << 5)),
            ("lunghezza al posto del prefisso nel passo", prefisso, 0xAA1703E0),
            ("prefisso da x1 al posto di x0", fine - 3, 0xAA0103F3),
            ("due byte consumati", fine - 2, 0x91000B5A),
            ("ritorno oltre la prima istruzione della guardia", fine - 1, parole[fine - 1] + 1),
            ("tabella sovrapposta alla vista", intestazione, 0x91402336),
            ("intervalli che sovrascrivono il conteggio", intestazione + 1, 0x910002D6),
            ("fine prima della base", intervallo - 10, parole[intervallo - 10] ^ 1),
            ("intervallo vuoto pubblicato", intervallo - 9, parole[intervallo - 9] ^ 1),
            ("fine oltre il documento", intervallo - 7, parole[intervallo - 7] ^ 1),
            ("stato due trattato da nome", intervallo - 6, 0xF100083F),
            ("nome con marcatore numerico", intervallo - 5, parole[intervallo - 5] - (2 << 5)),
            ("rifiuto con valore pubblicato", intervallo - 3, parole[intervallo - 3] ^ 1),
            ("marcatore numerico diverso", intervallo - 2, 0xD29FFFC2),
            ("marcatore sovrascritto", intervallo - 1, 0xB80006C2),
            ("estremo esclusivo nella parola", intervallo, 0xD1000342),
            ("indice alto spostato di otto bit", intervallo + 1, 0xAA022282),
            ("parola degli estremi troncata", intervallo + 2, 0x780046C2),
            ("nome seguito da un valore", intervallo + 4, parole[intervallo + 4] ^ 1),
            ("stato al posto del valore", intervallo + 5, 0xF80086C1),
            ("numero che consuma il separatore", intervallo + 6, parole[intervallo + 6] - 1),
            ("rifiuto che non avanza", intervallo + 7, 0x9100035A),
            ("ultima posizione saltata", intervallo + 10, parole[intervallo + 10] + 32),
            ("lunghezza calcolata dalla vista", conteggio - 2, 0xCB1902D6),
            ("conteggio che include l'intestazione", conteggio - 1, 0xD10002D6),
            ("conteggio a 64 bit", conteggio, 0xF9000296),
            ("risposta troncata di quattro byte", conteggio + 1, 0x910002D6),
            ("invio che scavalca la prima istruzione", conteggio + 2, parole[conteggio + 2] + 1),
            ("prefisso al posto dello stato", stato, 0xAA1303E1),
            ("base al posto della posizione finale", invia + 1, 0xF9000BF4),
            ("risposta senza posizione", invia + 3, 0xD2800216),
        )
        for caso, posizione, nuova in alterazioni:
            def altera(codice):
                # Modifica prima del Mach-O: il codice emesso e i byte
                # dell’immagine concordano anche quando il ciclo è sbagliato.
                dati = bytearray(completa(codice))
                pack_into("<I", dati, posizione * 4, nuova)
                return bytes(dati)

            with self.subTest(caso=caso), patch.object(_Codice, "completa", altera):
                self.assertNotEqual(parole[posizione], nuova)
                with self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                    immagine_avvio(programma)

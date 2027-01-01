# SPDX-License-Identifier: Apache-2.0
"""Il ciclo deve consumare un byte per passo e usare la guardia del sorgente."""

from pathlib import Path
from struct import iter_unpack, pack_into
import unittest
from unittest.mock import patch

from tale import registri
from tale.dimostra import ErroreProva
from tale.lotto_nativo import immagine_avvio
from tale.moduli import leggi_modulo
from tale.nativo import _Codice
from tale.riscontro import testo_immagine


class RiscontroScansione(unittest.TestCase):
    def test_coordinate_e_capienza_della_risposta(self):
        modello = registri.verifica_coordinate()
        for prima, dopo in (("bvshl x3 (_ bv16 64)", "bvshl x3 (_ bv15 64)"),
                            ("(_ bv1310720 64)", "(_ bv1048576 64)"),
                            ("#x288156d3", "#x288056d3"),
                            ("(bvule x1 (_ bv1 64))", "(bvult x1 (_ bv1 64))"),
                            ("(= x27 (_ bv43 64))", "(= x27 (_ bv27 64))"),
                            ("bvugt x26 (bvadd x20", "bvuge x26 (bvadd x20"),
                            ("bvshl (_ bv16 32) (_ bv12 32)", "bvshl (_ bv8 32) (_ bv12 32)"),
                            ("((_ extract 31 0) colonna_fine)", "((_ extract 31 0) colonna)")):
            alterato = modello.replace(prima, dopo)
            self.assertNotEqual(alterato, modello)
            with self.subTest(modifica=dopo), patch.object(registri, "_COORDINATE", alterato):
                with self.assertRaises(ErroreProva):
                    registri.verifica_coordinate()
        with patch.object(registri, "_risolvi", return_value="unknown"):
            with self.assertRaisesRegex(ErroreProva, "inconclusa"):
                registri.verifica_coordinate()

    def test_indirizzo_e_campi_della_parola(self):
        modello = registri.verifica_parole()
        for prima, dopo in (("bvshl x28 (_ bv8 64)", "bvshl x28 (_ bv7 64)"),
                            ("(bvnot w28)", "w28"),
                            ("bvshl distanza (_ bv6 64)", "bvshl distanza (_ bv5 64)"),
                            ("((_ extract 15 0) x0) #xffff", "((_ extract 15 0) x0) #xfffe"),
                            ("bvshl ultimo (_ bv16 64)", "bvshl ultimo (_ bv15 64)")):
            alterato = modello.replace(prima, dopo)
            self.assertNotEqual(alterato, modello)
            with self.subTest(modifica=dopo), patch.object(registri, "_PAROLE", alterato):
                with self.assertRaises(ErroreProva):
                    registri.verifica_parole()
        with patch.object(registri, "_risolvi", return_value="unknown"):
            with self.assertRaisesRegex(ErroreProva, "inconclusa"):
                registri.verifica_parole()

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
        origine = parole.index(0xD2800014, etichette["sorgente"], vista)  # mov x20, 0
        conteggio = parole.index(0xB9000296, intervallo, invia)  # str w22, [x20]
        oltre = etichette["oltre_documento"]
        limite = parole.index(0xEB17035F, vista, normale)  # cmp x26, x23
        confronta = parole.index(0xEB17035F, inizio, fine)  # cmp x26, x23
        carica = parole.index(0x387A6B35, inizio, fine)  # ldrb w21, [x25, x26]
        prefisso = parole.index(0xAA1303E0, carica, fine)  # mov x0, x19
        radice = parole.index(0xD2801FFC, iniziale, inizio)  # mov x28, 255
        indirizzo = etichette["indirizzo_parole"]
        segno = parole.index(0xF100103F, stato, etichette["non_segno"])  # cmp x1, 4
        superamento = etichette["prova_superamento"]
        chiave = parole.index(0xF1000C3F, stato, etichette["ordinario"])  # cmp x1, 3
        coda = etichette["coda_parola"]
        invio = etichette["invia_parola"]
        tabella = len(parole) - 65536 // 4
        arco = tabella + (255 * 256 + ord("e")) // 4
        posizione = etichette["prosegui"]
        passo = etichette["passo_coordinate"]
        cifra = etichette["cifra_coordinate"]
        avanza = etichette["fine_coordinate"]
        coda_risposta = etichette["senza_coordinate"]
        marca = parole.index(0xAA1603E3, stato, segno)  # mov x3, x22
        riga = parole.index(0xAA0003F3, passo, avanza)  # mov x19, x0
        separatore = parole.index(0xD2800140, passo, riga)  # mov x0, 10
        continuazione = parole.index(0xD2801800, riga, avanza)  # mov x0, 192
        # Distingui il rifiuto del byte dai salti interni alle espressioni.
        rifiuto, = [i for i in range(carica + 1, prefisso)
                    if parole[i] == 0x54000000 | ((fine - i) << 5)]

        # Anche i salti alterati hanno destinazioni interne al codice.
        alterazioni = (
            ("nessuno spazio per le posizioni sulla pila", etichette["lotti"] + 1, 0xD14403FF),
            ("manca la riserva per il conteggio", etichette["lotti"] + 2, 0xD10083FF),
            ("ultima base scambiata per un caricamento", oltre + 2, parole[oltre + 2] ^ 1),
            ("intervalli ordinari con lunghezza sottratta due volte", oltre + 5, parole[oltre + 5] ^ 1),
            ("ultima lunghezza ridotta di un byte", oltre + 6, 0xD10006F7),
            ("limite delle coordinate confrontato con la base", oltre + 7, 0xEB1402FF),
            ("documento troppo lungo ammesso", oltre + 8, parole[oltre + 8] ^ 1),
            ("indice di partenza non azzerato", origine, 0xD2800034),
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
            ("coordinate iniziali a base zero", intestazione + 2, 0xD2800002),
            ("colonna iniziale sovrapposta alla lunghezza", intestazione + 3, 0xA9010BE2),
            ("cursore iniziale dalla base", marca, 0xAA1403E3),
            ("fine prima della base", segno - 4, parole[segno - 4] ^ 1),
            ("intervallo vuoto pubblicato", segno - 3, parole[segno - 3] ^ 1),
            ("fine oltre il documento", segno - 1, parole[segno - 1] ^ 1),
            ("errore trattato come segno", segno, 0xF100143F),
            ("codice di segno scritto per un nome", segno + 1, parole[segno + 1] ^ 1),
            ("marcatore di segno incompleto", segno + 2, 0xD29FFFC2),
            ("stato al posto del codice di segno", segno + 3, 0x33103C22),
            ("marcatore di segno a 64 bit", segno + 4, 0xF80046C2),
            ("segno che perde il primo estremo", segno + 5, parole[segno + 5] + 1),
            ("superamento confuso con un rifiuto", superamento, 0xF100083F),
            ("numero valido trattato come superamento", superamento + 1, parole[superamento + 1] ^ 1),
            ("marcatore di superamento alterato", superamento + 2, 0xD29FFFC2),
            ("superamento con marcatore decimale", superamento + 3, 0xF2A00002),
            ("superamento che copre gli estremi", superamento + 4, 0xB80006C2),
            ("superamento con valore spurio", superamento + 5, parole[superamento + 5] - 2),
            ("stato iniziale assorbente", radice, 0xD280001C),
            ("tabella spostata di una parola", indirizzo, parole[indirizzo] + 32),
            ("tabella caricata in x3", indirizzo, parole[indirizzo] ^ 1),
            ("righe di 128 byte", indirizzo + 1, 0x8B1C1C42),
            ("lettura con indice al posto del byte", indirizzo + 2, 0x387A685C),
            ("transizione per un byte scartato", rifiuto, 0x54000000 | ((indirizzo - rifiuto) << 5)),
            ("decimale trattato da parola", chiave, 0xF100003F),
            ("stato ignoto accettato", chiave + 3, parole[chiave + 3] ^ 1),
            ("escluso l'ultimo codice", chiave + 2, parole[chiave + 2] - 1024),
            ("pozzo confrontato con uno", chiave + 4, 0xF100079F),
            ("pozzo promosso a parola", chiave + 5, parole[chiave + 5] ^ 1),
            ("soglia di coda anticipata", chiave + 6, parole[chiave + 6] - 32),
            ("confronto sulla fine", chiave + 7, 0xEB02035F),
            ("coda esclusa sulla soglia", chiave + 8, parole[chiave + 8] ^ 10),
            ("codice da w27", coda - 3, 0x2A3B03E2),
            ("fine nel campo della base", coda - 2, 0x33103F42),
            ("deposito breve omesso", coda - 1, parole[coda - 1] + 1),
            ("ultima base diversa", coda, parole[coda] - 32),
            ("distanza dalla fine del nome", coda + 1, 0xCB1A0042),
            ("distanza per 32", coda + 2, 0x8B021782),
            ("manca la riserva per il marcatore", coda + 3, 0x91000042),
            ("coda spostata di otto bit", coda + 4, 0x53185C42),
            ("marcatore finale diverso", coda + 5, 0x32003842),
            ("codice salvato a 64 bit", invio, 0xF80046C2),
            ("parola che avanza oltre il separatore", invio + 1, parole[invio + 1] - 1),
            ("uscita dal pozzo", tabella, 1),
            ("arco finale alterato", arco, parole[arco] ^ 256),
            ("ultimo arco fuori alfabeto", len(parole) - 1, 1 << 24),
            ("stato due trattato da nome", intervallo - 6, 0xF100083F),
            ("nome con marcatore numerico", intervallo - 5, parole[intervallo - 5] - (2 << 5)),
            ("rifiuto con valore pubblicato", intervallo - 3, parole[intervallo - 3] ^ 1),
            ("marcatore numerico diverso", intervallo - 2, 0xD29FFFC2),
            ("marcatore sovrascritto", intervallo - 1, 0xB80006C2),
            ("estremo esclusivo nella parola", intervallo, 0xD1000342),
            ("indice alto spostato di otto bit", intervallo + 1, 0xAA022282),
            ("parola degli estremi troncata", intervallo + 2, 0x780046C2),
            ("segno confrontato come un nome", intervallo + 3, 0xF1000C3F),
            ("segno seguito da un valore", intervallo + 4, parole[intervallo + 4] ^ 1),
            ("stato al posto del valore", intervallo + 5, 0xF80086C1),
            ("numero che consuma il separatore", intervallo + 6, parole[intervallo + 6] - 1),
            ("rifiuto che non avanza", intervallo + 7, 0x9100035A),
            ("profilo letto nella riga", posizione, 0xB9400BE2),
            ("soglia spostata di una pagina", posizione + 1, parole[posizione + 1] + 1024),
            ("profilo ordinario con coordinate", posizione + 2, parole[posizione + 2] ^ 1),
            ("riga riletta dall'intestazione", posizione + 3, 0xA94057F3),
            ("emissione confrontata con il valore", posizione + 4, 0xEB0002DF),
            ("posizione associata a una pausa", posizione + 5, parole[posizione + 5] ^ 1),
            ("riga senza sottrazione", posizione + 6, 0xD1000262),
            ("colonna dalla riga", posizione + 7, 0xD1000663),
            ("colonna spostata di quindici bit", posizione + 8, 0xAA033C42),
            ("posizione da otto byte", posizione + 9, 0xF80046C2),
            ("superamento senza seconda posizione", cifra - 6, 0xF100003F),
            ("segno isolato con posizione della cifra", cifra - 5, parole[cifra - 5] ^ 1),
            ("più letto come byte 27", cifra - 4, 0xF1006F7F),
            ("più che scavalca il controllo di lunghezza", cifra - 3, parole[cifra - 3] + 96),
            ("meno letto come byte 29", cifra - 2, 0xF100777F),
            ("numero senza segno con posizione in più", cifra - 1, parole[cifra - 1] ^ 1),
            ("soglia di un byte calcolata dalla fine", cifra, 0x91000743),
            ("indice confrontato con la base", cifra + 1, 0xEB14035F),
            ("secondo campo dopo il solo segno", cifra + 2, parole[cifra + 2] ^ 1),
            ("prima cifra alla riga successiva", cifra + 3, 0x11000442),
            ("otto byte per la posizione della cifra", cifra + 4, 0xF80046C2),
            ("passo sul separatore rifiutato", passo, 0x387A6B38),
            ("ritorno carrello al posto di LF", separatore, 0xD28001A0),
            ("byte letto dal prefisso", passo + 1, 0xAA1303E0),
            ("colonna al posto della riga aggiornata", riga, 0xAA0003F5),
            ("colonna calcolata dalla riga aggiornata", avanza - 6, 0xAA1303E0),
            ("continuazione UTF-8 estesa al byte 192", continuazione, 0xD2801820),
            ("riga al posto della colonna aggiornata", avanza - 5, 0xAA0003F3),
            ("due byte per posizione", avanza - 4, 0x91000A94),
            ("lettura fino alla fine del file", avanza - 3, 0xEB17029F),
            ("lettura oltre la fine esclusiva", avanza - 2, parole[avanza - 2] ^ 10),
            ("contatori invertiti sulla pila", avanza - 1, 0xA900CFF5),
            ("ultima posizione saltata", avanza + 2, parole[avanza + 2] + 32),
            ("profilo finale letto nella colonna", coda_risposta - 4, 0xB94013E2),
            ("soglia finale anticipata", coda_risposta - 3, parole[coda_risposta - 3] - 1024),
            ("coda nel profilo ordinario", coda_risposta - 2, parole[coda_risposta - 2] ^ 1),
            ("coda esclusa dal conteggio", coda_risposta - 1, 0x288056D3),
            ("colonna finale sovrascritta dalla riga", coda_risposta - 1, 0x28814ED3),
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

# SPDX-License-Identifier: Apache-2.0
"""Il comando usa davvero le funzioni native durante la compilazione."""

import platform
import subprocess
import sys
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from struct import unpack_from
from threading import Event
from unittest.mock import patch

from tale import comando
from tale.dimostra import ErroreProva, dimostra
from tale.modello import leggi
from tale.moduli import leggi_modulo
from tale.lotto_nativo import immagine_avvio, immagine_lotto, immagine_nastro
from tale.nativo import immagine


RADICE = Path(__file__).resolve().parents[1]
FONTE = RADICE / "compilatore/avvio.tale"
NUCLEI_LOTTO = ("precedenza", "nodi", "atomi", "impliciti", "ruoli", "delimitatori", "fasi")
NUCLEI_LETTORE = {**dict.fromkeys(NUCLEI_LOTTO, immagine_lotto),
                  "richieste": immagine_nastro, "arena": immagine_nastro}
NUCLEI_FIRME = {**NUCLEI_LETTORE, "confini": immagine_nastro, "operazioni": immagine_lotto}
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"


class Avvio(unittest.TestCase):
    def test_il_requisito_del_chiamato_vincola_avvio(self):
        dati = FONTE.read_bytes()
        self.assertIn("scorri", dimostra(leggi_modulo(FONTE, dati)[0]))
        errato = dati.replace(b"altro <= 255", b"altro <= 256")
        with self.assertRaisesRegex(ErroreProva, "Precondizione di scorri"):
            dimostra(leggi_modulo(FONTE, errato)[0])

    def test_il_contratto_esclude_un_rifiuto_indebito(self):
        dati = FONTE.with_name("scorri.tale").read_text(encoding="utf-8")
        for errato in ("1", "2"):
            with self.subTest(errato=errato), self.assertRaisesRegex(ErroreProva, "Garanzia violata"):
                dimostra(leggi(dati.replace("altrimenti { dato * 10 - cifra }",
                                           "altrimenti { " + errato + " }")))

    def test_il_passo_non_puo_ignorare_una_cifra(self):
        dati = FONTE.read_bytes()
        # Lo zero conserva il limite e fa terminare il ciclo. La relazione
        # con il prefisso precedente distingue questa variante dal vero passo.
        errato = dati.replace(b"se prefisso == 0 e byte == 48", b"se prefisso == 0 e byte == 49")
        self.assertNotEqual(dati, errato)
        with self.assertRaisesRegex(ErroreProva, "Relazione del passo"):
            dimostra(leggi_modulo(FONTE, errato)[0])

    def test_negazione_del_minimo_rifiutata_prima_della_firma(self):
        dati = FONTE.read_bytes()
        errato = dati.replace(b"(direzione < 0 o prefisso >= -9223372036854775807)", b"prefisso <= 2")
        self.assertNotEqual(dati, errato)
        with self.assertRaisesRegex(ErroreProva, "64 bit.*valore finale"):
            dimostra(leggi_modulo(FONTE, errato)[0])

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_lotti_chiusi_prima_della_firma_e_uscita_per_errore(self):
        conclusi = {nome: Event() for nome in ("atomi", "impliciti", "ruoli", "delimitatori", "fasi")}
        invii = {nome: [] for nome in conclusi}
        aperti = []
        canale = comando.Canale
        pubblica = comando.pubblica

        class Osservato(canale):
            def __enter__(self):
                super().__enter__()
                aperti.append((self, self.processo))
                return self

            def esegui(self, dati):
                risposta = super().esegui(dati)
                if self.percorso.name in invii:
                    invii[self.percorso.name].append(len(dati))
                return risposta

            def __exit__(self, *argomenti):
                super().__exit__(*argomenti)
                if self.percorso.name in conclusi:
                    conclusi[self.percorso.name].set()

        def firma(percorso, dati, eseguibile=False):
            if percorso.name == "avvio":
                # Il limite serve soltanto a interrompere un'attesa circolare.
                for nome, fine in conclusi.items():
                    self.assertTrue(fine.wait(10), f"Il lotto {nome} attende la firma del lettore.")
                raise ValueError("Firma del lettore interrotta")
            pubblica(percorso, dati, eseguibile)

        with patch.object(comando, "processi_disponibili", return_value=1), \
                patch.object(comando, "Canale", Osservato), patch.object(comando, "pubblica", firma):
            with self.assertRaisesRegex(ValueError, "Firma del lettore interrotta"):
                with comando.strumenti():
                    self.fail("Il lettore è stato pubblicato dopo un errore di firma.")
        self.assertEqual(invii, {"atomi": [24 * len(comando.ATOMI)],
                                 "impliciti": [40 * len(comando.IMPLICITI)],
                                 "ruoli": [64 * len(comando.RUOLI)],
                                 "delimitatori": [48 * len(comando.DELIMITATORI)],
                                 "fasi": [32 * len(comando.FASI)]})
        # Anche il canale persistente mai consultato va chiuso prima di
        # eliminare la cartella, compreso quello ancora in coda all'errore.
        self.assertIn("nodi", [servizio.percorso.name for servizio, _ in aperti])
        for servizio, processo in aperti:
            with self.subTest(nucleo=servizio.percorso.name):
                self.assertIsNone(servizio.processo)
                self.assertIsNotNone(processo.poll())
                self.assertFalse(servizio.percorso.parent.exists())

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_uso_reale_e_identita_prima_della_firma(self):
        testo = (RADICE / "esempi/massimo.tale").read_text(encoding="utf-8")
        testo = testo.replace("    garantisce", "    richiede { primo >= -123 e vero }\n    garantisce", 1)
        richieste = []
        nomi = []
        nodi = []
        atomi = []
        impliciti = []
        preparati = []
        lotti_arena = []
        avvia = comando.strumenti
        pubblica = comando.pubblica
        immagini = {}

        @contextmanager
        def osserva():
            with avvia() as (scansiona, seleziona):
                @contextmanager
                def sorgente(dati):
                    with scansiona.sorgente(dati) as leggi_numero:
                        def registra_numero(inizio):
                            valore, fine = leggi_numero(inizio)
                            richieste.append(("scansiona", dati[inizio:fine]))
                            return valore, fine

                        def registra_nome(inizio):
                            base, fine = leggi_numero.identificatore(inizio)
                            nomi.append(dati[base:fine])
                            return base, fine

                        registra_numero.identificatore = registra_nome
                        yield registra_numero

                def numero(testo):
                    self.fail(f"Costante inviata fuori dalla vista: {testo}")

                def registra_nodi(primo, secondo, sinistro, destro):
                    risposta = scansiona.nodi(primo, secondo, sinistro, destro)
                    self.assertEqual(len(risposta), 6)
                    nodi.append((primo, secondo))
                    return risposta

                def registra_atomi(parola, ruolo, seguito):
                    risposta = scansiona.atomi(parola, ruolo, seguito)
                    atomi.append((parola, ruolo, seguito, risposta))
                    return risposta

                def registra_impliciti(forma, a, b, c, d):
                    risposta = scansiona.impliciti(forma, a, b, c, d)
                    impliciti.append((forma, risposta))
                    return risposta

                def registra_richieste(dati):
                    self.assertEqual(unpack_from("<4q", dati), (0, 0, 0, 0))
                    risposta = scansiona.richieste(dati)
                    self.assertEqual(len(risposta), len(dati))
                    self.assertEqual(unpack_from("<4q", risposta), (len(dati) // 32 - 1, 0, 0, 0))
                    preparati.append(risposta)
                    return risposta

                def registra_arena(dati):
                    self.assertTrue(dati.startswith(preparati.pop()))
                    risposta = scansiona.arena(dati)
                    comandi, = unpack_from("<q", dati)
                    self.assertEqual(len(dati), (2 * comandi + 1) * 32)
                    self.assertEqual(len(risposta), len(dati))
                    nodi_letti, archi, totale, stato = unpack_from("<4q", risposta)
                    self.assertEqual((nodi_letti + archi, totale, stato), (comandi, comandi, 0))
                    lotti_arena.append((nodi_letti, archi))
                    return risposta

                numero.sorgente = sorgente
                numero.operatori = scansiona.operatori
                numero.nodi = registra_nodi
                numero.atomi = registra_atomi
                numero.ruoli = scansiona.ruoli
                numero.delimitatori = scansiona.delimitatori
                numero.fasi = scansiona.fasi
                numero.impliciti = registra_impliciti
                numero.richieste = registra_richieste
                numero.arena = registra_arena

                def scelta(a, b):
                    richieste.append(("seleziona", a, b))
                    return seleziona(a, b)

                scelta.operazioni = seleziona.operazioni
                yield numero, scelta

        def registra(destinazione, dati, eseguibile=False):
            immagini[destinazione.name] = dati
            pubblica(destinazione, dati, eseguibile)

        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "prova.tale"
            fonte.write_text(testo, encoding="utf-8")
            with patch.object(comando, "strumenti", osserva), patch.object(comando, "pubblica", registra):
                with patch.object(sys, "argv", ["talec", str(fonte), "--compila"]), patch("builtins.print"):
                    comando.compila(comando.opzioni())
            self.assertIn(b"massimo", nomi)
            self.assertIn(b"primo", nomi)
            self.assertIn((ord(">"), ord("=")), nodi)
            self.assertIn((ord("o"), 0), nodi)
            self.assertIn((ord(">"), 0), nodi)
            # Il meno davanti alle cifre dà un numero negativo, il parametro un nome.
            self.assertIn((49, 0, 2, (8, 0)), atomi)
            self.assertIn((51, 1, 0, (9, 0)), atomi)
            self.assertIn((1, (1, 0, 0, 0, 61, -1, -1, 0)), impliciti)
            self.assertFalse(preparati)
            self.assertTrue(any(nodi > 1 and archi > 0 for nodi, archi in lotti_arena),
                            "L’arena deve collegare almeno due nodi del sorgente.")
            usati = {**NUCLEI_LETTORE, "operazioni": immagine_lotto}
            self.assertEqual(set(immagini), {"avvio", *usati, "prova"})
            for nome, genera in usati.items():
                with self.subTest(nucleo=nome):
                    sorgente = FONTE.with_name(nome + ".tale")
                    iniziale = leggi(sorgente.read_text(encoding="utf-8"))
                    self.assertEqual(immagini[nome], genera(iniziale))
            self.assertEqual(immagini["prova"], immagine(leggi(testo)))
            self.assertEqual(richieste, [("scansiona", b"-123"),
                                         ("seleziona", 19, 21)])
            programma = fonte.with_suffix("")
            self.assertEqual(subprocess.check_output([programma, "-123", "-124"]), b"-123\n")

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_rilettura_dei_nuclei_del_lettore(self):
        with comando.strumenti() as (scansiona, seleziona):
            for nome, genera in NUCLEI_FIRME.items():
                with self.subTest(nucleo=nome):
                    testo = FONTE.with_name(nome + ".tale").read_text(encoding="utf-8")
                    iniziale = leggi(testo)
                    successivo = leggi(testo, scansiona=scansiona)
                    self.assertEqual(iniziale, successivo)
                    self.assertEqual(dimostra(iniziale), dimostra(successivo))
                    self.assertEqual(genera(iniziale), genera(successivo, seleziona=seleziona))

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_il_nucleo_rilegge_i_propri_sorgenti(self):
        dati = FONTE.read_bytes()
        iniziale, materiale = leggi_modulo(FONTE, dati)
        with comando.strumenti() as (scansiona, seleziona):
            successivo, riletti = leggi_modulo(FONTE, dati, scansiona=scansiona)
            self.assertEqual(materiale, riletti)
            self.assertEqual(iniziale, successivo)
            self.assertEqual(dimostra(iniziale), dimostra(successivo))
            self.assertEqual(immagine_avvio(iniziale),
                             immagine_avvio(successivo, seleziona=seleziona))

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_estremi_e_rifiuto_senza_ripiego(self):
        with comando.strumenti() as (scansiona, seleziona):
            self.assertEqual(scansiona("-9223372036854775808"), -(1 << 63))
            self.assertEqual(scansiona("+9223372036854775807"), (1 << 63) - 1)
            self.assertEqual(seleziona(21, 19), 0x9A93C2A0)
            self.assertEqual(seleziona(0, 0), 0x9A80C000)
            with self.assertRaisesRegex(ValueError, "rifiutato"):
                seleziona(18, 19)

    def test_una_chiamata_errata_preserva_la_destinazione(self):
        testo = (RADICE / "esempi/area.tale").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "fuori.tale"
            fonte.write_text(testo.replace("misura <= 100", "misura <= 3037000500"))
            uscita = fonte.with_suffix("")
            uscita.write_bytes(b"precedente")
            esito = subprocess.run([RADICE / "talec", fonte, "-o", uscita],
                                   capture_output=True, text=True, timeout=15)
            self.assertEqual(esito.returncode, 1)
            self.assertIn("Precondizione di quadrato", esito.stderr)
            self.assertIn("3037000500", esito.stderr)
            self.assertEqual(uscita.read_bytes(), b"precedente")

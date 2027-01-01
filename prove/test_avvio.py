# SPDX-License-Identifier: Apache-2.0
"""Il comando usa davvero le funzioni native durante la compilazione."""

import platform
import subprocess
import sys
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

from tale import comando
from tale.dimostra import ErroreProva, dimostra
from tale.modello import leggi
from tale.moduli import leggi_modulo
from tale.lotto_nativo import immagine_avvio, immagine_lotto
from tale.nativo import immagine


RADICE = Path(__file__).resolve().parents[1]
FONTE = RADICE / "compilatore/avvio.tale"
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
    def test_uso_reale_e_identita_prima_della_firma(self):
        testo = (RADICE / "esempi/massimo.tale").read_text(encoding="utf-8")
        testo = testo.replace("    garantisce", "    richiede { primo >= -123 }\n    garantisce", 1)
        richieste = []
        nomi = []
        nodi = []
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

                numero.sorgente = sorgente
                numero.operatori = scansiona.operatori
                numero.nodi = registra_nodi

                def scelta(a, b):
                    richieste.append(("seleziona", a, b))
                    return seleziona(a, b)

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
            self.assertEqual(set(immagini), {"avvio", "precedenza", "nodi", "prova"})
            for nome in ("precedenza", "nodi"):
                with self.subTest(nucleo=nome):
                    sorgente = FONTE.with_name(nome + ".tale")
                    iniziale = leggi(sorgente.read_text(encoding="utf-8"))
                    self.assertEqual(immagini[nome], immagine_lotto(iniziale))
            self.assertEqual(immagini["prova"], immagine(leggi(testo)))
            self.assertEqual(richieste, [("scansiona", b"-123"),
                                         ("seleziona", 19, 21)])
            programma = fonte.with_suffix("")
            self.assertEqual(subprocess.check_output([programma, "-123", "-124"]), b"-123\n")

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_rilettura_di_precedenza_e_nodi(self):
        with comando.strumenti() as (scansiona, seleziona):
            for nome in ("precedenza", "nodi"):
                with self.subTest(nucleo=nome):
                    testo = FONTE.with_name(nome + ".tale").read_text(encoding="utf-8")
                    iniziale = leggi(testo)
                    successivo = leggi(testo, scansiona=scansiona)
                    self.assertEqual(iniziale, successivo)
                    self.assertEqual(dimostra(iniziale), dimostra(successivo))
                    self.assertEqual(immagine_lotto(iniziale),
                                     immagine_lotto(successivo, seleziona=seleziona))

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

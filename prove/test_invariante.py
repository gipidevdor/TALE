# SPDX-License-Identifier: Apache-2.0
"""Scansioni indipendenti dal lettore decimale."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from struct import iter_unpack, unpack

from tale.canale import Canale
from tale.comando import pubblica
from tale.dimostra import ErroreProva, dimostra
from tale.lotto_nativo import immagine_avvio
from tale.modello import Errore, leggi
from tale.moduli import leggi_modulo


SOMMA = """scansione {
    direzione { 1 }
    inizio { 0 }
    iniziale { 0 }
    conserva { indice >= 0 e indice <= lunghezza e prefisso >= 0 e prefisso <= indice * 255 }
    diminuisce { lunghezza - indice }
    mentre { indice < lunghezza }
    passo { prefisso + byte }
    valore { prefisso }
    stato { 0 }
    garantisce { risultato >= 0 e risultato <= lunghezza * 255 e stato == 0 }
}

pubblica funzione somma(x: Intero, y: Intero) restituisce Intero
    garantisce { risultato == x }
{ x }
"""


ZERI = """scansione {
    direzione { primo }
    inizio { base }
    iniziale { 0 }
    conserva { base <= indice e indice <= lunghezza e prefisso == 0 }
    diminuisce { lunghezza - indice }
    mentre { indice < lunghezza }
    accetta { byte == 0 }
    passo { prefisso + byte }
    dimostra { successivo == prefisso e (indice != base o byte == primo) }
    valore { indice - base }
    stato { direzione }
    garantisce {
        risultato == indice - base e stato == primo e
        fermato == (indice < lunghezza) e (indice != base o stato != 0)
    }
}

pubblica funzione zeri(x: Intero, y: Intero) restituisce Intero
    garantisce { risultato == x }
{ x }
"""


NOME = """predicato lettera(n: Intero) {
    (n >= 65 e n <= 90) o (n >= 97 e n <= 122)
}

scansione {
    direzione { se lettera(primo) { 1 } altrimenti { 0 } }
    inizio { base + direzione }
    iniziale { direzione }
    conserva {
        (direzione == 1) == lettera(primo) e
        base <= indice e indice <= lunghezza e prefisso == indice - base e
        (se lettera(primo) { indice > base } altrimenti { indice == base })
    }
    diminuisce { lunghezza - indice }
    mentre { indice < lunghezza e direzione == 1 }
    accetta { lettera(byte) o (byte >= 48 e byte <= 57) o byte == 95 }
    passo { prefisso + 1 }
    dimostra { lettera(byte) o (byte >= 48 e byte <= 57) o byte == 95 }
    valore { prefisso }
    stato { direzione }
    garantisce {
        risultato == indice - base e (stato == 1) == lettera(primo) e
        se lettera(primo) {
            risultato > 0 e fermato == (indice < lunghezza)
        } altrimenti { risultato == 0 e non fermato }
    }
}

pubblica funzione nome(x: Intero, y: Intero) restituisce Intero
    garantisce { risultato == x }
{ x }
"""


class Invariante(unittest.TestCase):
    def test_il_codice_del_segno_deve_descrivere_i_byte_consumati(self):
        fonte = Path("compilatore/avvio.tale")
        testo = fonte.read_text(encoding="utf-8")
        doppio = "se direzione == 4 e indice == base + 2"
        for prima, dopo in (
            ("8192 + primo +", "8704 + primo +"),
            (doppio, "se direzione == 4 e indice == base + 1"),
            (doppio, "se primo == 192 o direzione == 4 e indice == base + 2"),
        ):
            with self.subTest(dopo=dopo):
                variante = testo.replace(prima, dopo, 1)
                self.assertNotEqual(testo, variante)
                programma, _ = leggi_modulo(fonte, variante.encode())
                with self.assertRaisesRegex(ErroreProva, "Codice del segno incoerente"):
                    dimostra(programma)

    def test_lf_e_code_non_si_contano_come_teste_ordinarie(self):
        from tale.moduli import leggi_modulo

        fonte = Path("compilatore/avvio.tale")
        dati = fonte.read_bytes()
        for prima, dopo in (
            (b"byte == 10 { riga + 1 }", b"byte == 13 { riga + 1 }"),
            (b"byte == 10 { 1 }", b"byte == 10 { 0 }"),
            (b"byte >= 128 e byte < 192", b"byte > 128 e byte < 192"),
            (b"colonna + 1", b"colonna + 2"),
        ):
            with self.subTest(dopo=dopo):
                errato = dati.replace(prima, dopo, 1)
                self.assertNotEqual(dati, errato)
                with self.assertRaisesRegex(ErroreProva, "Invariante delle coordinate"):
                    dimostra(leggi_modulo(fonte, errato)[0])

    def test_codici_delle_parole_nel_blocco(self):
        with tempfile.TemporaryDirectory() as cartella:
            obblighi = Path(cartella) / "avvio.smt2"
            subprocess.run(["./talec", "compilatore/avvio.tale", "--scansione", "--obblighi", obblighi],
                           capture_output=True, check=True, timeout=30)
            formule = obblighi.read_text(encoding="utf-8")

        def verifica(testo):
            risposta = subprocess.check_output(["z3", "-in", "-smt2"], input=testo, text=True, timeout=10)
            return risposta.splitlines()

        self.assertEqual(verifica(formule), ["unsat"] * formule.count("(check-sat)"))
        for prima, dopo in (
            ("(and nel_padre (= ", "(or nel_padre (= "),              # basta un solo byte
            ("(ite (= stato 3) 4 ", "(ite (= stato 3) 8 "),       # cella troppo larga
            ("(ite (= stato 4) 8 ", "(ite (= stato 4) 4 "),       # manca l'intervallo
            ("(ite (= stato 1) 8 ", "(ite (= stato 1) 0 "),       # superamento ignorato
            ("(marcatore 1)", "(marcatore 2)"),                   # collide con una parola in coda
            ("(marcatore codice)", "(marcatore 0)"),             # segno confuso con un numero
            ("(- 65535 codice)", "(- 65536 codice)"),              # collide con 65535,0
            ("(mod (- alto 1) 64)", "(mod alto 64)"),              # codice errato negli ultimi 64 byte
        ):
            with self.subTest(dopo=dopo):
                self.assertEqual(formule.count(prima), 1)
                self.assertIn("sat", verifica(formule.replace(prima, dopo)))

    @unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64",
                         "richiede macOS su Apple Silicon")
    def test_risposta_di_capienza_massima_e_ultima_lettura(self):
        # Un ciclo generale può restituire un intero per ciascun byte,
        # anche se due numeri decimali di avvio richiedono un separatore.
        singolo = ZERI.replace("mentre { indice < lunghezza }", "mentre { indice == base }")
        singolo = singolo.replace("fermato == (indice < lunghezza)", "fermato == (indice == base)")
        programma = leggi(singolo)
        dimostra(programma)
        with tempfile.TemporaryDirectory() as cartella:
            binario = Path(cartella) / "singolo"
            pubblica(binario, immagine_avvio(programma), eseguibile=True)
            with Canale(binario) as canale:
                dati = bytes(65536)
                corpo = canale.richiesta(dati, 1 << 20, numero=196608 + len(dati), variabile=True)
                self.assertEqual(len(corpo), 1 << 20)
                for i, record in enumerate(iter_unpack("<IHHq", corpo)):
                    self.assertEqual(record, (65535, i, i, 1))
                ultima = canale.richiesta(b"", 24, numero=131073 + 65535)
                self.assertEqual(unpack("<qqq", ultima), (1, 0, 65536))

    def test_capienza_e_codifica_del_blocco(self):
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "zeri.tale"
            obblighi = fonte.with_suffix(".smt2")
            fonte.write_text(ZERI, encoding="utf-8")
            subprocess.run(["./talec", fonte, "--scansione", "--obblighi", obblighi],
                           capture_output=True, check=True, timeout=30)
            formule = obblighi.read_text(encoding="utf-8")

        def verifica(testo):
            esiti = subprocess.check_output(["z3", "-in", "-smt2"], input=testo, text=True, timeout=10)
            return esiti.splitlines()

        self.assertEqual(verifica(formule), ["unsat"] * formule.count("(check-sat)"))
        # Una costante di un byte può occupare tutti i 16 byte disponibili.
        # Codificare la fine esclusiva fa perdere il bit alto alla posizione 65536.
        for prima, dopo in (("(ite (= stato 0) 16 0)", "(ite (= stato 0) 17 0)"),
                            ("(* (- fine 1) 65536)", "(* fine 65536)")):
            with self.subTest(dopo=dopo):
                self.assertEqual(formule.count(prima), 1)
                self.assertIn("sat", verifica(formule.replace(prima, dopo)))

    def test_nome_ascii_dalla_prima_lettera_al_separatore(self):
        dimostra(leggi(NOME))
        for prima, dopo, diagnosi in (
            ("base + direzione", "base", "Invariante falso all'ingresso"),
            ("accetta { lettera(byte)", "accetta { byte == 44 o lettera(byte)", "Relazione del passo falsa"),
            ("fermato == (indice < lunghezza)", "indice == lunghezza", "Garanzia violata"),
            ("fermato == (indice < lunghezza)", "fermato", "Garanzia violata"),
        ):
            with self.subTest(dopo=dopo):
                with self.assertRaisesRegex(ErroreProva, diagnosi):
                    dimostra(leggi(NOME.replace(prima, dopo)))

    @unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64",
                         "richiede macOS su Apple Silicon")
    def test_posizione_del_separatore_nella_vista(self):
        programma = leggi(NOME)
        dimostra(programma)
        with tempfile.TemporaryDirectory() as cartella:
            eseguibile = Path(cartella) / "nome"
            pubblica(eseguibile, immagine_avvio(programma), eseguibile=True)
            with Canale(eseguibile) as canale:
                dati = b"9_Z2,a"
                canale.richiesta(dati, 0, numero=65536 + len(dati))
                for base, atteso in ((2, (2, 1, 4)), (4, (0, 0, 4)), (5, (1, 1, 6)),
                                     (0, (0, 0, 0)), (1, (0, 0, 1))):
                    with self.subTest(base=base):
                        risposta = canale.richiesta(b"", 24, numero=131073 + base)
                        self.assertEqual(unpack("<qqq", risposta), atteso)
                self.assertEqual(unpack("<qqq", canale.richiesta(b"indice_2", 24)), (8, 1, 8))

    def test_rifiuto_prima_del_passo_e_posizione_assoluta(self):
        dimostra(leggi(ZERI))
        for prima, dopo, diagnosi in (
            ("inizio { base }", "inizio { 0 }", "Invariante falso all'ingresso"),
            ("byte == 0", "byte <= 1", "Relazione del passo falsa"),
            ("byte == 0", "byte + 9223372036854775807 == 0", "accettazione del byte"),
            ("fermato == (indice < lunghezza)", "indice == lunghezza", "Garanzia violata"),
            ("indice != base o stato != 0", "indice != base o stato == 0", "Garanzia violata"),
        ):
            with self.subTest(dopo=dopo):
                with self.assertRaisesRegex(ErroreProva, diagnosi):
                    dimostra(leggi(ZERI.replace(prima, dopo)))

    def test_uscita_entro_la_vista_anche_senza_passo(self):
        # Senza consumo non ci sono né letture né discese da cui dedurre il limite.
        testo = ZERI.replace("base <= indice e ", "").replace("indice < lunghezza }", "0 == 1 }")
        with self.assertRaisesRegex(ErroreProva, "Indice fuori dai limiti all'uscita"):
            dimostra(leggi(testo))

    def test_fermato_solo_nella_garanzia_e_con_accetta(self):
        with self.assertRaises(Errore):
            leggi(ZERI.replace("byte == 0", "fermato"))
        with self.assertRaises(Errore):
            leggi(SOMMA.replace("stato == 0", "fermato"))

    def test_somma_dei_byte(self):
        formule = dimostra(leggi(SOMMA))
        scalare = dimostra(leggi(SOMMA[SOMMA.index("pubblica funzione"):]))
        self.assertGreater(formule.count("(check-sat)"), scalare.count("(check-sat)"))
        risposte = subprocess.check_output(["z3", "-in", "-smt2"], input=formule,
                                           text=True, timeout=10)
        self.assertEqual(risposte.splitlines(), ["unsat"] * formule.count("(check-sat)"))

    def test_obblighi_distinti(self):
        for clausola, variante, diagnosi in (
            ("iniziale { 0 }", "iniziale { 1 }", "Invariante falso all'ingresso"),
            ("indice < lunghezza", "indice <= lunghezza", "Lettura fuori dai limiti"),
            ("prefisso + byte", "prefisso + byte + 1", "Invariante violato dal passo"),
            ("prefisso + byte", "prefisso + 9223372036854775807", "Superamento dei 64 bit"),
            ("lunghezza - indice", "lunghezza", "Misura del ciclo non decrescente"),
            ("lunghezza - indice", "lunghezza - indice - 1", "Misura negativa"),
            ("risultato <= lunghezza * 255", "risultato < lunghezza * 255", "Garanzia violata"),
            ("stato { 0 }", "stato { 1 }", "Garanzia violata"),
        ):
            with self.subTest(variante=variante):
                self.assertEqual(SOMMA.count(clausola), 1)
                programma = leggi(SOMMA.replace(clausola, variante))
                with self.assertRaisesRegex(ErroreProva, diagnosi):
                    dimostra(programma)

    def test_relazione_sul_prefisso_prima_dell_avanzamento(self):
        testo = SOMMA.replace("passo { prefisso + byte }",
                              "passo { prefisso + byte } dimostra { successivo == prefisso + byte }")
        dimostra(leggi(testo))
        # Togliere una cifra conserva il limite superiore della somma.
        with self.assertRaisesRegex(ErroreProva, "Relazione del passo"):
            dimostra(leggi(testo.replace("passo { prefisso + byte }", "passo { prefisso }")))
        with self.assertRaises(Errore):
            leggi(testo.replace("valore { prefisso }", "valore { successivo }"))

    def test_contratto_falso_blocca_la_pubblicazione(self):
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "somma.tale"
            destinazione = fonte.with_suffix("")
            destinazione.write_bytes(b"precedente")
            fonte.write_text(SOMMA.replace("indice < lunghezza", "indice <= lunghezza"), encoding="utf-8")
            errore = subprocess.run(["./talec", fonte, "--scansione", "-o", destinazione],
                                    capture_output=True, text=True, timeout=30)
            self.assertEqual(errore.returncode, 1)
            self.assertIn("Lettura fuori dai limiti", errore.stderr)
            self.assertEqual(destinazione.read_bytes(), b"precedente")

    @unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64",
                         "richiede macOS su Apple Silicon")
    def test_comando_con_un_altro_passo_e_uscita_anticipata(self):
        # La stessa scansione si ferma sul primo prefisso che ha raggiunto 20.
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "somma.tale"
            binario = fonte.with_suffix("")
            fonte.write_text(SOMMA.replace("mentre { indice < lunghezza }",
                                           "mentre { indice < lunghezza e prefisso < 20 }"),
                             encoding="utf-8")
            subprocess.run(["./talec", fonte, "--scansione", "-o", binario],
                           check=True, capture_output=True, timeout=30)
            with Canale(binario) as canale:
                self.assertEqual(unpack("<qq", canale.richiesta(bytes([8, 12, 255]), 16)), (20, 0))

    def test_byte_prima_della_lettura(self):
        with self.assertRaises(Errore):
            leggi(SOMMA.replace("iniziale { 0 }", "iniziale { byte }"))

    @unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64",
                         "richiede macOS su Apple Silicon")
    def test_somma_nativa_con_richieste_successive(self):
        programma = leggi(SOMMA)
        dimostra(programma)
        with tempfile.TemporaryDirectory() as cartella:
            eseguibile = Path(cartella) / "somma"
            pubblica(eseguibile, immagine_avvio(programma), eseguibile=True)
            with Canale(eseguibile) as canale:
                for dati in (b"\x00", b"\xff", b"12", bytes(range(256)) * 256, b"\x03\x07"):
                    with self.subTest(lunghezza=len(dati), primo=dati[0]):
                        risposta = canale.richiesta(dati, 16)
                        self.assertEqual(unpack("<qq", risposta), (sum(dati), 0))

# SPDX-License-Identifier: Apache-2.0
"""Una delega pubblica entra nella prima visita senza depositare un padre."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tale.comando import pubblica
from tale.dimostra import dimostra
from tale.modello import leggi
from tale.sospese_native import prepara_sospese


RADICE = Path(__file__).resolve().parents[1]
PERCORSO = RADICE / "esempi/percorso.tale"
MAC = sys.platform == "darwin" and platform.machine() == "arm64"

INGRESSO = """
pubblica funzione ingresso(livello: Intero) restituisce Intero
    richiede { livello >= 1 e livello <= 20 }
    garantisce { risultato >= 0 e risultato <= livello }
{ alterna(livello) }
"""

PRIVATA = """
funzione alterna(n: Intero) restituisce Intero
    richiede { n >= 0 }
    diminuisce { n }
    garantisce { risultato >= 0 e risultato <= n }
{ se n == 0 { 0 } altrimenti { n - alterna(n - 1) } }
"""

SCARTO = """
pubblica funzione scarto(inizio: Intero, fine: Intero) restituisce Intero
    richiede { inizio == fine o (inizio >= 0 e inizio <= fine e fine <= 1000000) }
    garantisce { risultato == fine - inizio }
{ andata(fine - inizio) }
"""

BINARIA = """
funzione raccogli(n: Intero, fondo: Intero) restituisce Intero
    richiede { n >= 0 e n <= 100 e fondo >= 0 e fondo <= 101 }
    diminuisce { n }
    garantisce { 2 * risultato == 2 * fondo + n * (n + 1) }
{ se n == 0 { fondo } altrimenti { fondo - (-raccogli(n - 1, n)) } }
"""

DELEGA = """
pubblica funzione calcola(x: Intero) restituisce Intero
    richiede { x >= 1 e x <= 100 }
    garantisce { 2 * risultato == 2 * (x + 1) + (x - 1) * x }
{ raccogli(x - 1, x + 1) }
"""

FRATELLI = """
pubblica funzione somma(n: Intero, totale: Intero) restituisce Intero
    richiede { n >= 0 e totale >= 0 e totale <= 9223372036854775807 - n }
    diminuisce { n }
    garantisce { risultato == totale + n }
{
    se n <= 1 { totale + n }
    altrimenti { somma(n - 1, totale + 1) - somma(n - 2, totale + 2) + totale + n }
}
"""


SCAMBIO = """
pubblica funzione scambio(a: Intero, b: Intero, c: Intero, d: Intero) restituisce Intero
    richiede { a >= 0 e a <= b e b <= 1000000 e c >= 0 e c <= 100 e d >= 0 e d <= 100 }
    diminuisce { b - a }
    garantisce { risultato == c }
{
    se a == b { c }
    altrimenti { scambio(a + 1, b, d, c) - scambio(a, b - 1, c, d) + 2 * c - d }
}
"""

DISTANZA = """
pubblica funzione distanza(a: Intero, b: Intero, c: Intero) restituisce Intero
    richiede { a >= 0 e a <= b e b <= c e c <= 1000000 }
    garantisce { risultato >= 0 e risultato <= c - b }
{ alterna(c - b) }
"""


class IngressoNativo(unittest.TestCase):
    def esegui(self, *argomenti, ingresso=""):
        return subprocess.run(argomenti, input=ingresso, text=True, capture_output=True,
                              cwd=RADICE, timeout=30)

    def test_misura_calcolata_e_ripristino_dei_quattro_dati(self):
        for fonte, spazio in ((SCAMBIO, 48), (DISTANZA + PRIVATA, 32),
                              ((RADICE / "esempi/segmento.tale").read_text(encoding="utf-8"), 32)):
            with self.subTest(fonte=fonte):
                programma = leggi(fonte)
                dimostra(programma)
                self.assertEqual(programma.sospese.cornice, spazio)
                prepara_sospese(programma)

    @unittest.skipUnless(MAC, "macOS arm64")
    def test_figli_e_delega_leggono_tutti_i_dati_originali(self):
        with tempfile.TemporaryDirectory() as cartella:
            eseguibile = Path(cartella) / "ingresso"
            for fonte, dati, atteso in ((SCAMBIO, (2, 8, 21, 14), 21),
                                         (DISTANZA + PRIVATA, (1, 8, 21), 7)):
                programma = leggi(fonte)
                dimostra(programma)
                pubblica(eseguibile, prepara_sospese(programma)[0], eseguibile=True)
                for argomenti, testo in ((tuple(map(str, dati)), ""), ((), " ".join(map(str, dati)) + "\n")):
                    with self.subTest(dati=dati, argomenti=argomenti):
                        esito = self.esegui(eseguibile, *argomenti, ingresso=testo)
                        self.assertEqual((esito.returncode, esito.stdout), (0, f"{atteso}\n"), esito.stderr)
                errore = self.esegui(eseguibile, "9", *map(str, dati[1:]))
                self.assertEqual((errore.returncode, errore.stdout), (65, ""))
                self.assertIn("precondizione", errore.stderr)

    def test_delega_senza_costo_di_chiamata(self):
        # A parità di requisito il corpo privato e quello pubblicato direttamente
        # devono produrre gli stessi byte. La firma usa due nomi diversi per x19.
        diretta = "pubblica " + PRIVATA.replace("n >= 0", "n >= 0 e n <= 20")
        iniziale = INGRESSO.replace("livello >= 1", "livello >= 0")
        for fonte in (PRIVATA + iniziale, iniziale + PRIVATA):
            with self.subTest(fonte=fonte):
                programmi = (leggi(fonte), leggi(diretta))
                for programma in programmi:
                    dimostra(programma)
                delega, autonoma = programmi
                self.assertEqual(delega.sospese.ingresso, "alterna")
                self.assertEqual(delega.sospese.gruppo, delega.funzioni)
                self.assertEqual(prepara_sospese(delega)[0], prepara_sospese(autonoma)[0])

    def test_identita_anche_con_due_parametri_e_nomi_distinti(self):
        pubblica = """
pubblica funzione calcola(passi: Intero, saldo: Intero) restituisce Intero
    richiede { passi >= 0 e passi <= 100 e saldo >= 0 e saldo <= 101 }
    garantisce { 2 * risultato == 2 * saldo + passi * (passi + 1) }
{ raccogli(passi, saldo) }
"""
        autonoma = leggi("pubblica " + BINARIA)
        delega = leggi(pubblica + BINARIA)
        for funzione in (autonoma, delega):
            dimostra(funzione)
        self.assertEqual(prepara_sospese(delega)[0], prepara_sospese(autonoma)[0])

    @unittest.skipUnless(MAC, "macOS arm64")
    def test_intervallo_di_due_termini_vicino_al_limite_del_dominio(self):
        programma = leggi((RADICE / "esempi/intervallo.tale").read_text(encoding="utf-8"))
        dimostra(programma)
        immagine, piano = prepara_sospese(programma)
        self.assertIn("x19 e x21, senza cornice", piano)
        with tempfile.TemporaryDirectory() as cartella:
            eseguibile = Path(cartella) / "intervallo"
            pubblica(eseguibile, immagine, eseguibile=True)
            for inizio, fine in ((1, 1), (2, 5), (999999, 1000000), (1, 1000000)):
                with self.subTest(inizio=inizio, fine=fine):
                    esito = self.esegui(eseguibile, str(inizio), str(fine))
                    atteso = (fine - inizio + 1) * (inizio + fine) // 2
                    self.assertEqual((esito.returncode, esito.stdout), (0, f"{atteso}\n"), esito.stderr)

    @unittest.skipUnless(MAC, "macOS arm64")
    def test_il_secondo_argomento_legge_il_primo_dato_prima_della_discesa(self):
        # Entrambi i calcoli di ingresso leggono x. A ogni arco la nuova
        # seconda parola è il valore originale di n, prima della sottrazione.
        with tempfile.TemporaryDirectory() as cartella:
            esempio = Path(cartella) / "calcola.tale"
            esempio.write_text(DELEGA + BINARIA, encoding="utf-8")
            for modo in ("--interpreta", "--compila"):
                with self.subTest(modo=modo):
                    esito = self.esegui("./talec", esempio, modo, "--lotto", "-",
                                         ingresso="1\n2\n3\n10\n100\n")
                    self.assertEqual((esito.returncode, esito.stdout),
                                     (0, "2\n4\n7\n56\n5051\n"), esito.stderr)

    @unittest.skipUnless(MAC, "macOS arm64")
    def test_ogni_fratello_rilegge_il_totale_del_padre(self):
        with tempfile.TemporaryDirectory() as cartella:
            sorgente = Path(cartella) / "somma.tale"
            sorgente.write_text(FRATELLI, encoding="utf-8")
            righe = ("0 42", "1 9", "2 4", "5 123", "18 100", "3 9223372036854775804")
            for modo in ("--interpreta", "--compila"):
                with self.subTest(modo=modo):
                    comando = ("./talec", sorgente, modo, "--lotto", "-")
                    esito = self.esegui(*comando, ingresso="\n".join(righe))
                    self.assertEqual((esito.returncode, esito.stdout),
                                     (0, "42\n10\n6\n128\n118\n9223372036854775807\n"), esito.stderr)
                    errore = self.esegui(*comando, ingresso="2 4\n3 9223372036854775805\n")
                    self.assertEqual((errore.returncode, errore.stdout), (1, ""), errore.stderr)

    def test_il_secondo_parametro_resta_vivo_fino_alla_scelta(self):
        dominio = "a >= 0 e a <= 20 e b >= 0 e b <= 20"
        for argomento in ("b", "se a > b { a } altrimenti { b }"):
            fonte = f"""
pubblica funzione scegli(a: Intero, b: Intero) restituisce Intero
    richiede {{ {dominio} }}
    garantisce {{ risultato >= 0 e risultato <= 20 }}
{{ alterna({argomento}) }}
""" + PRIVATA
            with self.subTest(argomento=argomento):
                programma = leggi(fonte)
                dimostra(programma)
                immagine, piano = prepara_sospese(programma)
                self.assertIn("Argomento iniziale per alterna", piano)
                if MAC:
                    with tempfile.TemporaryDirectory() as cartella:
                        binario = Path(cartella) / "scegli"
                        pubblica(binario, immagine, eseguibile=True)
                        for a, b in ((17, 2), (2, 17), (0, 0), (19, 20)):
                            n = b if argomento == "b" else max(a, b)
                            esito = self.esegui(binario, str(a), str(b))
                            self.assertEqual((esito.returncode, esito.stdout),
                                             (0, f"{(n + 1) // 2}\n"), esito.stderr)

    @unittest.skipUnless(MAC, "macOS arm64")
    def test_la_riserva_usa_la_differenza_e_non_il_primo_dato(self):
        private = PERCORSO.read_text(encoding="utf-8").split("funzione andata(", 1)[1]
        fonte = SCARTO + "\nfunzione andata(" + private
        minimo, massimo = -(2**63), 2**63 - 1
        with tempfile.TemporaryDirectory() as cartella:
            programma = Path(cartella) / "scarto"
            sorgente = programma.with_suffix(".tale")
            sorgente.write_text(fonte, encoding="utf-8")
            crea = self.esegui("./talec", sorgente, "-o", programma)
            self.assertEqual(crea.returncode, 0, crea.stderr)
            for a, b in ((minimo, minimo), (massimo, massimo), (1, 3), (0, 1000000)):
                for argomenti, dati in (((str(a), str(b)), ""), ((), f"{a} {b}\n")):
                    with self.subTest(a=a, b=b, dati=dati):
                        esito = self.esegui(programma, *argomenti, ingresso=dati)
                        self.assertEqual((esito.returncode, esito.stdout), (0, f"{b - a}\n"), esito.stderr)
            # Il calcolo della differenza traboccherebbe se anticipato.
            for a, b in ((minimo, massimo), (3, 2), (0, 1000001)):
                esito = self.esegui(programma, str(a), str(b))
                self.assertEqual((esito.returncode, esito.stdout), (65, ""), esito.stderr)
                self.assertIn("precondizione", esito.stderr)

    @unittest.skipUnless(MAC, "macOS arm64")
    def test_calcolo_unario_prima_del_limite_e_dopo_il_requisito(self):
        sorgente = """
pubblica funzione profondita(quota: Intero) restituisce Intero
    richiede { quota >= -20 e quota <= 0 }
    garantisce { risultato >= 0 e risultato <= -quota }
{ alterna(-quota) }
""" + PRIVATA
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "profondita.tale"
            fonte.write_text(sorgente, encoding="utf-8")
            for modo in ("--interpreta", "--compila"):
                comando = ("./talec", fonte, modo, "--lotto", "-")
                for dati, attesi in (("0\n-1\n-2\n-19\n-20\n", (0, "0\n1\n1\n10\n10\n")),
                                     ("0\n-9223372036854775808\n", (1, ""))):
                    with self.subTest(modo=modo, dati=dati):
                        esito = self.esegui(*comando, ingresso=dati)
                        self.assertEqual((esito.returncode, esito.stdout), attesi, esito.stderr)

    @unittest.skipUnless(MAC, "macOS arm64")
    def test_il_requisito_pubblico_precede_la_prima_privata(self):
        with tempfile.TemporaryDirectory() as cartella:
            programma = Path(cartella) / "percorso"
            crea = self.esegui("./talec", PERCORSO, "-o", programma)
            self.assertEqual(crea.returncode, 0, crea.stderr)
            for n in (0, 1, 999999, 1000000, 1000001):
                atteso = (0, f"{n}\n") if n <= 1000000 else (65, "")
                with self.subTest(passi=n):
                    esito = self.esegui(programma, str(n))
                    self.assertEqual((esito.returncode, esito.stdout), atteso, esito.stderr)
                    if n > 1000000:
                        self.assertIn("precondizione", esito.stderr)

    @unittest.skipUnless(MAC, "macOS arm64")
    def test_ramo_privato_piu_ampio_e_rifiuto_del_lotto(self):
        # L'ultimo giro raggiunge lo zero, ammesso solo dalla privata.
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "alterna.tale"
            fonte.write_text(INGRESSO + PRIVATA, encoding="utf-8")
            for modo in ("--interpreta", "--compila"):
                comando = ("./talec", fonte, modo, "--lotto", "-")
                for dati, attesi in (("1\n2\n3\n19\n20\n", (0, "1\n1\n2\n10\n10\n")),
                                     ("1\n20\n0\n", (1, "")), ("1\n20\n21\n", (1, ""))):
                    with self.subTest(modo=modo, dati=dati):
                        esito = self.esegui(*comando, ingresso=dati)
                        self.assertEqual((esito.returncode, esito.stdout), attesi, esito.stderr)

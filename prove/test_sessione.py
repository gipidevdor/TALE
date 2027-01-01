# SPDX-License-Identifier: Apache-2.0
"""Una frase alla volta dal comando pubblico, con lo stato della sessione."""

import io
import os
import selectors
import subprocess
import tempfile
import time
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tale.sessione import Sessione as Ambiente, interagisci


TALEC = Path(__file__).resolve().parents[1] / "talec"


LIVELLO = """pubblica funzione livello(piano: Intero) restituisce Intero
    richiede { piano >= 0 e piano <= 9 }
    garantisce { risultato == piano + 2 }
{ successivo(successivo(piano)) }

funzione successivo(numero: Intero) restituisce Intero
    richiede { numero >= 0 e numero <= 10 }
    garantisce { risultato == numero + 1 }
{ numero + 1 }
"""


class Sessione(unittest.TestCase):
    def setUp(self):
        cartella = tempfile.TemporaryDirectory()
        self.addCleanup(cartella.cleanup)
        self.casa = Path(cartella.name)
        ambiente = patch.dict(os.environ, HOME=str(self.casa))
        ambiente.start()
        self.addCleanup(ambiente.stop)

    def terminale(self, passi, uscita=b":esci\n"):
        terminale, ingresso = os.openpty()
        self.addCleanup(os.close, terminale)
        self.addCleanup(os.close, ingresso)
        with selectors.DefaultSelector() as attesa:
            attesa.register(terminale, selectors.EVENT_READ)

            def risposta(fine=b"tale> "):
                limite = time.monotonic() + 10
                dati = bytearray()
                while not dati.endswith(fine):
                    self.assertTrue(attesa.select(timeout=limite - time.monotonic()), dati)
                    parte = os.read(terminale, 4096)
                    self.assertTrue(parte, dati)
                    dati.extend(parte)
                return dati.splitlines()

            with subprocess.Popen([TALEC], cwd=self.casa, stdin=ingresso, stdout=ingresso,
                                  stderr=ingresso, env={**os.environ, "TERM": "xterm"}) as processo:
                try:
                    risposta()
                    for tasti, atteso in passi:
                        *iniziali, ultima = tasti.split(b"\n")
                        for riga in iniziali:
                            os.write(terminale, riga + b"\n")
                            risposta(b"... ")
                        os.write(terminale, ultima + b"\n")
                        self.assertIn(atteso, risposta())
                    os.write(terminale, uscita)
                    # Su macOS libedit attende che il terminale abbia letto l'eco.
                    risposta(b"\n")
                    self.assertEqual(processo.wait(timeout=10), 0)
                finally:
                    if processo.poll() is None:
                        processo.kill()

    @unittest.skipUnless(hasattr(os, "openpty"), "serve uno pseudoterminale")
    def test_completamento_e_cronologia_sul_terminale(self):
        self.terminale([
            (b"sia lunghezzaLato = 6", b"6"),
            (b"lunghezzaL\t * 7", b"42"),
            (b"\x1b[A + 5", b"47"),
            (b"\x1b[A\x1b[A\x1b[B + 3", b"50"),
            (b"7*lunghezzaL\t", b"42"),
        ])

    @unittest.skipUnless(hasattr(os, "openpty"), "serve uno pseudoterminale")
    def test_carica_mostra_le_firme_e_completa_anche_la_privata(self):
        (self.casa / "salita.tale").write_text(LIVELLO, encoding="utf-8")
        self.terminale([
            (b":car\t salita.tale", b"Puoi chiamare livello(piano), successivo(numero)."),
            (b"liv\t(3)", b"5"),
            (b"succ\t(5)", b"6"),
        ])

    @unittest.skipUnless(hasattr(os, "openpty"), "serve uno pseudoterminale")
    def test_richiama_dopo_uscita_e_fine_ingresso(self):
        self.terminale([(b"6 * 7", b"42")])
        self.terminale([(b"\x1b[A + 1", b"43")], uscita=b"\x04")
        self.terminale([(b"\x1b[A + 2", b"45")])

    @unittest.skipUnless(hasattr(os, "openpty"), "serve uno pseudoterminale")
    def test_blocco_unico_e_nessuna_esecuzione_al_riavvio(self):
        self.terminale([("sia età = 8".encode(), b"8"), (b"(1 +\n2)", b"3")])
        diagnosi = "Riga 1, colonna 1: non conosco il nome «età»."
        self.terminale([(b"\x1b[A * 4", b"12"), ("età".encode(), diagnosi.encode())])
        percorso = self.casa / ".talec_cronologia"
        self.assertEqual(percorso.stat().st_mode & 0o077, 0)
        self.assertEqual(len(percorso.read_bytes().splitlines()), 4)

    @unittest.skipUnless(hasattr(os, "openpty"), "serve uno pseudoterminale")
    def test_cronologia_indisponibile_conserva_le_frecce(self):
        precedente = self.casa / "precedente"
        precedente.write_bytes(b"intatto")
        (self.casa / ".talec_cronologia").symlink_to(precedente)
        self.terminale([(b"9 + 1", b"10"), (b"\x1b[A + 1", b"11")])
        self.assertEqual(precedente.read_bytes(), b"intatto")

    def test_il_tubo_non_legge_ne_salva_la_cronologia(self):
        self.esegui("2 + 3\n", "5\n")
        self.assertFalse((self.casa / ".talec_cronologia").exists())

    def test_nomi_disponibili_e_azzeramento(self):
        ambiente = Ambiente()
        ambiente.esegui("sia metà = 7")
        ambiente.esegui("costante soglia: Intero = 10")
        ambiente.esegui("""funzione copia(x: Intero) restituisce Intero
            garantisce { risultato == x } { x }""")
        self.assertEqual(ambiente.completamenti("met"), ["metà"])
        self.assertEqual(ambiente.completamenti("2*sog"), ["2*soglia"])
        self.assertEqual(ambiente.completamenti("cop"), ["copia"])
        self.assertEqual(ambiente.completamenti(":ai"), [":aiuto"])
        self.assertEqual(ambiente.completamenti("gar"), ["garantisce"])
        ambiente.azzera()
        for prefisso in ("met", "sog", "cop"):
            self.assertEqual(ambiente.completamenti(prefisso), [])

    def test_inviti_sul_terminale(self):
        ingresso = io.StringIO("(1 +\n2)\n:esci\n")
        uscita = io.StringIO()
        with patch("sys.stdin", ingresso), patch.object(ingresso, "isatty", return_value=True), redirect_stdout(uscita):
            self.assertEqual(interagisci(), 0)
        self.assertIn("tale> ... 3\ntale> ", uscita.getvalue())

    def test_risponde_prima_di_fine_ingresso(self):
        with subprocess.Popen([TALEC], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, encoding="utf-8") as processo:
            processo.stdin.write("6 * 7\n")
            processo.stdin.flush()
            with selectors.DefaultSelector() as attesa:
                attesa.register(processo.stdout, selectors.EVENT_READ)
                pronta = attesa.select(timeout=10)
            processo.stdin.close()
            self.assertTrue(pronta, "serve un risultato prima di chiudere l'ingresso")
            self.assertEqual(processo.stdout.readline(), "42\n")
            self.assertEqual(processo.wait(timeout=10), 0, processo.stderr.read())

    def esegui(self, testo, uscita, errori=False):
        with tempfile.TemporaryDirectory() as cartella:
            esito = subprocess.run([TALEC], cwd=cartella, input=testo, capture_output=True,
                                   encoding="utf-8", timeout=30)
            self.assertEqual(esito.returncode, 0, esito.stderr)
            self.assertEqual(esito.stdout, uscita, esito.stderr)
            self.assertNotIn("Traceback", esito.stderr)
            self.assertEqual(bool(esito.stderr), errori, esito.stderr)
            self.assertFalse(list(Path(cartella).iterdir()))
            return esito.stderr

    def test_espressioni_e_legami_fino_a_fine_ingresso(self):
        self.esegui("""
// Una riga di commento
2 + 3 * 4
sia indice = 5 + 1 // Il limite è incluso.
sia almeno_sei = indice >= 6
non almeno_sei
se almeno_sei { indice * 2 } altrimenti { 0 }
""", "14\n6\nvero\nfalso\n12\n")

    def test_errore_preserva_i_valori_e_non_occupa_il_nome(self):
        diagnosi = self.esegui("""
sia lato = 3
sia lato = 4
sia area = 9223372036854775807 + 1
sia area = lato * lato
vero + 1
area + 1
""", "3\n9\n10\n", errori=True)
        self.assertIn("lato", diagnosi)
        self.assertIn("64", diagnosi)

    def test_carica_funzioni_e_controlla_le_chiamate_al_prompt(self):
        sorgente = self.casa / "due piani.tale"
        sorgente.write_text(LIVELLO, encoding="utf-8")
        diagnosi = self.esegui(f"""sia partenza = 3
:carica {sorgente}
sia arrivo = livello(partenza)
successivo(arrivo)
livello(10)
livello(9)
""", "3\n5\n6\n11\n", errori=True)
        self.assertIn("Precondizione di livello", diagnosi)

    def test_carica_rifiuta_una_garanzia_privata_falsa_senza_registrare_nomi(self):
        sorgente = self.casa / "errato.tale"
        sorgente.write_text(LIVELLO.replace("{ numero + 1 }", "{ numero }"), encoding="utf-8")
        diagnosi = self.esegui(f"""sia dato = 8
:carica {sorgente}
sia livello = dato + 1
sia successivo = dato - 1
""", "8\n9\n7\n", errori=True)
        self.assertIn("Controesempio", diagnosi)
        self.assertIn("successivo", diagnosi)

    def test_carica_rifiuta_la_collisione_e_azzera_libera_i_nomi(self):
        sorgente = self.casa / "salita.tale"
        sorgente.write_text(LIVELLO, encoding="utf-8")
        diagnosi = self.esegui(f"""sia successivo = 6
:carica {sorgente}
sia livello = successivo
:azzera
:carica {sorgente}
livello(5)
:azzera
sia livello = 9
sia successivo = 10
""", "6\n6\n7\n9\n10\n", errori=True)
        self.assertIn("successivo", diagnosi)

    def test_carica_risolve_usa_accanto_al_file_e_completa_i_nomi(self):
        modulo = self.casa / "piani.tale"
        pubblica, privata = LIVELLO.split("\n\n")
        modulo.write_text("usa successivo\n" + pubblica, encoding="utf-8")
        modulo.with_name("successivo.tale").write_text("pubblica " + privata, encoding="utf-8")
        # Nel sorgente «successivo» proviene da usa. La sessione conserva la
        # sua funzione omonima e il modulo continua a chiamare quella verificata.
        self.esegui(f"""funzione successivo(x: Intero) restituisce Intero
    garantisce {{ risultato == x }}
{{ x }}
:carica {modulo}
livello(3)
successivo(3)
""", "5\n3\n")
        ambiente = Ambiente()
        self.assertEqual(ambiente.completamenti(":car"), [":carica"])
        ambiente.esegui(f":carica {modulo}")
        self.assertEqual(ambiente.completamenti("liv"), ["livello"])
        self.assertEqual(ambiente.completamenti("succ"), [])
        ambiente.azzera()
        self.assertEqual(ambiente.completamenti("liv"), [])

    def test_una_funzione_del_prompt_usa_i_contratti_del_modulo(self):
        sorgente = self.casa / "piani.tale"
        sorgente.write_text(LIVELLO, encoding="utf-8")
        diagnosi = self.esegui(f""":carica "{sorgente}"
funzione salita(x: Intero) restituisce Intero
    richiede {{ x >= 0 e x <= 10 }}
    garantisce {{ risultato == x + 2 }}
{{ livello(x) }}
funzione salita(x: Intero) restituisce Intero
    richiede {{ x >= 0 e x <= 9 }}
    garantisce {{ risultato == x + 2 }}
{{ livello(x) }}
salita(3)
""", "5\n", errori=True)
        self.assertIn("Precondizione di livello", diagnosi)

    def test_carica_percorso_errato_e_recupero(self):
        diagnosi = self.esegui(":carica\n:carica ignoto.tale\n:carica dati.txt\n2 + 5\n",
                               "7\n", errori=True)
        self.assertIn("ignoto.tale", diagnosi)
        self.assertIn("dati.txt", diagnosi)
        self.assertIn(":carica", diagnosi)

    def test_carica_richiami_sospesi_e_definizioni_successive(self):
        esempi = TALEC.parent / "esempi"
        self.esegui(f""":carica {esempi / 'fibonacci.tale'}
:carica {esempi / 'andata.tale'}
funzione copia(x: Intero) restituisce Intero garantisce {{ risultato == x }} {{ x }}
copia(fibonacci(6))
andata(3)
ritorno(3)
""", "8\n3\n-3\n")

    def test_carica_conserva_il_tipo_logico_dopo_la_specializzazione(self):
        sorgente = self.casa / "stato.tale"
        sorgente.write_text("""struttura Coppia { destra: Intero, sinistra: Intero }
pubblica funzione copia(x: Intero) restituisce Intero
    garantisce { risultato == x }
{ x }
funzione opposto(stato: Logico) restituisce Logico
    garantisce { risultato == non stato }
{ non stato }
""", encoding="utf-8")
        diagnosi = self.esegui(f""":carica {sorgente}
opposto(vero)
opposto(1)
opposto(opposto(vero))
""", "falso\nvero\n", errori=True)
        self.assertIn("argomento logico", diagnosi)

    def test_carica_delega_con_misura_privata(self):
        sorgente = TALEC.parent / "esempi/cammino.tale"
        diagnosi = self.esegui(f""":carica {sorgente}
cammino(1,5,0,3)
cammino(6,5,0,3)
avanza(1,5,3,0)
""", "12\n12\n", errori=True)
        self.assertIn("Precondizione di cammino", diagnosi)

    def test_funzione_su_piu_righe_e_precondizione(self):
        diagnosi = self.esegui("""
funzione doppio(x: Intero) restituisce Intero
    richiede { x >= 0 e x <= 10 }
    garantisce { risultato == 2 * x }
{
    x + x
}
doppio(-1)
doppio(7)
""", "14\n", errori=True)
        self.assertIn("doppio", diagnosi)

    def test_contratto_falso_non_registra_la_funzione(self):
        diagnosi = self.esegui("""
funzione copia(x: Intero) restituisce Intero garantisce { risultato == x } { 0 }
funzione copia(x: Intero) restituisce Intero garantisce { risultato == x } { x }
copia(9)
""", "9\n", errori=True)
        self.assertIn("Controesempio", diagnosi)

    def test_parametro_locale_e_costante_di_sessione(self):
        self.esegui("""costante soglia: Intero = 4
sia x = 10
pubblica funzione copia(x: Intero) restituisce Intero
    garantisce { risultato == x }
{ x }
copia(soglia)
x
""", "10\n4\n10\n")

    def test_errore_di_sintassi_e_continuazione(self):
        self.esegui("3 + // {\n(2 +\n 3) * 4\n", "20\n", errori=True)

    def test_azzera_ed_esci(self):
        diagnosi = self.esegui("sia dato = 3\n:azzera\ndato\nsia dato = 4\n:esci\n5\n",
                               "3\n4\n", errori=True)
        self.assertIn("dato", diagnosi)

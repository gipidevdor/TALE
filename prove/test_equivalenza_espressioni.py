# SPDX-License-Identifier: Apache-2.0
"""Il primo lettore e i nuclei TALE devono costruire gli stessi alberi e rifiutare gli stessi atomi."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unicodedata import normalize
from unittest.mock import patch

from tale import comando
from tale.canale import Canale
from tale.dimostra import dimostra
from tale.lettura import Forma, Ruolo, scegli
from tale.modello import Errore, _CHIAVI, _lessico
from tale.moduli import leggi_modulo
from tale.nativo import immagine
from tale.tipi import dichiarazioni


RADICE = Path(__file__).resolve().parents[1]
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"

# La parentesi sulla riga seguente inizia il corpo. Non chiama «città».
SCELTA = """costante minimo: Intero = -9223372036854775808
predicato positivo(n: Intero) { n > 0 }

pubblica funzione scegli(città: Intero) restituisce Intero
    richiede { città >= -10 }
    richiede { città <= 10 }
    garantisce { risultato >= minimo }
{
    sia unità_2 = città
    (esamina unità_2 {
        caso -1 { minimo }
        caso ０ { se vero e non falso { -unità_2 } altrimenti { 7 } }
        altrimenti { se positivo(città) { -3 } altrimenti se non città == -2 { 1 } altrimenti { 2 } }
    })
}
"""

PASSI = """costante giri: Intero = 2
pubblica funzione prova(x: Intero) restituisce Intero
    garantisce { risultato == x }
{ ripeti giri volte da x applica copia }

funzione copia(n: Intero) restituisce Intero
    garantisce { risultato == n }
{ n }
"""

STORICO = """La funzione identità riceve un intero x.
Richiede che x sia uguale a x.
Se x sia uguale a 1, garantisce che il risultato sia uguale a x.
Restituisce x.
"""


@unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
class EquivalenzaEspressioni(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        strumenti = comando.strumenti()
        scansiona, seleziona = strumenti.__enter__()
        cls.addClassCleanup(strumenti.__exit__, None, None, None)
        cls.scansiona = staticmethod(scansiona)
        cls.seleziona = staticmethod(seleziona)

    def test_alberi_obblighi_e_immagini(self):
        lettura = (RADICE / "esempi/lettura.tale").read_text(encoding="utf-8")
        # Gli eventi dei prestiti conservano la parola completa, compresa
        # la classificazione del nome che il lessico nativo ha già eseguito.
        prestito = (RADICE / "esempi/prestito.tale").read_text(encoding="utf-8")
        for testo in (SCELTA, PASSI, STORICO, lettura, prestito):
            dati = normalize("NFD", testo).encode()
            fonte = Path("prova.tale")
            with self.subTest(inizio=testo.splitlines()[0]):
                avvio, materiale = leggi_modulo(fonte, dati)
                nativo, riletti = leggi_modulo(fonte, dati, self.scansiona)
                self.assertEqual(materiale, riletti)
                self.assertEqual(avvio, nativo)
                self.assertEqual(dimostra(avvio), dimostra(nativo))
                self.assertEqual(immagine(avvio), immagine(nativo, seleziona=self.seleziona))

    def test_ogni_decisione_di_avvio_coincide_con_il_canale(self):
        grafie = ("", *sorted(_CHIAVI), "(", "-", "0", "nome", ".", "{")
        for codice, grafia in enumerate(grafie):
            for ruolo in Ruolo:
                for seguito in range(3):
                    attesa = scegli(None, grafia, codice, ruolo, seguito)
                    self.assertEqual(self.scansiona.atomi(codice, ruolo, seguito), attesa,
                                     (grafia, ruolo, seguito))

    def test_un_lotto_per_nucleo_su_piu_sorgenti(self):
        richieste = []
        esegui = Canale.esegui

        def conta(canale, dati):
            nome = canale.percorso.name
            if nome in ("atomi", "impliciti", "ruoli", "delimitatori"):
                richieste.append((nome, len(dati)))
            return esegui(canale, dati)

        with patch.object(Canale, "esegui", conta), comando.strumenti() as (scansiona, _):
            for testo in (PASSI, SCELTA, PASSI):
                fonte = Path("prova.tale")
                dati = testo.encode()
                self.assertEqual(leggi_modulo(fonte, dati, scansiona), leggi_modulo(fonte, dati))
            self.assertCountEqual(richieste, [("atomi", 54 * 7 * 3 * 24), ("impliciti", 7 * 40),
                                              ("ruoli", 256 * 64), ("delimitatori", 96 * 48)])
            for consulta, dati in ((scansiona.ruoli, (0,) * 7 + (2,)),
                                   (scansiona.delimitatori, (1, 0, 0, 0, 0, 0))):
                with self.assertRaisesRegex(ValueError, "fuori dominio"):
                    consulta(*dati)
            for eccesso in ((-1, 0, 0), (54, 0, 0), (1, 7, 0), (1, 1, 3)):
                with self.assertRaisesRegex(ValueError, "fuori dominio"):
                    scansiona.atomi(*eccesso)
            with self.assertRaisesRegex(ValueError, "fuori dominio"):
                scansiona.impliciti(Forma.CASO, 1, 2, 4, 3)

    def test_un_lotto_troncato_non_puo_fornire_neppure_la_prima_riga(self):
        esegui = Canale.esegui

        def tronca(canale, dati):
            risposta = esegui(canale, dati)
            return risposta[:-16] if canale.percorso.name == "atomi" else risposta

        with patch.object(Canale, "esegui", tronca), self.assertRaisesRegex(ValueError, "atomi"):
            with comando.strumenti() as (scansiona, _):
                scansiona.atomi(0, 0, 0)

    def test_un_solo_campo_diverso_ferma_la_lettura(self):
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "prova.tale"
            testo = """pubblica funzione prova(x: Intero) restituisce Intero
    garantisce { risultato == x }
{ x }
"""
            fonte.write_text(testo, encoding="utf-8")
            programma = fonte.with_suffix("")
            canali = self.scansiona, self.seleziona
            with patch.object(sys, "argv", ["talec", str(fonte), "--compila"]):
                opzioni = comando.opzioni()
            with patch("builtins.print"):
                comando.compila(opzioni, canali=canali)
            firmata = programma.read_bytes()
            self.assertEqual(subprocess.check_output([programma, "7"]), b"7\n")
            fonte.write_text(testo.replace("== x", "== 3").replace("{ x }", "{ 3 }"), encoding="utf-8")
            for nome in ("ruoli", "delimitatori"):
                consulta = getattr(self.scansiona, nome)
                for indice in (0, 1):
                    def altera(*chiave):
                        risposta = list(consulta(*chiave))
                        risposta[indice] ^= 1
                        return tuple(risposta)

                    with self.subTest(nucleo=nome, campo=indice), patch.object(self.scansiona, nome, altera):
                        with patch.object(comando, "pubblica") as pubblica:
                            with self.assertRaisesRegex(ValueError, nome):
                                comando.compila(opzioni, canali=canali)
                            pubblica.assert_not_called()
                        self.assertEqual(programma.read_bytes(), firmata)
            with patch("builtins.print"):
                comando.compila(opzioni, canali=canali)
            self.assertEqual(subprocess.check_output([programma, "7"]), b"3\n")

    def test_le_parentesi_dei_tipi_passano_per_il_lettore(self):
        parole = list(_lessico("variante Esito[T] { Valore(T), Assente }", False))
        with patch.object(self.scansiona, "delimitatori", wraps=self.scansiona.delimitatori) as passi:
            self.assertEqual(dichiarazioni(parole, passi), dichiarazioni(parole))
            # La parentesi di apertura è facoltativa, quella di chiusura obbligatoria.
            passi.assert_any_call(1, 1, 0, 0, 0, 0)
            passi.assert_any_call(1, 1, 1, 0, 0, 0)
            passi.assert_any_call(1, 2, 0, 0, 0, 0)

    def test_la_stessa_decisione_conserva_origini_e_figli_locali(self):
        testo = """pubblica funzione prova(x: Intero) restituisce Intero
    garantisce { risultato >= 0 e risultato <= 9 }
{
    esamina x {
        caso 1 { 2 }
        caso 4 { 6 }
        altrimenti { 9 }
    }
}
"""
        fonte = Path("scelte.tale")
        dati = testo.encode()
        servizi = self.scansiona
        with patch.object(servizi, "atomi", wraps=servizi.atomi) as atomi, \
                patch.object(servizi, "impliciti", wraps=servizi.impliciti) as riduzioni:
            for giro in (1, 2):
                programma, _ = leggi_modulo(fonte, dati, servizi)
                # I riferimenti 1..4 descrivono gli stessi posti. La coppia
                # di nodi, le coordinate e i valori appartengono al caso corrente.
                esterno = programma.corpo
                interno = esterno.argomenti[2]
                self.assertEqual((esterno.riga, interno.riga), (5, 6))
                self.assertEqual((esterno.argomenti[1].valore, interno.argomenti[1].valore), (2, 6))
                self.assertIs(esterno.argomenti[0].argomenti[0], interno.argomenti[0].argomenti[0])
                self.assertEqual(sum(c.args[0] == Forma.CASO for c in riduzioni.call_args_list), giro)
                self.assertEqual(sum(c.args[0] == 50 for c in atomi.call_args_list), giro)

    def test_stessa_diagnosi_alla_stessa_colonna(self):
        for testo, prima, dopo, causa in (
            ("struttura Punto { ascissa: Intero }", "ascissa:", "ascissa", "qui mi aspetto «:»"),
            (SCELTA, "minimo: Intero =", "minimo: Intero =\n", "una sola riga"),
            (SCELTA, "sia unità_2 =", "sia unità_2 =\n", "una sola riga"),
            (SCELTA, "scegli(città:", "scegli(minimo:", "già una costante"),
            (SCELTA, "caso ０", "caso -١", "già presente"),
            (SCELTA, "caso ０", "caso -9223372036854775809", "64 bit"),
            (SCELTA, "{ minimo }", "{ minimo(città) }", "costante"),
            (SCELTA, "-unità_2", "unità_2(3)", "legame locale"),
            (SCELTA, "positivo(città)", "positivo", "predicato"),
            (SCELTA, "città >= -10", "non }", "espressione"),
            (PASSI, "= 2", "= 0", "ripetizioni"),
            (PASSI, "= 2", "= 48", "ripetizioni"),
        ):
            with self.subTest(dopo=dopo):
                alterato = testo.replace(prima, dopo, 1)
                self.assertNotEqual(alterato, testo)
                dati = normalize("NFD", alterato).encode()
                fonte = Path("prova.tale")
                with self.assertRaisesRegex(Errore, causa) as avvio:
                    leggi_modulo(fonte, dati)
                with self.assertRaises(Errore) as nativo:
                    leggi_modulo(fonte, dati, self.scansiona)
                self.assertEqual(str(avvio.exception), str(nativo.exception))

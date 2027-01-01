# SPDX-License-Identifier: Apache-2.0
"""Confronta la precedenza calcolata in TALE con la grammatica del primo avvio."""

import platform
import subprocess
import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path
from struct import iter_unpack, pack
from threading import Event
from unittest.mock import patch

from tale.canale import Canale
from tale import comando
from tale.comando import pubblica, strumenti
from tale.dimostra import ErroreProva, dimostra
from tale.interprete import interpreta
from tale.lotto_nativo import immagine_lotto
from tale.modello import Errore, _OPERATORI, leggi


RADICE = Path(__file__).resolve().parents[1]
FONTE = RADICE / "compilatore/precedenza.tale"
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"


class Precedenza(unittest.TestCase):
    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_il_lotto_puo_finire_prima_della_firma_del_lettore(self):
        controllata = Event()
        calcola = comando._precedenze
        pubblica_fonte = comando.pubblica

        def verifica(percorso):
            tabella = calcola(percorso)
            controllata.set()
            return tabella

        def firma(percorso, dati, eseguibile=False):
            if percorso.name == "avvio":
                self.assertTrue(controllata.wait(10), "Il lotto attende il lettore.")
            pubblica_fonte(percorso, dati, eseguibile)

        with patch.object(comando, "processi_disponibili", return_value=1), \
                patch.object(comando, "_precedenze", verifica), patch.object(comando, "pubblica", firma):
            with strumenti() as (scansiona, _):
                self.assertEqual(scansiona.operatori, _OPERATORI)

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_il_lettore_consulta_la_tabella_del_lotto(self):
        letti = set()

        class Tabella(dict):
            def __getitem__(self, nome):
                letti.add(nome)
                return super().__getitem__(nome)

        testo = """pubblica funzione prova(x: Intero) restituisce Intero
    garantisce { risultato == 14 }
{ 2 + 3 * 4 }
"""
        with strumenti() as (scansiona, _):
            scansiona.operatori = Tabella(scansiona.operatori)
            self.assertEqual(leggi(testo, scansiona=scansiona), leggi(testo))
        self.assertEqual(letti, {"==", "+", "*"})

    def test_solo_implica_ammette_il_proprio_livello_a_destra(self):
        for nome, (livello, destro, _) in _OPERATORI.items():
            with self.subTest(nome=nome):
                self.assertEqual(destro, 0 if nome == "implica" else livello + 1)

        testo = """pubblica funzione prova(x: Intero) restituisce Intero
    garantisce { risultato == 5 }
{ se falso implica vero implica falso { 10 - 3 - 2 } altrimenti { 0 } }
"""
        dimostra(leggi(testo))

    def test_il_lettore_usa_il_minimo_destro_letto_dalla_tabella(self):
        testo = """pubblica funzione prova(x: Intero) restituisce Intero
    garantisce { risultato == 5 }
{ 10 - 3 - 2 }
"""

        def leggi_numero(testo):
            return int(testo)

        leggi_numero.operatori = dict(_OPERATORI)

        # Solo qui alteriamo la tabella già consegnata al lettore. A parità
        # di livello, 10 - (3 - 2) vale 9 invece di (10 - 3) - 2 = 5.
        leggi_numero.operatori["-"] = (4, 4, "-")
        programma = leggi(testo, scansiona=leggi_numero)
        with self.assertRaisesRegex(ErroreProva, "Garanzia violata"):
            dimostra(programma)

    def test_il_secondo_confronto_riceve_un_valore_logico(self):
        testo = """pubblica funzione prova(indice: Intero) restituisce Intero
    garantisce { 0 < indice == vero implica risultato == 1 }
{ se indice > 0 { 1 } altrimenti { 0 } }
"""
        dimostra(leggi(testo))
        with self.assertRaisesRegex(Errore, "qui serve un intero"):
            leggi(testo.replace("0 < indice == vero", "0 <= indice <= 120"))

    def test_il_contratto_rifiuta_un_solo_campo_errato(self):
        testo = FONTE.read_text(encoding="utf-8")
        for prima, dopo, primo, secondo in [
            ("livello: 5, destra: 6", "livello: 4, destra: 6", 42, 0),
            ("livello: 0, destra: 0", "livello: 0, destra: 1", 105, 109),
        ]:
            with self.subTest(alterazione=dopo):
                errato = testo.replace(prima, dopo, 1)
                self.assertNotEqual(testo, errato)
                causa = f"Garanzia violata.*primo = {primo}.*secondo = {secondo}"
                with self.assertRaisesRegex(ErroreProva, causa):
                    dimostra(leggi(errato))

    def test_operatori_e_coppie_estranee(self):
        attesi = {tuple(map(ord, nome[:2].ljust(2, "\0"))): (livello, destro)
                  for nome, (livello, destro, _) in _OPERATORI.items()}
        self.assertEqual(len(attesi), len(_OPERATORI))
        codici = [*range(128), ord("≠"), ord("−"), 0x10FFFF]
        coppie = list(product(codici, repeat=2))
        dati = b"".join(pack("<qq", *coppia) for coppia in coppie)
        programma = leggi(FONTE.read_text(encoding="utf-8"))
        dimostra(programma)
        risposta = interpreta(programma, [dati])
        self.assertEqual(len(risposta), 16 * len(coppie))
        for coppia, esito in zip(coppie, iter_unpack("<qq", risposta)):
            self.assertEqual(esito, attesi.get(coppia, (-1, -1)), coppia)
        if NATIVO:
            with tempfile.TemporaryDirectory() as cartella:
                eseguibile = Path(cartella) / "precedenza"
                pubblica(eseguibile, immagine_lotto(programma), eseguibile=True)
                with Canale(eseguibile, uscite=2) as canale:
                    self.assertEqual(canale.esegui(dati), risposta)

    @unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
    def test_il_lettore_rifiuta_anche_il_solo_minimo_destro_alterato(self):
        esegui = Canale.esegui

        def altera(canale, dati):
            risposta = esegui(canale, dati)
            if canale.percorso.name != "precedenza":
                return risposta
            richieste.append(len(dati))
            # «implica» deve dare (0, 0). Con (0, 1) legherebbe a sinistra.
            indice = dati.index(pack("<qq", ord("i"), ord("m")))
            inizio = indice + scarto
            self.assertEqual(risposta[indice:indice + 16], pack("<qq", 0, 0))
            return risposta[:inizio] + pack("<q", 1) + risposta[inizio + 8:]

        for scarto, parola in ((0, "La precedenza"), (8, "Il minimo destro")):
            richieste = []
            with self.subTest(parola=parola), patch.object(Canale, "esegui", altera):
                with self.assertRaisesRegex(ValueError, f"{parola}.*implica"):
                    with strumenti():
                        self.fail(f"Il lettore ha accettato il dato alterato: {parola}.")
                self.assertEqual(richieste, [16 * len(_OPERATORI)])

    def test_il_prefisso_di_implica_puo_iniziare_un_nome_libero(self):
        testo = """pubblica funzione prova(immagine: Intero) restituisce Intero
    richiede { immagine >= 0 e immagine <= 2 }
    garantisce { risultato == 1 implica immagine == 2 }
{
    sia im = immagine + 2 * 3
    se im == 8 o falso e falso { 1 } altrimenti { 0 }
}
"""
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "prova.tale"
            fonte.write_text(testo, encoding="utf-8")
            modi = [("--interpreta",)]
            if NATIVO:
                modi.append(("--compila", "--lotto", "-"))
            for modo in modi:
                with self.subTest(modo=modo):
                    esito = subprocess.run([RADICE / "talec", fonte, *modo], input="0\n1\n2\n",
                                           capture_output=True, encoding="utf-8", timeout=30)
                    self.assertEqual(esito.returncode, 0, esito.stderr)
                    self.assertEqual(esito.stdout, "0\n0\n1\n")

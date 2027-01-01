# SPDX-License-Identifier: Apache-2.0
"""Lo stesso identificatore può essere libero o riservato secondo la grammatica."""

import platform
import sys
import unittest
from pathlib import Path
from struct import pack
from unittest.mock import patch

from tale import comando
from tale.canale import Canale
from tale.modello import Errore, _CHIAVI, _CONTESTUALI, _RISERVATE_STORICHE, _lessico, leggi
from tale.moduli import leggi_modulo


RADICE = Path(__file__).resolve().parents[1]
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"
PAROLE = tuple(sorted(_CHIAVI))
MODERNO = """pubblica funzione ottieni(PARAMETRO: Intero) restituisce Intero
    garantisce { risultato == PARAMETRO }
{ PARAMETRO }
"""
STORICO = """La funzione ottieni riceve un intero PARAMETRO.
Richiede che PARAMETRO sia uguale a PARAMETRO.
Garantisce che il risultato sia uguale a PARAMETRO.
Restituisce PARAMETRO.
"""


def varianti(parola):
    yield parola
    yield parola.swapcase()
    if parola.isidentifier():
        yield parola + "_2"
        yield "z" + parola
        yield parola + "à"
        if len(parola) > 1:
            yield parola[:-1]


class Dizionario(unittest.TestCase):
    def test_prefisso_vuoto_passi_e_stato_assorbente(self):
        fonte = RADICE / "compilatore/avvio.tale"
        ciclo = leggi_modulo(fonte, fonte.read_bytes())[0].ciclo
        stati = ciclo.stati()
        self.assertEqual(stati[b""], 255)
        self.assertEqual(len(set(stati.values())), len(stati))
        for codice, nome in enumerate(ciclo.parole, 1):
            self.assertEqual(stati[nome.encode()], codice)
        for prefisso, stato in stati.items():
            if 1 <= stato <= len(ciclo.parole):
                self.assertEqual(prefisso, ciclo.parole[stato - 1].encode())
            for i in range(len(prefisso)):
                self.assertIn(prefisso[:i], stati)
        self.assertNotIn(0, stati.values())

    def test_inizio_spostato_e_dizionario_ambiguo(self):
        from tale.dimostra import ErroreProva, dimostra

        fonte = RADICE / "compilatore/avvio.tale"
        dati = fonte.read_bytes()
        for parola in (b"se, se", b"se2", b"se_", b"a" * 255):
            with self.subTest(parola=parola), self.assertRaises(Errore):
                leggi_modulo(fonte, dati.replace(b"Intero, Logico", parola))
        errato = dati.replace(b"direzione == 2 o direzione == 0 { base }",
                              b"direzione == 2 { base }")
        self.assertNotEqual(dati, errato)
        with self.assertRaisesRegex(ErroreProva, "parola inizia"):
            dimostra(leggi_modulo(fonte, errato)[0])

    def test_risposte_non_canoniche(self):
        for coppia in ((65535, 1), (65535, 4098), (65534, 65472),
                       (65534, 65533), (65535 - len(PAROLE) - 1, 0)):
            with self.subTest(coppia=coppia), self.assertRaises(ValueError):
                comando._intervalli(pack("<HH", *coppia), 65536, PAROLE)


@unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
class ParoleChiave(unittest.TestCase):
    def test_un_solo_scambio_per_le_direttive_e_il_corpo(self):
        dati = MODERNO.replace("PARAMETRO", "quantità").encode()
        fonte = RADICE / "compilatore/avvio.tale"
        originale = Canale.richiesta
        richieste = []

        def registra(canale, dati, attesi, numero=None, *, variabile=False):
            if canale.percorso.name == "avvio":
                richieste.append(numero)
            return originale(canale, dati, attesi, numero=numero, variabile=variabile)

        with comando.strumenti() as (scansiona, _), patch.object(Canale, "richiesta", registra):
            for testo in (dati, fonte.read_bytes()):
                programma, _ = leggi_modulo(fonte, testo, scansiona)
                self.assertEqual(programma, leggi_modulo(fonte, testo)[0])
                moduli = [len(testo)]
                for riga in testo.decode().splitlines():
                    if riga.startswith("usa "):
                        moduli.append(fonte.with_name(riga[4:] + ".tale").stat().st_size)
                self.assertEqual(richieste, [262144 + n for n in moduli])
                richieste.clear()

    def test_codici_intervalli_e_ultimo_byte(self):
        fonte = RADICE / "compilatore/avvio.tale"
        programma, _ = leggi_modulo(fonte, fonte.read_bytes())
        self.assertEqual(programma.ciclo.parole, PAROLE)
        risposte = []
        richiesta = Canale.richiesta

        def osserva(canale, dati, attesi, numero=None, *, variabile=False):
            risposta = richiesta(canale, dati, attesi, numero=numero, variabile=variabile)
            if canale.percorso.name == "avvio" and numero == 262144 + len(dati):
                risposte.append(risposta)
            return risposta

        with comando.strumenti() as (scansiona, _), patch.object(Canale, "richiesta", osserva):
            for codice, parola in enumerate(PAROLE, 1):
                dati = parola.encode()
                for base in (0, 65471, 65472, 65536 - len(dati)):
                    with self.subTest(parola=parola, base=base):
                        sorgente = b" " * base + dati
                        with scansiona.sorgente(sorgente) as leggi_nome:
                            nome = leggi_nome.identificatore
                            self.assertEqual(nome(base), (base, len(sorgente)))
                            self.assertEqual(nome.cerca()(base), (base, len(sorgente), parola))
                        if base < 65472:
                            atteso = pack("<HH", 65535 - codice, base)
                        else:
                            atteso = pack("<HH", 65535, 1 + (65535 - base) * 64 + codice)
                        self.assertEqual(risposte, [atteso + pack("<HHII", 0, base, 1, len(sorgente) + 1)])
                        risposte.clear()

    def test_solo_la_parola_completa_ha_un_codice(self):
        nomi = sorted({nome for parola in _CHIAVI | _RISERVATE_STORICHE
                        for nome in varianti(parola) if nome.isidentifier()})
        dati = " ".join(nomi).encode()
        with comando.strumenti() as (scansiona, _):
            with scansiona.sorgente(dati) as lettore:
                cerca = lettore.identificatore.cerca()
                inizio = 0
                for nome in nomi:
                    with self.subTest(nome=nome):
                        fine = inizio + len(nome.encode())
                        canonico = nome if nome in _CHIAVI else None
                        self.assertEqual(cerca(inizio), (inizio, fine, canonico))
                        self.assertEqual(lettore.identificatore(inizio), (inizio, fine))
                        inizio = fine + 1

    def test_il_codice_guida_il_lessico_anche_dopo_una_cifra(self):
        with comando.strumenti() as (scansiona, _):
            # Il controllo del vocabolario all'avvio resta attivo. Poi azzeriamo
            # il ripiego per i lettori che non ricevono il codice della parola.
            with patch("tale.modello._RISERVATE", set()):
                for testo in ("x+3se", "città+3se"):
                    with self.subTest(testo=testo):
                        parole = list(_lessico(testo, False, scansiona))
                        self.assertEqual([p.testo for p in parole], [testo[:-4], "+", "3", "se", ""])
                        self.assertIs(parole[-2].riservata, True)
                        self.assertEqual(parole[-2].colonna, len(testo) - 1)
                for nome in ("prezzo", "città"):
                    testo = MODERNO.replace("PARAMETRO", nome)
                    riservato = testo.replace(") restituisce", ", se: Intero) restituisce")
                    with self.subTest(nome=nome), self.assertRaisesRegex(Errore, "nome libero"):
                        leggi(riservato, scansiona=scansiona)

    def test_le_contestuali_possono_essere_parametri(self):
        with comando.strumenti() as (scansiona, _):
            for nome in sorted(_CONTESTUALI):
                with self.subTest(nome=nome):
                    fonte = MODERNO.replace("PARAMETRO", nome)
                    programma = leggi(fonte, scansiona=scansiona)
                    self.assertEqual(programma.parametri, (nome,))
                    self.assertEqual(programma, leggi(fonte))

    def test_il_parametro_nelle_due_grammatiche(self):
        nomi = sorted({nome for parola in _CHIAVI | _RISERVATE_STORICHE
                        for nome in varianti(parola)})
        with comando.strumenti() as (scansiona, _):
            for modello in (MODERNO, STORICO):
                for nome in nomi:
                    with self.subTest(grammatica=modello.split()[0], nome=nome):
                        fonte = modello.replace("PARAMETRO", nome)
                        try:
                            atteso = leggi(fonte)
                        except Errore as diagnosi:
                            with self.assertRaises(Errore) as nativo:
                                leggi(fonte, scansiona=scansiona)
                            self.assertEqual(str(nativo.exception), str(diagnosi))
                        else:
                            self.assertEqual(leggi(fonte, scansiona=scansiona), atteso)

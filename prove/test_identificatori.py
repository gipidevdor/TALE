# SPDX-License-Identifier: Apache-2.0
"""Gli identificatori conservano i confini in byte dei sorgenti originali."""

import platform
import sys
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path

from tale import comando
from tale.dimostra import ErroreProva, dimostra
from tale.modello import Errore, leggi
from tale.moduli import leggi_modulo


RADICE = Path(__file__).resolve().parents[1]
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"


class ContrattoNome(unittest.TestCase):
    def test_il_trattino_basso_non_inizia_un_nome(self):
        dati = (RADICE / "compilatore/carattere.tale").read_text()
        errato = dati.replace("altrimenti se distanza > 0", "altrimenti se distanza >= 0")
        with self.assertRaisesRegex(ErroreProva, "Garanzia violata"):
            dimostra(leggi(errato))

    def test_il_nome_di_un_byte_ha_base_e_fine_distinte(self):
        fonte = RADICE / "compilatore/avvio.tale"
        dati = fonte.read_bytes()
        for prima, dopo in ((b"se indice == base { 2 }", b"se indice == base + 1 { 2 }"),
                            (b"direzione == 0 { base }\n        altrimenti se direzione",
                             b"direzione == 0 { indice }\n        altrimenti se direzione")):
            with self.subTest(prima=prima):
                variante = dati.replace(prima, dopo)
                self.assertNotEqual(dati, variante)
                with self.assertRaisesRegex(ErroreProva, "Garanzia violata"):
                    dimostra(leggi_modulo(fonte, variante)[0])


@unittest.skipUnless(NATIVO, "richiede macOS su Apple Silicon")
class Identificatori(unittest.TestCase):
    def test_tutte_le_classi_ascii_in_testa_e_in_coda(self):
        dati = b"".join(bytes((codice,)) + b"x A" + bytes((codice,)) + b"9_ " for codice in range(128))
        with comando.strumenti() as (scansiona, _):
            with scansiona.sorgente(dati) as lettore:
                for codice in range(128):
                    with self.subTest(codice=codice):
                        inizio = codice * 8
                        carattere = chr(codice)
                        if carattere.isalpha():
                            self.assertEqual(lettore.identificatore(inizio), (inizio, inizio + 2))
                        else:
                            with self.assertRaises(ValueError):
                                lettore.identificatore(inizio)
                        coda = carattere.isalnum() or carattere == "_"
                        fine = inizio + (7 if coda else 4)
                        self.assertEqual(lettore.identificatore(inizio + 3), (inizio + 3, fine))

    def test_inizio_interno_non_accetta_cifre_o_trattini_bassi(self):
        with comando.strumenti() as (scansiona, _):
            with scansiona.sorgente(b"a12_34b") as lettore:
                self.assertEqual(lettore.identificatore(0), (0, 7))
                for posizione in range(1, 6):
                    with self.subTest(posizione=posizione), self.assertRaises(ValueError):
                        lettore.identificatore(posizione)
                self.assertEqual(lettore.identificatore(6), (6, 7))

    def test_operatori_e_separatori_unicode_come_nel_lettore_di_avvio(self):
        modello = """pubblica funzione prova(x1_: Intero, x2_: Intero) restituisce Intero
    garantisce { risultato == risultato }
{ ESPRESSIONE }
"""
        with comando.strumenti() as (scansiona, _):
            for espressione in ("x1_+x2_", "x1_-x2_", "x1_+-x2_", "x1_+ - x2_",
                                "x1_- -x2_", "x1_\u00a0+\u00a0x2_", "- 9223372036854775808"):
                with self.subTest(espressione=espressione):
                    fonte = modello.replace("ESPRESSIONE", espressione)
                    self.assertEqual(leggi(fonte, scansiona=scansiona), leggi(fonte))
            for espressione in ("x1_−x2_", "x1_→x2_", "x1_- 9223372036854775808"):
                with self.subTest(espressione=espressione):
                    fonte = modello.replace("ESPRESSIONE", espressione)
                    with self.assertRaises(Errore) as avvio:
                        leggi(fonte)
                    with self.assertRaises(Errore) as nativo:
                        leggi(fonte, scansiona=scansiona)
                    self.assertEqual(str(nativo.exception), str(avvio.exception))

    def test_confini_utf8_e_separatori(self):
        with comando.strumenti() as (scansiona, _):
            for nome in ("A", "u\u0308\u0304", "indice_2", "metà", "unita\u0300_2", "Δx", "面積", "𐐀x"):
                with self.subTest(nome=nome):
                    prefisso = "più ".encode()
                    dati = prefisso + nome.encode() + b",fine"
                    inizio = len(prefisso)
                    fine = inizio + len(nome.encode())
                    with scansiona.sorgente(dati) as leggi:
                        self.assertEqual(leggi.identificatore(inizio), (inizio, fine))
                        with self.assertRaises(ValueError):
                            leggi.identificatore(fine)
                        self.assertEqual(leggi.identificatore(fine + 1), (fine + 1, len(dati)))

    def test_rifiuto_e_ripresa(self):
        dati = "1_+\nà".encode()
        with comando.strumenti() as (scansiona, _):
            with scansiona.sorgente(dati) as leggi:
                for inizio in (-1, 0, 1, 2, 3, 5, len(dati), True):
                    with self.subTest(inizio=inizio), self.assertRaises(ValueError):
                        leggi.identificatore(inizio)
                self.assertEqual(leggi.identificatore(4), (4, len(dati)))
            with self.assertRaises(ValueError):
                leggi.identificatore(4)

    def test_risposte_in_blocco_e_puntuali(self):
        dati = "nome2 = -9223372036854775808, unita\u0300_3 +021; 0".encode()
        with comando.strumenti() as (scansiona, _):
            with scansiona.sorgente(dati) as lettore:
                for numero in (b"-9223372036854775808", b"+021", b"0"):
                    indice = dati.rindex(numero)
                    atteso = int(numero), indice + len(numero)
                    self.assertEqual(lettore(indice), atteso)
                    self.assertEqual(lettore.identificatore(0), (0, 5))
                    self.assertEqual(lettore(indice), atteso)
                # Anche con l'indice già pronto, il minimo privato del segno è fuori dominio.
                with self.assertRaises(OverflowError):
                    lettore(dati.index(b"-") + 1)

    def test_vista_massima(self):
        with comando.strumenti() as (scansiona, _):
            with scansiona.sorgente(b"a" * 65536) as leggi:
                self.assertEqual(leggi.identificatore(0), (0, 65536))
                self.assertEqual(leggi.identificatore(65535), (65535, 65536))

    def test_il_lessico_legge_i_byte_originali_di_ogni_modulo(self):
        principale = """usa copia // nomeIgnorato
pubblica funzione prova(unita\u0300: Intero) restituisce Intero
    garantisce { risultato == unità }
{ copia(unita\u0300) }
""".encode()
        privata = """pubblica funzione copia(meta\u0300: Intero) restituisce Intero
    garantisce { risultato == metà }
{ meta\u0300 }
""".encode()
        richieste = []

        with tempfile.TemporaryDirectory() as cartella, comando.strumenti() as (scansiona, _):
            fonte = Path(cartella) / "prova.tale"
            fonte.with_name("copia.tale").write_bytes(privata)
            atteso = leggi_modulo(fonte, principale)
            apri = scansiona.sorgente

            @contextmanager
            def osserva(dati):
                with apri(dati) as leggi:
                    originale = leggi.unita

                    def registra():
                        unita = originale()
                        richieste.extend((dati, (inizio, fine)) for inizio, (fine, _) in unita.items())
                        return unita

                    leggi.unita = registra
                    leggi.apertura = registra
                    yield leggi

            scansiona.sorgente = osserva
            self.assertEqual(leggi_modulo(fonte, principale, scansiona=scansiona), atteso)

        for dati, nome in ((principale, "unita\u0300"), (principale, "unità"),
                           (privata, "meta\u0300"), (privata, "metà")):
            parola = nome.encode()
            inizio = dati.rindex(parola)
            self.assertIn((dati, (inizio, inizio + len(parola))), richieste)
        self.assertIn((principale, (4, 9)), richieste)  # usa copia
        self.assertNotIn(b"nomeIgnorato", [dati[a:b] for dati, (a, b) in richieste])

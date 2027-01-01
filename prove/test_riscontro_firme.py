# SPDX-License-Identifier: Apache-2.0
"""La fase precede i parametri del padre e identifica anche la sua firma."""

from struct import iter_unpack, pack_into
from pathlib import Path
import unittest

from prove.test_firme_native import MISTA, RISALITA, delega
from tale.dimostra import ErroreProva, _risolvi, dimostra
from tale.memoria_sospese import verifica_memoria
from tale.modello import leggi
from tale.riscontro import testo_immagine
from tale.riscontro_sospese import controlla_sospese
from tale.sospese_native import prepara_sospese


def mista(quanti, figli):
    visite = " + ".join(["stretta(dato0 - 1)"] * figli)
    nomi = [f"dato{i}" for i in range(quanti)]
    firma = ", ".join(nome + ": Intero" for nome in nomi)
    ingresso = ", ".join(["m - 1", *(["0"] * (quanti-1))])
    return f"""
pubblica funzione larga({firma}) restituisce Intero
    richiede {{ dato0 >= 0 e dato0 <= 10 }}
    diminuisce {{ dato0 }}
    garantisce {{ risultato == 0 }}
{{
    se dato0 == 0 {{ 0 }}
    altrimenti {{ {visite} }}
}}
funzione stretta(m: Intero) restituisce Intero
    richiede {{ m >= 0 e m <= 10 }}
    diminuisce {{ m }}
    garantisce {{ risultato == 0 }}
{{
    se m == 0 {{ 0 }}
    altrimenti {{ 0 + (0 + larga({ingresso})) }}
}}
"""


class RiscontroFirme(unittest.TestCase):
    def altera(self, fonte, cambi):
        programma = leggi(fonte)
        immagine, piano = prepara_sospese(programma)
        self.assertIn("Blocco dati di 48 byte", piano)
        self.assertEqual(_risolvi(piano).splitlines(), ["unsat"] * piano.count("(check-sat)"))
        dati = testo_immagine(immagine)
        parole = [p for p, in iter_unpack("<I", dati)]
        for caso, originale, nuova in cambi:
            falso = bytearray(dati)
            indice = parole.index(originale)
            pack_into("<I", falso, 4 * indice, nuova)
            self.assertNotEqual(dati, falso)
            with self.subTest(caso=caso), self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                controlla_sospese(falso, programma)

    def test_il_fratello_rilegge_il_padre_dalla_cornice_con_la_firma_giusta(self):
        self.altera(MISTA, (
            ("blocco dimezzato", 0xD100C3FF, 0xD10083FF),
            ("perde l'ingresso unario", 0xF90003F3, 0xF90003F5),
            ("vista sul blocco sbagliato", 0x910003F4, 0x910043F4),
            ("fase sopra il primo dato", 0xF9000336, 0xF9000736),
            ("quinto dato sopra la cornice successiva", 0xF9001720, 0xF9001B20),
            ("quinto argomento consegnato al quarto", 0xF90013E0, 0xF9000FE0),
            ("scrittura nel padre durante la discesa", 0xF90003E0, 0xF9000280),
            ("ripresa su un parametro", 0xF9400336, 0xF9400736),
            ("primo figlio calcolato sul blocco che sta scrivendo", 0x91002334, 0x910003F4),
            ("lettura del marcatore nel fratello", 0x91002334, 0x91000334),
            ("esito oltre la firma del padre", 0xF9000B20, 0xF9001B20),
            ("fase riusata sulla seconda parola", 0xF9000320, 0xF9000720),
            ("rilascio parziale", 0x9100C3FF, 0x910083FF),
        ))

    def test_il_figlio_legge_il_vecchio_secondo_dopo_aver_scritto_il_nuovo(self):
        fonte = (Path(__file__).resolve().parents[1] / "esempi/bilancio.tale").read_text(encoding="utf-8")
        self.altera(fonte, (
            ("x20 lasciato sul blocco di appoggio", 0x91002334, 0xD503201F),
            ("x20 parte dalla fase del padre", 0x91002334, 0x91000334),
            ("x20 perde il primo parametro", 0x91002334, 0x91004334),
        ))

    def test_la_delega_legge_il_256esimo_dato_prima_di_calcolare_la_misura(self):
        self.altera(delega(256), (
            ("ultima parola pubblica fuori blocco", 0xF943FE80, 0xF9440280),
            ("rilascio oltre il blocco", 0x9100C3FF, 0x910103FF),
        ))

    def test_copia_dei_parametri_autonomi_prima_di_sostituire_la_base(self):
        self.altera(RISALITA, (
            ("ingresso da SP prima del trasferimento", 0xF9401280, 0xF94013E0),
            ("dato copiato nella base pubblica", 0xF90013E0, 0xF9001280),
        ))

    def test_il_passo_legge_la_parola_284_della_cornice_del_padre(self):
        programma = leggi(mista(256, 28))
        dimostra(programma)
        immagine, piano = prepara_sospese(programma)
        self.assertIn("2272 ×", piano)
        self.assertEqual(_risolvi(piano).splitlines(), ["unsat"] * piano.count("(check-sat)"))
        dati = testo_immagine(immagine)
        parole = [p for p, in iter_unpack("<I", dati)]
        # 0 = ultimo, 1..256 = padre, 257..283 = primi 27 risultati.
        for originale, nuova in ((0xF9400280 | 283 << 10, 0xF9400280 | 284 << 10),
                                 (0xF9000320 | 256 << 10, 0xF9000320 | 257 << 10)):
            with self.subTest(parola=originale), self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                falso = bytearray(dati)
                pack_into("<I", falso, 4 * parole.index(originale), nuova)
                controlla_sospese(falso, programma)

    def test_due_firme_e_una_cornice_dimensionata_sul_massimo_locale(self):
        # 256 dati e un figlio, oppure un dato e 5 figli. La riserva
        # effettiva comprende 258 parole, il massimo delle firme locali.
        piano = verifica_memoria(2048, 2064, (1, 5), (256, 1), generale=True, pubblici=256)
        self.assertEqual(_risolvi(piano).splitlines(), ["unsat", "unsat"])
        modello = piano.split("(reset)")[-1]
        ipotesi = modello.split("(assert (not (and")[0]
        for origine, parametro in ((0, 255), (1, 0)):
            stato = f"(and passo (not riporto) (> profondita 0) (= origine {origine}) (= k {parametro}))"
            self.assertEqual(_risolvi(ipotesi + f"(assert {stato})\n(check-sat)"), "sat")
        for prima, dopo in (
            ("(+ x25 8 (* k 8)) (select dati k)", "(+ x25 0 (* k 8)) (select dati k)"),
            ("(+ x25 0) origine", "(+ x25 8) origine"),
            ("(+ (posto cima) 0) x0", "(+ (posto cima) 8) x0"),
            ("(- sp 2048)", "(- sp 2032)"),
            ("(+ fondo (* 8 i))", "(+ fondo (* 16 i))"),
            ("primo_padre () Int (+ x25 8)", "primo_padre () Int fondo"),
            ("altro_padre () Int (+ (posto cima) 8)", "altro_padre () Int fondo"),
            ("(lettura_intatta (+ sp 32) parola)", "(lettura_intatta fondo parola)"),
            ("(+ 8 (* parametri 8))", "(* parametri 8)"),
        ):
            with self.subTest(alterazione=prima):
                falso = modello.replace(prima, dopo)
                self.assertNotEqual(falso, modello, prima)
                self.assertEqual(_risolvi(falso), "sat")
        for firme, byte in (((1, 256), 2064), ((0, 5), 48), ((257, 5), 2064), ((256, 1), 2048)):
            with self.subTest(firme=firme), self.assertRaises(ErroreProva):
                verifica_memoria(2048, byte, (1, 5), firme, generale=True)
        with self.assertRaisesRegex(ErroreProva, "blocco di appoggio"):
            verifica_memoria(2032, 2064, (1, 5), (256, 1), generale=True)

# SPDX-License-Identifier: Apache-2.0
"""La misura governa la riserva. Tutti i dati del padre sopravvivono ai figli."""

from dataclasses import replace
from pathlib import Path
from struct import iter_unpack, pack_into
import unittest

from tale.dimostra import _risolvi, dimostra
from tale.memoria_sospese import verifica_memoria
from tale.modello import leggi
from tale.riscontro import testo_immagine
from tale.riscontro_sospese import controlla_sospese
from tale.sospese_native import prepara_sospese


SEGMENTO = (Path(__file__).resolve().parents[1] / "esempi/segmento.tale").read_text(encoding="utf-8")
SCAMBIO = """
pubblica funzione scambio(a: Intero, b: Intero, x: Intero, y: Intero) restituisce Intero
    richiede { 0 <= a e a <= b e b <= 20 e x >= 0 e x <= 20 e y >= 0 e y <= 20 }
    diminuisce { b - a }
    garantisce { risultato == x + y }
{
    se a == b { x + y }
    altrimenti { scambio(a + 1, b, y, x) + scambio(a, b - 1, x, y) - (x + y) }
}
"""


class RiscontroMisure(unittest.TestCase):
    def test_il_limite_dipende_dalla_misura_e_non_dal_primo_argomento(self):
        programma = leggi(SEGMENTO)
        dimostra(programma)
        immagine, piano = prepara_sospese(programma)
        self.assertIn("Misura iniziale di segmento", piano)
        self.assertEqual(_risolvi(piano).splitlines(), ["unsat"] * piano.count("(check-sat)"))
        dati = testo_immagine(immagine)
        parole = [p for p, in iter_unpack("<I", dati)]
        terzo = parole.index(0xF9400A8C)
        misura = parole.index(0xAA0003F7)
        limite = parole.index(0xEB0002FF)
        riserva = parole.index(0x910006F8)
        self.assertLess(terzo, misura)
        self.assertLess(misura, limite)
        self.assertLess(limite, riserva)
        casi = (
            (terzo, 0xF940068C),
            (misura, 0xAA0003F3),
            (limite, 0xEB00027F),
            (riserva, 0x91000678),
            (parole.index(0xF9000B2C), 0xF9000B35),
            (parole.index(0xF9400B2C), 0xF9400F2C),
            (parole.index(0xF84107EC), 0xF84107F3),
            (parole.index(0xF90023E0), 0xF9001FE0),
        )
        self.altera(programma, dati, casi)

    def test_ripristina_anche_gli_ultimi_due_parametri_prima_del_fratello(self):
        programma = leggi(SCAMBIO)
        dimostra(programma)
        immagine, piano = prepara_sospese(programma)
        self.assertIn("48 ×", piano)
        self.assertIn("Discesa da scambio, figlio 2, argomento 4", piano)
        dati = testo_immagine(immagine)
        parole = [p for p, in iter_unpack("<I", dati)]
        uscita = parole.index(0xF84107ED)
        casi = (
            (parole.index(0xA901372C), 0xA90131AD),
            (parole.index(0xA941372C), 0xA94131AD),
            (parole.index(0xF9001336), 0xF9000F36),
            (parole.index(0xF9401336), 0xF9400F36),
            (parole.index(0xF9001720), 0xF9001320),
            (uscita, 0xF84107EC),
            (uscita + 1, 0xF84107ED),
            (uscita + 2, 0xF84107F3),
            (uscita + 3, 0xF84107F5),
        )
        self.altera(programma, dati, casi)

    def altera(self, programma, dati, casi):
        for indice, nuova in casi:
            falso = bytearray(dati)
            pack_into("<I", falso, 4 * indice, nuova)
            self.assertNotEqual(dati, falso)
            with self.subTest(indice=indice), self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                controlla_sospese(falso, programma)

    def test_il_piano_non_puo_riordinare_gli_argomenti(self):
        programma = leggi(SEGMENTO)
        dati = testo_immagine(prepara_sospese(programma)[0])
        piano = programma.sospese
        prima, seconda, terza = piano.argomenti[0]
        for alterato in (replace(piano, argomenti=((prima, terza, seconda),)),
                         replace(piano, argomenti=((prima, seconda),)),
                         replace(piano, decrementi=(1,)), replace(piano, secondi=(seconda,))):
            with self.subTest(alterato=alterato), self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                controlla_sospese(dati, replace(programma, sospese=alterato))

    def test_la_misura_e_indipendente_dai_registri_salvati(self):
        piano = verifica_memoria(64, 48, (2,), 4, generale=True, pubblici=4)
        self.assertEqual(_risolvi(piano).splitlines(), ["unsat", "unsat"])
        modello = piano.split("(reset)")[-1]
        ipotesi = modello.split("(assert (not (and")[0]
        stato = "(and passo riprende (> profondita 0) (= x19 (- 42)) (= x13 67))"
        self.assertEqual(_risolvi(ipotesi + f"(assert {stato})\n(check-sat)"), "sat")
        for prima, dopo in (
            ("(+ x25 16) x12", "(+ x25 16) x13"),
            ("(+ x25 24) x13", "(+ x25 32) x13"),
            ("(store valore0 profondita x19)", "(store valore0 profondita n)"),
            ("(- 3 i)", "(- 2 i)"),
            ("(+ 40 (* posizione 8))", "(+ 24 (* posizione 8))"),
            ("(- n primo)", "n"),
        ):
            alterato = modello.replace(prima, dopo)
            self.assertNotEqual(alterato, modello, prima)
            with self.subTest(alterazione=prima):
                self.assertEqual(_risolvi(alterato), "sat")

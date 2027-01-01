# SPDX-License-Identifier: Apache-2.0
"""Una discesa mancata consuma la fase senza eseguire il suo argomento."""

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

from prove.test_induzione_percorsi import ANNIDATA

GRADINI = (Path(__file__).resolve().parents[1] / "esempi/gradini.tale").read_text(encoding="utf-8")


class RiscontroPercorsi(unittest.TestCase):
    def test_il_padre_della_chiamata_annidata_attende_la_firma_piu_interna(self):
        programma = leggi(ANNIDATA)
        immagine, piano = prepara_sospese(programma)
        self.assertIn("Guardia di conta, figlio 3", piano)
        funzione, = programma.sospese.gruppo
        firma = funzione.sospese
        self.assertGreater(firma.origini[0], firma.origini[1])
        self.assertEqual(firma.condizioni[2].valore, "figlio4$")
        falso = replace(firma, condizioni=(None, None, replace(firma.condizioni[2], valore="figlio2$")))
        interna = replace(funzione, sospese=falso)
        richiesta = replace(interna, sospese=replace(falso, gruppo=(interna,)))
        with self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
            controlla_sospese(testo_immagine(immagine), richiesta)

    def test_il_salto_precede_ogni_argomento_e_consegna_due_zeri(self):
        programma = leggi(GRADINI)
        dimostra(programma)
        immagine, piano = prepara_sospese(programma)
        self.assertIn("Guardia di gradini, figlio 2", piano)
        self.assertEqual(_risolvi(piano).splitlines(), ["unsat"] * piano.count("(check-sat)"))
        dati = testo_immagine(immagine)
        parole = [v for v, in iter_unpack("<I", dati)]
        i = parole.index(0xF9000BFF)
        self.assertEqual(parole[i + 3], 0xF9400680)  # primo campo del fratello
        for caso, posto, mutante in (
            ("legge una parola del padre", i - 9, 0xF9400280),
            ("legge il fratello ancora da avviare", i - 9, 0xF9400E80),
            ("scruta il registro di fase", i - 2, 0xF10002DF),
            ("salta quando la condizione è falsa", i - 1, parole[i - 1] ^ 1),
            ("entra nel calcolo dal secondo operando", i - 1, parole[i - 1] + 32),
            ("azzera gli argomenti", i, 0xF90003FF),
            ("lascia una parola precedente", i, 0xF9000BE0),
            ("azzera due volte la prima parola", i + 1, 0xF9000BFF),
            ("salta la copia di ripresa", i + 2, parole[i + 2] + 1),
            ("riavvia il calcolo saltato", i + 2, 0x14000001),
            ("prende il dato dalla proiezione sbagliata", i + 3, 0xF9400A80),
        ):
            falso = bytearray(dati)
            self.assertNotEqual(parole[posto], mutante)
            pack_into("<I", falso, 4 * posto, mutante)
            with self.subTest(alterazione=caso), self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                controlla_sospese(falso, programma)

    def test_anche_con_byte_coerenti_il_corpo_decide_la_guardia_e_i_dati(self):
        programma = leggi(GRADINI)
        funzione, = programma.sospese.gruppo
        piano = funzione.sospese
        _, condizione = piano.condizioni
        prima, seconda = piano.argomenti
        codice = testo_immagine(prepara_sospese(programma)[0])
        for nome, mutante in (
            ("ramo complementare", replace(piano, condizioni=(None, condizione.argomenti[0]))),
            ("perde la guardia", replace(piano, condizioni=())),
            ("ritarda il primo figlio", replace(piano, condizioni=(condizione, None))),
            ("condizione eccedente", replace(piano, condizioni=(None, condizione, None))),
            ("richiamo del futuro nel primo", replace(piano, argomenti=(seconda, seconda))),
            ("secondo senza dipendenza", replace(piano, argomenti=(prima, prima))),
            ("riferimento del secondo a se stesso", replace(piano, argomenti=(prima, (
                replace(seconda[0], argomenti=(replace(seconda[0].argomenti[0], valore="figlio3$"),
                                                seconda[0].argomenti[1])),)))),
        ):
            interna = replace(funzione, sospese=mutante)
            ingresso = replace(interna, sospese=replace(mutante, gruppo=(interna,)))
            with self.subTest(errore=nome), self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                controlla_sospese(codice, ingresso)

    def test_corto_circuito_sul_secondo_richiamo(self):
        for sinistra, op, atteso in (("==", "o", "non"), (">", "e", ">")):
            fonte = GRADINI.split("        se prima.livello")[0] + f"""
        se prima.livello {sinistra} 0 {op} gradini(prima.livello - 1).livello == 0 {{
            Quota {{ livello: n, doppio: 2 * n }}
        }} altrimenti {{ Quota {{ livello: n, doppio: n + n }} }}
    }}
}}
"""
            with self.subTest(operatore=op):
                programma = leggi(fonte)
                self.assertEqual(programma.sospese.condizioni[1].op, atteso)
                dimostra(programma)
                _, piano = prepara_sospese(programma)
                self.assertEqual(_risolvi(piano).splitlines(), ["unsat"] * piano.count("(check-sat)"))

    def test_una_fase_omessa_non_richiede_la_misura_del_figlio(self):
        piano = verifica_memoria(32, 48, (2,), (1,), generale=True, pubblici=1,
                                 esiti=((2, 2),), uscite=2, condizioni=(True, True))
        modello = piano.split("(reset)")[-1]
        self.assertEqual(_risolvi(modello), "unsat")
        ipotesi = modello.split("(assert (not (and")[0]
        for stato in ("(and passo (= n 0) (= radice 0) (not esegui_primo) (not esegui_prossimo))",
                      "(and omesso (= fase 0) (= campo_figlio 1) (not esegui_prossimo))",
                      "(and omesso (= fase 1) (= campo_figlio 1) (= profondita (+ radice 1)))"):
            self.assertEqual(_risolvi(ipotesi + f"(assert (and (not riporto) {stato}))\n(check-sat)"), "sat")
        for prima, dopo in (
            ("(ite omesso 0 (select ingresso lettura))", "(select ingresso lettura)"),
            ("(store ingresso lettura 0)", "(store ingresso lettura 1)"),
            ("(deposito k) 8) (provvisorio parola)", "(provvisorio k) 8) (provvisorio parola)"),
            ("(ite esegui_primo (stato (+ profondita 1) figlio1)", "(ite true (stato (+ profondita 1) figlio1)"),
            ("(ite esegui_prossimo (stato profondita figlio2)", "(ite true (stato profondita figlio2)"),
        ):
            with self.subTest(mutante=prima):
                alterato = modello.replace(prima, dopo, 1)
                self.assertNotEqual(alterato, modello, prima)
                self.assertEqual(_risolvi(alterato), "sat")

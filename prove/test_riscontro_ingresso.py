# SPDX-License-Identifier: Apache-2.0
"""La prima visita privata riceve il parametro esatto dopo il controllo pubblico."""

from dataclasses import replace
from struct import iter_unpack, pack_into
import unittest
from unittest.mock import patch

from prove.test_induzione_ingresso import BINARIA, COPPIA, RECIPROCA, SINGOLA
from tale import memoria_sospese, nativo, sospese_native
from tale.dimostra import _risolvi, dimostra
from tale.modello import leggi
from tale.riscontro import testo_immagine
from tale.riscontro_sospese import controlla_sospese


def calcolo(fonte, espressione="primo - secondo"):
    return (fonte.replace("numero: Intero", "primo: Intero, secondo: Intero")
            .replace("numero >= 2 e numero <= 100",
                     "primo >= 2 e primo <= 100 e secondo >= 0 e secondo <= primo - 2")
            .replace("risultato == numero", f"risultato == {espressione}")
            .replace("andata(numero)", f"andata({espressione})"))


class RiscontroIngresso(unittest.TestCase):
    def test_il_modello_separa_il_dato_del_padre_dalla_fase_e_dai_figli(self):
        modello = memoria_sospese.verifica_memoria(16, 48, (3, 1), 2).split("(reset)")[-1]
        ipotesi = modello.split("(assert (not (and")[0]
        for dato in ("0", "(- 9223372036854775808)", "9223372036854775807"):
            # La misura scende anche se il valore aggiuntivo è arbitrario.
            vincolo = f"(and passo (not riporto) (> profondita 0) riprende (= x21 {dato}))"
            self.assertEqual(_risolvi(ipotesi + f"(assert {vincolo})\n(check-sat)"), "sat")
        for prima, dopo in (
            ("(store risultati (+ x25 8) x21)", "(store risultati (+ x25 16) x21)"),
            ("(store altri profondita x21)", "(store altri profondita n)"),
            ("(+ 24 (* posizione 8))", "(+ 8 (* posizione 8))"),
            ("(store risultati (+ (posto cima) 16) x0)", "(store risultati (+ (posto cima) 8) x0)"),
        ):
            alterato = modello.replace(prima, dopo)
            self.assertNotEqual(alterato, modello, prima)
            with self.subTest(alterazione=prima):
                self.assertEqual(_risolvi(alterato), "sat")

    def test_il_secondo_parametro_resta_del_padre_a_ogni_ripresa(self):
        programma = leggi(RECIPROCA)
        dimostra(programma)
        immagine, piano = sospese_native.prepara_sospese(programma)
        self.assertIn("48 ×", piano)
        self.assertIn("Secondo dato di andata, figlio 3", piano)
        self.assertEqual(_risolvi(piano).splitlines(), ["unsat"] * piano.count("(check-sat)"))
        dati = testo_immagine(immagine)
        parole = [p for p, in iter_unpack("<I", dati)]
        ingresso = parole.index(0xF84107F3)
        spinta = parole.index(0xA9005733)
        ripresa = parole.index(0xA9405733)
        primo = parole.index(0xF9000F20)
        ultimo = parole.index(0xF9000B20)
        alterazioni = [
            ("calcola il secondo sul primo nuovo", ingresso - 2, 0xAA0003E0),
            ("perde il secondo pubblico", ingresso - 1, 0xAA0003F3),
            ("non libera il deposito pubblico", ingresso, 0xF94003F3),
            ("ripristina sul secondo", ingresso, 0xF84107F5),
            ("padre senza secondo", spinta, 0xA9007F33),
            ("fase sopra il dato del padre", spinta + 1, 0xF9000736),
            ("non recupera il secondo", ripresa, 0xA9405B33),
            ("legge la fase dal parametro", ripresa + 1, 0xF9400736),
            ("primo esito a 16", primo, 0xF9000B20),
            ("fase successiva sopra il dato", primo + 2, 0xF9000736),
            ("fratello dalla misura del padre", primo + 4, 0xAA1303E0),
            ("modifica la misura anziché il secondo", primo + 5, 0xAA0003F3),
            ("ultimo esito sopra il secondo", ultimo, 0xF9000720),
            ("primo letto dalla parola di servizio", ultimo + 2, 0xF9400A80),
            ("terzo dal secondo parametro", parole.index(0xF9400A80), 0xF9400680),
        ]
        for caso, i, nuova in alterazioni:
            alterati = bytearray(dati)
            self.assertNotEqual(parole[i], nuova)
            pack_into("<I", alterati, 4 * i, nuova)
            with self.subTest(caso=caso), self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                controlla_sospese(alterati, programma)

    def test_la_scelta_del_secondo_ha_il_proprio_confronto_sui_registri_del_padre(self):
        fonte = BINARIA.replace("saldo + 1", "se n > saldo { n } altrimenti { saldo }")
        fonte = fonte.replace("n >= 0 e saldo", "n >= 0 e n <= 50 e saldo")
        fonte = fonte.replace("garantisce { risultato == saldo + n }", "garantisce { risultato >= 0 }")
        fonte = fonte.replace("garantisce { risultato == fine + 2 * inizio }", "garantisce { risultato >= 0 }")
        programma = leggi(fonte)
        dimostra(programma)
        _, piano = sospese_native.prepara_sospese(programma)
        blocco = piano.split("Secondo dato di andata, figlio 1")[1].split("(reset)")[0]
        self.assertIn("CMP CSEL", blocco)
        self.assertIn("(declare-const x21", blocco)
        self.assertEqual(_risolvi(piano).splitlines(), ["unsat"] * piano.count("(check-sat)"))

    def test_il_piano_non_puo_scambiare_i_secondi_parametri(self):
        programma = leggi(RECIPROCA)
        immagine = testo_immagine(sospese_native.prepara_sospese(programma)[0])
        prima, altra = programma.funzioni
        x, y, z = prima.sospese.secondi
        for dati in ((y, x, z), (x, y), (x, y, programma.richiede)):
            errata = replace(prima, sospese=replace(prima.sospese, secondi=dati))
            gruppo = (errata, altra)
            falso = replace(programma, funzioni=gruppo, sospese=replace(errata.sospese,
                            gruppo=gruppo, ingresso=errata.nome))
            with self.subTest(dati=dati), self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                controlla_sospese(immagine, falso)

    def test_il_limite_controlla_proprio_il_valore_da_trasferire(self):
        semplice = SINGOLA.replace("andata(numero)", "andata(numero - 1)").replace(
            "risultato == numero", "risultato == numero - 1")
        for fonte in (semplice, calcolo(SINGOLA, "primo"), calcolo(SINGOLA, "secondo + 2")):
            programma = leggi(fonte)
            dimostra(programma)
            immagine, piano = sospese_native.prepara_sospese(programma)
            parole = [p for p, in iter_unpack("<I", testo_immagine(immagine))]
            misura = parole.index(0xAA0003F3)
            with self.subTest(fonte=fonte):
                self.assertIn("Argomento iniziale per andata", piano)
                self.assertLess(misura, parole.index(0xEB00027F))
                self.assertLess(parole.index(0xEB00027F), parole.index(0x91000678))

    def test_il_confronto_sui_due_parametri_precede_la_visita_unaria(self):
        massimo = "se primo > secondo { primo } altrimenti { secondo }"
        for fonte in (SINGOLA, COPPIA):
            with self.subTest(fonte=fonte):
                programma = leggi(calcolo(fonte, massimo))
                dimostra(programma)
                _, piano = sospese_native.prepara_sospese(programma)
                blocco = piano.split("Argomento iniziale per andata")[1].split("(reset)")[0]
                self.assertIn("CMP CSEL", blocco)
                self.assertIn("(declare-const x21", blocco)
                self.assertEqual(_risolvi(piano).splitlines(), ["unsat"] * piano.count("(check-sat)"))

    def test_non_puo_sostituire_il_primo_dato_alla_misura_calcolata(self):
        programma = leggi(calcolo(COPPIA))
        dimostra(programma)
        dati = testo_immagine(sospese_native.prepara_sospese(programma)[0])
        parole = [p for p, in iter_unpack("<I", dati)]
        misura = parole.index(0xAA0003F3)
        limite = parole.index(0xEB00027F)
        riserva = parole.index(0x91000678)
        self.assertLess(misura, limite)
        self.assertLess(limite, riserva)
        for caso, posizione, nuova in (
            ("elude il requisito", misura - 7, 0x14000001),
            ("primo letto da x21", misura - 6, 0xAA1503E0),
            ("secondo letto da x19", misura - 4, 0xAA1303E0),
            ("somma al posto della differenza", misura - 2, 0xAB000020),
            ("salta in caso di riporto", misura - 1, parole[misura - 1] ^ 4),
            ("usa il secondo parametro", misura, 0xAA1503F3),
            ("lascia il primo in x19", misura, 0xAA0003F5),
            ("confronta il secondo parametro", limite, 0xEB0002BF),
            ("riserva sulla seconda misura", riserva, 0x910006B8),
            ("legge ancora il parametro pubblico", parole.index(0xAB18037C) + 2, 0xAA1503E0),
        ):
            alterati = bytearray(dati)
            self.assertNotEqual(parole[posizione], nuova)
            pack_into("<I", alterati, posizione * 4, nuova)
            with self.subTest(caso=caso), self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                controlla_sospese(alterati, programma)

    def test_il_dominio_si_legge_con_il_nome_pubblico(self):
        for fonte in (SINGOLA, COPPIA):
            with self.subTest(fonte=fonte):
                programma = leggi(fonte)
                dimostra(programma)
                _, piano = sospese_native.prepara_sospese(programma)
                self.assertIn("Ingresso diretto da ingresso a andata in x19, senza cornice", piano)
                self.assertIn("32 ×", piano)
                self.assertIn("Dominio iniziale di ingresso", piano)
                self.assertIn("Guardia terminale di andata", piano)
                self.assertNotIn("Guardia terminale di ingresso", piano)
                self.assertEqual(_risolvi(piano).splitlines(), ["unsat"] * piano.count("(check-sat)"))

    def test_rifiuta_una_delega_modificata_anche_se_i_byte_coincidono(self):
        programma = leggi(COPPIA)
        dati = testo_immagine(sospese_native.prepara_sospese(programma)[0])
        pianificata = programma.sospese
        prima, seconda = programma.funzioni
        argomento, = programma.corpo.argomenti
        errata = replace(prima, sospese=replace(prima.sospese, ingresso=seconda.nome))
        alterazioni = [
            ("misura pubblica", replace(programma, misura=argomento)),
            ("argomento diverso", replace(programma, corpo=replace(
                programma.corpo, argomenti=(replace(argomento, valore="altro"),)))),
            ("chiamata annidata", replace(programma, corpo=replace(
                programma.corpo, argomenti=(programma.corpo,)))),
            ("richiamo nascosto nel nome", replace(programma, corpo=replace(
                programma.corpo, argomenti=(replace(argomento, argomenti=(programma.corpo,)),)))),
            ("chiama la seconda", replace(programma, corpo=replace(programma.corpo, valore=seconda.nome))),
            ("piano della seconda", replace(programma, sospese=replace(pianificata, ingresso=seconda.nome))),
            ("passo della seconda", replace(programma, sospese=replace(
                pianificata, passo=seconda.sospese.passo))),
            ("ingresso ricorsivo", replace(programma, sospese=replace(pianificata, ingresso=None))),
            ("gruppo troncato", replace(programma, sospese=replace(pianificata, gruppo=(prima,)))),
            ("privata con altra delega", replace(programma, funzioni=(errata, seconda),
                sospese=replace(pianificata, gruppo=(errata, seconda)))),
        ]
        for caso, alterato in alterazioni:
            with self.subTest(caso=caso), self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                controlla_sospese(dati, alterato)

    def test_il_salto_non_puo_eludere_il_requisito_ne_aggiungere_un_padre(self):
        completa = nativo._Codice.completa
        for fonte in (SINGOLA, COPPIA):
            programma = leggi(fonte)
            dati = testo_immagine(sospese_native.prepara_sospese(programma)[0])
            parole = [p for p, in iter_unpack("<I", dati)]
            dominio = parole.index(0xEB00027F) + 2
            riserva = parole.index(0x91000678)
            prima = parole.index(0xAB18037C) + 2
            vincolo = parole.index(0xD2800040, dominio, riserva)  # MOVZ x0, 2
            alterazioni = [
                ("accetta il dominio privato", vincolo, 0xD2800000),
                ("inverte la guardia pubblica", riserva - 1, parole[riserva - 1] ^ 1),
                ("evita il requisito", dominio, 0x14000000 | (riserva - dominio)),
                ("salta alla visita senza area", riserva, 0x14000000 | (prima - riserva)),
                ("aggiunge un padre", prima, 0x91008339),
                ("visita un valore diverso", prima, 0xD1000673),
            ]
            for caso, indice, nuova in alterazioni:
                def altera(codice):
                    testo = bytearray(completa(codice))
                    self.assertEqual(testo, dati)
                    self.assertNotEqual(parole[indice], nuova)
                    pack_into("<I", testo, 4 * indice, nuova)
                    return bytes(testo)

                with self.subTest(caso=caso, private=len(programma.funzioni)):
                    with patch.object(nativo._Codice, "completa", altera):
                        with self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                            sospese_native.prepara_sospese(programma)

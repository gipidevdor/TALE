# SPDX-License-Identifier: Apache-2.0
"""La cornice cresce oltre gli immediati di CMP, STR, LDR e MOVZ."""

from struct import iter_unpack, pack_into
import unittest

from tale.dimostra import ErroreProva, _risolvi
from tale.memoria_sospese import verifica_memoria
from tale.modello import leggi
from tale.riscontro import testo_immagine
from tale.riscontro_sospese import controlla_sospese
from tale.sospese_native import prepara_sospese


def scheda(visite, campi=126):
    """I dati inattivi occupano davvero una parola ciascuno, anche se valgono zero."""

    def serie(n):
        return "stacca(" * n + "0" + ").indice" * n

    firma = ", ".join(f"c{i}: Intero" for i in range(campi))
    somma = " + ".join(serie(min(12, visite - i)) for i in range(0, visite, 12))
    return f"""struttura Carta {{ {firma} }}
variante Forma {{ Libero, Carico(Carta) }}
struttura Scheda {{ indice: Intero, resto: Forma }}
pubblica funzione stacca(n: Intero) restituisce Scheda
    richiede {{ 0 <= n e n <= 1 }}
    diminuisce {{ n }}
    garantisce {{ risultato.indice == 0 }}
{{
    se n == 0 {{ Scheda {{ indice: 0, resto: Forma.Libero }} }}
    altrimenti {{ Scheda {{ indice: {somma}, resto: Forma.Libero }} }}
}}"""


class RiscontroCorniciGrandi(unittest.TestCase):
    def controlla(self, visite, campi, cornice):
        programma = leggi(scheda(visite, campi))
        self.assertEqual(len(programma.sospese.origini), visite)
        self.assertEqual(programma.sospese.cornice, cornice)
        immagine, piano = prepara_sospese(programma)
        self.assertEqual(_risolvi(piano).splitlines(), ["unsat"] * piano.count("(check-sat)"))
        dati = testo_immagine(immagine)
        parole = [p for p, in iter_unpack("<I", dati)]
        return programma, dati, parole

    def altera(self, programma, codice, forzature):
        for nome, i, nuova in forzature:
            cambia = bytearray(codice)
            pack_into("<I", cambia, 4 * i, nuova)
            self.assertNotEqual(codice, cambia, nome)
            with self.subTest(mutante=nome), self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                controlla_sospese(cambia, programma)

    def test_il_confine_di_4096_byte_cambia_insieme_riserva_spinta_e_ripresa(self):
        _, _, piccola = self.controlla(4, 125, 4080)
        self.assertIn(0x91000339 | 4080 << 10, piccola)
        programma, dati, parole = self.controlla(5, 100, 4096)
        self.assertEqual(parole.count(0x8B1A0339), 5)
        self.assertNotIn(0xF8216B20, parole)
        indice = parole.index(0x9B1A7F18)
        spinta = parole.index(0x8B1A0339)
        ripresa = parole.index(0xCB1A0339)
        self.altera(programma, dati, (
            ("riduce la dimensione di una cella", indice - 1, 0xD280001A | 4080 << 5),
            ("perde il passo attraverso mmap", indice - 1, 0xD2800001 | 4096 << 5),
            ("usa un moltiplicatore diverso", indice, 0x9B017F18),
            ("misura lo spazio col registro della fase", parole.index(0xEB1A001F), 0xEB16001F),
            ("ripresa più corta della spinta", parole.index(0xEB1A003F), 0xF100403F),
            ("retrocede di 16 byte", ripresa, 0xD1004339),
            ("avanza con il limite", spinta, 0x8B1C0339),
            ("blocca la ripresa del secondo", parole.index(0x8B1A0339, spinta + 1), 0x91000339),
            ("fase sopra il dato del padre", parole.index(0xF9000336, ripresa), 0xF9000736),
            ("seleziona la firma vicina", parole.index(0xF10006DF), 0xF1000ADF),
        ))

    def test_tra_la_parola_4095_e_la_4096_cambia_la_scala_dell_indirizzo(self):
        programma, dati, parole = self.controlla(32, 126, 32784)
        indice = parole.index(0xF8216B20)
        self.assertEqual(parole[indice - 3], 0xF93FFF20)
        self.assertEqual(parole[indice - 1], 0xD2900001)
        self.assertEqual(parole.count(0xF8216B20), 2)
        self.altera(programma, dati, (
            ("ultima parola immediata indirizzata alla fase", indice - 3, 0xF9000320),
            ("legge la parola del blocco precedente", indice - 2, parole[indice - 2] - 1024),
            ("usa l'indice grezzo al posto dei byte", indice - 1, 0xD2820001),
            ("indirizzo scalato due volte", indice, 0xF8217B20),
            ("altera la base del trasferimento", indice, 0xF8216B00),
            ("usa l'esito come puntatore", indice, 0xF8206B20),
            ("sovrascrive l'ultima parola", indice + 2, 0xD2900001),
        ))

    def test_movk_preserva_le_parole_oltre_64_kib_in_lettura_e_scrittura(self):
        programma, dati, parole = self.controlla(65, 126, 66576)
        riserva = parole.index(0x9B1A7F18)
        alta = parole.index(0xF2A00021)
        leggi = parole.index(0xF2A00020)
        self.assertEqual(parole[alta + 1], 0xF8216B20)
        self.assertEqual(parole[leggi + 1], 0xF8606A80)
        self.altera(programma, dati, (
            ("azzera la parte alta del passo", riserva - 1, 0xF2A0001A),
            ("azzera la parte bassa del passo", riserva - 2, 0xD280001A),
            ("perde il riporto della parola 8192", alta, 0xF2A00001),
            ("corregge il registro sbagliato", alta, 0xF2A00020),
            ("il padre legge la parte bassa soltanto", leggi, 0xF2A00000),
            ("scala il deposito nella lettura", leggi + 1, 0xF8607A80),
        ))

    def test_il_limite_di_mmap_comprende_la_radice_e_tutte_le_parole(self):
        # Controllo dell'indice arbitrario senza costruire un'immagine al
        # limite teorico di 256 argomenti e 256 risultati da 128 parole.
        byte = 264208
        dati = dict(arita=(256,), parametri=(256,), pubblici=256, generale=True,
                    esiti=((128,) * 256,), uscite=128)
        piano = verifica_memoria(3072, byte, **dati).split("(reset)")[-1]
        limite = (2**63 - 1) // byte - 1
        self.assertEqual(_risolvi(piano), "unsat")
        ipotesi = piano.split("(assert (not (and")[0]
        for parola in (510, 511, 512, 4095, 4096, 8192, 33024, 33025):
            stato = f"(and (= radice {limite}) (= x27 0) (= profondita 1) (= fase 255) (= parola {parola}))"
            with self.subTest(parola=parola):
                self.assertEqual(_risolvi(ipotesi + f"(assert {stato})\n(check-sat)"), "sat")
        for prima, dopo in (
            (f"(define-fun x26 () Int {byte})", "(define-fun x26 () Int 2064)"),
            ("(* 65536 (div (* i 8) 65536))", "0"),
            ("(ite (< i 4096) (* 8 i)", "(ite (< i 4097) (* 8 (mod i 4096))"),
            ("(* 8 i)", "(* 16 i)"),
            (f"(<= misura64 {limite})", f"(<= misura64 {limite+1})"),
            ("(* (+ radice 1) x26)", "(* radice x26)"),
        ):
            with self.subTest(alterazione=prima):
                alterato = piano.replace(prima, dopo)
                self.assertNotEqual(alterato, piano, prima)
                self.assertEqual(_risolvi(alterato), "sat")
        with self.assertRaises(ErroreProva):
            verifica_memoria(3072, byte - 16, **dati)

    def test_il_peso_di_una_cornice_con_tutti_i_figli_omessi_e_misura_zero(self):
        # A misura nulla non si scende, ma ogni visita saltata ha ancora
        # una fase e un turno di ritorno, anche con una cornice da 4 KiB.
        for fratelli, parole in ((3, 2), (5, 102)):
            byte = 16 * ((fratelli * parole + 3) // 2)
            modello = verifica_memoria(1056, byte, (fratelli,), (1,), pubblici=1,
                                       esiti=((parole,) * fratelli,), uscite=parole,
                                       condizioni=(True,) * fratelli).split("(reset)")[-1]
            with self.subTest(fratelli=fratelli):
                self.assertEqual(_risolvi(modello), "unsat")
                ipotesi = modello.split("(assert (not (and")[0]
                stato = ("(and (= profondita 0) (= radice 0) passo (not esegui_primo)"
                         " (not esegui_prossimo) (= costo " + str(fratelli + 1) + "))")
                self.assertEqual(_risolvi(ipotesi + f"(assert {stato})\n(check-sat)"), "sat")
                falso = modello.replace("(= futuri (- figli 2))", "(= futuri (- figli 1))")
                self.assertNotEqual(falso, modello)
                self.assertEqual(_risolvi(falso), "sat")

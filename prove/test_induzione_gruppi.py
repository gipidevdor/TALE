# SPDX-License-Identifier: Apache-2.0
"""Induzione simultanea e corrispondenza delle riprese con le chiamate."""

from dataclasses import replace
import subprocess
import unittest

from tale.dimostra import ErroreProva, dimostra, gruppi_di_prova
from tale.modello import leggi


PARITÀ = """
pubblica funzione pari(numero: Intero) restituisce Intero
    richiede { numero >= 0 }
    diminuisce { numero }
    garantisce { risultato >= 0 e risultato <= 1 }
    garantisce { numero == 0 implica risultato == 1 }
    garantisce { numero == 1 implica risultato == 0 }
{
    se numero == 0 { 1 } altrimenti { dispari(numero - 1) }
}

funzione dispari(indice: Intero) restituisce Intero
    richiede { indice >= 0 }
    diminuisce { indice }
    garantisce { risultato >= 0 e risultato <= 1 }
    garantisce { indice == 0 implica risultato == 0 }
    garantisce { indice == 1 implica risultato == 1 }
{
    se indice > 0 { pari(indice - 1) } altrimenti { 0 }
}
"""

PASSO = "risali(n - 1) - risali(n - 2) + risali(n - 3) + 2"
TRE = f"""
pubblica funzione risali(n: Intero) restituisce Intero
    richiede {{ n >= 0 }}
    diminuisce {{ n }}
    garantisce {{ risultato == n }}
{{
    se n < 3 {{ n }} altrimenti {{ {PASSO} }}
}}
"""


class InduzioneGruppi(unittest.TestCase):
    def test_il_gruppo_ha_due_prove_distinte_sulla_stessa_misura(self):
        programma = leggi(PARITÀ)
        gruppi = [[f.nome for f in g] for g in gruppi_di_prova(programma)]
        self.assertEqual(gruppi, [["pari", "dispari"]])
        formule = dimostra(programma)
        self.assertEqual(formule.count("(reset)"), 1)
        self.assertEqual(formule.count("Misura ricorsiva negativa all'ingresso"), 2)
        self.assertEqual(formule.count("Misura ricorsiva non decrescente"), 2)
        for nome in ("pari", "dispari"):
            self.assertEqual(formule.count(f"Precondizione di {nome} violata"), 1)
        risposte = subprocess.check_output(["z3", "-in", "-smt2"], input=formule,
                                           text=True, timeout=10)
        self.assertEqual(risposte.splitlines(), ["unsat"] * formule.count("(check-sat)"))

    def test_ramo_terminale_privato_e_ipotesi_del_chiamante(self):
        # La pubblica può dimostrare la sua tesi usando il contratto della
        # privata. Il caso base della privata deve comunque essere verificato.
        errato = PARITÀ.replace("altrimenti { 0 }", "altrimenti { 1 }")
        with self.assertRaisesRegex(ErroreProva, "Funzione dispari.*Garanzia violata.*indice = 0"):
            dimostra(leggi(errato))
        # Nessuna proprietà del corpo privato è disponibile al chiamante.
        debole = PARITÀ.replace("garantisce { indice == 0 implica risultato == 0 }", "")
        with self.assertRaisesRegex(ErroreProva, "Garanzia violata.*numero = 1"):
            dimostra(leggi(debole))

    def test_dominio_reciproco_anche_con_parametri_di_nome_diverso(self):
        for condizione, funzione in [("numero", "pari"), ("indice", "dispari")]:
            testo = PARITÀ.replace(f"richiede {{ {condizione} >= 0 }}",
                                   f"richiede {{ {condizione} > 0 }}")
            with self.subTest(funzione=funzione), self.assertRaisesRegex(
                    ErroreProva, f"Precondizione di {funzione} violata"):
                dimostra(leggi(testo))

    def test_un_controllo_per_ogni_figlio(self):
        programma = leggi(TRE)
        piano = programma.sospese
        self.assertEqual(piano.decrementi, (1, 2, 3))
        self.assertEqual(piano.destinazioni, ("risali",) * 3)
        self.assertEqual(piano.cornice, 32)
        formule = dimostra(programma)
        self.assertEqual(formule.count("Misura ricorsiva non decrescente"), 3)
        self.assertEqual(formule.count("cambia la guardia o il parametro"), 3)
        for k in (1, 2, 3):
            with self.subTest(k=k), self.assertRaisesRegex(ErroreProva, "Precondizione di risali"):
                dimostra(leggi(TRE.replace(f"risali(n - {k})", "risali(n - 4)")))
        for cambiamento, causa in [
            (replace(piano, decrementi=(1, 2, 1)), "sospesa 3"),
            (replace(piano, destinazioni=("risali", "diversa", "risali")), "sospesa 2"),
            (replace(piano, decrementi=(1, 2)), "numero di riprese"),
        ]:
            with self.subTest(causa=causa), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(replace(programma, sospese=cambiamento))

    def test_cornice_allineata_e_capiente_per_le_riprese(self):
        for quanti in (3, 4, 5, 6, 9):
            # Anche i termini annullati dal fattore zero vanno calcolati.
            corpo = "risali(n - 1) + 1" + " + 0 * risali(n - 1)" * (quanti - 1)
            programma = leggi(TRE.replace(PASSO, corpo))
            piano = programma.sospese
            self.assertEqual(len(piano.decrementi), quanti)
            self.assertEqual(piano.cornice, 16 * ((quanti + 2) // 2))
            dimostra(programma)
            for byte in (piano.cornice - 16, piano.cornice - 1):
                with self.subTest(quanti=quanti, byte=byte), self.assertRaisesRegex(ErroreProva, "Cornice"):
                    dimostra(replace(programma, sospese=replace(piano, cornice=byte)))

    def test_il_gruppo_riserva_lo_spazio_per_la_privata_con_piu_figli(self):
        richiamo = "pari(indice - 1)"
        passo = " - ".join((richiamo, "0 * dispari(indice - 1)", "0 * " + richiamo,
                            "0 * dispari(indice - 1)", "0 * " + richiamo))
        programma = leggi(PARITÀ.replace(richiamo, passo))
        pubblica, privata = programma.sospese.gruppo
        self.assertEqual(pubblica.sospese.destinazioni, ("dispari",))
        self.assertEqual(privata.sospese.destinazioni, ("pari", "dispari", "pari", "dispari", "pari"))
        self.assertEqual((pubblica.sospese.cornice, privata.sospese.cornice), (48, 48))
        formule = dimostra(programma)
        self.assertEqual(formule.count("Misura ricorsiva non decrescente"), 6)
        self.assertEqual(formule.count("cambia la guardia o il parametro"), 6)
        errato = passo.replace("dispari(indice - 1)", "dispari(indice - 2)", 1)
        with self.assertRaisesRegex(ErroreProva, "Funzione dispari.*Precondizione di dispari"):
            dimostra(leggi(PARITÀ.replace(richiamo, errato)))

    def test_non_provare_una_copia_diversa_dal_gruppo_nativo(self):
        programma = leggi(PARITÀ)
        pubblica, privata = programma.sospese.gruppo
        falsa = replace(privata, corpo=pubblica.corpo)
        for alterato in [
            replace(programma, funzioni=(falsa,)),
            replace(programma, sospese=replace(programma.sospese, gruppo=(pubblica, falsa))),
            replace(programma, sospese=replace(programma.sospese, gruppo=(privata, pubblica))),
            replace(programma, sospese=replace(programma.sospese, gruppo=())),
        ]:
            with self.assertRaisesRegex(ErroreProva, "Gruppo ricorsivo incoerente"):
                dimostra(alterato)

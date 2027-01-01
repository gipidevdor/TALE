# SPDX-License-Identifier: Apache-2.0
"""Dal sorgente al lotto, una visita per richiamo e tutte le sue parole."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tale.dimostra import ErroreProva, dimostra
from tale.modello import Errore, leggi


RADICE = Path(__file__).resolve().parents[1]
TURNI = (RADICE / "esempi/turni.tale").read_text(encoding="utf-8")
CONSEGNA = (RADICE / "esempi/consegna.tale").read_text(encoding="utf-8")
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"

ATTESA = """struttura Richiesta { durata: Intero, acceso: Logico }
variante Luce { Spenta, Accesa(Intero) }

pubblica funzione attesa(dato: Richiesta) restituisce Luce
    richiede { dato.durata >= 0 }
    diminuisce { dato.durata }
    garantisce { esamina risultato {
        caso Spenta { non dato.acceso }
        caso Accesa(n) { dato.acceso e n == dato.durata }
    } }
{
    se dato.durata == 0 {
        se dato.acceso { Luce.Accesa(0) } altrimenti { Luce.Spenta }
    }
    altrimenti {
        esamina attesa(Richiesta { durata: dato.durata - 1, acceso: dato.acceso }) {
            caso Spenta { Luce.Spenta }
            caso Accesa(n) { Luce.Accesa(n + 1) }
        }
    }
}
"""

COPIA = """variante Lista[T] fino a 2 { Fine, Nodo(Passo[T]) }
struttura Passo[T] { testa: T, coda: Lista[T] }

pubblica funzione copia(lista: Lista[Intero], giri: Intero) restituisce Lista[Intero]
    richiede { giri >= 0 }
    diminuisce { giri }
    garantisce { risultato == lista }
{
    se giri == 0 { lista }
    altrimenti { copia(lista, giri - 1) }
}
"""


AVANZA = """struttura Tempo { codice: Intero, passi: Intero }
variante Fase { Conclusa(Intero), Attiva(Tempo) }

pubblica funzione avanza(stato: Fase) restituisce Fase
    richiede { esamina stato { caso Conclusa(c) { vero } caso Attiva(p) { p.passi > 0 } } }
    diminuisce { esamina stato { caso Conclusa(c) { 0 } caso Attiva(p) { p.passi } } }
    garantisce { esamina stato { caso Conclusa(c) { risultato == stato } caso Attiva(p) { risultato == Fase.Conclusa(p.codice) } } }
{
    esamina stato {
        caso Conclusa(c) { stato }
        caso Attiva(p) {
            sia prossimo = Tempo { codice: p.codice, passi: p.passi - 1 }
            avanza(se p.passi == 1 { Fase.Conclusa(p.codice) } altrimenti { Fase.Attiva(prossimo) })
        }
    }
}"""


RISALI = """struttura Quadro { indice: Intero, acceso: Logico }
pubblica funzione risali(n: Intero) restituisce Quadro
    richiede { n >= 0 e n <= 20000 }
    diminuisce { n }
    garantisce { risultato.indice == n e risultato.acceso == (n > 0) }
{
    se n == 0 { Quadro { indice: 0, acceso: falso } }
    altrimenti {
        sia ieri = risali(n - 1)
        sia totale = risali(0).indice + risali(0).indice + risali(0).indice + risali(0).indice
        Quadro { indice: ieri.indice + totale + 1, acceso: non risali(0).acceso }
    }
}
"""


DISTANZA = """variante Distanza { Qui, Passi(Intero) }

pubblica funzione distanza(n: Intero) restituisce Distanza
    richiede { 0 <= n e n <= 16 }
    diminuisce { n }
    garantisce { risultato == se n == 0 { Distanza.Qui } altrimenti { Distanza.Passi(n) } }
{
    se n == 0 { Distanza.Qui }
    altrimenti {
        esamina distanza(n - 1) {
            caso Qui { Distanza.Passi(1) }
            caso Passi(k) {
                esamina distanza(k - 1) {
                    caso Qui { Distanza.Passi(2) }
                    caso Passi(j) { Distanza.Passi(j + 2) }
                }
            }
        }
    }
}
"""


CAMMINO = """struttura Esito { passi: Intero, pronto: Logico }
pubblica funzione cammino(n: Intero) restituisce Esito
    richiede { 0 <= n e n <= 16 }
    diminuisce { n }
    garantisce { risultato.passi == n e risultato.pronto == (n > 0) }
{
    se n == 0 { Esito { passi: 0, pronto: falso } }
    altrimenti {
        sia vicino = cammino(n - 1)
        Esito { passi: vicino.passi + 1, pronto: n == 1 o (vicino.pronto e non cammino(vicino.passi - 1).pronto o n > 2) }
    }
}"""


def ampia():
    campi = ", ".join(f"c{i}: Intero" for i in range(128))
    altri = ", ".join(f"c{i}: 0" for i in range(1, 128))
    return f"""struttura Scheda {{ {campi} }}

pubblica funzione trasferimento(dato: Scheda, altro: Scheda) restituisce Scheda
    richiede {{ dato.c0 >= 0 }}
    diminuisce {{ dato.c0 }}
    garantisce {{ risultato == altro }}
{{
    se dato.c0 == 0 {{ altro }}
    altrimenti {{ trasferimento(Scheda {{ c0: dato.c0 - 1, {altri} }}, altro) }}
}}"""


def larga(campi):
    firma = ", ".join(f"c{i}: Intero" for i in range(campi))
    altri = ", ".join(f"c{i}: {i}" for i in range(1, campi))
    somma = " + ".join(["tavola(n - 1, dato).c0"] * 3)
    return f"""struttura Riga {{ {firma} }}
pubblica funzione tavola(n: Intero, dato: Riga) restituisce Riga
    richiede {{ n >= 0 e n <= 2 e dato.c0 == 0 }}
    diminuisce {{ n }}
    garantisce {{ risultato.c0 == 0 }}
{{
    se n == 0 {{ dato }}
    altrimenti {{ Riga {{ c0: {somma}, {altri} }} }}
}}"""


class RicorsioneComposta(unittest.TestCase):
    def calcola(self, testo, dati, atteso, codice=0):
        with tempfile.TemporaryDirectory() as spazio:
            sorgente = Path(spazio) / "prova.tale"
            sorgente.write_text(testo, encoding="utf-8")
            modi = ("--interpreta", "--compila") if NATIVO else ("--interpreta",)
            for modo in modi:
                with self.subTest(modo=modo):
                    esito = subprocess.run(["./talec", sorgente, modo, "--lotto", "-"], cwd=RADICE,
                                           input=dati, text=True, capture_output=True, timeout=30)
                    self.assertEqual((esito.returncode, esito.stdout), (codice, atteso), esito.stderr)

    def test_tre_visite_con_due_destinazioni_e_sei_parole(self):
        programma = leggi(TURNI)
        self.assertEqual(programma.sospese.destinazioni, ("turni", "presenza", "turni"))
        self.assertEqual(programma.sospese.cornice, 64)
        self.calcola(TURNI, "0\n1\n2\n7\n12\n", "0 0\n1 1\n2 4\n7 49\n12 144\n")
        self.calcola(TURNI, "7\n21\n", "", 1)

    def test_sei_figli_riusano_lo_stesso_livello_anche_in_profondita(self):
        programma = leggi(RISALI)
        self.assertEqual(len(programma.sospese.origini), 6)
        self.assertEqual(programma.sospese.cornice, 112)
        self.calcola(RISALI, "0\n1\n10001\n", "0 0\n1 1\n10001 1\n")

    def test_solo_il_terzo_arco_cambia(self):
        for dato, diagnosi in [("giorni", "non decrescente"), ("giorni - 3", "Precondizione")]:
            with self.subTest(dato=dato), self.assertRaisesRegex(ErroreProva, diagnosi):
                dimostra(leggi(TURNI.replace("turni(giorni - 2)", f"turni({dato})")))

    def test_cornici_prima_e_dopo_il_limite_dell_immediato(self):
        # 1 fase, 128 ingressi e tre risultati da 127 parole.
        testo = larga(127)
        self.assertEqual(leggi(testo).sospese.cornice, 4080)
        riga = " ".join(map(str, range(127))) + "\n"
        self.calcola(testo, "2 " + riga, riga)
        # Con 128 campi l'ultimo esito supera anche le 512 parole.
        estesa = larga(128)
        self.assertEqual(leggi(estesa).sospese.cornice, 4112)
        riga = " ".join(map(str, range(128))) + "\n"
        self.calcola(estesa, "2 " + riga, riga)

    def test_leggere_piu_campi_con_sia_non_aggiunge_un_richiamo(self):
        testo = TURNI.replace("ieri.mattina + 1", "ieri.mattina + 1 + (ieri.sera - ieri.sera)", 1)
        programma = leggi(testo)
        self.assertEqual(len(programma.sospese.origini), 3)
        self.calcola(testo, "6\n", "6 36\n")

    def test_il_figlio_interno_precede_il_fratello_che_lo_usa(self):
        testo = TURNI.replace("turni(giorni - 2)", "turni(turni(giorni - 2).mattina)")
        piano = leggi(testo).sospese
        self.assertEqual(piano.argomenti[3][0].valore, "figlio5$")
        self.calcola(testo, "3\n", "3 9\n")

    def test_esamina_il_caso_del_figlio_prima_di_calcolare_il_nuovo_ingresso(self):
        programma = leggi(DISTANZA)
        self.assertEqual(len(programma.sospese.origini), 2)
        self.calcola(DISTANZA, "0\n1\n2\n5\n", "0 0\n1 1\n1 2\n1 5\n")
        with self.assertRaisesRegex(ErroreProva, "Precondizione di distanza.*n = 2"):
            dimostra(leggi(DISTANZA.replace("distanza(k - 1)", "distanza(k - 2)")))

    def test_il_corto_circuito_salta_anche_il_dominio_della_seconda_visita(self):
        self.calcola(CAMMINO, "0\n1\n2\n8\n", "0 0\n1 1\n2 1\n8 1\n")
        with self.assertRaisesRegex(ErroreProva, "Precondizione di cammino.*n = 1"):
            dimostra(leggi(CAMMINO.replace("n == 1 o (vicino.pronto e", "n == 0 o (n > 0 e")))

    def test_la_chiamata_privata_riceve_la_parola_logica_del_risultato(self):
        # «Logico» è un tipo del sorgente, la parola della firma interna vale 0 o 1.
        testo = CAMMINO.replace("cammino(vicino.passi - 1).pronto",
                               "prova(vicino.passi - 1, vicino.pronto).pronto")
        testo += """
funzione prova(livello: Intero, acceso: Logico) restituisce Esito
    richiede { 0 <= livello e livello <= 16 e acceso }
    diminuisce { livello }
    garantisce { risultato.passi == livello e risultato.pronto == (livello > 0) }
{
    se livello == 0 { Esito { passi: 0, pronto: falso } }
    altrimenti { Esito { passi: cammino(livello - 1).passi + 1, pronto: acceso } }
}
"""
        self.calcola(testo, "1\n2\n5\n", "1 1\n2 1\n5 1\n")
        with self.assertRaisesRegex(Errore, "Logico"):
            leggi(testo.replace("vicino.passi - 1, vicino.pronto", "vicino.passi - 1, 1"))

    def test_il_caso_base_legge_ancora_il_codice_dopo_aver_scritto_l_indice(self):
        programma = leggi(CONSEGNA)
        self.assertEqual(programma.sospese.cornice, 80)
        self.assertEqual([len(f.tipi_uscita) for f in programma.sospese.gruppo], [4, 2])
        self.calcola(CONSEGNA, "42 0\n-7 1\n42 2\n-9 10001\n", "0 42 0 0\n0 -7 0 0\n0 42 0 0\n0 -9 0 0\n")
        self.calcola(CONSEGNA, "42 0\n42 -1\n", "", 1)

    def test_ricorsione_diretta_su_campo_logico_e_variante(self):
        self.calcola(ATTESA, "0 0\n0 1\n17 0\n17 1\n", "0 0\n1 0\n0 0\n1 17\n")
        self.calcola(ATTESA, "1 0\n1 2\n", "", 1)
        with self.assertRaisesRegex(ErroreProva, "Garanzia"):
            dimostra(leggi(ATTESA.replace("n + 1", "n + 0")))

    def test_indice_e_campi_inattivi_cambiano_insieme(self):
        self.calcola(AVANZA, "0 9 0 0\n1 0 8 3\n", "0 9 0 0\n0 8 0 0\n")
        for riga in ("0 9 0 1", "1 4 8 1", "2 0 0 0"):
            with self.subTest(riga=riga):
                self.calcola(AVANZA, f"0 9 0 0\n{riga}\n", "", 1)

    def test_firma_piena_di_256_parole_e_risultato_di_128(self):
        testo = ampia()
        self.assertEqual(leggi(testo).sospese.cornice, 3088)
        dati = " ".join(map(str, range(1, 257)))
        atteso = " ".join(map(str, range(129, 257)))
        self.calcola(testo, dati + "\n", atteso + "\n")

    def test_copia_con_capienza_e_rifiuto_atomico(self):
        riga = "1 11 1 -8 0"
        self.calcola(COPIA, f"{riga} 7\n0 0 0 0 0 0\n", f"{riga}\n0 0 0 0 0\n")
        for dato in ("2 0 0 0 0", "0 0 0 0 1", "1 11 1 -8 1"):
            with self.subTest(dato=dato):
                self.calcola(COPIA, f"{riga} 7\n{dato} 2\n", "", 1)

    def test_ogni_verso_deve_diminuire(self):
        for arco in ("passi: dato.passi - 1 }\n", "passi: dato.passi - 1 })"):
            self.assertIn(arco, CONSEGNA)
            with self.subTest(arco=arco), self.assertRaisesRegex(ErroreProva, "non decrescente"):
                dimostra(leggi(CONSEGNA.replace(arco, arco.replace(" - 1", ""))))

    def test_la_misura_non_puo_richiamare_il_gruppo(self):
        with self.assertRaisesRegex(Errore, "misura"):
            leggi(ATTESA.replace("diminuisce { dato.durata }", "diminuisce { attesa(dato) }"))

    def test_due_visite_in_rami_alternativi_scelgono_la_stessa_coda(self):
        testo = COPIA.replace("copia(lista, giri - 1)", "se giri == 1 { copia(lista, 0) } "
                              "altrimenti { copia(lista, giri - 1) }")
        riga = "1 11 1 -8 0"
        self.calcola(testo, f"{riga} 1\n{riga} 5\n", f"{riga}\n{riga}\n")

    def test_diagnosi_prima_del_codice(self):
        for prima, dopo, causa in [
            ("inoltra(Stato.InViaggio(prossimo))", "inoltra(prossimo)", "Stato"),
            ("caso InViaggio(p) { p }", "caso InViaggio(p) { stato.codice }", "campo"),
            ("dato.durata - 1", "attesa(dato)", "Intero"),
        ]:
            with self.subTest(dopo=dopo), self.assertRaisesRegex(Errore, causa):
                fonte = ATTESA if "durata" in prima else CONSEGNA
                leggi(fonte.replace(prima, dopo))

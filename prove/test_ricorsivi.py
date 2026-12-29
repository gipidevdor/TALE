# SPDX-License-Identifier: Apache-2.0
"""Confine tra l'ottavo elemento ammesso e il nono elemento perso."""

import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tale.dimostra import ErroreProva, dimostra
from tale.modello import Errore, leggi


LISTA = """variante Lista[T] fino a 8 { Fine, Nodo(Passo[T]) }
struttura Passo[T] { testa: T, coda: Lista[T] }
"""


def anteponi(coda, testa="valore"):
    return f"Lista[Intero].Nodo(Passo[Intero] {{ testa: {testa}, coda: {coda} }})"


def almeno(quanti):
    espressione = "vero"
    for indice in reversed(range(quanti)):
        dato = "lista" if indice == 0 else f"p{indice - 1}.coda"
        espressione = (f"esamina {dato} {{ caso Fine {{ falso }} "
                       f"caso Nodo(p{indice}) {{ {espressione} }} }}")
    return espressione


def inserimento(corpo, requisito="", garanzia="risultato == risultato"):
    return LISTA + f"""
pubblica funzione inserisci(lista: Lista[Intero], valore: Intero) restituisce Lista[Intero]
    {requisito}
    garantisce {{ {garanzia} }}
{{ {corpo} }}
"""


def parole(valori):
    return [parola for x in valori for parola in (1, x)] + [0] * (17 - 2 * len(valori))


class Ricorsivi(unittest.TestCase):
    def test_lista_in_lotto_e_piano_verificabile(self):
        for modo in ("--piano", "--obblighi"):
            with self.subTest(modo=modo), tempfile.TemporaryDirectory() as cartella:
                file = Path(cartella) / "lista.smt2"
                opzioni = [modo, file] if modo == "--obblighi" else [modo]
                testo = subprocess.check_output(["./talec", "esempi/lista.tale", *opzioni],
                                                encoding="utf-8", timeout=30)
                formule = file.read_text(encoding="utf-8") if modo == "--obblighi" else testo
                risposte = subprocess.check_output(["z3", "-in", "-smt2"], input=formule,
                                                    encoding="utf-8", timeout=15).splitlines()
                self.assertEqual(len(risposte), formule.count("(check-sat)"))
                self.assertGreaterEqual(len(risposte), 2)
                self.assertEqual(set(risposte), {"unsat"})

    @unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64",
                         "richiede macOS su Apple Silicon")
    def test_lotto_di_liste_incluso_il_termine_e_la_parte_inattiva(self):
        comando = ["./talec", "esempi/lista.tale", "--compila", "--lotto", "-"]

        def lotto(*righe):
            testo = "".join(" ".join(map(str, riga)) + "\n" for riga in righe)
            return subprocess.run(comando, input=testo, capture_output=True, text=True, timeout=30)

        vuota = parole([])
        piena = parole([-5, *range(7)])
        esito = lotto(vuota, piena, parole([0, 7]))
        self.assertEqual((esito.returncode, esito.stdout), (0, "0\n-5\n0\n"), esito.stderr)
        for errata in ([*piena[:-1], 1], [0, 0, 1, *vuota[3:]]):
            rifiuto = lotto(piena, errata)
            self.assertEqual((rifiuto.returncode, rifiuto.stdout), (1, ""))
            self.assertIn("riga 2", rifiuto.stderr.lower())

    def test_la_coda_recupera_tutta_la_capacità(self):
        programma = LISTA + """
pubblica funzione coda(lista: Lista[Intero]) restituisce Lista[Intero]
    garantisce { esamina lista { caso Fine { risultato == lista }
                                 caso Nodo(passo) { risultato == passo.coda } } }
{ esamina lista { caso Fine { Lista[Intero].Fine } caso Nodo(passo) { passo.coda } } }
"""
        risultato = leggi(programma)
        self.assertEqual(len(risultato.parametri), 17)
        self.assertEqual(len(risultato.componenti), 16)
        dimostra(risultato)

    def test_ottavo_nodo_e_nono_rifiutato(self):
        dato = "Lista[Intero].Fine"
        for _ in range(8):
            dato = anteponi(dato, "0")
        # Anche una cifra nulla richiede un posto per il suo indice di caso.
        dimostra(leggi(inserimento(dato)))
        with self.assertRaisesRegex(ErroreProva, "Controesempio"):
            dimostra(leggi(inserimento(anteponi(dato, "0"))))

    def test_ingresso_pieno_anche_con_dati_nulli(self):
        piena = almeno(8)
        testo = inserimento(anteponi("lista"), f"richiede {{ {piena} e valore == 0 }}")
        with self.assertRaisesRegex(ErroreProva, "Controesempio"):
            dimostra(leggi(testo))

    def test_la_proiezione_della_testa_non_nasconde_la_perdita(self):
        testo = LISTA + f"""
pubblica funzione testa(lista: Lista[Intero], valore: Intero) restituisce Intero
    garantisce {{ risultato == valore }}
{{ esamina {anteponi("lista")} {{
    caso Fine {{ 0 }}
    caso Nodo(dato) {{ dato.testa }}
}} }}
"""
        with self.assertRaisesRegex(ErroreProva, "Controesempio"):
            dimostra(leggi(testo))
        dimostra(leggi(testo.replace("    garantisce", f"    richiede {{ non ({almeno(8)}) }}\n    garantisce")))

    def test_ordine_dei_campi_dopo_la_coda(self):
        testo = inserimento(anteponi("lista"),
                            f"richiede {{ non ({almeno(8)}) }}",
                            "esamina risultato { caso Fine { falso } "
                            "caso Nodo(passo) { passo.testa == valore e passo.coda == lista } }")
        dimostra(leggi(testo.replace("testa: T, coda: Lista[T]", "coda: Lista[T], testa: T")))

    def test_dominio_vuoto_alla_nona_posizione(self):
        with self.assertRaisesRegex(ErroreProva, "Nessun valore"):
            dimostra(leggi(inserimento("lista", f"richiede {{ {almeno(9)} }}")))

    def test_dichiarazioni_fuori_limite(self):
        testo = inserimento("lista")
        for prima, dopo in (("fino a 8", ""), ("fino a 8", "fino a 0"),
                            ("fino a 8", "fino a 64"),
                            ("Fine, Nodo(Passo[T])", "Nodo(Passo[T]), Fine")):
            with self.subTest(dopo=dopo), self.assertRaises(Errore):
                leggi(testo.replace(prima, dopo))

    def test_ramo_selezionato(self):
        corpo = f"se {almeno(8)} {{ lista }} altrimenti {{ {anteponi('lista')} }}"
        garanzia = """esamina risultato {
            caso Fine { falso }
            caso Nodo(dato) { dato.testa == valore e dato.coda == lista }
        }"""
        dimostra(leggi(inserimento(corpo, garanzia="risultato == lista o " + garanzia)))
        with self.assertRaisesRegex(ErroreProva, "Controesempio"):
            dimostra(leggi(inserimento(corpo.replace("se esamina", "se non esamina"),
                                       garanzia="risultato == lista o " + garanzia)))

    @unittest.skipUnless(sys.platform == "darwin" and platform.machine() == "arm64",
                         "richiede macOS su Apple Silicon")
    def test_lista_occupata_e_rappresentazione_canonica(self):
        corpo = f"se {almeno(8)} {{ lista }} altrimenti {{ {anteponi('lista')} }}"
        with tempfile.TemporaryDirectory() as cartella:
            fonte = Path(cartella) / "inserisci.tale"
            fonte.write_text(inserimento(corpo), encoding="utf-8")
            programma = fonte.with_suffix("")
            esito = subprocess.run(["./talec", fonte, "-o", programma], capture_output=True,
                                   encoding="utf-8", timeout=30)
            self.assertEqual(esito.returncode, 0, esito.stderr)

            def esegui(dati):
                return subprocess.run([programma, *map(str, dati)], capture_output=True,
                                      encoding="utf-8", timeout=5)

            for conta in range(9):
                lista = list(range(conta))
                atteso = lista if conta == 8 else [-8, *lista]
                esito = esegui([*parole(lista), -8])
                self.assertEqual(esito.returncode, 0, esito.stderr)
                self.assertEqual(esito.stdout, " ".join(map(str, parole(atteso))) + "\n")
            for indice, valore in ((0, 2), (1, 1), (2, 1), (16, 1)):
                dati = parole([]) + [9]
                dati[indice] = valore
                esito = esegui(dati)
                self.assertEqual(esito.returncode, 65)
                self.assertEqual(esito.stdout, "")
                self.assertIn("precondizione", esito.stderr)

# SPDX-License-Identifier: Apache-2.0
"""Ordine degli argomenti e contratti privati nella derivazione di scegli."""

import os
import subprocess
import sys
import unittest
from pathlib import Path

from tale.nucleo import verifica


ESEMPI = Path(__file__).resolve().parents[1] / "esempi"
SORGENTE = (ESEMPI / "scegli.tale").read_text(encoding="utf-8")
PROVA = (ESEMPI / "scegli.prova").read_text(encoding="utf-8")


class ChiamateAnnidate(unittest.TestCase):
    def test_comando_senza_risolutore(self):
        esito = subprocess.run(
            [sys.executable, "-B", "-m", "tale.nucleo", "esempi/scegli.tale", "esempi/scegli.prova"],
            cwd=ESEMPI.parent, env={**os.environ, "PATH": ""}, capture_output=True,
            text=True, timeout=10,
        )
        self.assertEqual(esito.returncode, 0, esito.stderr)
        self.assertIn("scegli", esito.stdout)

    def test_ogni_passo_privato_e_pubblico_e_necessario(self):
        self.assertEqual(verifica(SORGENTE, PROVA), "scegli")
        righe = PROVA.splitlines(keepends=True)
        for indice, riga in enumerate(righe):
            with self.subTest(indice=indice, omessa=riga), self.assertRaises(ValueError):
                verifica(SORGENTE, "".join(righe[:indice] + righe[indice + 1:]))

    def test_passi_alterati_e_riferimenti_circolari(self):
        for prima, dopo in (("corpo y", "corpo x"),
                            ("calcolo x 1 - : 0", "calcolo x 1 - : 1"),
                            ("contratto riduci risultato = x 1 -", "contratto riduci risultato = @1"),
                            ("requisito y @1", "requisito y @2"),
                            ("contratto ultimo risultato = @1", "contratto ultimo risultato = @2"),
                            ("corpo @2", "corpo @1")):
            with self.subTest(passo=prima):
                prova = PROVA.replace(prima, dopo)
                self.assertNotEqual(prova, PROVA)
                with self.assertRaises(ValueError):
                    verifica(SORGENTE, prova)

    def test_scambio_con_derivazione_adattata(self):
        sorgente = SORGENTE.replace("ultimo(y, riduci(x))", "ultimo(riduci(x), y)")
        righe = PROVA.splitlines(keepends=True)
        indice = righe.index("chiamata 2 ultimo\n") + 1
        primo, secondo = righe[indice:indice + 2]
        righe[indice] = secondo.replace("requisito y @1 :", "requisito x @1 :")
        righe[indice + 1] = primo.replace("requisito x y :", "requisito y y :")
        prova = "".join(righe)
        prova = prova.replace("contratto ultimo risultato = @1", "contratto ultimo risultato = y")
        prova = prova.replace("ritorno 2 : 0 9223372036854775806",
                              "ritorno 2 : -9223372036854775808 9223372036854775807")
        self.assertNotEqual(sorgente, SORGENTE)
        with self.assertRaisesRegex(ValueError, "Garanzia"):
            verifica(sorgente, prova)

    def test_la_chiamata_interna_richiede_un_valore_positivo(self):
        sorgente = SORGENTE.replace("richiede { x > 0 }", "richiede { x >= 0 }", 1)
        prova = PROVA.replace("funzione scegli x y\ntestimone 1 0\ndominio x 1 ",
                              "funzione scegli x y\ntestimone 1 0\ndominio x 0 ")
        prova = prova.replace("requisito x x : 1 ", "requisito x x : 0 ")
        self.assertNotEqual(sorgente, SORGENTE)
        with self.assertRaisesRegex(ValueError, "Requisito di chiamata"):
            verifica(sorgente, prova)

    def test_il_primo_argomento_puo_superare_intero_anche_se_ultimo_lo_ignora(self):
        sorgente = SORGENTE.replace("ultimo(y, riduci(x))", "ultimo(y + 1, riduci(x))")
        self.assertNotEqual(sorgente, SORGENTE)
        with self.assertRaisesRegex(ValueError, "fuori dai 64 bit"):
            verifica(sorgente, PROVA)

    def test_precondizione_anche_per_la_chiamata_nell_argomento_ignorato(self):
        sorgente = SORGENTE.replace("ultimo(y, riduci(x))", "ultimo(riduci(y), riduci(x))")
        with self.assertRaisesRegex(ValueError, "Requisito di chiamata.*riduci"):
            verifica(sorgente, PROVA)

    def test_il_contratto_privato_si_dimostra_anche_per_gli_ingressi_non_usati(self):
        sorgente = SORGENTE.replace("richiede { x > 0 }", "richiede { x == 2 }", 1)
        sorgente = sorgente.replace("{ x - 1 }", "{ x + 1 }")
        prova = PROVA.replace("calcolo x 1 - : 0 9223372036854775806",
                              "calcolo x 1 + : 2 9223372036854775808")
        with self.assertRaisesRegex(ValueError, "fuori dai 64 bit"):
            verifica(sorgente, prova)

    def test_il_lemma_esatto_di_riduci_non_fa_parte_del_contratto(self):
        pubblico, privato = SORGENTE.split("funzione riduci(")
        privato = privato.replace("garantisce { risultato == x - 1 }",
                                  "garantisce { risultato >= 0 }\n    dimostra { risultato == x - 1 }")
        sorgente = pubblico + "funzione riduci(" + privato
        prova = PROVA.replace("garanzia risultato = x 1 -",
                              "lemma risultato = x 1 -\ngaranzia risultato 0 >= : 0 9223372036854775806", 1)
        prova = prova.replace("contratto riduci risultato = x 1 -", "contratto riduci risultato 0 >=")
        for passo in ("ritorno 1", "requisito y @1", "ritorno 2"):
            prova = prova.replace(f"{passo} : 0 9223372036854775806", f"{passo} : 0 9223372036854775807")
        self.assertNotEqual(sorgente, SORGENTE)
        with self.assertRaisesRegex(ValueError, "Garanzia"):
            verifica(sorgente, prova)

    def test_due_ritorni_con_il_solo_limite_restano_distinti(self):
        sorgente = """pubblica funzione differenza(x: Intero) restituisce Intero
    garantisce { risultato == 0 }
{ zero(x) - zero(x) }

funzione zero(y: Intero) restituisce Intero
    garantisce { risultato >= 0 }
{ 0 }
"""
        prova = """chiamata 2
funzione zero y
testimone 0
dominio y -9223372036854775808 9223372036854775807
corpo 0
garanzia risultato 0 >= : 0 0
funzione differenza x
testimone 0
dominio x -9223372036854775808 9223372036854775807
chiamata 1 zero
requisito y x : -9223372036854775808 9223372036854775807 entro -9223372036854775808 9223372036854775807
contratto zero risultato 0 >=
ritorno 1 : 0 9223372036854775807
chiamata 2 zero
requisito y x : -9223372036854775808 9223372036854775807 entro -9223372036854775808 9223372036854775807
contratto zero risultato 0 >=
ritorno 2 : 0 9223372036854775807
calcolo @1 @2 - : -9223372036854775807 9223372036854775807
corpo @1 @2 -
garanzia risultato = 0
"""
        with self.assertRaisesRegex(ValueError, "Garanzia"):
            verifica(sorgente, prova)
        sorgente = sorgente.replace("risultato == 0", "risultato >= -9223372036854775807")
        prova = prova.replace("garanzia risultato = 0", "garanzia risultato -9223372036854775807 >="
                              " : -9223372036854775807 9223372036854775807")
        self.assertEqual(verifica(sorgente, prova), "differenza")

    def test_due_usi_di_riduci_nella_stessa_espressione(self):
        sorgente = """pubblica funzione confronta(x: Intero) restituisce Intero
    richiede { x == 2 }
    garantisce { risultato == 1 }
{ riduci(x) - riduci(1) }
""" + "funzione riduci(" + SORGENTE.split("funzione riduci(")[1]
        prova = PROVA.partition("funzione ultimo")[0] + """funzione confronta x
testimone 2
dominio x 2 2
chiamata 1 riduci
requisito x x : 2 2 entro 1 9223372036854775807
contratto riduci risultato = x 1 -
ritorno 1 : 1 1
chiamata 2 riduci
requisito x 1 : 1 1 entro 1 9223372036854775807
contratto riduci risultato = 1 1 -
ritorno 2 : 0 0
calcolo @1 @2 - : 1 1
corpo @1 @2 -
garanzia risultato = 1
"""
        self.assertEqual(verifica(sorgente, prova), "confronta")
        with self.assertRaisesRegex(ValueError, "Garanzia"):
            verifica(sorgente.replace("risultato == 1", "risultato == 0"),
                     prova.replace("garanzia risultato = 1", "garanzia risultato = 0"))

    def test_due_livelli_privati_con_la_stessa_funzione(self):
        # Il ritorno della chiamata interna deve soddisfare il requisito di quella esterna.
        sorgente = """pubblica funzione terzo(x: Intero) restituisce Intero
    richiede { x >= 3 }
    garantisce { risultato == x - 3 }
{ riduci(due(x)) }

funzione due(x: Intero) restituisce Intero
    richiede { x >= 2 }
    garantisce { risultato == x - 2 }
{ riduci(riduci(x)) }

""" + "funzione riduci(" + SORGENTE.split("funzione riduci(")[1]
        prova = PROVA.partition("funzione ultimo")[0] + """funzione due x
testimone 2
dominio x 2 9223372036854775807
chiamata 1 riduci
requisito x x : 2 9223372036854775807 entro 1 9223372036854775807
contratto riduci risultato = x 1 -
ritorno 1 : 1 9223372036854775806
chiamata 2 riduci
requisito x @1 : 1 9223372036854775806 entro 1 9223372036854775807
contratto riduci risultato = @1 1 -
ritorno 2 : 0 9223372036854775805
corpo @2
garanzia risultato = x 2 -
funzione terzo x
testimone 3
dominio x 3 9223372036854775807
chiamata 1 due
requisito x x : 3 9223372036854775807 entro 2 9223372036854775807
contratto due risultato = x 2 -
ritorno 1 : 1 9223372036854775805
chiamata 2 riduci
requisito x @1 : 1 9223372036854775805 entro 1 9223372036854775807
contratto riduci risultato = @1 1 -
ritorno 2 : 0 9223372036854775804
corpo @2
garanzia risultato = x 3 -
"""
        self.assertEqual(verifica(sorgente, prova), "terzo")
        errato = sorgente.replace("x >= 2", "x >= 1")
        prova = prova.replace("dominio x 2 ", "dominio x 1 ").replace("requisito x x : 2 ", "requisito x x : 1 ")
        prova = prova.replace("ritorno 1 : 1 9223372036854775806", "ritorno 1 : 0 9223372036854775806")
        with self.assertRaisesRegex(ValueError, "Requisito di chiamata"):
            verifica(errato, prova)

    def test_il_parametro_fissato_a_zero_si_sostituisce_con_zero(self):
        sorgente = """pubblica funzione azzera(x: Intero) restituisce Intero
    richiede { x == 0 }
    garantisce { risultato == 0 }
{ copia(copia(x)) }

funzione copia(n: Intero) restituisce Intero
    richiede { n == 0 }
    garantisce { risultato == n }
{ n }
"""
        prova = """chiamata 2
funzione copia n
testimone 0
dominio n 0 0
corpo n
garanzia risultato = n
funzione azzera x
testimone 0
dominio x 0 0
chiamata 1 copia
requisito n x : 0 0 entro 0 0
contratto copia risultato = x
ritorno 1 : 0 0
chiamata 2 copia
requisito n @1 : 0 0 entro 0 0
contratto copia risultato = @1
ritorno 2 : 0 0
corpo @2
garanzia risultato = 0
"""
        self.assertEqual(verifica(sorgente, prova), "azzera")
        with self.assertRaises(ValueError):
            verifica(sorgente.replace("richiede { x == 0 }", "richiede { x > 0 e x < 1 }"), prova)

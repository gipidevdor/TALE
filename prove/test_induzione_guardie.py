# SPDX-License-Identifier: Apache-2.0
"""Ricorsione composta nella decisione e nel ramo che chiude il calcolo."""

from dataclasses import replace
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import unittest

from tale.dimostra import ErroreProva, dimostra
from tale.modello import leggi


RADICE = Path(__file__).resolve().parents[1]
NATIVO = sys.platform == "darwin" and platform.machine() == "arm64"

INTERI = """
pubblica funzione conta(n: Intero) restituisce Intero
    richiede { n >= 0 e n <= 10 }
    diminuisce { 2 * n + 1 }
    garantisce { risultato == n }
{
    se n == 0 o conta(n - 1) == 0 { prepara(n) }
    altrimenti { conta(n - 2) + 2 }
}

funzione prepara(k: Intero) restituisce Intero
    richiede { k >= 0 e k <= 10 }
    diminuisce { 2 * k }
    garantisce { risultato == k }
{
    se k <= 1 { k }
    altrimenti { conta(k - 1) + 1 }
}
"""

GUARDIA = """
struttura Quota { valore: Intero, attiva: Logico }
pubblica funzione conta(n: Intero) restituisce Quota
    richiede { n >= 0 e n <= 10 }
    diminuisce { n }
    garantisce { risultato.valore == n e risultato.attiva == (n > 0) }
{
    se n == 0 o non conta(n - 1).attiva {
        Quota { valore: n, attiva: n > 0 }
    } altrimenti {
        Quota { valore: conta(n - 2).valore + 2, attiva: vero }
    }
}
"""

BASE = """
struttura Quota { valore: Intero, attiva: Logico }
pubblica funzione conta(n: Intero) restituisce Quota
    richiede { n >= 0 e n <= 10 }
    diminuisce { 2 * n + 1 }
    garantisce { risultato.valore == n e risultato.attiva == (n > 0) }
{
    se n == 0 { prepara(n) }
    altrimenti {
        Quota { valore: conta(n - 1).valore + 1, attiva: vero }
    }
}

funzione prepara(k: Intero) restituisce Quota
    richiede { k >= 0 e k <= 10 }
    diminuisce { 2 * k }
    garantisce { risultato.valore == k e risultato.attiva == (k > 0) }
{
    se k == 0 { Quota { valore: 0, attiva: falso } }
    altrimenti { Quota { valore: conta(k - 1).valore + 1, attiva: vero } }
}
"""


def altera(programma, **campi):
    radice, *altre = programma.sospese.gruppo
    piano = replace(radice.sospese, **campi)
    gruppo = (replace(radice, sospese=piano), *altre)
    return replace(programma, sospese=replace(piano, gruppo=gruppo))


class InduzioneGuardie(unittest.TestCase):
    def test_il_richiamo_scalare_nella_guardia_decide_la_visita_di_base(self):
        programma = leggi(INTERI)
        self.assertEqual(programma.sospese.destinazioni, ("conta", "prepara", "conta"))
        formule = dimostra(programma)
        self.assertEqual(formule.count("Precondizione di prepara"), 1)
        self.assertEqual(formule.count("Misura ricorsiva non decrescente"), 4)
        for prima, dopo, causa in [
            ("k >= 0", "k > 0", "Precondizione di prepara.*n = 0"),
            ("conta(n - 1)", "conta(n)", "Misura ricorsiva non decrescente"),
            ("2 * k }", "2 * k + 1 }", "Misura ricorsiva non decrescente"),
            ("conta(n - 2)", "conta(n - 3)", "Precondizione di conta.*n = 2"),
        ]:
            with self.subTest(dopo=dopo), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(leggi(INTERI.replace(prima, dopo)))

    def test_interi_in_lotto_dal_corto_circuito_alla_ripresa(self):
        with tempfile.TemporaryDirectory() as spazio:
            sorgente = Path(spazio) / "conta.tale"
            dati = "0\n1\n2\n3\n10\n"
            modi = ("--interpreta", "--compila") if NATIVO else ("--interpreta",)
            for modo in modi:
                with self.subTest(modo=modo):
                    comando = ["./talec", sorgente, modo, "--lotto", "-"]
                    sorgente.write_text(INTERI, encoding="utf-8")
                    esito = subprocess.run(comando, cwd=RADICE, input=dati, text=True,
                                           capture_output=True, timeout=30)
                    self.assertEqual((esito.returncode, esito.stdout), (0, dati), esito.stderr)
                    sorgente.write_text(INTERI.replace("k >= 0", "k > 0"), encoding="utf-8")
                    rifiuto = subprocess.run(comando, cwd=RADICE, input=dati, text=True,
                                             capture_output=True, timeout=30)
                    self.assertEqual((rifiuto.returncode, rifiuto.stdout), (1, ""), rifiuto.stderr)
                    self.assertRegex(rifiuto.stderr, "Precondizione di prepara.*n = 0")

    def test_il_risultato_della_guardia_decide_il_richiamo_successivo(self):
        programma = leggi(GUARDIA)
        piano = programma.sospese
        self.assertEqual(piano.destinazioni, ("conta", "conta"))
        self.assertEqual(programma.tipi_uscita, ("Intero", "Logico"))
        formule = dimostra(programma)
        self.assertEqual(formule.count("Precondizione di conta"), 2)
        self.assertEqual(formule.count("Misura ricorsiva non decrescente"), 2)
        self.assertLess(formule.index("Misura ricorsiva non decrescente"), formule.index("(assert (=>"))
        self.assertLess(formule.index("(assert (=>"), formule.index("La chiamata sospesa 2"))
        self.assertLess(formule.index("La chiamata sospesa 2"), formule.rindex("(assert (=>"))

    def test_il_primo_richiamo_rispetta_il_corto_circuito(self):
        # A zero l'addizione eccederebbe i 64 bit, ma il primo operando di
        # «o» chiude la decisione prima ancora di calcolare l'argomento.
        dato = "n - 1 + 0 * (9223372036854775807 + (1 - n))"
        dimostra(leggi(GUARDIA.replace("conta(n - 1)", f"conta({dato})")))
        for prima, dopo, causa in [
            ("n == 0 o non", "n != 0 o non", "Precondizione di conta.*n = 0"),
            ("conta(n - 1)", "conta(n)", "Misura ricorsiva non decrescente"),
            ("conta(n - 1)", "conta(n - 2)", "Precondizione di conta.*n = 1"),
            ("conta(n - 1)", "conta(n + 9223372036854775807)", "64 bit prima della chiamata"),
            (" e risultato.attiva == (n > 0)", "", "Precondizione di conta.*n = 1"),
            ("attiva: n > 0", "attiva: falso", "Garanzia violata.*n = 1"),
        ]:
            with self.subTest(dopo=dopo), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(leggi(GUARDIA.replace(prima, dopo)))

    def test_lo_stesso_argomento_scende_sulla_misura_della_privata(self):
        programma = leggi(BASE)
        self.assertEqual(programma.sospese.destinazioni, ("prepara", "conta"))
        formule = dimostra(programma)
        self.assertEqual(formule.count("Precondizione di prepara"), 1)
        self.assertEqual(formule.count("Precondizione di conta"), 2)
        self.assertEqual(formule.count("Misura ricorsiva non decrescente"), 3)
        for prima, dopo, causa in [
            ("2 * k }", "2 * k + 1 }", "Misura ricorsiva non decrescente.*n = 0"),
            ("2 * n + 1 }", "2 * n + 2 }", "Misura ricorsiva non decrescente.*k = "),
            ("k >= 0", "k > 0", "Precondizione di prepara.*n = 0"),
            (" e risultato.attiva == (k > 0)", "", "Garanzia violata.*n = 0"),
            ("attiva: falso", "attiva: vero", "Garanzia violata.*k = 0"),
        ]:
            with self.subTest(dopo=dopo), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(leggi(BASE.replace(prima, dopo)))

    def test_il_piano_non_puo_scambiare_guardia_e_rami(self):
        programma = leggi(GUARDIA)
        piano = programma.sospese
        # A n = 2 la seconda visita restituisce già zero. Saltarla lascia
        # inalterato il risultato ma cambia il percorso previsto dal sorgente.
        n = piano.argomenti[0][0].argomenti[0]
        due = piano.argomenti[1][0].argomenti[1]
        tardiva = replace(piano.guardia, op=">", argomenti=(n, due))
        for campi, causa in [
            (dict(guardia=replace(piano.guardia, op="non", argomenti=(piano.guardia,))), "Guardia incoerente"),
            (dict(origini=piano.origini[::-1]), "Origini incoerenti"),
            (dict(condizioni=()), "cambia la guardia"),
            (dict(condizioni=(piano.condizioni[0], tardiva)), "sospesa 2 cambia la guardia.*n = 2"),
            (dict(argomenti=piano.argomenti[::-1]), "cambia la guardia o il parametro"),
            (dict(passi=(piano.passo, piano.basi[1])), "risultato alla parola 2"),
        ]:
            with self.subTest(causa=causa), self.assertRaisesRegex(ErroreProva, causa):
                dimostra(altera(programma, **campi))

    def test_il_ramo_nullo_non_autorizza_a_saltare_la_privata(self):
        programma = leggi(BASE)
        piano = programma.sospese
        # Anche a n = 0 la visita privata è necessaria, benché restituisca
        # le stesse parole della base sintetica.
        with self.assertRaisesRegex(ErroreProva, "sospesa 1 cambia la guardia.*n = 0"):
            dimostra(altera(programma, condizioni=(piano.guardia, piano.condizioni[1])))
        with self.assertRaisesRegex(ErroreProva, "Destinazione alterata"):
            dimostra(altera(programma, destinazioni=piano.destinazioni[::-1]))
        # La guardia esterna lascia la base sintetica irraggiungibile.
        dimostra(altera(programma, basi=(piano.base, piano.condizioni[0])))

    def test_il_ramo_terminale_effettivo_esige_anche_la_parola_logica(self):
        corpo, _ = BASE.split("funzione prepara")
        testo = corpo.replace("prepara(n)", "Quota { valore: 0, attiva: falso }")
        programma = leggi(testo)
        piano = programma.sospese
        self.assertEqual(piano.guardia.op, "=")
        self.assertFalse(piano.condizioni)
        dimostra(programma)
        with self.assertRaisesRegex(ErroreProva, "risultato alla parola 2.*n = 0"):
            dimostra(altera(programma, basi=(piano.base, piano.guardia)))

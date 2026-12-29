# SPDX-License-Identifier: Apache-2.0
"""Lettura e tipi delle chiamate tra funzioni TALE."""

import unittest

from tale.modello import Errore, leggi, leggi_unita


def funzione(nome, corpo, contratto="garantisce { risultato == x }"):
    return f"funzione {nome}(x: Intero) restituisce Intero {contratto} {{ {corpo} }}\n"


PUBBLICA = "pubblica " + funzione("ingresso", "doppio(x)")
DOPPIO = funzione("doppio", "somma(x, x)", "garantisce { risultato == 2 * x }")
SOMMA = """funzione somma(primo: Intero, secondo: Intero) restituisce Intero
    garantisce { risultato == primo + secondo }
{ primo + secondo }
"""


class ChiamateLingua(unittest.TestCase):
    def test_dipendenze_prima_dei_chiamanti(self):
        for testo in (PUBBLICA + DOPPIO + SOMMA, SOMMA + PUBBLICA + DOPPIO):
            programma = leggi(testo)
            somma, doppio = programma.funzioni
            self.assertEqual((somma.nome, doppio.nome), ("somma", "doppio"))
            self.assertEqual(somma.funzioni, ())
            self.assertEqual(doppio.funzioni, ())
            self.assertEqual(doppio.corpo.op, "chiamata")
            self.assertEqual(doppio.corpo.valore, "somma")
            self.assertEqual(tuple(a.valore for a in doppio.corpo.argomenti), ("x", "x"))

    def test_chiamata_annidata(self):
        programma = leggi(PUBBLICA.replace("doppio(x)", "somma(doppio(x), -x)") + SOMMA + DOPPIO)
        self.assertEqual(programma.corpo.valore, "somma")
        sinistra, destra = programma.corpo.argomenti
        self.assertEqual(sinistra.valore, "doppio")
        self.assertEqual(destra.op, "neg")

    def test_rifiuti_localizzati(self):
        for testo, diagnosi in [
            (PUBBLICA, "non conosco la funzione"),
            (DOPPIO + SOMMA, "funzione pubblica"),
            (PUBBLICA + PUBBLICA, "una sola funzione pubblica"),
            (PUBBLICA + DOPPIO + DOPPIO, "già dichiarata"),
            (PUBBLICA + funzione("doppio", "doppio(x)"), "ciclica"),
            (PUBBLICA + funzione("doppio", "terza(x)") + funzione("terza", "doppio(x)"), "ciclica"),
            (PUBBLICA + DOPPIO + SOMMA + funzione("altra", "ingresso(x)"), "private"),
            (PUBBLICA + DOPPIO + SOMMA + funzione("x", "1"), "parametro"),
            (PUBBLICA + DOPPIO.replace("somma(x, x)", "somma(x)") + SOMMA, "due argomenti"),
            (PUBBLICA.replace("doppio(x)", "doppio(x < 1)") + DOPPIO + SOMMA, "intero"),
            (PUBBLICA + DOPPIO + SOMMA + funzione("inutile", "ignota(x)"), "ignota"),
        ]:
            with self.subTest(testo=testo), self.assertRaisesRegex(Errore, rf"Riga \d+, colonna \d+: .*{diagnosi}"):
                leggi(testo)

    def test_contratti_senza_chiamate(self):
        for clausola in ("richiede", "garantisce", "dimostra"):
            contratto = f"{clausola} {{ doppio(x) == x }}"
            garanzia = "garantisce { risultato == x }"
            if clausola == "richiede":
                contratto += " " + garanzia
            elif clausola == "dimostra":
                contratto = garanzia + " " + contratto
            with self.subTest(clausola=clausola), self.assertRaisesRegex(Errore, "solo nel corpo"):
                leggi("pubblica " + funzione("prova", "x", contratto) + DOPPIO + SOMMA)

    def test_unita_di_compilazione(self):
        testi = (PUBBLICA, "pubblica " + DOPPIO, "pubblica " + SOMMA)
        programma = leggi_unita(testi)
        self.assertEqual(programma.nome, "ingresso")
        self.assertEqual([f.nome for f in programma.funzioni], ["somma", "doppio"])
        for altro in ("", SOMMA, "pubblica " + SOMMA + DOPPIO):
            with self.subTest(altro=altro), self.assertRaises(Errore):
                leggi_unita((PUBBLICA, altro))

    def test_nome_omonimo_nella_funzione_isolata(self):
        self.assertEqual(leggi("pubblica " + funzione("x", "x")).corpo.op, "nome")

    def test_limite_delle_funzioni(self):
        testo = PUBBLICA + DOPPIO + SOMMA + "".join(funzione(f"altra{i}", "x") for i in range(13))
        self.assertEqual(len(leggi(testo).funzioni), 15)
        with self.assertRaisesRegex(Errore, "16 funzioni"):
            leggi(testo + funzione("ultima", "x"))

    def test_lettura_delle_cifre(self):
        chiamate = []

        def scansiona(numero):
            chiamate.append(numero)
            return int(numero)

        testo = "pubblica " + funzione("cifre", "-00123")
        self.assertEqual(leggi(testo, scansiona), leggi(testo))
        self.assertEqual(chiamate, ["-00123"])

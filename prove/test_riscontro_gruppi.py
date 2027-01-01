# SPDX-License-Identifier: Apache-2.0
"""Collegamenti fra membri, fasi e indirizzi della pila dei risultati."""

from dataclasses import replace
from pathlib import Path
from struct import iter_unpack, pack_into
import unittest
from unittest.mock import patch

from tale import memoria_sospese, nativo, sospese_native
from tale.dimostra import ErroreProva, _risolvi, dimostra
from tale.modello import leggi
from tale.riscontro import testo_immagine


ESEMPI = Path(__file__).resolve().parents[1] / "esempi"
ANDATA = (ESEMPI / "andata.tale").read_text(encoding="utf-8")
CINQUE = ANDATA.replace(
    "1 - ritorno(n - 1)",
    "1 - ritorno(n - 1) + (andata(n - 1) + ritorno(n - 1)) - (ritorno(n - 1) + andata(n - 1))",
)


class RiscontroGruppi(unittest.TestCase):
    def test_il_grafo_non_puo_cambiare_insieme_ai_byte(self):
        programma = leggi(ANDATA)
        dimostra(programma)
        ingresso, privata = programma.sospese.gruppo
        errata = replace(privata, sospese=replace(privata.sospese, destinazioni=(privata.nome,)))
        for membri in ((privata, ingresso), (ingresso, errata), (ingresso, ingresso)):
            nuovo = replace(programma, sospese=replace(programma.sospese, gruppo=membri))
            with self.subTest(nomi=[f.nome for f in membri]), self.assertRaisesRegex(
                    ValueError, "Codice nativo incoerente"):
                sospese_native.prepara_sospese(nuovo)

    def test_spazio_fasi_e_risultati_alterati(self):
        programma = leggi(CINQUE)
        dimostra(programma)
        dati = testo_immagine(sospese_native.prepara_sospese(programma)[0])
        parole = [p for p, in iter_unpack("<I", dati)]
        spinta, privata = [i for i, p in enumerate(parole) if p == 0xA9005B33]
        controllo = parole.index(0xA9405B33) + 1
        primo = parole.index(0xF9000B20)
        ultimo = parole.index(0xF9000720)
        riserva = parole.index(0x9B017F18)
        limite = parole.index(0xAB18037C)
        alterazioni = [
            ("riserva inferiore", riserva - 1, 0xD2800401),
            ("prodotto sul parametro", riserva, 0x9B017E78),
            ("somma senza riporto", limite, 0x8B18037C),
            ("destinazione del riporto", limite + 1, parole[limite + 1] + 32),
            ("guardia di spinta", spinta - 2, parole[spinta - 2] ^ 1),
            ("salvataggio invertito", spinta, 0xA9004F36),
            ("avanza di mezza cornice", spinta + 1, 0x91008339),
            ("chiama se stessa", spinta + 5, parole[spinta + 5] - (privata - spinta)),
            ("fase privata nella pubblica", privata - 1, 0xD2800016),
            ("ripresa senza padre", controllo - 2, 0xD1008339),
            ("confronta il risultato", controllo, 0xF100001F),
            ("inverte la prima guardia", controllo + 1, parole[controllo + 1] ^ 1),
            ("scambia le mete di due riprese", controllo + 1, parole[controllo + 3] + 64),
            ("fase estranea accettata", controllo + 12, 0x14000001),
            ("primo esito in posizione del secondo", primo, 0xF9000F20),
            ("salta un figlio", primo + 1, 0xD2800056),
            ("distrugge il primo esito", primo + 2, 0xF9000B36),
            ("invade la cornice successiva", parole.index(0xF9001720), 0xF9001B20),
            ("scrive sopra il padre", ultimo, 0xF9000320),
            ("usa prima libera", ultimo + 1, 0xAA1C03F4),
            ("rilegge una fase come esito", parole.index(0xF9400A80), 0xF9400680),
            ("legge oltre la cornice", parole.index(0xF9401680), 0xF9401A80),
        ]
        completa = nativo._Codice.completa
        for caso, posizione, nuova in alterazioni:
            def altera(codice):
                testo = bytearray(completa(codice))
                self.assertEqual(testo, dati)
                self.assertNotEqual(parole[posizione], nuova)
                pack_into("<I", testo, 4 * posizione, nuova)
                return bytes(testo)

            with self.subTest(caso=caso), patch.object(nativo._Codice, "completa", altera):
                with self.assertRaisesRegex(ValueError, "Codice nativo incoerente"):
                    sospese_native.prepara_sospese(programma)

    def test_ogni_fase_raggiungibile_e_piano_ripetibile(self):
        piano = memoria_sospese.verifica_memoria(16, 48, (5, 1))
        modello = piano.split("(reset)")[-1]
        ipotesi = modello.split("(assert (not (and")[0]
        for f in range(6):
            visita = f"(and passo (not riporto) (> profondita 0) (= fase {f}))"
            with self.subTest(fase=f):
                self.assertEqual(_risolvi(ipotesi + f"(assert {visita})\n(check-sat)"), "sat")
        self.assertEqual(_risolvi(piano).splitlines(), ["unsat", "unsat"])
        for prima, dopo in (
            ("(+ fase 1)) indice", "(+ fase 2)) indice"),
            ("(store prefissi profondita 0)", "(store prefissi profondita 1)"),
            ("(store prefissi cima (+ scritti 1))", "(store prefissi cima scritti)"),
            ("(store risultati nuova x0)", "(store risultati (+ nuova 8) x0)"),
            ("(<= 0 i (- scritti 1))", "(<= 1 i (- scritti 1))"),
            ("(+ 16 (* posizione 8))", "(+ 8 (* posizione 8))"),
            ("(+ costo2 2 futuri)", "(+ costo2 1 futuri)"),
            ("(* (+ radice 1) 48)", "(* (+ radice 1) 32)"),
            ("(>= x28 confine)", "(> x28 confine)"),
        ):
            alterato = modello.replace(prima, dopo)
            self.assertNotEqual(alterato, modello, prima)
            with self.subTest(caso=prima):
                self.assertEqual(_risolvi(alterato), "sat")
        with patch.object(memoria_sospese, "_risolvi", return_value="unknown"):
            with self.assertRaisesRegex(ErroreProva, "inconclusa"):
                sospese_native.prepara_sospese(leggi(CINQUE))

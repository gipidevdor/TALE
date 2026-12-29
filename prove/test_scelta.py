# SPDX-License-Identifier: Apache-2.0
"""Scelta delle unità a parità di compito, con canali e tempi controllati."""

import subprocess
import unittest
from contextlib import contextmanager
from pathlib import Path
from struct import pack
from unittest.mock import Mock, patch

from tale import lotto
from tale.modello import leggi


PROGRAMMA = leggi(Path("esempi/massimo.tale").read_text(encoding="utf-8"))
DATI = pack("<4q", -(2**63), -7, 45, 99)
ATTESO = pack("<2q", -7, 99)
ALTERATO = pack("<2q", -7, 98)  # Soltanto l’ultimo risultato differisce.
NOMI = {"neon": "CPU NEON", "grafica": "GPU Metal", "neurale": "Core ML con preferenza Neural Engine"}


class Scelta(unittest.TestCase):
    def setUp(self):
        self.tempo = 0
        self.aperti = []
        self.esecuzioni = []
        self.risposte = {}
        # Prima esecuzione, cinque giri e controllo finale. La CPU offre
        # l'unità di confronto anche quando tutti gli altri canali falliscono.
        self.durate = {"cpu": [6] * 7, "neon": [5] * 7, "grafica": [4] * 7, "neurale": [3] * 7}
        self.pubblica = Mock()
        self.nucleo = Mock(return_value=b"nucleo")
        self.configurazione = Mock(return_value=b"rete")
        self.neon = Mock(return_value=Path("neon"))
        self.costruisci = Mock(side_effect=lambda nome, cartella: cartella / nome)
        for oggetto, attributo, valore in (
            (lotto, "Canale", self.canale),
            (lotto, "perf_counter_ns", lambda: self.tempo),
            (lotto, "nucleo", self.nucleo),
            (lotto, "configurazione", self.configurazione),
            (lotto.neon, "costruisci", self.neon),
            (lotto, "_costruisci", self.costruisci),
        ):
            modifica = patch.object(oggetto, attributo, valore)
            modifica.start()
            self.addCleanup(modifica.stop)

    @contextmanager
    def canale(self, percorso, impostazioni=b""):
        nome = percorso.name
        self.assertEqual(impostazioni, {"grafica": b"nucleo", "neurale": b"rete"}.get(nome, b""))
        self.aperti.append(nome)

        def esegui(dati):
            self.assertEqual(dati, DATI)
            self.esecuzioni.append(nome)
            numero = self.esecuzioni.count(nome)
            self.tempo += self.durate[nome][numero - 1] * 1000
            risposta = self.risposte.get((nome, numero), ATTESO)
            if isinstance(risposta, Exception):
                raise risposta
            return risposta

        try:
            yield Mock(esegui=esegui)
        finally:
            self.aperti.remove(nome)

    def confronta(self, scelta):
        risultati, note = lotto.esegui_lotto(PROGRAMMA, DATI, b"immagine", self.pubblica)
        self.assertEqual(risultati, ATTESO)
        self.assertEqual(self.aperti, [])
        self.assertEqual(note[-1], f"Unità scelta a regime: {scelta}. Risultati controllati su tutto il lotto.")
        return "\n".join(note)

    def test_mediana_supera_un_minimo_isolato_e_un_avvio_costoso(self):
        self.durate["neurale"] = [2, 1, 21, 21, 21, 21]
        self.durate["grafica"] = [75, 4, 4, 4, 4, 500, 7]
        note = self.confronta("GPU Metal")
        self.assertIn("GPU Metal · mediana 4.0 µs", note)
        self.assertIn("Core ML con preferenza Neural Engine · mediana 21.0 µs", note)
        self.assertEqual(self.esecuzioni.count("grafica"), 7)
        self.assertEqual(self.esecuzioni.count("neurale"), 6)
        self.assertEqual(self.esecuzioni[4:8], ["cpu", "neon", "grafica", "neurale"])
        self.assertEqual(self.esecuzioni[8:12], ["neon", "grafica", "neurale", "cpu"])

    def test_a_parita_vince_la_prima_unita(self):
        self.durate["cpu"] = [3] * 7
        self.confronta("CPU ARM64")
        self.assertEqual(self.esecuzioni[-1], "cpu")

    def test_esclusione_prima_di_inviare_i_dati(self):
        self.neon.side_effect = ValueError("forma scalare")
        self.nucleo.side_effect = OSError("istruzione assente")
        self.configurazione.side_effect = ValueError("dato fuori dominio")
        note = self.confronta("CPU ARM64")
        self.costruisci.assert_not_called()
        self.assertEqual(self.esecuzioni, ["cpu"] * 7)
        for nome, ragione in zip(NOMI.values(), ("forma scalare", "istruzione assente", "dato fuori dominio")):
            self.assertIn(f"{nome} esclusa · {ragione}", note)
            self.assertNotIn(f"{nome} · mediana", note)

    def test_errori_di_avvio_dei_tre_canali(self):
        self.neon.side_effect = subprocess.TimeoutExpired("neon", 10)
        self.risposte["grafica", 1] = OSError("grafica irraggiungibile")
        self.risposte["neurale", 1] = ValueError("piano indisponibile")
        note = self.confronta("CPU ARM64")
        for nome in NOMI.values():
            self.assertIn(f"{nome} esclusa", note)
            self.assertNotIn(f"{nome} · mediana", note)

    def test_secondo_giro_rimuove_il_candidato(self):
        for unita, nome in NOMI.items():
            with self.subTest(unita=unita):
                self.esecuzioni.clear()
                self.risposte = {(unita, 3): ALTERATO}
                scelta = NOMI["grafica"] if unita == "neurale" else NOMI["neurale"]
                note = self.confronta(scelta)
                self.assertEqual(self.esecuzioni.count(unita), 3)
                self.assertIn(f"{nome} esclusa · Il risultato differisce", note)
                self.assertNotIn(f"{nome} · mediana", note)

    def test_al_controllo_finale_torna_il_riferimento(self):
        for unita, nome in NOMI.items():
            with self.subTest(unita=unita):
                self.esecuzioni.clear()
                self.durate[unita] = [1] * 7
                self.risposte = {(unita, 7): ALTERATO}
                note = self.confronta("CPU ARM64")
                self.assertIn(f"{nome} esclusa al controllo finale · Il risultato differisce", note)
                self.assertEqual(self.esecuzioni[-1], unita)
                self.assertEqual(self.esecuzioni.count("cpu"), 6)
                self.durate[unita] = [9] * 7

    def test_dominio_rifiutato_prima_di_preparare_altre_unita(self):
        self.risposte["cpu", 1] = ValueError("precondizione violata")
        with self.assertRaisesRegex(ValueError, "rifiutato dalla CPU"):
            lotto.esegui_lotto(PROGRAMMA, DATI, b"immagine", self.pubblica)
        self.assertEqual(self.esecuzioni, ["cpu"])
        self.assertEqual(self.aperti, [])
        for azione in (self.neon, self.nucleo, self.configurazione, self.costruisci):
            azione.assert_not_called()

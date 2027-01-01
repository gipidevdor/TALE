# SPDX-License-Identifier: Apache-2.0
"""Gli intervalli nelle firme delimitano il dominio e impegnano chi calcola."""

from pathlib import Path
from struct import pack
import unittest

from tale.dimostra import ErroreProva, dimostra
from tale.interprete import interpreta
from tale.modello import Errore, leggi
from tale.nativo import immagine
from tale.nucleo import verifica


TONO = """pubblica funzione negativo(tono: Intero da 0 a 255) restituisce Intero da 0 a 255
{ 255 - tono }
"""

DELEGA = """pubblica funzione scegli(limite: Intero da 0 a 10, indice: Intero da 0 a limite) restituisce Intero
    garantisce { risultato >= indice e risultato <= limite }
{ ritaglia(indice, limite) }

funzione ritaglia(minimo: Intero, massimo: Intero da minimo a 10) restituisce Intero da minimo a massimo
{ massimo }
"""


class Raffinamenti(unittest.TestCase):
    def test_stesso_contratto_e_stessa_immagine(self):
        esplicita = """pubblica funzione negativo(tono: Intero) restituisce Intero
    richiede { tono >= 0 e tono <= 255 }
    garantisce { risultato >= 0 e risultato <= 255 }
{ 255 - tono }
"""
        breve = leggi(TONO)
        estesa = leggi(esplicita)
        dimostra(breve)
        dimostra(estesa)
        self.assertEqual(immagine(breve), immagine(estesa))

    def test_il_risultato_deve_rispettare_entrambi_gli_estremi(self):
        for calcolo, ingresso in (("254 - tono", 255), ("256 - tono", 0)):
            with self.subTest(calcolo=calcolo), self.assertRaisesRegex(
                    ErroreProva, rf"Garanzia violata.*tono = {ingresso}\.$"):
                dimostra(leggi(TONO.replace("255 - tono", calcolo)))

    def test_intervallo_puntuale_e_segni(self):
        testo = """costante fondo: Intero = -3
pubblica funzione punto(x: Intero da fondo a -3) restituisce Intero da +3 a +3
{ -x }
"""
        dimostra(leggi(testo))
        for segno in ("+", "-"):
            with self.subTest(segno=segno), self.assertRaises(Errore):
                leggi(testo.replace("da fondo", "da " + segno + "fondo"))

    def test_interi_a_64_bit(self):
        minimo, massimo = -(1 << 63), (1 << 63) - 1
        for valore in (minimo, massimo):
            with self.subTest(valore=valore):
                dimostra(leggi(f"""pubblica funzione estremo(n: Intero da {valore} a {valore}) restituisce Intero
    garantisce {{ risultato == {valore} }}
{{ n }}
"""))
        for valore in (minimo - 1, massimo + 1):
            with self.subTest(valore=valore), self.assertRaisesRegex(Errore, "64 bit"):
                leggi(TONO.replace("da 0 a 255", f"da {valore} a 255", 1))

    def test_dominio_vuoto_per_intersezione(self):
        testo = TONO.replace("{ 255 - tono }", "    richiede { tono > 255 }\n{ 255 - tono }")
        with self.assertRaisesRegex(ErroreProva, "Nessun valore"):
            dimostra(leggi(testo))

    def test_estremi_invertiti(self):
        for ingresso in (True, False):
            with self.subTest(ingresso=ingresso), self.assertRaisesRegex(Errore, "intervallo vuoto"):
                leggi(TONO.replace("da 0 a 255", "da 255 a 0", 1) if ingresso else
                      TONO.replace("restituisce Intero da 0 a 255", "restituisce Intero da 255 a 0"))

    def test_estremi_visibili_nella_firma(self):
        for nome in ("limite", "indice", "risultato", "assente", "-limite", "limite + 1"):
            with self.subTest(nome=nome), self.assertRaises(Errore):
                leggi(DELEGA.replace("da 0 a 10", f"da 0 a {nome}", 1))

    def test_la_chiamata_privata_scambia_solo_il_contratto(self):
        dimostra(leggi(DELEGA))
        invertita = DELEGA.replace("ritaglia(indice, limite)", "ritaglia(limite, indice)")
        with self.assertRaisesRegex(ErroreProva, "Precondizione di ritaglia"):
            dimostra(leggi(invertita))
        falsa = DELEGA.replace("{ massimo }", "{ minimo + 1 }")
        with self.assertRaisesRegex(ErroreProva, "Garanzia violata"):
            dimostra(leggi(falsa))

    def test_le_clausole_esplicite_restano_obbligatorie(self):
        testo = TONO.replace("{ 255 - tono }", """    richiede { tono < 255 }
    garantisce { risultato > 0 }
{ 255 - tono }""")
        dimostra(leggi(testo))
        with self.assertRaisesRegex(ErroreProva, "Garanzia violata.*tono = 255"):
            dimostra(leggi(testo.replace("tono < 255", "tono <= 255")))
        with self.assertRaisesRegex(Errore, "garantisce"):
            leggi(TONO.replace("restituisce Intero da 0 a 255", "restituisce Intero"))

    def test_il_lotto_rifiuta_la_prima_posizione_oltre_la_fila(self):
        programma = leggi((ESEMPI / "indice.tale").read_text(encoding="utf-8"))
        dimostra(programma)
        dati = pack("<4q", 3, 1, 3, 3)
        self.assertEqual(interpreta(programma, [dati]), pack("<2q", 0, 2))
        with self.assertRaisesRegex(ValueError, "riga 3"):
            interpreta(programma, [dati + pack("<2q", 3, 4)])

    def test_la_garanzia_di_tipo_ammette_una_prova_locale(self):
        testo = TONO.replace("{ 255 - tono }", "dimostra { risultato >= 0 }\n{ 255 - tono }")
        dimostra(leggi(testo))
        with self.assertRaises(ErroreProva):
            dimostra(leggi(testo.replace("risultato >= 0", "risultato > 0")))

    def test_il_risultato_deve_esistere_per_ogni_dato(self):
        codice = """pubblica funzione singolo(n: Intero da 0 a 1) restituisce Intero da n a 0
{ 0 }
"""
        with self.assertRaisesRegex(ErroreProva, "Garanzia violata.*n = 1"):
            dimostra(leggi(codice))
        dimostra(leggi(codice.replace("{ 0 }", "richiede { n == 0 }\n{ 0 }")))

    def test_i_limiti_proteggono_il_calcolo_del_requisito(self):
        sorgente = TONO.replace("{ 255 - tono }", "richiede { tono + 1 > 0 }\n{ 255 - tono }")
        dimostra(leggi(sorgente))
        with self.assertRaisesRegex(ErroreProva, "64 bit"):
            dimostra(leggi(sorgente.replace("tono: Intero da 0 a 255", "tono: Intero")))

    def test_il_prestito_consuma_il_dominio_della_firma(self):
        sorgente = (ESEMPI / "finestra.tale").read_text(encoding="utf-8")
        sorgente = sorgente.replace("posizione: Intero)", "posizione: Intero da 1 a 2)")
        sorgente = sorgente.replace("    richiede { 1 <= posizione e posizione <= 2 }\n", "")
        self.assertIn("da 1 a 2", sorgente)
        dimostra(leggi(sorgente))
        with self.assertRaisesRegex(Errore, "limiti|inizializzato"):
            leggi(sorgente.replace("da 1 a 2", "da 1 a 3"))


ESEMPI = Path(__file__).resolve().parents[1] / "esempi"


class ProveIntervalli(unittest.TestCase):
    def setUp(self):
        self.testo = (ESEMPI / "restanti.tale").read_text(encoding="utf-8")
        self.prova = (ESEMPI / "restanti.prova").read_text(encoding="utf-8")

    def test_dipendenza_senza_risolutore(self):
        self.assertEqual(verifica(self.testo, self.prova), "restanti")
        for dati in ("1 1", "9223372036854775807 1"):
            verifica(self.testo, self.prova.replace("testimone 0 0", "testimone " + dati))

    def test_il_testimone_deve_rispettare_anche_la_relazione(self):
        with self.assertRaisesRegex(ValueError, "dominio"):
            verifica(self.testo, self.prova.replace("testimone 0 0", "testimone 0 1"))

    def test_un_peso_negativo_proverebbe_il_contrario(self):
        # Il contrario di lunghezza - letti >= 0 non segue dal dominio.
        testo = self.testo.replace("da 0 a lunghezza\n{", "da lunghezza a lunghezza\n{")
        prova = self.prova.replace("tesi risultato 0 >=\nsomma 0 0 0 1",
                                   "tesi risultato lunghezza >=\nsomma 0 0 -1 0")
        self.assertNotEqual(testo, self.testo)
        self.assertNotEqual(prova, self.prova)
        with self.assertRaisesRegex(ValueError, "fuori dominio"):
            verifica(testo, prova)

    def test_un_altra_premessa_non_giustifica_il_limite(self):
        for riga in ("somma 0 0 0 0", "somma 1 0 0 0", "somma 0 0 1", "somma 0 0 1 0 0"):
            with self.subTest(riga=riga), self.assertRaises(ValueError):
                verifica(self.testo, self.prova.replace("somma 0 0 1 0", riga))

    def test_un_requisito_piu_debole_invalida_la_prova(self):
        testo = self.testo.replace("da 0 a lunghezza)", "da 0 a 100)")
        with self.assertRaisesRegex(ValueError, "non dimostra"):
            verifica(testo, self.prova)

    def test_l_intermedio_deve_entrare_anche_se_viene_cancellato(self):
        testo = self.testo.replace("lunghezza - letti", "(lunghezza + 1) - 1 - letti")
        prova = self.prova.replace("calcolo lunghezza letti -", """calcolo lunghezza 1 +
somma 1 0 0 0
somma 0 1 0 0
calcolo lunghezza 1 + 1 -
somma 1 0 0 0
somma 0 1 0 0
calcolo lunghezza 1 + 1 - letti -""").replace("corpo lunghezza letti -", "corpo lunghezza 1 + 1 - letti -")
        with self.assertRaisesRegex(ValueError, "non dimostra"):
            verifica(testo, prova)
        verifica(testo.replace("9223372036854775807", "9223372036854775806"), prova)

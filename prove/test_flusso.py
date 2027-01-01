# SPDX-License-Identifier: Apache-2.0
"""Un salto interno alla sezione può cambiare il percorso o perdere il ritorno."""

from pathlib import Path
from struct import iter_unpack, pack_into
import unittest
from unittest.mock import patch

from tale import lotto_nativo, nativo
from tale.modello import leggi
from tale.moduli import leggi_modulo


RADICE = Path(__file__).resolve().parents[1]


class Flusso(unittest.TestCase):
    def alterazione(self, genera, programma, scegli):
        # Altera una sola parola dopo la chiusura dei salti. La composizione
        # riceve così gli stessi byte che il riscontro rileggerà dal Mach-O.
        immagine = genera(programma)
        testo = nativo.testo_immagine(immagine)
        parole = [p for p, in iter_unpack("<I", testo)]
        indice, sostituta = scegli(parole)
        self.rifiuta(genera, programma, testo, indice, sostituta)

    def rifiuta(self, genera, programma, testo, indice, sostituta):
        self.assertNotEqual(testo[indice * 4:indice * 4 + 4], sostituta.to_bytes(4, "little"))
        completa = nativo._Codice.completa

        def altera(codice):
            dati = bytearray(completa(codice))
            self.assertEqual(dati, testo)
            pack_into("<I", dati, 4 * indice, sostituta)
            return bytes(dati)

        with patch.object(nativo._Codice, "completa", altera):
            with self.assertRaisesRegex(ValueError, "incoerente"):
                genera(programma)

    def test_ogni_destinazione_spostata_di_una_parola(self):
        programma = leggi((RADICE / "esempi/area.tale").read_text(encoding="utf-8"))
        fonte = RADICE / "compilatore/avvio.tale"
        nucleo, _ = leggi_modulo(fonte, fonte.read_bytes())
        for genera, unita in ((nativo.immagine, programma),
                              (lotto_nativo.immagine_lotto, programma),
                              (lotto_nativo.immagine_avvio, nucleo)):
            testo = nativo.testo_immagine(genera(unita))
            # La coda dell'automa contiene dati. Quattro stati consecutivi
            # possono avere per caso la stessa codifica di un salto.
            codice = testo[:-65536] if genera is lotto_nativo.immagine_avvio and unita.ciclo.parole else testo
            if len(codice) < len(testo):
                # Il salto iniziale punta al primo byte della tabella,
                # ancora nella sezione __text ma oltre l'ultima istruzione.
                self.rifiuta(genera, unita, testo, 0, 0x14000000 | (len(codice) // 4))
            visti = set()
            for indice, (parola,) in enumerate(iter_unpack("<I", codice)):
                # I quattro gestori finali contengono solo chiamate di sistema e testi.
                if parola == 0x100000E1:  # ADR x1, primo messaggio
                    break
                if parola >> 26 in (0b000101, 0b100101):
                    tipo = "BL" if parola >> 31 else "B"
                    nuova = parola ^ 1
                elif parola >> 24 == 0x54:
                    tipo = "B.cond"
                    nuova = parola ^ 32
                else:
                    continue
                visti.add(tipo)
                with self.subTest(percorso=genera.__name__, indice=indice, tipo=tipo):
                    self.rifiuta(genera, unita, testo, indice, nuova)
            self.assertEqual(visti, {"B", "BL", "B.cond"})

    def test_ingresso_decimale(self):
        programma = leggi((RADICE / "esempi/quadrato.tale").read_text(encoding="utf-8"))

        def devia(parole):
            i = parole.index(0xF100081F) + 1  # cmp x0, 2 seguito da B.NE
            # Entra nel gestore saltando la preparazione del descrittore.
            return i, parole[i] + 32

        def salta_controllo(parole):
            i = parole.index(0xF100251F) + 1  # cmp x8, 9 seguito da B.HI
            return i, parole[i] ^ 1

        for caso in (devia, salta_controllo):
            with self.subTest(alterazione=caso.__name__):
                self.alterazione(nativo.immagine, programma, caso)

    def test_rifiuto_diretto_al_gestore_di_ingresso(self):
        programma = leggi((RADICE / "esempi/quadrato.tale").read_text(encoding="utf-8"))
        nativo.immagine(programma)
        completa = nativo._Codice.completa

        def scambia(codice):
            # Anche l’indice consegnato al lettore concorda con il ramo errato.
            # Il gestore stampa però il messaggio per dati malformati.
            codice.etichette["requisito"] = codice.etichette["ingresso"]
            return completa(codice)

        with patch.object(nativo._Codice, "completa", scambia):
            with self.assertRaisesRegex(ValueError, "incoerente"):
                nativo.immagine(programma)

    def test_ciclo_di_stampa_e_ripresa(self):
        programma = leggi((RADICE / "esempi/massimo.tale").read_text(encoding="utf-8"))

        def devia(parole):
            # La ripresa deve puntare all’istruzione che riserva lo spazio sulla pila.
            i = parole.index(0x910083FF) + 2  # add sp, sp, 32 e mov x0, 1
            return i, parole[i] + 1

        def inverti(parole):
            # La conversione decimale ripete la divisione solo a quoziente non nullo.
            i = parole.index(0xAA0503E0) + 2  # mov x0, x5 e cmp x0, 0
            return i, parole[i] ^ 1

        def ripeti(p):
            return nativo.immagine(p, ripeti=True)

        for genera, caso in ((nativo.immagine, inverti), (ripeti, devia)):
            with self.subTest(alterazione=caso.__name__):
                self.alterazione(genera, programma, caso)

    def test_ritorno_privato(self):
        programma = leggi((RADICE / "esempi/area.tale").read_text(encoding="utf-8"))
        # RET x28 al posto di RET x30 perde il ritorno al chiamante privato.
        self.alterazione(nativo.immagine, programma, lambda p: (p.index(0xD65F03C0), 0xD65F0380))

    def test_salto_indiretto_nel_lettore(self):
        programma = leggi((RADICE / "esempi/massimo.tale").read_text(encoding="utf-8"))
        # Né un salto indiretto, né una chiamata indiretta, né un ritorno
        # hanno motivo di sostituire la prima istruzione del processo.
        for parola in (0xD61F0380, 0xD63F0380, 0xD65F03C0):  # BR x28, BLR x28, RET x30
            with self.subTest(parola=hex(parola)):
                self.alterazione(nativo.immagine, programma, lambda p: (0, parola))

    def test_ripresa_della_scansione(self):
        fonte = RADICE / "compilatore/avvio.tale"
        nucleo, _ = leggi_modulo(fonte, fonte.read_bytes())

        def oltre_la_guardia(parole):
            # Il ramo all’indietro dopo add x26, x26, 1 deve rileggere la guardia.
            i = parole.index(0x9100075A) + 1
            return i, parole[i] + 1

        def ritorno_errato(parole):
            # La chiamata privata non può prelevare il ritorno dal ciclo esterno.
            i = parole.index(0xD65F03C0)
            return i, 0xD65F0380

        for cambia in (oltre_la_guardia, ritorno_errato):
            with self.subTest(caso=cambia.__name__):
                self.alterazione(lotto_nativo.immagine_avvio, nucleo, cambia)

    def test_lotto_e_avvio(self):
        area = leggi((RADICE / "esempi/area.tale").read_text(encoding="utf-8"))
        fonte = RADICE / "compilatore/avvio.tale"
        avvio, _ = leggi_modulo(fonte, fonte.read_bytes())

        def oltre_il_salvataggio(parole):
            # La prima BL del ciclo deve conservare x30 in x28 prima della chiamata privata.
            ciclo = parole.index(0xD65F0380) + 1
            i = next(i for i in range(ciclo, len(parole)) if parole[i] >> 26 == 0b100101)
            return i, parole[i] + 1

        for genera, programma in ((lotto_nativo.immagine_lotto, area),
                                  (lotto_nativo.immagine_avvio, avvio)):
            for nome, scegli in (
                ("salto oltre la riserva della pila", lambda p: (0, p[0] + 1)),
                ("chiamata oltre il salvataggio", oltre_il_salvataggio),
                ("salvataggio da x29", lambda p: (1, 0xAA1D03FC)),
                ("ritorno via x30", lambda p: (p.index(0xD65F0380), 0xD65F03C0)),
                ("salto senza ritorno", lambda p: (p.index(0xD65F0380), 0xD61F0380)),
            ):
                with self.subTest(percorso=genera.__name__, alterazione=nome):
                    self.alterazione(genera, programma, scegli)

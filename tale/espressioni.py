# SPDX-License-Identifier: Apache-2.0
"""Espressioni dei moduli che dichiarano tipi o funzioni generiche."""

from itertools import chain

from .lettura import Azione, Ruolo, scegli
from .modello import _Lettore, _errore
from .tipi import tipo


class Espressioni(_Lettore):
    composti = True

    def atomo_composto(self, origine, azione, livello):
        nome = origine.testo
        if azione == Azione.TIPO:
            valore = tipo(self)
            segno = self.attuale.testo
            codice = {".": 52, "{": 53}.get(segno, 0)
            forma, _ = scegli(self.leggi_atomo, segno if codice else "", codice, Ruolo.TIPO)
            if forma == Azione.VARIANTE:
                self.avanza()
                caso = self.nome()
                dati = []
                if self.accetta("("):
                    dati.append(self.espressione(livello=livello + 1))
                    self.esigi(")")
                return self.nodo(origine, "variante", *dati, valore=(valore, caso))

            self.esigi("{")
            campi = []
            valori = []
            while True:
                parola = self.attuale
                campo = self.nome()
                if campo in campi:
                    _errore(parola, f"il campo «{campo}» è già presente.")
                self.esigi(":")
                campi.append(campo)
                valori.append(self.espressione(livello=livello + 1))
                if not self.accetta(","):
                    break
            self.esigi("}")
            return self.nodo(origine, "struttura", *valori, valore=(valore, tuple(campi)))

        # Istanza di una funzione generica.
        self.avanza()
        self.esigi("[")
        tipi = [tipo(self)]
        while self.accetta(","):
            tipi.append(tipo(self))
        self.esigi("]")
        self.esigi("(")
        dati = [self.espressione(livello=livello + 1)]
        while self.accetta(","):
            dati.append(self.espressione(livello=livello + 1))
        self.esigi(")")
        return self.nodo(origine, "istanza", *dati, valore=(nome, tuple(tipi)))

    def proiezioni(self, valore, livello):
        while self.attuale.testo == ".":
            if self.riga_legame and self.attuale.riga != self.riga_legame:
                break
            segno = self.avanza()
            valore = self.nodo(segno, "campo", valore, valore=self.nome())
        return valore

    def casi(self, soggetto, livello, origine):
        # Guarda solo l’etichetta del primo ramo. Se è un intero, restituisci
        # «caso» al lettore degli interi senza leggere due volte le cifre.
        inizio = self.attuale
        self.esigi("caso")
        if not self.attuale.testo.isidentifier() or self.attuale.testo in self.costanti:
            self.parole = chain((self.attuale,), self.parole)
            self.attuale = inizio
            return None

        scelte = []
        rami = []
        visti = set()
        while True:
            parola = self.attuale
            caso = self.nome()
            if caso in visti:
                _errore(parola, f"il caso «{caso}» è già presente.")
            visti.add(caso)
            nome = ""
            if self.accetta("("):
                dato = self.attuale
                nome = self.nome()
                self.esigi(")")
                if (nome in self.legami or nome in self.parametri or nome in self.firme
                        or nome in self.tipi or nome in self.generici or nome in ("vero", "falso")):
                    _errore(dato, f"il nome «{nome}» è già in uso.")
                vincolo = self.nodo(dato, "vincolo", valore=nome)
                self.legami[nome] = vincolo, True, False
            try:
                rami.append(self.blocco(livello + 1))
            finally:
                if nome:
                    del self.legami[nome]
            scelte.append((caso, nome))
            if not self.accetta("caso"):
                break
        self.esigi("}")
        return self.nodo(origine, "esamina", soggetto, *rami, valore=tuple(scelte))

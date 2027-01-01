# SPDX-License-Identifier: Apache-2.0
"""Blocchi locali di byte. Una lettura conserva il valore visibile in quel punto."""

from copy import copy
from dataclasses import dataclass, replace

from .modello import Errore, _dimensione, _errore, _NODI
from .prestiti import Evento, controlla
from .indici import Parametro, calcola, valori_ammessi


@dataclass(frozen=True)
class Memoria:
    percorsi: tuple
    scritture: tuple
    decisioni: tuple
    vincoli: tuple = ()

    def verifica_valori(self, prova):
        """Ricostruisci l'ultima scrittura dalla traccia, senza la tabella del lettore."""
        for eventi, scelte in zip(self.percorsi, self.decisioni):
            condizioni = []
            for test, vero in scelte:
                formula, _ = prova.traduci(test, percorso=None)
                condizioni.append(formula if vero else f"(not {formula})")
            percorso = "(and true " + " ".join(condizioni) + ")"
            basi = {}
            celle = {}
            for e in eventi:
                if e.op == "spazio":
                    basi[e.nome] = e.nome, 0
                elif e.op in ("osserva", "modifica", "sposta"):
                    blocco, base = basi[e.origine]
                    basi[e.nome] = blocco, base + e.inizio
                elif e.op in ("leggi", "scrivi"):
                    blocco, base = basi[e.nome]
                    posto = blocco, base + e.inizio
                    if e.op == "scrivi":
                        celle[posto] = e.dato
                    else:
                        atteso, _ = prova.traduci(celle[posto], percorso=None)
                        letto, _ = prova.traduci(e.dato, percorso=None)
                        prova.verifica(f"(and {percorso} (distinct {letto} {atteso}))",
                                       f"Lettura diversa dall’ultima scrittura alla riga {e.dove.riga}")


class Blocchi:
    """L'indirizzo logico è la coppia (dichiarazione, indice assoluto)."""

    def __init__(self, assegnati=None):
        self.assegnati = assegnati or {}
        self.in_indice = False
        self.prefisso = ""
        self.progressivo = 0
        self.vincoli = []
        self.nomi = {}
        self.valori = {}
        self.tracce = [()]
        self.decisioni = [()]
        self.scritture = []
        self.condizioni = ()

    def interno(self, nome):
        return self.prefisso + nome if nome else ""

    def registra(self, evento):
        if self.prefisso:
            evento = replace(evento, nome=self.interno(evento.nome), origine=self.interno(evento.origine))
        self.tracce = [traccia + (evento,) for traccia in self.tracce]

    def termina(self, dove, locali):
        for nome in reversed(locali):
            op, blocco, _, _ = self.nomi.pop(nome)
            if nome.startswith("0vista"):
                # Il corto circuito può saltare l'intera chiamata annidata.
                interno = self.interno(nome)
                fine = Evento("scade", dove, interno)
                self.tracce = [t + (fine,) if any(e.nome == interno for e in t) else t for t in self.tracce]
            elif op in ("osserva", "modifica"):
                self.registra(Evento("scade", dove, nome))
            else:
                nome = self.interno(nome)
                fine = Evento("rilascia", dove, nome)
                # Il trasferimento consuma il vecchio permesso soltanto
                # nei percorsi che attraversano l'istruzione di spostamento.
                self.tracce = [t if any(e.op == "sposta" and e.origine == nome for e in t)
                               else t + (fine,) for t in self.tracce]
                if op == "spazio":
                    self.valori = {k: v for k, v in self.valori.items() if k[0] != blocco}

    def concludi(self, corpo):
        if not any(self.tracce):
            return None
        _dimensione(corpo)
        for traccia in self.tracce:
            controlla(traccia)
        return Memoria(tuple(self.tracce), tuple(self.scritture), tuple(self.decisioni), tuple(self.vincoli))

    def origine(self, parola):
        if parola.testo not in self.nomi:
            _errore(parola, f"«{parola.testo}» non è uno spazio o una vista locale disponibile.")
        return self.nomi[parola.testo]

    def indice(self, lettore):
        # Anche fuori dall'espressione finale i calcoli devono restare in Intero.
        if self.in_indice:
            _errore(lettore.attuale, "per usare un byte come indice leggilo prima con «sia».")
        self.in_indice = True
        formula = lettore.espressione()
        self.in_indice = False
        _dimensione(formula)
        valore = calcola(formula, self.assegnati)
        if formula.op != "numero":
            # Il percorso deve giustificare proprio il byte scelto, anche
            # quando la garanzia pubblica non distingue due celle adiacenti.
            posizione = lettore.crea(formula, "numero", valore=valore)
            uguaglianza = lettore.crea(formula, "=", formula, posizione)
            self.vincoli.append((self.condizioni, uguaglianza, "logico",
                                 f"Specializzazione errata dell’indice alla riga {formula.riga}"))
        return valore

    def capienza(self, lettore):
        parola = lettore.attuale
        if parola.testo in lettore.costanti:
            return lettore.costanti[lettore.avanza().testo]
        if parola.decimale is None and not parola.testo.isdecimal():
            _errore(parola, "per la posizione o la capienza serve un numero o una costante intera.")
        return lettore.numero(parola, False).valore

    def dichiara(self, lettore, parola):
        nome = parola.testo
        azione = lettore.avanza()
        op = azione.testo
        if op == "spazio":
            lettore.esigi("(")
            quanti = self.capienza(lettore)
            lettore.esigi(")")
            if not 1 <= quanti <= 4096:
                _errore(azione, "uno spazio locale richiede da 1 a 4096 byte.")
            self.nomi[nome] = op, self.interno(nome), 0, quanti
            self.registra(Evento(op, parola, nome, fine=quanti))
            return
        fonte = lettore.attuale
        _, blocco, base, fine = self.origine(fonte)
        lettore.avanza()
        inizio = 0
        if op != "sposta" and lettore.accetta("["):
            inizio = self.indice(lettore)
            lettore.esigi(",")
            fine = self.indice(lettore)
            lettore.esigi("]")
        if op == "sposta":
            evento = Evento(op, parola, nome, fonte.testo)
        else:
            evento = Evento(op, parola, nome, fonte.testo, inizio, fine)
        self.registra(evento)
        self.nomi[nome] = op, blocco, base + inizio, fine - inizio

    def posizione(self, lettore, parola, op):
        _, blocco, base, _ = self.origine(parola)
        if not lettore.accetta("["):
            _errore(parola, "un blocco o una vista locale non può uscire dal proprio ambito: indica un byte.")
        indice = self.indice(lettore)
        lettore.esigi("]")
        evento = Evento(op, parola, parola.testo, inizio=indice, fine=indice + 1)
        return evento, (blocco, base + indice)

    def leggi(self, lettore, parola):
        evento, posto = self.posizione(lettore, parola, "leggi")
        # Una lettura non inizializzata viene respinta dal controllo di
        # percorso prima che il corpo sia consegnato al verificatore.
        valore = self.valori.get(posto)
        if valore is None:
            # La causa può precedere la lettura, per esempio una scrittura
            # fuori dalla vista. Segnala il primo accesso illegittimo.
            for traccia in self.tracce:
                controlla(traccia + (replace(evento, nome=self.interno(evento.nome)),))
            _errore(parola, f"il byte {evento.inizio} di «{parola.testo}» non è inizializzato.")
        self.registra(replace(evento, dato=valore))
        lettore.nodi += _dimensione(valore)[0]
        if lettore.nodi > _NODI + lettore.parole_chiamate:
            _errore(parola, "le letture espanse superano la dimensione ammessa della funzione.")
        return valore

    def scrivi(self, lettore, livello):
        origine = lettore.avanza()
        lettore.riga_legame = origine.riga
        parola = lettore.avanza()
        evento, posto = self.posizione(lettore, parola, "scrivi")
        lettore.esigi("=")
        valore = lettore.espressione(livello=livello)
        if lettore.attuale.riga == origine.riga:
            _errore(lettore.attuale, "dopo «scrivi» vai a capo.")
        lettore.riga_legame = None
        # Le letture del lato destro precedono l'aggiornamento della cella.
        self.registra(replace(evento, dato=valore))
        self.scritture.append((self.condizioni, valore))
        self.valori[posto] = valore

    def scelta(self, lettore, origine, test, minimo, livello):
        def alternativa():
            lettore.esigi("altrimenti")
            if lettore.attuale.testo == "se":
                return lettore.espressione(minimo, livello + 1)
            return lettore.blocco(livello + 1)

        vero, falso = self.bivio(lettore, origine, test, lambda: lettore.blocco(livello + 1), alternativa)
        return lettore.nodo(origine, "se", test, vero, falso)

    def corto_circuito(self, lettore, origine, test, op, minimo, livello):
        def secondo():
            return lettore.espressione(minimo, livello + 1)

        if op == "o":
            return self.bivio(lettore, origine, test, lambda: None, secondo)[1]
        return self.bivio(lettore, origine, test, secondo, lambda: None)[0]

    def bivio(self, lettore, origine, test, ramo_vero, ramo_falso):
        """Conserva i permessi di ciascun ramo fino all'ultimo uso su quel percorso."""
        prima, dati, condizioni = self.tracce, self.valori.copy(), self.condizioni
        scelte = self.decisioni
        self.decisioni = [(*s, (test, True)) for s in scelte]
        self.condizioni = (*condizioni, (test, True))
        vero = ramo_vero()
        a_sinistra, sinistra = self.tracce, self.valori
        esiti_veri = self.decisioni
        self.decisioni = [(*s, (test, False)) for s in scelte]
        self.tracce, self.valori = prima, dati
        self.condizioni = (*condizioni, (test, False))
        falso = ramo_falso()
        self.condizioni = condizioni
        self.tracce = a_sinistra + self.tracce
        self.decisioni = esiti_veri + self.decisioni
        if len(self.tracce) > 64:
            _errore(origine, "la memoria locale supera 64 percorsi di controllo.")
        # Dopo il bivio una parola è leggibile solo se esiste in entrambi
        # i rami. Il controllo dei prestiti verifica anche i singoli accessi.
        for posto in self.valori.keys() - sinistra.keys():
            del self.valori[posto]
        for posto, destro in self.valori.items():
            sinistro = sinistra[posto]
            if sinistro is not destro:
                self.valori[posto] = lettore.nodo(origine, "se", test, sinistro, destro)
                _dimensione(self.valori[posto])
        return vero, falso


def corpo_locale(lettore, richiede):
    """Specializza solo gli ingressi che determinano la posizione di un byte."""
    apertura, parole = lettore.attuale, lettore.parole
    iniziali = lettore.nodi, lettore.parole_chiamate
    percorsi, scritture, decisioni, vincoli = [], [], [], []

    def leggi(assegnati, condizioni):
        # Ogni visita usa gli stessi token e la stessa arena. Riavvia solo
        # il cursore e i legami locali quando compare un indice ancora libero.
        lettore.attuale, lettore.parole = apertura, copy(parole)
        lettore.nodi, lettore.parole_chiamate = iniziali
        lettore.legami = {}
        lettore.riga_legame = None
        lettore.risorse = []
        memoria = Blocchi(assegnati)
        memoria.condizioni = condizioni
        memoria.decisioni = [condizioni]
        lettore.blocchi = memoria
        try:
            corpo = lettore.blocco()
            dati = memoria.concludi(corpo)
        except Parametro as richiesta:
            parametro = richiesta.nodo
        except Errore as errore:
            if not assegnati:
                raise
            caso = ", ".join(f"{nome} = {n}" for nome, n in assegnati.items())
            raise Errore(f"{errore} Caso controllato con {caso}.") from errore
        else:
            if dati:
                percorsi.extend(dati.percorsi)
                scritture.extend(dati.scritture)
                decisioni.extend(dati.decisioni)
                vincoli.extend(dati.vincoli)
                if len(percorsi) > 64:
                    _errore(apertura, "la memoria locale supera 64 percorsi di controllo.")
            return corpo

        nome = parametro.valore
        valori = valori_ammessi(richiede, nome)
        if valori is None or not 1 <= valori.stop - valori.start <= 64:
            _errore(parametro, f"per l’indice «{nome}» indica in «richiede» un intervallo da 1 a 64 valori.")
        # L'ultimo caso di ogni selezione è implicito nel codice emesso.
        # Una deduzione inesatta del dominio deve perciò impedire la firma.
        def numero(n):
            return lettore.crea(parametro, "numero", valore=n)

        minimo = lettore.crea(parametro, "<=", numero(valori.start), parametro)
        massimo = lettore.crea(parametro, "<=", parametro, numero(valori.stop - 1))
        copertura = lettore.crea(parametro, "e", minimo, massimo)
        vincoli.append((condizioni, copertura, "logico", f"Copertura incompleta dell’indice «{nome}»"))

        def scegli(inizio, fine, ramo):
            if fine == inizio + 1:
                return leggi({**assegnati, nome: inizio}, ramo)
            centro = (inizio + fine) // 2
            test = lettore.crea(parametro, "<", parametro, numero(centro))
            prima = scegli(inizio, centro, (*ramo, (test, True)))
            dopo = scegli(centro, fine, (*ramo, (test, False)))
            if prima == dopo:
                return prima
            return lettore.nodo(parametro, "se", test, prima, dopo)

        return scegli(valori.start, valori.stop, condizioni)

    corpo = leggi({}, ())
    lettore.blocchi = None
    if not percorsi:
        return corpo, None
    _dimensione(corpo)
    return corpo, Memoria(tuple(percorsi), tuple(scritture), tuple(decisioni), tuple(vincoli))

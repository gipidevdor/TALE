# SPDX-License-Identifier: Apache-2.0
"""Legge le firme e conserva le parole dei blocchi per la specializzazione."""

from dataclasses import dataclass

from .confini import confini
from .delimitatori import ACCETTA, AVANZA, ESIGI, transizione
from .fasi import contratto
from .modello import _Parola, _RISERVATE, _errore, _PAROLE_INGRESSO
from .ruoli import classifica


@dataclass(frozen=True)
class Tipo:
    nome: _Parola
    generico: tuple[str, ...]
    forma: str
    membri: tuple[tuple[str, str], ...]
    profondità: int = 0


@dataclass(frozen=True)
class Funzione:
    nome: _Parola
    pubblica: bool
    generico: tuple[str, ...]
    parametri: tuple[tuple[str, str], ...]
    ritorno: str
    richiede: list[list[_Parola]]
    garantisce: list[list[_Parola]]
    passi: list[list[_Parola]]
    corpo: list[_Parola]
    misura: list[_Parola]


def tipo(lettore, livello=1):
    """Legge un riferimento di tipo usando anche il lettore delle espressioni."""
    if livello > 48:
        _errore(lettore.attuale, "tipo troppo annidato.")
    if lettore.attuale.testo in ("Intero", "Logico"):
        return lettore.avanza().testo
    nome = lettore.nome()
    if isinstance(nome, _Parola):
        nome = nome.testo
    if not lettore.accetta("["):
        return nome
    argomenti = [tipo(lettore, livello + 1)]
    while lettore.accetta(","):
        argomenti.append(tipo(lettore, livello + 1))
    lettore.esigi("]")
    return nome + "[" + ",".join(argomenti) + "]"


class _Lettore:
    def __init__(self, parole, delimitatori=None, esegui_confini=None, ruoli=None, fasi=None):
        self.parole = parole
        self.indice = 0
        self.delimitatori = delimitatori
        self.ruoli = ruoli
        self.fasi = fasi
        self.chiusure = confini(parole, esegui_confini) if esegui_confini else None

    @property
    def attuale(self):
        return self.parole[self.indice]

    def avanza(self, segno=None, obbligo=AVANZA):
        parola = self.attuale
        passo, errore = transizione(self.delimitatori, parola.testo, segno, obbligo)
        if errore == 1:
            _errore(parola, f"qui mi aspetto «{segno}».")
        if errore == 4:
            _errore(parola, "fine del sorgente inattesa.")
        if not passo:
            return None
        self.indice += 1
        return parola

    def accetta(self, segno):
        return self.avanza(segno, ACCETTA) is not None

    def esigi(self, segno):
        self.avanza(segno, ESIGI)

    def nome(self):
        testo = self.attuale.testo
        riservata = self.attuale.riservata
        if riservata is None:
            riservata = testo in _RISERVATE
        # Le firme riservano anche le due introduzioni di un tipo.
        _, errore = classifica(self.ruoli, testo, 0, 0, 0, 0, 0, 0,
                               testo.isidentifier(), riservata or testo in ("struttura", "variante"))
        if errore:
            _errore(self.attuale, "qui serve un nome libero.")
        return self.avanza()

    def generici(self):
        nomi = []
        if self.accetta("["):
            while True:
                nome = self.nome()
                if nome.testo in nomi:
                    _errore(nome, f"il parametro di tipo «{nome.testo}» è già dichiarato.")
                if len(nomi) >= 2:
                    _errore(nome, "sono ammessi al massimo due parametri di tipo.")
                nomi.append(nome.testo)
                if not self.accetta(","):
                    break
            self.esigi("]")
        return tuple(nomi)

    def membri(self, variante=False, *, limite=128):
        membri = {}
        while True:
            nome = self.nome()
            if nome.testo in membri:
                _errore(nome, f"il nome «{nome.testo}» è già dichiarato.")
            if variante:
                dato = ""
                if self.accetta("("):
                    dato = tipo(self)
                    self.esigi(")")
            else:
                self.esigi(":")
                dato = tipo(self)
            if len(membri) >= limite:
                _errore(nome, f"la dichiarazione supera il limite di {limite} componenti.")
            membri[nome.testo] = dato
            if not self.accetta(","):
                return tuple(membri.items())

    def blocco(self):
        self.esigi("{")
        inizio = self.indice
        if self.chiusure is not None:
            # La diagnosi appartiene al blocco effettivamente richiesto.
            # Un errore in un'altra firma conserva l'ordine del primo avvio.
            fine = self.chiusure[inizio - 1]
            if fine is None:
                _errore(self.parole[-1], "manca «}» alla fine del blocco.")
            if fine == inizio:
                _errore(self.parole[fine], "qui serve un'espressione.")
            self.indice = fine + 1
            return self.parole[inizio:fine]
        profondità = 1
        while profondità:
            parola = self.attuale
            if not parola.testo:
                _errore(parola, "manca «}» alla fine del blocco.")
            self.avanza()
            if parola.testo == "{":
                profondità += 1
            elif parola.testo == "}":
                profondità -= 1
        if self.indice == inizio + 1:
            _errore(parola, "qui serve un'espressione.")
        return self.parole[inizio:self.indice - 1]

    def funzione(self, pubblica, nome, generico):
        self.esigi("(")
        parametri = self.membri(limite=_PAROLE_INGRESSO)
        self.esigi(")")
        self.esigi("restituisce")
        ritorno = tipo(self)
        requisiti, misura, garanzie, passi = contratto(self)
        return Funzione(nome, pubblica, generico, parametri, ritorno,
                        requisiti, garanzie, passi, self.blocco(), misura or [])


def dichiarazioni(parole, delimitatori=None, esegui_confini=None, ruoli=None, fasi=None):
    """Riceve le parole del modulo, compresa la sentinella finale."""
    lettore = _Lettore(parole, delimitatori, esegui_confini, ruoli, fasi)
    tipi = {}
    funzioni = {}
    while lettore.attuale.testo:
        pubblica = lettore.accetta("pubblica")
        forma = lettore.attuale.testo
        if forma not in ("struttura", "variante", "funzione"):
            _errore(lettore.attuale, "qui serve una struttura, una variante o una funzione.")
        lettore.avanza()
        nome = lettore.nome()
        if nome.testo in tipi or nome.testo in funzioni:
            _errore(nome, f"il nome «{nome.testo}» è già dichiarato.")
        generico = lettore.generici()
        if len(funzioni if forma == "funzione" else tipi) >= 16:
            _errore(nome, "il modulo ammette al massimo 16 tipi e 16 funzioni.")
        if forma == "funzione":
            funzioni[nome.testo] = lettore.funzione(pubblica, nome, generico)
        else:
            if pubblica:
                _errore(nome, "solo una funzione può essere pubblica.")
            profondità = 0
            if forma == "variante" and lettore.accetta("fino"):
                lettore.esigi("a")
                numero = lettore.avanza()
                cifre = numero.testo.lstrip("0") or "0"
                if not numero.testo.isdecimal() or len(cifre) > 3 or not 1 <= int(cifre) <= 127:
                    _errore(numero, "la profondità deve essere un intero da 1 a 127.")
                profondità = int(cifre)
            lettore.esigi("{")
            membri = lettore.membri(variante=forma == "variante")
            lettore.esigi("}")
            if profondità and membri[0][1]:
                _errore(nome, "il primo caso della variante ricorsiva deve essere senza dato.")
            tipi[nome.testo] = Tipo(nome, generico, forma, membri, profondità)
    return tipi, funzioni


def _scomponi(testo, origine):
    """Le virgole interne a un'applicazione appartengono al tipo annidato."""
    nome, apre, coda = testo.partition("[")
    if not nome.isidentifier() or (apre and not coda.endswith("]")):
        _errore(origine, f"tipo «{testo}» mal formato.")
    if not apre:
        return nome, ()
    livello = 0
    inizio = 0
    argomenti = []
    for indice, carattere in enumerate(coda[:-1]):
        if carattere == "[":
            livello += 1
        elif carattere == "]":
            livello -= 1
            if livello < 0:
                _errore(origine, "parentesi di tipo non bilanciate.")
        elif carattere == "," and livello == 0:
            argomenti.append(coda[inizio:indice])
            inizio = indice + 1
    if livello:
        _errore(origine, "parentesi di tipo non bilanciate.")
    argomenti.append(coda[inizio:-1])
    return nome, tuple(argomenti)


@dataclass(frozen=True)
class Schema:
    """Una vista finita del tipo. Al fondo resta solo l'indice del caso zero."""
    tipo: str
    foglie: tuple[str, ...]
    figli: tuple
    percorsi: tuple[str, ...]
    termini: tuple[int, ...] = ()
    chiuso: bool = False


class Catalogo:
    """Ogni tipo concreto ha un solo schema di campi, indipendente dal punto d'uso."""

    def __init__(self, tipi, *, espandi=True):
        self.tipi = tipi
        self._campi = {"Intero": {}, "Logico": {}}
        self._schemi = {}
        self._attivi = {}
        # Anche una dichiarazione mai usata deve avere una rappresentazione.
        for nome, dichiarazione in tipi.items():
            ambiente = dict.fromkeys(dichiarazione.generico, "Intero")
            if nome in ambiente:
                _errore(dichiarazione.nome, "un parametro di tipo nasconde la dichiarazione.")
            concreto = self._costruisci(dichiarazione, ambiente, dichiarazione.nome)
            if espandi:
                self.schema(concreto)

    def tipo(self, testo, ambiente, origine):
        """Sostituisce simultaneamente i parametri e convalida ogni tipo ottenuto."""
        if len(testo) > 1024:
            _errore(origine, "il nome del tipo supera 1024 caratteri.")
        if testo in ambiente:
            testo = ambiente[testo]
            ambiente = {}
        if testo in self._campi and (not ambiente or "[" not in testo):
            return testo
        nome, argomenti = _scomponi(testo, origine)
        if nome not in self.tipi or nome in ambiente:
            _errore(origine, f"non conosco il tipo «{nome}».")
        dichiarazione = self.tipi[nome]
        if len(argomenti) != len(dichiarazione.generico):
            if not dichiarazione.generico:
                _errore(origine, f"«{nome}» non accetta parametri di tipo.")
            numero = "un parametro" if len(dichiarazione.generico) == 1 else "due parametri"
            _errore(origine, f"«{nome}» richiede {numero} di tipo.")
        valori = tuple(self.tipo(a, ambiente, origine) for a in argomenti)
        return self._costruisci(dichiarazione, dict(zip(dichiarazione.generico, valori)), origine)

    def _costruisci(self, dichiarazione, ambiente, origine):
        nome = dichiarazione.nome.testo
        completo = nome + ("[" + ",".join(ambiente.values()) + "]" if ambiente else "")
        if completo in self._campi:
            return completo
        if nome in self._attivi:
            if completo != self._attivi[nome]:
                _errore(origine, f"la ricorsione di «{nome}» cambia i parametri di tipo.")
            # Il collegamento è nominale. Lo schema controllerà che ogni
            # cammino ciclico attraversi una variante con misura decrescente.
            return completo
        if len(completo) > 1024:
            _errore(origine, "il nome del tipo supera 1024 caratteri.")
        self._attivi[nome] = completo
        try:
            campi = {}
            for campo, testo in dichiarazione.membri:
                campi[campo] = self.tipo(testo, ambiente, dichiarazione.nome) if testo else ""
            if len(self._campi) - 2 >= 256:
                _errore(origine, "il modulo supera il limite di 256 tipi concreti.")
            self._campi[completo] = campi
        finally:
            del self._attivi[nome]
        return completo

    def schema(self, tipo):
        if tipo not in self._schemi:
            self._schemi[tipo] = self._espandi(tipo, {}, set(), 128)
        return self._schemi[tipo]

    def _espandi(self, tipo, residui, attivi, spazio):
        if self.forma(tipo) == "scalare":
            return Schema(tipo, (tipo,), (), ("",))
        dichiarazione = self.tipi[tipo.partition("[")[0]]
        origine = dichiarazione.nome
        variante = dichiarazione.forma == "variante"
        if spazio < 1:
            _errore(origine, f"il tipo «{tipo}» supera il limite di 128 parole.")
        if dichiarazione.profondità:
            ancora = residui.get(tipo, dichiarazione.profondità)
            if not ancora:
                return Schema(tipo, ("Intero",), (), ("[caso]",), (0,), chiuso=True)
            residui = dict(residui)
            residui[tipo] = ancora - 1
            attivi = set()
        if tipo in attivi:
            _errore(origine, f"definizione ciclica di «{tipo}»: serve una variante con «fino a».")
        foglie = ["Intero"] if variante else []
        figli = []
        percorsi = ["[caso]"] if variante else []
        termini = []
        for nome, campo in self._campi[tipo].items():
            inizio = len(foglie)
            figlio = None
            if campo:
                figlio = self._espandi(campo, residui, attivi | {tipo}, spazio - len(foglie))
                foglie.extend(figlio.foglie)
                percorsi.extend(f".{nome}{p}" for p in figlio.percorsi)
                termini.extend(inizio + i for i in figlio.termini)
            if len(foglie) > spazio:
                _errore(origine, f"il tipo «{tipo}» supera il limite di 128 parole.")
            figli.append((nome, figlio, inizio))
        return Schema(tipo, tuple(foglie), tuple(figli), tuple(percorsi), tuple(termini))

    def membri(self, tipo):
        return self._campi[tipo].copy()

    def forma(self, tipo):
        if tipo in ("Intero", "Logico"):
            return "scalare"
        return self.tipi[tipo.partition("[")[0]].forma

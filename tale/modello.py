# SPDX-License-Identifier: Apache-2.0
"""Dal testo italiano all'albero tipato di una funzione TALE."""

import re
from bisect import bisect_left
from dataclasses import dataclass, replace
from functools import lru_cache
from typing import NamedTuple, Optional, TYPE_CHECKING
from unicodedata import normalize


from .arena import Arena, CODICI, NOMI
from .delimitatori import ACCETTA, AVANZA, ESIGI, transizione
from .fasi import contratto, decidi
from .lettura import Azione, Forma, Ruolo, implicito, scegli
from .ruoli import classifica


if TYPE_CHECKING:
    from .blocchi import Memoria
    from .alberi import Albero
    from .catene import Catena


class Errore(ValueError):
    """Diagnosi riferita a una posizione del testo sorgente."""


@dataclass(frozen=True)
class Nodo:
    op: str
    argomenti: tuple
    valore: object
    riga: int
    colonna: int

    @classmethod
    def da_arena(cls, arena, indice):
        """Stessa interfaccia immutabile del primo avvio, senza copiare i campi."""
        vista = object.__new__(cls)
        object.__setattr__(vista, "_arena", arena)
        object.__setattr__(vista, "_indice", indice)
        return vista

    def __getattr__(self, nome):
        if nome in ("op", "argomenti", "valore", "riga", "colonna"):
            return self._arena.campo(self._indice, nome)
        raise AttributeError(nome)


@dataclass(frozen=True)
class Ciclo:
    """Riduzione su un intervallo di byte, con indice crescente di un’unità."""
    direzione: Nodo
    inizio: Nodo
    iniziale: Nodo
    invariante: Nodo
    misura: Nodo
    guardia: Nodo
    passo: Nodo
    valore: Nodo
    stato: Nodo
    garanzia: Nodo
    transizione: tuple = ()
    accetta: Optional[Nodo] = None
    parole: tuple[str, ...] = ()
    coordinate: tuple[Nodo, ...] = ()

    def stati(self):
        """Lo zero assorbe le divergenze, 255 rappresenta il prefisso vuoto."""
        prefissi = {nome[:i] for nome in self.parole for i in range(1, len(nome))}
        altri = sorted(prefissi.difference(self.parole))
        stati = {b"": 255}
        for codice, nome in enumerate((*self.parole, *altri), 1):
            stati[nome.encode()] = codice
        return stati


@dataclass(frozen=True)
class Accumulazione:
    """Un parametro interno conserva il contributo dei passi già eseguiti."""
    parametri: tuple[str, ...]
    corpo: Nodo
    iniziale: int


@dataclass(frozen=True)
class Sospese:
    """Un ramo terminale e una ripresa con i risultati di tutti i figli del passo."""
    guardia: Nodo
    base: Nodo
    passo: Nodo
    decrementi: tuple[int, ...]
    cornice: int = 32
    destinazioni: tuple[str, ...] = ()
    gruppo: tuple["Programma", ...] = ()
    ingresso: Optional[str] = None
    secondi: tuple[Nodo, ...] = ()
    argomenti: tuple[tuple[Nodo, ...], ...] = ()
    basi: tuple[Nodo, ...] = ()
    passi: tuple[Nodo, ...] = ()
    # La riga e la colonna distinguono le visite prima di separarne i campi.
    origini: tuple[tuple[int, int], ...] = ()
    condizioni: tuple[Optional[Nodo], ...] = ()


@dataclass(frozen=True)
class Programma:
    nome: str
    parametri: tuple[str, ...]
    richiede: Nodo
    garantisce: tuple
    corpo: Nodo
    passi: tuple = ()
    funzioni: tuple = ()
    sequenza: bool = False
    ritorno: str = "Intero"
    ciclo: Optional[Ciclo] = None
    aggregati: bool = False
    componenti: tuple[Nodo, ...] = ()
    tipi_uscita: tuple[str, ...] = ()
    proiezioni: tuple[str, ...] = ()
    capienza: tuple = ()
    misura: Optional[Nodo] = None
    catena: Optional["Catena | Albero"] = None
    accumulazione: Optional[Accumulazione] = None
    sospese: Optional[Sospese] = None
    parametri_logici: tuple[int, ...] = ()
    memoria: Optional["Memoria"] = None

    def risultati(self):
        """Nomi interni delle foglie del valore unico indicato da «risultato»."""
        for i, tipo in enumerate(self.tipi_uscita or (self.ritorno,)):
            yield (f"risultato${i}" if i else "risultato"), tipo


class _Parola(NamedTuple):
    """Parola immutabile con posizione e, per i numeri, il risultato del nucleo."""

    testo: str
    riga: int
    colonna: int
    decimale: Optional[tuple[bool, Optional[int]]] = None
    riservata: Optional[bool] = None


@dataclass(frozen=True)
class _Mappa:
    nome: str
    parametri: tuple
    calcolo: _Parola

    def abbassa(self, funzioni):
        """Un’istanza scalare con il contratto della funzione applicata a ogni riga."""
        chiamata = self.calcolo
        destinazione = funzioni.get(chiamata.testo)
        if chiamata.testo == self.nome:
            _errore(chiamata, "una sequenza non può richiamare se stessa.")
        if destinazione is None:
            _errore(chiamata, f"non conosco la funzione «{chiamata.testo}».")
        if destinazione.aggregati:
            _errore(chiamata, "per ogni elemento serve una funzione scalare.")
        if len(destinazione.parametri) != len(self.parametri):
            _errore(chiamata, "serve un parametro per ogni sequenza.")
        if destinazione.ritorno != "Intero":
            _errore(chiamata, "per ogni elemento serve una funzione che restituisce Intero.")
        sostituzioni = dict(zip(destinazione.parametri, self.parametri))

        def rinomina(nodo):
            if nodo.op == "nome":
                return replace(nodo, valore=sostituzioni.get(nodo.valore, nodo.valore))
            return replace(nodo, argomenti=tuple(rinomina(a) for a in nodo.argomenti))

        dati = tuple(Nodo("nome", (), nome, chiamata.riga, chiamata.colonna)
                     for nome in self.parametri)
        corpo = Nodo("chiamata", dati, chiamata.testo, chiamata.riga, chiamata.colonna)
        return Programma(self.nome, self.parametri, rinomina(destinazione.richiede),
                         tuple(rinomina(g) for g in destinazione.garantisce),
                         corpo, sequenza=True)


class FineInattesa(Errore):
    """Il lettore attende ancora una parola alla fine del testo."""


def _errore(dove, messaggio):
    errore = FineInattesa if isinstance(dove, _Parola) and not dove.testo else Errore
    raise errore(f"Riga {dove.riga}, colonna {dove.colonna}: {messaggio}")


def _posizioni_utf8(riga, originale):
    """Associa le colonne NFC ai byte originali sui confini ASCII stabili."""
    posizioni = []
    estensione = 0
    for carattere in originale.decode():
        posizioni.extend([estensione] * len(normalize("NFD", carattere)))
        estensione += len(carattere.encode())
    indice = 0
    for carattere in riga:
        yield posizioni[indice]
        indice += len(normalize("NFD", carattere))


def _sorgente(scansiona):
    """I lettori del primo avvio e le funzioni scalari non offrono viste."""
    return getattr(scansiona, "__dict__", {}).get("sorgente")


def _lessico(testo, storico, scansiona=None, dati=None):
    sorgente = _sorgente(scansiona)
    if not callable(sorgente) or not testo:
        yield from _parole(testo, storico)
        return
    if dati is None:
        dati = testo.encode("utf-8")
    with sorgente(dati) as leggi:
        coordinate = getattr(leggi, "coordinate", None)
        if coordinate is not None and not storico:
            yield from _parole_tale(testo, dati, leggi.unita(), coordinate(), getattr(leggi, "forma_nfc", None))
        else:
            vista = getattr(leggi, "vista_unicode", None)
            originali = vista() if vista and storico else dati
            yield from _parole(testo, storico, leggi, originali.split(b"\n"), bool(vista))


def _parole_tale(testo, dati, unita, coordinate, forma_nfc):
    """Gli intervalli originali delimitano i byte. TALE fornisce la posizione NFC."""
    ascii_semplice = dati.isascii()
    for primo, (fine, forma) in unita.items():
        numero, colonna = coordinate[primo]
        if forma is None:
            if ascii_semplice:
                nome = testo[primo:fine]
            elif forma_nfc:
                nome = forma_nfc(primo, fine)
            else:
                nome = normalize("NFC", dati[primo:fine].decode())
            yield _Parola(nome, numero, colonna, None, False)
        elif isinstance(forma, tuple):
            # La grammatica decide se il segno adiacente indica sottrazione.
            if forma[0] or dati[primo] == 43:
                yield _Parola(chr(dati[primo]), numero, colonna)
                primo += 1
                numero, colonna = coordinate[primo]
            cifre = testo[primo:fine] if ascii_semplice else dati[primo:fine].decode("ascii")
            yield _Parola(cifre, numero, colonna, forma)
        elif not forma:
            # La vista classifica i segni estranei. Soltanto la diagnosi
            # richiede di recuperare il carattere dalla grafia NFC.
            carattere = testo[primo] if ascii_semplice else testo.split("\n")[numero - 1][colonna - 1]
            parola = _Parola(carattere, numero, colonna)
            if not carattere.isalnum():
                _errore(parola, f"non riconosco il carattere «{carattere}».")
            yield parola
        else:
            yield _Parola(forma, numero, colonna, None, forma.isalpha() and forma not in _CONTESTUALI)
    yield _Parola("", *coordinate[len(dati)])


def _parole(testo, storico, leggi=None, originali=None, vista_tale=False):
    righe = testo.split("\n")
    commento = ";" if storico else "//"
    operatori = r"[lL]['’]|" if storico else r"==|!=|<=|>=|"
    cifre = r"[0-9]+|" if leggi is None else ""
    identificatore = getattr(leggi, "identificatore", None)
    nomi = "" if identificatore else r"[^\W\d_]\w*|"
    schema = re.compile(operatori + cifre + nomi + r"\S")
    segni = "().," if storico else "(){}:,<>+-*=.[]"
    base = 0
    for numero, riga in enumerate(righe, 1):
        frase = riga.partition(commento)[0]
        if leggi is not None:
            originale = originali[numero - 1]
            colonne = None
            if riga and not originale.isascii():
                if vista_tale:
                    colonne = [i for i, testa in enumerate(originale) if testa != 128]
                else:
                    colonne = list(_posizioni_utf8(riga, originale))
        posizione = 0
        limite = len(frase)
        while posizione < limite:
            parte = schema.search(frase, posizione)
            if parte is None:
                break
            inizio = parte.start()
            posizione = parte.end()
            forma = parte[0].lower() if storico else parte[0]
            decimale = None
            if leggi is not None and "0" <= forma <= "9":
                meno = inizio > 0 and frase[inizio - 1] == "-"
                primo = inizio - int(meno or (inizio > 0 and frase[inizio - 1] == "+"))
                partenza = base + (colonne[primo] if colonne else primo)
                try:
                    valore, fine = leggi(partenza)
                except OverflowError as errore:
                    valore, fine = None, errore.fine
                posizione = primo + fine - partenza
                forma = frase[inizio:posizione]
                decimale = meno, valore
            elif identificatore and forma.isalnum() and not forma.isdecimal():
                # La tabella di TALE usa gli offset assoluti del file prima
                # della normalizzazione. Le colonne delle diagnosi sono NFC.
                primo = base + (colonne[inizio] if colonne else inizio)
                _, fine = identificatore(primo)
                posizione = bisect_left(colonne, fine - base) if colonne else fine - base
                forma = frase[inizio:posizione]
                if storico:
                    forma = forma.lower()
            # Anche le parole conservate nelle tracce dei blocchi devono avere
            # la stessa classificazione del lessico nativo.
            riservata = None if storico else forma in _CHIAVI and forma not in _CONTESTUALI
            parola = _Parola(forma, numero, inizio + 1, decimale, riservata)
            if len(forma) == 1 and forma not in segni and not forma.isalnum():
                _errore(parola, f"non riconosco il carattere «{forma}».")
            yield parola
        if leggi is not None:
            base += len(originale) + 1
    yield _Parola("", len(righe), len(righe[-1]) + 1)


# Le precedenze crescono andando verso gli operatori che legano di più.
# Ogni voce indica il livello, il minimo a destra e il nome nel nodo.
_LOGICI = {"o": (1, 2, "o"), "e": (2, 3, "e")}
_OPERATORI = {
    "implica": (0, 0, "implica"), **_LOGICI,
    "==": (3, 4, "="), "!=": (3, 4, "!="), "<": (3, 4, "<"), ">": (3, 4, ">"),
    "<=": (3, 4, "<="), ">=": (3, 4, ">="),
    "+": (4, 5, "+"), "-": (4, 5, "-"), "*": (5, 6, "*"),
}
_OPERATORI_STORICI = {
    **_LOGICI,
    "sia": (3, 4, None), "è": (3, 4, None),
    "più": (4, 5, "+"), "meno": (4, 5, "-"), "per": (5, 6, "*"),
}
_DI = ("di", "del", "della", "dello")
_CONFRONTI = {
    "uguale": (("a", "al", "alla", "allo"), "="),
    "diverso": (("da", "dal", "dalla", "dallo"), "!="),
    "minore": (_DI, "<"), "maggiore": (_DI, ">"),
    "almeno": ((), ">="), "al": (("massimo",), "<="),
}
_ARTICOLI = {"il", "la", "lo", "l’", "l'"}
_COMUNI = {"funzione", "richiede", "garantisce", "restituisce", "dimostra",
           "risultato", "se", "altrimenti", "non", "e", "o"}
_RISERVATE = _COMUNI | {"pubblica", "Intero", "Logico", "sia", "esamina", "caso", "implica", "ripeti", "predicato", "costante"}
# Il primo avvio legge anche le parole di contesto come nomi liberi.
_CONTESTUALI = {"struttura", "variante", "usa", "vero", "falso", "diminuisce", "Sequenza",
                "di", "volte", "da", "applica", "calcola", "per", "ogni", "in", "scansione",
                "parole", "direzione", "inizio", "iniziale", "conserva", "mentre", "accetta",
                "passo", "valore", "stato"}
_CHIAVI = _RISERVATE | _CONTESTUALI
# I nomi contestuali restano identificatori, salvo le due costanti logiche.
_CODICI_ATOMO = {nome: i for i, nome in enumerate(sorted(_CHIAVI), 1)
                  if nome in _RISERVATE or nome in ("vero", "falso")}
_CODICI_ATOMO.update({"(": 48, "-": 49, ".": 52, "{": 53})
_RISERVATE_STORICHE = _COMUNI | _ARTICOLI | set(_OPERATORI_STORICI) | set(_CONFRONTI) | {
    "riceve", "un", "intero", "che", "allora",
    "a", "alla", "allo", "da", "dal", "dalla", "dallo", *_DI,
}
_PROFONDITÀ = 48
_NODI = 256
_PAROLE_INGRESSO = 256
# Ogni sito consuma almeno un nodo del corpo e restituisce al massimo un valore.
_PAROLE_SOSPESE = _PAROLE_INGRESSO + _NODI * 128
_FUNZIONI = 16


def _nodo(origine, op, *argomenti, valore=None):
    return Nodo(op, argomenti, valore, origine.riga, origine.colonna)


class _Lettore:
    composti = False
    visite_condivise = False

    def __init__(self, testo, scansiona, dati=None):
        self.scansiona = scansiona
        if dati is None and not testo.isascii():
            dati = testo.encode()
        prepara = getattr(scansiona, "__dict__", {}).get("unicode")
        if prepara and dati and not dati.isascii():
            # Le direttive escluse dal modulo storico sono già righe vuote.
            composto = prepara(dati)[0]
            if testo != composto and testo.encode() != dati:
                dati = testo.encode()
                composto = prepara(dati)[0]
            testo = composto
        elif not prepara and not testo.isascii():
            testo = normalize("NFC", testo)
        # La prima parola sceglie una sola grammatica per tutto il sorgente.
        self.storico = bool(re.match(r"\s*(?:;[^\n]*\n\s*)*[lL][aA]\b", testo))
        self.operatori = (_OPERATORI_STORICI if self.storico else
                          getattr(scansiona, "__dict__", {}).get("operatori", _OPERATORI))
        self.costruisci_nodi = getattr(scansiona, "__dict__", {}).get("nodi")
        servizi = getattr(scansiona, "__dict__", {})
        # Le tabelle dipendono dai dati del passo, mai dalla posizione assoluta.
        # La tabella dura una lettura: ogni modulo risente il proprio nucleo.
        atomi = None if self.storico else servizi.get("atomi")
        self.ruoli = None if self.storico else servizi.get("ruoli")
        self.delimitatori = None if self.storico else servizi.get("delimitatori")
        self.fasi = None if self.storico else servizi.get("fasi")
        self.confini = None if self.storico else servizi.get("confini")
        impliciti = servizi.get("impliciti")
        self.leggi_atomo = lru_cache(maxsize=128)(atomi) if atomi else None
        self.riduci = lru_cache(maxsize=7)(impliciti) if impliciti else None
        esegui = servizi.get("arena")
        self.arena = Arena(servizi["richieste"], esegui) if esegui and not self.storico else None
        self.indici = {}
        self.riservate = _RISERVATE_STORICHE if self.storico else _RISERVATE
        self.parole = _lessico(testo, self.storico, scansiona, dati)
        # Le parentesi dei parametri di tipo possono seguire un commento.
        # Decidi sui token effettivi senza ripetere la scansione del testo.
        self.con_generici = False
        self.in_formula = False
        self.viste = {}
        self.viste_usate = set()
        self.risorse = []
        self.corpi_locali = set()
        self.blocchi = None
        if not self.storico and ("[" in testo or "spazio" in testo or "Vista" in testo):
            parole = list(self.parole)
            if "Vista" in testo:
                from .firme_viste import separa
                parole, self.viste = separa(parole, self.delimitatori, self.confini, self.ruoli, self.fasi)

            # «spazio» è contestuale. Una funzione omonima conserva il
            # significato di una chiamata già ammessa nei programmi esistenti.
            omonima = any(p.testo == "funzione" and parole[i + 1].testo == "spazio"
                          for i, p in enumerate(parole[:-1]))
            if not omonima and "spazio" in testo:
                profondita = 0
                for i, p in enumerate(parole):
                    if p.testo == "{":
                        if not profondita:
                            apertura = p
                        profondita += 1
                    elif p.testo == "}":
                        profondita -= 1
                    elif (profondita > 0 and p.testo == "sia" and i + 4 < len(parole)
                          and parole[i + 2].testo == "=" and parole[i + 3].testo == "spazio"
                          and parole[i + 4].testo == "("):
                        self.corpi_locali.add(apertura)
            self.con_generici = not self.corpi_locali and any(p.testo == "[" for p in parole)
            self.parole = iter(parole)
        self.attuale = next(self.parole)
        self.nodi = 0
        self.parole_chiamate = 0
        self.parametri = set()
        self.costanti = {}
        self.predicati = {}
        self.riga_costante = None
        self.legami = {}
        self.dichiarati = {}
        self.riga_legame = None

    def _consuma(self, obbligo, parola=None):
        letta = self.attuale
        passo, errore = transizione(
            self.delimitatori, letta.testo, parola, obbligo,
            bool(self.riga_costante and letta.riga != self.riga_costante),
            bool(self.riga_legame and letta.riga != self.riga_legame))
        if errore == 1:
            _errore(letta, f"qui mi aspetto «{parola}».")
        if errore == 2:
            _errore(letta, "la dichiarazione «costante» deve occupare una sola riga.")
        if errore == 3:
            _errore(letta, "il legame «sia» deve occupare una sola riga.")
        if errore == 4:
            _errore(letta, "fine del sorgente inattesa.")
        if passo:
            self.attuale = next(self.parole)
        return bool(passo)

    def avanza(self):
        letta = self.attuale
        self._consuma(AVANZA)
        return letta

    def accetta(self, parola):
        return self._consuma(ACCETTA, parola)

    def esigi(self, parola):
        self._consuma(ESIGI, parola)

    def riservata(self, parola):
        if parola.riservata is not None:
            return parola.riservata
        return parola.testo in self.riservate

    def classifica_nome(self):
        # Ricalcola le appartenenze anche a parità di grafia. Un parametro
        # può nascondere un legame solo per la durata del suo ramo.
        nome = self.attuale.testo
        tipo = self.composti and (nome in self.tipi or nome in self.generici)
        generica = self.composti and nome in self.firme and bool(self.firme[nome].generico)
        return classifica(self.ruoli, nome, tipo, generica, nome in self.costanti,
                          nome in self.legami, nome in self.predicati, nome in self.parametri,
                          nome.isidentifier(), self.riservata(self.attuale))

    def nome(self):
        testo = self.attuale.testo
        _, errore = self.classifica_nome()
        if errore == 1:
            _errore(self.attuale, f"«{testo}» è già un predicato di questo modulo.")
        if errore == 2:
            _errore(self.attuale, f"«{testo}» è già una costante di questo modulo.")
        if errore == 3:
            _errore(self.attuale, "qui serve un nome libero.")
        return self.avanza().testo

    def conta_nodo(self, origine):
        self.nodi += 1
        if self.nodi > _NODI + self.parole_chiamate:
            _errore(origine, f"la funzione supera il limite di {_NODI} nodi.")

    def crea(self, origine, op, *argomenti, valore=None):
        if self.arena is None:
            return _nodo(origine, op, *argomenti, valore=valore)
        return self.arena.aggiungi(Nodo, origine, op, argomenti, valore)

    def nodo(self, origine, op, *argomenti, valore=None):
        self.conta_nodo(origine)
        return self.crea(origine, op, *argomenti, valore=valore)

    def concludi_arena(self):
        if self.arena is not None:
            self.arena.pubblica()

    def implicito(self, origine, forma, *figli, nome=None):
        return implicito(self.riduci, self.nodo, origine, forma, *figli, nome=nome)

    def operazione(self, origine, op, sinistra, destra=None):
        if self.costruisci_nodi is None or self.storico:
            if op == "implica":
                return self.nodo(origine, "o", self.nodo(origine, "non", sinistra), destra)
            if destra is None:
                return self.nodo(origine, op, sinistra)
            return self.nodo(origine, op, sinistra, destra)

        # Due usi dello stesso legame possono indicare lo stesso sottoalbero.
        # Sul canale viaggiano solo indici locali, mai indirizzi di memoria.
        if self.arena is not None:
            a = sinistra._indice
            b = destra._indice if destra is not None else 0
        else:
            a = self.indici.setdefault(id(sinistra), len(self.indici) + 1)
            b = self.indici.setdefault(id(destra), len(self.indici) + 1) if destra is not None else 0
        testo = origine.testo
        secondo = ord(testo[1]) if len(testo) > 1 else 0
        parole = self.costruisci_nodi(ord(testo[0]), secondo, a, b)

        # Il riscontro del primo avvio precede ogni accesso ai figli.
        attesi = ((110, a, 0, 111, -1, b) if op == "implica"
                  else (CODICI[op], a, b, 0, 0, 0))
        if parole != attesi:
            raise ValueError(f"I nodi di «{testo}» non coincidono con quelli del primo avvio.")
        figli = {a: sinistra, b: destra}
        for codice, primo, secondo in (parole[:3], parole[3:]):
            if not codice:
                break
            argomenti = (figli[primo], figli[secondo]) if secondo else (figli[primo],)
            figli[-1] = self.nodo(origine, NOMI[codice], *argomenti)
        return figli[-1]

    def confronto(self):
        if self.attuale.testo not in _CONFRONTI:
            _errore(self.attuale, "attendo un confronto, per esempio «uguale a».")
        seguito, op = _CONFRONTI[self.avanza().testo]
        if seguito and self.attuale.testo not in seguito:
            _errore(self.attuale, f"qui mi aspetto «{seguito[0]}».")
        if seguito:
            self.avanza()
        return op

    def espressione(self, minimo=0, livello=1):
        if livello > _PROFONDITÀ:
            _errore(self.attuale, "espressione troppo annidata.")
        sinistra = self.atomo(livello)
        if self.composti:
            sinistra = self.proiezioni(sinistra, livello)
        while True:
            testo = self.attuale.testo
            precedenza, minimo_destro, op = self.operatori[testo] if testo in self.operatori else (-1, 0, None)
            oltre = bool(self.riga_legame and self.attuale.riga != self.riga_legame)
            azione, _ = decidi(self.fasi, 0, precedenza, minimo, oltre)
            if not azione:
                break
            origine = self.avanza()
            if op is None:
                op = self.confronto()
            elif self.storico and op in ("e", "o"):
                self.accetta("che")
            if self.blocchi and op in ("e", "o", "implica"):
                destra = self.blocchi.corto_circuito(self, origine, sinistra, op, minimo_destro, livello)
            else:
                destra = self.espressione(minimo_destro, livello + 1)
            sinistra = self.operazione(origine, op, sinistra, destra)
        return sinistra

    def inizio_atomo(self):
        parola = self.attuale
        testo = parola.testo
        if self.storico:
            if testo in _ARTICOLI:
                self.avanza()
                parola = self.attuale
                testo = parola.testo
                if testo != "risultato" and (not testo.isidentifier() or self.riservata(parola)):
                    _errore(parola, "qui serve un'espressione.")
            elif testo == "meno":
                testo = "-"
            if testo in ("ripeti", "esamina", "vero", "falso"):
                return self.avanza(), Azione.NOME, 0
        ruolo = Ruolo.LIBERO
        seguito = 0
        if parola.decimale is not None or testo.isdecimal():
            codice = 50
        elif testo == "-":
            codice = 49
            self.avanza()
            if self.attuale.decimale is not None or self.attuale.testo.isdecimal():
                seguito = 2
        elif testo == "risultato" or testo.isidentifier() and not self.riservata(parola):
            codice = _CODICI_ATOMO.get(testo, 51)
            ruolo, _ = self.classifica_nome()
            # Il lettore dei tipi deve ancora leggere il nome con i suoi parametri.
            if ruolo not in (Ruolo.TIPO, Ruolo.GENERICA):
                self.avanza()
                if (not self.storico and self.attuale.testo == "("
                        and (not self.riga_legame or self.attuale.riga == self.riga_legame)):
                    seguito = 1
        else:
            codice = _CODICI_ATOMO.get(testo, 0)
        azione, minimo = scegli(self.leggi_atomo, testo, codice, ruolo, seguito)
        return parola, azione, minimo

    def atomo(self, livello):
        origine, azione, minimo = self.inizio_atomo()
        if azione == Azione.ERRORE:
            _errore(origine, "qui serve un'espressione.")
        if azione in (Azione.TIPO, Azione.ISTANZA):
            return self.atomo_composto(origine, azione, livello)
        if azione == Azione.GRUPPO:
            self.avanza()
            interno = self.espressione(livello=livello + 1)
            self.esigi(")")
            return interno
        if azione == Azione.RIPETI:
            self.avanza()
            return self.ripetizione(livello)
        if azione == Azione.ESAMINA:
            if self.blocchi is not None:
                _errore(origine, "nei blocchi con prestiti distingui i percorsi con «se».")
            self.avanza()
            return self.esame(livello, origine)
        if azione == Azione.SE:
            self.avanza()
            condizione = self.espressione(livello=livello + 1)
            if self.blocchi is not None:
                return self.blocchi.scelta(self, origine, condizione, minimo, livello)
            if self.storico:
                self.esigi("allora")
                vero = self.espressione(livello=livello + 1)
            else:
                vero = self.blocco(livello + 1)
            self.esigi("altrimenti")
            if self.storico:
                falso = self.espressione(livello=livello + 1)
            elif self.attuale.testo == "se":
                falso = self.espressione(minimo, livello + 1)
            else:
                falso = self.blocco(livello + 1)
            return self.nodo(origine, "se", condizione, vero, falso)
        if azione == Azione.NON:
            self.avanza()
            return self.operazione(origine, "non", self.espressione(minimo, livello + 1))
        if azione in (Azione.NUMERO, Azione.NEGATIVO):
            return self.numero(origine, azione == Azione.NEGATIVO)
        if azione == Azione.NEGA:
            return self.operazione(origine, "neg", self.espressione(minimo, livello + 1))

        parola = origine
        if azione == Azione.CHIAMATA and parola.testo in self.viste:
            if self.blocchi is None:
                _errore(parola, "una chiamata con prestiti richiede uno spazio locale nel corpo.")
            from .viste import chiama
            return chiama(self, parola, livello)
        if self.blocchi is not None and parola.testo in self.blocchi.nomi:
            return self.blocchi.leggi(self, parola)
        if self.blocchi is not None and self.blocchi.prefisso and azione == Azione.NOME:
            _errore(parola, f"«{parola.testo}» non è un parametro o un legame della funzione privata.")
        if azione in (Azione.CHIAMATA, Azione.PREDICATO, Azione.CHIAMA_COSTANTE, Azione.CHIAMA_LEGAME):
            self.esigi("(")
            if azione == Azione.CHIAMA_COSTANTE:
                _errore(parola, "una costante non è una funzione.")
            if azione == Azione.CHIAMA_LEGAME:
                _errore(parola, "un legame locale non è una funzione.")
            argomenti = []
            while True:
                # Una parola del canale copre la radice del dato. Gli operatori
                # e le sottoespressioni restano a carico della funzione.
                if azione == Azione.CHIAMATA and self.parole_chiamate < _PAROLE_INGRESSO:
                    self.parole_chiamate += 1
                argomenti.append(self.espressione(livello=livello + 1))
                if not self.accetta(","):
                    break
            self.esigi(")")
            if azione == Azione.PREDICATO:
                return self.espandi_predicato(parola, argomenti)
            return self.nodo(parola, "chiamata", *argomenti, valore=parola.testo)
        if azione == Azione.COSTANTE:
            return self.nodo(parola, "numero", valore=self.costanti[parola.testo])
        if azione == Azione.LEGAME:
            valore, ripetibile, usato = self.legami[parola.testo]
            if usato and not (ripetibile or self.visite_condivise):
                _errore(parola, "ripetere questo nome duplicherebbe una chiamata.")
            if usato:
                self.nodi += _dimensione(valore)[0]
                if self.nodi > _NODI + self.parole_chiamate:
                    _errore(parola, f"la funzione supera il limite di {_NODI} nodi.")
            self.legami[parola.testo] = valore, ripetibile, True
            return valore
        if azione in (Azione.VERO, Azione.FALSO):
            return self.implicito(parola, Forma.VERO if azione == Azione.VERO else Forma.FALSO)
        if azione == Azione.MANCA_ARGOMENTO:
            _errore(parola, "un predicato richiede uno o due argomenti fra parentesi.")
        return self.nodo(parola, "nome", valore=parola.testo)

    def numero(self, origine, negativo):
        parola = self.avanza()
        cifre = parola.testo
        segno = "-" if negativo else "+" if origine.testo == "+" else ""
        try:
            if parola.decimale is not None:
                meno, valore = parola.decimale
                if negativo and not meno and valore is None:
                    # «meno» e il segno separato ammettono anche il minimo.
                    valore = self.scansiona("-" + cifre)
                elif valore is None:
                    raise OverflowError
                elif negativo and not meno:
                    valore = -valore
                # In x-1 il segno appartiene alla sottrazione.
                elif meno and not negativo:
                    if valore == -(1 << 63):
                        raise OverflowError
                    valore = -valore
            elif self.scansiona is not None:
                valore = self.scansiona(segno + cifre)
            else:
                # Primo avvio e piattaforme prive del nucleo arm64.
                if not cifre.isascii():
                    cifre = "".join(str(int(c)) for c in cifre)
                cifre = cifre.lstrip("0") or "0"
                if len(cifre) > 19:
                    raise OverflowError
                valore = int(segno + cifre)
                if not -(1 << 63) <= valore < 1 << 63:
                    raise OverflowError
        except OverflowError:
            _errore(origine, "questo numero supera l'intervallo degli interi a 64 bit.")
        return self.nodo(origine, "numero", valore=valore)

    def ripetizione(self, livello):
        """Composizione finita. Ogni passo conserva il proprio obbligo di chiamata."""
        contatore = self.attuale
        if contatore.testo in self.costanti:
            quanti = self.costanti[self.avanza().testo]
        elif contatore.decimale is not None or contatore.testo.isdecimal():
            quanti = self.numero(contatore, False).valore
        else:
            _errore(contatore, "dopo «ripeti» serve un numero o una costante di modulo.")
        if not 1 <= quanti < _PROFONDITÀ:
            _errore(contatore, f"servono da 1 a {_PROFONDITÀ - 1} ripetizioni.")
        self.esigi("volte")
        self.esigi("da")
        stato = self.espressione(livello=livello + 1)
        self.esigi("applica")
        origine = self.attuale
        nome = self.nome()
        for _ in range(quanti):
            stato = self.implicito(origine, Forma.PASSO, stato, nome=nome)
        return stato

    def esame(self, livello, origine):
        soggetto = self.espressione(livello=livello + 1)
        costo, ripetibile = _dimensione(soggetto)
        self.esigi("{")
        if self.composti:
            variante = self.casi(soggetto, livello, origine)
            if variante is not None:
                return variante
        casi = []
        valori = set()
        while not casi or self.attuale.testo == "caso":
            origine = self.attuale
            self.esigi("caso")
            if casi:
                if not ripetibile:
                    _errore(soggetto, "più casi duplicherebbero una chiamata nel soggetto.")
                self.nodi += costo
            inizio = self.attuale
            if inizio.testo in self.costanti:
                self.avanza()
                numero = self.nodo(inizio, "numero", valore=self.costanti[inizio.testo])
            else:
                negativo = self.accetta("-")
                if self.attuale.decimale is None and not self.attuale.testo.isdecimal():
                    _errore(self.attuale, "dopo «caso» serve una costante intera.")
                numero = self.numero(inizio, negativo)
            if numero.valore in valori:
                _errore(numero, f"il caso {numero.valore} è già presente.")
            valori.add(numero.valore)
            # Prenota il confronto nel punto originale della diagnosi. La
            # riduzione completa attende il ramo e l'alternativa.
            self.conta_nodo(origine)
            casi.append((origine, numero, self.blocco(livello + 1)))
        self.esigi("altrimenti")
        valore = self.blocco(livello + 1)
        self.esigi("}")
        for origine, numero, ramo in reversed(casi):
            self.conta_nodo(origine)
            valore = implicito(self.riduci, self.crea, origine, Forma.CASO, soggetto, numero, ramo, valore)
        return valore

    def costanti_di_modulo(self):
        while self.attuale.testo == "costante":
            self.riga_costante = self.avanza().riga
            origine = self.attuale
            nome = self.nome()
            if nome in ("vero", "falso", "usa"):
                _errore(origine, f"«{nome}» non è un nome libero per una costante.")
            self.esigi(":")
            self.esigi("Intero")
            self.esigi("=")
            inizio = self.attuale
            negativo = self.accetta("-")
            if not negativo:
                self.accetta("+")
            if self.attuale.decimale is None and not self.attuale.testo.isdecimal():
                _errore(self.attuale, "qui serve un solo numero intero con segno facoltativo.")
            self.costanti[nome] = self.numero(inizio, negativo).valore
            self.dichiarati[nome] = origine
            if self.attuale.riga == self.riga_costante:
                _errore(self.attuale, "dopo una costante vai a capo.")
            self.riga_costante = None

    def predicati_di_modulo(self):
        """Le definizioni sono chiuse, logiche e prive di effetti."""
        while self.attuale.testo == "predicato":
            self.nodi = 0
            self.avanza()
            origine = self.attuale
            nome = self.nome()
            if nome in ("vero", "falso"):
                _errore(origine, "il predicato deve avere un nome distinto dai valori logici.")
            self.esigi("(")
            parametri = [self.nome()]
            self.esigi(":")
            self.esigi("Intero")
            if self.accetta(","):
                secondo = self.attuale
                altro = self.nome()
                if altro in parametri:
                    _errore(secondo, "i parametri del predicato devono essere distinti.")
                parametri.append(altro)
                self.esigi(":")
                self.esigi("Intero")
            self.esigi(")")
            if nome in parametri:
                _errore(origine, "il predicato e i suoi parametri devono avere nomi distinti.")
            self.parametri = set(parametri)
            espressione = self.blocco()
            if _tipo(espressione, dict.fromkeys(parametri, "intero")) != "logico":
                _errore(espressione, "un predicato deve esprimere una condizione.")
            # Anche un parametro trascurato farebbe scomparire il controllo
            # di un nome sconosciuto o di un tipo errato al punto d’uso.
            usati = set()
            attesa = [espressione]
            while attesa:
                nodo = attesa.pop()
                if nodo.op == "nome":
                    usati.add(nodo.valore)
                attesa.extend(nodo.argomenti)
            for parametro in parametri:
                if parametro not in usati:
                    _errore(origine, f"nel predicato resta inutilizzato «{parametro}».")
            # Una nuova espansione copia il corpo e sostituisce i parametri.
            # Fra dichiarazioni possiamo quindi chiudere un lotto già pieno a metà.
            if self.arena is not None and self.arena.oltre_meta():
                self.arena = self.arena.prosegui()
            self.predicati[nome] = parametri, espressione
            self.dichiarati[nome] = origine

    def espandi_predicato(self, parola, argomenti):
        parametri, corpo = self.predicati[parola.testo]
        if len(parametri) != len(argomenti):
            _errore(parola, f"il predicato «{parola.testo}» attende {len(parametri)} valori.")
        # Un predicato abbrevia una formula. Solo i dati semplici possono
        # essere sostituiti più volte senza duplicare chiamate o calcoli.
        for dato in argomenti:
            if dato.op not in ("nome", "numero"):
                _errore(dato, "a un predicato passa un nome o una costante intera.")
        valori = dict(zip(parametri, argomenti))

        def istanzia(nodo):
            if nodo.op == "nome":
                return valori[nodo.valore]
            figli = tuple(istanzia(figlio) for figlio in nodo.argomenti)
            return self.nodo(parola, nodo.op, *figli, valore=nodo.valore)

        return istanzia(corpo)

    def scansione(self):
        self.parametri = {"lunghezza", "primo", "direzione", "indice", "prefisso", "byte",
                          "risultato", "stato", "successivo", "base", "fermato"}
        if self.parametri.intersection(self.costanti):
            _errore(self.attuale, "una costante nasconde un nome della scansione.")
        self.nodi = 0
        self.esigi("scansione")
        self.esigi("{")
        parole = []
        if self.accetta("parole"):
            self.esigi("{")
            while True:
                nome = self.attuale.testo
                if not nome.isascii() or not nome.isalpha() or nome in parole:
                    _errore(self.attuale, "serve una parola distinta di sole lettere ASCII.")
                if len(nome) > 254:
                    _errore(self.attuale, "una parola supera 254 lettere.")
                if len(parole) == 63:
                    _errore(self.attuale, "la scansione ammette al massimo 63 parole.")
                parole.append(self.avanza().testo)
                if not self.accetta(","):
                    break
            self.esigi("}")
        coordinate = []
        if self.accetta("coordinate"):
            self.esigi("{")
            for nome in ("riga", "colonna"):
                self.esigi(nome)
                self.parametri.add(nome)
                self.nodi = 0
                coordinate.append(self.blocco())
                self.parametri.remove(nome)
            self.esigi("}")
        campi = []
        accetta = None
        for nome in ("direzione", "inizio", "iniziale", "conserva", "diminuisce",
                     "mentre", "passo", "valore", "stato", "garantisce"):
            self.esigi(nome)
            # Ogni campo della scansione è un'espressione indipendente.
            self.nodi = 0
            campi.append(self.blocco())
            if nome == "mentre" and self.accetta("accetta"):
                accetta = self.blocco()
            if nome == "passo":
                transizione = self.clausole("dimostra")
        self.esigi("}")
        ciclo = Ciclo(*campi, transizione=transizione, accetta=accetta, parole=tuple(parole),
                      coordinate=tuple(coordinate))
        if coordinate and accetta is None:
            _errore(self.attuale, "le coordinate richiedono una scansione con accetta.")
        if parole and (accetta is None or len(ciclo.stati()) > 255):
            _errore(self.attuale, "le parole richiedono accetta e al massimo 254 prefissi distinti non vuoti.")
        return ciclo

    def dichiarazioni(self):
        if self.storico:
            yield True, self.attuale, self.programma_storico()
            return
        # Le firme parametrizzate richiedono una prima lettura di tutti i tipi.
        if self.attuale.testo in ("struttura", "variante") or self.con_generici:
            from .composti import specializza
            yield from specializza(self, [self.attuale, *self.parole])
            return
        while self.attuale.testo:
            if self.attuale.testo == "predicato":
                _errore(self.attuale, "dichiara i predicati dopo le costanti e prima delle funzioni.")
            if self.attuale.testo == "costante":
                _errore(self.attuale, "dichiara le costanti prima delle funzioni.")
            self.nodi = 0
            pubblica = self.accetta("pubblica")
            origine = self.attuale
            yield pubblica, origine, self.funzione(pubblica)

    def funzione(self, pubblica):
        self.esigi("funzione")
        nome = self.nome()
        self.parole_chiamate = 0
        self.esigi("(")
        domini = []
        primo, sequenza = self.parametro((), domini)
        parametri = [primo]
        while self.accetta(","):
            if sequenza and len(parametri) == 2:
                _errore(self.attuale, "la funzione può ricevere al massimo due sequenze.")
            if len(parametri) == _PAROLE_INGRESSO:
                _errore(self.attuale, f"la firma supera le {_PAROLE_INGRESSO} parole del canale di ingresso.")
            origine = self.attuale
            dato, altra = self.parametro(parametri, domini)
            if altra != sequenza:
                _errore(origine, "i parametri devono essere tutti interi o tutti sequenze.")
            if dato in parametri:
                _errore(origine, f"il parametro «{dato}» è già dichiarato.")
            parametri.append(dato)
        self.esigi(")")
        self.esigi("restituisce")
        tipo = self.attuale
        if sequenza:
            if not pubblica:
                _errore(tipo, "solo la funzione pubblica può ricevere sequenze.")
            self.esigi("Sequenza")
            self.esigi("di")
            self.esigi("Intero")
            return self.mappa(nome, tuple(parametri))
        codominio = None
        if self.accetta("Logico"):
            if pubblica:
                _errore(tipo, "solo una funzione privata può restituire Logico.")
        else:
            self.esigi("Intero")
            codominio = self.intervallo("risultato", parametri)
        self.parametri = set(parametri)

        def riunisci(requisiti):
            # Il dominio del tipo precede anche i calcoli nei requisiti.
            requisiti = domini + requisiti
            if not requisiti:
                return self.implicito(tipo, Forma.DOMINIO)
            vincolo = requisiti[0]
            for altro in requisiti[1:]:
                vincolo = self.implicito(altro, Forma.CONGIUNZIONE, vincolo, altro)
            return vincolo

        richiede, misura, garanzie, passi = contratto(self, riunisci, codominio)
        if self.attuale in self.corpi_locali:
            from .blocchi import corpo_locale
            corpo, memoria = corpo_locale(self, richiede)
        else:
            corpo, memoria = self.blocco(), None
        return Programma(nome, tuple(parametri), richiede, tuple(garanzie), corpo, tuple(passi),
                         ritorno=tipo.testo, misura=misura, memoria=memoria)

    def estremo(self, precedenti):
        origine = self.attuale
        if origine.testo in precedenti:
            self.avanza()
            return self.nodo(origine, "nome", valore=origine.testo)
        if origine.testo in self.costanti:
            self.avanza()
            return self.nodo(origine, "numero", valore=self.costanti[origine.testo])
        negativo = self.accetta("-")
        if not negativo:
            self.accetta("+")
        if self.attuale.decimale is None and not self.attuale.testo.isdecimal():
            _errore(self.attuale, "come estremo serve un intero, una costante o un parametro precedente.")
        return self.numero(origine, negativo)

    def intervallo(self, nome, precedenti):
        """Elimina il raffinamento nella stessa logica dei contratti scalari."""
        origine = self.attuale
        if not self.accetta("da"):
            return None
        minimo = self.estremo(precedenti)
        self.esigi("a")
        massimo = self.estremo(precedenti)
        if minimo.op == massimo.op == "numero" and minimo.valore > massimo.valore:
            _errore(origine, f"intervallo vuoto per «{nome}»: {minimo.valore} supera {massimo.valore}.")
        dato = self.nodo(origine, "nome", valore=nome)
        basso = self.nodo(origine, ">=", dato, minimo)
        alto = self.nodo(origine, "<=", dato, massimo)
        return self.implicito(origine, Forma.CONGIUNZIONE, basso, alto)

    def parametro(self, precedenti, domini):
        nome = self.nome()
        self.esigi(":")
        sequenza = self.accetta("Sequenza")
        if sequenza:
            self.esigi("di")
        self.esigi("Intero")
        if not sequenza:
            dominio = self.intervallo(nome, precedenti)
            if dominio is not None:
                domini.append(dominio)
        return nome, sequenza

    def mappa(self, nome, parametri):
        self.esigi("{")
        self.esigi("per")
        self.esigi("ogni")
        self.esigi("(")
        elementi = []
        for indice in range(len(parametri)):
            if indice:
                self.esigi(",")
            origine = self.attuale
            elemento = self.nome()
            if elemento in parametri or elemento in elementi:
                _errore(origine, f"il nome «{elemento}» è già in uso.")
            elementi.append(elemento)
            self.dichiarati[elemento] = origine
        self.esigi(")")
        self.esigi("in")
        def elenco(nomi):
            self.esigi("(")
            for indice, parola in enumerate(nomi):
                if indice:
                    self.esigi(",")
                self.esigi(parola)
            self.esigi(")")

        elenco(parametri)
        self.esigi("calcola")
        calcolo = self.attuale
        self.nome()
        elenco(elementi)
        self.esigi("}")
        return _Mappa(nome, parametri, calcolo)

    def clausole(self, parola):
        condizioni = []
        while self.accetta(parola):
            condizioni.append(self.blocco())
        return tuple(condizioni)

    def blocco(self, livello=1, *, vista=None):
        self.esigi("{")
        locali = []
        esterne, self.risorse = self.risorse, []
        while self.attuale.testo == "sia" or self.blocchi and self.attuale.testo == "scrivi":
            if self.in_formula:
                _errore(self.attuale, "il contratto di una vista deve essere puro, senza scritture o prestiti locali.")
            if self.attuale.testo == "scrivi":
                self.blocchi.scrivi(self, livello)
                continue
            origine = self.avanza()
            self.riga_legame = origine.riga
            parola = self.attuale
            nome = self.nome()
            if (nome in self.parametri or nome in self.legami or self.blocchi and nome in self.blocchi.nomi
                    or self.composti and (nome in self.tipi or nome in self.generici or nome in self.firme)):
                _errore(parola, f"il nome «{nome}» è già in uso.")
            self.esigi("=")
            destinazione = self.viste.get(self.attuale.testo)
            vista_chiamata = destinazione and destinazione.ritorno.startswith("Vista")
            if self.blocchi and (vista_chiamata or self.attuale.testo in ("spazio", "osserva", "modifica", "sposta")):
                self.conta_nodo(parola)
                if vista_chiamata:
                    from .viste import chiama
                    chiama(self, self.avanza(), livello, parola)
                else:
                    self.blocchi.dichiara(self, parola)
                if self.attuale.riga == origine.riga:
                    _errore(self.attuale, "dopo il legame vai a capo.")
                self.riga_legame = None
                self.dichiarati[nome] = parola
                self.risorse.append(nome)
                continue
            espressione = self.espressione(livello=livello)
            if self.attuale.riga == origine.riga:
                _errore(self.attuale, "dopo un legame «sia» vai a capo.")
            self.riga_legame = None
            _, ripetibile = _dimensione(espressione)
            self.legami[nome] = espressione, ripetibile, False
            self.dichiarati[nome] = parola
            locali.append(parola)
        if vista:
            from .viste import restituisci
            # La garanzia può ancora leggere il risultato e quindi le sue origini.
            valore = restituisci(self, vista, livello), self.risorse
        else:
            valore = self.espressione(livello=livello)
        if self.risorse and not vista:
            self.blocchi.termina(self.attuale, self.risorse)
        self.risorse = esterne
        self.esigi("}")
        for parola in locali:
            if not self.legami.pop(parola.testo)[2]:
                _errore(parola, f"il legame «{parola.testo}» resta inutilizzato.")
        return valore

    def programma_storico(self):
        self.esigi("la")
        self.esigi("funzione")
        nome = self.nome()
        self.esigi("riceve")
        self.esigi("un")
        self.esigi("intero")
        parametro = self.nome()
        self.esigi(".")
        self.esigi("richiede")
        self.esigi("che")
        richiede = self.espressione()
        self.esigi(".")
        garanzie = []
        while not garanzie or self.attuale.testo in ("garantisce", "se"):
            origine = self.attuale
            ipotesi = None
            if self.accetta("se"):
                ipotesi = self.espressione()
                self.esigi(",")
            self.esigi("garantisce")
            self.esigi("che")
            tesi = self.espressione()
            if ipotesi is not None:
                # Una garanzia locale equivale all'implicazione ipotesi ⇒ tesi.
                tesi = self.implicito(origine, Forma.GARANZIA, ipotesi, tesi)
            garanzie.append(tesi)
            self.esigi(".")
        self.esigi("restituisce")
        corpo = self.espressione()
        self.esigi(".")
        passi = []
        while self.accetta("dimostra"):
            self.esigi("che")
            passi.append(self.espressione())
            self.esigi(".")
        if self.attuale.testo:
            _errore(self.attuale, "dopo il calcolo puoi aggiungere un passo «Dimostra che».")
        return Programma(nome, (parametro,), richiede, tuple(garanzie), corpo, tuple(passi))


def _dimensione(nodo, livello=1, limite=_NODI + _PAROLE_INGRESSO):
    """Conta ogni occorrenza espansa, anche quando due rami condividono un nodo."""
    if livello > _PROFONDITÀ:
        _errore(nodo, "espressione troppo annidata.")
    numero = 1
    ripetibile = nodo.op not in ("chiamata", "istanza")
    for figlio in nodo.argomenti:
        costo, puro = _dimensione(figlio, livello + 1, limite)
        numero += costo
        if numero > limite:
            _errore(nodo, f"l’espressione supera il limite di {limite} nodi.")
        ripetibile = ripetibile and puro
    return numero, ripetibile


def _tipo(nodo, nomi, livello=1, chiamate=None, firme=None):
    if livello > _PROFONDITÀ:
        _errore(nodo, "espressione troppo annidata.")
    if nodo.op == "nome":
        if nodo.valore not in nomi:
            if nodo.valore == "risultato":
                _errore(nodo, "«risultato» si può usare solo in «garantisce» e «dimostra».")
            _errore(nodo, f"non conosco il nome «{nodo.valore}».")
        return nomi[nodo.valore]
    if nodo.op == "numero":
        return "intero"

    if nodo.op == "chiamata" and chiamate is None:
        _errore(nodo, "le chiamate sono ammesse solo nel corpo della funzione.")
    tipi = tuple(_tipo(figlio, nomi, livello + 1, chiamate, firme) for figlio in nodo.argomenti)
    if nodo.op == "chiamata":
        chiamate.append(nodo)
        logici = firme[nodo.valore].parametri_logici if nodo.valore in firme else ()
        for indice, (argomento, tipo) in enumerate(zip(nodo.argomenti, tipi)):
            if indice in logici:
                if tipo != "logico":
                    _errore(argomento, "qui serve un argomento logico.")
            elif tipo != "intero":
                _errore(argomento, "ogni argomento deve essere un intero.")
        if nodo.valore not in firme:
            _errore(nodo, f"non conosco la funzione «{nodo.valore}».")
        return firme[nodo.valore].ritorno.lower()
    if nodo.op == "se":
        if tipi[0] != "logico":
            _errore(nodo.argomenti[0], "dopo «se» serve una condizione.")
        if tipi[1] != tipi[2]:
            _errore(nodo, "i due rami di «se» devono avere lo stesso tipo.")
        return tipi[1]
    if nodo.op in ("=", "!=") and tipi == ("logico", "logico"):
        return "logico"
    atteso = "logico" if nodo.op in ("e", "o", "non") else "intero"
    for figlio, tipo in zip(nodo.argomenti, tipi):
        if tipo != atteso:
            _errore(figlio, "qui serve una condizione." if atteso == "logico"
                    else "qui serve un intero.")
    return "intero" if nodo.op in ("+", "-", "*", "neg") else "logico"


def _code(nodo):
    """Solo il valore finale di un ramo può trasferire il controllo senza ritorno."""
    if nodo.op == "se":
        for ramo in nodo.argomenti[1:]:
            yield from _code(ramo)
    elif nodo.op == "chiamata":
        yield nodo


def _sospendi(programma, chiamate, gruppo=()):
    """Isola le chiamate sempre eseguite nel ramo non terminale."""
    corpo = programma.corpo
    if corpo.op != "se":
        _errore(corpo, "per le chiamate sospese serve un ramo terminale di «se».")
    guardia, base, passo = corpo.argomenti
    if not _dimensione(guardia)[1]:
        _errore(guardia, "la guardia non può contenere richiami.")
    if not _dimensione(base)[1]:
        if not _dimensione(passo)[1]:
            _errore(corpo, "serve un ramo terminale senza richiami.")
        guardia = replace(guardia, op="non", argomenti=(guardia,), valore=None)
        base, passo = passo, base
    dati = []
    destinazioni = []

    def estrai(nodo):
        if nodo.op == "chiamata":
            if nodo.valore not in (gruppo or (programma.nome,)):
                _errore(nodo, "serve un richiamo sul parametro della funzione.")
            if not gruppo:
                _controlla_argomenti(nodo, programma)
            for argomento in nodo.argomenti:
                if not _dimensione(argomento)[1]:
                    _errore(argomento, "è consentita solo una chiamata per richiamo, senza annidamento.")
            destinazioni.append(nodo.valore)
            dati.append(nodo.argomenti)
            return replace(nodo, op="nome", argomenti=(), valore=f"figlio{len(dati)}$")
        if nodo.op == "se" and not _dimensione(nodo)[1]:
            _errore(nodo, "il richiamo sospeso deve essere eseguito per l'intero passo.")
        return replace(nodo, argomenti=tuple(estrai(a) for a in nodo.argomenti))

    ripresa = estrai(passo)
    if not dati or len(dati) != len(chiamate):
        _errore(passo, "ogni richiamo deve appartenere al passo ricorsivo.")
    # Parametri, fase e risultati precedenti. L’ultimo arriva nel registro di ritorno.
    parole = len(programma.parametri) + len(dati)
    cornice = 16 * max(2, (parole + 1) // 2)
    piano = Sospese(guardia, base, ripresa, (), cornice, tuple(destinazioni), argomenti=tuple(dati))
    # La discesa classica usa una sottrazione immediata e nessun deposito temporaneo.
    return piano if gruppo else _compatta(programma, piano)


def _compatta(programma, piano):
    parametro = programma.parametri[0]
    if (len(programma.parametri) > 2 or programma.misura.op != "nome"
            or programma.misura.valore != parametro):
        return piano
    decrementi = []
    for primo, *_ in piano.argomenti:
        if (primo.op != "-" or primo.argomenti[0].op != "nome"
                or primo.argomenti[0].valore != parametro or primo.argomenti[1].op != "numero"
                or primo.argomenti[1].valore <= 0):
            return piano
        decrementi.append(primo.argomenti[1].valore)
    secondi = tuple(dati[1] for dati in piano.argomenti if len(dati) == 2)
    return replace(piano, decrementi=tuple(decrementi), secondi=secondi, argomenti=())


def _ricorsione(programma, chiamate, autonoma):
    """Lascia intatto il corpo sorgente per provarlo prima del corpo in coda."""
    ricorsive = [nodo for nodo in chiamate if nodo.valore == programma.nome]
    if not ricorsive:
        _errore(programma.misura, "«diminuisce» richiede una chiamata ricorsiva.")
    code = {id(nodo) for nodo in _code(programma.corpo)}
    if len(programma.parametri) <= 2 and all(id(nodo) in code for nodo in ricorsive):
        return programma
    chiamata = ricorsive[0]
    if len(chiamate) != len(ricorsive):
        _errore(chiamata, "fuori coda è ammessa solo una chiamata, quella ricorsiva.")

    def rami(nodo):
        if nodo.op == "se":
            for ramo in nodo.argomenti[1:]:
                yield from rami(ramo)
        else:
            yield nodo

    passo = next((ramo for ramo in rami(programma.corpo)
                  if ramo.op in ("+", "-", "*") and chiamata in ramo.argomenti), None)
    if (len(programma.parametri) > 2 or len(chiamate) != 1 or passo is None
            or passo.op == "-" and passo.argomenti[0] is not chiamata):
        if not autonoma:
            _errore(chiamata, "le chiamate sospese richiedono una sola funzione pubblica autonoma.")
        return replace(programma, sospese=_sospendi(programma, chiamate))
    prodotto = passo.op == "*"
    accumulato = replace(passo, op="nome", argomenti=(), valore="accumulato$")

    def trasforma(nodo):
        if nodo is passo:
            sinistro, destro = passo.argomenti
            termine = destro if sinistro is chiamata else sinistro
            nuovo = replace(passo, argomenti=(accumulato, termine))
            return replace(chiamata, argomenti=(*chiamata.argomenti, nuovo))
        if nodo.op == "se":
            prova, vero, falso = nodo.argomenti
            return replace(nodo, argomenti=(prova, trasforma(vero), trasforma(falso)))
        return replace(nodo, op="*" if prodotto else "+", argomenti=(accumulato, nodo), valore=None)

    piano = Accumulazione((*programma.parametri, accumulato.valore), trasforma(programma.corpo),
                          1 if prodotto else 0)
    return replace(programma, accumulazione=piano)


def _controlla(programma, firme):
    nomi = dict.fromkeys(programma.parametri, "intero")
    esiti = dict(nomi)
    esiti.update((nome, tipo.lower()) for nome, tipo in programma.risultati())
    if _tipo(programma.richiede, nomi) != "logico":
        _errore(programma.richiede, "«richiede» deve esprimere una condizione.")
    if programma.misura is not None:
        if _tipo(programma.misura, nomi) != "intero":
            _errore(programma.misura, "«diminuisce» deve esprimere una misura intera.")
        if not programma.proiezioni and (programma.ritorno != "Intero" or programma.aggregati):
            _errore(programma.misura, "la ricorsione scalare richiede parametri e risultato Intero.")
    for passo in programma.passi:
        if _tipo(passo, esiti) != "logico":
            _errore(passo, "«dimostra» deve esprimere una condizione.")
    for garanzia in programma.garantisce:
        if _tipo(garanzia, esiti) != "logico":
            _errore(garanzia, "«garantisce» deve esprimere una condizione.")
    if programma.tipi_uscita and any(f.parametri_logici for f in firme.values()):
        # La specializzazione ha già verificato i tipi e codificato i dati
        # logici in parole intere. La sessione conserva la firma sorgente.
        firme = {nome: replace(f, parametri_logici=()) if f.parametri_logici else f
                 for nome, f in firme.items()}
    chiamate = []
    if programma.memoria:
        for scelte, formula, tipo, _ in programma.memoria.vincoli:
            for guardia, _ in scelte:
                if _tipo(guardia, nomi) != "logico":
                    _errore(guardia, "la guardia del prestito deve essere logica.")
            if _tipo(formula, nomi) != tipo:
                _errore(formula, f"nel contratto della vista serve un valore {tipo}.")
        for percorso, dato in programma.memoria.scritture:
            for guardia, _ in percorso:
                if _tipo(guardia, nomi) != "logico":
                    _errore(guardia, "la guardia di una scrittura deve essere logica.")
            if _tipo(dato, nomi) != "intero":
                _errore(dato, "«scrivi» richiede un byte intero.")
    for fase, condizione in programma.capienza:
        ambiente = esiti if fase == "contratto" else nomi
        ammesse = chiamate if fase == "corpo" else None
        if _tipo(condizione, ambiente, chiamate=ammesse, firme=firme) != "logico":
            _errore(condizione, "serve una condizione di capienza.")
    for corpo, atteso in zip((programma.corpo, *programma.componenti),
                             (programma.ritorno, *programma.tipi_uscita[1:])):
        if _tipo(corpo, nomi, chiamate=chiamate, firme=firme) != atteso.lower():
            if atteso == "Logico":
                _errore(corpo, "la funzione deve restituire un valore logico.")
            _errore(corpo, "la funzione deve restituire un intero.")
    return chiamate


def _controlla_ciclo(ciclo, firme, pubblica):
    for nome, campo in zip(("riga", "colonna"), ciclo.coordinate):
        if _tipo(campo, {nome: "intero", "byte": "intero"}, chiamate=None, firme=firme) != "intero":
            _errore(campo, f"nel passo di {nome} serve un intero.")
    nomi = {"lunghezza": "intero", "primo": "intero"}
    chiamate = []

    def esigi(nodo, tipo="intero", formula=False):
        if _tipo(nodo, nomi, chiamate=None if formula else chiamate, firme=firme) != tipo:
            _errore(nodo, f"nel ciclo serve un valore di tipo {tipo}.")

    if ciclo.accetta is not None:
        nomi["base"] = "intero"
    esigi(ciclo.direzione)
    nomi["direzione"] = "intero"
    esigi(ciclo.inizio)
    esigi(ciclo.iniziale)
    nomi.update(indice="intero", prefisso="intero")
    esigi(ciclo.invariante, "logico", formula=True)
    esigi(ciclo.misura, formula=True)
    esigi(ciclo.guardia, "logico")
    nomi["byte"] = "intero"
    if ciclo.accetta is not None:
        esigi(ciclo.accetta, "logico")
    esigi(ciclo.passo)
    nomi["successivo"] = "intero"
    for relazione in ciclo.transizione:
        esigi(relazione, "logico", formula=True)
    del nomi["successivo"]
    del nomi["byte"]
    esigi(ciclo.valore)
    esigi(ciclo.stato)
    nomi.update(risultato="intero", stato="intero")
    if ciclo.accetta is not None:
        nomi["fermato"] = "logico"
    esigi(ciclo.garanzia, "logico", formula=True)
    for nodo in chiamate:
        funzione = firme[nodo.valore]
        if funzione is pubblica or len(nodo.argomenti) != len(funzione.parametri):
            _errore(nodo, "nel ciclo serve una chiamata privata con la firma prevista.")


def leggi_unita(testi: tuple[str, ...], scansiona=None, originali=None) -> Programma:
    """Il primo testo è il modulo. Ogni altro testo offre una funzione da rendere privata."""
    funzioni = {}
    quante = 0
    locali = {}
    origini = {}
    pubblica = None
    ciclo = None
    if not testi:
        raise Errore("Serve almeno un sorgente.")
    for indice, testo in enumerate(testi):
        lettore = _Lettore(testo, scansiona, originali[indice] if originali else None)
        iniziale = lettore.attuale
        if lettore.storico and len(testi) > 1:
            _errore(iniziale, "qui serve una funzione nella sintassi attuale.")
        if not iniziale.testo:
            _errore(iniziale, "serve una funzione pubblica.")
        if not lettore.storico:
            lettore.costanti_di_modulo()
            lettore.predicati_di_modulo()
            for firma in lettore.viste.values():
                for nome in (firma.nome.testo, *(n for n, _ in firma.parametri)):
                    if nome in lettore.costanti or nome in lettore.predicati:
                        _errore(firma.nome, f"«{nome}» è già una costante o un predicato del modulo.")
            if not indice and lettore.attuale.testo == "scansione":
                ciclo = lettore.scansione()
            if not lettore.attuale.testo:
                _errore(iniziale, "serve una funzione pubblica.")
        for posizione, (visibile, origine, funzione) in enumerate(lettore.dichiarazioni()):
            if indice and (not visibile or posizione):
                _errore(origine, "ogni sorgente aggiunto deve offrire una sola funzione pubblica.")
            if visibile and not indice:
                if pubblica is not None:
                    _errore(origine, "il modulo ammette una sola funzione pubblica.")
                pubblica = funzione
            if funzione.nome in funzioni:
                _errore(origine, f"la funzione «{funzione.nome}» è già dichiarata.")
            # Il limite conta le firme specializzate. Le uscite separate di
            # una stessa funzione privata conservano un solo contratto.
            if (isinstance(funzione, _Mappa) or not funzione.proiezioni
                    or funzione.nome == funzione.proiezioni[0]):
                quante += 1
            if quante > _FUNZIONI:
                _errore(origine, f"l'unità supera il limite di {_FUNZIONI} funzioni.")
            funzioni[funzione.nome] = funzione
            origini[funzione.nome] = origine
        if lettore.viste:
            from .firme_viste import controlla_usi
            controlla_usi(lettore.viste, lettore.viste_usate)
        lettore.concludi_arena()
        if pubblica is None:
            _errore(iniziale, "serve una funzione pubblica.")
        locali.update(lettore.dichiarati)

    for nome in locali.keys() & funzioni.keys():
        _errore(locali[nome], f"«{nome}» indica sia un legame sia una funzione.")
    if isinstance(pubblica, _Mappa):
        pubblica = pubblica.abbassa(funzioni)
        funzioni[pubblica.nome] = pubblica
    if len(funzioni) > 1 and any(f.catena is not None for f in funzioni.values()):
        _errore(iniziale, "la variante dinamica richiede un modulo autonomo.")
    return _ordina(pubblica, funzioni, origini, ciclo)


def _controlla_argomenti(nodo, destinazione):
    if len(nodo.argomenti) != len(destinazione.parametri):
        quanti = len(destinazione.parametri)
        numero = {1: "un argomento", 2: "due argomenti", 3: "tre argomenti",
                  4: "quattro argomenti"}.get(quanti, f"{quanti} argomenti")
        _errore(nodo, f"«{nodo.valore}» richiede {numero}.")


def _visita(inizio, archi):
    visti = set()
    aperti = [inizio]
    while aperti:
        nome = aperti.pop()
        if nome not in visti:
            visti.add(nome)
            aperti.extend(archi[nome])
    return visti


def _gruppo(pubblica, funzioni, chiamate):
    """Trova il ciclo della pubblica o della privata cui è affidato il calcolo."""
    uscite = {nome: {c.valore for c in nodi} for nome, nodi in chiamate.items()}
    entrate = {nome: set() for nome in funzioni}
    for nome, destinazioni in uscite.items():
        for destinazione in destinazioni:
            entrate[destinazione].add(nome)

    ingresso = pubblica
    membri = _visita(pubblica.nome, uscite) & _visita(pubblica.nome, entrate)
    if len(membri) == 1:
        # Soltanto la chiamata esterna può trasferire il controllo al ciclo.
        # Ogni argomento è un’espressione scalare sui parametri pubblici.
        corpo = pubblica.corpo
        if (pubblica.misura is not None or pubblica.sequenza or pubblica.aggregati
                or pubblica.ritorno != "Intero" or corpo.op != "chiamata"
                or len(chiamate[pubblica.nome]) != 1):
            return None
        ingresso = funzioni[corpo.valore]
        if ingresso.misura is None:
            return None
        membri = funzioni.keys() - {pubblica.nome}
        if len(membri) == 1:
            # Una privata in coda o con accumulatore conserva il percorso
            # ordinario, anche quando usa due parametri o una misura composta.
            piano = _ricorsione(ingresso, chiamate[ingresso.nome], True)
            if piano.sospese is None:
                return None
        elif _visita(ingresso.nome, uscite) != membri or not membri <= _visita(ingresso.nome, entrate):
            return None
        _controlla_argomenti(corpo, ingresso)
    elif len(membri) != len(funzioni):
        _errore(pubblica.corpo, "riunisci nell’unità soltanto le funzioni del gruppo ricorsivo.")
    ordine = [ingresso, *(f for f in funzioni.values() if f.nome in membri and f is not ingresso)]
    gruppo = []
    for funzione in ordine:
        if funzione.misura is None:
            _errore(funzione.corpo, f"chiamata ciclica, indica «diminuisce» per «{funzione.nome}».")
        for nodo in chiamate[funzione.nome]:
            _controlla_argomenti(nodo, funzioni[nodo.valore])
        piano = _sospendi(funzione, chiamate[funzione.nome], membri)
        gruppo.append(replace(funzione, sospese=piano))
    cornice = max(f.sospese.cornice for f in gruppo)
    # Il formato compatto presuppone che ogni figlio abbia la firma del padre.
    # Nei gruppi misti conserviamo gli argomenti esatti di ogni richiamo.
    if len({len(f.parametri) for f in gruppo}) == 1 and len(pubblica.parametri) <= 2:
        compatti = tuple(_compatta(f, f.sospese) for f in gruppo)
        if all(not piano.argomenti for piano in compatti):
            gruppo = [replace(f, sospese=piano) for f, piano in zip(gruppo, compatti)]
    gruppo = tuple(replace(f, sospese=replace(f.sospese, cornice=cornice)) for f in gruppo)
    if ingresso is not pubblica:
        piano = replace(gruppo[0].sospese, gruppo=gruppo, ingresso=ingresso.nome)
        return replace(pubblica, funzioni=gruppo, sospese=piano)
    return replace(gruppo[0], funzioni=gruppo[1:],
                   sospese=replace(gruppo[0].sospese, gruppo=gruppo))


def _cornice_composta(funzione, figli):
    # La fase e gli argomenti restano vivi fino alla lettura dell'ultimo campo.
    parole = 1 + len(funzione.parametri) + sum(len(figlio.tipi_uscita) for figlio in figli)
    return 16 * max(2, (parole + 1) // 2)


def _percorsi_composti(passi):
    """Una visita per sito, attiva dove serve almeno una delle sue parole."""
    chiamate = {}
    cammini = {}

    def percorri(nodo, via):
        if nodo.op == "chiamata":
            origine = nodo.riga, nodo.colonna
            chiamate.setdefault(origine, nodo)
            cammini.setdefault(origine, {})[via] = None
        if nodo.op in ("se", "e", "o"):
            test, destro, *coda = nodo.argomenti
            percorri(test, via)
            inverso = replace(test, op="non", valore=None, argomenti=(test,))
            percorri(destro, (*via, inverso if nodo.op == "o" else test))
            if coda:
                percorri(coda[0], (*via, inverso))
        else:
            for dato in nodo.argomenti:
                percorri(dato, via)

    for parola in passi:
        percorri(parola, ())

    def collega(op, nodi):
        # I connettivi rispettano il corto circuito anche dopo il bilanciamento.
        if len(nodi) == 1:
            return nodi[0]
        centro = len(nodi) // 2
        a, b = collega(op, nodi[:centro]), collega(op, nodi[centro:])
        return replace(a, op=op, argomenti=(a, b), valore=None)

    def letture(nodo):
        if nodo.op == "chiamata":
            yield nodo.riga, nodo.colonna
            return
        for dato in nodo.argomenti:
            yield from letture(dato)

    visite = {}
    attive = set()

    def prepara(origine):
        if origine in visite:
            return
        nodo = chiamate[origine]
        if origine in attive:
            _errore(nodo, "le condizioni dei richiami dipendono l’una dall’altra.")
        attive.add(origine)
        percorsi = cammini[origine]
        # Una lettura sotto una guardia più forte riusa la stessa visita.
        brevi = [via for via in percorsi if not any(via[:i] in percorsi for i in range(len(via)))]
        condizione = None
        if () not in percorsi:
            condizione = collega("o", [collega("e", via) for via in brevi])
            _dimensione(condizione, limite=4096)
            for meta in letture(condizione):
                prepara(meta)
        for argomento in nodo.argomenti:
            for meta in letture(argomento):
                prepara(meta)
        attive.remove(origine)
        visite[origine] = nodo, condizione

    for origine in sorted(chiamate):
        prepara(origine)
    return visite


def _visite_composte(chiamate, campi):
    """I campi espansi possono apparire più volte e in ordine diverso dal testo."""
    visite = {}
    for chiamata in chiamate:
        figlio, _ = campi[chiamata.valore]
        _controlla_argomenti(chiamata, figlio)
        origine = chiamata.riga, chiamata.colonna
        if origine in visite:
            prima, firma = visite[origine]
            if figlio is not firma or chiamata.argomenti != prima.argomenti:
                _errore(chiamata, "le parti dello stesso richiamo devono concordare.")
        else:
            visite[origine] = chiamata, figlio
    return visite


def _rami_composti(funzione, corpi):
    """Mantieni la scorciatoia terminale solo se non dipende da visite."""
    if any(n.op != "se" or n.argomenti[0] != corpi[0].argomenti[0] for n in corpi):
        _errore(funzione.corpo, "per la ricorsione composta serve un «se» esterno comune a tutti i campi.")
    guardia = corpi[0].argomenti[0]
    basi = tuple(n.argomenti[1] for n in corpi)
    passi = tuple(n.argomenti[2] for n in corpi)
    if _dimensione(guardia, limite=4096)[1]:
        if all(_dimensione(n, limite=4096)[1] for n in basi):
            return guardia, basi, passi
        if all(_dimensione(n, limite=4096)[1] for n in passi):
            return replace(guardia, op="non", argomenti=(guardia,), valore=None), passi, basi

    # Anche la decisione può sospendersi. La radice dell'intera espressione
    # entra nel piano dei percorsi, che conserva i rami e il corto circuito.
    zero = replace(guardia, op="numero", valore=0, argomenti=())
    mai = replace(guardia, op="!=", valore=None, argomenti=(zero, zero))
    basi = tuple(zero if tipo == "Intero" else mai for tipo in funzione.tipi_uscita)
    return mai, basi, corpi


def _gruppo_composto(pubblica, funzioni):
    """Una chiamata del sorgente trasferisce insieme tutte le sue proiezioni."""
    firme = {}
    campi = {}
    for f in funzioni.values():
        for indice, nome in enumerate(f.proiezioni or (f.nome,)):
            firme[nome] = replace(f, ritorno=f.tipi_uscita[indice])
            campi[nome] = f, indice

    piani = {}
    for f in funzioni.values():
        chiamate = _controlla(f, firme)
        if not chiamate:
            _errore(f.corpo, "«diminuisce» richiede una funzione ricorsiva.")
        visite = _visite_composte(chiamate, campi)
        corpi = (f.corpo, *f.componenti)
        if f.misura is None:
            figlio = campi[chiamate[0].valore][0]
            if (f is not pubblica or len(visite) != 1 or f.tipi_uscita != figlio.tipi_uscita
                    or tuple(n.valore for n in corpi) != (figlio.proiezioni or (figlio.nome,))
                    or any(n.op != "chiamata" for n in corpi)):
                _errore(f.corpo, "la delega deve restituire l’intero risultato della funzione ricorsiva.")
            continue

        guardia, basi, passi = _rami_composti(f, corpi)
        if guardia != f.corpo.argomenti[0]:
            corpi = tuple(replace(n, argomenti=(guardia, b, t)) for n, b, t in zip(corpi, basi, passi))
            f = replace(f, corpo=corpi[0], componenti=corpi[1:])
        percorsi = _percorsi_composti(passi)
        if visite.keys() != percorsi.keys():
            _errore(f.corpo, "ogni richiamo deve contribuire al passo composto.")
        inizi = {}
        parole = 0
        for origine in percorsi:
            chiamata, figlio = visite[origine]
            inizi[origine] = parole
            parole += len(figlio.tipi_uscita)
            if len(f.parametri) + parole > _PAROLE_SOSPESE:
                _errore(chiamata, f"la cornice supera le {_PAROLE_SOSPESE} parole ammesse dal sorgente.")

        def estrai(nodo):
            if nodo.op == "chiamata":
                indice = inizi[nodo.riga, nodo.colonna] + campi[nodo.valore][1]
                return replace(nodo, op="nome", valore=f"figlio{indice + 1}$", argomenti=())
            return replace(nodo, argomenti=tuple(estrai(a) for a in nodo.argomenti))

        riprese = tuple(estrai(n) for n in passi)
        dati = []
        figli = []
        condizioni = []
        for origine, (nodo, condizione) in percorsi.items():
            dati.append(tuple(estrai(a) for a in nodo.argomenti))
            figli.append(visite[origine][1])
            condizioni.append(estrai(condizione) if condizione is not None else None)
        piano = Sospese(guardia, basi[0], riprese[0], (), _cornice_composta(f, figli),
                        tuple(g.nome for g in figli), argomenti=tuple(dati),
                        basi=basi, passi=riprese, origini=tuple(percorsi),
                        condizioni=tuple(condizioni) if any(condizioni) else ())
        piani[f.nome] = replace(f, sospese=piano, aggregati=True)

    delega = pubblica.misura is None
    ingresso = pubblica.corpo.valore if delega else pubblica.nome
    uscite = {nome: set(f.sospese.destinazioni) for nome, f in piani.items()}
    entrate = {nome: set() for nome in piani}
    for nome, destinazioni in uscite.items():
        for destinazione in destinazioni:
            if destinazione not in piani:
                _errore(piani[nome].corpo, f"indica «diminuisce» per «{destinazione}».")
            entrate[destinazione].add(nome)
    if ingresso not in piani or any(_visita(ingresso, archi) != piani.keys() for archi in (uscite, entrate)):
        _errore(pubblica.corpo, "serve un unico gruppo ricorsivo con una misura per ogni membro.")
    ordine = [ingresso, *(nome for nome in piani if nome != ingresso)]
    cornice = max(f.sospese.cornice for f in piani.values())
    gruppo = tuple(replace(piani[n], sospese=replace(piani[n].sospese, cornice=cornice)) for n in ordine)
    piano = replace(gruppo[0].sospese, gruppo=gruppo, ingresso=ingresso if delega else None)
    if delega:
        return replace(pubblica, funzioni=gruppo, sospese=piano, aggregati=True)
    return replace(gruppo[0], funzioni=gruppo[1:], sospese=piano)


def _decisione_sospesa(funzione, chiamate):
    """Conserva la ripresa in coda quando entrambe le alternative sono salti."""
    corpo = funzione.corpo
    if funzione.misura is None or corpo.op != "se":
        return False
    guardia, vero, falso = corpo.argomenti
    if not _dimensione(guardia)[1]:
        return True
    if _dimensione(vero)[1] or _dimensione(falso)[1]:
        return False
    code = {id(nodo) for nodo in _code(corpo)}
    return (len(funzione.parametri) > 2
            or any(n.valore != funzione.nome or id(n) not in code for n in chiamate))


def _ordina(pubblica, funzioni, origini, ciclo=None, *, esterne=None):
    """Controlla le firme e ordina le funzioni secondo le dipendenze."""
    if any(f.misura is not None and f.proiezioni for f in funzioni.values()):
        if ciclo or esterne or any(not f.tipi_uscita for f in funzioni.values()):
            _errore(pubblica.corpo, "il gruppo ricorsivo composto richiede un modulo autonomo.")
        return _gruppo_composto(pubblica, funzioni)
    firme = {**esterne, **funzioni} if esterne else funzioni
    chiamate = {}
    for nome, funzione in funzioni.items():
        for parametro in funzione.parametri:
            if parametro in firme and len(firme) > 1:
                _errore(origini[nome], f"«{parametro}» indica sia un parametro sia una funzione.")
        chiamate[nome] = _controlla(funzione, firme)
    # Una decisione sospesa usa lo stesso piano anche per un solo intero.
    if not ciclo and not esterne and any(
        _decisione_sospesa(f, chiamate[nome]) for nome, f in funzioni.items()
    ):
        membri = {nome: replace(f, tipi_uscita=(f.ritorno,), proiezioni=(nome,), aggregati=True)
                  for nome, f in funzioni.items()}
        return _gruppo_composto(membri[pubblica.nome], membri)
    if len(funzioni) > 1 and ciclo is None:
        gruppo = _gruppo(pubblica, funzioni, chiamate)
        if gruppo is not None:
            return gruppo
    for nome, funzione in funzioni.items():
        if funzione.misura is not None:
            funzioni[nome] = _ricorsione(funzione, chiamate[nome], len(funzioni) == 1 and not ciclo)
            if funzione is pubblica:
                pubblica = funzioni[nome]

    ordinate = []
    attive = set()
    concluse = set()

    def visita(funzione):
        if funzione.nome in concluse:
            return
        attive.add(funzione.nome)
        for nodo in chiamate[funzione.nome]:
            nome = nodo.valore
            ricorsiva = nome == funzione.nome and funzione.misura is not None
            if nome == funzione.nome and not ricorsiva:
                _errore(nodo, f"chiamata ciclica a «{nome}». Indica una misura con «diminuisce».")
            if nome in attive and not ricorsiva:
                _errore(nodo, f"chiamata ciclica a «{nome}».")
            if esterne and nome in esterne:
                # Le firme della sessione sono chiuse e già verificate.
                _controlla_argomenti(nodo, esterne[nome])
                continue
            destinazione = funzioni[nome]
            if destinazione is pubblica and not ricorsiva:
                _errore(nodo, "si possono chiamare solo funzioni private.")
            _controlla_argomenti(nodo, destinazione)
            if not ricorsiva:
                visita(destinazione)
        attive.remove(funzione.nome)
        concluse.add(funzione.nome)
        if funzione is not pubblica:
            ordinate.append(funzione)

    visita(pubblica)
    for funzione in funzioni.values():
        visita(funzione)
    if ciclo:
        if pubblica.sequenza or pubblica.aggregati or len(pubblica.parametri) != 2 or pubblica.ritorno != "Intero":
            _errore(origini[pubblica.nome], "la scansione affianca una funzione pubblica su due interi.")
        _controlla_ciclo(ciclo, funzioni, pubblica)
    return replace(pubblica, funzioni=tuple(ordinate), ciclo=ciclo,
                   aggregati=pubblica.aggregati or (len(pubblica.parametri) > 2 and not pubblica.sospese))


def leggi(testo: str, scansiona=None) -> Programma:
    return leggi_unita((testo,), scansiona)

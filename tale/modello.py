# SPDX-License-Identifier: Apache-2.0
"""Dal testo italiano all'albero tipato di una funzione TALE."""

import re
from bisect import bisect_left
from dataclasses import dataclass, replace
from typing import NamedTuple, Optional, TYPE_CHECKING
from unicodedata import normalize


if TYPE_CHECKING:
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


@dataclass(frozen=True)
class Accumulazione:
    """Un parametro interno conserva il contributo dei passi già eseguiti."""
    parametri: tuple[str, ...]
    corpo: Nodo
    iniziale: int


@dataclass(frozen=True)
class Sospese:
    """Un ramo terminale e una ripresa con i risultati di uno o due figli."""
    guardia: Nodo
    base: Nodo
    passo: Nodo
    decrementi: tuple[int, ...]
    cornice: int = 32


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
        yield from _parole(testo, storico, leggi, dati.split(b"\n"))


def _parole(testo, storico, leggi=None, originali=None):
    righe = testo.split("\n")
    commento = ";" if storico else "//"
    operatori = r"[lL]['’]|" if storico else r"==|!=|<=|>=|"
    cifre = r"[0-9]+|" if leggi is None else ""
    identificatore = getattr(leggi, "identificatore", None)
    nomi = "" if identificatore else r"[^\W\d_]\w*|"
    schema = re.compile(operatori + cifre + nomi + r"\S")
    segni = "().," if storico else "(){}:,<>+-*=.[]"
    indice_nomi = getattr(identificatore, "cerca", None)
    cerca_nome = None
    base = 0
    for numero, riga in enumerate(righe, 1):
        frase = riga.partition(commento)[0]
        if leggi is not None:
            originale = originali[numero - 1]
            colonne = None
            if riga and not originale.isascii():
                colonne = list(_posizioni_utf8(riga, originale))
        posizione = 0
        # Nel caso ASCII la colonna coincide con il numero di byte. Un
        # intervallo fornito dal nucleo permette di saltare la ricerca regex.
        diretto = indice_nomi and not storico and not colonne
        if diretto and cerca_nome is None:
            cerca_nome = indice_nomi()
        limite = len(frase)
        while posizione < limite:
            if diretto:
                carattere = frase[posizione]
                if carattere == " " or carattere == "\t":
                    posizione += 1
                    continue
                intervallo = cerca_nome(base + posizione)
                if intervallo is not None:
                    _, fine = intervallo
                    inizio = posizione
                    posizione = fine - base
                    yield _Parola(frase[inizio:posizione], numero, inizio + 1)
                    continue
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
            parola = _Parola(forma, numero, inizio + 1, decimale)
            if len(forma) == 1 and forma not in segni and not forma.isalnum():
                _errore(parola, f"non riconosco il carattere «{forma}».")
            yield parola
        if leggi is not None:
            base += len(originale) + 1
    yield _Parola("", len(righe), len(righe[-1]) + 1)


# Le precedenze crescono andando verso gli operatori che legano di più.
_LOGICI = {"o": (1, "o"), "e": (2, "e")}
_OPERATORI = {
    **_LOGICI,
    "==": (3, "="), "!=": (3, "!="), "<": (3, "<"), ">": (3, ">"),
    "<=": (3, "<="), ">=": (3, ">="),
    "+": (4, "+"), "-": (4, "-"), "*": (5, "*"),
}
_OPERATORI_STORICI = {
    **_LOGICI,
    "sia": (3, None), "è": (3, None),
    "più": (4, "+"), "meno": (4, "-"), "per": (5, "*"),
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
_RISERVATE_STORICHE = _COMUNI | _ARTICOLI | set(_OPERATORI_STORICI) | set(_CONFRONTI) | {
    "riceve", "un", "intero", "che", "allora",
    "a", "alla", "allo", "da", "dal", "dalla", "dallo", *_DI,
}
_PROFONDITÀ = 48
_NODI = 256
_FUNZIONI = 16


class _Lettore:
    composti = False

    def __init__(self, testo, scansiona, dati=None):
        self.scansiona = scansiona
        if dati is None and not testo.isascii():
            dati = testo.encode()
        testo = normalize("NFC", testo)
        # La prima parola sceglie una sola grammatica per tutto il sorgente.
        self.storico = bool(re.match(r"\s*(?:;[^\n]*\n\s*)*[lL][aA]\b", testo))
        self.operatori = _OPERATORI_STORICI if self.storico else _OPERATORI
        self.riservate = _RISERVATE_STORICHE if self.storico else _RISERVATE
        self.parole = _lessico(testo, self.storico, scansiona, dati)
        # Le parentesi dei parametri di tipo possono seguire un commento.
        # Decidi sui token effettivi senza ripetere la scansione del testo.
        self.con_generici = False
        if not self.storico and "[" in testo:
            parole = list(self.parole)
            self.con_generici = any(p.testo == "[" for p in parole)
            self.parole = iter(parole)
        self.attuale = next(self.parole)
        self.nodi = 0
        self.parametri = set()
        self.costanti = {}
        self.predicati = {}
        self.riga_costante = None
        self.legami = {}
        self.dichiarati = {}
        self.riga_legame = None

    def avanza(self):
        letta = self.attuale
        if self.riga_costante and letta.riga != self.riga_costante:
            _errore(letta, "la dichiarazione «costante» deve occupare una sola riga.")
        if self.riga_legame and letta.riga != self.riga_legame:
            _errore(letta, "il legame «sia» deve occupare una sola riga.")
        self.attuale = next(self.parole)
        return letta

    def accetta(self, parola):
        if self.attuale.testo != parola:
            return False
        self.avanza()
        return True

    def esigi(self, parola):
        if not self.accetta(parola):
            _errore(self.attuale, f"qui mi aspetto «{parola}».")

    def nome(self):
        testo = self.attuale.testo
        if testo in self.predicati:
            _errore(self.attuale, f"«{testo}» è già un predicato di questo modulo.")
        if testo in self.costanti:
            _errore(self.attuale, f"«{testo}» è già una costante di questo modulo.")
        if not testo.isidentifier() or testo in self.riservate:
            _errore(self.attuale, "qui serve un nome libero.")
        return self.avanza().testo

    def nodo(self, origine, op, *argomenti, valore=None):
        self.nodi += 1
        if self.nodi > _NODI:
            _errore(origine, f"la funzione supera il limite di {_NODI} nodi.")
        return Nodo(op, argomenti, valore, origine.riga, origine.colonna)

    def confronto(self):
        if self.attuale.testo not in _CONFRONTI:
            _errore(self.attuale, "attendo un confronto, per esempio «uguale a».")
        seguito, op = _CONFRONTI[self.avanza().testo]
        if seguito and self.attuale.testo not in seguito:
            _errore(self.attuale, f"qui mi aspetto «{seguito[0]}».")
        if seguito:
            self.avanza()
        return op

    def espressione(self, minimo=1, livello=1):
        if livello > _PROFONDITÀ:
            _errore(self.attuale, "espressione troppo annidata.")
        sinistra = self.atomo(livello)
        if self.composti:
            sinistra = self.proiezioni(sinistra, livello)
        while self.attuale.testo in self.operatori:
            if self.riga_legame and self.attuale.riga != self.riga_legame:
                break
            precedenza, op = self.operatori[self.attuale.testo]
            if precedenza < minimo:
                break
            origine = self.avanza()
            if op is None:
                op = self.confronto()
            elif self.storico and op in ("e", "o"):
                self.accetta("che")
            destra = self.espressione(precedenza + 1, livello + 1)
            sinistra = self.nodo(origine, op, sinistra, destra)
        # L'implicazione ha precedenza minima e si associa a destra.
        # La disgiunzione conserva anche il percorso per sicurezza e chiamate.
        if (minimo == 1 and not self.storico and self.attuale.testo == "implica"
                and (not self.riga_legame or self.attuale.riga == self.riga_legame)):
            segno = self.avanza()
            conseguenza = self.espressione(1, livello + 1)
            return self.nodo(segno, "o", self.nodo(segno, "non", sinistra), conseguenza)
        return sinistra

    def atomo(self, livello):
        origine = self.attuale
        if self.accetta("("):
            interno = self.espressione(1, livello + 1)
            self.esigi(")")
            return interno
        if not self.storico and self.accetta("ripeti"):
            return self.ripetizione(livello)
        if not self.storico and self.accetta("esamina"):
            return self.esame(livello, origine)
        if self.accetta("se"):
            condizione = self.espressione(1, livello + 1)
            if self.storico:
                self.esigi("allora")
                vero = self.espressione(1, livello + 1)
            else:
                vero = self.blocco(livello + 1)
            self.esigi("altrimenti")
            if self.storico:
                falso = self.espressione(1, livello + 1)
            elif self.attuale.testo == "se":
                falso = self.espressione(6, livello + 1)
            else:
                falso = self.blocco(livello + 1)
            return self.nodo(origine, "se", condizione, vero, falso)
        if self.accetta("non"):
            return self.nodo(origine, "non", self.espressione(3, livello + 1))

        negativo = self.accetta("meno" if self.storico else "-")
        if self.attuale.decimale is not None or self.attuale.testo.isdecimal():
            return self.numero(origine, negativo)
        if negativo:
            return self.nodo(origine, "neg", self.espressione(6, livello + 1))
        if self.storico and self.attuale.testo in _ARTICOLI:
            self.avanza()
        parola = self.attuale
        if parola.testo == "risultato":
            self.avanza()
        elif parola.testo.isidentifier() and parola.testo not in self.riservate:
            self.avanza()
        else:
            _errore(parola, "qui serve un'espressione.")
        stessa_riga = not self.riga_legame or self.attuale.riga == self.riga_legame
        if not self.storico and stessa_riga and self.accetta("("):
            if parola.testo in self.costanti:
                _errore(parola, "una costante non è una funzione.")
            if parola.testo in self.legami:
                _errore(parola, "un legame locale non è una funzione.")
            argomenti = [self.espressione(1, livello + 1)]
            if self.accetta(","):
                argomenti.append(self.espressione(1, livello + 1))
            self.esigi(")")
            if parola.testo in self.predicati:
                return self.espandi_predicato(parola, argomenti)
            return self.nodo(parola, "chiamata", *argomenti, valore=parola.testo)
        if parola.testo in self.costanti:
            return self.nodo(parola, "numero", valore=self.costanti[parola.testo])
        if parola.testo in self.legami and parola.testo not in self.parametri:
            valore, ripetibile, usato = self.legami[parola.testo]
            if usato and not ripetibile:
                _errore(parola, "ripetere questo nome duplicherebbe una chiamata.")
            if usato:
                self.nodi += _dimensione(valore)[0]
                if self.nodi > _NODI:
                    _errore(parola, f"la funzione supera il limite di {_NODI} nodi.")
            self.legami[parola.testo] = valore, ripetibile, True
            return valore
        if not self.storico and parola.testo in ("vero", "falso") and parola.testo not in self.parametri:
            # Usa il confronto già verificato per le costanti logiche.
            zero = self.nodo(parola, "numero", valore=0)
            return self.nodo(parola, "=" if parola.testo == "vero" else "!=", zero, zero)
        if parola.testo in self.predicati:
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
        stato = self.espressione(1, livello + 1)
        self.esigi("applica")
        origine = self.attuale
        nome = self.nome()
        for _ in range(quanti):
            stato = self.nodo(origine, "chiamata", stato, valore=nome)
        return stato

    def esame(self, livello, origine):
        soggetto = self.espressione(1, livello + 1)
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
            test = self.nodo(origine, "=", soggetto, numero)
            casi.append((origine, test, self.blocco(livello + 1)))
        self.esigi("altrimenti")
        valore = self.blocco(livello + 1)
        self.esigi("}")
        for origine, test, ramo in reversed(casi):
            valore = self.nodo(origine, "se", test, ramo, valore)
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
        campi = []
        accetta = None
        for nome in ("direzione", "inizio", "iniziale", "conserva", "diminuisce",
                     "mentre", "passo", "valore", "stato", "garantisce"):
            self.esigi(nome)
            campi.append(self.blocco())
            if nome == "mentre" and self.accetta("accetta"):
                accetta = self.blocco()
            if nome == "passo":
                transizione = self.clausole("dimostra")
        self.esigi("}")
        return Ciclo(*campi, transizione=transizione, accetta=accetta)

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
        self.esigi("(")
        primo, sequenza = self.parametro()
        parametri = [primo]
        if self.accetta(","):
            origine = self.attuale
            secondo, altra = self.parametro()
            if altra != sequenza:
                _errore(origine, "i parametri devono essere tutti interi o tutti sequenze.")
            if secondo in parametri:
                _errore(origine, f"il parametro «{secondo}» è già dichiarato.")
            parametri.append(secondo)
            if self.attuale.testo == ",":
                _errore(self.attuale, "la funzione può ricevere al massimo due parametri.")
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
        if self.accetta("Logico"):
            if pubblica:
                _errore(tipo, "solo una funzione privata può restituire Logico.")
        else:
            self.esigi("Intero")
        self.parametri = set(parametri)
        requisiti = self.clausole("richiede")
        misura = self.blocco() if self.accetta("diminuisce") else None
        if requisiti:
            richiede = requisiti[0]
            for altro in requisiti[1:]:
                richiede = self.nodo(altro, "e", richiede, altro)
        else:
            # L'assenza di requisiti ammette l'intero dominio dei parametri.
            zero = self.nodo(tipo, "numero", valore=0)
            richiede = self.nodo(tipo, "=", zero, zero)
        if self.attuale.testo != "garantisce":
            _errore(self.attuale, "serve almeno una clausola «garantisce».")
        garanzie = self.clausole("garantisce")
        passi = self.clausole("dimostra")
        corpo = self.blocco()
        return Programma(nome, tuple(parametri), richiede, garanzie, corpo, passi,
                         ritorno=tipo.testo, misura=misura)

    def parametro(self):
        nome = self.nome()
        self.esigi(":")
        sequenza = self.accetta("Sequenza")
        if sequenza:
            self.esigi("di")
        self.esigi("Intero")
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

    def blocco(self, livello=1):
        self.esigi("{")
        locali = []
        while self.attuale.testo == "sia":
            origine = self.avanza()
            self.riga_legame = origine.riga
            parola = self.attuale
            nome = self.nome()
            if (nome in self.parametri or nome in self.legami
                    or self.composti and (nome in self.tipi or nome in self.generici or nome in self.firme)):
                _errore(parola, f"il nome «{nome}» è già in uso.")
            self.esigi("=")
            espressione = self.espressione(1, livello)
            if self.attuale.riga == origine.riga:
                _errore(self.attuale, "dopo un legame «sia» vai a capo.")
            self.riga_legame = None
            _, ripetibile = _dimensione(espressione)
            self.legami[nome] = espressione, ripetibile, False
            self.dichiarati[nome] = parola
            locali.append(parola)
        valore = self.espressione(1, livello)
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
                tesi = self.nodo(origine, "o", self.nodo(origine, "non", ipotesi), tesi)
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


def _dimensione(nodo, livello=1, limite=_NODI):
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
        for argomento, tipo in zip(nodo.argomenti, tipi):
            if tipo != "intero":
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


def _sospendi(programma, chiamate):
    """Isola le chiamate sempre eseguite nel ramo non terminale."""
    corpo = programma.corpo
    if len(programma.parametri) != 1:
        if len(chiamate) > 1:
            _errore(corpo, "con due parametri e accumulatore è ammessa solo una chiamata.")
        _errore(corpo, "con due parametri serve una chiamata in coda o un accumulatore.")
    if corpo.op != "se":
        _errore(corpo, "per le chiamate sospese serve un ramo terminale di «se».")
    parametro, = programma.parametri
    if programma.misura.op != "nome" or programma.misura.valore != parametro:
        _errore(programma.misura, f"per le chiamate sospese usa «diminuisce {{ {parametro} }}».")
    if len(chiamate) > 2:
        _errore(chiamate[2], "il passo può sospendere al massimo due chiamate.")
    guardia, base, passo = corpo.argomenti
    if not _dimensione(guardia)[1]:
        _errore(guardia, "la guardia non può contenere richiami.")
    if not _dimensione(base)[1]:
        if not _dimensione(passo)[1]:
            _errore(corpo, "serve un ramo terminale senza richiami.")
        guardia = replace(guardia, op="non", argomenti=(guardia,), valore=None)
        base, passo = passo, base
    decrementi = []

    def estrai(nodo):
        if nodo.op == "chiamata":
            if nodo.valore != programma.nome or len(nodo.argomenti) != 1:
                _errore(nodo, "serve un richiamo sul parametro della funzione.")
            dato, = nodo.argomenti
            if (dato.op != "-" or dato.argomenti[0].op != "nome"
                    or dato.argomenti[0].valore != parametro
                    or dato.argomenti[1].op != "numero" or dato.argomenti[1].valore <= 0):
                _errore(dato, f"il richiamo richiede «{parametro} - k» con k intero positivo costante.")
            decrementi.append(dato.argomenti[1].valore)
            return replace(nodo, op="nome", argomenti=(), valore=f"figlio{len(decrementi)}$")
        if nodo.op == "se" and not _dimensione(nodo)[1]:
            _errore(nodo, "il richiamo sospeso deve essere eseguito per l'intero passo.")
        return replace(nodo, argomenti=tuple(estrai(a) for a in nodo.argomenti))

    return Sospese(guardia, base, estrai(passo), tuple(decrementi))


def _ricorsione(programma, chiamate, autonoma):
    """Lascia intatto il corpo sorgente per provarlo prima del corpo in coda."""
    ricorsive = [nodo for nodo in chiamate if nodo.valore == programma.nome]
    if not ricorsive:
        _errore(programma.misura, "«diminuisce» richiede una chiamata ricorsiva.")
    code = {id(nodo) for nodo in _code(programma.corpo)}
    if all(id(nodo) in code for nodo in ricorsive):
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
    if (len(chiamate) != 1 or passo is None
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
        if programma.ritorno != "Intero" or programma.aggregati:
            _errore(programma.misura, "la ricorsione scalare richiede parametri e risultato Intero.")
    for passo in programma.passi:
        if _tipo(passo, esiti) != "logico":
            _errore(passo, "«dimostra» deve esprimere una condizione.")
    for garanzia in programma.garantisce:
        if _tipo(garanzia, esiti) != "logico":
            _errore(garanzia, "«garantisce» deve esprimere una condizione.")
    chiamate = []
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
        numero = "un argomento" if len(destinazione.parametri) == 1 else "due argomenti"
        _errore(nodo, f"«{nodo.valore}» richiede {numero}.")


def _ordina(pubblica, funzioni, origini, ciclo=None):
    """Controlla le firme e ordina le funzioni secondo le dipendenze."""
    chiamate = {}
    for nome, funzione in funzioni.items():
        for parametro in funzione.parametri:
            if parametro in funzioni and len(funzioni) > 1:
                _errore(origini[nome], f"«{parametro}» indica sia un parametro sia una funzione.")
        chiamate[nome] = _controlla(funzione, funzioni)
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
    return replace(pubblica, funzioni=tuple(ordinate), ciclo=ciclo)


def leggi(testo: str, scansiona=None) -> Programma:
    return leggi_unita((testo,), scansiona)

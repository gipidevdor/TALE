# SPDX-License-Identifier: Apache-2.0
"""Proprietà e prestiti dei blocchi locali su un singolo percorso."""

from dataclasses import dataclass

from .modello import _errore


@dataclass(frozen=True)
class Evento:
    op: str
    dove: object
    nome: str = ""
    origine: str = ""
    inizio: int = 0
    fine: int = 0
    dato: object = None


@dataclass(frozen=True)
class _Permesso:
    """Intervallo assoluto e catena dei nomi che autorizzano l'accesso."""
    blocco: str
    inizio: int
    fine: int
    catena: frozenset[str]
    modo: str
    dove: object


_VISTE = ("osserva", "modifica")
_DICHIARAZIONI = ("spazio", "sposta", *_VISTE)


def _ultimi_usi(eventi):
    """La fine dell'ambito non è un uso. Una derivata prolunga la madre."""
    ultimi = {}
    for i in reversed(range(len(eventi))):
        evento = eventi[i]
        if evento.op in ("leggi", "scrivi"):
            ultimi.setdefault(evento.nome, i)
        elif evento.op in _VISTE:
            fine = ultimi.setdefault(evento.nome, i)
            ultimi[evento.origine] = max(fine, ultimi.get(evento.origine, i))
    return ultimi


def _posizione(dove):
    return f"riga {dove.riga}, colonna {dove.colonna}"


def controlla(eventi: tuple[Evento, ...]) -> None:
    """Ogni lettura, scrittura o cessione richiede un permesso ancora valido."""
    ultimi = _ultimi_usi(eventi)
    permessi = {}
    ritirati = {}
    inizializzati = {}

    def visibile(nome):
        return nome.rsplit("$", 1)[-1]

    def disponibile(nome, dove):
        if nome in ritirati:
            _errore(dove, ritirati[nome])
        if nome not in permessi:
            _errore(dove, f"non esiste un blocco o una vista di nome «{visibile(nome)}».")
        return permessi[nome]

    def conflitti(evento, origine, inizio, fine, indice):
        trasferisce = evento.op in ("sposta", "rilascia")
        for nome, vista in permessi.items():
            if (vista.modo == "spazio" or vista.blocco != origine.blocco
                    or nome in origine.catena or ultimi[nome] < indice):
                continue
            if not trasferisce:
                if evento.op in ("osserva", "leggi") and vista.modo == "osserva":
                    continue
                if max(inizio, vista.inizio) >= min(fine, vista.fine):
                    continue
            nascita = _posizione(vista.dove)
            ultimo = eventi[ultimi[nome]]
            uso = _posizione(ultimo.dove)
            if ultimo.op in _VISTE and isinstance(ultimo.dato, str):
                uso += f" nella chiamata a «{ultimo.dato}» attraverso «{visibile(ultimo.origine)}»"
            if trasferisce:
                verbo = "spostare" if evento.op == "sposta" else "rilasciare"
                motivo = f"non puoi {verbo} «{visibile(evento.origine or evento.nome)}»"
            else:
                motivo = f"l’intervallo [{inizio}, {fine}) è in conflitto con [{vista.inizio}, {vista.fine})"
            _errore(evento.dove, f"{motivo}: prestito «{visibile(nome)}» aperto alla {nascita}, ultimo uso alla {uso}.")

    for i, evento in enumerate(eventi):
        op, nome, dove = evento.op, evento.nome, evento.dove
        if type(evento.inizio) is not int or type(evento.fine) is not int:
            _errore(dove, "gli estremi di uno spazio o di una vista devono essere interi.")
        if op in _DICHIARAZIONI and (not nome or nome in permessi or nome in ritirati):
            _errore(dove, f"serve un nome nuovo per il blocco o la vista «{visibile(nome)}».")
        if op == "spazio":
            if evento.inizio != 0 or not 1 <= evento.fine <= 4096:
                _errore(dove, "uno spazio locale richiede da 1 a 4096 byte.")
            permessi[nome] = _Permesso(nome, 0, evento.fine, frozenset((nome,)), op, dove)
            inizializzati[nome] = set()
            continue

        fonte = evento.origine if op in _DICHIARAZIONI else nome
        origine = disponibile(fonte, dove)
        if op == "scade":
            if origine.modo not in _VISTE:
                _errore(dove, f"«{visibile(nome)}» è un proprietario, serve una vista.")
            if ultimi[nome] > i:
                uso = _posizione(eventi[ultimi[nome]].dove)
                _errore(dove, f"la vista «{visibile(nome)}» scade prima dell’ultimo uso alla {uso}.")
            del permessi[nome]
            ritirati[nome] = f"la vista «{visibile(nome)}» è scaduta alla {_posizione(dove)}."
            continue

        if op in ("sposta", "rilascia"):
            if origine.modo != "spazio":
                _errore(dove, f"«{visibile(fonte)}» è una vista, serve il proprietario del blocco.")
            conflitti(evento, origine, origine.inizio, origine.fine, i)
            del permessi[fonte]
            if op == "sposta":
                permessi[nome] = _Permesso(origine.blocco, 0, origine.fine, frozenset((nome,)), "spazio", dove)
                ritirati[fonte] = f"«{visibile(fonte)}» è già stato spostato in «{visibile(nome)}» alla {_posizione(dove)}."
            else:
                ritirati[fonte] = f"il blocco «{visibile(fonte)}» è stato rilasciato alla {_posizione(dove)}."
                del inizializzati[origine.blocco]
            continue

        if op not in (*_VISTE, "leggi", "scrivi"):
            _errore(dove, f"operazione di memoria sconosciuta «{op}».")
        if op in ("modifica", "scrivi") and origine.modo == "osserva":
            _errore(dove, f"la vista «{visibile(fonte)}» è di sola lettura.")
        spazio = origine.fine - origine.inizio
        if not 0 <= evento.inizio <= evento.fine <= spazio:
            if op in ("leggi", "scrivi"):
                _errore(dove, f"indice {evento.inizio} fuori dai limiti di «{visibile(fonte)}» [0, {spazio}).")
            _errore(dove, f"intervallo [{evento.inizio}, {evento.fine}) fuori dai limiti di «{visibile(fonte)}» [0, {spazio}).")
        inizio = origine.inizio + evento.inizio
        fine = origine.inizio + evento.fine
        conflitti(evento, origine, inizio, fine, i)
        if op in _VISTE:
            permessi[nome] = _Permesso(origine.blocco, inizio, fine, origine.catena | {nome}, op, dove)
        elif fine != inizio + 1:
            _errore(dove, "ogni accesso riguarda un solo byte.")
        elif op == "scrivi":
            inizializzati[origine.blocco].add(inizio)
        elif inizio not in inizializzati[origine.blocco]:
            _errore(dove, f"il byte {evento.inizio} di «{visibile(fonte)}» non è inizializzato.")

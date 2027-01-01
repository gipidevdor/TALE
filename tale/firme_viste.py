# SPDX-License-Identifier: Apache-2.0
"""Firme private su viste locali, indipendenti dall'ordine delle dichiarazioni."""

from .modello import _FUNZIONI, _PAROLE_INGRESSO, _errore
from .tipi import Funzione, _Lettore


def _con_vista(parole, indice):
    """Un nome o una chiamata «Vista» non cambia la firma di una funzione scalare."""
    for i in range(indice + 1, len(parole)):
        if parole[i].testo in ("{", "funzione", ""):
            break
        if parole[i].testo == "Vista" and parole[i - 1].testo in (":", "restituisce"):
            return True
    return False


def _tipo(lettore):
    if lettore.accetta("Intero"):
        if lettore.attuale.testo == "modificabile":
            _errore(lettore.attuale, "solo una Vista può essere modificabile.")
        return "Intero"
    if lettore.accetta("Vista"):
        return "Vista modificabile" if lettore.accetta("modificabile") else "Vista"
    _errore(lettore.attuale, "qui serve Intero, Vista o Vista modificabile.")


def _firma(lettore):
    lettore.esigi("funzione")
    nome = lettore.nome()
    lettore.esigi("(")
    if lettore.attuale.testo == ")":
        _errore(nome, "serve almeno un parametro di tipo Vista.")
    parametri = {}
    while True:
        dato = lettore.nome()
        if dato.testo in parametri:
            _errore(dato, f"il parametro «{dato.testo}» è già dichiarato.")
        if len(parametri) == _PAROLE_INGRESSO:
            _errore(dato, f"la firma supera il limite di {_PAROLE_INGRESSO} parametri.")
        lettore.esigi(":")
        parametri[dato.testo] = _tipo(lettore)
        if not lettore.accetta(","):
            break
    lettore.esigi(")")
    lettore.esigi("restituisce")
    ritorno = _tipo(lettore)
    if all(t == "Intero" for t in parametri.values()):
        _errore(nome, "per restituire una vista serve almeno un parametro di tipo Vista.")
    # Il corpo viene verificato per ogni uso, anche con una firma priva
    # di garanzie esplicite. Ogni clausola presente resta un obbligo.
    requisiti, garanzie = [], []
    while lettore.accetta("richiede"):
        requisiti.append(lettore.blocco())
    while lettore.accetta("garantisce"):
        garanzie.append(lettore.blocco())
    if lettore.attuale.testo in ("diminuisce", "dimostra"):
        _errore(lettore.attuale, "nelle funzioni con viste usa solo «richiede» e «garantisce».")
    inizio = lettore.indice
    lettore.blocco()
    corpo = lettore.parole[inizio:lettore.indice]
    return Funzione(nome, False, (), tuple(parametri.items()), ritorno,
                    requisiti, garanzie, [], corpo, [])


def _controlla_cicli(viste):
    """L'espansione di un prestito deve terminare anche fra firme reciproche."""
    attive = set()
    concluse = set()

    def visita(funzione):
        nome = funzione.nome.testo
        if nome in concluse:
            return
        attive.add(nome)
        for blocco in (*funzione.richiede, *funzione.garantisce, funzione.corpo):
            for i, parola in enumerate(blocco):
                if parola.testo not in viste or i + 1 == len(blocco) or blocco[i + 1].testo != "(":
                    continue
                if parola.testo in attive:
                    _errore(parola, f"richiamo ciclico a «{parola.testo}» tra funzioni con viste.")
                visita(viste[parola.testo])
        attive.remove(nome)
        concluse.add(nome)

    for funzione in viste.values():
        visita(funzione)


def separa(parole, delimitatori=None, confini=None, ruoli=None, fasi=None):
    """Conserva la sentinella e le coordinate originali anche nei corpi rinviati."""
    parole = list(parole)
    if not any(p.testo == "Vista" for p in parole):
        return parole, {}
    lettore = _Lettore(parole, delimitatori, confini, ruoli, fasi)
    viste = {}
    nomi = {}
    residue = []
    profondita = 0
    while lettore.attuale.testo:
        parola = lettore.attuale
        if parola.testo == "funzione" and profondita == 0:
            nome = parole[lettore.indice + 1]
            con_vista = _con_vista(parole, lettore.indice)
            if nome.testo in nomi and (con_vista or nome.testo in viste):
                _errore(nome, f"la funzione «{nome.testo}» è già dichiarata.")
            nomi[nome.testo] = nome
            if con_vista:
                if residue and residue[-1].testo == "pubblica":
                    _errore(nome, "solo una funzione privata può ricevere o restituire una vista.")
                funzione = _firma(lettore)
                viste[nome.testo] = funzione
                continue
        if parola.testo == "{":
            profondita += 1
        elif parola.testo == "}":
            profondita -= 1
        residue.append(lettore.avanza())
    if viste and len(nomi) > _FUNZIONI:
        _errore(list(nomi.values())[_FUNZIONI], f"il modulo supera il limite di {_FUNZIONI} funzioni.")
    _controlla_cicli(viste)
    residue.append(lettore.attuale)
    return residue, viste


def controlla_usi(viste, usate):
    """Ogni corpo con prestiti deve essere stato verificato in un chiamante."""
    for nome, funzione in viste.items():
        if nome not in usate:
            _errore(funzione.nome, f"la funzione privata «{nome}» con viste non è usata.")

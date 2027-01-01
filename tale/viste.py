# SPDX-License-Identifier: Apache-2.0
"""Specializza le funzioni private sul blocco e sui permessi del chiamante."""

from copy import copy
from dataclasses import replace

from .durate import Attestazione
from .modello import _PROFONDITÀ, _dimensione, _errore, _Parola
from .prestiti import Evento


def _accesso(tipo):
    return "modifica" if tipo == "Vista modificabile" else "osserva"


def _lettore(chiamante, memoria, interi):
    # I token mantengono le coordinate del modulo e le risposte del nucleo
    # TALE. Prima e dopo la chiamata i nodi appartengono alla medesima arena.
    privato = copy(chiamante)
    privato.parametri = set()
    privato.legami = {n: (v, True, True) for n, v in interi.items()}
    privato.dichiarati = {}
    privato.riga_legame = None
    privato.blocchi = memoria
    privato.in_formula = False
    return privato


def _apri(lettore, parole):
    lettore.attuale = parole[0]
    fine = _Parola("", parole[-1].riga + 1, 1)
    lettore.parole = iter((*parole[1:], fine))


def _contratti(lettore, funzione, blocchi, fase):
    for clausola in blocchi:
        _apri(lettore, clausola)
        lettore.in_formula = True
        formula = lettore.espressione()
        lettore.in_formula = False
        if lettore.attuale.testo:
            _errore(lettore.attuale, "nel contratto della vista serve una sola condizione.")
        titolo = f"{fase} di {funzione.nome.testo} violata alla riga {formula.riga}"
        lettore.blocchi.vincoli.append((lettore.blocchi.condizioni, formula, "logico", titolo))


def _argomenti(lettore, funzione, luogo, livello):
    """I dati scalari si valutano prima di aprire i permessi della chiamata."""
    dati, viste = {}, {}
    lettore.esigi("(")
    for i, (nome, tipo) in enumerate(funzione.parametri):
        if i:
            lettore.esigi(",")
        if tipo == "Intero":
            valore = lettore.espressione(livello=livello + 1)
            if not _dimensione(valore)[1]:
                _errore(luogo, "prima di prendere in prestito calcola l’argomento intero.")
            lettore.blocchi.vincoli.append((lettore.blocchi.condizioni, valore, "intero",
                                            f"Argomento «{nome}» di {luogo.testo}"))
            dati[nome] = valore
            continue
        fonte = lettore.attuale
        if fonte.testo in lettore.viste and lettore.viste[fonte.testo].ritorno.startswith("Vista"):
            # Una vista anonima vive fino al rientro della chiamata esterna.
            # Il nome comincia con una cifra, impossibile in un identificatore.
            lettore.blocchi.progressivo += 1
            fonte = fonte._replace(testo=f"0vista{lettore.blocchi.progressivo}")
            chiama(lettore, lettore.avanza(), livello + 1, fonte)
            lettore.risorse.append(fonte.testo)
        else:
            lettore.avanza()
        op, blocco, base, lunghezza = lettore.blocchi.origine(fonte)
        if op == "osserva" and tipo == "Vista modificabile":
            _errore(fonte, f"«{fonte.testo}» è di sola lettura. Per «{nome}» serve una vista modificabile.")
        # L'esclusività della firma vale anche quando il corpo si limita
        # a inoltrare uno dei parametri senza leggere l'altro.
        for altro, modo, (id_blocco, inizio, fine) in viste.values():
            if (blocco == id_blocco and max(base, inizio) < min(base + lunghezza, fine)
                    and "modifica" in (modo, _accesso(tipo))):
                _errore(fonte, f"«{fonte.testo}» e «{altro.testo}» si sovrappongono nella chiamata a «{luogo.testo}».")
        viste[nome] = fonte, _accesso(tipo), (blocco, base, base + lunghezza)
    lettore.esigi(")")
    return dati, viste


def restituisci(lettore, tipo, livello):
    """L'ultima espressione è un prestito diretto, una vista o una delega."""
    origine = lettore.attuale
    nome = "risultato"
    risultato = origine._replace(testo=nome)
    memoria = lettore.blocchi
    if origine.testo in lettore.viste:
        chiama(lettore, lettore.avanza(), livello, risultato)
    elif origine.testo in ("osserva", "modifica"):
        memoria.dichiara(lettore, risultato)
    else:
        if origine.testo not in memoria.nomi:
            _errore(origine, "il risultato deve essere una vista derivata da un parametro.")
        lettore.avanza()
        _, blocco, base, lunghezza = memoria.origine(origine)
        modo = _accesso(tipo)
        memoria.registra(Evento(modo, origine, nome, origine.testo, fine=lunghezza))
        memoria.nomi[nome] = modo, blocco, base, lunghezza
    if tipo == "Vista modificabile" and memoria.nomi[nome][0] != "modifica":
        _errore(origine, "una vista di sola lettura non può diventare modificabile nel ritorno.")
    return risultato


def _restituzione(memoria, dove, funzione, basi, uscita, modo, base, lunghezza):
    """Il permesso privato scade. Nel chiamante riparte solo la porzione restituita."""
    prodotta = memoria.interno("risultato")
    tracce = []
    for eventi in memoria.tracce:
        aperture = {e.nome: i for i, e in enumerate(eventi) if e.op in ("osserva", "modifica")}
        # L'identità fisica non basta: due parametri possono essere prestiti
        # distinti del medesimo blocco. Risali alla dichiarazione effettiva.
        nome = prodotta
        while nome not in basi:
            if nome not in aperture:
                _errore(dove, f"la vista restituita da «{funzione.nome.testo}» dipende da uno spazio locale che scade.")
            nome = eventi[aperture[nome]].origine
        indice = aperture[nome]
        formale = eventi[indice]
        firma = Attestazione(funzione.nome.testo, formale.op, modo, formale.origine,
                             nome, prodotta, uscita)
        primo = replace(formale, dato=firma)
        inizio = base - basi[nome]
        vista = Evento(modo, dove, uscita, formale.origine, inizio, inizio + lunghezza, firma)
        tracce.append((*eventi[:indice], primo, *eventi[indice + 1:], vista))
    memoria.tracce = tracce


def chiama(lettore, dove, livello, uscente=None):
    """Verifica il corpo nell'ambiente dei parametri, senza esporre indirizzi ARM64."""
    if getattr(lettore, "in_formula", False):
        _errore(dove, "il contratto deve essere puro: una chiamata con prestiti potrebbe modificare i dati.")
    funzione = lettore.viste[dove.testo]
    restituisce_vista = funzione.ritorno.startswith("Vista")
    if restituisce_vista != (uscente is not None):
        _errore(dove, "per conservare una vista restituita usa «sia» e un nome nuovo.")
    lettore.viste_usate.add(dove.testo)
    padre = lettore.blocchi
    if livello > _PROFONDITÀ:
        _errore(dove, "le chiamate con viste sono troppo annidate.")
    interi, viste = _argomenti(lettore, funzione, dove, livello)
    padre.progressivo += 1
    lettore.conta_nodo(dove)
    figlio = copy(padre)
    figlio.prefisso = f"${padre.progressivo}$"
    figlio.nomi = {}
    origine = {}
    for nome, (reale, modo, (blocco, base, fine)) in viste.items():
        figlio.nomi[nome] = modo, blocco, base, fine - base
        ingresso = Evento(modo, reale, figlio.interno(nome), padre.interno(reale.testo),
                          fine=fine - base, dato=dove.testo)
        figlio.tracce = [t + (ingresso,) for t in figlio.tracce]
        origine[figlio.interno(nome)] = base

    privato = _lettore(lettore, figlio, interi)
    _contratti(privato, funzione, funzione.richiede, "Precondizione")
    _apri(privato, funzione.corpo)
    esito = privato.blocco(vista=funzione.ritorno if restituisce_vista else None)
    if restituisce_vista:
        esito, locali = esito
    else:
        privato.legami["risultato"] = esito, True, True
        figlio.vincoli.append((figlio.condizioni, esito, "intero", "Risultato della funzione privata"))
    _contratti(privato, funzione, funzione.garantisce, "Garanzia")
    if restituisce_vista:
        _, blocco, base, lunghezza = figlio.nomi["risultato"]
        figlio.termina(dove, [*locali, "risultato"])
    figlio.termina(dove, list(viste))
    if restituisce_vista:
        modo = _accesso(funzione.ritorno)
        _restituzione(figlio, uscente, funzione, origine, padre.interno(uscente.testo), modo, base, lunghezza)
        padre.nomi[uscente.testo] = modo, blocco, base, lunghezza

    padre.tracce, padre.valori = figlio.tracce, figlio.valori
    padre.decisioni, padre.progressivo = figlio.decisioni, figlio.progressivo
    lettore.nodi, lettore.parole_chiamate = privato.nodi, privato.parole_chiamate
    return esito

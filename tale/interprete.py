# SPDX-License-Identifier: Apache-2.0
"""Esecuzione dell'albero tipato dopo la dimostrazione dei contratti."""

import mmap
import operator
import struct


_BINARI = {
    "+": operator.add, "-": operator.sub, "*": operator.mul,
    "=": operator.eq, "!=": operator.ne, "<": operator.lt,
    "<=": operator.le, ">": operator.gt, ">=": operator.ge,
}


def _valuta(nodo, nomi, funzioni):
    op = nodo.op
    if op == "numero":
        return nodo.valore
    if op == "nome":
        return nomi[nodo.valore]
    parti = nodo.argomenti
    if op == "chiamata":
        valori = tuple(_valuta(a, nomi, funzioni) for a in parti)
        return _esegui(funzioni[nodo.valore], valori, funzioni)[0]
    primo = _valuta(parti[0], nomi, funzioni)
    if op == "se":
        return _valuta(parti[1] if primo else parti[2], nomi, funzioni)
    if op == "e":
        return primo and _valuta(parti[1], nomi, funzioni)
    if op == "o":
        return primo or _valuta(parti[1], nomi, funzioni)
    if op == "non":
        return not primo
    if op == "neg":
        return -primo
    return _BINARI[op](primo, _valuta(parti[1], nomi, funzioni))


_CORNICE = struct.Struct("<qqq8x")


def _sospese(funzione, n):
    """Conserva parametro, primo risultato e fase in una cornice per padre."""
    piano = funzione.sospese
    parametro, = funzione.parametri
    if not 0 <= n <= (2**63 - 1) // _CORNICE.size - 1:
        raise ValueError("controlla la misura e la memoria disponibile.")
    if not _valuta(funzione.richiede, {parametro: n}, {}):
        raise ValueError(f"controlla la precondizione di «{funzione.nome}».")
    try:
        pila = mmap.mmap(-1, (n + 1) * _CORNICE.size)
    except (MemoryError, OSError, OverflowError, ValueError) as errore:
        raise ValueError("memoria insufficiente per le chiamate sospese.") from errore
    with pila:
        cima = 0
        while True:
            nomi = {parametro: n}
            if not _valuta(piano.guardia, nomi, {}):
                _CORNICE.pack_into(pila, cima, n, 0, 0)
                cima += _CORNICE.size
                n -= piano.decrementi[0]
                continue
            valore = _valuta(piano.base, nomi, {})
            while cima:
                cima -= _CORNICE.size
                n, primo, fase = _CORNICE.unpack_from(pila, cima)
                if len(piano.decrementi) == 2 and not fase:
                    _CORNICE.pack_into(pila, cima, n, valore, 1)
                    cima += _CORNICE.size
                    n -= piano.decrementi[1]
                    break
                nomi = {parametro: n, "figlio1$": primo if fase else valore, "figlio2$": valore}
                valore = _valuta(piano.passo, nomi, {})
            else:
                return valore


def _esegui(funzione, valori, funzioni):
    if funzione.sospese is not None:
        return (_sospese(funzione, valori[0]),)
    calcolo = funzione.accumulazione or funzione
    if funzione.accumulazione is not None:
        valori = (*valori, calcolo.iniziale)
    while True:
        nomi = dict(zip(calcolo.parametri, valori))
        if not _valuta(funzione.richiede, nomi, funzioni):
            raise ValueError(f"controlla la rappresentazione e la precondizione di «{funzione.nome}».")
        corpo = calcolo.corpo
        if funzione.misura is not None:
            # Nel calcolo verificato il richiamo è sempre in coda. Calcola tutti
            # gli argomenti nel vecchio ambiente prima di riusare la pila.
            while corpo.op == "se":
                condizione, vero, falso = corpo.argomenti
                corpo = vero if _valuta(condizione, nomi, funzioni) else falso
            if corpo.op == "chiamata" and corpo.valore == funzione.nome:
                valori = tuple(_valuta(a, nomi, funzioni) for a in corpo.argomenti)
                continue
        return tuple(_valuta(parte, nomi, funzioni) for parte in (corpo, *funzione.componenti))


def interpreta(programma, lotti):
    """Conserva i risultati fino all'accettazione dell'ultima riga del lotto."""
    if programma.catena:
        raise ValueError("Per la lista serve il canale a lunghezza variabile.")
    funzioni = {f.nome: f for f in programma.funzioni}
    quanti = len(programma.parametri)
    ingresso = struct.Struct(f"<{quanti if programma.aggregati else 2}q")
    uscita = struct.Struct(f"<{1 + len(programma.componenti)}q")
    esito = bytearray()
    for lotto, dati in enumerate(lotti, 1):
        for indice, riga in enumerate(ingresso.iter_unpack(dati), 1):
            try:
                risultati = _esegui(programma, riga[:quanti], funzioni)
            except ValueError as errore:
                raise ValueError(f"Lotto {lotto}, riga {indice}: {errore}") from errore
            esito.extend(uscita.pack(*risultati))
    return esito

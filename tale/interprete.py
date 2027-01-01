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
        funzione = funzioni[nodo.valore]
        # Le dipendenze di un modulo verificato sono locali al suo sorgente.
        if funzione.funzioni:
            funzioni = {f.nome: f for f in funzione.funzioni}
        return _esegui(funzione, valori, funzioni)[0]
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


_ESITO = struct.Struct("<q")


def _sospese(funzione, valori):
    """La fase indica il figlio in esecuzione. Solo i precedenti hanno un esito."""
    spazio = funzione.sospese.cornice
    gruppo = funzione.sospese.gruppo or (funzione,)
    ingressi = {f.nome: f for f in gruppo}
    inizi = {}
    riprese = []
    for membro in gruppo:
        inizi[membro.nome] = len(riprese)
        parole = 0
        for fase, meta in enumerate(membro.sospese.destinazioni):
            riprese.append((membro, fase, parole))
            parole += len(ingressi[meta].tipi_uscita) if membro.sospese.passi else 1
    parametri = dict(zip(funzione.parametri, valori))
    delega = funzione.sospese.ingresso is not None
    if delega:
        if not _valuta(funzione.richiede, parametri, {}):
            raise ValueError(f"controlla la precondizione di «{funzione.nome}».")
        valori = tuple(_valuta(a, parametri, {}) for a in funzione.corpo.argomenti)
    # La fase in testa identifica il padre prima di scegliere quanti dati rileggere.
    firme = {f.nome: struct.Struct("<" + "q" * len(f.parametri)) for f in gruppo}
    n = valori[0]
    if gruppo[0].sospese.argomenti:
        nomi = dict(zip(gruppo[0].parametri, valori))
        n = _valuta(gruppo[0].misura, nomi, {})
    if not 0 <= n <= (2**63 - 1) // spazio - 1:
        raise ValueError("controlla la misura e la memoria disponibile.")
    if not delega and not _valuta(funzione.richiede, parametri, {}):
        raise ValueError(f"controlla la precondizione di «{funzione.nome}».")
    try:
        pila = mmap.mmap(-1, (n + 1) * spazio)
    except (MemoryError, OSError, OverflowError, ValueError) as errore:
        raise ValueError("memoria insufficiente per le chiamate sospese.") from errore
    with pila:
        cima = 0
        corrente = gruppo[0]
        while True:
            piano = corrente.sospese
            nomi = dict(zip(corrente.parametri, valori))
            fase = 0
            esito = None
            if _valuta(piano.guardia, nomi, {}):
                esito = tuple(_valuta(nodo, nomi, {}) for nodo in (piano.basi or (piano.base,)))

            while True:
                if esito is not None:
                    if not cima:
                        return esito
                    cima -= spazio
                    ripresa, = _ESITO.unpack_from(pila, cima)
                    corrente, fase, precedenti = riprese[ripresa]
                    padre = firme[corrente.nome]
                    valori = padre.unpack_from(pila, cima + 8)
                    piano = corrente.sospese
                    nomi = dict(zip(corrente.parametri, valori))
                    esiti = cima + 8 + padre.size
                    for i in range(precedenti):
                        nomi[f"figlio{i + 1}$"], = _ESITO.unpack_from(pila, esiti + i * 8)
                    for i, parola in enumerate(esito, precedenti + 1):
                        nomi[f"figlio{i}$"] = parola
                    fase += 1
                    if fase == len(piano.destinazioni):
                        esito = tuple(_valuta(nodo, nomi, {}) for nodo in (piano.passi or (piano.passo,)))
                        continue
                    for i, parola in enumerate(esito, precedenti):
                        _ESITO.pack_into(pila, esiti + i * 8, parola)

                # Anche un ramo inattivo torna alla stessa fase del padre.
                _ESITO.pack_into(pila, cima, inizi[corrente.nome] + fase)
                firme[corrente.nome].pack_into(pila, cima + 8, *valori)
                cima += spazio
                condizione = piano.condizioni[fase] if piano.condizioni else None
                if condizione is None or _valuta(condizione, nomi, {}):
                    break
                esito = (0,) * len(ingressi[piano.destinazioni[fase]].tipi_uscita)

            # Soltanto una visita attiva valuta gli argomenti.
            if piano.argomenti:
                valori = tuple(_valuta(a, nomi, {}) for a in piano.argomenti[fase])
            else:
                valori = (valori[0] - piano.decrementi[fase],)
                if piano.secondi:
                    valori = (*valori, _valuta(piano.secondi[fase], nomi, {}))
            corrente = ingressi[piano.destinazioni[fase]]


def _esegui(funzione, valori, funzioni):
    if funzione.sospese is not None:
        return _sospese(funzione, valori)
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
    ingresso = struct.Struct(f"<{quanti if programma.aggregati else max(2, quanti)}q")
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

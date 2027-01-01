# SPDX-License-Identifier: Apache-2.0
"""Passi del lettore per espressioni e contratti della grammatica moderna."""

from itertools import product


FASI = tuple(product(range(5), range(-1, 6), range(7), range(2)))
_CLAUSOLE = {"richiede": 1, "diminuisce": 2, "garantisce": 3, "dimostra": 4}


def decidi(canale, fase, simbolo, minimo=0, oltre=0):
    """Confronta anche lo stato futuro prima di consumare la parola."""
    if fase == 0:
        attesa = (int(not oltre and simbolo >= minimo), 0)
    elif fase == 1 and simbolo in (1, 2):
        attesa = (simbolo + 1, simbolo)
    elif simbolo == 3 and fase < 4:
        attesa = (4, 3)
    elif fase >= 3 and simbolo == 4:
        attesa = (5, 4)
    else:
        attesa = (6 if fase < 3 else 0, fase)
    if canale is None:
        return attesa
    risposta = canale(fase, simbolo, minimo, oltre)
    if risposta != attesa:
        raise ValueError(f"La risposta di «fasi» non coincide con il primo avvio: {fase}, {simbolo}.")
    return risposta


def contratto(lettore, riunisci=None, codominio=None):
    """Mantiene il punto di riduzione dei requisiti, anche su testo errato."""
    from .modello import _errore

    requisiti, garanzie, passi = [], [], []
    misura = None
    fase = 1
    while True:
        simbolo = _CLAUSOLE.get(lettore.attuale.testo, 0)
        azione, prossima = decidi(lettore.fasi, fase, simbolo)
        # Una proprietà assente o una congiunzione conta nel limite dei nodi
        # prima che il lettore possa segnalare la prima garanzia mancante.
        if fase < 3 and azione not in (2, 3):
            if riunisci is not None:
                requisiti = riunisci(requisiti)
            if codominio is not None:
                # La firma fornisce la prima garanzia prima delle clausole scritte.
                _, fase = decidi(lettore.fasi, fase, 3)
                garanzie.append(codominio)
                continue
        if azione == 6:
            _errore(lettore.attuale, "serve almeno una clausola «garantisce».")
        if azione == 0:
            return requisiti, misura, garanzie, passi
        lettore.avanza()
        blocco = lettore.blocco()
        if azione == 2:
            requisiti.append(blocco)
        elif azione == 3:
            misura = blocco
        elif azione == 4:
            garanzie.append(blocco)
        else:
            passi.append(blocco)
        fase = prossima

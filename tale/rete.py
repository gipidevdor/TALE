# SPDX-License-Identifier: Apache-2.0
"""Riduzione costruttiva di un corpo TALE a una convoluzione con rettifica."""

import json
from struct import iter_unpack


_ZERO = (0, 0, 0)


def _differenza(primo, secondo):
    return tuple(x - y for x, y in zip(primo, secondo))


def _affine(nodo, nomi):
    """Ogni terna (a, b, c) denota a*x + b*y + c sugli interi matematici."""
    if nodo.op == "numero":
        return 0, 0, nodo.valore
    if nodo.op == "nome" and nodo.valore in nomi:
        return nomi[nodo.valore]
    if nodo.op == "neg":
        return _differenza(_ZERO, _affine(nodo.argomenti[0], nomi))
    if nodo.op in ("+", "-", "*"):
        primo, secondo = (_affine(figlio, nomi) for figlio in nodo.argomenti)
        if nodo.op == "+":
            return tuple(x + y for x, y in zip(primo, secondo))
        if nodo.op == "-":
            return _differenza(primo, secondo)
        if primo[:2] == (0, 0):
            return tuple(primo[2] * x for x in secondo)
        if secondo[:2] == (0, 0):
            return tuple(secondo[2] * x for x in primo)
    raise ValueError("Il calcolo neurale richiede un’espressione affine senza chiamate.")


def _rettifica(programma):
    corpo = programma.corpo
    if programma.sequenza:
        if (corpo.op != "chiamata" or len(programma.funzioni) != 1
                or any(dato.op != "nome" for dato in corpo.argomenti)
                or tuple(dato.valore for dato in corpo.argomenti) != programma.parametri):
            raise ValueError("La sequenza deve passare direttamente i parametri nello stesso ordine.")
        privata = programma.funzioni[0]
        if (privata.nome != corpo.valore or privata.sequenza
                or len(privata.parametri) != len(programma.parametri)):
            raise ValueError("La funzione applicata alla sequenza deve essere scalare e locale.")
        programma = privata
        corpo = programma.corpo
    if programma.funzioni or corpo.op != "se" or len(programma.parametri) not in (1, 2):
        raise ValueError("Serve una funzione isolata che scelga fra un calcolo affine e zero.")
    nomi = dict(zip(programma.parametri, ((1, 0, 0), (0, 1, 0))))
    confronto, vero, falso = corpo.argomenti
    if confronto.op not in ("<", ">", "<=", ">="):
        raise ValueError("Serve un confronto d’ordine per la rettifica neurale.")
    sinistro, destro = (_affine(figlio, nomi) for figlio in confronto.argomenti)
    positivo = _differenza(sinistro, destro)
    if confronto.op in ("<", "<="):
        positivo = _differenza(_ZERO, positivo)
    # Sul confine entrambe le alternative danno zero, anche con <= e >=.
    valore, alternativa = _affine(vero, nomi), _affine(falso, nomi)
    if valore == _ZERO:
        valore, alternativa = alternativa, valore
        positivo = _differenza(_ZERO, positivo)
    if alternativa != _ZERO or valore != positivo:
        raise ValueError("La scelta non corrisponde al massimo fra zero e il calcolo affine.")
    return valore


def configurazione(programma, dati: bytes) -> bytes:
    """Dopo verifica del contratto e degli ingressi, controlla l'esattezza in FP16.

    Tutti gli interi fra -2048 e 2048 hanno rappresentazione esatta. La somma
    dei moduli limita anche ciascun prodotto e ogni somma parziale, qualunque
    sia l'ordine di accumulo. La rettifica seleziona il valore oppure zero.
    """
    a, b, c = _rettifica(programma)
    if max(abs(a), abs(b), abs(c)) > 2048:
        raise ValueError("Un coefficiente supera il limite esatto di 2048 in modulo.")
    if not dati or len(dati) % 16 or len(dati) > 16 * 1048576:
        raise ValueError("Il lotto neurale richiede da 1 a 1048576 coppie complete.")
    singolo = len(programma.parametri) == 1
    for indice, (x, y) in enumerate(iter_unpack("<qq", dati), 1):
        if singolo and y != 0:
            raise ValueError(f"Coppia {indice}: il secondo ingresso deve valere zero.")
        if abs(x) > 2048 or abs(y) > 2048 or abs(a * x) + abs(b * y) + abs(c) > 2048:
            raise ValueError(f"Coppia {indice}: superato il limite esatto di 2048 in modulo.")
    return json.dumps({"a": a, "b": b, "c": c}, separators=(",", ":")).encode("utf-8")

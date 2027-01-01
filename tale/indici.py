# SPDX-License-Identifier: Apache-2.0
"""Specializzazione degli indici interi sui valori ammessi dal contratto."""

from operator import add, mul, neg, sub
from typing import Optional

from .modello import Errore, Nodo, _errore


_CALCOLI = {"neg": neg, "+": add, "-": sub, "*": mul}
_INVERSO = {"=": "=", "<": ">", "<=": ">=", ">": "<", ">=": "<="}


class Parametro(Exception):
    """Il chiamante deve ancora scegliere un valore per questo ingresso."""

    def __init__(self, nodo):
        super().__init__(nodo.valore)
        self.nodo = nodo


def calcola(nodo: Nodo, assegnati: dict[str, int]) -> int:
    """Controlla ogni passaggio prima che la riduzione possa cancellarlo."""
    if nodo.op == "numero":
        valore = nodo.valore
    elif nodo.op == "nome":
        if nodo.valore not in assegnati:
            raise Parametro(nodo)
        valore = assegnati[nodo.valore]
    elif nodo.op in _CALCOLI:
        valori = [calcola(figlio, assegnati) for figlio in nodo.argomenti]
        valore = _CALCOLI[nodo.op](*valori)
    else:
        _errore(nodo, "per un indice usa interi, somma, differenza, prodotto o cambio di segno.")
    if not -(1 << 63) <= valore < 1 << 63:
        _errore(nodo, "il calcolo dell’indice supera i 64 bit.")
    return valore


def valori_ammessi(richiede: Nodo, nome: str) -> Optional[range]:
    """Interseca i limiti diretti. La prova di copertura spetta al verificatore."""
    minimo = massimo = None
    clausole = [richiede]
    while clausole:
        clausola = clausole.pop()
        op = clausola.op
        if op == "e":
            clausole.extend(clausola.argomenti)
            continue
        if op not in _INVERSO:
            continue
        dato, limite = clausola.argomenti
        if dato.op != "nome" or dato.valore != nome:
            if limite.op != "nome" or limite.valore != nome:
                continue
            op = _INVERSO[op]
            limite = dato
        try:
            estremo = calcola(limite, {})
        except (Parametro, Errore):
            # Il contratto conserva comunque le proprie prove aritmetiche.
            continue
        if op in (">", ">=", "="):
            basso = estremo + int(op == ">")
            minimo = basso if minimo is None else max(minimo, basso)
        if op in ("<", "<=", "="):
            alto = estremo - int(op == "<")
            massimo = alto if massimo is None else min(massimo, alto)
    if minimo is None or massimo is None:
        return None
    return range(minimo, massimo + 1)

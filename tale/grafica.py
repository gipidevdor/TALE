# SPDX-License-Identifier: Apache-2.0
"""Dalle espressioni tipate a una griglia di interi indipendenti in Metal."""

from .modello import Programma


_OPERATORI = {"=": "==", "!=": "!=", ">": ">", "<": "<", ">=": ">=", "<=": "<=",
              "e": "&&", "o": "||", "+": "+", "-": "-", "*": "*"}


def _espressione(nodo, nomi, funzioni):
    # Nessun identificatore del sorgente viene interpolato nel codice Metal.
    op = nodo.op
    if op == "numero":
        return f"as_type<long>({nodo.valore % (1 << 64)}ul)"
    if op == "nome":
        return nomi[nodo.valore]
    figli = [_espressione(f, nomi, funzioni) for f in nodo.argomenti]
    if op == "chiamata":
        return f"{funzioni[nodo.valore]}({', '.join(figli)})"
    if op == "se":
        return f"({figli[0]} ? {figli[1]} : {figli[2]})"
    if op == "non":
        return f"(!{figli[0]})"
    if op == "neg":
        return f"as_type<long>(0ul - as_type<ulong>({figli[0]}))"
    if op in ("+", "-", "*"):
        # Gli obblighi assicurano la rappresentabilità sul percorso eseguito.
        # Il passaggio senza segno esclude traboccamenti indefiniti in Metal.
        return f"as_type<long>(as_type<ulong>({figli[0]}) {op} as_type<ulong>({figli[1]}))"
    return f"({figli[0]} {_OPERATORI[op]} {figli[1]})"


def nucleo(programma: Programma) -> bytes:
    """Solo per ingressi già ammessi dalla precondizione nativa."""
    righe = ["#include <metal_stdlib>", "using namespace metal;"]
    nomi = {}
    for indice, funzione in enumerate((*programma.funzioni, programma)):
        nome = f"f{indice}"
        parametri = dict(zip(funzione.parametri, ("x", "y")))
        firma = ", ".join(f"long {p}" for p in parametri.values())
        corpo = _espressione(funzione.corpo, parametri, nomi)
        righe.append(f"inline long {nome}({firma}) {{ return {corpo}; }}")
        nomi[funzione.nome] = nome
    argomenti = "dati[i].x" if len(programma.parametri) == 1 else "dati[i].x, dati[i].y"
    righe.extend([
        "kernel void calcola(device const long2* dati [[buffer(0)]],",
        "                    device long* risultati [[buffer(1)]],",
        "                    uint i [[thread_position_in_grid]]) {",
        f"    risultati[i] = {nomi[programma.nome]}({argomenti});",
        "}",
    ])
    return "\n".join(righe).encode("ascii")

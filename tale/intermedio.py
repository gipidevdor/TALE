# SPDX-License-Identifier: Apache-2.0
"""Dall’espressione tipata alle operazioni scalari su registri virtuali."""

from struct import Struct
from typing import NamedTuple

from .arena import CODICI


class Passo(NamedTuple):
    """Il posto nel piano, a partire da 1, è la destinazione del valore."""
    op: str
    argomenti: tuple[int, ...]
    valore: object


class _Evento(NamedTuple):
    op: str
    figli: tuple[int, ...]
    valore: object
    diretto: bool
    confronto: bool


# Protocollo di compilatore/operazioni.tale, indipendente dalle parole ARM64.
_RICHIESTA = Struct("<7q")
_RISPOSTA = Struct("<5q")
_OPERAZIONI = (None, "numero", "nome", "neg", "non", "+", "-", "*", "prodotto_diretto",
               "confronto", "confronto_diretto", "se", "scelta_diretta", "e", "o",
               "chiamata", "chiamata_diretta")
_CODICI = {nome: indice for indice, nome in enumerate(_OPERAZIONI)}
_CONFRONTI = {"=", "!=", "<", ">", "<=", ">="}


def _operazione(op, figli, diretto, confronto):
    """Regole del primo avvio. Il lettore le riapplica per escludere passi spuri."""
    if op in _CONFRONTI:
        return "confronto_diretto" if diretto else "confronto"
    if op == "*" and diretto:
        return "prodotto_diretto"
    if op == "se" and diretto and confronto:
        return "scelta_diretta"
    if op == "chiamata" and len(figli) == 2 and diretto:
        return "chiamata_diretta"
    return op


def _archi(op, figli):
    """Per una chiamata di arità estesa i riferimenti ulteriori restano nel lotto."""
    primo = figli[0] if figli else 0
    secondo = figli[1] if len(figli) > 1 else 0
    if op == "chiamata":
        return primo, secondo, len(figli)
    return primo, secondo, figli[2] if op == "se" else 0


def abbassa(nodo, registri, esegui=None):
    """Un passo per occorrenza in postordine, con radice nell’ultima posizione.

    Gli operandi di «se», «e» e «o» indicano rami da raggiungere soltanto
    sul percorso scelto. Ogni espressione ha una propria numerazione.
    """
    eventi = []

    def visita(dato):
        op = dato.op
        figli = tuple(visita(figlio) for figlio in dato.argomenti)
        # Una firma estesa legge gli argomenti da memoria. Una scelta
        # diretta richiede entrambi i valori disponibili prima della guardia.
        valori = figli[1:] if op == "se" else figli
        diretto = bool(registri and valori) and all(
            eventi[i - 1].op == "nome" and eventi[i - 1].valore in registri for i in valori)
        confronto = False
        if op == "se":
            guardia = eventi[figli[0] - 1]
            confronto = guardia.op in _CONFRONTI and guardia.diretto
        valore = op if op in _CONFRONTI else dato.valore
        eventi.append(_Evento(op, figli, valore, diretto, confronto))
        return len(eventi)

    visita(nodo)
    if esegui is None:
        return tuple(Passo(_operazione(op, figli, diretto, confronto), figli, valore)
                     for op, figli, valore, diretto, confronto in eventi)

    # Il nucleo riceve un solo lotto. I nomi e le costanti non dipendono
    # dalla scelta delle operazioni e restano nella tabella locale.
    richiesta = bytearray(len(eventi) * _RICHIESTA.size)
    for i, (op, figli, _, diretto, confronto) in enumerate(eventi):
        _RICHIESTA.pack_into(richiesta, i * _RICHIESTA.size, CODICI[op], i + 1,
                             *_archi(op, figli), diretto, confronto)
    risposta = esegui(bytes(richiesta))
    if len(risposta) != len(eventi) * _RISPOSTA.size:
        raise ValueError("Lunghezza errata del piano intermedio.")

    passi = []
    for indice, riga in enumerate(_RISPOSTA.iter_unpack(risposta), 1):
        codice, destinazione, sx, dx, terzo = riga
        op, figli, valore, diretto, confronto = eventi[indice - 1]
        if destinazione != indice or (sx, dx, terzo) != _archi(op, figli):
            raise ValueError(f"Destinazione o operandi incoerenti al passo intermedio {indice}.")
        if codice != _CODICI[_operazione(op, figli, diretto, confronto)]:
            raise ValueError(f"Operazione incoerente al passo intermedio {indice}.")
        if op == "chiamata":
            operandi = (sx,) if terzo == 1 else (sx, dx) + figli[2:]
        else:
            operandi = (sx, dx, terzo)[:len(figli)]
        passi.append(Passo(_OPERAZIONI[codice], operandi, valore))
    return tuple(passi)

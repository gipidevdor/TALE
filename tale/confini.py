# SPDX-License-Identifier: Apache-2.0
"""Traduce fra le parole del lettore e le celle di compilatore/confini.tale."""

from struct import Struct


_CELLA = Struct("<4q")
_SEGNI = {"{": 1, "}": 2}


def confini(parole, esegui):
    """Associa a ogni graffa aperta la sua chiusura o None, esclusa la sentinella."""
    n = len(parole) - 1
    if n == 0:
        return {}
    if not 1 <= n <= 65536:
        raise ValueError("Il nastro dei confini richiede da 1 a 65536 parole.")

    richiesta = bytearray((n + 1) * _CELLA.size)
    _CELLA.pack_into(richiesta, 0, n, 0, 0, 0)
    for indice in range(n):
        segno = _SEGNI.get(parole[indice].testo, 0)
        if segno:
            _CELLA.pack_into(richiesta, (indice + 1) * _CELLA.size, segno, 0, 0, 0)

    risposta = esegui(bytes(richiesta))
    if len(risposta) != len(richiesta):
        raise ValueError("Risposta di «confini» di lunghezza errata.")
    celle = _CELLA.iter_unpack(risposta)
    intestazione = next(celle)
    coppie = {}
    pila = []
    # Verifica i collegamenti indicati dal nastro nell'ordine del sorgente.
    # Ogni chiusura deve essere quella promessa dall'apertura più interna.
    for indice, (prima, dopo, fine, riserva) in enumerate(celle):
        segno = parole[indice].testo
        if prima != len(pila) or riserva or (fine and segno != "{"):
            raise ValueError("Cella dei confini incoerente con il sorgente.")
        if segno == "{":
            pila.append(indice)
            coppie[indice] = fine - 1 if fine else None
        elif segno == "}" and pila:
            if coppie[pila.pop()] != indice:
                raise ValueError("Chiusura dei confini diversa dal sorgente.")
        if dopo != len(pila):
            raise ValueError("Profondità dei confini incoerente con il sorgente.")
    if intestazione != (n, len(pila), 0, 0) or any(coppie[aperta] is not None for aperta in pila):
        raise ValueError("Fine dei confini incoerente con il sorgente.")
    return coppie

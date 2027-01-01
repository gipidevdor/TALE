# SPDX-License-Identifier: Apache-2.0
"""Scelta del riferimento e ammissibilità di un nome nella stessa tabella."""

from itertools import product

from .lettura import Ruolo


RUOLI = tuple(product((0, 1), repeat=8))


def classifica(canale, nome, tipo, generica, costante, legame, predicato, parametro,
               identificatore, riservata):
    # La dichiarazione guarda anche un predicato nascosto da un legame.
    if tipo:
        ruolo = Ruolo.TIPO
    elif generica:
        ruolo = Ruolo.GENERICA
    elif costante:
        ruolo = Ruolo.COSTANTE
    elif legame and not parametro:
        ruolo = Ruolo.LEGAME
    elif predicato:
        ruolo = Ruolo.PREDICATO
    elif parametro:
        ruolo = Ruolo.PARAMETRO
    else:
        ruolo = Ruolo.LIBERO
    if predicato:
        errore = 1
    elif costante:
        errore = 2
    elif not identificatore or riservata:
        errore = 3
    else:
        errore = 0
    if canale is None:
        return ruolo, errore
    risposta = canale(tipo, generica, costante, legame, predicato, parametro,
                      identificatore, riservata)
    if risposta != (ruolo, errore):
        raise ValueError(f"La risposta di ruoli per «{nome}» è diversa dal primo avvio.")
    return Ruolo(risposta[0]), risposta[1]

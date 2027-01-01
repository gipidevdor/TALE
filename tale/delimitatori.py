# SPDX-License-Identifier: Apache-2.0
"""Passo del lettore e precedenza delle diagnosi prima del consumo."""

from itertools import product


ACCETTA, ESIGI, AVANZA = range(3)

# Occorre distinguere solo l'uguaglianza. Una grafia non vuota ha codice
# locale 1, quella attesa ha codice 2 se diversa. Zero indica la fine.
DELIMITATORI = tuple(product(range(2), (1, 2), range(3), range(2), range(2), range(2)))


def transizione(canale, letto, atteso, obbligo, fuori_costante=False, fuori_legame=False):
    """Confronta passo ed errore sulla grafia completa prima di muovere il lettore."""
    if obbligo != AVANZA and (not letto or letto != atteso):
        esito = 0, obbligo
    elif fuori_costante:
        esito = 0, 2
    elif fuori_legame:
        esito = 0, 3
    elif not letto:
        esito = 0, 4
    else:
        esito = 1, 0
    if canale is None:
        return esito
    codice = 1 if obbligo == AVANZA or letto == atteso else 2
    risposta = canale(int(bool(letto)), codice, obbligo, int(not letto),
                      int(fuori_costante), int(fuori_legame))
    if risposta != esito:
        raise ValueError("La risposta di delimitatori è diversa dal primo avvio.")
    return risposta

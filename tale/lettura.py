# SPDX-License-Identifier: Apache-2.0
"""Azioni del lettore fra il primo avvio e la compilazione nativa."""

from enum import IntEnum
from itertools import product


class Azione(IntEnum):
    ERRORE = 0
    GRUPPO = 1
    RIPETI = 2
    ESAMINA = 3
    SE = 4
    NON = 5
    NEGA = 6
    NUMERO = 7
    NEGATIVO = 8
    NOME = 9
    CHIAMATA = 10
    COSTANTE = 11
    LEGAME = 12
    VERO = 13
    FALSO = 14
    PREDICATO = 15
    TIPO = 16
    ISTANZA = 17
    CHIAMA_COSTANTE = 18
    CHIAMA_LEGAME = 19
    MANCA_ARGOMENTO = 20
    VARIANTE = 21
    STRUTTURA = 22


class Ruolo(IntEnum):
    LIBERO = 0
    PARAMETRO = 1
    COSTANTE = 2
    LEGAME = 3
    PREDICATO = 4
    TIPO = 5
    GENERICA = 6


# La grammatica del primo avvio lavora sulla grafia completa. Il canale
# nativo usa il numero del vocabolario in avvio.tale e sei classi lessicali.
_INIZI = {"(": (Azione.GRUPPO, 0), "ripeti": (Azione.RIPETI, 0),
          "esamina": (Azione.ESAMINA, 0), "se": (Azione.SE, 6), "non": (Azione.NON, 3)}
_RIFERIMENTI = {
    Ruolo.LIBERO: (Azione.NOME, Azione.CHIAMATA),
    Ruolo.PARAMETRO: (Azione.NOME, Azione.CHIAMATA),
    Ruolo.COSTANTE: (Azione.COSTANTE, Azione.CHIAMA_COSTANTE),
    Ruolo.LEGAME: (Azione.LEGAME, Azione.CHIAMA_LEGAME),
    Ruolo.PREDICATO: (Azione.MANCA_ARGOMENTO, Azione.PREDICATO),
    Ruolo.TIPO: (Azione.TIPO, Azione.TIPO),
    Ruolo.GENERICA: (Azione.ISTANZA, Azione.ISTANZA),
}


# Il primo indice varia più lentamente, come nelle righe del lotto nativo.
ATOMI = tuple(product(range(54), Ruolo, range(3)))


def scegli(canale, testo, codice, ruolo=Ruolo.LIBERO, seguito=0):
    """Confronta anche il livello prima di scendere nell'operando."""
    if testo == "-":
        atteso = (Azione.NEGATIVO, 0) if seguito == 2 else (Azione.NEGA, 6)
    elif codice == 50:
        atteso = Azione.NUMERO, 0
    elif codice == 51 or testo in ("vero", "falso", "risultato"):
        azione = _RIFERIMENTI[ruolo][seguito == 1]
        if ruolo == Ruolo.LIBERO and seguito != 1:
            if testo == "vero":
                azione = Azione.VERO
            elif testo == "falso":
                azione = Azione.FALSO
        atteso = azione, 0
    elif ruolo == Ruolo.TIPO and testo in (".", "{"):
        atteso = (Azione.VARIANTE if testo == "." else Azione.STRUTTURA), 0
    else:
        atteso = _INIZI.get(testo, (Azione.ERRORE, 0))
    if canale is None:
        return atteso
    risposta = canale(codice, ruolo, seguito)
    if risposta != atteso:
        raise ValueError(f"La risposta di atomi per «{testo}» è diversa dal primo avvio.")
    return Azione(risposta[0]), risposta[1]


class Forma(IntEnum):
    VERO = 1
    FALSO = 2
    DOMINIO = 3
    CONGIUNZIONE = 4
    CASO = 5
    PASSO = 6
    GARANZIA = 7


# Gli indici 1..4 sono locali alla riduzione. Il primo nodo diventa
# accessibile come -1 soltanto dopo la verifica di entrambi i record.
_LOGICO = (1, 0, 0, 0, 61, -1, -1, 0)
_SCHEMI = {
    Forma.VERO: _LOGICO,
    Forma.FALSO: (1, 0, 0, 0, 33, -1, -1, 0),
    Forma.DOMINIO: _LOGICO,
    Forma.CONGIUNZIONE: (101, 1, 2, 0, 0, 0, 0, 0),
    Forma.CASO: (61, 1, 2, 0, 63, -1, 3, 4),
    Forma.PASSO: (2, 1, 0, 0, 0, 0, 0, 0),
    Forma.GARANZIA: (110, 1, 0, 0, 111, -1, 2, 0),
}
_OPERAZIONI = {1: "numero", 2: "chiamata", 61: "=", 33: "!=", 101: "e",
               63: "se", 110: "non", 111: "o"}


def _indici(numero):
    return tuple(range(1, numero + 1)) + (0,) * (4 - numero)


# I riferimenti sono sempre posizioni locali consecutive, anche quando
# due posizioni contengono lo stesso figlio o la stessa origine.
IMPLICITI = tuple((forma, *_indici(numero)) for forma, numero in zip(Forma, (0, 0, 0, 2, 4, 1, 2)))


def implicito(canale, crea, origine, forma, *figli, nome=None):
    """Collega i figli in postordine, conservando la condivisione dello zero."""
    dati = _SCHEMI[forma]
    if canale is not None:
        risposta = canale(forma, *_indici(len(figli)))
        if risposta != dati:
            raise ValueError(f"I nodi impliciti della forma {forma.value} non coincidono con il primo avvio.")
        dati = risposta
    riferimenti = [None, *figli]
    for codice, a, b, c in (dati[:4], dati[4:]):
        if not codice:
            break
        argomenti = [riferimenti[i] for i in (a, b, c) if i]
        valore = 0 if codice == 1 else nome
        riferimenti.append(crea(origine, _OPERAZIONI[codice], *argomenti, valore=valore))
    return riferimenti[-1]

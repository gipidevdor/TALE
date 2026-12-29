# SPDX-License-Identifier: Apache-2.0
"""Riduzione postfissa ARM64 con pila di coppie (valore, numero di nodi)."""

from .alberi import MASSIMO_NODI, _NODI, _DATI, _FIGLI, _MISURE
from .nativo import (_Codice, _EQ, _NE, _HS, _LO, _HI, _LT, _leggi, _scrivi,
                     _macho, _espressione, _errore)
from .riscontro import testo_immagine


def _riserva(c):
    # La quantità è già validata. Conserviamo l’intervallo [x27,x28)
    # e il puntatore x25 alla prima cella libera. La pila di SP è separata.
    c.costante(0, 0)
    c.emetti(0x91000701)  # add x1, x24, 1
    c.emetti(0xD37CEC21)  # lsl x1, x1, 4
    c.costante(2, 3)      # PROT_READ | PROT_WRITE
    c.costante(3, 0x1002)  # MAP_ANON | MAP_PRIVATE
    c.emetti(0x92800004)  # movn x4, 0
    c.costante(5, 0)
    c.costante(16, 197)   # mmap
    c.emetti(0xD4001001)
    c.salta("ingresso", _HS)
    c.emetti(0xAA0003FB)  # mov x27, x0
    c.emetti(0xAA0003F9)  # mov x25, x0
    c.emetti(0x91000701)  # add x1, x24, 1
    c.emetti(0xAB01137C)  # adds x28, x27, x1, lsl 4
    c.salta("ingresso", _HS)


def prepara_albero(albero, seleziona=None):
    from .riscontro_alberi import controlla_albero

    c = _Codice(seleziona)

    def calcolo(espressione, registri):
        c.registri = registri
        _espressione(c, espressione)

    # La prima parola dichiara il numero di nodi interni. Dopo il
    # prefisso x24 conta i nodi da ridurre, x19 distingue dato e indice.
    c.emetti(0x92800018)  # movn x24, 0
    _leggi(c, 1, catena=True)
    c.emetti(0xF100031F)  # cmp x24, 0
    c.salta("prefisso", _LT)
    if albero.con_foglia:
        c.emetti(0xF1000A7F)  # cmp x19, 2
        c.salta("foglia", _EQ)
    if albero.con_dato:
        c.emetti(0xF100027F)  # cmp x19, 0
        c.salta("riduci", _NE)
    c.emetti(0xF100015F)  # cmp x10, 0
    c.salta("vuoto", _EQ)
    c.emetti(0xF100055F)  # cmp x10, 1
    c.salta("ingresso", _NE)
    if albero.con_dato:
        c.costante(19, 1)
        c.salta("prossimo")
    else:
        c.salta("riduci")

    c.marca("prefisso")
    c.costante(0, MASSIMO_NODI)
    c.emetti(0xEB00015F)  # cmp x10, x0 senza segno, esclude anche i negativi
    c.salta("ingresso", _HI)
    c.emetti(0xAA0A03F3)  # mov x19, x10
    c.emetti(0xAA1303F8)  # mov x24, x19
    calcolo(albero.requisito, {_NODI: 19})
    c.emetti(0xF100001F)
    c.salta("requisito", _EQ)
    _riserva(c)
    c.salta("indice")

    c.marca("vuoto")
    c.emetti(0xEB1C033F)  # cmp x25, x28
    c.salta("ingresso", _HS)
    if albero.con_foglia:
        c.costante(19, 2)
        c.salta("prossimo")
        c.marca("foglia")
    c.costante(19, 0)
    calcolo(albero.base, {_NODI: 19, _DATI: 10} if albero.con_foglia else {_NODI: 19})
    c.costante(14, 0)
    c.salta("deposita")

    c.marca("riduci")
    c.emetti(0xF1000718)  # subs x24, x24, 1
    c.salta("ingresso", _LO)
    c.emetti(0xCB1B0320)  # sub x0, x25, x27
    c.emetti(0xF100801F)  # cmp x0, 32
    c.salta("ingresso", _LO)
    c.emetti(0xD1008339)  # sub x25, x25, 32
    c.emetti(0xA9403333)  # ldp x19, x12, [x25]
    c.emetti(0xA9413735)  # ldp x21, x13, [x25, 16]
    c.emetti(0x8B0D018E)  # add x14, x12, x13
    c.emetti(0x910005CE)  # add x14, x14, 1
    calcolo(albero.passo, {_FIGLI[0]: 19, _FIGLI[1]: 21, _DATI: 10,
                           _MISURE[0]: 12, _MISURE[1]: 13, _NODI: 14})
    c.marca("deposita")
    c.emetti(0xA8813B20)  # stp x0, x14, [x25], 16
    c.marca("indice")
    c.costante(19, 0)
    c.emetti(0xAB1A02FF)  # cmn x23, x26
    c.salta("radice", _EQ)
    c.marca("prossimo")
    c.emetti(0xAB1A02FF)
    c.salta("ingresso", _EQ)
    c.emetti(0xF10002FF)
    c.salta("argomento", _NE)
    c.salta("prepara")

    c.marca("radice")
    c.emetti(0xF100031F)  # cmp x24, 0
    c.salta("ingresso", _NE)
    c.emetti(0xCB1B0321)  # sub x1, x25, x27
    c.emetti(0xF100403F)  # cmp x1, 16
    c.salta("ingresso", _NE)
    c.emetti(0xF9400373)  # ldr x19, [x27]
    c.emetti(0xAA1B03E0)  # mov x0, x27
    c.emetti(0xCB1B0381)  # sub x1, x28, x27
    c.costante(16, 73)    # munmap
    c.emetti(0xD4001001)
    c.salta("ingresso", _HS)
    c.emetti(0xAA1303E0)  # mov x0, x19
    _scrivi(c, False)
    _errore(c, "ingresso", "Controlla la forma dell’albero e la memoria disponibile.")
    _errore(c, "requisito", "L’ingresso non soddisfa la precondizione.")
    _errore(c, "limite", "Il calcolo supera i limiti di un intero.")
    _errore(c, "uscita", "Non riesco a scrivere il risultato.")
    codice = c.completa()
    immagine = _macho(codice)
    testo = testo_immagine(immagine)
    if testo != codice:
        raise ValueError("Testo Mach-O incoerente con le istruzioni emesse.")
    return immagine, controlla_albero(testo, albero)

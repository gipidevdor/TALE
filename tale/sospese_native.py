# SPDX-License-Identifier: Apache-2.0
"""Passi ricorsivi sospesi in un’area privata, con ritorno per stato."""

from .nativo import (_Codice, _EQ, _NE, _HI, _HS, _LO, _leggi, _scrivi,
                     _macho, _espressione, _errore)
from .riscontro import testo_immagine


def _riserva(c):
    # x24 è la lunghezza in byte. Il limite sul parametro esclude il
    # riavvolgimento di (n + 1) * 32 e il cambio del segno del prodotto.
    c.emetti(0x91000678)  # add x24, x19, 1
    c.emetti(0xD37BEB18)  # lsl x24, x24, 5
    c.costante(0, 0)
    c.emetti(0xAA1803E1)  # mov x1, x24
    c.costante(2, 3)      # PROT_READ | PROT_WRITE
    c.costante(3, 0x1002)  # MAP_ANON | MAP_PRIVATE
    c.emetti(0x92800004)  # movn x4, 0
    c.costante(5, 0)
    c.costante(16, 197)   # mmap
    c.emetti(0xD4001001)
    c.salta("ingresso", _HS)
    c.emetti(0xAA0003FB)  # mov x27, x0
    c.emetti(0xAA0003F9)  # mov x25, x0
    c.emetti(0xAB18037C)  # adds x28, x27, x24
    c.salta("ingresso", _HS)


def _scendi(c, decremento):
    # La misura diminuisce nel dominio dimostrato. LO blocca la discesa
    # se la sottrazione ha prodotto un prestito.
    c.costante(0, decremento)
    c.emetti(0xEB000273)  # subs x19, x19, x0
    c.salta("ingresso", _LO)
    c.salta("visita")


def prepara_sospese(programma, seleziona=None):
    from .riscontro_sospese import controlla_sospese

    piano = programma.sospese
    if piano.cornice != 32 or len(piano.decrementi) not in (1, 2):
        raise ValueError("Serve una cornice di 32 byte con uno o due figli.")
    c = _Codice(seleziona)
    parametro, = programma.parametri
    c.registri = {parametro: 19}
    _leggi(c, 1)
    c.costante(0, (1 << 58) - 2)
    c.emetti(0xEB00027F)  # cmp x19, x0 senza segno: esclude i negativi
    c.salta("ingresso", _HI)
    _espressione(c, programma.richiede)
    c.emetti(0xF100001F)
    c.salta("requisito", _EQ)
    _riserva(c)

    c.marca("visita")
    _espressione(c, piano.guardia)
    c.emetti(0xF100001F)
    c.salta("sospendi", _EQ)
    _espressione(c, piano.base)
    c.salta("ritorno")

    # x25 indica la prima cella libera. Una cella occupa 32 byte:
    # parametro del padre, risultato sinistro, fase, parola di allineamento.
    c.marca("sospendi")
    c.emetti(0xCB190380)  # sub x0, x28, x25
    c.emetti(0xF100801F)  # cmp x0, 32
    c.salta("ingresso", _LO)
    c.emetti(0xA8817F33)  # stp x19, xzr, [x25], 16
    c.emetti(0xA8817F3F)  # stp xzr, xzr, [x25], 16
    _scendi(c, piano.decrementi[0])

    c.marca("ritorno")
    c.emetti(0xCB1B0321)  # sub x1, x25, x27
    c.emetti(0xF100003F)  # cmp x1, 0
    c.salta("radice", _EQ)
    c.emetti(0xF100803F)  # cmp x1, 32
    c.salta("ingresso", _LO)
    c.emetti(0xD1008339)  # sub x25, x25, 32
    c.emetti(0xA9405733)  # ldp x19, x21, [x25]
    c.registri["figlio1$"] = 21
    if len(piano.decrementi) == 2:
        # Con il primo figlio pronto riusiamo la cornice appena letta.
        # Il secondo ritorno legge il primo risultato e completa il passo.
        c.emetti(0xF9400B36)  # ldr x22, [x25, 16]
        c.emetti(0xF10002DF)  # cmp x22, 0
        c.salta("unisci", _NE)
        c.emetti(0xF9000720)  # str x0, [x25, 8]
        c.costante(22, 1)
        c.emetti(0xF9000B36)  # str x22, [x25, 16]
        c.emetti(0x91008339)  # add x25, x25, 32
        _scendi(c, piano.decrementi[1])
        c.marca("unisci")
        c.emetti(0xAA0003F6)  # mov x22, x0
        c.registri["figlio2$"] = 22
    else:
        c.emetti(0xAA0003F5)  # mov x21, x0
    _espressione(c, piano.passo)
    c.salta("ritorno")

    c.marca("radice")
    c.emetti(0xAA0003F3)  # mov x19, x0
    c.emetti(0xAA1B03E0)  # mov x0, x27
    c.emetti(0xAA1803E1)  # mov x1, x24
    c.costante(16, 73)    # munmap
    c.emetti(0xD4001001)
    c.salta("ingresso", _HS)
    c.emetti(0xAA1303E0)  # mov x0, x19
    _scrivi(c, False)
    _errore(c, "ingresso", "Controlla la misura e la memoria disponibile.")
    _errore(c, "requisito", "L’ingresso non soddisfa la precondizione.")
    _errore(c, "limite", "Il calcolo supera i limiti di un intero.")
    _errore(c, "uscita", "Non riesco a scrivere il risultato.")
    codice = c.completa()
    immagine = _macho(codice)
    testo = testo_immagine(immagine)
    if testo != codice:
        raise ValueError("Testo Mach-O incoerente con le istruzioni emesse.")
    return immagine, controlla_sospese(testo, programma)

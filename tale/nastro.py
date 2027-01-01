# SPDX-License-Identifier: Apache-2.0
"""Profilo iterato per transizioni su un nastro di celle di quattro interi."""

from .nativo import _EQ, _HS, _LT, _HI, _LO


def emetti_nastro(c, stato, trasferisci):
    # La prima pagina contiene i parametri e il risultato. Il nastro a
    # partire dalla seconda pagina ha 131072 celle disgiunte da 32 byte.
    c.marca("lotti")
    c.emetti(0xD14013FF)  # 16 KiB
    c.emetti(0xD15003FF)  # 4 MiB
    c.marca("richiesta")
    c.emetti(0x910003F4)
    c.costante(22, 4)
    trasferisci(c, "conteggio")
    c.emetti(0xB94003F7)
    c.emetti(0xF10002FF)
    c.salta("richiesta", _EQ)
    c.costante(24, 131072)
    c.emetti(0xEB1802FF)
    c.salta("errore", _HI)
    c.emetti(0x914007F8)  # add x24, sp, 4096
    c.emetti(0xAA1803F4)
    c.emetti(0xD37BEAF6)  # lsl x22, x23, 5
    trasferisci(c, "lettura")
    c.emetti(0x910003F9)  # x25 ingresso
    c.emetti(0x912003FA)  # x26 uscita
    for i in range(stato):
        c.emetti(0xF900033F | i << 10)  # str xzr, [x25, #8*i]
    c.emetti(0xF9000337 | (stato + 4) << 10)
    c.costante(27, 1 << 28)
    c.emetti(0xAA1803F4)
    c.marca("passaggio")
    c.emetti(0xF100077B)
    c.salta("errore", _LO)
    for i in range(4):
        c.emetti(0xF9400280 | i << 10)
        c.emetti(0xF9000320 | (stato + i) << 10)
    c.emetti(0xAA1903F4)  # ripristina x20 prima della firma pubblica
    c.chiama(None)
    for i in range(stato):
        c.emetti(0xF9400340 | i << 10)
        c.emetti(0xF9000320 | i << 10)
    c.emetti(0xF9400340 | (stato + 1) << 10)
    c.emetti(0xF100001F)
    c.salta("prossima", _LT)
    c.emetti(0xEB17001F)
    c.salta("errore", _HS)
    c.emetti(0x8B001714)  # add x20, x24, x0, lsl 5
    for i in range(4):
        c.emetti(0xF9400340 | (stato + 2 + i) << 10)
        c.emetti(0xF9000280 | i << 10)
    c.marca("prossima")
    c.emetti(0xF9400340 | stato << 10)
    c.emetti(0xF100001F)
    c.salta("rispondi", _LT)
    c.emetti(0xEB17001F)
    c.salta("errore", _HS)
    c.emetti(0x8B001714)
    c.salta("passaggio")
    c.marca("rispondi")
    c.emetti(0xAA1803F4)
    c.emetti(0xD37BEAF6)
    trasferisci(c, "scrittura")
    c.salta("richiesta")

# SPDX-License-Identifier: Apache-2.0
"""Dall’albero verificato a un eseguibile Mach-O per Apple Silicon."""

from bisect import bisect_left
from struct import pack

from .intermedio import abbassa
from .modello import Nodo, Programma
from .riscontro import controlla, testo_immagine


_PAGINA = 16384
_BASE = 0x100000000


def _segmento(nome, indirizzo, memoria, posizione, lunghezza, permessi, sezione=b""):
    return pack(
        "<II16sQQQQIIII",
        0x19, 72 + len(sezione), nome, indirizzo, memoria, posizione, lunghezza,
        permessi, permessi, int(bool(sezione)), 0,
    ) + sezione


def _macho(codice: bytes) -> bytes:
    # La prima pagina ospita i comandi di caricamento. Il codice inizia
    # alla pagina successiva e la firma locale si aggiunge dopo __TEXT.
    fine = _PAGINA + (len(codice) + _PAGINA - 1) // _PAGINA * _PAGINA
    testo = pack(
        "<16s16sQQ8I", b"__text", b"__TEXT", _BASE + _PAGINA, len(codice),
        _PAGINA, 2, 0, 0, 0x400, 0, 0, 0,
    )
    comandi = [
        _segmento(b"__PAGEZERO", 0, _BASE, 0, 0, 0),
        _segmento(b"__TEXT", _BASE, fine, 0, fine, 5, testo),
        _segmento(b"__LINKEDIT", _BASE + fine, _PAGINA, fine, 0, 1),
        pack("<III20s", 0xE, 32, 12, b"/usr/lib/dyld"),
        pack("<6I32s", 0xC, 56, 24, 0, 0x10000, 0x10000, b"/usr/lib/libSystem.B.dylib"),
        pack("<6I", 0x32, 24, 1, 0xB0000, 0xB0000, 0),
        pack("<IIQQ", 0x80000028, 24, _PAGINA, 0),
    ]
    corpo = b"".join(comandi)
    testata = pack(
        "<8I", 0xFEEDFACF, 0x100000C, 0, 2, len(comandi), len(corpo), 0x200085, 0,
    )
    return ((testata + corpo).ljust(_PAGINA, b"\0") + codice).ljust(fine, b"\0")


# Condizioni AArch64: i confronti tra interi usano l’ordine con segno.
_EQ, _NE, _HS, _LO, _VS, _HI, _GE, _LT, _GT, _LE = 0, 1, 2, 3, 6, 8, 10, 11, 12, 13
_CONFRONTI = {"=": _EQ, "!=": _NE, "<": _LT, ">": _GT, "<=": _LE, ">=": _GE}


class _Codice:
    def __init__(self, seleziona=None, *, estendi=False):
        self.posizioni = {}
        self.seleziona = seleziona
        self.estendi = estendi
        self.parole = []
        self.etichette = {}
        self.salti = []

    def emetti(self, parola):
        self.parole.append(parola)

    def costante(self, registro, valore):
        # MOVZ azzera gli altri 48 bit. MOVK sostituisce un quarto per volta.
        self.emetti(0xD2800000 | (valore & 65535) << 5 | registro)
        for posizione in (1, 2, 3):
            parte = (valore >> (16 * posizione)) & 65535
            if parte:
                self.emetti(0xF2800000 | posizione << 21 | parte << 5 | registro)

    def marca(self, meta):
        self.etichette[meta] = len(self.parole)

    def salta(self, meta, condizione=None):
        if condizione is not None and not 0 <= condizione < 14:
            raise ValueError("Condizione di salto non invertibile.")
        self.salti.append((len(self.parole), meta, condizione))
        self.emetti(0)

    def chiama(self, nome):
        # Le dipendenze precedono il chiamante. Il bersaglio è già noto.
        delta = self.etichette[("funzione", nome)] - len(self.parole)
        if not -(1 << 25) <= delta < 0:
            raise ValueError(f"Chiamata fuori portata alla funzione «{nome}».")
        self.emetti(0x94000000 | (delta & 0x3FFFFFF))  # bl

    def _allunga_condizionali(self):
        # L'inserimento avviene subito dopo il salto. Un'etichetta sulla
        # condizione resta quindi sulla prima parola della coppia.
        lunghi = []

        def posizione(indice):
            return indice + bisect_left(lunghi, indice)

        # Un nuovo ramo può spostare un altro bersaglio oltre il limite.
        # Le distanze non si accorciano: ogni salto si allunga al più una volta.
        while True:
            necessari = []
            for origine, meta, condizione in self.salti:
                if condizione is not None:
                    delta = posizione(self.etichette[meta]) - posizione(origine)
                    if not -(1 << 18) <= delta < (1 << 18):
                        necessari.append(origine)
            if len(necessari) == len(lunghi):
                break
            lunghi = necessari
        if not lunghi:
            return

        parole = []
        salti = []
        inizio = 0
        espansi = 0
        for origine, meta, condizione in self.salti:
            if espansi < len(lunghi) and origine == lunghi[espansi]:
                parole.extend(self.parole[inizio:origine])
                # La condizione opposta salta la B lunga. Nessun registro
                # temporaneo e nessuna modifica alle condizioni del confronto.
                parole.append(0x54000040 | (condizione ^ 1))
                inizio = origine
                espansi += 1
                condizione = None
            salti.append((origine + espansi, meta, condizione))
        parole.extend(self.parole[inizio:])
        self.parole = parole
        self.salti = salti
        self.etichette = {nome: posizione(i) for nome, i in self.etichette.items()}

    def completa(self):
        # Solo il profilo senza BL o indici già fissati può inserire parole.
        if self.estendi and len(self.parole) >= 1 << 18:
            self._allunga_condizionali()
        for origine, meta, condizione in self.salti:
            delta = self.etichette[meta] - origine
            segno = 1 << 25 if condizione is None else 1 << 18
            if not -segno <= delta < segno:
                raise ValueError("Salto fuori portata.")
            if condizione is None:
                self.parole[origine] = 0x14000000 | (delta & 0x3FFFFFF)
            else:
                self.parole[origine] = 0x54000000 | (delta & 0x7FFFF) << 5 | condizione
        return pack(f"<{len(self.parole)}I", *self.parole)


def _spazio(quanti):
    """Dimensione di un blocco di parole allineato a 16 byte."""
    if not 1 <= quanti <= 256:
        raise ValueError("Un blocco di argomenti richiede da 1 a 256 parole.")
    return (quanti + 1) // 2 * 16


def _dimensioni(programma):
    """Conta le parole fisiche. Zero uscite distingue il percorso scalare."""
    ingressi = len(programma.parametri)
    uscite = 1 + len(programma.componenti) if programma.aggregati else 0
    if not 1 <= ingressi <= (256 if programma.aggregati else 2) or uscite > 128:
        raise ValueError("La firma supera lo spazio nativo per i dati.")
    return ingressi, uscite


def _leggi(c, quanti, uscite=0, *, catena=False):
    # x10 conserva il valore assoluto, x4 il segno e x5 la presenza di cifre.
    # Il byte letto e il testo in uscita condividono 32 byte sulla pila.
    spazio = 32 + _spazio(quanti) + _spazio(uscite) if uscite else 32
    c.emetti(0xD10003FF | spazio << 10)  # sub sp, sp, spazio
    # LC_MAIN fornisce argc in x0 e argv in x1. x20 nullo seleziona
    # la lettura da ingresso ordinario, altrimenti punta alla prossima cifra.
    c.costante(20, 0)
    if uscite:
        c.costante(21, quanti)
        c.costante(22, 0)
        c.emetti(0x910083F7)  # add x23, sp, 32
    elif quanti == 2:
        c.costante(21, 0)  # x21 segnala il secondo giro, poi conserva il secondo dato.
        c.costante(22, 0)  # Indirizzo del secondo argomento, nullo per la tastiera.
    if catena:
        # x23 conta le parole ancora disponibili in argv. Con stdin x26
        # distingue lo spazio (altra parola) dal termine della riga.
        c.emetti(0xF1000417)  # subs x23, x0, 1
        c.salta("prepara", _EQ)
        c.emetti(0x91002036)  # add x22, x1, 8
        c.marca("argomento")
        c.emetti(0xF84086D4)  # ldr x20, [x22], 8
        c.emetti(0xF10006F7)  # subs x23, x23, 1
    else:
        c.emetti(0xF100041F)  # cmp x0, 1
        c.salta("prepara", _EQ)
        c.emetti(0xF100001F | (quanti + 1) << 10)  # cmp x0, quanti + 1
        c.salta("ingresso", _NE)
        if uscite:
            c.emetti(0x91002036)  # add x22, x1, 8
            c.marca("argomento")
            c.emetti(0xF84086D4)  # ldr x20, [x22], 8
        else:
            c.emetti(0xF9400434)  # ldr x20, [x1, 8]
            if quanti == 2:
                c.emetti(0xF9400836)  # ldr x22, [x1, 16]
    c.marca("prepara")
    if catena:
        c.costante(26, 0)
    c.costante(10, 0)
    c.costante(4, 0)
    c.costante(5, 0)
    c.costante(6, 10)
    c.costante(7, (1 << 63) // 10)
    c.marca("leggi")
    c.emetti(0xF100029F)  # cmp x20, 0
    c.salta("riga", _EQ)
    c.emetti(0x38401688)  # ldrb w8, [x20], 1
    c.emetti(0xF100011F)  # cmp x8, 0
    c.salta("fine", _EQ)
    c.salta("carattere")
    c.marca("riga")
    c.costante(0, 0)
    c.emetti(0x910003E1)  # mov x1, sp
    c.costante(2, 1)
    c.costante(16, 3)     # read(0, sp, 1)
    c.emetti(0xD4001001)  # svc 0x80
    c.salta("ingresso", _HS)
    c.emetti(0xF100001F)  # cmp x0, 0
    c.salta("fine", _EQ)
    c.emetti(0x394003E8)  # ldrb w8, [sp]
    c.emetti(0xF100291F)  # cmp x8, 10
    c.salta("fine", _EQ)
    if catena:
        c.emetti(0xF100811F)  # cmp x8, 32
        c.salta("carattere", _NE)
        c.costante(26, 1)
        c.salta("fine")
    elif uscite:
        c.emetti(0xF100811F)  # cmp x8, 32
        c.salta("carattere", _NE)
        c.emetti(0xF10006BF)  # cmp x21, 1
        c.salta("ingresso", _EQ)
        c.salta("fine")
    elif quanti == 2:
        # Lo spazio separa i due numeri soltanto nell’ingresso ordinario.
        c.emetti(0xF100811F)  # cmp x8, 32
        c.salta("carattere", _NE)
        c.emetti(0xF10002BF)  # cmp x21, 0
        c.salta("ingresso", _NE)
        c.salta("fine")
    c.marca("carattere")
    c.emetti(0xF100B51F)  # cmp x8, 45
    c.salta("cifra", _NE)
    c.emetti(0xAB05009F)  # cmn x4, x5
    c.salta("ingresso", _NE)
    c.costante(4, 1)
    c.salta("leggi")

    c.marca("cifra")
    c.emetti(0xD100C108)  # sub x8, x8, 48
    c.emetti(0xF100251F)  # cmp x8, 9
    c.salta("ingresso", _HI)
    c.emetti(0xEB07015F)  # cmp x10, x7
    c.salta("ingresso", _HI)
    c.salta("accumula", _LO)
    # A parità di prefisso l’ultima cifra ammessa è 7 o, col meno, 8.
    c.emetti(0x91001C89)  # add x9, x4, 7
    c.emetti(0xEB09011F)  # cmp x8, x9
    c.salta("ingresso", _HI)
    c.marca("accumula")
    c.emetti(0x9B06214A)  # madd x10, x10, x6, x8
    c.costante(5, 1)
    c.salta("leggi")

    c.marca("fine")
    c.emetti(0xF10000BF)  # cmp x5, 0
    c.salta("ingresso", _EQ)
    c.emetti(0xF100009F)  # cmp x4, 0
    c.emetti(0xDA8A054A)  # cneg x10, x10, ne
    if catena:
        return
    if uscite:
        c.emetti(0xF80086EA)  # str x10, [x23], 8
        c.emetti(0xF10006B5)  # subs x21, x21, 1
        c.salta("parametri", _EQ)
        c.emetti(0xF10002DF)  # cmp x22, 0
        c.salta("argomento", _NE)
        c.salta("prepara")
        c.marca("parametri")
        c.emetti(0x910083F4)  # add x20, sp, 32
        return
    if quanti == 2:
        c.emetti(0xF10002BF)  # cmp x21, 0
        c.salta("secondo", _NE)
    c.emetti(0xAA0A03F3)  # mov x19, x10
    if quanti == 2:
        c.costante(21, 1)
        c.emetti(0xAA1603F4)  # mov x20, x22
        c.salta("prepara")
        c.marca("secondo")
        c.emetti(0xAA0A03F5)  # mov x21, x10


def _scrivi(c, ripeti, uscite=0, posizione=0):
    # Si scrivono le cifre da destra verso sinistra. La divisione senza
    # segno rappresenta anche il valore assoluto del minimo intero.
    if uscite:
        c.costante(21, uscite)
        c.emetti(0x910003F7 | posizione << 10)  # add x23, sp, posizione
        c.marca("componente")
        c.emetti(0xF84086E0)  # ldr x0, [x23], 8
    c.emetti(0x91007FE1)  # add x1, sp, 31
    c.costante(2, 1)
    c.costante(3, 10)
    if uscite:
        c.costante(7, 32)
        c.emetti(0xF10006B5)  # subs x21, x21, 1
        c.emetti(0x9A870067)  # csel x7, x3, x7, eq
        c.emetti(0x39000027)  # strb w7, [x1]
    else:
        c.emetti(0x39000023)  # strb w3, [x1]
    c.emetti(0xF100001F)  # cmp x0, 0
    c.emetti(0x9A9FA7E4)  # cset x4, lt
    c.emetti(0xDA80A400)  # cneg x0, x0, lt
    c.marca("decimale")
    c.emetti(0x9AC30805)  # udiv x5, x0, x3
    c.emetti(0x9B0380A6)  # msub x6, x5, x3, x0
    c.emetti(0x9100C0C6)  # add x6, x6, 48
    c.emetti(0x381FFC26)  # strb w6, [x1, -1]!
    c.emetti(0x91000442)  # add x2, x2, 1
    c.emetti(0xAA0503E0)  # mov x0, x5
    c.emetti(0xF100001F)  # cmp x0, 0
    c.salta("decimale", _NE)
    c.emetti(0xF100009F)  # cmp x4, 0
    c.salta("stampa", _EQ)
    c.costante(6, 45)
    c.emetti(0x381FFC26)  # strb w6, [x1, -1]!
    c.emetti(0x91000442)  # add x2, x2, 1
    c.marca("stampa")
    c.costante(0, 1)
    c.costante(16, 4)     # write(1, x1, x2)
    c.emetti(0xD4001001)
    c.salta("uscita", _HS)
    c.emetti(0xEB02001F)  # cmp x0, x2
    c.salta("uscita", _NE)
    if uscite:
        c.emetti(0xF10002BF)  # cmp x21, 0
        c.salta("componente", _NE)
    if ripeti:
        spazio = posizione + _spazio(uscite) if uscite else 32
        c.emetti(0x910003FF | spazio << 10)  # add sp, sp, spazio
        c.costante(0, 1)      # argc = 1, riparti dall’ingresso ordinario
        c.salta("inizio")
        return
    c.costante(0, 0)
    c.costante(16, 1)     # exit(0)
    c.emetti(0xD4001001)


def _confronto_diretto(c, piano, passo):
    """I parametri della scelta sono già disponibili prima della guardia."""
    if passo.op == "scelta_diretta":
        guardia, *alternative = passo.argomenti
        confronto = piano[guardia - 1]
    else:
        confronto, alternative = passo, ()
    sinistro, destro = (c.registri[piano[i - 1].valore] for i in confronto.argomenti)
    condizione = _CONFRONTI[confronto.valore]
    c.emetti(0xEB00001F | destro << 16 | sinistro << 5)  # cmp sinistro, destro
    if alternative:
        vero, falso = (c.registri[piano[i - 1].valore] for i in alternative)
        if condizione == _GT and c.seleziona is not None:
            c.emetti(c.seleziona(vero, falso))
        else:
            c.emetti(0x9A800000 | falso << 16 | condizione << 12 | vero << 5)  # csel x0
    else:
        c.emetti(0x9A9F07E0 | (condizione ^ 1) << 12)  # cset x0


def _prodotto(c, sinistro, destro):
    # SMULH legge i due fattori prima che MUL possa sovrascrivere x0.
    # Il prodotto entra in 64 bit se la metà alta ripete il segno.
    operandi = destro << 16 | sinistro << 5
    c.emetti(0x9B407C02 | operandi)  # smulh x2, sinistro, destro
    c.emetti(0x9B007C00 | operandi)  # mul x0, sinistro, destro
    c.emetti(0xEB80FC5F)  # cmp x2, x0, asr 63
    c.salta("limite", _NE)


def _espressione(c: _Codice, nodo: Nodo, coda=None):
    """Lascia il valore in x0 o riparte dal corpo con la pila ripristinata."""
    piano = abbassa(nodo, c.registri, getattr(c.seleziona, "operazioni", None))
    _emetti_passo(c, piano, len(piano), coda)


def _emetti_passo(c, piano, indice, coda=None):
    """Abbina i valori virtuali a registri e pila secondo la convenzione privata."""
    passo = piano[indice - 1]
    op = passo.op
    figli = passo.argomenti
    if op == "numero":
        c.costante(0, passo.valore)
    elif op == "nome":
        if c.posizioni:
            posizione = c.posizioni[passo.valore]
            if posizione < 4096:
                c.emetti(0xF9400280 | posizione << 10)  # ldr x0, [x20, i*8]
            else:
                # LDR con immediato scala dodici bit per la parola di otto byte.
                c.costante(0, posizione * 8)
                c.emetti(0xF8606A80)  # ldr x0, [x20, x0]
        else:
            c.emetti(0xAA0003E0 | c.registri[passo.valore] << 16)  # mov x0, parametro
    elif op == "prodotto_diretto":
        _prodotto(c, c.registri[piano[figli[0] - 1].valore], c.registri[piano[figli[1] - 1].valore])
    elif op == "chiamata" and len(figli) > 2 and passo.valore != coda:
        # La base dei parametri del chiamante resta in x20 anche mentre
        # si valutano le chiamate interne. x0 punta al nuovo blocco solo al BL.
        spazio = _spazio(len(figli))
        c.emetti(0xD10003FF | spazio << 10)  # sub sp, sp, spazio
        for indice, figlio in enumerate(figli):
            _emetti_passo(c, piano, figlio)
            c.emetti(0xF90003E0 | indice << 10)  # str x0, [sp, indice*8]
        c.emetti(0x910003E0)  # mov x0, sp
        c.chiama(passo.valore)
        c.emetti(0x910003FF | spazio << 10)  # add sp, sp, spazio
    elif op in ("chiamata", "chiamata_diretta"):
        _emetti_passo(c, piano, figli[0])
        if op == "chiamata_diretta":
            c.emetti(0xAA0003E1 | c.registri[piano[figli[1] - 1].valore] << 16)  # mov x1, secondo
        elif len(figli) >= 2:
            # Anche il secondo argomento può chiamare un’altra funzione.
            c.emetti(0xF81F0FE0)  # str x0, [sp, -16]!
            _emetti_passo(c, piano, figli[1])
            if len(figli) == 3:
                # L’accumulatore aggiunto legge ancora entrambi i parametri
                # del passo precedente, anche se il primo sta per cambiare.
                c.emetti(0xF81F0FE0)  # str x0, [sp, -16]!
                _emetti_passo(c, piano, figli[2])
                c.emetti(0xAA0003E2)  # mov x2, x0
                c.emetti(0xF84107E1)  # ldr x1, [sp], 16
            else:
                c.emetti(0xAA0003E1)  # mov x1, x0
            c.emetti(0xF84107E0)  # ldr x0, [sp], 16
        if passo.valore == coda:
            # Tutti i nuovi valori sono pronti. Lo scambio dei parametri
            # è simultaneo e il salto diretto non cambia il collegamento.
            c.emetti(0xAA0003F3)  # mov x19, x0
            if len(figli) >= 2:
                c.emetti(0xAA0103F5)  # mov x21, x1
            if len(figli) == 3:
                c.emetti(0xAA0203F6)  # mov x22, x2
            c.salta(("corpo", coda))
        else:
            c.chiama(passo.valore)
    elif op == "neg":
        _emetti_passo(c, piano, figli[0])
        c.emetti(0xEB0003E0)  # negs x0, x0
        c.salta("limite", _VS)
    elif op == "non":
        _emetti_passo(c, piano, figli[0])
        c.emetti(0xD2400000)  # eor x0, x0, 1
    elif op in ("scelta_diretta", "confronto_diretto"):
        _confronto_diretto(c, piano, passo)
    elif op in ("se", "e", "o"):
        alternativa, fine = object(), object()
        _emetti_passo(c, piano, figli[0])
        c.emetti(0xF100001F)  # cmp x0, 0
        if op == "se":
            c.salta(alternativa, _EQ)
            _emetti_passo(c, piano, figli[1], coda)
            c.salta(fine)
            c.marca(alternativa)
            _emetti_passo(c, piano, figli[2], coda)
        else:
            # La prima proposizione ha già il valore richiesto quando
            # una congiunzione è falsa o una disgiunzione è vera.
            c.salta(fine, _EQ if op == "e" else _NE)
            _emetti_passo(c, piano, figli[1])
        c.marca(fine)
    else:
        _emetti_passo(c, piano, figli[0])
        c.emetti(0xF81F0FE0)  # str x0, [sp, -16]!
        _emetti_passo(c, piano, figli[1])
        c.emetti(0xF84107E1)  # ldr x1, [sp], 16
        if op == "confronto":
            c.emetti(0xEB00003F)  # cmp x1, x0
            c.emetti(0x9A9F07E0 | (_CONFRONTI[passo.valore] ^ 1) << 12)  # cset x0, cond
        elif op in ("+", "-"):
            c.emetti(0xAB000020 if op == "+" else 0xEB000020)  # adds/subs x0, x1, x0
            c.salta("limite", _VS)
        elif op == "*":
            _prodotto(c, 1, 0)
        else:
            raise ValueError(f"Operazione sconosciuta: {op}")


def _errore(c, meta, messaggio):
    c.marca(meta)
    testo = (messaggio + "\n").encode("utf-8")
    c.costante(0, 2)
    c.emetti(0x100000E1)  # adr x1, .+28 (testo dopo la chiamata a exit)
    c.costante(2, len(testo))
    c.costante(16, 4)
    c.emetti(0xD4001001)
    c.costante(0, 65)
    c.costante(16, 1)
    c.emetti(0xD4001001)
    for i in range(0, len(testo), 4):
        c.emetti(int.from_bytes(testo[i:i + 4], "little"))


def _parametri(c, parametri, estesi):
    if estesi:
        c.registri = {}
        c.posizioni = {nome: i for i, nome in enumerate(parametri)}
    else:
        c.registri = dict(zip(parametri, (19, 21)))
        c.posizioni = {}


def _corpo(c, funzione):
    corpo = funzione.corpo
    if funzione.accumulazione is not None:
        piano = funzione.accumulazione
        registro = 21 if len(funzione.parametri) == 1 else 22
        c.registri[piano.parametri[-1]] = registro
        c.costante(registro, piano.iniziale)
        corpo = piano.corpo
    if funzione.misura is not None:
        c.marca(("corpo", funzione.nome))
    _espressione(c, corpo, funzione.nome if funzione.misura is not None else None)


def _privata(c, funzione):
    # Il chiamante ha già dimostrato la precondizione. Il collegamento
    # alla cornice precedente resta valido anche nelle chiamate annidate.
    c.marca(("funzione", funzione.nome))
    c.emetti(0xA9BF7BFD)  # stp x29, x30, [sp, -16]!
    c.emetti(0x910003FD)  # mov x29, sp
    estesi = len(funzione.parametri) > 2
    if estesi:
        c.emetti(0xA9BF53F3)  # stp x19, x20, [sp, -16]!
        c.emetti(0xAA0003F4)  # mov x20, x0
    else:
        c.emetti(0xA9BF57F3)  # stp x19, x21, [sp, -16]!
        c.emetti(0xAA0003F3)  # mov x19, x0
        if len(funzione.parametri) == 2:
            c.emetti(0xAA0103F5)  # mov x21, x1
    salva_accumulatore = funzione.accumulazione is not None and len(funzione.parametri) == 2
    if salva_accumulatore:
        c.emetti(0xA9BF7FF6)  # stp x22, xzr, [sp, -16]!
    _parametri(c, funzione.parametri, estesi)
    _corpo(c, funzione)
    if salva_accumulatore:
        c.emetti(0xA8C17FF6)  # ldp x22, xzr, [sp], 16
    c.emetti(0xA8C153F3 if estesi else 0xA8C157F3)  # ldp x19, x20 o x21, [sp], 16
    c.emetti(0xA8C17BFD)  # ldp x29, x30, [sp], 16
    c.emetti(0xD65F03C0)  # ret


def _calcolo(c, programma, *, lotto=False):
    """Emette dipendenze, controllo della precondizione e corpo pubblico."""
    if programma.funzioni:
        c.salta("pubblica")
        for funzione in programma.funzioni:
            _privata(c, funzione)
        c.marca("pubblica")
    _parametri(c, programma.parametri, programma.aggregati)
    _espressione(c, programma.richiede)
    c.emetti(0xF100001F)  # cmp x0, 0
    c.salta("requisito", _EQ)
    inizio_corpo = len(c.parole)
    if programma.aggregati:
        # Nel lotto x26 punta alla riga di uscita. Nel profilo decimale
        # ingressi e risultati convivono in una riserva di al massimo 3104 byte.
        base = 26 if lotto else 31
        posizione = 0 if lotto else 32 + _spazio(len(programma.parametri))
        for indice, valore in enumerate((programma.corpo,) + programma.componenti):
            _espressione(c, valore)
            c.emetti(0xF9000000 | (posizione // 8 + indice) << 10 | base << 5)
    else:
        _corpo(c, programma)
    return inizio_corpo


def _prepara(programma: Programma, seleziona=None, ripeti=False) -> tuple[bytes, bytes, str]:
    """Restituisce l’immagine, il corpo riscontrato e il piano macchina."""
    if programma.sospese:
        from .sospese_native import prepara_sospese
        if ripeti:
            raise ValueError("Per ripetere una chiamata sospesa usa --lotto.")
        dati, piano = prepara_sospese(programma, seleziona)
        return dati, testo_immagine(dati), piano
    if programma.catena:
        from .catena_nativa import prepara_catena
        if ripeti:
            raise ValueError("Per ripetere una variante dinamica usa --lotto.")
        dati, piano = prepara_catena(programma.catena, seleziona)
        return dati, testo_immagine(dati), piano
    c = _Codice(seleziona)
    c.marca("inizio")
    quanti, uscite = _dimensioni(programma)
    _leggi(c, quanti, uscite)
    inizio = len(c.parole)
    inizio_corpo = _calcolo(c, programma)
    fine = len(c.parole)
    _scrivi(c, ripeti, uscite, 32 + _spazio(quanti) if uscite else 0)
    messaggio = "un numero intero" if quanti == 1 else "due numeri interi"
    if quanti > 2:
        messaggio = f"{quanti} numeri interi"
    _errore(c, "ingresso", f"Attendevo {messaggio}.")
    _errore(c, "requisito", "L’ingresso non soddisfa la precondizione.")
    _errore(c, "limite", "Il calcolo supera i limiti di un intero.")
    _errore(c, "uscita", "Non riesco a scrivere il risultato.")
    codice = c.completa()
    dati = _macho(codice)
    testo = testo_immagine(dati)
    if testo != codice:
        raise ValueError("Testo Mach-O incoerente con le istruzioni emesse.")
    piano = controlla(testo, programma, inizio, fine,
                      c.etichette["requisito"], c.etichette["limite"],
                      profilo="ripeti" if ripeti else "decimale")
    return dati, testo[inizio_corpo * 4:fine * 4], piano


def immagine(programma: Programma, seleziona=None, ripeti=False) -> bytes:
    """Produce il Mach-O prima della firma, con la precondizione all’ingresso."""
    return _prepara(programma, seleziona, ripeti)[0]

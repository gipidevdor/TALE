# SPDX-License-Identifier: Apache-2.0
"""Esecuzione persistente di lotti binari su macOS arm64.

Ogni richiesta contiene un conteggio a 32 bit e righe di interi a 64 bit,
tutti in ordine dal byte meno significativo. Il profilo scalare trasmette
coppie, con zero nella seconda posizione per un solo parametro. Il profilo
composto trasmette tutte e sole le parole dichiarate in ingresso e in uscita.
Ogni riga attraversa la precondizione nativa.
"""

from struct import iter_unpack

from .modello import Programma
from .nativo import (_Codice, _PAGINA, _calcolo, _dimensioni, _espressione, _leggi, _macho,
                     _EQ, _NE, _HS, _LO, _HI, _LE)
from .riscontro import controlla, testo_immagine


def _trasferisci(c, fase):
    # x20 avanza nel blocco, x22 conta i byte ancora da trasferire.
    legge = fase != "scrittura"
    c.marca(fase)
    c.costante(0, 0 if legge else 1)
    c.emetti(0xAA1403E1)  # mov x1, x20
    c.emetti(0xAA1603E2)  # mov x2, x22
    c.costante(16, 3 if legge else 4)
    c.emetti(0xD4001001)  # svc 0x80
    c.salta("errore", _HS)
    c.emetti(0xF100001F)  # cmp x0, 0
    if fase == "conteggio":
        c.salta("avanza", _NE)
        c.emetti(0xF10012DF)  # cmp x22, 4
        c.salta("termine", _EQ)  # EOF prima di una nuova richiesta
        c.salta("errore")
        c.marca("avanza")
    else:
        c.salta("errore", _EQ)
    c.emetti(0x8B000294)  # add x20, x20, x0
    c.emetti(0xEB0002D6)  # subs x22, x22, x0
    c.salta(fase, _NE)


def _lotti(c, ingressi, uscite):
    # Una pagina da 16 KiB contiene due intervalli disgiunti per i composti.
    # Il percorso scalare riusa lo spazio delle coppie già lette.
    c.marca("lotti")
    c.emetti(0xD14013FF)  # sub sp, sp, 4, lsl 12
    c.marca("richiesta")
    c.emetti(0x910003F4)  # mov x20, sp
    c.costante(22, 4)
    _trasferisci(c, "conteggio")
    c.emetti(0xB94003F7)  # ldr w23, [sp]
    c.emetti(0xF10002FF)  # cmp x23, 0
    c.salta("richiesta", _EQ)
    if uscite:
        c.costante(24, 1 << 20)
        c.emetti(0xEB1802FF)  # cmp x23, x24
        c.salta("errore", _HI)

    c.marca("blocco")
    c.costante(24, 2048 // (ingressi + uscite) if uscite else 1024)
    c.emetti(0xEB1802FF)  # cmp x23, x24
    c.emetti(0x9A9832F8)  # csel x24, x23, x24, lo
    c.emetti(0xCB1802F7)  # sub x23, x23, x24
    c.emetti(0x910003F4)  # mov x20, sp
    if uscite:
        c.costante(22, ingressi * 8)
        c.emetti(0x9B167F16)  # mul x22, x24, x22
    else:
        c.emetti(0xD37CEF16)  # lsl x22, x24, 4
    _trasferisci(c, "lettura")
    c.emetti(0x910003F9)  # mov x25, sp
    if uscite:
        c.emetti(0xAA1403FA)  # mov x26, x20: subito dopo l'ultimo ingresso letto
    else:
        c.emetti(0x910003FA)  # mov x26, sp
    c.emetti(0xAA1803FB)  # mov x27, x24

    c.marca("coppia")
    if uscite:
        c.emetti(0xAA1903F4)  # mov x20, x25
    else:
        c.emetti(0xA8C15733)  # ldp x19, x21, [x25], 16
        if ingressi == 1:
            c.emetti(0xF10002BF)  # cmp x21, 0
            c.salta("errore", _NE)
    c.chiama(None)
    if uscite:
        c.emetti(0x91000339 | ingressi * 8 << 10)  # add x25, x25, passo
        c.emetti(0x9100035A | uscite * 8 << 10)    # add x26, x26, passo
    else:
        c.emetti(0xF8008740)  # str x0, [x26], 8
    c.emetti(0xF100077B)  # subs x27, x27, 1
    c.salta("coppia", _NE)
    if uscite:
        c.costante(22, uscite * 8)
        c.emetti(0x9B167F16)  # mul x22, x24, x22
        c.emetti(0xCB160354)  # sub x20, x26, x22
    else:
        c.emetti(0x910003F4)  # mov x20, sp
        c.emetti(0xD37DF316)  # lsl x22, x24, 3
    _trasferisci(c, "scrittura")
    c.emetti(0xF10002FF)  # cmp x23, 0
    c.salta("blocco", _NE)
    c.salta("richiesta")


def _tabella_parole(c, ciclo):
    """Ogni riga è indicizzata dal byte intero, comprese le continuazioni UTF-8."""
    stati = ciclo.stati()
    tabella = bytearray(256 * 256)
    for prefisso, arrivo in stati.items():
        if prefisso:
            origine = stati[prefisso[:-1]]
            tabella[origine * 256 + prefisso[-1]] = arrivo
    # ADR ha uno spostamento in byte. La tabella comincia su una parola.
    indice = c.etichette["indirizzo_parole"]
    distanza = len(c.parole) - indice
    if distanza >= 1 << 18:
        raise ValueError("Tabella delle parole fuori portata.")
    c.parole[indice] = 0x10000002 | distanza << 5
    c.parole.extend(valore for valore, in iter_unpack("<I", tabella))


def _scrivi_parola(c, quante):
    # Un prefisso proprio, un numero e un nome libero mantengono il loro formato.
    c.emetti(0xF1000C3F)  # cmp x1, 3
    c.salta("ordinario", _NE)
    c.emetti(0xF100039F | quante << 10)  # cmp x28, quante
    c.salta("ordinario", _HI)
    c.emetti(0xF100039F)  # cmp x28, 0
    c.salta("ordinario", _EQ)
    # L'estremo minore nel campo alto distingue i codici dagli intervalli.
    c.costante(2, 65472)
    c.emetti(0xEB02029F)  # cmp x20, x2
    c.salta("coda_parola", _HS)
    c.emetti(0x2A3C03E2)  # mvn w2, w28
    c.emetti(0x33103E82)  # bfi w2, w20, 16, 16
    c.salta("invia_parola")
    c.marca("coda_parola")
    # Gli ultimi 64 inizi condividono il marcatore 65535 con le costanti.
    c.costante(2, 65535)
    c.emetti(0xCB140042)  # sub x2, x2, x20
    c.emetti(0x8B021B82)  # add x2, x28, x2, lsl 6
    c.emetti(0x91000442)  # add x2, x2, 1
    c.emetti(0x53103C42)  # lsl w2, w2, 16
    c.emetti(0x32003C42)  # orr w2, w2, 65535
    c.marca("invia_parola")
    c.emetti(0xB80046C2)  # str w2, [x22], 4
    c.salta("prosegui")
    c.marca("ordinario")


def _avanza_coordinate(c, ciclo):
    """I byte fino alla fine esclusiva comprendono anche gli spazi e i commenti."""
    c.emetti(0xB94003E2)  # ldr w2, [sp]: intestazione della richiesta
    c.emetti(0xF141005F)  # cmp x2, 64, lsl 12
    c.salta("fine_coordinate", _HI ^ 1)
    c.emetti(0xA940D7F3)  # ldp x19, x21, [sp, 8]
    c.emetti(0xEB0302DF)  # cmp x22, x3
    c.salta("passo_coordinate", _EQ)
    # Prima di ogni unità consumata i due contatori non superano 65536.
    c.emetti(0xD1000662)  # sub x2, x19, 1
    c.emetti(0xD10006A3)  # sub x3, x21, 1
    c.emetti(0xAA034042)  # orr x2, x2, x3, lsl 16
    c.emetti(0xB80046C2)  # str w2, [x22], 4
    if ciclo.parole:
        # Un record decimale con segno adiacente dà due unità sintattiche.
        # Lo stato 1 (superamento) conserva anch'esso la posizione della cifra.
        c.emetti(0xF100043F)  # cmp x1, 1
        c.salta("passo_coordinate", _HI)
        c.emetti(0xF100AF7F)  # cmp x27, 43
        c.salta("cifra_coordinate", _EQ)
        c.emetti(0xF100B77F)  # cmp x27, 45
        c.salta("passo_coordinate", _NE)
        c.marca("cifra_coordinate")
        c.emetti(0x91000683)  # add x3, x20, 1
        c.emetti(0xEB03035F)  # cmp x26, x3
        c.salta("passo_coordinate", _HI ^ 1)
        c.emetti(0x11404042)  # add w2, w2, 16, lsl 12
        c.emetti(0xB80046C2)  # str w2, [x22], 4
    c.marca("passo_coordinate")
    c.emetti(0x38746B38)  # ldrb w24, [x25, x20]
    precedenti = c.registri
    for nome, registro, campo in zip(("riga", "colonna"), (19, 21), ciclo.coordinate):
        c.registri = {nome: registro, "byte": 24}
        _espressione(c, campo)
        c.emetti(0xAA0003E0 | registro)  # mov contatore, x0
    c.registri = precedenti
    c.emetti(0x91000694)  # add x20, x20, 1
    c.emetti(0xEB1A029F)  # cmp x20, x26
    c.salta("passo_coordinate", _LO)
    c.emetti(0xA900D7F3)  # stp x19, x21, [sp, 8]
    c.marca("fine_coordinate")


def _scansioni(c, programma):
    ciclo = programma.ciclo
    # Il canale fornisce una vista non vuota. La scansione e le condizioni
    # di arresto vengono dalle espressioni del modulo che usa il canale.
    c.marca("lotti")
    c.emetti(0xD14043FF)  # sub sp, sp, 16, lsl 12
    vista = ciclo.accetta is not None
    if vista:
        # Ogni risposta usa al massimo 16 byte per passo esterno. Anche un
        # ciclo personalizzato può consumare un solo byte con stato zero.
        # Altri quattro byte per passo se il profilo espone le coordinate.
        pagine = 320 if ciclo.coordinate else 256
        c.emetti(0xD14003FF | pagine << 10)  # sub sp, sp, pagine, lsl 12
        c.emetti(0xD100C3FF)  # sub sp, sp, 48: 32 di controllo e 16 per il conteggio
        c.emetti(0xF9000FFF)  # str xzr, [sp, 24]
    c.marca("richiesta")
    c.emetti(0x910003F4)  # mov x20, sp
    c.costante(22, 4)
    _trasferisci(c, "conteggio")
    c.emetti(0xB94003F7)  # ldr w23, [sp]
    c.costante(24, 65536)
    c.emetti(0xEB1802FF)  # cmp x23, x24
    if vista:
        # 65536+n carica un documento. 131073+i sceglie la base assoluta.
        c.salta("normale", _HI ^ 1)  # LS
        c.emetti(0xCB1802F7)  # sub x23, x23, x24
        c.emetti(0xEB1802FF)  # cmp x23, x24
        c.salta("oltre_documento", _HI)
        c.costante(26, 0)
        c.salta("carica")
        c.marca("oltre_documento")
        c.emetti(0xCB1802FA)  # sub x26, x23, x24
        c.emetti(0xEB18035F)  # cmp x26, x24
        c.salta("vista", _HI ^ 1)
        # 196608+n conserva il documento e risponde con intervalli ordinati.
        c.emetti(0xCB180357)  # sub x23, x26, x24
        c.emetti(0xEB1802FF)  # cmp x23, x24
        if ciclo.coordinate:
            # 262144+n aggiunge le coordinate agli intervalli.
            c.salta("carica", _HI ^ 1)
            c.emetti(0xCB1802F7)  # sub x23, x23, x24
            c.emetti(0xEB1802FF)  # cmp x23, x24
        c.salta("errore", _HI)
        c.marca("carica")
        c.emetti(0x910083F4)  # add x20, sp, 32
        c.emetti(0xAA1703F6)  # mov x22, x23
        _trasferisci(c, "sorgente")
        c.emetti(0xF9000FF7)  # str x23, [sp, 24]
        c.emetti(0xF100035F)  # cmp x26, 0
        c.salta("richiesta", _EQ)
        c.costante(20, 0)
        c.emetti(0x910083F9)  # add x25, sp, 32
        c.emetti(0x91404336)  # add x22, x25, 16, lsl 12
        c.emetti(0x910012D6)  # add x22, x22, 4: salta la lunghezza
        if ciclo.coordinate:
            c.costante(2, 1)
            c.emetti(0xA9008BE2)  # stp x2, x2, [sp, 8]
        c.salta("iniziale")
        c.marca("vista")
        c.emetti(0xD100075A)  # sub x26, x26, 1
        c.emetti(0xF9400FF7)  # ldr x23, [sp, 24]
        c.emetti(0xEB17035F)  # cmp x26, x23
        c.salta("errore", _HS)
        c.emetti(0xAA1A03F4)  # mov x20, x26
        c.emetti(0x910083F9)  # add x25, sp, 32
        c.salta("iniziale")
        c.marca("normale")
        c.emetti(0xF9000FFF)  # str xzr, [sp, 24]
        c.emetti(0x910083F4)  # add x20, sp, 32
    else:
        c.salta("errore", _HI)
        c.emetti(0x910003F4)  # mov x20, sp
    c.costante(22, 16)
    c.emetti(0xF10002FF)  # cmp x23, 0
    c.emetti(0x9A9702D6)  # csel x22, x22, x23, eq
    _trasferisci(c, "lettura")
    if vista:
        c.emetti(0x910083F9)  # add x25, sp, 32
        c.costante(20, 0)
    else:
        c.emetti(0x910003F9)  # mov x25, sp
    c.emetti(0xF10002FF)  # cmp x23, 0
    c.salta("iniziale", _NE)
    # Lunghezza zero riservata alla richiesta di un'istruzione CSEL.
    c.emetti(0xA9405733)  # ldp x19, x21, [x25]
    c.emetti(0xF100027F)  # cmp x19, 0
    c.salta("errore", _LE)
    c.chiama(None)
    if vista:
        c.costante(26, 0)
    c.costante(1, 0)
    c.salta("invia")

    c.marca("iniziale")
    # x25 punta alla vista immutabile. Le chiamate private salvano x19 e
    # x21 e lasciano intatti x22…x28. Il ritorno pubblico è già avvenuto.
    c.registri = {"lunghezza": 23, "primo": 27, "direzione": 24,
                  "prefisso": 19, "indice": 26, "byte": 21}
    if vista:
        c.registri["base"] = 20
        c.emetti(0x38746B3B)  # ldrb w27, [x25, x20]
    else:
        c.emetti(0x3940033B)  # ldrb w27, [x25]
    _espressione(c, ciclo.direzione)
    c.emetti(0xAA0003F8)  # mov x24, x0
    if ciclo.parole:
        # Dopo il ritorno pubblico x28 è libero fino alla prossima richiesta.
        c.costante(28, 255)
    _espressione(c, ciclo.inizio)
    c.emetti(0xAA0003FA)  # mov x26, x0
    _espressione(c, ciclo.iniziale)
    c.emetti(0xAA0003F3)  # mov x19, x0

    c.marca("prova_ciclo")
    _espressione(c, ciclo.guardia)
    c.emetti(0xF100001F)  # cmp x0, 0
    c.salta("fine_ciclo", _EQ)
    c.emetti(0x387A6B35)  # ldrb w21, [x25, x26]
    if vista:
        _espressione(c, ciclo.accetta)
        c.emetti(0xF100001F)  # cmp x0, 0
        c.salta("fine_ciclo", _EQ)
    if ciclo.parole:
        # Il separatore non attraversa la transizione. Indirizzo e stato
        # usano x2 e x28, il byte accettato è ancora in x21.
        c.marca("indirizzo_parole")
        c.emetti(0)  # adr x2, tabella
        c.emetti(0x8B1C2042)  # add x2, x2, x28, lsl 8
        c.emetti(0x3875685C)  # ldrb w28, [x2, x21]
    _espressione(c, ciclo.passo)
    c.emetti(0xAA0003F3)  # mov x19, x0
    c.emetti(0x9100075A)  # add x26, x26, 1
    c.salta("prova_ciclo")

    c.marca("fine_ciclo")
    _espressione(c, ciclo.stato)
    # Il byte in x21 non è più visibile all'uscita. Il canale con vista
    # mantiene in x22 la modalità di risposta fino al calcolo di entrambi i campi.
    c.emetti(0xAA0003F5 if vista else 0xAA0003F6)
    _espressione(c, ciclo.valore)
    c.emetti(0xAA1503E1 if vista else 0xAA1603E1)
    if vista:
        # Le letture singole arrivano con x22 azzerato dal trasferimento.
        c.emetti(0xF10002DF)  # cmp x22, 0
        c.salta("singola", _EQ)
        if ciclo.coordinate:
            c.emetti(0xAA1603E3)  # mov x3, x22: posizione prima del deposito
        # Se il primo byte è respinto, si avanza senza emettere nulla.
        c.emetti(0xEB14035F)  # cmp x26, x20
        c.salta("errore", _LO)
        c.salta("avanza_byte", _EQ)
        c.emetti(0xEB17035F)  # cmp x26, x23
        c.salta("errore", _HI)
        if ciclo.parole:
            # Lo stato 4 accompagna l'intervallo con il codice TALE del segno.
            c.emetti(0xF100103F)  # cmp x1, 4
            c.salta("prova_superamento", _NE)
            c.costante(2, 65535)
            c.emetti(0x33103C02)  # bfi w2, w0, 16, 16
            c.emetti(0xB80046C2)  # str w2, [x22], 4
            c.salta("intervallo")
            # Una costante non rappresentabile conserva la propria posizione.
            c.marca("prova_superamento")
            c.emetti(0xF100043F)  # cmp x1, 1
            c.salta("non_segno", _NE)
            c.costante(2, 65535)
            c.emetti(0xF2A00022)  # movk x2, 1, lsl 16
            c.emetti(0xB80046C2)  # str w2, [x22], 4
            c.salta("intervallo")
            c.marca("non_segno")
            _scrivi_parola(c, len(ciclo.parole))
        c.emetti(0xF1000C3F)  # cmp x1, 3
        c.salta("intervallo", _EQ)
        c.emetti(0xF100003F)  # cmp x1, 0
        c.salta("prosegui", _NE)
        # 65535,0 è un intervallo impossibile. Introduce una costante.
        c.costante(2, 65535)
        c.emetti(0xB80046C2)  # str w2, [x22], 4
        c.marca("intervallo")
        c.emetti(0xD1000742)  # sub x2, x26, 1
        c.emetti(0xAA024282)  # orr x2, x20, x2, lsl 16
        c.emetti(0xB80046C2)  # str w2, [x22], 4
        if ciclo.parole:
            c.emetti(0xF100003F)  # cmp x1, 0
            c.salta("prosegui", _NE)
        else:
            c.emetti(0xF1000C3F)  # cmp x1, 3
            c.salta("prosegui", _EQ)
        c.emetti(0xF80086C0)  # str x0, [x22], 8
        c.salta("prosegui")
        c.marca("avanza_byte")
        c.emetti(0x9100075A)  # add x26, x26, 1
        c.marca("prosegui")
        if ciclo.coordinate:
            _avanza_coordinate(c, ciclo)
        c.emetti(0xAA1A03F4)  # mov x20, x26
        c.emetti(0xEB17029F)  # cmp x20, x23
        c.salta("iniziale", _LO)
        if ciclo.coordinate:
            c.emetti(0xB94003E2)  # ldr w2, [sp]
            c.emetti(0xF141005F)  # cmp x2, 64, lsl 12
            c.salta("senza_coordinate", _HI ^ 1)
            c.emetti(0x288156D3)  # stp w19, w21, [x22], 8
            c.marca("senza_coordinate")
        c.emetti(0x91404334)  # add x20, x25, 16, lsl 12
        c.emetti(0xCB1402D6)  # sub x22, x22, x20
        c.emetti(0xD10012D6)  # sub x22, x22, 4
        c.emetti(0xB9000296)  # str w22, [x20]
        c.emetti(0x910012D6)  # add x22, x22, 4
        c.salta("scrittura")
        c.marca("singola")
    c.marca("invia")
    c.emetti(0xA90007E0)  # stp x0, x1, [sp]
    if vista:
        c.emetti(0xF9000BFA)  # str x26, [sp, 16]
    c.emetti(0x910003F4)  # mov x20, sp
    c.costante(22, 24 if vista else 16)
    _trasferisci(c, "scrittura")
    c.salta("richiesta")


def _termina(c):
    c.marca("termine")
    c.costante(0, 0)
    c.salta("esci")
    c.marca("requisito")
    c.salta("errore")
    c.marca("errore")
    c.marca("ingresso")
    c.marca("limite")
    c.costante(0, 65)
    c.marca("esci")
    c.costante(16, 1)
    c.emetti(0xD4001001)


def _immagine_persistente(programma, seleziona, *, avvio, nastro=False):
    c = _Codice(seleziona)
    # Il riscontro ordinario attende il prologo degli ingressi. Lo scavalchiamo
    # all’avvio e chiamiamo soltanto il calcolo, con i parametri in x19 e x21.
    c.salta("lotti")
    c.marca(("funzione", None))  # ingresso pubblico, distinto da ogni nome
    # Le BL delle funzioni private sostituiscono x30. Il registro x28
    # resta riservato al ritorno verso il ciclo esterno.
    c.emetti(0xAA1E03FC)  # mov x28, x30
    c.salta("valuta")
    ingressi, uscite = _dimensioni(programma)
    _leggi(c, ingressi, uscite)
    c.marca("valuta")
    inizio = len(c.parole)
    _calcolo(c, programma, lotto=bool(uscite))
    fine = len(c.parole)
    c.emetti(0xD65F0380)  # ret x28
    if nastro:
        from .nastro import emetti_nastro
        emetti_nastro(c, ingressi - 5, _trasferisci)
    elif avvio:
        _scansioni(c, programma)
    else:
        _lotti(c, ingressi, uscite)
    _termina(c)
    if avvio and programma.ciclo.parole:
        _tabella_parole(c, programma.ciclo)
    codice = c.completa()
    dati = _macho(codice)
    testo = testo_immagine(dati)
    if testo != codice:
        raise ValueError("Testo Mach-O incoerente con le istruzioni emesse.")
    piano = controlla(testo, programma, inizio, fine, c.etichette["requisito"], c.etichette["limite"],
                      profilo="nastro" if nastro else "avvio" if avvio else "lotto")
    return dati, piano


def prepara_nastro(programma: Programma, seleziona=None) -> tuple[bytes, str]:
    """Itera il passo pubblico. Le ultime cinque parole sono cella e lunghezza."""
    ingressi, uscite = _dimensioni(programma)
    if (not programma.aggregati or programma.sospese or programma.catena or programma.ciclo
            or not 6 <= ingressi <= 127 or uscite != ingressi + 1
            or any(t != "Intero" for t in programma.tipi_uscita)):
        raise ValueError("Il nastro richiede memoria, cella, lunghezza e un passaggio coerente.")
    return _immagine_persistente(programma, seleziona, avvio=False, nastro=True)


def immagine_nastro(programma: Programma, seleziona=None) -> bytes:
    return prepara_nastro(programma, seleziona)[0]


def prepara_lotto(programma: Programma, seleziona=None) -> tuple[bytes, str]:
    """Conserva anche il piano del profilo persistente per la ripetizione con Z3."""
    if programma.sospese:
        raise ValueError("Le continuazioni usano il canale decimale.")
    if programma.catena:
        raise ValueError("Le varianti ricorsive usano il canale a lunghezza variabile.")
    return _immagine_persistente(programma, seleziona, avvio=False)


def immagine_lotto(programma: Programma, seleziona=None) -> bytes:
    return prepara_lotto(programma, seleziona)[0]


def prepara_avvio(programma: Programma, seleziona=None) -> tuple[bytes, str]:
    if len(programma.parametri) != 2:
        raise ValueError("Il nucleo di avvio richiede due parametri.")
    if programma.ciclo is None:
        raise ValueError("Il nucleo di avvio richiede una scansione.")
    return _immagine_persistente(programma, seleziona, avvio=True)


def immagine_avvio(programma: Programma, seleziona=None) -> bytes:
    return prepara_avvio(programma, seleziona)[0]

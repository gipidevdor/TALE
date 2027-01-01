# SPDX-License-Identifier: Apache-2.0
"""Ricostruzione delle istruzioni ARM64 e dei confini del nastro binario."""

from .dimostra import ErroreProva, _risolvi


def _campo(l, *, carica, registro, puntatore, posizione):
    """LDR o STR X con scostamento in parole dal registro base."""
    parola = l.leggi()
    l.esigi(parola >> 22 == (0x3E5 if carica else 0x3E4))
    l.esigi(parola & 31 == registro and (parola >> 5) & 31 == puntatore)
    l.esigi((parola >> 10) & 4095 == posizione)


def _indice(l, posizione, errore):
    # Un indice negativo ha un significato per il protocollo. Ogni altro
    # indice raggiunge il calcolo dell'indirizzo solo se è minore di x23.
    _campo(l, carica=True, registro=0, puntatore=26, posizione=posizione)
    l.attendi(0xF100001F)  # CMP x0,0
    negativo = l.salto(11)  # LT
    l.attendi(0xEB17001F)  # CMP x0,x23
    l.esigi(l.salto(2) == errore)  # HS, compreso l'indice uguale alla lunghezza
    l.attendi(0x8B001714)  # ADD x20,x24,x0,LSL #5
    return negativo


def riscontra_nastro(l, ingresso, errore, richiesta, uscite):
    """Rilegge un intero ciclo di richiesta, compresa la risposta a dimensione nota."""
    stato = len(l.posizioni) - 5
    l.esigi(l.estesi and 1 <= stato <= 122 and uscite == stato + 6)
    l.attendi(0xF10002FF)
    l.esigi(l.salto(0) == richiesta)
    l.attendi(0xD2800018, 0xF2A00058, 0xEB1802FF)  # x23 <= 131072
    l.esigi(l.salto(8) == errore)
    l.attendi(0x914007F8, 0xAA1803F4, 0xD37BEAF6)  # x24 = SP+4096, x22 = 32*x23
    l.trasferimento("lettura", errore)
    l.attendi(0x910003F9, 0x912003FA)  # SP e SP+2048
    for i in range(stato):
        _campo(l, carica=False, registro=31, puntatore=25, posizione=i)
    _campo(l, carica=False, registro=23, puntatore=25, posizione=stato + 4)
    l.attendi(0xD280001B, 0xF2A2001B, 0xAA1803F4)  # 2^28 passi, prima cella
    passaggio = l.indice
    l.attendi(0xF100077B)  # SUBS x27,x27,1
    l.esigi(l.salto(3) == errore)  # LO: il contatore era già nullo
    for i in range(4):
        _campo(l, carica=True, registro=0, puntatore=20, posizione=i)
        _campo(l, carica=False, registro=0, puntatore=25, posizione=stato + i)
    l.attendi(0xAA1903F4)  # x20 passa dalla cella all'intero blocco dei parametri
    l.collegamento(ingresso)
    # Il corpo lascia il nuovo stato nella prima parte del risultato.
    # Gli indici e la cella seguono lo stato in quest'ordine.
    for i in range(stato):
        _campo(l, carica=True, registro=0, puntatore=26, posizione=i)
        _campo(l, carica=False, registro=0, puntatore=25, posizione=i)
    salta_deposito = _indice(l, stato + 1, errore)
    for i in range(4):
        _campo(l, carica=True, registro=0, puntatore=26, posizione=stato + 2 + i)
        _campo(l, carica=False, registro=0, puntatore=20, posizione=i)
    l.esigi(l.indice == salta_deposito)
    rispondi = _indice(l, stato, errore)
    l.esigi(l.salto() == passaggio)
    l.esigi(l.indice == rispondi)
    l.attendi(0xAA1803F4, 0xD37BEAF6)
    l.trasferimento("scrittura", errore)
    l.esigi(l.salto() == richiesta)


# Indirizzi relativi a SP dopo le riserve. Il contratto del passo pubblico
# resta indipendente da quello del canale. Il riscontro impone l'ordine
# dei campi, la chiamata e il ripristino di SP prima di preparare la riga.
_NASTRO = """; Nastro ARM64. Quattro interi per cella, al massimo 131072 celle.
; Ipotesi: pila disponibile, SP allineato e ripristinato dopo ogni BL.
(set-logic QF_BV)
(define-sort Parola () (_ BitVec 64))
(define-fun stato () Parola (_ bv{stato} 64))
(define-fun otto ((n Parola)) Parola (bvshl n (_ bv3 64)))
(define-fun passo ((n Parola)) Parola (bvshl n (_ bv5 64)))
(define-fun riserva () Parola (bvadd (_ bv16384 64) (_ bv4194304 64)))
(define-fun x25 () Parola (_ bv0 64))
(define-fun x26 () Parola (_ bv2048 64))
(define-fun x24 () Parola (_ bv4096 64))
(declare-const conteggio (_ BitVec 32))
(define-fun x23 () Parola ((_ zero_extend 32) conteggio))
(assert (and (bvugt x23 (_ bv0 64)) (bvule x23 (_ bv131072 64))))
(define-fun lunghezza () Parola (passo x23))
(define-fun fine () Parola (bvadd x24 lunghezza))
(define-fun indirizzo ((i Parola)) Parola (bvadd x24 (passo i)))
(define-fun fine_cella ((i Parola)) Parola (bvadd (indirizzo i) (_ bv32 64)))
(define-fun utilizzabile ((i Parola)) Bool (bvult i x23))
(define-fun in_vista ((i Parola)) Bool
  (and (bvuge (indirizzo i) x24) (bvule (fine_cella i) fine)))
(declare-const lettura Parola)
(declare-const scrittura Parola)
(declare-const colonna Parola)
(declare-const i Parola)
(assert (and (utilizzabile lettura) (bvult colonna (_ bv4 64)) (bvult i stato)))
(define-fun ingresso () Parola (bvadd x25 (otto stato)))
(define-fun uscita () Parola (bvadd x26 (otto stato)))
(define-fun x20 () Parola x25)
(define-fun campo ((p Parola)) Parola (bvadd p (otto colonna)))
(define-fun esito ((p Parola)) Parola (bvadd p (_ bv8 64)))
; x27 limita le chiamate anche quando il passo rilegge la stessa cella.
(declare-const x27 Parola)
(declare-const trasferiti Parola)
(assert (and (bvule x27 (_ bv268435456 64)) (bvule trasferiti lunghezza)))
(define-fun successivo () Parola (bvsub x27 (_ bv1 64)))
(define-fun cursore () Parola (bvadd x24 trasferiti))
(define-fun x22 () Parola (bvsub lunghezza trasferiti))
(assert (not (and
  (= ((_ extract 3 0) x24) #x0) (= ((_ extract 3 0) x26) #x0)
  (bvule (esito (bvadd ingresso (_ bv32 64))) x26)
  (bvule (esito (campo (bvadd uscita (_ bv16 64)))) x24)
  (bvult (bvadd x20 (otto i)) ingresso) (bvult (bvadd x26 (otto i)) uscita)
  (bvuge fine x24) (bvule fine riserva)
  (= lunghezza (bvmul x23 (_ bv32 64)))
  (bvuge cursore x24) (bvule cursore fine) (= (bvadd cursore x22) fine)
  (=> (distinct x27 (_ bv0 64)) (bvult successivo x27))
  (in_vista (_ bv0 64)) (in_vista lettura)
  (bvule (esito (campo (indirizzo lettura))) (fine_cella lettura))
  (= (utilizzabile scrittura) (and (bvsge scrittura (_ bv0 64)) (bvslt scrittura x23)))
  (=> (utilizzabile scrittura)
      (and (in_vista scrittura)
           (bvule (esito (campo (indirizzo scrittura))) (fine_cella scrittura))
           (= (= (indirizzo scrittura) (indirizzo lettura)) (= scrittura lettura))
           (=> (bvult scrittura lettura) (bvule (fine_cella scrittura) (indirizzo lettura))))))))
(check-sat)
"""


def verifica_nastro(stato):
    """Esclude accessi fuori vista e sovrapposizioni fra celle distinte."""
    if not 1 <= stato <= 122:
        raise ErroreProva("Dimensioni dello stato del nastro fuori dai limiti.")
    modello = _NASTRO.format(stato=stato)
    esito = _risolvi(modello)
    if esito == "sat":
        raise ErroreProva("Il nastro può scambiare o sovrapporre celle.")
    if esito != "unsat":
        raise ErroreProva(f"Prova del nastro inconclusa, risposta di z3: {esito!r}")
    return modello

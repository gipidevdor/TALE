# SPDX-License-Identifier: Apache-2.0
"""Ricostruzione del consumo lineare di nodi dalle istruzioni del Mach-O."""

from .catene import _LUNGHEZZA, _TESTA
from .dimostra import ErroreProva, _risolvi
from .macchina import verifica
from .riscontro import _Lettura, controlla_salti


_MEMORIA = """; Variante ricorsiva, ingresso decimale. Un nodo per passo, pila costante.
; Ipotesi: argc >= 1, argv valido, stringhe finite terminate da zero
; prima dell'ultimo indirizzo rappresentabile,
; pila disponibile e allineata. In alternativa read(0, SP, 1) su riga finita.
(set-logic QF_LIA)
(define-fun confine () Int 18446744073709551616)
(declare-const argc Int)
(declare-const argv Int)
(declare-const indice Int)
(declare-const testo Int)
(declare-const termine Int)
(declare-const cursore Int)
(declare-const x26 Int)
(declare-const rimanenti Int)
(declare-const pila Int)
(declare-const cifre Int)
(declare-const temporanei Int)
(assert (and (<= 1 argc 2147483647) (<= 0 argv) (< (+ argv (* argc 8)) confine)))
(assert (<= 1 indice argc))
(assert (and (<= 0 x26 1) (=> (> argc 1) (= x26 0))))
(assert (<= 1 testo cursore termine (- confine 2)))
(assert (<= 0 rimanenti 9223372036854775807))
(assert (and (<= {massimo} pila (- confine 1)) (= (mod pila 16) 0)))
(assert (and (<= 0 temporanei {corpo}) (= (mod temporanei 16) 0)))
(assert (<= 1 cifre 19))
(define-fun x22 () Int (+ argv (* indice 8)))
(define-fun x23 () Int (- argc indice))
(define-fun continua () Bool (not (= (+ x23 x26) 0)))
(define-fun carica () Bool (and continua (not (= x23 0))))
(define-fun tastiera () Bool (and continua (= x23 0)))
(define-fun sp () Int (- pila 32))
(define-fun sp_calcolo () Int (- sp temporanei))
(define-fun sp_ripresa () Int (+ sp_calcolo temporanei))
(define-fun stampa () Int (- (+ sp 32) 1 cifre 1))
(assert (not (and
  ; LDR del puntatore successivo soltanto quando resta una parola.
  (<= 0 (+ x23 x26) 2147483647)
  (= carica (> x23 0)) (= tastiera (= x26 1))
  (=> carica (and (<= (+ argv 8) x22) (<= (+ x22 8) (+ argv (* argc 8)))
                  (= (- x23 1) (- argc (+ indice 1))) (< (- x23 1) x23)))
  ; LDRB postindicizzato. Alla lettura di NUL non segue un altro LDRB.
  (<= testo cursore termine) (< (+ cursore 1) confine)
  (=> (< cursore termine) (<= (+ cursore 1) termine))
  ; Nessuna iterazione conserva celle temporanee. Una lettura usa un byte,
  ; la stampa al massimo un segno, 19 cifre e un ritorno a capo.
  (<= 0 sp_calcolo sp) (= (mod sp_calcolo 16) 0) (= sp_ripresa sp)
  (<= (+ sp 1) pila) (<= sp stampa) (< stampa pila) (= (+ sp 32) pila)
  (=> (> rimanenti 0) (and (<= 0 (- rimanenti 1)) (< (- rimanenti 1) rimanenti))))))
(check-sat)
"""


def _memoria(corpo):
    modello = _MEMORIA.format(massimo=corpo + 32, corpo=corpo)
    risposta = _risolvi(modello)
    if risposta == "sat":
        raise ErroreProva("La lettura della variante può superare la memoria disponibile.")
    if risposta != "unsat":
        raise ErroreProva(f"Prova di memoria della variante inconclusa, risposta di z3: {risposta!r}")
    return modello


def controlla_catena(testo, catena):
    """Ricava le mete dai rami ed esclude ogni ingresso laterale al ciclo."""
    errore, requisito, limite, uscita = controlla_salti(testo, messaggi=True)
    lettura = _Lettura(testo, 0, errore, limite, catena.parametri[:1])
    parti = []

    def calcolo(nome, espressione, parametri):
        lettura.parametri(parametri)
        if _TESTA in parametri:
            lettura.registri[_LUNGHEZZA] = 24
        inizio = lettura.indice
        lettura.espressione(espressione)
        lettura.esigi(lettura.occupata == 0)
        parti.append(f"; {nome}\n" + verifica(lettura.registri, lettura.coppie, lettura.indice - inizio))
        lettura.coppie = []

    # x24 distingue il prefisso (accumulatore a -2, misura a -1) dai nodi.
    lettura.esigi(len(catena.parametri) == (2 if catena.passo else 1))
    lettura.attendi(0x92800038 if catena.passo else 0x92800018)
    lettura.spazio = 32
    lettura.esigi(lettura.ingressi(catena=True) == errore)
    lettura.attendi(0xB100071F)
    lunghezza = lettura.salto(0)
    if catena.passo:
        if catena.con_testa:
            nodo = lettura.salto(10)
        lettura.attendi(0xAA0A03F5, 0x91000718)
        prossimo = lettura.salto()
    elif catena.con_testa:
        nodo = lettura.salto()
    lettura.esigi(lettura.indice == lunghezza)
    lettura.attendi(0xF100015F)
    lettura.esigi(lettura.salto(11) == errore)
    lettura.attendi(0xAA0A03F8, 0xAA0A03F3)
    calcolo("Requisito della variante", catena.requisito, catena.parametri)
    lettura.attendi(0xF100001F)
    lettura.esigi(lettura.salto(0) == requisito)
    misura = lettura.salto()
    if catena.con_testa:
        lettura.esigi(lettura.indice == nodo)
    else:
        nodo = lettura.indice
    if catena.passo:
        lettura.attendi(0xAA0A03F3)
        calcolo("Passo della variante", catena.passo, (_TESTA, catena.parametri[1]))
        lettura.attendi(0xAA0003F5)
    lettura.attendi(0xD1000718)  # x24 perde esattamente un nodo
    lettura.esigi(lettura.indice == misura)
    lettura.attendi(0xF100031F)
    base = lettura.salto(0)
    if not catena.con_testa:
        # Per una variante senza dati il prefisso descrive l'intero valore.
        # Il caso ricorsivo non passa più dal lettore decimale.
        lettura.esigi(lettura.salto() == nodo)
    if catena.passo:
        lettura.esigi(lettura.indice == prossimo)
    # x23 è il numero di argomenti residui. Lo spazio letto da stdin
    # imposta x26 a uno soltanto quando il contatore x23 è nullo.
    lettura.attendi(0xAB1A02FF)
    lettura.esigi(lettura.salto(0) == errore)
    lettura.attendi(0xF10002FF)
    lettura.esigi(lettura.salto(1) == lettura.argomento)
    lettura.esigi(lettura.salto() == lettura.prepara)
    lettura.esigi(lettura.indice == base)
    lettura.attendi(0xAB1A02FF)
    lettura.esigi(lettura.salto(1) == errore)
    lettura.attendi(0xAA1803F3)
    calcolo("Base della variante", catena.base, catena.parametri)
    lettura.esigi(lettura.stampa(False) == uscita)
    lettura.esigi(lettura.indice == errore)
    massimo = 32 + lettura.massimo
    parti.append(_memoria(lettura.massimo))
    registri = (
        f"; Pila massima: {massimo} byte, inclusi 32 byte di testo.\n"
        "; CPU ARM64, passo scalare. x19 misura o testa, x21 accumulatore facoltativo, x24 residuo.\n"
        "; x20 cursore, x22 argv, x23 conteggio, x26 separatore. x0…x10, NZCV e x16 per lettura,\n"
        "; calcolo e stampa. SP ripristinato a ogni passo. Altri registri, inclusi x18 e x30,\n"
        "; e registri vettoriali preservati, con la convenzione di sistema per read e write.\n"
    )
    return registri + "(reset)\n".join(parti)

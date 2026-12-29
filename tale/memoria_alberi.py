# SPDX-License-Identifier: Apache-2.0
"""Induzione sulle celle vive durante la riduzione postfissa di un albero."""

from .dimostra import ErroreProva, _risolvi
from .riscontro_catene import _memoria


# L'invariante «ogni cella viva è inizializzata» è universale. Lo si
# istanzia sui due figli letti e su un indice arbitrario dell'area rimasta.
# La somma riguarda tutte e sole le misure degli alberi ancora sulla pila.
_ALBERI = """; Albero binario, pila di riduzione ARM64.
; Ipotesi: mmap riuscita, area privata contigua, allineata a 16 e disgiunta
; da SP e ingresso. I percorsi di uscita sono riscontrati nelle istruzioni.
(set-logic QF_AUFLIA)
(define-fun confine () Int 18446744073709551616)
(declare-const n Int)
(declare-const x27 Int)
(declare-const x24 Int)
(declare-const celle Int)
(declare-const foglie Int)
(declare-const somma Int)
(declare-const somme (Array Int Int))
(declare-const misure (Array Int Int))
(declare-const indice Int)
(declare-const scritta (Array Int Int))
(assert (<= 0 n 576460752303423486))
(define-fun spazio () Int (* (+ n 1) 16))
(define-fun x28 () Int (+ x27 spazio))
(assert (and (<= 0 x27) (= (mod x27 16) 0) (< x28 confine)))
(define-fun x25 () Int (+ x27 (* celle 16)))
(define-fun vive ((k Int) (resto Int) (s Int) (f Int)) Bool
  (and (<= 0 k (+ n 1)) (<= 0 resto n) (<= 0 s n) (= (+ resto s) n)
       (= f (+ k s)) (=> (= k 0) (= s 0))))
(define-fun misura ((k Int) (resto Int)) Int (+ (* 2 resto) (- (+ n 1) k)))
(define-fun interna ((p Int)) Bool (and (<= x27 p) (<= (+ p 16) x28) (= (mod p 16) 0)))
(define-fun vivo ((i Int) (quante Int)) Bool (and (<= 0 i) (< i quante)))
(define-fun inizializzata ((i Int)) Bool (= (select scritta i) 1))
(define-fun foglia () Bool (< x25 x28))
(define-fun nodo () Bool (and (> x24 0) (>= (- x25 x27) 32)))
(define-fun prima () Int (- celle 2))
(define-fun seconda () Int (- celle 1))
(define-fun cella ((i Int)) Int (+ x27 (* i 16)))
(define-fun fine () Bool (and (= x24 0) (= x25 (+ x27 16))))
(define-fun sinistra () Int (select misure prima))
(define-fun destra () Int (select misure seconda))
(define-fun unione () Int (+ sinistra destra 1))
(define-fun prefisso () Int (- somma sinistra destra))
(define-fun segna ((i Int)) Bool (= (select (store scritta i 1) indice) 1))
(assert (vive celle x24 somma foglie))
(assert (=> (vivo indice celle) (inizializzata indice)))
(assert (=> (vivo prima celle) (inizializzata prima)))
(assert (=> (vivo seconda celle) (inizializzata seconda)))
(assert (=> (vivo 0 celle) (inizializzata 0)))
(define-fun tratto ((p (Array Int Int)) (m (Array Int Int)) (i Int)) Bool
  (and (<= 0 (select p i)) (<= 0 (select m i))
       (= (+ (select p i) (select m i)) (select p (+ i 1)))))
; L'indice simbolico controlla anche i tratti non riscritti.
(assert (= (select somme 0) 0))
(assert (=> (vivo 0 celle) (tratto somme misure 0)))
(assert (= (select somme celle) somma))
(assert (=> (vivo indice celle) (tratto somme misure indice)))
(assert (=> nodo (and (tratto somme misure prima) (tratto somme misure seconda))))
(define-fun deposita ((i Int) (m Int) (s Int)) Bool
  (let ((p (store somme (+ i 1) s)) (d (store misure i m)))
    (and (= (select p 0) 0) (= (select p (+ i 1)) s)
         (=> (vivo indice (+ i 1)) (tratto p d indice)))))
(assert (not (and
  ; Riserva iniziale e indirizzi senza riporto a 64 bit.
  (vive 0 n 0 0) (<= 16 spazio 9223372036854775807)
  (<= x27 x25 x28) (= (mod x25 16) 0) (= (- x25 x27) (* celle 16))
  (<= 0 (misura celle x24) 9223372036854775807)
  (=> (< foglie (+ n 1)) foglia)
  (= nodo (and (> x24 0) (>= celle 2)))
  (= fine (and (= x24 0) (= celle 1)))
  ; Una foglia scrive due parole nella prima cella libera.
  (=> foglia (and
      (interna x25) (<= (+ x25 8 8) x28) (= (+ x25 16) (cella (+ celle 1)))
      (vive (+ celle 1) x24 somma (+ foglie 1))
      (deposita celle 0 somma)
      (=> (vivo indice (+ celle 1)) (segna celle))
      (= (misura (+ celle 1) x24) (- (misura celle x24) 1))))
  ; Una riduzione legge due celle vive e lascia il risultato al posto
  ; della prima. L'altra cella esce dal prefisso inizializzato.
  (=> nodo (and
      (interna (- x25 32)) (interna (- x25 16))
      (= (- x25 32) (cella prima)) (= (- x25 16) (cella seconda))
      (= (+ (cella prima) 16) (cella seconda)) (= (+ (cella seconda) 16) x25)
      (inizializzata prima) (inizializzata seconda)
      (<= 0 (+ sinistra destra) (- unione 1)) (<= 1 unione n)
      (= prefisso (select somme prima))
      (= (+ prefisso unione) (+ somma 1))
      (deposita prima unione (+ somma 1))
      (vive (- celle 1) (- x24 1) (+ prefisso unione) foglie)
      (=> (vivo indice (- celle 1)) (segna prima))
      (= (misura (- celle 1) (- x24 1)) (- (misura celle x24) 1))))
  ; Con una sola radice la somma coincide con la misura della radice.
  (=> fine (and (= celle 1) (interna x27) (inizializzata 0)
                (= (select misure 0) n) (= somma n) (= foglie (+ n 1)) (= (- x28 x27) spazio))))))
(check-sat)
"""


def verifica_memoria(temporanei: int) -> str:
    """Escludi anche esiti inconclusi prima di consegnare il piano."""
    if not 0 <= temporanei <= 2**63 - 32 or temporanei % 16:
        raise ErroreProva("Celle temporanee dell'albero non allineate.")
    lettore = _memoria(temporanei)
    risposta = _risolvi(_ALBERI)
    if risposta == "sat":
        raise ErroreProva("La riduzione dell'albero può superare i limiti della memoria.")
    if risposta != "unsat":
        raise ErroreProva(f"Prova di memoria dell'albero inconclusa, risposta di z3: {risposta!r}")
    return lettore + "(reset)\n" + _ALBERI

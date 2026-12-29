# SPDX-License-Identifier: Apache-2.0
"""Memoria e terminazione delle chiamate sospese su pila privata."""

from .dimostra import ErroreProva, _risolvi
from .riscontro_catene import _memoria


# Una sospensione con due figli contiene una seconda chiamata ancora
# da iniziare. Perciò diminuire il solo parametro non basta a motivare
# anche il ritorno dal primo figlio e la ripresa del secondo.
_SOSPENSIONI = """; Ricorsione scalare con continuazioni esplicite ARM64.
; Ipotesi: mmap riuscita, riserva privata allineata e distinta da SP e ingresso.
; L'invariante delle celle vive si istanzia sulla cima e su un indice arbitrario.
(set-logic QF_AUFLIA)
(define-fun confine () Int 18446744073709551616)
(declare-const radice Int)
(declare-const x27 Int)
(declare-const profondita Int)
(declare-const n Int)
(declare-const primo Int)
(declare-const secondo Int)
(declare-const due Bool)
(declare-const indice Int)
(declare-const padri (Array Int Int))
(declare-const fasi (Array Int Int))
(declare-const risultati (Array Int Int))
(declare-const x0 Int)
(assert (<= 0 radice 288230376151711742))
(assert (<= 1 primo 9223372036854775807))
(assert (<= 1 secondo 9223372036854775807))
(assert (<= (- 9223372036854775808) x0 9223372036854775807))
(define-fun x24 () Int (* (+ radice 1) 32))
(define-fun x28 () Int (+ x27 x24))
(assert (and (<= 0 x27) (= (mod x27 16) 0) (< x28 confine)))
(define-fun posto ((k Int)) Int (+ x27 (* k 32)))
(define-fun interna ((p Int)) Bool (and (<= x27 p) (<= (+ p 32) x28) (= (mod p 16) 0)))
(define-fun viva ((i Int) (k Int)) Bool (and (<= 0 i) (< i k)))
(define-fun stato ((k Int) (m Int)) Bool (and (<= 0 k radice) (<= 0 m (- radice k))))
(define-fun fase_valida ((f Int)) Bool (or (= f 0) (and due (= f 1))))
(define-fun pronta ((i Int)) Bool
  (and (stato i (select padri i)) (fase_valida (select fasi i))
       (<= (- 9223372036854775808) (select risultati i) 9223372036854775807)))
(define-fun x25 () Int (posto profondita))
(define-fun cima () Int (- profondita 1))
(define-fun padre () Int (select padri cima))
(define-fun fase () Int (select fasi cima))
(define-fun riprende () Bool (and due (= fase 0)))
(assert (stato profondita n))
(assert (=> (viva indice profondita) (pronta indice)))
(assert (=> (viva cima profondita) (pronta cima)))
; Dal contratto: il passo è possibile solo con figli nel dominio.
(define-fun passo () Bool (and (>= n primo) (=> due (>= n secondo))))
(assert (=> (> profondita 0) (and (>= padre primo) (=> due (>= padre secondo)))))
(define-fun figlio1 () Int (- n primo))
(define-fun figlio2 () Int (- padre secondo))
; STP inizializza parametro, esito provvisorio e fase. Dopo il primo
; ritorno STR conserva il padre e sostituisce esito e fase nella cima.
(define-fun inserisci () Bool
  (and (= (select (store padri profondita n) indice) n)
       (= (select (store risultati profondita 0) indice) 0)
       (= (select (store fasi profondita 0) indice) 0)))
(define-fun aggiorna () Bool
  (and (= (select (store risultati cima x0) indice) x0)
       (= (select (store fasi cima 1) indice) 1)))
(define-fun preserva ((i Int)) Bool
  (and (pronta indice)
       (= (select (store padri i n) indice) (select padri indice))
       (= (select (store risultati i x0) indice) (select risultati indice))
       (= (select (store fasi i 1) indice) (select fasi indice))))
; Per induzione scegli C(0)=3 e C(n+1)=3*C(n). I pesi matematici non
; usano registri. Qui basta l'istanza locale valida per ogni figlio proprio.
(declare-const costo Int)
(declare-const costo1 Int)
(declare-const costo2 Int)
(declare-const prefisso Int)
(assert (and (>= prefisso 0) (>= costo 3) (>= costo1 3) (>= costo2 3)))
(assert (=> passo (and (<= (* 3 costo1) costo) (=> due (<= (* 3 costo2) costo)))))
(define-fun sospesa () Int (ite due (+ costo2 2) 1))
(assert (not (and
  ; Primo ingresso e limite escluso anche con l'ultima misura consentita.
  (stato 0 radice) (<= 32 x24 9223372036854775807)
  (<= x27 x25 x28) (= (- x25 x27) (* profondita 32))
  (= (= x25 x27) (= profondita 0)) (= (- x28 x27) x24)
  ; Passo: scorri le due coppie, conserva le celle precedenti.
  (=> passo (and
      (interna x25) (<= (+ x25 16 16) x28)
      (= (+ x25 32) (posto (+ profondita 1)))
      (stato (+ profondita 1) figlio1)
      (=> (viva indice (+ profondita 1))
          (ite (= indice profondita) inserisci (preserva profondita)))
      (< (+ prefisso costo1 sospesa) (+ prefisso costo))))
  ; Il caso base consegna un risultato e azzera il costo del corpo.
  (< prefisso (+ prefisso costo))
  ; Al ritorno, la pila vuota va all'uscita senza letture. Ogni altro
  ; cammino accede solo alla cima, inizializzata da un passo precedente.
  (=> (not (= x25 x27)) (and
      (>= (- x25 x27) 32) (= (- x25 32) (posto cima)) (interna (- x25 32))
      (pronta cima) (< (+ (- x25 32) 16 8) x25)
      (=> riprende (and
          (stato profondita figlio2) (= (+ (- x25 32) 32) x25)
          (=> (viva indice profondita)
              (ite (= indice cima) aggiorna (preserva cima)))
          (< (+ prefisso costo2 1) (+ prefisso sospesa))))
      (=> (not riprende) (and
          (stato cima padre) (=> (viva indice cima) (pronta indice))
          (< prefisso (+ prefisso 1)))))))))
(check-sat)
"""


def verifica_memoria(temporanei: int) -> str:
    if not 0 <= temporanei <= 2**63 - 32 or temporanei % 16:
        raise ErroreProva("Celle temporanee della funzione ricorsiva non allineate.")
    lettore = _memoria(temporanei)
    risposta = _risolvi(_SOSPENSIONI)
    if risposta == "sat":
        raise ErroreProva("La ricorsione può perdere la misura o superare i limiti della pila.")
    if risposta != "unsat":
        raise ErroreProva(f"Prova di memoria delle sospensioni inconclusa, risposta di z3: {risposta!r}")
    return lettore + "(reset)\n" + _SOSPENSIONI

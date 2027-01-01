# SPDX-License-Identifier: Apache-2.0
"""Memoria e terminazione delle chiamate sospese su pila privata."""

from .dimostra import ErroreProva, _risolvi
from .modello import _PAROLE_SOSPESE
from .riscontro_catene import _memoria


def _modello(cornice, arita, *, compatta=False, parametri=1, generale=False, larghezze=(),
             pubblici=1, esiti=(), uscite=1, condizioni=()):
    """Ogni funzione possiede un intervallo consecutivo di fasi."""
    massimo = max(arita)
    limite = (2**63 - 1) // cornice - 1
    fattore = massimo + 1
    intervalli = []
    inizio = 0
    for i, figli in enumerate(arita):
        firma = f" (= parametri {larghezze[i]})" if larghezze else ""
        if esiti:
            posizioni = []
            letture = []
            offset = 0
            for fase, parole in enumerate(esiti[i]):
                posizioni.append(f"(and (= fase {inizio + fase}) (= esiti {parole}) (= precedenti {offset}))")
                # La ripresa legge le parole in ordine d'indice. L'offset
                # atteso della chiamata successiva è la fine di questa.
                letture.append(f"(=> (= (+ fase 1) {inizio + fase + 1}) (= dopo {offset + parole}))")
                offset += parole
            firma += (f" (= totale {offset}) (=> (> profondita 0) (or {' '.join(posizioni)}))"
                      f" (=> (> profondita 0) (and {' '.join(letture)}))")
        intervalli.append(f"(and (= origine {inizio}) (= figli {figli}){firma})")
        inizio += figli
    if compatta:
        # Una funzione autonoma con uno o due figli privilegia i registri.
        intervalli = ["(and (= origine 0) (= figli (ite due 2 1)))"]
        iniziale, successiva, marcatore = "0", "1", 16
        indirizzo = "8"
        sospesa = "(ite due (+ costo2 2) 1)"
        conserva = "1"
    else:
        iniziale, successiva = "origine", "(+ fase 1)"
        marcatore = 0 if larghezze else 8 * parametri
        primo_esito = "(+ 8 (* parametri 8))" if larghezze else str(marcatore + 8)
        indirizzo = f"(+ {primo_esito} (* posizione 8))"
        sospesa = "(ite due (+ costo2 2 futuri) 1)"
        conserva = "(+ 1 futuri)"

    # padri è la misura matematica, che può differire da tutti i registri.
    # Per ogni parametro conserviamo una copia logica e verifichiamo la
    # lettura all'indirizzo effettivo dopo ciascuna scrittura sulla cornice.
    dichiara = []
    pronta, inserisci, aggiorna = [], [], []
    preserva, ripristina = [], []
    registri = () if larghezze else ("x19", "x21", "x12", "x13")[:parametri]
    deposito = "risultati"
    # Le parole distinte di una coppia STP si possono depositare
    # in entrambi gli ordini. La parola alta viene rappresentata per prima.
    for i in reversed(range(len(registri))):
        deposito = f"(store {deposito} (+ x25 {8 * i}) {registri[i]})"
    for i, registro in enumerate(registri):
        nome = "altri" if i == 1 else f"valore{i}"
        campo = "dato" if i == 1 else f"dato{i}"
        dichiara.extend((
            f"(declare-const {nome} (Array Int Int))",
            f"(declare-const {registro} Int)",
            f"(assert (<= (- 9223372036854775808) {registro} 9223372036854775807))",
            f"(define-fun {campo} ((i Int)) Int (+ (posto i) {8*i}))",
        ))
        pronta.append(f"(= (select risultati ({campo} i)) (select {nome} i))")
        inserisci.append(f"(= (select depositati ({campo} indice)) (select (store {nome} profondita {registro}) indice))")
        aggiorna.append(f"(= (select avanzati ({campo} cima)) (select {nome} cima))")
        preserva.append(f"(and (= (select (store {nome} i {registro}) indice) (select {nome} indice))"
                        f" (<= (+ ({campo} indice) 8) (posto i)))")
        ripristina.append(f"(= (select (store risultati (+ (posto cima) {marcatore}) x0) ({campo} cima))"
                          f" (select {nome} cima))")
    a_capo = "\n       "
    trasferimento = ""
    if larghezze:
        # k è una parola arbitraria della firma. La STR della fase è
        # separata da tutti i dati e i risultati partono dopo l'ultimo.
        capacita = max(larghezze)
        spazio_dati = 16 * ((capacita + 1) // 2)
        massima_uscita = max((max(riga) for riga in esiti), default=0)
        blocco = spazio_dati + 16 * ((massima_uscita + 1) // 2)
        inizio_uscita = 32 + 16 * ((pubblici + 1) // 2)
        ingresso = inizio_uscita + 16 * ((uscite + 1) // 2)
        if esiti:
            dichiara.extend((
                "(declare-const esiti Int)",
                "(declare-const precedenti Int)",
                "(declare-const totale Int)",
                "(declare-const dopo Int)",
                "(assert (=> (= profondita 0) (and (= precedenti 0) (= esiti 1))))",
            ))
        dichiara.extend((
            "(declare-const k Int)",
            "(declare-const sp Int)",
            "(declare-const dati (Array Int Int))",
            "(declare-const valori (Array Int Int))",
            f"(assert (and (<= {blocco} sp (- confine {ingresso})) (= (mod sp 16) 0)))",
            "(define-fun dato ((i Int)) Int (+ (posto i) 8 (* k 8)))",
        ))
        deposito = "(store risultati (+ x25 8 (* k 8)) (select dati k))"
        pronta.append("(= (select risultati (dato i)) (select valori i))")
        inserisci.append("(= (select depositati (dato indice)) (select (store valori profondita (select dati k)) indice))")
        aggiorna.append("(= (select avanzati (dato cima)) (select valori cima))")
        preserva.append("(and (= (select (store valori i (select dati k)) indice) (select valori indice))"
                        " (<= (+ (dato indice) 8) (posto i)))")
        # La ripresa composta legge il marcatore e lo lascia intatto.
        if not esiti:
            ripristina.append("(= (select (store risultati (posto cima) x0) (dato cima)) (select valori cima))")
        trasferimento = f"""
(declare-const ingresso (Array Int Int))
(declare-const copie Int)
(assert (and (<= 0 k (- parametri 1)) (<= 1 copie {max(larghezze)})))
(define-fun fondo () Int (- sp {blocco}))
(define-fun deposito ((i Int)) Int (+ fondo (* 8 i)))
; mmap privata non si sovrappone al blocco temporaneo né al canale pubblico.
(assert (=> (not riporto) (or (<= x28 fondo) (<= (+ sp {ingresso}) x27))))
(define-fun primo_padre () Int (+ x25 8))
(define-fun altro_padre () Int (+ (posto cima) 8))
(define-fun lettura_intatta ((base Int) (j Int)) Bool
  (let ((lettura (+ base (* k 8))))
    (and (or (<= (+ lettura 8) fondo) (<= sp lettura))
         (= (select (store ingresso (deposito j) (select dati j)) lettura)
            (select ingresso lettura)))))
(define-fun trasferimento () Bool
  (and (<= 0 fondo sp) (= (mod fondo 16) 0) (= (+ fondo {blocco}) sp)
       (<= fondo (deposito k) (- (+ fondo {spazio_dati}) 8))
       (<= (+ x25 8 (* k 8) 8) (+ x25 {cornice}))
       (=> (<= 0 parola (- copie 1))
           (and (<= fondo (deposito parola) (- (+ fondo {spazio_dati}) 8))
                (=> (not riporto)
                    (and (=> passo (lettura_intatta primo_padre parola))
                         (=> (and (> profondita 0) riprende) (lettura_intatta altro_padre parola))))
                ; All'ingresso x20 punta oltre il testo pubblico. Con uno
                ; o due dati il trasferimento parte invece dai registri.
                (=> (< k {pubblici}) (lettura_intatta (+ sp 32) parola))
                (= (select (store ingresso (deposito parola) (select dati parola)) (deposito parola))
                   (select dati parola))
                (=> (< k parola)
                    (and (<= (+ (deposito k) 8) (deposito parola))
                         (= (select (store ingresso (deposito parola) (select dati parola)) (deposito k))
                            (select ingresso (deposito k)))))))))
"""
    elif generale:
        # STR deposita in ordine, LDR riprende in ordine inverso.
        # Lo spazio massimo delle espressioni annidate è verificato dal lettore.
        trasferimento = f"""
(declare-const sp Int)
(declare-const ingresso (Array Int Int))
(declare-const dati (Array Int Int))
(declare-const k Int)
(assert (and (<= {16*parametri} sp (- confine 1)) (= (mod sp 16) 0)))
(define-fun deposito ((i Int)) Int (- sp (* 16 (+ i 1))))
(define-fun fondo () Int (- sp {16*parametri}))
(define-fun carico ((i Int)) Int (+ fondo (* 16 (- {parametri-1} i))))
(define-fun trasferimento () Bool
  (and (<= 0 fondo sp) (= (mod fondo 16) 0) (= (+ fondo {16*parametri}) sp)
       (=> (<= 0 k {parametri-1})
           (and (= (deposito k) (carico k)) (<= fondo (deposito k) (- sp 16))
                (= (select (store ingresso (deposito k) (select dati k)) (carico k)) (select dati k))
                (=> (<= 0 parola (- k 1)) (<= (+ (deposito k) 16) (deposito parola)))))))
"""
    consegna = ""
    if esiti:
        # L'indice simbolico copre tutte le proiezioni, compresi il
        # discriminante e le parole inattive di una variante. La STR del
        # padre parte solo dopo l'ultima LDR dell'esito del figlio.
        consegna = f"""
(declare-const campo_figlio Int)
(declare-const campo_radice Int)
(declare-const larghezza_padre Int)
(assert (<= 1 larghezza_padre {massima_uscita}))
(define-fun provvisorio ((j Int)) Int (+ fondo {spazio_dati} (* j 8)))
(define-fun dato_figlio ((j Int)) Int (+ (posto cima) 8 (* parametri 8) (* precedenti 8) (* j 8)))
(define-fun canale ((j Int)) Int (+ fondo {blocco + inizio_uscita} (* j 8)))
; Guardia e trasferimento leggono soltanto i parametri e gli esiti
; completati prima di questa visita. I riferimenti sono riscontrati dal
; lettore; parola scorre simbolicamente l'intero prefisso disponibile.
(define-fun prefisso_leggibile () Bool
  (=> (and (> profondita 0) (<= 0 parola (- precedenti 1)))
      (let ((vecchia (+ (posto cima) 8 (* parametri 8) (* parola 8))))
        (and (<= (+ (posto cima) 8 (* parametri 8)) vecchia (- x25 8))
             (<= (+ vecchia 8) (dato_figlio 0))
             (=> (<= 0 indice (- copie 1))
                 (= (select (store risultati (deposito indice) x0) vecchia)
                    (select risultati vecchia)))))))
(define-fun copia_figlio () Bool
  (=> (<= 0 campo_figlio (- esiti 1))
      (let ((lettura (provvisorio campo_figlio)) (scrittura (dato_figlio campo_figlio)))
        (and (<= (+ fondo {spazio_dati}) lettura (- sp 8))
             (<= (+ (posto cima) 8 (* parametri 8)) scrittura (- x25 8))
             (< (dato cima) scrittura)
             (=> (<= 0 parola (- precedenti 1))
                 (let ((vecchia (+ (posto cima) 8 (* parametri 8) (* parola 8))))
                   (and (<= (+ vecchia 8) scrittura)
                        (= (select (store risultati scrittura x0) vecchia) (select risultati vecchia))
                        (= (select (store risultati (posto cima) (+ fase 1)) vecchia)
                           (select risultati vecchia)))))
             (let ((valore (ite omesso 0 (select ingresso lettura))))
               (= (select (store risultati scrittura valore) scrittura)
                  (ite omesso 0 (select ingresso lettura))))
             (=> omesso
                 (and (= (select (store ingresso lettura 0) lettura) 0)
                      (=> (<= 0 parola (- campo_figlio 1))
                          (= (select (store ingresso lettura 0) (provvisorio parola))
                             (select ingresso (provvisorio parola))))))
             (= (select (store risultati scrittura (select ingresso lettura)) (dato cima))
                (select valori cima))
             (=> (<= 0 parola (- campo_figlio 1))
                 (<= (+ (dato_figlio parola) 8) scrittura))
             (=> (<= 0 parola (- larghezza_padre 1))
                 (and (or (<= (+ scrittura 8) fondo) (<= sp scrittura))
                      (= (select (store risultati (provvisorio parola) x0) scrittura)
                         (select risultati scrittura))))))))
(define-fun espressioni_separate () Bool
  (=> (<= 0 parola (- larghezza_padre 1))
      (and (<= (+ fondo {spazio_dati}) (provvisorio parola) (- sp 8))
           (<= (+ (deposito k) 8) (provvisorio parola))
           (= (select (store ingresso (provvisorio parola) x0) (deposito k))
              (select ingresso (deposito k)))
           (=> (<= 0 indice (- parola 1))
               (<= (+ (provvisorio indice) 8) (provvisorio parola))))))
(define-fun copia_radice () Bool
  (=> (<= 0 campo_radice {uscite - 1})
      (let ((lettura (provvisorio campo_radice)) (scrittura (canale campo_radice)))
        (and (<= (+ fondo {spazio_dati}) lettura (- sp 8))
             (<= (+ sp {inizio_uscita}) scrittura (- (+ sp {ingresso}) 8))
             (= (select (store ingresso scrittura (select ingresso lettura)) scrittura)
                (select ingresso lettura))
             (=> (<= 0 parola {uscite - 1})
                 (= (select (store ingresso scrittura x0) (provvisorio parola))
                    (select ingresso (provvisorio parola))))))))
"""
    if esiti:
        indirizzo = "(+ 8 (* parametri 8) (* precedenti 8))"
    origine_esiti = "8" if compatta else f"(+ {primo_esito} (* i 8))"
    ultimo = ("true" if compatta or esiti else
              f"(= (select (store risultati (+ (posto cima) {marcatore}) x0) (+ (posto cima) {marcatore})) x0)")
    if esiti:
        # posizione conta le chiamate, precedenti conta le parole. La
        # fase successiva conserva il primo esito anche se la firma cambia.
        avanza_esito = "(= dopo (+ precedenti esiti))"
        chiudi_esito = "(= (+ precedenti esiti) totale)"
    else:
        avanza_esito = f"""(=> (and (<= 0 parola) (< parola (+ posizione 1)))
              (and (ite (ricevuto parola)
                        (= (select salvati (esito cima parola)) (select risultati (esito cima parola)))
                        (= (select salvati (esito cima parola)) x0))
                   (<= (+ (campo parola) 8) (+ scrittura 8))))"""
        chiudi_esito = f"""(=> (and (<= 0 parola) (< parola figli))
              (ite (= parola posizione)
                   {ultimo}
                   (and (ricevuto parola) (<= (* parametri 8) (campo parola) (- {cornice} 8))
                        (not (= (campo parola) {marcatore})))))"""
    percorsi = ""
    if condizioni:
        fasi_condizionate = " ".join(f"(= f {i})" for i, cond in enumerate(condizioni) if cond)
        percorsi = f"""
; Il figlio omesso consuma la fase e restituisce parole nulle. Non
; esegue il proprio corpo né richiede che gli argomenti siano nel dominio.
(define-fun condizionata ((f Int)) Bool (or {fasi_condizionate or "false"}))
(declare-const esegui_primo Bool)
(declare-const esegui_prossimo Bool)
(declare-const omesso Bool)
(assert (=> (not esegui_primo) (condizionata origine)))
(assert (=> (not esegui_prossimo) (and riprende (condizionata (+ fase 1)))))
(assert (=> omesso (and (> profondita 0) (condizionata fase))))
"""
    else:
        percorsi = """
(define-fun omesso () Bool false)
(define-fun esegui_primo () Bool true)
(define-fun esegui_prossimo () Bool true)
"""
    # La moltiplicazione e gli spostamenti di x25 usano lo stesso
    # registro da 4096 byte in poi. Il passo logico di posto(k) è calcolato
    # separatamente, così un troncamento dell'immediato genera un testimone.
    riserva = ""
    passo_byte = str(cornice)
    if cornice >= 4096:
        passo_byte = "x26"
        riserva = f"""
(define-fun x26 () Int {cornice})
(define-fun ricostruito () Int (+ {cornice % 65536} (* 65536 {cornice // 65536})))
(declare-const richiesta Int)
(assert (<= (- 9223372036854775808) richiesta 9223372036854775807))
(define-fun misura64 () Int (ite (< richiesta 0) (+ confine richiesta) richiesta))
(define-fun capienza () Bool
  (and (= x26 ricostruito)
       (= (<= misura64 {limite}) (and (>= richiesta 0) (< (* (+ richiesta 1) x26) 9223372036854775808)))
       (<= (* (+ {limite} 1) x26) 9223372036854775807)
       (< 9223372036854775807 (* (+ {limite} 2) x26))))
; STR con immediato in parole oppure con scarto in byte ricostruito
; da MOVZ e MOVK. La successiva lettura parte otto byte dopo la fase.
(define-fun scarto ((i Int)) Int
  (ite (< i 4096) (* 8 i)
       (+ (mod (* i 8) 65536) (* 65536 (div (* i 8) 65536)))))
(define-fun parola_interna ((i Int) (puntatore Int)) Bool
  (=> (<= 1 i {cornice//8-1})
      (and (<= 8 (scarto i) (- x26 8)) (= (mod (scarto i) 8) 0)
           (= (+ puntatore (scarto i)) (+ puntatore 8 (* (- i 1) 8)))
           (=> (< x27 puntatore)
               (<= (- puntatore x26) (+ (- puntatore x26) (scarto i)) (- puntatore 8))))))
"""
    return f"""; Ricorsione con continuazioni esplicite ARM64.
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
(declare-const origini (Array Int Int))
(declare-const prefissi (Array Int Int))
(declare-const risultati (Array Int Int))
(declare-const x0 Int)
(assert (<= 0 radice {limite}))
(assert (<= 1 primo 9223372036854775807))
(assert (<= 1 secondo 9223372036854775807))
(assert (<= (- 9223372036854775808) x0 9223372036854775807))
{"(declare-const parametri Int)" if larghezze else f"(define-fun parametri () Int {parametri})"}
{riserva}
(define-fun x24 () Int (* (+ radice 1) {passo_byte}))
(define-fun x28 () Int (+ x27 x24))
(define-fun riporto () Bool (>= x28 confine))
(define-fun somma64 () Int (ite riporto (- x28 confine) x28))
(assert (and (<= 0 x27) (< x27 confine) (= (mod x27 16) 0)))
(define-fun posto ((k Int)) Int (+ x27 (* k {cornice})))
{a_capo.join(dichiara)}
(define-fun interna ((p Int)) Bool (and (<= x27 p) (<= (+ p {cornice}) x28) (= (mod p 16) 0)))
(define-fun viva ((i Int) (k Int)) Bool (and (<= 0 i) (< i k)))
(define-fun stato ((k Int) (m Int)) Bool (and (<= 0 k radice) (<= 0 m (- radice k))))
(define-fun fase_valida ((f Int)) Bool (<= 0 f {inizio-1}))
(define-fun pronta ((i Int)) Bool
  (and (stato i (select padri i)) (fase_valida (select fasi i))
       {a_capo.join(pronta)}
       (= (select fasi i) (+ (select origini i) (select prefissi i)))
       (<= 0 (select prefissi i) {massimo-1})))
(define-fun x25 () Int (posto profondita))
(define-fun cima () Int (- profondita 1))
(define-fun padre () Int (select padri cima))
(define-fun fase () Int (select fasi cima))
(declare-const origine Int)
(declare-const figli Int)
(declare-const parola Int)
(assert (or {" ".join(intervalli)}))
(assert (= due (> figli 1)))
(define-fun posizione () Int (- fase origine))
(assert (=> (> profondita 0) (= origine (select origini cima))))
(assert (=> (> profondita 0) (<= 0 posizione (- figli 1))))
(define-fun riprende () Bool (< posizione (- figli 1)))
{percorsi}
(assert (ite omesso (<= 1 profondita (+ radice 1)) (stato profondita n)))
(assert (=> (viva indice profondita) (pronta indice)))
(assert (=> (viva cima profondita) (pronta cima)))
; Il contratto istanzia la decrescita solo lungo gli archi attivi.
(define-fun passo () Bool (and (not omesso) (=> esegui_primo (>= n primo))
                              (=> (and due esegui_prossimo) (>= n secondo))))
(assert (=> (and (> profondita 0) riprende esegui_prossimo) (>= padre secondo)))
(define-fun figlio1 () Int (- n primo))
(define-fun figlio2 () Int (- padre secondo))
{trasferimento}
{consegna}
; origini e prefissi sono variabili di prova. Il prefisso parte da zero,
; cresce dopo ogni STR e conta solo gli esiti scritti nella stessa cornice.
(define-fun scrittura () Int {indirizzo})
(define-fun campo ((i Int)) Int {origine_esiti})
(define-fun esito ((p Int) (i Int)) Int (+ (posto p) (campo i)))
(define-fun nuova () Int (+ (posto cima) scrittura))
(define-fun salvati () (Array Int Int) (store risultati nuova x0))
(define-fun depositati () (Array Int Int) (store {deposito} (+ x25 {marcatore}) {iniziale}))
(define-fun avanzati () (Array Int Int) (store salvati (+ (posto cima) {marcatore}) {successiva}))
(define-fun scritti () Int (select prefissi cima))
(define-fun ricevuto ((i Int)) Bool (<= 0 i (- scritti 1)))
(define-fun inserisci () Bool
  (and (= (select (store padri profondita n) indice) n)
       {a_capo.join(inserisci)}
       (= (select (store prefissi profondita 0) indice) 0)
       (= (select (store origini profondita origine) indice) origine)
       (= (select (store fasi profondita {iniziale}) indice) {iniziale})))
(define-fun aggiorna () Bool
  (and (= (select salvati (esito cima {"precedenti" if esiti else "posizione"})) x0)
       {a_capo.join(aggiorna)}
       (= (select (store prefissi cima (+ scritti 1)) indice) (+ posizione 1))
       (= (select (store fasi cima {successiva}) indice) (+ fase 1))))
(define-fun preserva ((i Int) (f Int) (p Int)) Bool
  (and (pronta indice)
       (= (select (store padri i n) indice) (select padri indice))
       {a_capo.join(preserva)}
       (= (select (store prefissi i p) indice) (select prefissi indice))
       (= (select (store fasi i f) indice) (select fasi indice))
       (=> (and (<= 0 parola) (< parola (select prefissi indice)))
           (< (esito indice parola) (posto i)))))
; Per M={massimo} figli scegli C(0)=M+1 e C(n+1)=(M+1)*C(n). Il peso della cornice
; è uno più la somma di C(figlio)+1 sui richiami ancora da avviare. Tutto il
; gruppo usa la stessa misura. Il peso matematico non occupa registri.
; Al primo ingresso costo1 e costo2 rappresentano i pesi di un figlio e
; del successivo, se esiste. futuri è la somma dei pesi e dei gettoni
; dei restanti M-2 figli al massimo. Al ritorno si istanzia costo2 col
; prossimo figlio del padre recuperato. Il resto della somma si conserva.
(declare-const costo Int)
(declare-const costo1 Int)
(declare-const costo2 Int)
(declare-const prefisso Int)
(declare-const futuri Int)
(assert (and (>= prefisso 0) (>= costo {fattore}) (ite esegui_primo (>= costo1 {fattore}) (= costo1 0))
             (ite esegui_prossimo (>= costo2 {fattore}) (= costo2 0))))
(assert (=> passo (and (<= (* {fattore} costo1) costo) (=> due (<= (* {fattore} costo2) costo)))))
(assert (and (>= futuri 0) (=> (<= figli 2) (= futuri 0))))
; A misura zero non è possibile una discesa effettiva: ogni
; fratello ancora da visitare pesa soltanto il suo gettone di ripresa.
(assert (=> (and passo (= n 0) (> figli 2)) (= futuri (- figli 2))))
(assert (=> (and passo (> n 0)) (>= costo {fattore*fattore})))
(assert (=> passo (<= (* {fattore} futuri) (* {max(0, massimo - 2)} (+ costo {fattore})))))
(define-fun sospesa () Int {sospesa})
(assert (not (and
  ; Primo ingresso e limite escluso anche con l'ultima misura consentita.
  {"trasferimento" if trasferimento else "true"}
  (stato 0 radice) (<= {cornice} x24 9223372036854775807)
  {"capienza" if riserva else "true"}
  (<= 0 somma64 (- confine 1)) (= riporto (< somma64 x27))
  (=> (not riporto) (and
  (<= x27 x25 x28) (= (- x25 x27) (* profondita {cornice}))
  {"(parola_interna parola x25)" if riserva else "true"}
  (= (= x25 x27) (= profondita 0)) (= (- x28 x27) x24)
  (<= 1 figli {massimo}) (<= 0 origine) (<= (+ origine figli) {inizio})
  (<= {"0" if larghezze else "(* parametri 8)"} {marcatore} (- {cornice} 8))
  ; La misura è distinta dai parametri. Ogni parola del padre
  ; precede sia la fase sia il primo risultato scritto nella cella.
  (<= 1 parametri 256)
  {"(and (<= 1 esiti 128) prefisso_leggibile espressioni_separate (=> (= profondita 0) copia_radice))" if esiti else "true"}
  ; Passo: scrivi la cornice soltanto con spazio sufficiente.
  (=> passo (and
      (>= (- x28 x25) {cornice}) (interna x25) (<= (+ x25 {marcatore} 8) x28)
      (= (+ x25 {cornice}) (posto (+ profondita 1)))
      (ite esegui_primo (stato (+ profondita 1) figlio1)
           (<= (+ profondita 1) (+ radice 1)))
      (=> (viva indice (+ profondita 1))
          (ite (= indice profondita) inserisci (preserva profondita {iniziale} 0)))
      (< (+ prefisso costo1 sospesa) (+ prefisso costo))))
  ; Il caso base consegna un risultato e azzera il costo del corpo.
  (< prefisso (+ prefisso costo))
  ; Al ritorno, la pila vuota va all'uscita senza letture. Ogni altro
  ; cammino accede solo alla cima, inizializzata da un passo precedente.
  (=> (not (= x25 x27)) (and
      (>= (- x25 x27) {cornice}) (= (- x25 {cornice}) (posto cima)) (interna (- x25 {cornice}))
      (pronta cima) (= scritti posizione) (<= (+ (- x25 {cornice}) {marcatore} 8) x25)
      {"(and copia_figlio (=> (= posizione 0) (= precedenti 0)) (= riprende (< (+ precedenti esiti) totale)))" if esiti else "true"}
      (=> riprende (and
          (ite esegui_prossimo (stato profondita figlio2)
               (<= 1 profondita (+ radice 1))) (= (+ (- x25 {cornice}) {cornice}) x25)
          (<= 0 posizione (- figli 2)) (< (+ fase 1) (+ origine figli))
          (<= (* parametri 8) scrittura (- {cornice} 8)) (not (= scrittura {marcatore}))
          {avanza_esito}
          (=> (viva indice profondita)
              (ite (= indice cima) aggiorna (preserva cima (+ fase 1) (+ scritti 1))))
          (< (+ prefisso costo2 {conserva}) (+ prefisso sospesa))))
      (=> (not riprende) (and
          (= posizione (- figli 1))
          {a_capo.join(ripristina)}
          {chiudi_esito}
          (stato cima padre) (=> (viva indice cima) (pronta indice))
          (< prefisso (+ prefisso 1)))))))))))
(check-sat)
"""


_SOSPENSIONI = _modello(32, (2,), compatta=True)


def verifica_memoria(temporanei: int, cornice=32, arita=(2,), parametri=1, *,
                     generale=False, pubblici=1, esiti=(), uscite=0, condizioni=()) -> str:
    uscite = uscite or int(pubblici > 2)
    spazio = 16 * ((pubblici + 1) // 2 + (uscite + 1) // 2) if uscite else 0
    if not 0 <= temporanei <= 2**63 - 32 - spazio or temporanei % 16:
        raise ErroreProva("Celle temporanee della funzione ricorsiva non allineate.")
    if isinstance(parametri, int):
        parametri = (parametri,) * len(arita)
    esiti = tuple((n,) if isinstance(n, int) else n for n in esiti)
    if esiti and (len(esiti) != len(arita) or any(len(r) != n for r, n in zip(esiti, arita))
                  or not 1 <= uscite <= 128 or not any(uscite in r for r in esiti)
                  or not all(1 <= n <= 128 for r in esiti for n in r)):
        raise ErroreProva("Dimensioni non valide per i risultati del gruppo ricorsivo.")
    if condizioni and (not esiti or len(condizioni) != sum(arita) or not all(isinstance(c, bool) for c in condizioni)):
        raise ErroreProva("Le guardie non corrispondono alle discese della ricorsione.")
    parole = tuple(sum(r) + 1 for r in esiti) if esiti else arita
    if (not 1 <= pubblici <= 256 or not arita or min(arita) < 1 or sum(arita) > 4096
            or len(parametri) != len(arita) or not all(1 <= n <= 256 for n in parametri)
            or any(m + n - 1 > _PAROLE_SOSPESE for m, n in zip(parole, parametri))
            or cornice != max(16 * max(2, (m + n + 1) // 2) for m, n in zip(parole, parametri))):
        raise ErroreProva("Dimensioni non valide per una cornice di ricorsione.")
    # Dopo il testo, ingressi e uscita occupano blocchi allineati distinti.
    lettore = _memoria(temporanei + spazio)
    if esiti or max(parametri) > 4 or len(set(parametri)) > 1:
        if temporanei < 16 * ((max(parametri) + 1) // 2 + (max((max(r) for r in esiti), default=0) + 1) // 2):
            raise ErroreProva("Il blocco di appoggio non contiene tutti gli argomenti.")
        sospensioni = _modello(cornice, arita, larghezze=parametri, pubblici=pubblici, esiti=esiti, uscite=uscite,
                                 condizioni=condizioni)
    elif not generale and parametri == (1,) and max(arita) <= 2:
        sospensioni = _SOSPENSIONI
    else:
        sospensioni = _modello(cornice, arita, parametri=parametri[0], generale=generale)
    risposta = _risolvi(sospensioni)
    if risposta == "sat":
        raise ErroreProva("La ricorsione può perdere la misura o superare i limiti della pila.")
    if risposta != "unsat":
        raise ErroreProva(f"Prova di memoria delle sospensioni inconclusa, risposta di z3: {risposta!r}")
    return lettore + "(reset)\n" + sospensioni

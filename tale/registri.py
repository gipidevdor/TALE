# SPDX-License-Identifier: Apache-2.0
"""Effetto delle sequenze di chiamata privata riconosciute dal riscontro."""

from .dimostra import ErroreProva, _risolvi


# Due celle da 16 byte bastano per i salvataggi. La prima, quando serve,
# ospita anche il primo argomento prima che BL apra la nuova chiamata.
# Le espressioni annidate restituiscono SP e rispettano le celle del chiamante.
_MODELLO = """; Convenzione privata arm64 per uno o due parametri.
; Ipotesi: pila disponibile, corpo terminato con SP e celle salvate intatti.
; Il corpo lascia un risultato arbitrario in x0. NZCV e x1 sono volatili.
; Gli altri registri preservati, inclusi x18 e i registri vettoriali,
; restano invariati per costruzione nelle sequenze di chiamata e ritorno.
(set-logic QF_BV)
(define-sort Parola () (_ BitVec 64))
(define-sort Coppia () (_ BitVec 128))
(declare-const due Bool)
(declare-const diretta Bool)
(assert (=> diretta due))
(declare-const primo_da19 Bool)
(declare-const secondo_da19 Bool)
(declare-const espressione1 Parola)
(declare-const espressione2 Parola)
(declare-const risultato Parola)
(declare-const x19 Parola)
(declare-const x21 Parola)
(declare-const x29 Parola)
(declare-const x30 Parola)
(declare-const sp Parola)
(declare-const pc_bl Parola)
(declare-const libero Parola)
(define-fun allineata ((p Parola)) Bool (= ((_ extract 3 0) p) #x0))
(define-fun meno16 ((p Parola)) Parola (bvsub p (_ bv16 64)))
(define-fun piu16 ((p Parola)) Parola (bvadd p (_ bv16 64)))
(define-fun bassa ((c Coppia)) Parola ((_ extract 63 0) c))
(define-fun alta ((c Coppia)) Parola ((_ extract 127 64) c))
(assert (and (allineata sp) (bvuge sp (_ bv32 64))))
(assert (= ((_ extract 1 0) pc_bl) #b00))

; Due nomi anche uguali o in ordine inverso. MOV x0 e MOV x1 leggono
; i registri del chiamante. Il primo trasferimento non distrugge il secondo.
(define-fun primo () Parola (ite diretta (ite primo_da19 x19 x21) espressione1))
(define-fun secondo () Parola (ite diretta (ite secondo_da19 x19 x21) espressione2))
(define-fun x0_mov () Parola (ite primo_da19 x19 x21))
(define-fun x1_mov () Parola (ite secondo_da19 x19 x21))

; Solo due argomenti generali richiedono STR e LDR attorno al secondo calcolo.
(define-fun deposito () Bool (and due (not diretta)))
(define-fun sp_dati () Parola (ite deposito (meno16 sp) sp))
(define-fun temporaneo () Coppia (concat libero espressione1))
(define-fun x1_ingresso () Parola (ite diretta x1_mov (ite due espressione2 libero)))
(define-fun x0_ingresso () Parola (ite diretta x0_mov (ite deposito (bassa temporaneo) espressione1)))
(define-fun sp_bl () Parola (ite deposito (piu16 sp_dati) sp_dati))

; BL sostituisce x30. STP salva prima la cornice, poi i parametri del chiamante.
(define-fun collegamento () Parola (bvadd pc_bl (_ bv4 64)))
(define-fun sp_cornice () Parola (meno16 sp_bl))
(define-fun cornice () Coppia (concat collegamento x29))
(define-fun sp_corpo () Parola (meno16 sp_cornice))
(define-fun parametri () Coppia (concat x21 x19))
(define-fun x19_corpo () Parola x0_ingresso)
(define-fun x21_corpo () Parola (ite due x1_ingresso x21))
(define-fun x29_corpo () Parola sp_cornice)

; LDP legge la cella corrente prima di incrementare SP. Un indirizzo
; estraneo alle due celle restituisce dati arbitrari.
(declare-const ignota Coppia)
(define-fun leggi ((p Parola)) Coppia
  (ite (= p sp_corpo) parametri (ite (= p sp_cornice) cornice ignota)))
(define-fun x0_finale () Parola risultato)
(define-fun x19_finale () Parola (bassa (leggi sp_corpo)))
(define-fun x21_finale () Parola (alta (leggi sp_corpo)))
(define-fun sp_ritorno () Parola (piu16 sp_corpo))
(define-fun x29_finale () Parola (bassa (leggi sp_ritorno)))
(define-fun x30_finale () Parola (alta (leggi sp_ritorno)))
(define-fun sp_finale () Parola (piu16 sp_ritorno))

; Cerchiamo una violazione per qualunque arità, ingresso e risultato.
(assert (not (and
  (allineata sp_dati) (allineata sp_bl) (allineata sp_cornice)
  (allineata sp_corpo) (allineata sp_ritorno) (allineata sp_finale)
  (= sp_bl sp) (= sp_finale sp)
  (= sp_dati (ite (and due (not diretta)) (meno16 sp) sp))
  (= sp_corpo (bvsub sp (_ bv32 64)))
  (= x29_corpo (bvsub sp (_ bv16 64)))
  (= x19_corpo primo) (= x21_corpo (ite due secondo x21))
  (= x19_finale x19) (= x21_finale x21) (= x29_finale x29)
  (= x30_finale (bvadd pc_bl (_ bv4 64))) (= x0_finale risultato))))
(check-sat)
"""


def verifica_chiamate() -> str:
    """Consegna il modello solo se Z3 ha escluso ogni violazione."""
    esito = _risolvi(_MODELLO)
    if esito == "sat":
        raise ErroreProva("La chiamata privata può alterare gli argomenti o lo stato da ripristinare.")
    if esito != "unsat":
        raise ErroreProva(f"Prova della chiamata privata inconclusa, risposta di z3: {esito!r}")
    return _MODELLO


# Il riscontro lega il salto al primo byte del corpo dopo il prologo,
# controlla il bilancio di pila di ogni espressione e calcola il suo picco.
# Il passo vale per qualunque SP iniziale con quel margine disponibile.
_CODA = """; Ricorsione in coda ARM64. Invariante alla ripresa del corpo.
; Ipotesi: SP allineato, pila disponibile fino al massimo riscontrato.
; Gli argomenti ripristinano SP e rispettano le celle del chiamante.
; B conserva x30. Anche se una chiamata ausiliaria l'ha modificato,
; l'indirizzo di ritorno salvato resta nella cornice.
(set-logic QF_AUFBV)
(define-sort Parola () (_ BitVec 64))
(define-sort Pila () (Array Parola Parola))
(declare-const due Bool)
(declare-const diretta Bool)
(assert (=> diretta due))
(declare-const sp Parola)
(declare-const dati Pila)
(declare-const protetta Parola)
(declare-const x19 Parola)
(declare-const x21 Parola)
(declare-const da19 Bool)
(declare-const altro_da19 Bool)
(declare-const primo Parola)
(declare-const secondo Parola)
(assert (and (bvuge sp (_ bv16 64)) (= ((_ extract 3 0) sp) #x0)))
(assert (bvuge protetta sp))

; Il secondo calcolo può alterare i registri volatili. La sua pila
; cresce sotto il deposito del primo, che resta intatto fino a LDR.
(define-fun deposito () Bool (and due (not diretta)))
(define-fun base () Parola (ite deposito (bvsub sp (_ bv16 64)) sp))
(define-fun memoria () Pila (ite deposito (store dati base primo) dati))
(define-fun x0 () Parola (ite diretta (ite da19 x19 x21)
  (ite deposito (select memoria base) primo)))
(define-fun x1 () Parola (ite diretta (ite altro_da19 x19 x21) secondo))
(define-fun sp_finale () Parola (ite deposito (bvadd base (_ bv16 64)) base))
(define-fun x19_finale () Parola x0)
(define-fun x21_finale () Parola (ite due x1 x21))

; B ha uno spostamento con segno in parole, senza nuovo collegamento.
(declare-const pc Parola)
(declare-const distanza (_ BitVec 26))
(assert (= ((_ extract 1 0) pc) #b00))
(assert (= ((_ extract 25 25) distanza) #b1))
(define-fun scarto () Parola ((_ sign_extend 36) (concat distanza #b00)))
(assert (bvuge pc (bvneg scarto)))
(define-fun meta () Parola (bvadd pc scarto))
(assert (not (and
  (= sp_finale sp) (= ((_ extract 3 0) base) #x0)
  (=> deposito (and (bvult base sp) (bvule (bvadd base (_ bv8 64)) sp)))
  (= (select memoria protetta) (select dati protetta))
  (= x19_finale (ite diretta (ite da19 x19 x21) primo))
  (= x21_finale (ite due (ite diretta (ite altro_da19 x19 x21) secondo) x21))
  (bvult meta pc) (= ((_ extract 1 0) meta) #b00))))
(check-sat)
"""


def verifica_coda() -> str:
    """Un passo preserva la cornice per ogni coppia di nuovi parametri."""
    esito = _risolvi(_CODA)
    if esito == "sat":
        raise ErroreProva("La ricorsione può alterare i parametri, la pila o il ritorno.")
    if esito != "unsat":
        raise ErroreProva(f"Prova della ricorsione inconclusa, risposta di z3: {esito!r}")
    return _CODA


# Nel caso ternario una privata conserva x22 sotto x19 e x21. Il corpo
# può usare solo quote inferiori. La funzione pubblica non deve conservare
# x22 ma usa le stesse due celle transitorie prima della ripresa.
_ACCUMULAZIONE = """; Accumulatore ARM64: cornice e trasferimento simultaneo di tre valori.
; SP indica il fondo dopo i salvataggi ordinari. Si assume pila disponibile.
(set-logic QF_AUFBV)
(define-sort Parola () (_ BitVec 64))
(define-sort Pila () (Array Parola Parola))
(declare-const dati Pila)
(declare-const sp Parola)
(declare-const privata Bool)
(declare-const x22 Parola)
(declare-const primo Parola)
(declare-const secondo Parola)
(declare-const terzo Parola)
(declare-const protetta Parola)
(define-fun meno16 ((p Parola)) Parola (bvsub p (_ bv16 64)))
(define-fun piu16 ((p Parola)) Parola (bvadd p (_ bv16 64)))
(define-fun allineata ((p Parola)) Bool (= ((_ extract 3 0) p) #x0))
(assert (and (bvuge sp (_ bv48 64)) (allineata sp) (bvuge protetta sp)))
(define-fun corpo () Parola (ite privata (meno16 sp) sp))
(define-fun ingresso () Pila (ite privata (store dati corpo x22) dati))
(define-fun prima () Parola (meno16 corpo))
(define-fun seconda () Parola (meno16 prima))
(define-fun memoria () Pila (store (store ingresso prima primo) seconda secondo))
(define-fun x2 () Parola terzo)
(define-fun x1 () Parola (select memoria seconda))
(define-fun dopo_uno () Parola (piu16 seconda))
(define-fun x0 () Parola (select memoria dopo_uno))
(define-fun ripresa () Parola (piu16 dopo_uno))
(define-fun x19_nuovo () Parola x0)
(define-fun x21_nuovo () Parola x1)
(define-fun x22_nuovo () Parola x2)
(define-fun ritorno () Parola (ite privata (piu16 ripresa) ripresa))
(assert (not (and
  (allineata corpo) (allineata prima) (allineata seconda)
  (bvult seconda prima) (bvult prima corpo) (bvule corpo sp)
  (= ripresa corpo) (= ritorno sp)
  (= x19_nuovo primo) (= x21_nuovo secondo) (= x22_nuovo terzo)
  (=> privata (= (select memoria ripresa) x22))
  (= (select memoria protetta) (select dati protetta)))))
(check-sat)
"""


def verifica_accumulazione() -> str:
    esito = _risolvi(_ACCUMULAZIONE)
    if esito == "sat":
        raise ErroreProva("Il passo con accumulatore può alterare gli argomenti o la cornice.")
    if esito != "unsat":
        raise ErroreProva(f"Prova dell'accumulatore inconclusa, risposta di z3: {esito!r}")
    return _ACCUMULAZIONE


# Si segue una parola arbitraria del blocco di argomenti. L’ipotesi sul
# corpo è quella della convenzione scalare: al RET le celle salvate sono
# intatte. Il riscontro controlla gli indici di ogni LDR e STR concreto.
_BLOCCO = """; Chiamata privata con 3…256 argomenti, base in x20.
(set-logic QF_AUFBV)
(define-sort Parola () (_ BitVec 64))
(define-sort Pila () (Array Parola Parola))
(declare-const dati Pila)
(declare-const sp Parola)
(declare-const numero Parola)
(declare-const indice Parola)
(declare-const argomento Parola)
(declare-const x19 Parola)
(declare-const x20 Parola)
(declare-const x29 Parola)
(declare-const pc_bl Parola)
(assert (and (bvuge numero (_ bv3 64)) (bvule numero (_ bv256 64)) (bvult indice numero)))
(assert (and (= ((_ extract 3 0) sp) #x0) (bvuge sp (_ bv2080 64))))
(define-fun byte () Parola (bvshl numero (_ bv3 64)))
(define-fun spazio () Parola (bvand (bvadd byte (_ bv15 64)) #xfffffffffffffff0))
(define-fun base () Parola (bvsub sp spazio))
(define-fun distanza () Parola (bvshl indice (_ bv3 64)))
(define-fun posto () Parola (bvadd base distanza))
(define-fun deposito () Pila (store dati posto argomento))
(define-fun collegamento () Parola (bvadd pc_bl (_ bv4 64)))
(define-fun cornice () Parola (bvsub base (_ bv16 64)))
(define-fun fondo () Parola (bvsub cornice (_ bv16 64)))
(define-fun seconda ((p Parola)) Parola (bvadd p (_ bv8 64)))
(define-fun coppia ((m Pila) (p Parola) (a Parola) (b Parola)) Pila
  (store (store m p a) (seconda p) b))
(define-fun salva () Pila (coppia (coppia deposito cornice x29 collegamento) fondo x19 x20))
(define-fun x20_corpo () Parola base)
(define-fun posizione () Parola (bvadd x20_corpo distanza))
(define-fun ritorno () Parola (bvadd fondo (_ bv16 64)))
(define-fun dopo_ret () Parola (bvadd ritorno (_ bv16 64)))
(assert (not (and
  (= ((_ extract 3 0) fondo) #x0)
  (bvuge posto base) (bvule (seconda posto) sp)
  (= (select salva posizione) argomento)
  (= (select salva fondo) x19)
  (= (select salva (seconda fondo)) x20)
  (= (select salva ritorno) x29)
  (= (select salva (seconda ritorno)) collegamento)
  (= dopo_ret base) (= (bvadd dopo_ret spazio) sp))))
(check-sat)
"""


def verifica_blocco() -> str:
    esito = _risolvi(_BLOCCO)
    if esito == "sat":
        raise ErroreProva("La chiamata con blocco può alterare gli argomenti o la cornice.")
    if esito != "unsat":
        raise ErroreProva(f"Prova del blocco inconclusa, risposta di z3: {esito!r}")
    return _BLOCCO


# Il riscontro confronta le dimensioni e gli scostamenti immediati con
# quelli della firma. Qui gli indici sono arbitrari entro quella firma.
_PUBBLICA = """; Cornice dei valori composti pubblici arm64.
; Si assumono pila disponibile e ripristino di SP dopo ogni espressione.
(set-logic QF_BV)
(define-sort Parola () (_ BitVec 64))
(declare-const sp Parola)
(declare-const ingressi Parola)
(declare-const uscite Parola)
(declare-const i Parola)
(declare-const j Parola)
(declare-const k Parola)
(define-fun byte ((n Parola)) Parola (bvshl n (_ bv3 64)))
(define-fun spazio ((n Parola)) Parola
  (bvand (bvadd (byte n) (_ bv15 64)) #xfffffffffffffff0))
(define-fun allineata ((p Parola)) Bool (= ((_ extract 3 0) p) #x0))
(assert (and (allineata sp) (bvuge sp (_ bv3104 64))))
(assert (and (bvuge ingressi (_ bv1 64)) (bvule ingressi (_ bv256 64)) (bvult i ingressi)))
(assert (and (bvuge uscite (_ bv1 64)) (bvule uscite (_ bv128 64))
             (bvult j uscite) (bvult k uscite)))
(define-fun posizione () Parola (bvadd (_ bv32 64) (spazio ingressi)))
(define-fun riserva () Parola (bvadd posizione (spazio uscite)))
(define-fun base () Parola (bvsub sp riserva))
(define-fun x20 () Parola (bvadd base (_ bv32 64)))
(define-fun indirizzo () Parola (bvadd x20 (byte i)))
(define-fun deposito () Parola (bvadd base (bvadd posizione (byte j))))
(define-fun x23 () Parola (bvadd base posizione))
(define-fun lettura () Parola (bvadd x23 (byte k)))
(define-fun fine ((p Parola)) Parola (bvadd p (_ bv8 64)))
(assert (not (and
  (allineata base) (allineata x20) (allineata x23)
  (bvule riserva (_ bv3104 64)) (= (bvadd base riserva) sp)
  (bvuge x20 base) (bvuge indirizzo x20) (bvule (fine indirizzo) x23)
  (bvuge deposito x23) (bvule (fine deposito) sp)
  (= (= deposito lettura) (= j k))
  (=> (bvult j k) (bvule (fine deposito) lettura)))))
(check-sat)
"""


def verifica_firma_pubblica() -> str:
    """Esclude sovrapposizioni e scambi fra le aree di ingresso e risultato."""
    esito = _risolvi(_PUBBLICA)
    if esito == "sat":
        raise ErroreProva("La firma pubblica può sovrapporre o scambiare i componenti.")
    if esito != "unsat":
        raise ErroreProva(f"Prova della firma pubblica inconclusa, risposta di z3: {esito!r}")
    return _PUBBLICA


# Gli indirizzi sono scostamenti dalla base del blocco. La firma fissa le
# larghezze. Restano simbolici numero di righe, riga corrente e due colonne.
_LOTTO = """; Lotto binario, base relativa a SP, area disponibile di 16 KiB.
(set-logic QF_BV)
(define-sort Parola () (_ BitVec 64))
(declare-const residue Parola)
(declare-const indice Parola)
(declare-const i Parola)
(declare-const j Parola)
(define-fun colonne () Parola (_ bv{ingressi} 64))
(define-fun risultati () Parola (_ bv{uscite} 64))
(define-fun capacita () Parola (_ bv{capacita} 64))
(define-fun byte ((n Parola)) Parola (bvshl n (_ bv3 64)))
(define-fun passo_in () Parola (byte colonne))
(define-fun passo_out () Parola (byte risultati))
(define-fun righe () Parola (ite (bvult residue capacita) residue capacita))
(define-fun inizio_uscite () Parola (bvmul righe passo_in))
(define-fun x25 () Parola (bvmul indice passo_in))
(define-fun x20 () Parola x25)
(define-fun x26 () Parola (bvadd inizio_uscite (bvmul indice passo_out)))
; Basta provare i campi per due basi arbitrarie nel blocco, anche disallineate.
; L'estensione precede ogni operazione. La conclusione prova separatamente
; che le basi effettive appartengono a questo intervallo e sono allineate.
(declare-const posizione_in (_ BitVec 14))
(declare-const posizione_out (_ BitVec 14))
(define-fun campi ((x20 Parola) (x26 Parola)) Bool
  (let ((dato (bvadd x20 (byte i))) (esito (bvadd x26 (byte j))))
    (and (bvuge dato x20) (bvule (bvadd dato (_ bv8 64)) (bvadd x20 passo_in))
         (bvuge esito x26) (bvule (bvadd esito (_ bv8 64)) (bvadd x26 passo_out)))))
(define-fun letti () Parola (bvmul righe passo_in))
(define-fun scritti () Parola (bvmul righe passo_out))
(define-fun fine () Parola (bvadd inizio_uscite scritti))
(define-fun successivo () Parola (bvadd indice (_ bv1 64)))
(define-fun passo () Parola (bvadd passo_in passo_out))
(assert (and (bvugt residue (_ bv0 64)) (bvule residue (_ bv1048576 64))
             (bvult indice righe) (bvult i colonne) (bvult j risultati)))
(assert (not (and
  (bvuge capacita (_ bv1 64))
  (bvule (bvmul capacita passo) (_ bv16384 64))
  (bvugt (bvmul (bvadd capacita (_ bv1 64)) passo) (_ bv16384 64))
  (bvult (bvsub residue righe) residue)
  (= ((_ extract 2 0) x20) #b000) (= ((_ extract 2 0) x26) #b000)
  (= x20 x25)
  (bvult x20 (_ bv16384 64)) (bvult x26 (_ bv16384 64))
  (campi ((_ zero_extend 50) posizione_in) ((_ zero_extend 50) posizione_out))
  (= (bvadd x25 passo_in) (bvmul successivo passo_in))
  (= (bvadd x26 passo_out) (bvadd inizio_uscite (bvmul successivo passo_out)))
  (bvule (bvadd x25 passo_in) letti) (= letti inizio_uscite)
  (bvuge x26 inizio_uscite) (bvule (bvadd x26 passo_out) fine)
  (= (bvsub fine scritti) inizio_uscite)
  (bvule fine (_ bv16384 64)))))
(check-sat)
"""


def verifica_lotto(ingressi, uscite):
    """Controlla puntatori e separazione per ogni riga di ogni blocco ammesso."""
    if not 1 <= ingressi <= 256 or not 1 <= uscite <= 128:
        raise ErroreProva("Dimensioni del lotto fuori dai limiti.")
    modello = _LOTTO.format(ingressi=ingressi, uscite=uscite, capacita=2048 // (ingressi + uscite))
    esito = _risolvi(modello)
    if esito == "sat":
        raise ErroreProva("Il lotto binario può scambiare o sovrapporre le righe.")
    if esito != "unsat":
        raise ErroreProva(f"Prova del lotto inconclusa, risposta di z3: {esito!r}")
    return modello


_PAROLE = """; Parole chiave ARM64. ADR x2 punta alla tabella di 65536 byte.
; Il riscontro legge ogni cella e controlla che la coda appartenga a __TEXT.
; Il caricatore rende indirizzabile l'intero intervallo, compreso l'ultimo byte.
; ADD cambia x2, LDRB azzera i bit alti di x28. x21 resta intatto.
(set-logic QF_BV)
(declare-const x2 (_ BitVec 64))
(declare-const stato (_ BitVec 8))
(declare-const dato (_ BitVec 8))
(assert (bvule x2 #xffffffffffff0000))
(define-fun x28 () (_ BitVec 64) ((_ zero_extend 56) stato))
(define-fun x21 () (_ BitVec 64) ((_ zero_extend 56) dato))
(define-fun riga () (_ BitVec 64) (bvadd x2 (bvshl x28 (_ bv8 64))))
(define-fun indirizzo () (_ BitVec 64) (bvadd riga x21))

; CMP e B.HS separano le ultime 64 basi. STR W2 scrive i 32 bit bassi.
; Nel ramo delle parole x1 vale 3 e x28 è un codice terminale.
(declare-const x20 (_ BitVec 64))
(assert (bvule x20 (_ bv65535 64)))
(define-fun w20 () (_ BitVec 32) ((_ extract 31 0) x20))
(define-fun w28 () (_ BitVec 32) ((_ extract 31 0) x28))
(define-fun breve () (_ BitVec 32)
  (concat ((_ extract 15 0) w20) ((_ extract 15 0) (bvnot w28))))
(define-fun distanza () (_ BitVec 64) (bvsub (_ bv65535 64) x20))
(define-fun coda () (_ BitVec 64)
  (bvadd x28 (bvshl distanza (_ bv6 64)) (_ bv1 64)))
(define-fun lunga () (_ BitVec 32)
  (bvor (bvshl ((_ extract 31 0) coda) (_ bv16 32)) #x0000ffff))
(define-fun attesa () (_ BitVec 64)
  (ite (bvult x20 (_ bv65472 64))
       (bvadd (bvmul x20 (_ bv65536 64)) (bvsub (_ bv65535 64) x28))
       (bvadd (bvmul (bvadd (bvmul distanza (_ bv64 64)) x28 (_ bv1 64)) (_ bv65536 64))
              (_ bv65535 64))))
; Stato 4. MOVZ e BFI W2,W0,#16,#16, poi STR W2 e STR dell'intervallo.
; La base resta in x20, l'indice esclusivo in x26. Il riscontro impone
; il salto oltre il valore decimale dopo le due scritture.
(declare-const primo (_ BitVec 8))
(declare-const doppio Bool)
(define-fun x0 () (_ BitVec 64)
  (bvadd (_ bv8192 64) ((_ zero_extend 56) primo) (ite doppio (_ bv256 64) (_ bv0 64))))
(define-fun x26 () (_ BitVec 64) (bvadd x20 (ite doppio (_ bv2 64) (_ bv1 64))))
(assert (bvule x26 (_ bv65536 64)))
(define-fun marcatore () (_ BitVec 32) (concat ((_ extract 15 0) x0) #xffff))
(define-fun ultimo () (_ BitVec 64) (bvsub x26 (_ bv1 64)))
(define-fun estremi () (_ BitVec 64) (bvor x20 (bvshl ultimo (_ bv16 64))))
(assert (not (and
  (bvuge indirizzo x2) (bvule indirizzo (bvadd x2 (_ bv65535 64)))
  (= (bvsub indirizzo x2) ((_ zero_extend 48) (concat stato dato)))
  (=> (and (bvuge x28 (_ bv1 64)) (bvule x28 (_ bv63 64)))
      (and (= ((_ zero_extend 32) (ite (bvuge x20 (_ bv65472 64)) lunga breve)) attesa)
           (=> (= ((_ extract 15 0) attesa) #xffff)
               (bvule ((_ extract 31 16) attesa) (_ bv4096 16)))))
  (bvugt ((_ extract 15 0) marcatore) ((_ extract 31 16) marcatore))
  (= ((_ extract 15 0) marcatore) #xffff)
  (= ((_ extract 31 25) marcatore) #b0010000)
  (= ((_ extract 24 24) marcatore) (ite doppio #b1 #b0))
  (= ((_ extract 23 16) marcatore) primo)
  (= ((_ zero_extend 48) ((_ extract 15 0) estremi)) x20)
  (= ((_ zero_extend 48) ((_ extract 31 16) estremi)) ultimo))))
(check-sat)
"""


def verifica_parole() -> str:
    """Prova l'indice dell'automa e i campi di parole chiave e segni."""
    esito = _risolvi(_PAROLE)
    if esito == "sat":
        raise ErroreProva("Il lettore delle parole chiave può cambiare indirizzo o risposta.")
    if esito != "unsat":
        raise ErroreProva(f"Prova delle parole chiave inconclusa, risposta di z3: {esito!r}")
    return _PAROLE


_COORDINATE = """; Posizioni nella scansione ARM64. Indirizzi relativi a SP.
; La vista parte dopo 32 byte di controllo, la risposta dopo la vista.
; Si assume pila disponibile e SP ripristinato dopo ogni espressione.
(set-logic QF_BV)
(define-sort Parola () (_ BitVec 64))
(declare-const x20 Parola)
(declare-const x23 Parola)
(declare-const x26 Parola)
(declare-const scritti Parola)
(declare-const record Parola)
(assert (and (bvult x20 x26) (bvule x26 x23) (bvule x23 (_ bv65536 64))))
(assert (and (bvule scritti (bvmul x20 (_ bv20 64))) (bvule record (_ bv16 64))))
(define-fun riserva () Parola (bvadd (_ bv65536 64) (_ bv1310720 64) (_ bv48 64)))
(define-fun vista () Parola (_ bv32 64))
(define-fun conteggio () Parola (bvadd vista (_ bv65536 64)))
(define-fun inizio () Parola (bvadd conteggio (_ bv4 64)))
(define-fun prima () Parola (bvadd inizio scritti))
(define-fun x22 () Parola (bvadd prima record))
(declare-const x1 Parola)
(declare-const primo (_ BitVec 8))
(define-fun x27 () Parola ((_ zero_extend 56) primo))
(define-fun cifra () Bool
  (and (distinct x22 prima) (bvule x1 (_ bv1 64))
       (or (= x27 (_ bv43 64)) (= x27 (_ bv45 64)))
       (bvugt x26 (bvadd x20 (_ bv1 64)))))
(define-fun extra () Parola
  (ite (= x22 prima) (_ bv0 64) (ite cifra (_ bv8 64) (_ bv4 64))))
(define-fun dopo () Parola (bvadd x22 extra))
; Un solo byte consente al massimo 20 byte. I 24 byte del caso maggiore
; richiedono almeno due byte di ingresso. L'induzione sui passi è in dimostra.
(define-fun limite_passo () Parola
  (ite (= x26 (bvadd x20 (_ bv1 64))) (_ bv20 64) (_ bv24 64)))
; STP W19,W21,[X22],#8 scala per quattro l'immediato con segno.
(define-fun stp () (_ BitVec 32) #x288156d3)
(define-fun passo () Parola ((_ sign_extend 55) (concat ((_ extract 21 15) stp) #b00)))
(define-fun fine () Parola (bvadd dopo passo))

; Il record usa coordinate a base zero. La coppia finale resta a base uno,
; perché una riga di 65536 byte può finire in colonna 65537.
(declare-const riga Parola)
(declare-const colonna Parola)
(declare-const riga_fine Parola)
(declare-const colonna_fine Parola)
(define-fun posizione ((x Parola) (i Parola)) Bool
  (and (bvugt x (_ bv0 64)) (bvule x (bvadd i (_ bv1 64)))))
(assert (and (posizione riga x20) (posizione colonna x20)
             (posizione riga_fine x26) (posizione colonna_fine x26)))
(define-fun x2 () Parola (bvsub riga (_ bv1 64)))
(define-fun x3 () Parola (bvsub colonna (_ bv1 64)))
(define-fun coppia () (_ BitVec 32) ((_ extract 31 0) (bvor x2 (bvshl x3 (_ bv16 64)))))
; ADD W2,W2,#16,LSL #12 agisce sui 32 bit della parola già emessa.
; Con almeno due byte a disposizione la colonna iniziale non supera 65535.
(define-fun successiva () (_ BitVec 32) (bvadd coppia (bvshl (_ bv16 32) (_ bv12 32))))
(define-fun riprendi ((campo (_ BitVec 16))) Parola (bvadd ((_ zero_extend 48) campo) (_ bv1 64)))
(define-fun coda () Parola (concat ((_ extract 31 0) colonna_fine) ((_ extract 31 0) riga_fine)))
(assert (not (and
  (bvule (bvadd vista x23) conteggio) (bvuge prima inizio) (bvuge x22 prima)
  (bvuge dopo x22) (bvule (bvadd record extra) limite_passo)
  (= (bvsub fine dopo) (_ bv8 64)) (bvule fine riserva)
  (= (riprendi ((_ extract 15 0) coppia)) riga)
  (= (riprendi ((_ extract 31 16) coppia)) colonna)
  (= cifra (and (distinct record (_ bv0 64))
                (or (= x1 (_ bv0 64)) (= x1 (_ bv1 64)))
                (or (= primo #x2b) (= primo #x2d))
                (bvuge x26 (bvadd x20 (_ bv2 64)))))
  (=> cifra (and
    (= extra (_ bv8 64))
    (= (riprendi ((_ extract 15 0) successiva)) riga)
    (= (riprendi ((_ extract 31 16) successiva)) (bvadd colonna (_ bv1 64)))))
  (= ((_ zero_extend 32) ((_ extract 31 0) coda)) riga_fine)
  (= ((_ zero_extend 32) ((_ extract 63 32) coda)) colonna_fine))))
(check-sat)
"""


def verifica_coordinate() -> str:
    """Esclude perdite di posizione o scritture oltre l'area riservata."""
    esito = _risolvi(_COORDINATE)
    if esito == "sat":
        raise ErroreProva("La scansione può troncare una coordinata o superare la risposta.")
    if esito != "unsat":
        raise ErroreProva(f"Prova delle coordinate inconclusa, risposta di z3: {esito!r}")
    return _COORDINATE

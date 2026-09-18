---
pnt: 0368
titolo: "Valori fra blocchi nella RI generale"
stato: Bozza
tipo: Standard
creata: 2026-08-17
aggiornata: 2026-08-17
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0320
  - 0363
  - 0364
  - 0365
  - 0366
grado: G2
---

# PNT-0368 — Valori fra blocchi nella RI generale

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0368 |
| Titolo | Valori fra blocchi nella RI generale |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-17 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0320, PNT-0363, PNT-0364, PNT-0365, PNT-0366 |
| Grado | G2 |
| Stato attuativo | Candidato completo nel prodotto Seed: alternativa T0Z1 → RIG1 con unione → AArch64/TALO → Mach-O, uscita 42 |

## 2. Abstract

La proposta aggiunge alla RI generale un parametro tipato di blocco e un arco
che trasferisce esplicitamente il relativo argomento. Il profilo iniziale
ammette un solo parametro `Intero` per blocco. Le alternative TALE-0 convergono
in un blocco `unione`: i rami trasferiscono il valore scelto e il blocco lo
consuma senza riferimenti impliciti a definizioni esterne.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Selezioni usabili come valori oltre il punto di convergenza del controllo |
| Proprietà del compilatore | Il flusso dei valori fra predecessori e successori è tipato, serializzato e validato |
| Avvicinamento a `talec` in TALE | Consente di comporre risultati di analisi condizionali senza duplicare la continuazione nei rami |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Rendere visibili in ogni blocco tutti i valori precedenti | Introduce dominanza implicita e complica la validazione; respinta |
| Istruzione `phi` dipendente dall'ordine dei predecessori | Richiede subito una forma SSA generale; differita |
| Scrivere il valore in memoria senza contratto RI | Nasconde il flusso e anticipa la memoria mutabile; respinta |
| Parametro di blocco con argomento sull'arco | Piccolo, esplicito e traducibile con copie verificate; proposta |

## 5. Specifica / soluzione

### 5.1 RI generale

`parametro_blocco` è un'istruzione produttiva posta all'inizio del blocco. Ha
destinazione, tipo e indice. Il profilo iniziale ammette soltanto indice `0`,
tipo `Intero`, nessun parametro nel blocco `ingresso` e al massimo un parametro
negli altri blocchi.

`salta_con` è un terminale con blocco di destinazione e lista di argomenti. La
quantità e i tipi devono coincidere con i parametri iniziali del blocco. Un
`salta` o `salta_se` privo di argomenti non può raggiungere un blocco
parametrico. Gli argomenti sono definiti nel predecessore; il parametro è una
nuova definizione locale nel successore.

### 5.2 Codifica RIG1

Il profilo compatibile assegna i codici liberi seguenti:

| Codice | Istruzione | Carico successivo |
| ---: | --- | --- |
| 11 | parametro_blocco | destinazione `u16`, tipo `u8`, indice `u8` |
| 12 | salta_con | blocco `u16`, arità `u8`, argomenti `u16` |

I record e la firma `RIG1` non cambiano. I consumatori che non dichiarano
questo profilo continuano a rifiutare i codici sconosciuti.

### 5.3 Abbassamento canonico delle alternative

Ogni alternativa del profilo produce quattro blocchi ordinati: `ingresso`,
`caso_base`, `caso_ricorsivo`, `unione`. `ingresso` sceglie il ramo; ciascun
ramo termina con `salta_con unione` e un argomento; `unione` materializza il
parametro e restituisce il valore. La scelta dipende dalla TALE-0 semantica e
non dalla grafia sorgente come controllo o selezione-espressione.

### 5.4 Parte posteriore

Il backend assegna al parametro una cella virtuale ordinaria. Prima del salto,
carica l'argomento del predecessore e lo salva nella cella del parametro; il
blocco di destinazione non emette codice per la dichiarazione. Il profilo a un
argomento evita copie cicliche; una generalizzazione deve definire copie
parallele.

## 6. Proprietà

Il trasferimento è esplicito, tipato, locale all'arco e indipendente dalla
piattaforma. TALE-0 e RIM1 restano invariati. Non sono introdotti stato
mutabile, memoria nella RI, dominanza implicita, più parametri o cicli di copie.

## 7. Verifica

1. `selezione-con-unione.tale` invoca entrambi i rami e produce `42`.
2. Oracolo e prodotto Seed producono la stessa RIG1 da 245 byte.
3. La RIG1 decodificata e ricodificata coincide byte per byte.
4. Il validatore rifiuta firma, arità, destinazione e uso incompatibili.
5. Oracolo e backend Seed producono lo stesso TALO da 478 byte.
6. Backend e collegatore eseguiti sulla macchina Seed producono il Mach-O
   pre-firma atteso da 20.480 byte; il binario firmato termina con stato `42`.
7. Fibonacci e fattoriale usano lo stesso abbassamento canonico e restano verdi:
   RIG1 da 527/253 byte, TALO da 871/495 byte, uscite native 55/120.

## 8. Rischi e interazioni

La nuova forma cambia l'uscita canonica dell'abbassatore per le alternative,
ma le RIG1 precedenti restano valide nel profilo PNT-0366. Più parametri
richiedono un contratto di copie parallele e non sono impliciti in questa
Bozza. PNT-0320, PNT-0363…0366 e questa proposta restano Bozze.

## 9. Evoluzione e compatibilità

Ulteriori tipi o cardinalità possono essere aggiunti soltanto con un profilo
formalmente definito. Una modifica al carico dei codici 11 e 12 richiede una
nuova firma. La provenienza diagnostica resta un incremento separato.

## 10. Profili

Calcolo funzionale puro, un parametro `Intero` per blocco non iniziale, un
argomento per `salta_con`, al massimo sedici valori virtuali per procedura nel
backend candidato.

## 11. Domande aperte

1. Copie parallele per più parametri e possibili cicli.
2. Parametri con tipi composti e proprietà.
3. Provenienza dei valori lungo gli archi nelle diagnostiche.

## 12. Riferimenti

PNT-0001; PNT-0320, PNT-0363, PNT-0364, PNT-0365 e PNT-0366 (Bozze);
`docs/agentic/policy-evidenze.md`.

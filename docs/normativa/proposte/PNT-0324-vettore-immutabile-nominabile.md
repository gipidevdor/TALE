---
pnt: 0324
titolo: "Vettore immutabile nominabile con descrittore compatto"
stato: Accettata
tipo: Standard
creata: 2026-08-09
aggiornata: 2026-08-30
autori:
  - Giacomo Picchiarelli
discussione: "https://github.com/gpicchiarelli/TALE/issues/348"
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0003
  - 0005
  - 0013
  - 0319
  - 0322
  - 0323
grado: G2
---

# PNT-0324 — Vettore immutabile nominabile con descrittore compatto

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0324 |
| Titolo | Vettore immutabile nominabile con descrittore compatto |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-08-09 |
| Aggiornata | 2026-08-30 |
| Discussione | [#348](https://github.com/gpicchiarelli/TALE/issues/348) |
| Richiede | PNT-0001, PNT-0003, PNT-0005, PNT-0013, PNT-0319, PNT-0322, PNT-0323 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed nel profilo nominato `talec-funzioni*` (`T0A1`, descrittore `u64` da 1…3 elementi nel frame) |

## 2. Abstract

La proposta rende nominabile il primo aggregato TALE: un vettore immutabile di
uno, due o tre interi letterali. Lunghezza e accesso totalizzato operano sul
nome locale. Il valore possiede un layout `u64` chiuso e occupa una posizione
nel frame; non è ancora passabile o restituibile.

## 3. Motivazione

La coppia PNT-0323 deve essere ripetuta a ogni accesso e non esercita layout,
identità lessicale o conservazione nel frame. Lexer e parser richiedono invece
tabelle nominate, riutilizzabili e visitabili. Il limite tre mantiene il valore
entro un descrittore macchina senza introdurre allocazione o alias.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Vettore dinamico o arbitrariamente lungo | Richiede allocazione, durata e un modello di memoria ancora assenti |
| Valore passabile fra procedure | Richiede una ABI composta prima che il layout locale sia verificato |
| Accesso parziale con trap | Introduce un nuovo effetto e un contratto d'errore a esecuzione |
| Descrittore locale da uno a tre membri | Attraversa nomi, tipi, frame e accesso totale senza alias |

## 5. Specifica / soluzione

### 5.1 Sintassi

```text
LegameVettore ::= 'sia' Nome ':' 'Vettore' '=' Vettore '.'
Vettore       ::= 'vettore' '(' Letterale (',' Letterale){0,2} ')'
Lunghezza     ::= 'lunghezza' '(' NomeVettore ')'
Elemento      ::= 'elemento' '(' NomeVettore ',' Espressione ',' Espressione ')'
```

Un nome vettore non è utilizzabile come espressione `Intero`, parametro o
risultato. Il legame è locale alla procedura e segue le regole di unicità e
visibilità di PNT-0319.

### 5.2 Semantica e tipi

`Vettore` è un tipo distinto e immutabile. `lunghezza(v)` produce `Intero`.
`elemento(v, i, r)` produce l'elemento di indice `i`, oppure il ripiego `r` se
`i` non è minore della lunghezza. Indice e ripiego sono valutati nell'ordine.
La lunghezza è compresa tra uno e tre e i membri tra `0` e `65535`.

### 5.3 Layout e ABI candidata

Il descrittore `u64` usa:

| Bit | Contenuto |
| --- | --- |
| 0…15 | elemento 0 |
| 16…31 | elemento 1 o zero |
| 32…47 | elemento 2 o zero |
| 48…55 | lunghezza 1…3 |
| 56…63 | zero, riservati |

Il descrittore occupa una posizione da otto byte nel frame, allineata come gli
interi del profilo. Non è ammesso in `X0`/`X1`, nei parametri o nel risultato:
il passaggio fra procedure richiede PNT-0325.

### 5.4 TALE-0 `T0A1`

`T0A1` conserva i record dei profili precedenti e aggiunge:

| Tag | Forma | Effetto pila |
| --- | --- | --- |
| `22` + `u64` | costante descrittore | `0 → 1` |
| `23` | lunghezza | `1 → 1` |
| `24` | accesso totalizzato | `3 → 1` (descrittore, indice, ripiego) |

Il tag `22` precede la definizione locale `15`. I tag sono vietati nelle altre
firme e l'intero flusso è validato prima dell'emissione.

### 5.5 Abbassamento AArch64

Il descrittore è costruito con `MOVZ`/`MOVK`. La lunghezza usa uno spostamento
destro di 48 bit. L'accesso confronta indice e lunghezza, estrae il campo
`u16` mediante spostamento variabile e maschera, quindi usa `CSEL` per scegliere
il ripiego fuori intervallo. Nessun indirizzo deriva dall'indice.

## 6. Proprietà

Sono garantiti determinismo, accesso totale, immutabilità, layout chiuso,
assenza di allocazione e assenza di letture fuori limite. Non sono introdotti
vettori vuoti, più di tre membri, aggregati annidati, mutazione, riferimenti,
passaggio o restituzione di aggregati.

## 7. Verifica

I vettori `vettori/aggregati/` coprono lunghezze diverse, visita mediante
PNT-0322, ripiego e usi illeciti. Le prove confrontano `T0A1` con l'oracolo,
corrompono tag e descrittore, osservano estrazione e `CSEL`, validano TALO e
eseguono il Mach-O prodotto dalla Seed VM con uscita 42.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Scambiare il descrittore per un vettore generale | Limiti 1…3 e assenza di passaggio dichiarati nella specifica |
| Lettura fuori limite | Accesso totalizzato con ripiego e nessun indirizzo derivato dall'indice |
| Confondere profilo e canone aritmetico | Firma `T0A1` e profilo `talec-funzioni*`, stato ripetuto nell'indice |
| Estendere implicitamente l'ABI | Il valore resta confinato a una posizione locale nel frame |

## 9. Evoluzione e compatibilità

PNT-0325 propone separatamente il passaggio per valore del descrittore compatto.
PNT-0373 normalizza separatamente il solo vettore binario locale monouso nel
prodotto centrale, senza cambiare il layout T0A1 o il profilo generale.
Un layout in memoria per lunghezze maggiori richiede ancora proprietà, durata
e assenza di alias impliciti espliciti.

Le firme candidate precedenti e tutti i profili Accettati restano invariati.

## 10. Profili

Profilo prodotto del primo `talec` AArch64/Mach-O per il vettore nominabile
nel profilo nominato `talec-funzioni*`; distinto dal profilo aritmetico F2–F3km.

## 11. Domande aperte

Scelta fra passaggio per valore, riferimento esplicito o layout in memoria per
aggregati maggiori; proprietà di durata e alias richieste dal passo scelto.

## 12. Riferimenti

PNT-0001 §§16, 19, 24, 40–42; PNT-0013; PNT-0319; PNT-0322; PNT-0323.

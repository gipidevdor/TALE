---
pnt: 0379
titolo: "Legame intero nelle componenti del prodotto"
stato: Bozza
tipo: Standard
creata: 2026-08-17
aggiornata: 2026-08-25
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0319
  - 0324
  - 0365
  - 0366
  - 0369
  - 0378
grado: G2
---

# PNT-0379 — Legame intero nelle componenti del prodotto

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0379 |
| Titolo | Legame intero nelle componenti del prodotto |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-17 / 2026-08-25 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369, PNT-0378 |
| Grado | G2 |
| Stato attuativo | Candidato completo da sorgente a Mach-O sulla macchina Seed; non estende il canone Accettato né TALE-Seed |

## 2. Abstract

La proposta estende il prodotto locale calcolato di PNT-0378 con un legame
immutabile `Intero` precedente al vettore. Le componenti possono leggere il
legame e combinarlo con letterali mediante aritmetica pura. La T0Z1 conserva
il legame risolto e la RIG1 riusa il medesimo valore virtuale, senza duplicarne
l'inizializzazione.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Prodotti le cui componenti dipendono da un risultato intero nominato |
| Proprietà del compilatore | Risoluzione lessicale e riuso SSA di un valore scalare dentro una struttura composta |
| Avvicinamento a `talec` in TALE | Tabelle, dimensioni e risultati intermedi possono alimentare nodi strutturati senza precalcolo ospitante |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Sostituire il nome con il valore nell'oracolo | Cancella il legame prima del confine centrale e non prova la risoluzione; respinta |
| Emettere una costante per ogni lettura | Duplica l'inizializzazione e perde la proprietà di condivisione; respinta |
| Ammettere subito più legami, chiamate ed effetti | Richiede una disciplina di ambiente più ampia del passo minimo; rinviata |
| Conservare un legame scalare T0Z1 e un solo valore RIG1 | Riusa i formati correnti e rende verificabile la dipendenza; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

La procedura `principale` è nullaria e senza effetti. Contiene, nell'ordine:

1. un legame immutabile `Intero`, inizializzato da un'espressione aritmetica
   pura su letterali;
2. un legame `Vettore` inizializzato da `vettore(e0, e1)`;
3. un unico accesso statico totalizzato al vettore.

`e0` ed `e1` sono espressioni pure formate da letterali, letture del solo
legame intero, parentesi e dagli operatori aritmetici controllati `più`,
`meno`, `per`; almeno una
componente deve leggere il legame. Non sono ammessi altri nomi, chiamate,
effetti, più legami, riuso del prodotto, indice calcolato o ripiego calcolato.

### 5.2 Semantica

L'inizializzatore intero è valutato esattamente una volta. Le componenti sono
poi valutate da sinistra a destra e ogni riferimento legge quel medesimo
valore immutabile. Seguono formazione del prodotto e accesso totalizzato.

### 5.3 Confini centrali

La T0Z1 usa il legame e il riferimento locale già codificati, generalizzandone
il tipo dell'inizializzatore da prodotto a `Intero`; non introduce nuovi tag.
L'abbassamento elimina il legame lessicale in favore di un valore virtuale
RIG1 unico, riusato da tutte le letture nel suo corpo.

### 5.4 Compatibilità

Non cambiano sintassi di TALE-Seed, codici di nodo, RIG1, TALO o ABI. I profili
diretti precedenti e i descrittori storici T0A1/T0D1 restano invariati. La
generalizzazione del legame T0Z1 è limitata al profilo candidato qui definito.

## 6. Proprietà

Il legame è risolto prima dell'emissione centrale, ha indice locale zero e non
può essere letto nel proprio inizializzatore. Il riferimento non può uscire
dal corpo del legame. La RIG1 contiene una sola istruzione per
l'inizializzatore e ogni uso successivo nomina lo stesso valore virtuale.

## 7. Verifica

Il vettore `vettori/aggregati/calcolo-con-legame.tale` attraversa:

```text
TALE (161 byte) → T0Z1 (124 byte) → RIG1 (102 byte)
                → TALO (332 byte) → Mach-O (20.480 byte) → uscita 42
```

La RIG1 contiene, nell'ordine, inizializzazione `20`, somma con `22`,
moltiplicazione per `1`, formazione, proiezione e ritorno. Le due espressioni
usano lo stesso valore virtuale dell'inizializzatore, che compare una sola
volta. Il seedbc transitorio del percorso diretto misura 46.342 byte dopo le
estensioni condivise fino a PNT-0385. Frontend,
abbassamento, backend, collegatore e Mach-O coincidono byte per byte con gli
oracoli; l'esecuzione nativa termina con 42. Sono rifiutati nome assente, tipo
incompatibile, ordine invertito dei legami, legame non letto, accesso dinamico,
riuso fuori profilo e tre corruzioni T0Z1 di tipo o indice del riferimento.

## 8. Rischi e interazioni

PNT-0319, PNT-0324, PNT-0365/0366/0369, PNT-0378 e questa proposta restano
Bozze. L'uso temporaneo delle cache libere dei parametri per i valori locali
nell'abbassatore è valido soltanto per le procedure nullarie di PNT-0379/0380;
una futura composizione con parametri richiederà un ambiente esplicito
generalizzato.

## 9. Evoluzione e compatibilità

PNT-0380 realizza il passo successivo con due legami scalari in ordine
lessicale. Restano possibili il riuso del prodotto con componenti dipendenti e
un ambiente oltre due valori, senza introdurre nuovi formati finché gli indici
e i tipi correnti bastano.

## 10. Profili

Una procedura nullaria, un legame `Intero`, un vettore binario locale, due
componenti aritmetiche pure, almeno una lettura risolta, un accesso monouso
statico, ripiego letterale e risultato `Intero`.

## 11. Domande aperte

1. Più legami scalari dipendenti in ordine lessicale.
2. Composizione con parametri di procedura.
3. Riuso del prodotto dipendente.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369,
PNT-0378 e questa proposta (Bozze); `docs/agentic/policy-evidenze.md`.

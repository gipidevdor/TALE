---
pnt: 0373
titolo: "Prodotto nominato nei confini centrali"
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
  - 0319
  - 0324
  - 0365
  - 0366
  - 0369
  - 0372
grado: G2
---

# PNT-0373 — Prodotto nominato nei confini centrali

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0373 |
| Titolo | Prodotto nominato nei confini centrali |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-17 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369, PNT-0372 |
| Grado | G2 |
| Stato attuativo | Candidato completo da sorgente a Mach-O sulla macchina Seed; non estende il canone Accettato né TALE-Seed |

## 2. Abstract

La proposta porta nei confini centrali il primo prodotto nominato. Il vettore
binario letterale e immutabile di PNT-0324 viene risolto nel proprio legame
locale `T0A1`; la migrazione Seed elimina il nome monouso e lo normalizza nelle
forme prodotto e accesso totalizzato `T0Z1` di PNT-0372. L'abbassamento RIG1 e
la parte posteriore restano invariati.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Procedure che nominano una coppia immutabile e ne usano successivamente una componente |
| Proprietà del compilatore | Risoluzione di un legame composto attraverso il confine storico e sua eliminazione semantica verificata |
| Avvicinamento a `talec` in TALE | Tabelle, coppie e piccoli risultati del compilatore possono acquisire nomi locali senza introdurre memoria dinamica |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Aggiungere `Coppia` come nuova sintassi locale | Duplica il vettore binario già proposto da PNT-0324; respinta |
| Conservare il nome nel backend | Introduce una posizione di memoria osservabile non necessaria; respinta |
| Aggiungere una forma generale di legame a T0Z1 | Prematuro per un solo uso composto statico; rinviato |
| Risolvere ed eliminare il legame immutabile | Mantiene il significato e riusa i confini esistenti; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il profilo ammette una procedura nullaria senza effetti con un solo legame:

```text
sia Nome : Vettore = vettore(Letterale, Letterale) .
restituisce elemento(Nome, Indice, Ripiego) .
```

`Indice` è un letterale zero o uno e `Ripiego` è un letterale `Intero`. Il nome
del legame è usato una sola volta dall'accesso restituito. Restano fuori dal
profilo vettori di altra arità, più legami, indice calcolato, usi multipli,
passaggio, restituzione del composto e annidamento.

### 5.2 Migrazione T0A1 → T0Z1

Il migratore accetta il solo schema postfix `T0A1`:

```text
costante_vettore(2 membri), definizione_locale(0), riferimento_locale(0),
indice_letterale, ripiego_letterale, accesso_totalizzato
```

Prima della trasformazione valida integralmente firma, dimensioni, descrittore,
intervalli del nome e indici locali. Il legame è risolto e sostituito dal suo
inizializzatore; T0Z1 conserva prodotto, indice e ripiego con i codici già
definiti da PNT-0372. Non vengono assegnati nuovi codici binari.

### 5.3 Abbassamento

La T0Z1 normalizzata attraversa senza eccezioni dedicate l'abbassatore di
PNT-0369/0372: due costanti, `forma_prodotto`,
`componente_prodotto`, restituzione. RIG1, disposizione interna, AArch64, TALO
e Mach-O non cambiano.

## 6. Proprietà

La trasformazione è valida perché il valore è immutabile, locale, privo di
identità osservabile e usato una sola volta. Il sorgente e il nome locale non
sono incorporati in T0Z1 o RIG1. Non vengono introdotte allocazione, alias,
mutazione, ABI composta o nuove capacità di TALE-Seed.

## 7. Verifica

Il vettore `vettori/aggregati/accesso-diretto.tale` attraversa sulla macchina
Seed:

```text
TALE → T0A1 (159 byte) → T0Z1 (76 byte) → RIG1 (80 byte)
     → TALO (292 byte) → Mach-O (20.480 byte) → uscita 42
```

T0Z1, RIG1, TALO e Mach-O coincidono byte per byte con gli oracoli. Il corpus
centrale sale a trentuno forme. Cinque T0A1 fuori profilo — arità uno, arità
tre, indice calcolato, secondo legame e uso ripetuto — sono rifiutate dalla migrazione senza
raggiungere la parte posteriore. Gli artefatti seedbc restano entro 65.536 byte.

## 8. Rischi e interazioni

PNT-0319, PNT-0324 e PNT-0365/0366/0369/0372 restano Bozze. La normalizzazione
non rende ogni `Vettore` equivalente a un prodotto: vale soltanto per lo schema
ristretto binario. La rappresentazione compatta storica T0A1 e il suo backend
restano invariati.

## 9. Evoluzione e compatibilità

Nessuna forma precedente cambia e non viene aggiunto alcun codice T0Z1 o RIG1.
PNT-0374 propone separatamente due usi complementari mediante un legame T0Z1
condiviso. Legami composti dipendenti da espressioni, prodotti fra blocchi,
parametri e risultati composti richiedono incrementi separati. Una forma
centrale generale di legame diventa giustificata quando il nome non è più
eliminabile senza duplicare calcolo o identità.

PNT-0376 propone di produrre direttamente la stessa T0Z1 dal sorgente per il
percorso candidato, lasciando la migrazione T0A1 qui definita come radice
storica e oracolo byte-identico.

## 10. Profili

Un solo vettore locale binario di letterali `Intero`, un solo accesso statico,
procedura nullaria senza effetti e risultato `Intero`. Restano applicabili i
limiti di valori virtuali e frame composto di PNT-0369.

## 11. Domande aperte

1. Più usi dello stesso prodotto senza duplicazione.
2. Inizializzatori composti non letterali.
3. Trasporto di prodotti fra blocchi e procedure.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369,
PNT-0372, PNT-0376 e questa proposta (Bozze);
`docs/agentic/policy-evidenze.md`.

---
pnt: 0321
titolo: "Ambiti lessicali e controllo condizionale"
stato: Accettata
tipo: Standard
creata: 2026-08-09
aggiornata: 2026-08-30
autori:
  - Giacomo Picchiarelli
discussione: "https://github.com/gpicchiarelli/TALE/issues/347"
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0003
  - 0005
  - 0013
  - 0318
  - 0319
  - 0320
grado: G2
---

# PNT-0321 — Ambiti lessicali e controllo condizionale

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0321 |
| Titolo | Ambiti lessicali e controllo condizionale |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-08-09 |
| Aggiornata | 2026-08-30 |
| Discussione | [#347](https://github.com/gpicchiarelli/TALE/issues/347) |
| Richiede | PNT-0001, PNT-0003, PNT-0005, PNT-0013, PNT-0318, PNT-0319, PNT-0320 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed nel profilo nominato `talec-funzioni*` (`T0C1`, salti e ambiti fratelli) |

## 2. Abstract

La proposta introduce un controllo condizionale di procedura con due blocchi:
viene eseguito soltanto il ramo scelto e i legami dichiarati in ciascun ramo
sono visibili soltanto nel relativo blocco. La forma TALE-0 `T0C1` conserva
esplicitamente condizione, confini e flussi; l'abbassamento AArch64 usa salti
condizionali e incondizionati verificabili.

## 3. Motivazione

PNT-0320 propone una selezione pura che valuta entrambi i candidati e usa
`CSEL`. Non può evitare un calcolo, modellare percorsi alternativi o confinare
nomi a un ramo. Un compilatore scritto in TALE necessita invece di decisioni
reali per analisi lessicale, parsing, diagnostiche e trasformazioni.

Il nuovo varco rende esprimibili programmi con computazioni condizionali,
realizza blocchi e archi di controllo nel compilatore e avanza direttamente
verso `talec` in TALE.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Reinterpretare PNT-0320 come pigra | Romperebbe la semantica candidata e confonderebbe `CSEL` con controllo |
| Espressioni senza blocchi | Introducono pigrizia ma non ambiti né unità di flusso riusabili |
| Salti impliciti non rappresentati | Rendono il backend non verificabile indipendentemente |
| Blocchi espliciti con ritorno totale | Minimo salto semantico che unisce ambito, flusso e verifica |

## 5. Specifica / soluzione

### 5.1 Sintassi

Nel profilo candidato, il corpo di una procedura può terminare con:

```text
Controllo ::= 'se' Espressione 'uguale' Espressione 'allora'
              Blocco
              'altrimenti' Blocco
              'fine' '.'
Blocco    ::= { LegameLocale } Restituzione
```

`LegameLocale` e `Restituzione` conservano le forme proposte da PNT-0319 e
PNT-0318. Il controllo occupa la posizione terminale del corpo; l'annidamento
di controlli resta fuori dal primo profilo.

### 5.2 Semantica e tipi

1. I due operandi del confronto hanno tipo `Intero`.
2. Il confronto sinistro precede il destro.
3. Se i valori sono uguali viene valutato soltanto il blocco `allora`; in caso
   contrario soltanto il blocco `altrimenti`.
4. Ogni blocco deve terminare con una restituzione `Intero`; tutti i percorsi
   della procedura restituiscono quindi un valore.
5. Un blocco eredita parametri e legami della procedura.
6. I legami del blocco diventano visibili in ordine e cessano di esserlo alla
   fine del blocco. I blocchi fratelli non condividono i propri legami.
7. Il primo profilo vieta l'ombreggiamento di un nome esterno, ma permette lo
   stesso nome in blocchi fratelli.
8. In ogni percorso possono essere attivi al massimo sedici legami, secondo il
   contratto macchina di PNT-0319.

### 5.3 TALE-0

La firma binaria è `T0C1`. I record di procedura restano autodelimitati. Dopo
la condizione postfix, il tag `19` contiene:

| Campo | Codifica |
| --- | --- |
| dimensione ramo `allora` | `u16le` |
| dimensione ramo `altrimenti` | `u16le` |
| legami del ramo `allora` | `u8` |
| legami del ramo `altrimenti` | `u8` |
| corpo `allora` | flusso postfix autodelimitato |
| corpo `altrimenti` | flusso postfix autodelimitato |

La condizione termina con il tag `17`. Ogni corpo contiene eventuali tag
`15`/`16` e un solo valore finale. Gli indici dei legami di ramo seguono quelli
della procedura; i due rami possono riutilizzare gli stessi indici perché non
sono contemporaneamente attivi.

### 5.4 Abbassamento AArch64

Il confronto usa `CMP`; un salto condizionale `B.EQ` o `B.NE`, secondo la forma
del valore di condizione, seleziona il ramo falso e un `B` salta l'altro ramo
dopo quello vero. I legami di ramo usano il quadro PNT-0319 e sono
rimossi prima dell'unione, lasciando il risultato in `X0`. Gli scostamenti dei
salti sono calcolati dalla forma validata e devono rispettare l'allineamento e
l'intervallo dell'ISA.

### 5.5 Validazione e diagnostiche

Il consumatore rifiuta firma ignota, intestazione troncata, dimensioni di ramo
eccedenti il record, flusso postfix invalido, indice locale fuori ambito,
conteggio di legami discordante o ramo senza valore finale.

Le forme sintattiche incomplete usano
`TALE-E-TALEC-SINTASSI-FUNZIONE-001`; un ramo senza restituzione usa
`TALE-E-TALEC-FLUSSO-001`; un nome di un altro ramo usa
`TALE-E-TALEC-NOME-004`; duplicazione o ombreggiamento usa
`TALE-E-TALEC-NOME-LOCALE-001`.

## 6. Proprietà

Sono garantiti valutazione del solo ramo scelto, ritorno totale nel profilo,
ambiti fratelli distinti, risoluzione statica, flusso serializzato,
abbassamento deterministico e validazione prima dell'emissione.

Non sono introdotti mutazione, cicli, controllo annidato, effetti generali,
valori logici autonomi, eccezioni o promozione delle PNT richieste.

## 7. Verifica

Il corpus `vettori/controllo/` include rami vero e falso, un ramo escluso che
fallirebbe per traboccamento se valutato, legami esterni, nomi uguali in rami
fratelli e casi negativi di ambito e flusso.

Le prove devono confrontare oracolo e prodotto sulla `T0C1`, corrompere
dimensioni e tag, osservare un salto condizionale e `B`, validare TALO e ottenere uscita 42 dal
Mach-O prodotto tramite Seed VM.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confusione con la selezione pura | Sintassi di corpo, firma `T0C1` e abbassamento distinti |
| Un nome di ramo sfugge dall'ambito | Ambienti copiati e indici riusabili soltanto tra rami esclusivi |
| Salto dentro dati o record | Dimensioni validate e destinazioni derivate da confini verificati |
| Pila divergente all'unione | Pulizia di tutti i legami di ramo e risultato unico in `X0` |
| Confondere profilo e canone aritmetico | Profilo `talec-funzioni*` e stato ripetuto in indice e documentazione |

## 9. Evoluzione e compatibilità

`T0F1`, `T0V1` e `T0S1` restano invariati. L'iterazione costruita sui blocchi
e sugli archi espliciti introdotti qui è proposta separatamente da PNT-0322.

## 10. Profili

Profilo prodotto del primo `talec` AArch64/Mach-O per ambiti e controllo nel
profilo nominato `talec-funzioni*`; distinto dal profilo aritmetico F2–F3km.

## 11. Domande aperte

La sintassi definitiva per controlli annidati e blocchi non terminali.

## 12. Riferimenti

PNT-0001 §§16, 19, 24, 40–42, PNT-0013, PNT-0318, PNT-0319, PNT-0320 e
PNT-0322.

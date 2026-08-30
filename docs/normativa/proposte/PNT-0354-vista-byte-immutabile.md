---
pnt: 0354
titolo: "Vista byte immutabile con lunghezza esplicita"
stato: Accettata
tipo: Standard
creata: 2026-08-16
aggiornata: 2026-08-30
autori:
  - Giacomo Picchiarelli
discussione: "https://github.com/gpicchiarelli/TALE/issues/355"
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0005
  - 0013
  - 0318
  - 0350
  - 0353
grado: G2
---

# PNT-0354 — Vista byte immutabile con lunghezza esplicita

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0354 |
| Titolo | Vista byte immutabile con lunghezza esplicita |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-16 / 2026-08-30 |
| Discussione | [#355](https://github.com/gpicchiarelli/TALE/issues/355) |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005, PNT-0013, PNT-0318, PNT-0350, PNT-0353 |
| Grado | G2 |
| Stato attuativo | Accettata; `T0W1` e RIM1 profilo 9; vista call-scoped; VM → uscita 42 |

## 2. Abstract

La proposta introduce una vista immutabile su un vettore posseduto dal
chiamante. La chiamata trasporta separatamente puntatore e lunghezza logica;
la vista non può sfuggire alla chiamata e l'accesso resta totalizzato mediante
un valore di ripiego.

## 3. Motivazione

Le sequenze compatte delle PNT-0351…0353 sono valori incorporati in un registro
e non modellano memoria indirizzabile. Il compilatore deve invece poter
consegnare a uno stadio una porzione valida di memoria senza copiarla, mantenendo
espliciti confine e durata. Questo incremento definisce il primo contratto
minimo di questo tipo.

### 3.1 Avanzamento verso l'autocompilazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Procedure che leggono un prefisso di lunghezza variabile di un buffer posseduto |
| Nuova proprietà del compilatore | ABI eterogenea puntatore più lunghezza e controllo dinamico del limite |
| Avvicinamento a `talec` in TALE | Scanner e riconoscitori possono ricevere finestre di ingresso senza copia |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Copiare il prefisso in `SequenzaByte` | Non prova provenienza, indirizzamento o durata |
| Affidare la lunghezza a un descrittore nascosto | Viola esplicitezza e rende meno verificabile l'ABI |
| Ammettere subito lunghezze calcolate | Richiede un contratto di capacità più generale |
| Prestito call-scoped con lunghezza letterale | Minimo confine reale, deterministico e verificabile |

## 5. Specifica / soluzione

### 5.1 Sintassi candidata

```text
TipoVista       ::= "VistaByte"
ArgomentoVista  ::= "presta" "(" IdentificatoreVettore ")"
LunghezzaVista  ::= LetteraleIntero
```

Nel profilo isolato `T0W1`, ogni procedura parametrica non principale dichiara
esattamente `(vista: VistaByte, n: Intero)`. Il primo parametro è la vista; il
secondo è la sua lunghezza logica. La chiamata corrispondente deve avere la
forma `f(presta(vettore_locale), n)`.

### 5.2 Semantica e tipi

1. Il vettore locale posseduto contiene esattamente quattro byte.
2. La lunghezza di chiamata è un letterale nell'intervallo chiuso `1…4`.
3. Il prestito nasce all'ingresso della chiamata e termina al suo ritorno.
4. La vista è immutabile e non può essere restituita, memorizzata o inoltrata.
5. `elemento(vista, indice, ripiego)` legge il byte solo se `indice < n`;
   altrimenti restituisce `ripiego`.
6. Il parametro `n` è un normale `Intero`; la vista non è un operando scalare.
7. `lunghezza(vista)` non appartiene a questo profilo: la lunghezza è esplicita.
8. Nell'incremento minimo, indice e ripiego di `elemento` sono letterali `u16`;
   questa restrizione rende verificabile in RIM1 l'origine puntatore-lunghezza.

### 5.3 Rappresentazione e ABI

La forma TALE-0 candidata è `T0W1`; RIM1 usa il profilo `9`. Nelle chiamate
tipizzate, `X0` contiene il puntatore alla cella posseduta e `X1` la lunghezza.
L'operazione postfix `32` consuma puntatore, lunghezza, indice e ripiego e
produce un intero. La chiamata aggregata resta codificata dall'operazione `25`.

### 5.4 Limiti intenzionali

Restano esclusi buffer oltre quattro byte, lunghezze, indici o ripieghi non letterali, vista vuota,
mutazione, restituzione o memorizzazione della vista, inoltro, sottoviste,
allocazione e ingresso esterno.

## 6. Proprietà

Sono garantiti provenienza locale verificabile, durata confinata, assenza di
scritture e copie implicite, limite logico esplicito, accesso totalizzato e
attraversamento deterministico di TALE-0, RIM1 e codegen AArch64.

## 7. Verifica

Il vettore canonico possiede i byte `[19, 20, 0, 0]` e presta lo stesso buffer
con lunghezze uno e due. La lettura dell'indice uno esercita prima il ripiego
(risultato 1) e poi il byte valido (risultato 22); il termine 19 porta l'uscita
a 42. Le prove negative coprono lunghezze 0 e 5, lunghezza non letterale,
assenza di `presta`, firma invertita, byte oltre 255 e forme RI corrotte.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Uso oltre la capacità | Lunghezza letterale convalidata `1…4` |
| Fuga del puntatore | Vista ammessa soltanto come argomento call-scoped |
| Confusione fra puntatore e scalare | Firma eterogenea obbligatoria e profilo isolato |
| Lettura oltre la lunghezza logica | Confronto dinamico prima dell'estrazione |
| Trattare la Bozza come canone | Firma e profilo isolati; stato registrato nell'indice |

## 9. Evoluzione e compatibilità

I profili precedenti restano invariati. PNT-0355 propone separatamente la prima
lunghezza composta con prova statica, senza modificare il sottoinsieme letterale
qui definito. Incrementi ulteriori potranno separare la capacità, accettare
intervalli nominali o collegare un ingresso esterno, ma dovranno preservare
provenienza, durata e totalizzazione qui definite.

## 10. Profili

Profilo candidato del compilatore TALE per Apple Silicon/AArch64/Mach-O;
escluso dai profili Accettati finché questa proposta resta Bozza.

## 11. Domande aperte

1. Contratto distinto di capacità per lunghezze non dimostrabili staticamente.
2. Provenienza di buffer ricevuti dall'ambiente di esecuzione.
3. Regole per sottoviste e inoltro senza fuga.

## 12. Riferimenti

PNT-0000; PNT-0001 §§19, 24, 40–42, 50.5; PNT-0005; PNT-0013;
PNT-0318 e PNT-0350…0353 (Bozze);
`docs/progetto/SCALA-AUTOSUFFICIENZA.md`;
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`.

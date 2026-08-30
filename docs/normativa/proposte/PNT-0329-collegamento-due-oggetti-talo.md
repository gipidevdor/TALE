---
pnt: 0329
titolo: "Collegamento separato minimo di due oggetti TALO"
stato: Accettata
tipo: Standard
creata: 2026-08-11
aggiornata: 2026-08-30
autori:
  - Giacomo Picchiarelli
discussione: "https://github.com/gpicchiarelli/TALE/issues/350"
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0002
  - 0003
  - 0004
  - 0005
grado: G2
---

# PNT-0329 — Collegamento separato minimo di due oggetti TALO

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0329 |
| Titolo | Collegamento separato minimo di due oggetti TALO |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-08-11 |
| Aggiornata | 2026-08-30 |
| Discussione | [#350](https://github.com/gpicchiarelli/TALE/issues/350) |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0003, PNT-0004, PNT-0005 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed: due TALO, `CALL26`, `taleld-moduli` → Mach-O uscita 42 |

## 2. Abstract

La proposta introduce il minimo collegamento separato verificabile: un oggetto
TALO principale contiene una chiamata AArch64 non risolta e un simbolo esterno;
un secondo oggetto definisce quel simbolo. Il collegatore valida entrambe le
unità, risolve una rilocazione `AARCH64_CALL26` e produce un Mach-O deterministico.

## 3. Motivazione

### 3.1 Problema

La catena candidata precedente abbassa tutte le procedure in un unico oggetto.
Non dimostra che un'interfaccia simbolica sopravviva alla compilazione
indipendente né che il collegatore risolva riferimenti fra unità.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Simboli esterni, rilocazioni, ordine degli oggetti e diagnostiche di
collegamento sono contratti osservabili della catena e richiedono una PNT.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Programmi composti da codice principale e libreria compilati in oggetti distinti |
| Nuova proprietà del compilatore | Un riferimento esterno resta esplicito fino al collegamento e viene risolto deterministicamente |
| Avanzamento verso `talec` in TALE | Consente di separare in seguito frontend, libreria fondamentale e compilatore senza fonderne i sorgenti |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Concatenare i sorgenti prima dell'analisi | Non è compilazione separata e nasconde il confine simbolico |
| Aggiungere subito sintassi `import`/`export` | Anticipa il modello dei moduli sorgente senza evidenza oggetto |
| Collegare archivi arbitrari | Introduce ordinamento, selezione e conflitti oltre il varco minimo |
| Due oggetti e una sola `CALL26` | Minimo caso completo, deterministico e falsificabile |

## 5. Specifica / soluzione

Il profilo riceve nell'ordine un oggetto **libreria** e un oggetto
**principale**, entrambi TALO v1. La libreria definisce esattamente il simbolo
globale funzione `_incrementa`. Il principale definisce `_inizio`, dichiara
`_incrementa` esterno e contiene esattamente una rilocazione
`AARCH64_CALL26` verso tale simbolo.

Il collegatore valida integralmente impronta, sezioni, simboli, stringhe e
rilocazione prima di leggere il codice. Dispone il codice principale per primo
e quello della libreria subito dopo, calcola il delta firmato in parole da
quattro byte, verifica l'intervallo `CALL26`, sostituisce soltanto il campo
immediato della `BL` e produce un oggetto collegato con `_inizio` a offset zero.

L'ordine degli ingressi è significativo e non viene riordinato. Il caso
canonico passa `41` a `_incrementa`, che restituisce `42`; `_inizio` termina il
processo con tale valore.

## 6. Proprietà

### 6.1 Proprietà garantite

Compilazione indipendente degli oggetti, riferimento esterno esplicito,
risoluzione deterministica, rifiuto prima dell'interpretazione di ingressi
malformati e Mach-O pre-firma byte-identico a parità di ingressi.

### 6.2 Proprietà non garantite

Non sono definiti sintassi sorgente dei moduli, importazioni transitivamente
chiuse, più simboli esterni, simboli deboli, dati, archivi, collegamento
incrementale, caricamento dinamico o scelta automatica dell'ordine.

## 7. Verifica

Le prove devono osservare due TALO validi e distinti, il simbolo esterno e la
rilocazione prima del collegamento, la `BL` risolta dopo il collegamento, il
Mach-O pre-firma deterministico e l'esecuzione con uscita 42. I negativi devono
coprire almeno impronta alterata, simbolo mancante, simbolo duplicato, tipo di
rilocazione errato, offset non allineato e ordine degli oggetti invertito.

Collegamenti minimi: questa PNT; `src/seed/taleld-moduli.seed`;
`strumenti/verifica-moduli-tale.py`; artefatti `talec-modulo-*` e
`taleld-moduli.seedbc.*`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere il prototipo con il modello sorgente dei moduli | Ambito limitato esplicitamente al confine TALO |
| Accettare oggetti ostili | Validazione completa prima di offset, simboli e codice |
| Dipendenza dall'ordine | Ordine esplicito e coperto da prova negativa |
| Confondere profilo moduli e canone aritmetico | Artefatti e target dedicati; stato Accettata nell'indice |

## 9. Evoluzione e compatibilità

Gli oggetti restano TALO v1 e non cambiano il profilo vigente. Estensioni a
più simboli o alla sintassi sorgente richiedono una PNT successiva. Nessun
artefatto precedente viene reinterpretato.

## 10. Profili

Profilo prodotto del collegamento separato minimo (due oggetti TALO); distinto dal profilo aritmetico F2–F3km e dal nucleo `talec-funzioni*` (PNT-0318…0328).

## 11. Domande aperte

La sintassi sorgente e il formato dell'interfaccia pubblica di un modulo TALE
restano aperti e fuori da questa proposta.

## 12. Riferimenti

PNT-0002 §§5.3–5.8; PNT-0003; PNT-0004; PNT-0005; PNT-0015.

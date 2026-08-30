---
pnt: 0333
titolo: "Codegen e collegamento guidati dall'interfaccia"
stato: Accettata
tipo: Standard
creata: 2026-08-11
aggiornata: 2026-08-30
autori:
  - Giacomo Picchiarelli
discussione: "https://github.com/gpicchiarelli/TALE/issues/351"
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0002
  - 0005
  - 0013
  - 0318
  - 0329
  - 0330
  - 0331
  - 0332
grado: G2
---

# PNT-0333 — Codegen e collegamento guidati dall'interfaccia

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0333 |
| Titolo | Codegen e collegamento guidati dall'interfaccia |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-08-11 |
| Aggiornata | 2026-08-30 |
| Discussione | [#351](https://github.com/gpicchiarelli/TALE/issues/351) |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0005, PNT-0013, PNT-0318, PNT-0329, PNT-0330, PNT-0331, PNT-0332 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed: ordine importi indipendente, rilocazioni e linker per nome, VM → uscita 42 |

## 2. Abstract

La proposta rimuove dal profilo a due procedure l'associazione implicita
`incrementa = slot 0`, `raddoppia = slot 1`. Il frontend accetta gli importi
qualificati nei due ordini, il codegen conserva l'ordine sorgente nella tabella
simboli TALO e assegna ogni rilocazione al simbolo chiamato. Il linker ricava le
destinazioni dai nomi, producendo lo stesso programma indipendentemente
dall'ordine dei record TALI e dei simboli esterni.

## 3. Motivazione

### 3.1 Problema

PNT-0332 serializza e consulta TALI, ma l'oggetto principale e il linker
restano quelli chiusi di PNT-0331. Un'implementazione può quindi trovare i nomi
nell'interfaccia e ignorare il risultato, continuando ad associare le due
chiamate alle posizioni prefissate. Questo difetto non emerge con un solo
ordine di importi e record.

### 3.2 Perché nella catena degli strumenti

La corrispondenza fra uso sorgente, simbolo esterno, indice di rilocazione e
definizione collegata è un contratto osservabile di compilatore, TALO e linker.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Moduli i cui importi qualificati non devono seguire l'ordine dell'interfaccia |
| Nuova proprietà del compilatore | Simboli e rilocazioni sono costruiti dai nomi sorgente e risolti per identità |
| Avanzamento verso `talec` in TALE | Un futuro modulo del compilatore può riorganizzare le dipendenze senza cambiare la semantica delle chiamate |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Imporre l'ordine TALI nel sorgente | Espone un dettaglio di serializzazione e rende fragili gli utilizzatori |
| Ordinare sempre alfabeticamente | Deterministico, ma perde l'ordine sorgente senza necessità |
| Conservare indici fissi e verificare soltanto i nomi | Non dimostra che codegen e linker usino davvero l'interfaccia |
| Simboli in ordine sorgente e risoluzione per nome | Mantiene tracciabilità e rende le permutazioni falsificabili |

## 5. Specifica / soluzione

### 5.1 Ordine degli importi

Il principale candidato ammette entrambe le sequenze:

```text
usa matematica.incrementa.
usa matematica.raddoppia.
```

```text
usa matematica.raddoppia.
usa matematica.incrementa.
```

Ogni nome deve comparire esattamente una volta e avere in TALI la firma
`(Intero) → Intero`. L'ordine dei record TALI non impone l'ordine degli importi.
La procedura resta `raddoppia(incrementa(20))`, quindi l'ordine di valutazione
delle chiamate non cambia con quello delle dichiarazioni.
Lo stesso testo resta deliberatamente un vettore negativo del profilo chiuso
PNT-0331: è positivo soltanto quando si seleziona il candidato PNT-0333.

### 5.2 Codegen TALO

I due simboli esterni sono emessi nell'ordine degli importi, seguiti da
`_inizio`. Le rilocazioni restano nell'ordine delle istruzioni di chiamata:

| Ordine importi | Simboli esterni | CALL26 a offset 4 | CALL26 a offset 8 |
| --- | --- | ---: | ---: |
| canonico | `_incrementa`, `_raddoppia` | indice 0 | indice 1 |
| invertito | `_raddoppia`, `_incrementa` | indice 1 | indice 0 |

Il TALO principale conserva dimensione 320 byte. La tabella stringhe invertita
è `NUL`, `_raddoppia`, `NUL`, `_incrementa`, `NUL`, `_inizio`, `NUL`.

### 5.3 Collegamento per nome

Il linker legge l'indice da ciascuna rilocazione, raggiunge il relativo record
di simbolo e confronta integralmente il nome con la tabella delle definizioni
della libreria. Aggiunge al posizionamento della libreria il valore del simbolo
trovato: `_incrementa` risolve all'offset 20 del codice collegato;
`_raddoppia` all'offset 28. Pertanto le due istruzioni restano rispettivamente
`BL +4` e `BL +5` in entrambi gli ordinamenti.

Non è conforme risolvere l'indice zero sempre verso `incrementa`, usare la
posizione del record TALI come indice TALO o ignorare il nome dopo averlo
validato.

### 5.4 Rifiuti obbligatori

Sono rifiutati: importo duplicato o mancante, nome assente o con firma errata
in TALI, simbolo esterno ignoto, rilocazione associata per posizione anziché
per nome, indici fuori intervallo, simboli duplicati e oggetto troncato. La
validazione TALI di PNT-0332 precede il codegen.

## 6. Proprietà

### 6.1 Proprietà garantite

- Ordine sorgente conservato nella tabella simboli.
- Chiamate associate ai nomi anche quando gli indici diventano `[1, 0]`.
- Ordine dei record TALI indipendente dall'ordine degli importi.
- Payload collegato identico per le due permutazioni.
- Evidenza sull'ospite e sulla Seed VM fino allo stato `42`.

### 6.2 Proprietà non garantite

Il profilo resta limitato a due importi distinti, un modulo libreria, procedure
unarie intere e una forma di corpo. Non definisce quantità sorgente arbitraria,
più moduli, alias, firme generali, dipendenze transitive, visibilità, archivi o
un linker TALO generale.

## 7. Verifica

1. I due ordini sorgente producono TALO distinti e validi da 320 byte.
2. Gli indici di rilocazione sono rispettivamente `[0, 1]` e `[1, 0]`.
3. TALI canonica e TALI con record invertiti producono lo stesso oggetto per
   uno stesso sorgente.
4. Il linker produce lo stesso Mach-O per entrambi gli oggetti.
5. Importi duplicati e oggetti con nome/rilocazione incoerenti sono rifiutati.
6. I due artefatti seedbc sono riproducibili, sotto `FILE_CAP` ed eseguiti
   dalla VM Seed; il Mach-O termina con `42`.

Collegamenti: prodotto ↔ `src/seed/talec-codegen-interfaccia.seed`; vettore ↔
`docs/normativa/vettori/moduli-multipli/principale-importi-invertiti.tale`;
oracolo ↔ `strumenti/verifica-codegen-interfaccia-tale.py`; VM ↔
`strumenti/prova-talec-codegen-interfaccia-vm.py`.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Indice TALO confuso con indice TALI | Mapping separato per nome e permutazioni incrociate nelle prove |
| Oggetto ostile induce accesso errato | Accettazione limitata ai layout costruiti e validati prima della risoluzione |
| Ordine sorgente perso nel backend | Confronto byte per byte della tabella stringhe |
| Confondere profilo moduli e canone aritmetico | Target dedicati; stato Accettata nell'indice |

## 9. Evoluzione e compatibilità

La fase successiva può sostituire le due alternative chiuse con un ciclo di
parsing e codegen su una quantità arbitraria di importi, mantenendo il mapping
per nome qui verificato. Nessun profilo Accettato viene reinterpretato.

## 10. Profili

Profilo prodotto del codegen guidato dall'interfaccia; distinto dal profilo aritmetico F2–F3km e dal nucleo `talec-funzioni*`.

## 11. Domande aperte

Restano aperti il limite sorgente parametrico, la codifica di firme generali e
la rappresentazione di importi da più moduli.

## 12. Riferimenti

PNT-0000; PNT-0001 §§14, 40, 50.5, 50.7; PNT-0002; PNT-0005; PNT-0009;
PNT-0013; PNT-0318; PNT-0329; PNT-0330; PNT-0331; PNT-0332;
`docs/agentic/policy-evidenze.md`.

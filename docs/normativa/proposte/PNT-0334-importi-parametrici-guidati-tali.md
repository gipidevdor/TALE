---
pnt: 0334
titolo: "Importi parametrici guidati da TALI"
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
  - 0333
grado: G2
---

# PNT-0334 — Importi parametrici guidati da TALI

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0334 |
| Titolo | Importi parametrici guidati da TALI |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-08-11 |
| Aggiornata | 2026-08-30 |
| Discussione | [#351](https://github.com/gpicchiarelli/TALE/issues/351) |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0005, PNT-0013, PNT-0318, PNT-0329…0333 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed: uno o due importi, TALI minima, layout TALO 261/260/320, VM → uscita 42 |

## 2. Abstract

La proposta sostituisce i frontend e layout separati per uno e due importi con
un piano prodotto da un ciclo. Il numero e l'ordine degli importi determinano
tabella simboli, rilocazioni, stringhe e offset TALO. Un modulo può importare
soltanto `incrementa` oppure soltanto `raddoppia`; l'interfaccia TALI deve
contenere le sole firme necessarie, senza imporre la posizione dei record.

## 3. Motivazione

PNT-0333 dimostra il collegamento per nome, ma conserva due alternative chiuse
per il profilo a due importi. Questo non dimostra che il compilatore sappia
derivare quantità e layout dalla sorgente. La minima estensione semantica utile
è rendere esprimibile un modulo con una sola dipendenza effettiva.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Moduli principali con una sola dipendenza qualificata, oltre al caso a due dipendenze |
| Nuova proprietà del compilatore | Parsing, simboli, rilocazioni e layout sono iterati sul piano d'importo |
| Avanzamento verso `talec` in TALE | Le dipendenze di uno stadio del compilatore possono essere descritte senza riempitivi posizionali |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare quattro costruttori specializzati | Duplica il layout e non rende falsificabile la parametrizzazione |
| Richiedere sempre entrambi gli importi | Impone una dipendenza inutilizzata |
| Generalizzare subito firme ed espressioni arbitrarie | Allarga più confini normativi nello stesso incremento |
| Piano iterato per uno o due nomi correnti | Minima estensione verificabile e compatibile con TALI v1 |

## 5. Specifica / soluzione

### 5.1 Piano degli importi

Dopo `modulo applicazione.` il frontend raccoglie in ordine sorgente uno o due
usi distinti scelti fra `matematica.incrementa` e `matematica.raddoppia`.
Zero importi, duplicati, nomi ignoti o più importi disponibili sono rifiutati.
Ogni nome deve esistere nella TALI fornita con firma `(Intero) → Intero`.

Il corpo a un importo è rispettivamente `incrementa(41)` o `raddoppia(21)`.
Il corpo a due importi resta `raddoppia(incrementa(20))`, indipendentemente
dall'ordine delle dichiarazioni.

### 5.2 Layout derivato

Il codegen itera sugli importi per emettere simboli esterni e stringhe, e sulle
chiamate per emettere le rilocazioni `AARCH64_CALL26`. Gli offset delle sezioni
sono calcolati dalle dimensioni prodotte e allineati a otto byte.

| Piano | Dimensione codice | Simboli | Rilocazioni | TALO |
| --- | ---: | ---: | ---: | ---: |
| solo `incrementa` | 16 | 2 | 1 | 261 byte |
| solo `raddoppia` | 16 | 2 | 1 | 260 byte |
| due importi, entrambi gli ordini | 20 | 3 | 2 | 320 byte |

La differenza di un byte fra i primi due casi deriva dalla tabella stringhe ed
è osservabile. Non è conforme fissare la dimensione a 320 byte o introdurre un
simbolo esterno inutilizzato.

### 5.3 Collegamento

Il linker itera sulle rilocazioni del principale e cerca ogni nome fra le due
definizioni della libreria candidata. Il codice collegato misura 32 byte con
un importo e 36 byte con due; il TALO interno pre-Mach-O misura rispettivamente
193 e 201 byte. La libreria completa resta inclusa deterministicamente.

### 5.4 Rifiuti obbligatori

Sono rifiutati: piano vuoto o duplicato, TALI priva del nome richiesto, nome o
firma non conformi, indice di simbolo incoerente, rilocazione posizionale,
oggetto troncato e layout non appartenente ai quattro piani validi.

## 6. Proprietà

### 6.1 Proprietà garantite

- Una TALI a un record è sufficiente per un sorgente a un importo.
- Quantità e ordine sorgente governano byte, simboli e rilocazioni TALO.
- L'ordine dei record TALI resta indipendente da quello sorgente.
- I quattro piani producono oggetti deterministici e collegabili.
- Gli artefatti SeedBC restano sotto `FILE_CAP` e attraversano la Seed VM.

### 6.2 Proprietà non garantite

Non sono definite firme generali, espressioni arbitrarie, più di due nomi
disponibili, più moduli libreria, alias, dipendenze transitive o un linker TALO
generale. Il limite di sedici record del formato TALI non implica sedici
importi esprimibili in questo profilo.

## 7. Verifica

1. I quattro piani producono TALO byte-a-byte uguali a un oracolo indipendente.
2. Le dimensioni sono `261`, `260`, `320`, `320` byte.
3. TALI minime a un record compilano i relativi sorgenti.
4. Permutazioni sorgente/TALI preservano il collegamento per nome.
5. Sorgenti invalidi e oggetti ostili sono rifiutati.
6. I due SeedBC sono riproducibili e la VM produce un Mach-O che termina `42`.

Collegamenti: prodotto ↔ `src/seed/talec-importi-parametrici.seed`; vettore ↔
`docs/normativa/vettori/moduli-multipli/principale-un-importo.tale`; oracolo ↔
`strumenti/verifica-importi-parametrici-tale.py`; VM ↔
`strumenti/prova-talec-importi-parametrici-vm.py`.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Parametrico dichiarato ma layout ancora fisso | Confronto indipendente di quattro dimensioni e byte |
| Nome TALI trovato ma non usato | TALI minime e permutazioni incrociate |
| Oggetto ostile forza accessi fuori layout | Accettazione byte-a-byte dei soli piani prodotti prima del collegamento |
| Confondere profilo moduli e canone aritmetico | Target dedicati; stato Accettata nell'indice |

## 9. Evoluzione e compatibilità

Il passo successivo può sostituire il catalogo chiuso dei due nomi con record
di firma generali e più unità, conservando il piano iterato. Nessun profilo
Accettato viene reinterpretato.

## 10. Profili

Profilo prodotto degli importi parametrici guidati da TALI; distinto dal profilo aritmetico F2–F3km e dal nucleo `talec-funzioni*`.

## 11. Domande aperte

Restano aperti la codifica generale delle firme, l'AST degli importi, più
moduli e la selezione della sola porzione di libreria raggiungibile.

## 12. Riferimenti

PNT-0000; PNT-0001 §§14, 40, 50.5, 50.7; PNT-0002; PNT-0005; PNT-0009;
PNT-0013; PNT-0318; PNT-0329; PNT-0330; PNT-0331; PNT-0332; PNT-0333;
`docs/agentic/policy-evidenze.md`.

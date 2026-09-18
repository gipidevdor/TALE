---
pnt: 0407
titolo: "Inoltro di due risultati composti"
stato: Bozza
tipo: Standard
creata: 2026-08-26
aggiornata: 2026-08-26
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0363
  - 0364
  - 0365
  - 0366
  - 0392
  - 0393
  - 0394
  - 0406
grado: G2
---

# PNT-0407 — Inoltro di due risultati composti

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0407 |
| Titolo | Inoltro di due risultati composti |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-26 / 2026-08-26 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0363…0366, PNT-0392…0394, PNT-0406 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato fino al Mach-O nativo; resta Bozza |

## 2. Abstract

La proposta consente a `principale` di produrre e conservare due valori
`RisultatoIntero`, quindi di inoltrarli insieme a una funzione consumatrice con
due parametri composti. Il consumatore totalizza il primo risultato e, soltanto
in caso d'errore, il secondo; usa infine un ripiego `Intero`. Identità, ordine,
tipo e coppie ABI dei due valori restano osservabili in TALE-0, T0Z1, RIG1 e
codice nativo. I formati binari esistenti restano invariati.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Produzione separata dalla scelta mediante inoltro simultaneo di due esiti composti a un consumatore |
| Proprietà del compilatore | Due valori `Somma[Intero,Intero]` distinti sopravvivono a un confine di chiamata senza alias, inversioni o perdita di componenti |
| Avvicinamento a `talec` in TALE | Più esiti di fasi o sottoprocedure possono essere consegnati insieme a una fase successiva che ne decide la priorità |

PNT-0406 conserva due risultati locali ma li analizza dentro `principale`.
PNT-0394 inoltra un solo risultato composto a un parametro. Nessuna delle due
prova contemporaneamente due valori composti vivi nell'ABI di chiamata.

Senza questo incremento il compilatore potrebbe riusare la prima coppia di
registri per il secondo argomento, invertire gli argomenti o scalarizzare un
risultato prima della chiamata e superare comunque le regressioni precedenti.
Il nuovo confine è osservabile e richiede pertanto una proposta dedicata.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Lasciare i due recuperi in `principale` | Non prova il passaggio simultaneo di due valori composti; respinta |
| Passare soltanto i contenuti scalari | Perde le varianti e non esercita l'ABI composta; respinta |
| Chiamare due consumatori monadici | Non mantiene entrambe le coppie nello stesso confine di chiamata; respinta |
| Funzione binaria con due parametri `RisultatoIntero` | Mantiene tipo, ordine e provenienza con i formati già disponibili; scelta adottata |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il vettore canonico è:

```text
funzione iniziale() restituisce RisultatoIntero.
restituisce errore(7).
funzione alternativo() restituisce RisultatoIntero.
restituisce successo(42).
funzione gestisce(primo: RisultatoIntero, secondo: RisultatoIntero) restituisce Intero.
restituisce recupera(primo, recupera(secondo, 24)).
funzione principale() restituisce Intero.
sia primo: RisultatoIntero = iniziale().
sia secondo: RisultatoIntero = alternativo().
restituisce gestisce(primo, secondo).
```

Il vettore è
[`inoltro-due-risultati-composti.tale`](../vettori/nucleo-semantico/inoltro-due-risultati-composti.tale).
Le due produttrici sono nullarie, distinte e restituiscono `RisultatoIntero`.
`gestisce` possiede esattamente due parametri `RisultatoIntero`, nello stesso
ordine dei legami locali, e restituisce `Intero`.

Entrambi gli inizializzatori vengono valutati in ordine lessicale prima della
chiamata. Il consumatore restituisce il contenuto del primo successo; se il
primo risultato è un errore esamina il secondo; se entrambi sono errori
restituisce il letterale di ripiego nel dominio `0…65535`.

### 5.2 TALE-0 e T0Z1

TALE-0 contiene quattro dichiarazioni. `gestisce` espone due parametri
`Risultato[Intero,Intero]` con indici zero e uno e due
`recupero_risultato` annidati. `principale` conserva due legami composti e
chiama `gestisce` con due riferimenti locali distinti nello stesso ordine. La
T0Z1 canonica misura 242 byte.

Il produttore Seed accetta soltanto il profilo chiuso di §5.1. Il
decodificatore controlla nomi, tipi, indici, firme, arità, ordine degli
argomenti, struttura dei recuperi e ripiego.

### 5.3 RIG1

`iniziale` e `alternativo` producono ciascuna una
`Somma[Intero,Intero]`. `gestisce` possiede due parametri dello stesso tipo e
cinque blocchi:

1. `ingresso` carica il parametro zero in `%0` e applica `salta_somma`;
2. `successo_iniziale` restituisce il contenuto ricevuto in `%1`;
3. `errore_iniziale` riceve il codice in `%2`, carica il parametro uno in `%3`
   e applica il secondo `salta_somma`;
4. `successo_alternativo` restituisce il contenuto ricevuto in `%4`;
5. `errore_alternativo` riceve il codice in `%5` e restituisce il ripiego `%6`.

`principale` chiama le due produttrici in `%0` e `%1`, poi `gestisce` in `%2`
con gli argomenti `[%0, %1]`. La RIG1 canonica misura 394 byte.

### 5.4 ABI e risorse

Il primo parametro composto usa `X0` per la variante e `X1` per il contenuto;
il secondo usa `X2` e `X3`. Il risultato scalare del consumatore torna in
`X0`. Il chiamante conserva le due coppie in celle distinte prima della
chiamata e il chiamato le copia in destinazioni virtuali distinte.

Non cambiano T0Z1, RIG1, i numeri delle operazioni, TALO, Mach-O o il limite
`FILE_CAP` di 65.536 byte.

## 6. Proprietà

### 6.1 Proprietà garantite

- due produttrici eseguite una volta e in ordine lessicale;
- due legami locali composti con provenienze distinte;
- chiamata binaria con firma e argomenti composti ordinati;
- due coppie ABI separate `X0`/`X1` e `X2`/`X3`;
- priorità del primo successo sul secondo;
- ripiego soltanto quando entrambi i risultati sono errori;
- uscite discriminanti 42, 30 e 24;
- byte-identità Seed/oracolo a ogni confine;
- formati e profili precedenti invariati.

### 6.2 Proprietà non garantite

Restano esclusi più di due risultati, parametri eterogenei, produttrici con
parametri, effetti osservabili, somme annidate, componenti diverse da `Intero`,
mutabilità, cicli RI e `phi` generali.

## 7. Verifica

La verifica deve dimostrare:

1. quattro dichiarazioni T0Z1 con due parametri composti ordinati;
2. applicazione binaria di `gestisce` ai due riferimenti locali distinti;
3. firma RIG1 `gestisce(Somma, Somma) → Intero`;
4. due caricamenti parametrici con indici zero e uno e due analisi totali;
5. chiamata RIG1 con argomenti `[%0, %1]`;
6. rifiuto di tipi, arità, indici, firme e argomenti alterati;
7. byte-identità T0Z1, RIG1, AArch64, TALO e Mach-O;
8. uscite RI e native 42, 30 e 24;
9. prodotti Seed riproducibili entro 65.536 byte.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-08-26:

| Confine / proprietà | Misura / esito riproducibile |
| --- | --- |
| Sorgente canonico | 457 byte; SHA-256 `12ebb180f64ed66f9cb4b0dbdc73e7168fc248aa4a2bfccac016c05e3fccd04a` |
| T0Z1 | 242 byte; SHA-256 `ca1e74533b21008aefe4364a78c73caf9deb25a9f22500d1f8628fcf937668f2`; byte-identica fra Seed e oracolo |
| RIG1 | 394 byte; SHA-256 `383532106bc9fd5e6d388e6378d87215e7c78c01c878f22c73d52f40b5d3aaa3` |
| Codice AArch64 | 428 byte; SHA-256 `fdf7f249460bbba7947efc9d3dc1184576fdc6b885584438a07dcad35c431202` |
| TALO | 730 byte; SHA-256 `f44d99249b1aab7fa8a5fcb35e3e225f322fdcdd1b4414a411823ae641aecffa` |
| Mach-O pre-firma | 20.480 byte; SHA-256 `71f01dffe6ae15baac5e36faa7971821de49a4143ab6ec63d97f4d3521124dd4`; uscita nativa 42 |
| Simboli | `_inizio` 0, `iniziale` 12, `alternativo` 80, `gestisce` 148, `principale` 340 |
| ABI composta | Primo parametro `X0`/`X1`, secondo `X2`/`X3`; coppie copiate e consumate separatamente |
| Stadi Seed osservabili | TALE→T0Z1 23.359 byte; T0Z1→RIG1 4.232; RIG1→TALO 37.637; TALO→Mach-O 7.736 |
| Variante primo successo | T0Z1/RIG1/TALO 242/394/730 byte; uscita nativa 30 |
| Variante doppio errore | T0Z1/RIG1/TALO 242/394/730 byte; uscita nativa 24 |
| Prodotti Seed persistenti | Frontend 41.399; RIG1 14.646; validatore 38.131; backend 38.169; collegatore 8.300 byte |
| Prove negative dedicate | Sei sorgenti e dodici documenti ostili nell'oracolo; sei sorgenti e otto T0Z1 nel frontend Seed; altre otto corruzioni T0Z1/RIG1 nella catena completa |

Comandi riproducibili:

```text
python3 strumenti/verifica-funzioni-tale.py
python3 strumenti/verifica-nucleo-semantico-tale.py --run
python3 strumenti/verifica-tale0-semantica-seed.py
python3 strumenti/verifica-rig1-seed.py
python3 strumenti/prova-talec-rig1-vm.py
```

## 8. Rischi e interazioni

PNT-0363…0366 e PNT-0392…0407 restano Bozze. I rischi principali sono
aliasare le due coppie, invertire gli argomenti, caricare due volte il parametro
zero, perdere una componente o usare una firma scalare. Le uscite 42/30/24, il
confronto byte-esatto e le prove ostili discriminano questi difetti.

La valutazione anticipata di entrambe le produttrici resta intenzionale nel
profilo puro corrente. Un futuro sistema di effetti dovrà definire
separatamente l'eventuale valutazione pigra.

## 9. Evoluzione e compatibilità

Le codifiche e gli artefatti dei profili PNT-0392…0406 restano byte-identici.
Un incremento successivo può inoltrare risultati eterogenei, aumentare l'arità
entro un contratto di risorse esplicito o applicare il profilo a una fase reale
del compilatore. Questi cambi osservabili richiedono una proposta dedicata.

## 10. Profili

Il profilo sorgente richiede le quattro funzioni canoniche, due produttrici
nullarie distinte, due legami `RisultatoIntero`, un consumatore binario e la
chiamata nell'ordine descritto. Il profilo RIG1 richiede quattro procedure,
cinque blocchi nel consumatore e una chiamata binaria in `principale`.

## 11. Domande aperte

1. Più di due risultati composti inoltrati insieme.
2. Componenti eterogenee o `Risultato[T, E]` generale.
3. Produttrici con parametri ed effetti osservabili.
4. Applicazione a un confine reale del compilatore scritto in TALE.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0363…0366, PNT-0392…0394 e PNT-0406…0407
(Bozze); `docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.

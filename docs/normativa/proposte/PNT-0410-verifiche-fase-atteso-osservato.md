---
pnt: 0410
titolo: "Verifiche di fase con valore atteso e osservato"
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
  - 0394
  - 0408
  - 0409
grado: G2
---

# PNT-0410 — Verifiche di fase con valore atteso e osservato

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0410 |
| Titolo | Verifiche di fase con valore atteso e osservato |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-26 / 2026-08-26 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0363…0366, PNT-0392, PNT-0394, PNT-0408…0409 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato fino al Mach-O nativo; resta Bozza |

## 2. Abstract

La proposta applica il profilo di PNT-0409 a due verifiche di fase che
confrontano un valore atteso con uno osservato. `verificaSintassi` e
`verificaTipi` ricevono due `Intero`; l'uguaglianza produce il successo
specifico della fase, mentre la differenza conserva il valore osservato nel
contenuto dell'errore. `principale` inoltra i due risultati composti e un
ripiego scalare a `gestisce`. T0Z1 e RIG1 non cambiano formato.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Verifiche binarie di fase possono confrontare valore atteso e osservato e conservare la misura discordante |
| Proprietà del compilatore | Due parametri distinti attraversano confronto e ramo; il valore osservato diventa contenuto dell'errore senza copie sintetiche |
| Avvicinamento a `talec` in TALE | Il calcolo delle osservazioni di fase può restare separato dalla loro validazione e dal recupero nel chiamante |

PNT-0409 confronta un solo codice con zero. Non discrimina il parametro usato
come riferimento da quello che deve essere restituito in errore e non esercita
una chiamata binaria che restituisce una somma tipata. Questo incremento colma
il varco conservando la stessa rappresentazione e la stessa ABI del risultato.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Continuare a usare un codice singolo | Non separa riferimento e osservazione; respinta |
| Restituire la differenza fra i valori | Perde il valore osservato originario; respinta |
| Costruire il risultato in `principale` | Elimina il ritorno composto della verifica; respinta |
| Due produttrici binarie con confronto e contenuto d'errore distinti | Esercita il nuovo confine senza cambiare formati; scelta adottata |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il vettore canonico è
[`verifiche-fase-atteso-osservato-risultati-inoltrati.tale`](../vettori/nucleo-semantico/verifiche-fase-atteso-osservato-risultati-inoltrati.tale).
Le due produttrici hanno firma
`(Intero, Intero) → RisultatoIntero`. Il corpo è esattamente un'alternativa
sulla condizione `osservato uguale atteso`: il ramo vero produce
rispettivamente `successo(30)` e `successo(42)`, il ramo falso
`errore(osservato)`. `gestisce` conserva la firma
`(RisultatoIntero, RisultatoIntero, Intero) → Intero` di PNT-0408.

`principale` chiama entrambe le verifiche una volta, conserva gli esiti in due
dichiarazioni immutabili distinte e li passa in ordine a `gestisce` con un
ripiego letterale nel dominio `0…65535`.

### 5.2 TALE-0 e T0Z1

Ogni produttrice centrale dichiara `atteso` e `osservato` come parametri
`Intero` distinti. L'alternativa confronta il secondo con il primo e il ramo
d'errore inietta il secondo nella `Somma[Intero,Intero]`. Le applicazioni in
`principale` hanno arità due e destinazioni distinte. La T0Z1 canonica misura
436 byte.

Il produttore Seed accetta soltanto questa forma chiusa e rifiuta nomi, tipi,
ordine dei parametri, condizione, successi, riferimenti, firme, arità o
destinazioni incompatibili.

### 5.3 RIG1

Ogni produttrice usa quattro blocchi: `ingresso`, `caso_successo`,
`caso_errore` e `unione`. `ingresso` acquisisce `%0` e `%1`, confronta
`%1` con `%0` e dirama. Il ramo d'errore inietta direttamente `%1`, dominante
nel blocco, e i due rami raggiungono `unione` con una
`Somma[Intero,Intero]`. Ogni produttrice conserva sette destinazioni virtuali.

`principale` emette quattro costanti, due chiamate binarie, il ripiego e la
chiamata ternaria a `gestisce`. La RIG1 canonica misura 659 byte.

### 5.4 ABI e risorse

Le produttrici ricevono il valore atteso in `X0`, quello osservato in `X1` e
restituiscono variante e contenuto in `X0`/`X1`. La chiamata a `gestisce` usa
`X0`/`X1`, `X2`/`X3` e `X4` come in PNT-0408. Non cambiano codifiche,
operazioni, limiti di frame, TALO, Mach-O o `FILE_CAP`.

## 6. Proprietà

### 6.1 Proprietà garantite

- due produttrici binarie distinte e valutate una volta;
- confronto fra parametro atteso e parametro osservato;
- errore contenente il parametro osservato, senza copia sintetica;
- somma tipata conservata attraverso unione, ritorno e chiamata;
- due esiti composti e ripiego inoltrati in ordine al consumatore;
- priorità del primo successo, poi del secondo, infine del ripiego;
- uscite discriminanti 42, 30, 24 e 37;
- byte-identità Seed/oracolo a ogni confine;
- artefatti dei profili precedenti invariati.

### 6.2 Proprietà non garantite

Restano esclusi diagnostici strutturati, componenti eterogenee, più di due
verifiche, osservazioni prodotte da un analizzatore reale, effetti osservabili,
mutabilità, cicli RI e l'impiego effettivo di queste funzioni dentro `talec`
scritto in TALE. In particolare, il codice `Intero` di questo profilo non è la
diagnostica TRD1 di PNT-0358.

## 7. Verifica

La verifica deve dimostrare:

1. firme binarie e due parametri distinti in TALE-0;
2. confronto osservato/atteso ed errore contenente il valore osservato;
3. quattro blocchi RIG1 per ciascuna produttrice;
4. dominanza di `%1` nel ramo d'errore e unione tipata;
5. due chiamate binarie distinte seguite dalla chiamata ternaria;
6. rifiuto di tipi, arità, indici, ordine, rami e destinazioni alterati;
7. byte-identità T0Z1, RIG1, AArch64, TALO e Mach-O;
8. uscite RI e native 42, 30, 24 e 37;
9. prodotti Seed riproducibili entro 65.536 byte.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-08-26:

| Confine / proprietà | Misura / esito riproducibile |
| --- | --- |
| Sorgente canonico | 704 byte; SHA-256 `db79c5ae5e4779e72778118e3b261857e2b747e81b5fe22a098e93a22da59c74` |
| T0Z1 | 436 byte; SHA-256 `2ff6c7b5cc72a88e4011f18ce712c3ab8436ed1c219081feae02eef6a31400d6`; byte-identica fra Seed e oracolo |
| RIG1 | 659 byte; SHA-256 `06a719d5b0b2a3feda27b4b412656463c267b24ff5f1b5918097fff050135513` |
| Codice AArch64 | 724 byte; SHA-256 `77036cf80d68aa83d883e08af7e927112fb5613e593c505bc8c4bf17fec56061` |
| TALO | 1.035 byte; SHA-256 `668d806adcce78ddfeeb3a92763b316c7192b0884adec33d85912e156e1ebfd3` |
| Mach-O pre-firma | 20.480 byte; SHA-256 `2ff1103d066eef9f426a3ec53cb8453b7b9e9e2a2f5bea1a963b30c9d9a1acd3`; uscita nativa 42 |
| Simboli | `_inizio` 0, `verificaSintassi` 12, `verificaTipi` 196, `gestisce` 380, `principale` 576 |
| ABI | Atteso in `X0`, osservato in `X1`; risultato in `X0`/`X1`; consumatore in `X0`…`X4` |
| Stadi Seed osservabili | TALE→T0Z1 25.694 byte; T0Z1→RIG1 6.412; RIG1→TALO 45.103; TALO→Mach-O 8.956 |
| Varianti native | primo successo 30; doppio errore con ripiego 24; doppio errore con ripiego 37 |
| Prodotti Seed persistenti | T0Z1 51.589; RIG1 14.646; validatore 44.537; backend 44.575; collegatore 8.300 byte |
| Prove negative dedicate | Sette sorgenti e sei RI ostili nell'oracolo; sette sorgenti e dieci T0Z1 nel frontend Seed; altre sedici corruzioni T0Z1/RIG1 nella catena completa |

Comandi riproducibili:

```text
python3 strumenti/verifica-funzioni-tale.py
python3 strumenti/verifica-nucleo-semantico-tale.py --run
python3 strumenti/verifica-tale0-semantica-seed.py
python3 strumenti/verifica-rig1-seed.py
python3 strumenti/prova-talec-rig1-vm.py
```

## 8. Rischi e interazioni

PNT-0363…0366 e PNT-0392…0410 restano Bozze. I rischi principali sono
invertire atteso e osservato, iniettare il parametro errato, confondere le
destinazioni delle verifiche, perdere la variante composta al ritorno o
accettare una chiamata con firma incoerente. Le forme negative, i limiti di
risorsa e i confronti byte-esatti discriminano tali difetti.

## 9. Evoluzione e compatibilità

Gli artefatti dei profili PNT-0392…0409 restano byte-identici. Diagnostici
strutturati, componenti eterogenee o uso di osservazioni prodotte da fasi reali
del compilatore sono cambi osservabili e richiedono una proposta dedicata.

## 10. Profili

Il profilo sorgente richiede quattro funzioni, due produttrici binarie con
alternativa canonica, due dichiarazioni immutabili composte e un consumatore
ternario. Il profilo RIG1 richiede quattro procedure, quattro blocchi per ogni
produttrice, cinque nel consumatore e chiamate binarie più una chiamata
ternaria su cinque registri.

## 11. Domande aperte

1. Diagnostici strutturati al posto dei codici interi.
2. Componenti di risultato eterogenee.
3. Osservazioni prodotte dalle fasi reali del compilatore scritto in TALE.
4. Contratto per più di otto registri argomento.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0363…0366, PNT-0392, PNT-0394 e PNT-0408…0410
(Bozze); `docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.

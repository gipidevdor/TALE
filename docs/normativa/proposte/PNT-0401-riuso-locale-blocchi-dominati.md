---
pnt: 0401
titolo: "Riuso locale attraverso blocchi dominati"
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
  - 0400
grado: G2
---

# PNT-0401 — Riuso locale attraverso blocchi dominati

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0401 |
| Titolo | Riuso locale attraverso blocchi dominati |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-26 / 2026-08-26 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0363…0366, PNT-0392, PNT-0394, PNT-0400 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato fino al Mach-O nativo; resta Bozza |

## 2. Abstract

La proposta estende PNT-0400 con un'alternativa nel calcolo del ripiego. Il
locale `parziale`, definito prima della diramazione, alimenta una somma nel
blocco vero e una somma diversa nel blocco falso. TALE-0 conserva
l'alternativa annidata; RIG1 rende espliciti i due successori e ammette nei
rami soltanto i valori definiti da blocchi dominatori.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Calcoli che preparano un valore una volta e lo riusano in rami condizionali esclusivi |
| Proprietà del compilatore | Analisi SSA a livello di procedura: una definizione dominante attraversa gli archi, una definizione di un fratello no |
| Avvicinamento a `talec` in TALE | Passi di analisi e diagnostica possono condividere stato preparato prima di una decisione senza duplicarlo |

PNT-0400 provava due consumatori nello stesso blocco. Non provava che
interprete, validatore e parte posteriore conservassero un valore attraverso
un cambio di blocco. Il nuovo varco introduce questa proprietà senza cambiare
la firma pubblica né l'ABI candidata.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Ricalcolare `base più incremento` in entrambi i rami | Non prova il trasporto della definizione dominante |
| Passare `parziale` come parametro di entrambi i blocchi | Aggiunge una copia esplicita non necessaria nel modello SSA corrente |
| Rendere visibili tutte le definizioni della procedura | Accetterebbe usi da blocchi fratelli o successori e rende il risultato dipendente dall'ordine di serializzazione |
| Calcolare i dominatori dal grafo prima della validazione degli usi | Distingue in modo deterministico definizioni lecite e illecite; scelta adottata |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il corpo canonico di `gestisce` è:

```text
sia parziale: Intero = base più incremento.
sia ripiego: Intero = se incremento uguale 2 allora parziale più incremento altrimenti parziale più base.
restituisce recupera(esito, ripiego).
```

La firma resta `(RisultatoIntero, Intero, Intero) → Intero`. Il vettore
canonico è
[`riuso-locale-blocchi-dominati-parametro-risultato-interprocedurale.tale`](../vettori/nucleo-semantico/riuso-locale-blocchi-dominati-parametro-risultato-interprocedurale.tale).

### 5.2 TALE-0 e T0Z1

T0Z1 conserva due legami immutabili. L'inizializzatore del secondo è una
`alternativa` con condizione `incremento uguale 2`; entrambi i rami leggono il
locale zero `parziale`, ma combinano rispettivamente `incremento` e `base`.
Il documento canonico misura 334 byte. Ordine, categorie, indici e operandi
sono parte del profilo chiuso.

### 5.3 RIG1 e dominanza

`gestisce` contiene cinque blocchi ordinati:

1. `ingresso` separa `successo` ed `errore` mediante `salta_somma`;
2. `successo` restituisce il contenuto composto;
3. `errore` riceve codice, base e incremento, definisce `%5 = somma(%3, %4)`,
   confronta l'incremento con due e salta ai due blocchi di ripiego;
4. `ripiego_vero` definisce `%8 = somma(%5, %4)`;
5. `ripiego_falso` definisce `%9 = somma(%5, %3)`.

Per ogni procedura, il validatore ricava predecessori e dominatori dal grafo.
Un'istruzione può leggere una definizione precedente nello stesso blocco o
una definizione posseduta da un dominatore proprio. Non può leggere una
definizione di un blocco fratello o successore. Le definizioni restano uniche
nell'intera procedura. La RIG1 canonica misura 385 byte.

Il prodotto Seed realizza questo profilo con un riconoscitore chiuso
byte-esatto e continua a usare la validazione semantica condivisa; non propone
ancora un produttore Seed generale per grafi arbitrari.

### 5.4 Valutazione, ABI e risorse

L'interprete RI conserva i valori SSA lungo il solo cammino eseguito. Il ramo
di successo non valuta il ripiego; nel ramo d'errore viene eseguito esattamente
uno fra `ripiego_vero` e `ripiego_falso`.

Variante e contenuto occupano `X0`/`X1`, `base` occupa `X2` e `incremento`
occupa `X3`. `gestisce` possiede dieci destinazioni, tre parametri e un
parametro composto. Il fotogramma riserva ventiquattro posizioni da sedici
byte; quindici celle, fino all'indice quattordici, sono effettivamente
indirizzate e restano nella portata candidata corrente.

## 6. Proprietà

### 6.1 Proprietà garantite

- un solo calcolo di `parziale`, condiviso dai due blocchi di ripiego;
- rifiuto degli usi fra blocchi fratelli o da un successore verso un
  predecessore;
- valutazione del solo ramo scelto e risultati discriminanti 42, 24 e 37;
- byte-identità Seed/oracolo per T0Z1, RIG1, AArch64, TALO e Mach-O;
- firma e ABI candidate invariate rispetto a PNT-0400;
- compatibilità byte per byte dei profili precedenti.

### 6.2 Proprietà non garantite

Restano esclusi cicli RI, nodi di unione aggiuntivi nel profilo del risultato,
valori `phi` generali, mutabilità, più risultati composti nella stessa firma,
spill generale e traboccamento aritmetico generalizzato.

## 7. Verifica

La verifica deve dimostrare:

1. equivalenza sorgente/TALE-0/T0Z1 e presenza dell'alternativa annidata;
2. grafo RIG1 a cinque blocchi e identità di `%5` nei due rami dominati;
3. rifiuto di riferimenti a `%8` dal ramo falso e a `%9` dal ramo vero;
4. rifiuto di riferimenti anticipati, destinazioni duplicate e condizione non
   logica;
5. non valutazione del ripiego per `successo(24)`;
6. byte-identità fra prodotto Seed e oracolo a ogni confine;
7. uscite RI e native 42, 24 e 37;
8. prodotti Seed riproducibili entro 65.536 byte.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-08-26:

| Confine / proprietà | Misura / esito riproducibile |
| --- | --- |
| Sorgente canonico | 543 byte; SHA-256 `84e75ae1ba3df898c28d38dc2a6a585faabeb3310265bf6e7c4bed619745ce64` |
| T0Z1 | 334 byte; SHA-256 `af37d6816e0fe370cffff20e2ceb85b2848babacc171120ec683b1d1b5f39da0`; byte-identica fra Seed e oracolo |
| RIG1 | 385 byte; SHA-256 `9f4355024fb62a7cddffc18650a6ba3f00f5ee55a88a76a77dceb78b71352066` |
| Codice AArch64 | 476 byte; SHA-256 `67d2a17374f054540154315e910422fd20782286eb71579ccb2198f0a054e91b` |
| TALO | 771 byte; SHA-256 `c826f67f7746f3f25fc2c6644523bd13f02bc1f99ab818c1cb923f72c8ba5ec9` |
| Mach-O pre-firma | 20.480 byte; SHA-256 `7416589aa37a9772b6d9f5f7285b2ec5225b727e308489911d3633c600aec5c4`; uscita nativa 42 |
| Simboli | `_inizio` 0, `tenta` 12, `inoltra` 80, `gestisce` 136, `principale` 384 |
| Risorse `gestisce` | 10 destinazioni, 3 parametri, 1 parametro composto; 24 posizioni riservate, 15 indirizzate, massimo indice 14 |
| Stadi Seed osservabili | TALE→T0Z1 25.247 byte; T0Z1→RIG1 5.806; RIG1→TALO 32.650; TALO→Mach-O 7.900 |
| Variante `successo(24)` | T0Z1/RIG1/TALO 334/385/771 byte; uscita nativa 24; stadi Seed 25.259/5.806/32.650/7.900 byte |
| Variante base 18, incremento 1 | T0Z1/RIG1/TALO 334/385/771 byte; uscita nativa 37; stadi Seed 25.247/5.806/32.650/7.900 byte |
| Prove negative dedicate | Otto sorgenti nell'oracolo, otto sorgenti Seed, otto T0Z1 centrali e sei RI/RIG1 di dominanza, oltre alle regressioni condivise, rifiutate |

I quattro stadi Seed delle tre varianti sono stati eseguiti separatamente
sulla macchina Seed. Gli artefatti coincidono con gli oracoli a ogni confine;
la firma ad hoc è applicata soltanto alle copie Mach-O eseguite.

Comandi riproducibili:

```text
python3 strumenti/verifica-funzioni-tale.py
python3 strumenti/verifica-nucleo-semantico-tale.py --run
python3 strumenti/verifica-tale0-semantica-seed.py
python3 strumenti/verifica-rig1-seed.py
python3 strumenti/prova-talec-rig1-vm.py
```

## 8. Rischi e interazioni

PNT-0363…0366 e PNT-0392…0401 restano Bozze. Il calcolo dei dominatori amplia
il validatore RI generale candidato, mentre il produttore Seed resta chiuso al
vettore PNT-0401. Il rischio principale è rendere visibile un valore di un
blocco non dominante oppure perdere `%5` attraversando il salto; le prove
negative e le tre uscite native discriminano entrambi i difetti.

## 9. Evoluzione e compatibilità

Le codifiche e gli artefatti PNT-0392…0400 restano byte-identici. PNT-0402
propone l'unione dopo i rami; più legami risultato, cicli e `phi` generali
restano incrementi separati.

## 10. Profili

Il profilo sorgente richiede le quattro funzioni canoniche, la firma ternaria
mista, due legami `Intero`, il confronto ordinato `incremento uguale 2`, le
somme ordinate `parziale più incremento` e `parziale più base`, il locale uno
come ripiego e argomenti letterali `0…65535`. Il profilo RIG1 richiede il grafo
a cinque blocchi descritto in §5.3.

## 11. Domande aperte

1. Più legami e parametri risultato.
2. `Risultato[T, E]` oltre la specializzazione intera.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0363…0366 e PNT-0392…0401 (Bozze);
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.

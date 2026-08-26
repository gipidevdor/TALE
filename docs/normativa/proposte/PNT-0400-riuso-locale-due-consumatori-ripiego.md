---
pnt: 0400
titolo: "Riuso locale in due consumatori del ripiego"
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
  - 0395
  - 0396
  - 0397
  - 0398
  - 0399
grado: G2
---

# PNT-0400 — Riuso locale in due consumatori del ripiego

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0400 |
| Titolo | Riuso locale in due consumatori del ripiego |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-26 / 2026-08-26 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0363…0366, PNT-0392…0399 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato fino al Mach-O nativo; resta Bozza |

## 2. Abstract

La proposta estende PNT-0399 con un terzo legame calcolato. Il valore locale
`parziale` alimenta sia `avanzato = parziale più incremento` sia
`ripiego = parziale più avanzato`: il flusso dei dati forma così un diamante
reale, conservato in T0Z1 e RIG1 e valutato soltanto nel ramo d'errore.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Trasformazioni che riusano un risultato intermedio in due calcoli successivi prima di totalizzare un errore |
| Proprietà del compilatore | Un valore virtuale conserva identità, tipo e dominanza attraverso due consumatori distinti senza duplicazione o ricostruzione |
| Avvicinamento a `talec` in TALE | Analisi e costruzione di diagnostiche possono diramare e ricomporre dati intermedi entro uno stadio |

PNT-0399 dimostrava una catena lineare: ogni valore calcolato aveva un solo
consumatore successivo. Il nuovo profilo verifica il primo riuso locale reale
nel sottosistema del risultato tipato e rende osservabile la condivisione del
valore fino al codice macchina.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Calcolare `parziale più parziale` | Dimostra due letture sintattiche ma non due consumatori distinti |
| Ricostruire `base più incremento` nel terzo calcolo | Perde l'identità del valore locale e non prova il riuso |
| Anticipare i tre calcoli nel blocco d'ingresso | Viola la non valutazione del ripiego nel ramo di successo |
| Conservare un solo valore `%5` condiviso da `%6` e `%7` | Rende il ventaglio esplicito e verificabile; scelta adottata |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il corpo canonico di `gestisce` è:

```text
sia parziale: Intero = base più incremento.
sia avanzato: Intero = parziale più incremento.
sia ripiego: Intero = parziale più avanzato.
restituisce recupera(esito, ripiego).
```

I tre legami immutabili `Intero` hanno indici zero, uno e due. Il locale zero
è letto negli inizializzatori dei locali uno e due; il locale uno è il secondo
operando del terzo calcolo. Il vettore canonico è
[`riuso-locale-ripiego-parametro-risultato-interprocedurale.tale`](../vettori/nucleo-semantico/riuso-locale-ripiego-parametro-risultato-interprocedurale.tale).

### 5.2 TALE-0 e T0Z1

La firma resta `(RisultatoIntero, Intero, Intero) → Intero`. T0Z1 annida tre
nodi `legame`, ciascuno con inizializzatore `somma`. Il documento canonico
misura 313 byte. Ordine, categorie e indici dei riferimenti sono parte del
profilo chiuso; una commutazione degli operandi non è equivalente.

### 5.3 RIG1 e valutazione

Nel ramo d'errore la trasformazione emette, in ordine:

1. il parametro di blocco per il codice d'errore;
2. i parametri `base` e `incremento`;
3. `%5 = somma(%3, %4)`;
4. `%6 = somma(%5, %4)`;
5. `%7 = somma(%5, %6)`;
6. `restituisci %7`.

Il valore `%5` ha quindi due consumatori distinti. Il ramo di successo
restituisce il contenuto senza valutare le somme. La RIG1 canonica misura 318
byte.

### 5.4 ABI e risorse

Variante e contenuto occupano `X0`/`X1`, `base` occupa `X2` e `incremento`
occupa `X3`; la codifica delle istruzioni AArch64 resta invariata. Il profilo
possiede otto destinazioni virtuali, tre parametri e un parametro composto.
Il fotogramma riserva venti posizioni da sedici byte; tredici celle sono
effettivamente indirizzate e l'indice massimo è dodici, entro il limite
candidato di PNT-0399.

## 6. Proprietà

### 6.1 Proprietà garantite

- tre ambiti e tre somme ordinate osservabili in T0Z1;
- il medesimo valore virtuale `%5` consumato da `%6` e `%7` in RIG1;
- nessuna duplicazione del primo calcolo e nessuna valutazione nel ramo di
  successo;
- byte-identità Seed/oracolo per T0Z1, RIG1, AArch64, TALO e Mach-O;
- uscite native discriminanti 42, 24 e 37;
- compatibilità byte per byte dei profili PNT-0392…0399.

### 6.2 Proprietà non garantite

Restano esclusi riusi attraverso blocchi non dominati, mutabilità, cicli fra
legami, più risultati composti nella stessa firma, spill generale e
traboccamento aritmetico generalizzato.

## 7. Verifica

La verifica deve dimostrare:

1. equivalenza sorgente/TALE-0/T0Z1 con i tre legami;
2. identità di `%5` nei due archi del ventaglio RIG1;
3. rifiuto di tipo, ordine, indice, categoria, operando e forma incompatibili;
4. non valutazione delle somme per `successo(24)`;
5. byte-identità fra prodotto Seed e oracolo a ogni confine;
6. uscite RI e native 42, 24 e 37;
7. prodotti Seed riproducibili entro 65.536 byte.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-08-26:

| Confine / proprietà | Misura / esito riproducibile |
| --- | --- |
| Sorgente canonico | 546 byte; SHA-256 `e1821605d833bb8706050544d09f30cbd1f13a3a29ccee225fdc25e94d5712c1` |
| T0Z1 | 313 byte; SHA-256 `c886b426adea1b63919cdafe312ed6c2826ffb5223023a65d8ae5735756133bc`; byte-identica fra Seed e oracolo |
| RIG1 | 318 byte; SHA-256 `ad44b6680b23b2259b35845e91827a1e468bde6689ef51ac245464a1a793a128` |
| Codice AArch64 | 412 byte; SHA-256 `e3939c61dbaf469bd0e94781a7f01b440f4b22f955fc54b2e0f0bdbe7ae72665` |
| TALO | 707 byte; SHA-256 `ed5a803beda1218fad167c0318c2bb3ed273072117fa1440693edcbf6a95020e` |
| Mach-O pre-firma | 20.480 byte; SHA-256 `8d0ee89eff6f00af6e7db38004c1afbb643ed092e699c9024d5674eded4634cb`; uscita nativa 42 |
| Simboli | `_inizio` 0, `tenta` 12, `inoltra` 80, `gestisce` 136, `principale` 320 |
| Risorse `gestisce` | 8 destinazioni, 3 parametri, 1 parametro composto; 20 posizioni riservate, 13 indirizzate, massimo indice 12 |
| Stadi Seed osservabili | TALE→T0Z1 24.989 byte; T0Z1→RIG1 5.348; RIG1→TALO 32.382; TALO→Mach-O 7.644 |
| Variante `successo(24)` | T0Z1/RIG1/TALO 313/318/707 byte; uscita nativa 24; stadi Seed 25.001/5.348/32.382/7.644 byte |
| Variante base 17, incremento 1 | T0Z1/RIG1/TALO 313/318/707 byte; uscita nativa 37; stadi Seed 24.989/5.348/32.382/7.644 byte |
| Prove negative dedicate | Otto sorgenti nell'oracolo, otto sorgenti Seed, otto T0Z1 centrali e dodici corruzioni specializzate T0Z1/RIG1, oltre alle regressioni condivise, rifiutate |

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

PNT-0363…0366 e PNT-0392…0401 restano Bozze. Il profilo non autorizza un
grafo generale né accessi oltre la sedicesima cella. Il rischio principale è
duplicare il primo calcolo oppure sostituirne un uso con un valore omonimo;
le prove strutturali e byte-per-byte controllano entrambi gli archi.

## 9. Evoluzione e compatibilità

Le codifiche e gli artefatti PNT-0392…0399 restano byte-identici. PNT-0401
propone separatamente il riuso fra blocchi dominati; incrementi ulteriori
possono aggiungere più risultati locali oppure una struttura dati necessaria
al compilatore. Un aumento della portata di indirizzamento richiede una
proposta dedicata.

## 10. Profili

Il profilo richiede le quattro funzioni canoniche, la firma ternaria mista,
tre dichiarazioni locali `Intero` con indici zero, uno e due, le somme ordinate
`parametro 1 + parametro 2`, `locale 0 + parametro 2` e
`locale 0 + locale 1`, il locale due come ripiego e argomenti letterali
`0…65535`.

## 11. Domande aperte

1. Più legami e parametri risultato.
2. `Risultato[T, E]` oltre la specializzazione intera.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0363…0366 e PNT-0392…0401 (Bozze);
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.

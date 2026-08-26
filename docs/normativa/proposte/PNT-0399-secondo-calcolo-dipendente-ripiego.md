---
pnt: 0399
titolo: "Secondo calcolo dipendente nel ripiego"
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
grado: G2
---

# PNT-0399 — Secondo calcolo dipendente nel ripiego

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0399 |
| Titolo | Secondo calcolo dipendente nel ripiego |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-26 / 2026-08-26 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0363…0366, PNT-0392…0398 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato fino al Mach-O nativo; resta Bozza |

## 2. Abstract

La proposta estende PNT-0398 sostituendo l'alias locale con un secondo calcolo
reale: `parziale = base più incremento`, poi
`ripiego = parziale più incremento`. T0Z1 conserva i due ambiti e le due somme;
RIG1 produce due valori virtuali dipendenti nel solo ramo d'errore. Il profilo
raffina inoltre il limite candidato della parte posteriore: sono vincolate le
celle effettivamente indirizzate, non tutte le posizioni soltanto riservate dal
fotogramma.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Consumatori che derivano una politica di ripiego con due trasformazioni scalari ordinate e dipendenti |
| Proprietà del compilatore | Un valore locale prodotto dal primo calcolo alimenta il secondo attraverso TALE-0, RIG1 e codice macchina senza essere ricostruito o confuso con un parametro |
| Avvicinamento a `talec` in TALE | Le fasi possono comporre più passi elementari, forma necessaria per analisi, normalizzazione e costruzione di diagnostiche |

PNT-0398 dimostrava due associazioni di nome ma una sola operazione. La stima
precedente del fotogramma respingeva il secondo valore anche quando tutte le
celle realmente caricate o salvate restavano nella portata dell'indirizzamento
esistente. Questo incremento chiude entrambe le lacune con un solo profilo
positivo e con un limite verificabile.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare l'alias di PNT-0398 | Non dimostra una dipendenza di calcolo reale |
| Valutare entrambe le somme nel blocco d'ingresso | Viola la non valutazione del ripiego nel ramo di successo |
| Aumentare indiscriminatamente il limite da sedici celle | Non distingue posizioni indirizzate e riserva interna; respinta |
| Validare ogni posizione effettivamente indirizzata | Mantiene invariata la codifica AArch64 e accetta soltanto fotogrammi dimostrabilmente raggiungibili; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il corpo canonico di `gestisce` è:

```text
sia parziale: Intero = base più incremento.
sia ripiego: Intero = parziale più incremento.
restituisce recupera(esito, ripiego).
```

Le due dichiarazioni immutabili `Intero` hanno indici locali zero e uno. La
prima somma legge i parametri scalari uno e due; la seconda legge il locale
zero e il parametro due, in quest'ordine. Il solo ripiego di `recupera` è il
locale uno. Il vettore canonico è
[`due-calcoli-ripiego-parametro-risultato-interprocedurale.tale`](../vettori/nucleo-semantico/due-calcoli-ripiego-parametro-risultato-interprocedurale.tale).

### 5.2 TALE-0 e T0Z1

La firma resta `(RisultatoIntero, Intero, Intero) → Intero`. T0Z1 annida due
nodi `legame`; entrambi gli inizializzatori sono nodi `somma`. Il primo
operando della seconda somma è un riferimento locale `Intero` di indice zero;
il secondo è un riferimento parametro `Intero` di indice due. Il documento
canonico misura 281 byte.

### 5.3 RIG1 e valutazione

Nel ramo d'errore la trasformazione emette, in ordine:

1. il parametro di blocco per il codice d'errore;
2. i parametri `base` e `incremento`;
3. `%5 = somma(%3, %4)`;
4. `%6 = somma(%5, %4)`;
5. `restituisci %6`.

Il ramo di successo restituisce il contenuto senza valutare le somme. La RIG1
canonica misura 310 byte e non coincide con PNT-0396…0398.

### 5.4 ABI e contratto candidato delle risorse

Variante e contenuto occupano `X0`/`X1`, `base` occupa `X2` e `incremento`
occupa `X3`. Non cambia la codifica delle istruzioni AArch64.

Per una procedura siano:

- `V` il numero di destinazioni virtuali;
- `A` l'arità logica;
- `C` il numero di parametri composti;
- `slot(d)` l'indice della destinazione `d` nell'ordine canonico.

La base delle componenti è `B = V + A + C`. La parte posteriore accetta la
procedura soltanto se `B ≤ 16` e, per ogni destinazione composta realmente
materializzata, `B + slot(d) < 16`. Il fotogramma può riservare posizioni
ulteriori non indirizzate; queste non sono conteggiate come accessi e non
estendono la portata ammessa. Nel profilo canonico sono riservate diciotto
posizioni da sedici byte, mentre l'indice massimo effettivamente indirizzato è
undici: dodici celle accessibili in totale.

Un prodotto costruito in una destinazione la cui seconda componente avrebbe
indice sedici o superiore resta rifiutato con diagnostica di risorsa.

## 6. Proprietà

### 6.1 Proprietà garantite

- ordine, tipo, indice e dipendenza dei due calcoli osservabili in T0Z1;
- due somme distinte e dipendenti osservabili in RIG1 e nel codice generato;
- nessuna valutazione del ripiego nel ramo di successo;
- controllo uniforme delle sole celle effettivamente indirizzate nel prodotto
  Seed e nell'oracolo;
- byte-identità Seed/oracolo per T0Z1, RIG1, AArch64, TALO e Mach-O;
- uscite native 42, 24 e 37.

### 6.2 Proprietà non garantite

Restano esclusi un terzo calcolo, più di due dichiarazioni, inizializzatori
impuri, mutabilità, traboccamento aritmetico generalizzato, spill oltre il
profilo corrente e più risultati composti nella stessa firma.

## 7. Verifica

La verifica deve dimostrare:

1. equivalenza sorgente/TALE-0/T0Z1 con entrambe le somme;
2. due somme dipendenti distinte nella RIG1;
3. rifiuto di tipo, ordine, indice, categoria, operando, arità e forma
   incompatibili;
4. accettazione del fotogramma canonico con dodici celle indirizzate e rifiuto
   di una componente che oltrepassa l'indice quindici;
5. byte-identità fra prodotto Seed e oracolo a ogni confine;
6. uscite RI e native 42, 24 e 37;
7. prodotti Seed riproducibili entro 65.536 byte.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-08-26:

| Confine / proprietà | Misura / esito riproducibile |
| --- | --- |
| Sorgente canonico | 497 byte; SHA-256 `459138b2024124d16995e4c831a31d521e976e2a718a72a7a1fe3aaa86167fac` |
| T0Z1 | 281 byte; SHA-256 `a5fa70742ecd261487a5db9ae5a46e033f8ceddcc2bb22f04a0f862dbf373635`; byte-identica fra Seed e oracolo |
| RIG1 | 310 byte; SHA-256 `30c60297d259e2f32e97e926a4f0e1984016544c79abbdbb6a16f73f24c497e5` |
| Codice AArch64 | 396 byte; SHA-256 `730e46eccf5c438e9bb2dc4849c7d14581e88385622b965f36c07153480515a4` |
| TALO | 691 byte; SHA-256 `05777d47320284f921902301cf014db8bfb0bb25086be0a8402b61aaa6c55e82` |
| Mach-O pre-firma | 20.480 byte; SHA-256 `1aaabed4aa8fa7578ef22b3c9b758a9b7f337d664546fcf2d519ee46d8e787e7`; uscita nativa 42 |
| Simboli | `_inizio` 0, `tenta` 12, `inoltra` 80, `gestisce` 136, `principale` 304 |
| Risorse `gestisce` | 7 destinazioni, 3 parametri, 1 parametro composto; 18 posizioni riservate, 12 indirizzate, massimo indice 11 |
| Stadi Seed osservabili | TALE→T0Z1 25.676 byte; T0Z1→RIG1 5.060; RIG1→TALO 32.350; TALO→Mach-O 7.580 |
| Variante `successo(24)` | T0Z1/RIG1/TALO 281/310/691 byte; uscita nativa 24; stadi Seed 25.688/5.060/32.350/7.580 byte |
| Variante base 33 | T0Z1/RIG1/TALO 281/310/691 byte; uscita nativa 37; stadi Seed 25.676/5.060/32.350/7.580 byte |
| Prove negative dedicate | Nove sorgenti nell'oracolo, nove sorgenti Seed, otto T0Z1 centrali e dodici corruzioni specializzate T0Z1/RIG1, oltre alle regressioni condivise, rifiutate |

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

PNT-0363…0366 e PNT-0392…0401 restano Bozze. Il nuovo criterio non autorizza
accessi oltre la sedicesima cella e non costituisce uno spill generale. Il
rischio principale è confondere spazio riservato con spazio indirizzabile o
anticipare il secondo calcolo nel ramo comune; prove positive, negative e
native coprono entrambi i casi.

## 9. Evoluzione e compatibilità

Le codifiche e gli artefatti PNT-0392…0398 restano byte-identici. PNT-0400
riusa il primo valore in due consumatori e introduce un terzo calcolo entro lo
stesso limite dimostrato. Estensioni attraverso blocchi o ai risultati locali
restano separate; un aumento della portata di indirizzamento richiede una
proposta dedicata.

## 10. Profili

Il profilo richiede le quattro funzioni canoniche, la firma ternaria mista, due
dichiarazioni locali `Intero` con indici zero e uno, le somme ordinate
`parametro 1 + parametro 2` e `locale 0 + parametro 2`, il locale uno come
ripiego e argomenti letterali `0…65535`.

## 11. Domande aperte

1. Riuso sicuro attraverso blocchi dominati.
2. Più parametri risultato e `Risultato[T, E]`.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0363…0366 e PNT-0392…0401 (Bozze);
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.

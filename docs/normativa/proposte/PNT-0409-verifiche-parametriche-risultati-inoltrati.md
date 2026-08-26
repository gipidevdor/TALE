---
pnt: 0409
titolo: "Verifiche parametriche con risultati inoltrati"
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
grado: G2
---

# PNT-0409 — Verifiche parametriche con risultati inoltrati

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0409 |
| Titolo | Verifiche parametriche con risultati inoltrati |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-26 / 2026-08-26 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0363…0366, PNT-0392, PNT-0394, PNT-0408 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato fino al Mach-O nativo; resta Bozza |

## 2. Abstract

La proposta estende il profilo chiuso di PNT-0408 con due produttrici unarie
distinte. `verificaSintassi` e `verificaTipi` ricevono un codice `Intero` e
restituiscono un `RisultatoIntero`: zero produce un successo specifico della
fase, mentre un valore diverso da zero diventa il contenuto dell'errore.
`principale` conserva entrambi gli esiti e li inoltra con un ripiego scalare a
`gestisce`. T0Z1 e RIG1 non cambiano formato.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Due verifiche modellate come fasi unarie possono produrre successi o errori dipendenti dall'ingresso |
| Proprietà del compilatore | Una somma tipata attraversa alternativa, unione interna, ritorno, due chiamate e il consumatore ternario |
| Avvicinamento a `talec` in TALE | Analisi sintattica e tipizzazione possono restare funzioni separate, con recupero centralizzato nel chiamante |

PNT-0408 usa due produttrici nullarie e rende variabile soltanto il ripiego.
Non dimostra che il contenuto d'errore provenga da un parametro dominante, né
che due fasi distinte conservino la propria identità attraverso ritorni e
chiamate. La nuova forma esercita tali confini senza introdurre effetti o
nuove codifiche.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Mantenere produttrici nullarie | Non collega l'esito all'ingresso della fase; respinta |
| Calcolare il risultato direttamente in `principale` | Elimina il ritorno composto interprocedurale; respinta |
| Usare una sola produttrice due volte | Non discrimina le destinazioni di chiamata; respinta |
| Due produttrici unarie con la stessa regola d'errore | Conserva struttura, tipi e separazione delle fasi; scelta adottata |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il vettore canonico è
[`verifiche-parametriche-risultati-inoltrati.tale`](../vettori/nucleo-semantico/verifiche-parametriche-risultati-inoltrati.tale).
Le due produttrici hanno firma `Intero → RisultatoIntero`. Il corpo è
esattamente un'alternativa sulla condizione `codice uguale 0`: il ramo vero
produce rispettivamente `successo(30)` e `successo(42)`, il ramo falso
`errore(codice)`. `gestisce` conserva la firma
`(RisultatoIntero, RisultatoIntero, Intero) → Intero` di PNT-0408.

`principale` chiama le due verifiche una volta, conserva gli esiti in due
dichiarazioni immutabili distinte e li passa in ordine a `gestisce` insieme a
un ripiego letterale nel dominio `0…65535`.

### 5.2 TALE-0 e T0Z1

Ogni produttrice centrale contiene un'alternativa di tipo
`Risultato[Intero,Intero]`. Il parametro zero alimenta sia il confronto sia il
contenuto del ramo d'errore. Le applicazioni in `principale` hanno arità uno e
destinazioni distinte. La T0Z1 canonica misura 394 byte.

Il produttore Seed accetta soltanto questa forma chiusa e rifiuta nomi, tipi,
condizione, successi, riferimenti, firme, arità, ordine o destinazioni
incompatibili.

### 5.3 RIG1

Ogni produttrice usa quattro blocchi: `ingresso`, `caso_successo`,
`caso_errore` e `unione`. `ingresso` carica il parametro `%0`, lo confronta
con zero e dirama. Il ramo d'errore inietta direttamente `%0`, che domina il
blocco, evitando una copia e mantenendo sette sole destinazioni virtuali. I
due rami raggiungono `unione` con una `Somma[Intero,Intero]`, poi la procedura
la restituisce.

`principale` emette due costanti, due chiamate unarie, il ripiego e la chiamata
ternaria a `gestisce`. La RIG1 canonica misura 643 byte.

### 5.4 ABI e risorse

Le produttrici ricevono il codice in `X0` e restituiscono variante e contenuto
in `X0`/`X1`. La chiamata a `gestisce` usa `X0`/`X1`, `X2`/`X3` e `X4` come in
PNT-0408. Il riuso del parametro dominante evita di oltrepassare le sedici
celle del frame corrente. Non cambiano codifiche, operazioni, limiti, TALO,
Mach-O o `FILE_CAP`.

## 6. Proprietà

### 6.1 Proprietà garantite

- due produttrici unarie distinte e valutate una volta;
- errore dipendente dal parametro senza duplicazione del valore dominante;
- somma tipata conservata attraverso unione, ritorno e chiamata;
- due esiti composti e ripiego inoltrati in ordine al consumatore;
- priorità del primo successo, poi del secondo, infine del ripiego;
- uscite discriminanti 42, 30, 24 e 37;
- byte-identità Seed/oracolo a ogni confine;
- artefatti precedenti invariati.

### 6.2 Proprietà non garantite

Restano esclusi diagnostici strutturati al posto del codice intero, componenti
eterogenee, più di due verifiche, effetti osservabili, mutabilità, cicli RI e
l'impiego effettivo di queste funzioni dentro `talec` scritto in TALE.

## 7. Verifica

La verifica deve dimostrare:

1. firme unarie e riferimento al parametro zero in TALE-0;
2. alternativa composta con successo letterale ed errore parametrico;
3. quattro blocchi RIG1 per ciascuna produttrice;
4. dominanza di `%0` nel ramo d'errore e unione tipata;
5. due chiamate unarie distinte seguite dalla chiamata ternaria;
6. rifiuto di tipi, arità, indici, rami e destinazioni alterati;
7. byte-identità T0Z1, RIG1, AArch64, TALO e Mach-O;
8. uscite RI e native 42, 30, 24 e 37;
9. prodotti Seed riproducibili entro 65.536 byte.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-08-26:

| Confine / proprietà | Misura / esito riproducibile |
| --- | --- |
| Sorgente canonico | 638 byte; SHA-256 `49e7278381f83396c32e94628587587dabd3dae7f19b74e83795596b72e271cb` |
| T0Z1 | 394 byte; SHA-256 `e17529df629be58b7cb84cf9d136b61551a0681d0a463646cadf7f1a502f7585`; byte-identica fra Seed e oracolo |
| RIG1 | 643 byte; SHA-256 `a28982fe44a260f3d36aa73b1a45d6cdf50f3aa0f253878011377be218ba1f2d` |
| Codice AArch64 | 692 byte; SHA-256 `56b6742865c6ca14ff45f3b8764c7def97789696e00cd08e092295319a95448f` |
| TALO | 1.003 byte; SHA-256 `5c8992719eb944878b294d7b5e96a9ce480bccd5658924d1f70865f418d923c2` |
| Mach-O pre-firma | 20.480 byte; SHA-256 `409934c780aa8981546c219be12b7663ad65211962f3bc0f965f3a20afcfcf8a`; uscita nativa 42 |
| Simboli | `_inizio` 0, `verificaSintassi` 12, `verificaTipi` 192, `gestisce` 372, `principale` 568 |
| ABI | Codice in `X0`; risultato in `X0`/`X1`; consumatore in `X0`…`X4` |
| Stadi Seed osservabili | TALE→T0Z1 24.890 byte; T0Z1→RIG1 5.940; RIG1→TALO 42.655; TALO→Mach-O 8.828 |
| Varianti native | primo successo 30; doppio errore con ripiego 24; doppio errore con ripiego 37 |
| Prodotti Seed persistenti | T0Z1 51.589; RIG1 14.646; validatore 42.153; backend 42.191; collegatore 8.300 byte |
| Prove negative dedicate | Sei sorgenti e cinque RI ostili nell'oracolo; sei sorgenti e otto T0Z1 nel frontend Seed; altre tredici corruzioni T0Z1/RIG1 nella catena completa |

Comandi riproducibili:

```text
python3 strumenti/verifica-funzioni-tale.py
python3 strumenti/verifica-nucleo-semantico-tale.py --run
python3 strumenti/verifica-tale0-semantica-seed.py
python3 strumenti/verifica-rig1-seed.py
python3 strumenti/prova-talec-rig1-vm.py
```

## 8. Rischi e interazioni

PNT-0363…0366 e PNT-0392…0409 restano Bozze. I rischi principali sono
duplicare il parametro nel ramo d'errore fino a esaurire il frame, confondere
le destinazioni delle due verifiche, perdere la variante composta al ritorno o
accettare una chiamata con firma incoerente. Le forme negative, i limiti di
risorsa e i confronti byte-esatti discriminano tali difetti.

## 9. Evoluzione e compatibilità

Gli artefatti dei profili PNT-0392…0408 restano byte-identici. Diagnostici
strutturati, componenti eterogenee o applicazione alle fasi reali del
compilatore sono cambi osservabili e richiedono una proposta dedicata.

## 10. Profili

Il profilo sorgente richiede quattro funzioni, due produttrici unarie con
alternativa canonica, due dichiarazioni immutabili composte e un consumatore
ternario. Il profilo RIG1 richiede quattro procedure, quattro blocchi per ogni
produttrice, cinque nel consumatore e una chiamata ternaria su cinque registri.

## 11. Domande aperte

1. Diagnostici strutturati al posto dei codici interi.
2. Componenti di risultato eterogenee.
3. Applicazione alle fasi reali del compilatore scritto in TALE.
4. Contratto per più di otto registri argomento.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0363…0366, PNT-0392, PNT-0394 e PNT-0408…0409
(Bozze); `docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.

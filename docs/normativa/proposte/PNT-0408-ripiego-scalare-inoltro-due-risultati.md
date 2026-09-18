---
pnt: 0408
titolo: "Ripiego scalare nell'inoltro di due risultati"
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
  - 0407
grado: G2
---

# PNT-0408 — Ripiego scalare nell'inoltro di due risultati

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0408 |
| Titolo | Ripiego scalare nell'inoltro di due risultati |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-26 / 2026-08-26 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0363…0366, PNT-0392, PNT-0394, PNT-0407 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato fino al Mach-O nativo; resta Bozza |

## 2. Abstract

La proposta estende il profilo chiuso di PNT-0407 con un terzo argomento
`Intero` scelto dal chiamante. `principale` inoltra due `RisultatoIntero` e il
ripiego a `gestisce`; il consumatore usa il valore scalare soltanto quando
entrambi i risultati sono errori. La chiamata occupa cinque registri ABI:
`X0`/`X1` e `X2`/`X3` per le due somme, `X4` per il ripiego. T0Z1 e RIG1 non
cambiano formato.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Una fase riceve insieme due esiti composti e una politica di recupero scelta dal chiamante |
| Proprietà del compilatore | La chiamata ternaria conserva due coppie composte e un valore scalare nell'ordine ABI |
| Avvicinamento a `talec` in TALE | Le fasi possono separare produzione degli esiti e decisione del ripiego senza incorporare una costante nel consumatore |

PNT-0407 verifica soltanto quattro registri argomento e incorpora il ripiego
nel corpo del consumatore. Il limite candidato è già di otto registri, ma
nessun vettore precedente rende osservabile il quinto dopo due argomenti
composti. Un errore potrebbe leggere nuovamente `X3`, omettere `X4` o
confondere il ripiego con il contenuto del secondo risultato.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare il letterale nel consumatore | Non esercita il quinto slot ABI; respinta |
| Scalarizzare uno dei risultati prima della chiamata | Perde la variante composta; respinta |
| Aggiungere una dichiarazione immutabile nel consumatore | Non prova la provenienza dal chiamante; respinta |
| Terzo parametro `Intero` | Mantiene tipi, ordine e formati esistenti; scelta adottata |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il vettore canonico è:

```text
funzione iniziale() restituisce RisultatoIntero.
restituisce errore(7).
funzione alternativo() restituisce RisultatoIntero.
restituisce successo(42).
funzione gestisce(primo: RisultatoIntero, secondo: RisultatoIntero, ripiego: Intero) restituisce Intero.
restituisce recupera(primo, recupera(secondo, ripiego)).
funzione principale() restituisce Intero.
sia primo: RisultatoIntero = iniziale().
sia secondo: RisultatoIntero = alternativo().
restituisce gestisce(primo, secondo, 24).
```

Il vettore è
[`ripiego-scalare-inoltro-due-risultati-composti.tale`](../vettori/nucleo-semantico/ripiego-scalare-inoltro-due-risultati-composti.tale).
Le produttrici restano nullarie e distinte. `gestisce` possiede esattamente i
parametri `(RisultatoIntero, RisultatoIntero, Intero)` e non contiene
dichiarazioni immutabili.
`principale` passa i due riferimenti locali in ordine e un letterale nel
dominio `0…65535`.

### 5.2 TALE-0 e T0Z1

La firma centrale è
`(Risultato[Intero,Intero], Risultato[Intero,Intero], Intero) → Intero`.
Il recupero più interno usa un riferimento al parametro due. La chiamata in
`principale` contiene tre argomenti: i riferimenti locali zero e uno, quindi
il letterale di ripiego. La T0Z1 canonica misura 261 byte.

Il produttore Seed accetta soltanto questa forma chiusa e rifiuta nomi, tipi,
indici, firme, arità, ordine o categoria degli argomenti incompatibili.

### 5.3 RIG1

`gestisce` conserva i cinque blocchi di PNT-0407. Nel blocco
`errore_alternativo`, dopo il parametro di blocco `%5`, carica il parametro
scalare di indice due in `%6` e lo restituisce. `principale` emette le due
chiamate produttrici in `%0` e `%1`, il ripiego in `%2`, quindi chiama
`gestisce` in `%3` con `[%0, %1, %2]`. La RIG1 canonica misura 402 byte.

### 5.4 ABI e risorse

Il primo risultato usa `X0`/`X1`, il secondo `X2`/`X3` e il ripiego `X4`.
Il risultato scalare torna in `X0`. Cinque registri restano entro il limite di
otto del profilo candidato. Non cambiano codifiche, numeri di operazione,
TALO, Mach-O o `FILE_CAP`.

## 6. Proprietà

### 6.1 Proprietà garantite

- due esiti composti valutati una volta e inoltrati in ordine;
- firma ternaria eterogenea risolta in TALE-0 e RIG1;
- coppie ABI distinte in `X0`/`X1` e `X2`/`X3`;
- ripiego scalare proveniente dal chiamante in `X4`;
- priorità del primo successo, poi del secondo, infine del ripiego;
- uscite discriminanti 42, 30, 24 e 37;
- byte-identità Seed/oracolo a ogni confine;
- artefatti precedenti invariati.

### 6.2 Proprietà non garantite

Restano esclusi più di due risultati, ripieghi calcolati in questa stessa
forma, parametri composti eterogenei nelle componenti, più di otto registri,
effetti osservabili, mutabilità, cicli RI e applicazione a una fase reale di
`talec`.

## 7. Verifica

La verifica deve dimostrare:

1. firma e riferimenti T0Z1 con indici zero, uno e due;
2. chiamata sorgente e centrale con tre argomenti ordinati;
3. firma RIG1 `Somma, Somma, Intero → Intero`;
4. caricamento del parametro scalare soltanto nel secondo ramo d'errore;
5. chiamata RIG1 con `[%0, %1, %2]`;
6. rifiuto di tipi, arità, indici e argomenti alterati;
7. byte-identità T0Z1, RIG1, AArch64, TALO e Mach-O;
8. uscite RI e native 42, 30, 24 e 37;
9. prodotti Seed riproducibili entro 65.536 byte.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-08-26:

| Confine / proprietà | Misura / esito riproducibile |
| --- | --- |
| Sorgente canonico | 483 byte; SHA-256 `5ecc0188ba7c122f9567bae6cbd547b5e5ddb3cacbebc637dd04164f0233bef6` |
| T0Z1 | 261 byte; SHA-256 `ff361f61ace5cb0d5adc8cb359e3df9c29b297d60564c3f059a6988aee90292d`; byte-identica fra Seed e oracolo |
| RIG1 | 402 byte; SHA-256 `8a37a5cf217df95e8e22188c76dbe204885c385bc08aad4f6947695d36101173` |
| Codice AArch64 | 444 byte; SHA-256 `9b52dc34e2982e28ad4482e5dcd5bb8b3a78c039b35b6a470a37004f24bc82ed` |
| TALO | 746 byte; SHA-256 `570e7072373a42bc190c5ac0036cb7d53729bdfa3b11418bcf5259d6d776a012` |
| Mach-O pre-firma | 20.480 byte; SHA-256 `8bc4afd2c5728c62dbf0b5739c2ac0b2963d2b22e0b99b39ccac9b1c18360252`; uscita nativa 42 |
| Simboli | `_inizio` 0, `iniziale` 12, `alternativo` 80, `gestisce` 148, `principale` 344 |
| ABI | `X0`/`X1`, `X2`/`X3`, `X4`; risultato scalare in `X0` |
| Stadi Seed osservabili | TALE→T0Z1 23.720 byte; T0Z1→RIG1 4.472; RIG1→TALO 39.421; TALO→Mach-O 7.800 |
| Varianti native | primo successo 30; doppio errore con ripiego 24; doppio errore con ripiego 37 |
| Prodotti Seed persistenti | T0Z1 51.589; RIG1 14.646; validatore 39.883; backend 39.921; collegatore 8.300 byte |
| Prove negative dedicate | Cinque sorgenti e quattro RI ostili nell'oracolo; cinque sorgenti e otto T0Z1 nel frontend Seed; altre nove corruzioni T0Z1/RIG1 nella catena completa |

Comandi riproducibili:

```text
python3 strumenti/verifica-funzioni-tale.py
python3 strumenti/verifica-nucleo-semantico-tale.py --run
python3 strumenti/verifica-tale0-semantica-seed.py
python3 strumenti/verifica-rig1-seed.py
python3 strumenti/prova-talec-rig1-vm.py
```

## 8. Rischi e interazioni

PNT-0363…0366 e PNT-0392…0408 restano Bozze. I rischi principali sono
confondere `X4` con il contenuto del secondo risultato, omettere il terzo
argomento, caricare un indice errato o accettare una firma scalare diversa.
Le uscite 24/37 e i confronti byte-esatti discriminano tali difetti.

## 9. Evoluzione e compatibilità

Gli artefatti dei profili PNT-0392…0407 restano byte-identici. Estensioni a
componenti eterogenee, ulteriori parametri o fasi reali del compilatore sono
cambi osservabili e richiedono una proposta dedicata.

## 10. Profili

Il profilo sorgente richiede quattro funzioni, due produttrici nullarie, due
dichiarazioni immutabili composte, un consumatore ternario e un ripiego
letterale nel chiamante.
Il profilo RIG1 richiede quattro procedure, cinque blocchi nel consumatore e
una chiamata ternaria che occupa cinque registri.

## 11. Domande aperte

1. Componenti di risultato eterogenee.
2. Ripiego calcolato dal chiamante nel medesimo profilo.
3. Applicazione a un confine reale del compilatore scritto in TALE.
4. Contratto per più di otto registri argomento.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0363…0366, PNT-0392, PNT-0394 e PNT-0407…0408
(Bozze); `docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.

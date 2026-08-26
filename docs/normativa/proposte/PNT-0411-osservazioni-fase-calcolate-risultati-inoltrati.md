---
pnt: 0411
titolo: "Osservazioni di fase calcolate con risultati inoltrati"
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
  - 0410
grado: G2
---

# PNT-0411 — Osservazioni di fase calcolate con risultati inoltrati

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0411 |
| Titolo | Osservazioni di fase calcolate con risultati inoltrati |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-26 / 2026-08-26 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0363…0366, PNT-0392, PNT-0394, PNT-0408, PNT-0410 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato fino al Mach-O nativo; resta Bozza |

## 2. Abstract

La proposta alimenta le verifiche binarie di PNT-0410 con risultati prodotti
da due funzioni di osservazione distinte. `osservaSintassi` e `osservaTipi`
calcolano ciascuna un `Intero` mediante una somma pura; `principale` usa le
chiamate nulle come secondi argomenti annidati di `verificaSintassi` e
`verificaTipi`, quindi inoltra i due risultati composti e il ripiego scalare a
`gestisce`. T0Z1 e RIG1 non cambiano formato.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Risultati di funzioni scalari di fase alimentano verifiche binarie che restituiscono risultati composti |
| Proprietà del compilatore | Chiamate annidate nulle, ordine di valutazione, destinazioni virtuali e ritorni ABI diventano osservabili insieme |
| Avvicinamento a `talec` in TALE | Produzione dell'osservazione, validazione e recupero possono vivere in procedure distinte |

PNT-0410 usa osservazioni letterali incorporate in `principale`. Non dimostra
che un valore restituito da un'altra funzione possa raggiungere la verifica
senza essere sostituito, riordinato o confuso con il valore atteso. Questo
incremento colma il varco conservando rappresentazioni, operazioni e ABI.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare osservazioni letterali | Non esercita un confine di chiamata scalare; respinta |
| Passare un parametro alle funzioni di osservazione | Porta `principale` a dieci destinazioni virtuali e supera il layout chiuso del frame corrente; rinviata a un incremento con contratto di risorse esplicito |
| Incorporare il calcolo nelle verifiche | Non separa osservazione e validazione; respinta |
| Due funzioni nulle con somma pura e chiamate annidate | Esercita il nuovo confine entro il frame e senza cambiare formati; scelta adottata |

La scelta delle funzioni nulle è conservativa e reversibile. Non costituisce
un aumento implicito dei limiti del frame e non maschera il limite corrente con
una diversa allocazione condivisa.

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il vettore canonico è
[`osservazioni-fase-calcolate-risultati-inoltrati.tale`](../vettori/nucleo-semantico/osservazioni-fase-calcolate-risultati-inoltrati.tale).
Le dichiarazioni, in ordine, sono `osservaSintassi`, `osservaTipi`,
`verificaSintassi`, `verificaTipi`, `gestisce` e `principale`.

Le prime due funzioni sono pure, nulle e restituiscono `Intero`; ciascun corpo
è la somma di due letterali nel dominio `0…65535`. Le verifiche e il
consumatore conservano firme e corpi di PNT-0410. `principale` usa esattamente
una chiamata a ciascun osservatore come secondo argomento della verifica
corrispondente, conserva i due `RisultatoIntero` in dichiarazioni immutabili e
li passa in ordine a `gestisce` con un ripiego letterale.

### 5.2 TALE-0 e T0Z1

Le procedure di osservazione centrali hanno arità zero, risultato `Intero`,
effetti vuoti e corpo `somma` su due letterali. Le applicazioni annidate in
`principale` hanno firme risolte `() → Intero`; le applicazioni esterne
conservano la firma `(Intero, Intero) → RisultatoIntero` e destinazioni
distinte. La T0Z1 canonica misura 538 byte.

Il produttore Seed accetta soltanto questa forma chiusa. Nomi, ordine,
operatori, arità, firme, applicazioni annidate, riferimenti o destinazioni
incompatibili sono rifiutati.

### 5.3 RIG1

Ogni osservatore usa un blocco `ingresso` con due costanti, una `somma` e un
`restituisci`. `principale` emette, in ordine: costante attesa, chiamata nulla
all'osservatore, chiamata binaria alla verifica; ripete la sequenza per la
seconda fase; emette il ripiego, la chiamata ternaria a `gestisce` e il
ritorno. Le otto destinazioni osservate vanno da `%0` a `%7`, con `%7`
restituita. La RIG1 canonica misura 793 byte.

### 5.4 ABI e risorse

Gli osservatori non ricevono argomenti e restituiscono lo scalare in `X0`.
Ogni verifica riceve atteso in `X0` e osservato in `X1`, poi restituisce
variante e contenuto in `X0`/`X1`. `gestisce` usa `X0`…`X4` come in
PNT-0408/0410. Non cambiano codifiche, limiti di frame, TALO, Mach-O o
`FILE_CAP`.

## 6. Proprietà

### 6.1 Proprietà garantite

- due osservatori scalari distinti, puri e valutati una volta;
- somme osservabili prima delle verifiche;
- chiamate nulle annidate come secondi argomenti delle chiamate binarie;
- ordine osservatore, verifica e consumatore conservato in TALE-0 e RIG1;
- risultati composti e ripiego inoltrati senza cambiare ABI;
- uscite discriminanti 42, 30, 24 e 37;
- byte-identità Seed/oracolo a ogni confine;
- artefatti dei profili precedenti invariati.

### 6.2 Proprietà non garantite

Gli osservatori non sono il lessico, l'analisi sintattica o la verifica di tipo
reali di `talec`; sono funzioni aritmetiche deterministiche che ne separano i
ruoli. Restano esclusi diagnostici strutturati, provenienza autenticata,
effetti osservabili, osservatori parametrici, più di due fasi, componenti
eterogenee, mutabilità, cicli RI e l'impiego effettivo del profilo dentro
`talec` scritto in TALE. I valori `Intero` non sono diagnostiche TRD1 o TRG1.

## 7. Verifica

La verifica deve dimostrare:

1. due procedure nulle con somme pure in TALE-0;
2. firme e destinazioni distinte delle chiamate annidate;
3. sequenza RIG1 costante/chiamata/chiamata per ciascuna fase;
4. conservazione delle verifiche, delle unioni composte e del consumatore;
5. rifiuto di nomi, operatori, arità, firme, indici e ordine alterati;
6. byte-identità T0Z1, RIG1, AArch64, TALO e Mach-O;
7. uscite RI e native 42, 30, 24 e 37;
8. prodotti Seed riproducibili entro 65.536 byte;
9. nessuna regressione dei profili precedenti.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-08-26:

| Confine / proprietà | Misura / esito riproducibile |
| --- | --- |
| Sorgente canonico | 866 byte; SHA-256 `fab998ccd824bf956106ab27ff3e815e05abf3ca600779a46b6f14f2e04c98a2` |
| T0Z1 | 538 byte; SHA-256 `1dfdc0bf9157335b710e63f4cececac649a5faa589dd818c8fde408a91d4f399`; byte-identica fra Seed e oracolo |
| RIG1 | 793 byte; SHA-256 `a97f1b141346f6ff15cb64572ef713f682c7c42a85feb9b1aa815a85ed63adcb` |
| Codice AArch64 | 868 byte; SHA-256 `8056f4419b3e29704ee9211ee502c093ebd3a169ce899b259d6e98fcb03b682a` |
| TALO | 1.255 byte; SHA-256 `ea2eae10d16793c63ada45c3d19f74dff528959efa7156ae4edfd84954974e4a` |
| Mach-O pre-firma | 20.480 byte; SHA-256 `12d8ab3fbfabb807d5becaa00bd487946d5b8ccea7f57f142c7c7744af2179c0`; uscita nativa 42 |
| Simboli | `_inizio` 0, `osservaSintassi` 12, `osservaTipi` 84, `verificaSintassi` 156, `verificaTipi` 340, `gestisce` 524, `principale` 720 |
| ABI | Osservatore in `X0`; atteso/osservato in `X0`/`X1`; risultato in `X0`/`X1`; consumatore in `X0`…`X4` |
| Stadi Seed osservabili | TALE→T0Z1 27.268 byte; T0Z1→RIG1 7.632; RIG1→TALO 48.277; TALO→Mach-O 9.836 |
| Varianti native | prima verifica riuscita 30; doppio errore con ripiego 24; doppio errore con ripiego 37 |
| Prodotti Seed persistenti | T0Z1 51.589; RIG1 14.646; validatore 47.175; backend 47.213; collegatore 8.300 byte |
| Prove negative dedicate | Sette sorgenti e sette RI ostili nell'oracolo; sette sorgenti e dodici T0Z1 nel frontend Seed; altre diciannove corruzioni T0Z1/RIG1 nella catena completa |

Comandi riproducibili:

```text
python3 strumenti/verifica-funzioni-tale.py
python3 strumenti/verifica-nucleo-semantico-tale.py --run
python3 strumenti/verifica-tale0-semantica-seed.py
python3 strumenti/verifica-rig1-seed.py
python3 strumenti/prova-talec-tale0-semantica-vm.py
python3 strumenti/prova-talec-rig1-vm.py
```

## 8. Rischi e interazioni

PNT-0363…0366 e PNT-0392…0411 restano Bozze. I rischi principali sono
riordinare le chiamate, usare l'osservatore della fase errata, fondere le
destinazioni, perdere il ritorno scalare prima della chiamata binaria o
accettare una firma incoerente. Le forme negative, i limiti di risorsa e i
confronti byte-esatti discriminano tali difetti.

Il profilo nullo non va interpretato come una fase reale del compilatore. Un
osservatore parametrico richiede prima di rendere esplicito e verificabile il
relativo contratto di frame o di introdurre un'allocazione compatibile tramite
una proposta dedicata.

## 9. Evoluzione e compatibilità

Gli artefatti dei profili PNT-0392…0410 restano byte-identici. Diagnostici
strutturati, osservatori parametrici, provenienza delle osservazioni o uso di
fasi reali sono cambi osservabili e richiedono una proposta dedicata.

## 10. Profili

Il profilo sorgente richiede sei funzioni: due osservatori nulli scalari, due
verifiche binarie con alternativa, un consumatore ternario e `principale` con
due dichiarazioni immutabili composte. Il profilo RIG1 richiede sei procedure,
un blocco per ciascun osservatore, quattro blocchi per ciascuna verifica,
cinque nel consumatore e un blocco in `principale`.

## 11. Domande aperte

1. Diagnostici strutturati al posto dei codici interi.
2. Osservazioni prodotte dalle fasi reali del compilatore scritto in TALE.
3. Contratto di frame per osservatori parametrici e chiamate annidate più ampie.
4. Provenienza autenticata delle osservazioni.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0363…0366, PNT-0392, PNT-0394, PNT-0408 e
PNT-0410…0411 (Bozze); `docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.

---
pnt: 0469
titolo: "Esito secondario verificato nella totalizzazione distinta"
stato: Bozza
tipo: Standard
creata: 2026-09-15
aggiornata: 2026-09-15
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0005
  - 0006
  - 0007
  - 0013
  - 0316
  - 0319
  - 0323
  - 0324
  - 0351
  - 0363
  - 0365
  - 0366
  - 0369
  - 0371
  - 0372
  - 0411
  - 0414
  - 0416
  - 0422
  - 0443
  - 0445
  - 0446
  - 0447
  - 0449
  - 0450
  - 0451
  - 0452
  - 0453
  - 0454
  - 0455
  - 0456
  - 0457
  - 0458
  - 0459
  - 0460
  - 0461
  - 0462
  - 0463
  - 0464
  - 0465
  - 0466
  - 0467
  - 0468
grado: G2
---

# PNT-0469 — Esito secondario verificato nella totalizzazione distinta

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0469 |
| Titolo | Esito secondario verificato nella totalizzazione distinta |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-15 / 2026-09-15 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0323, PNT-0324, PNT-0351, PNT-0363, PNT-0365, PNT-0366, PNT-0369, PNT-0371, PNT-0372, PNT-0411, PNT-0414, PNT-0416, PNT-0422, PNT-0443, PNT-0445…0468 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta sostituisce la costruzione diretta `errore(sondaSintassi(1))` di
PNT-0468 con la chiamata binaria nominata
`controllaSintassi(0, sondaSintassi(1))`. Il secondo `RisultatoIntero` della
totalizzazione è quindi prodotto da un verificatore esplicito, dopo una
chiamata scalare annidata e prima del ripiego finale. Non vengono aggiunti
tipi, operazioni, ABI, formati o profili pubblici. La proposta è **Bozza** e
non modifica il canone Accettato.

## 3. Motivazione

PNT-0468 calcola i due valori scalari terminali, ma costruisce ancora il
secondo esito direttamente nel chiamante. Una parte anteriore più vicina a
`talec` scritto in TALE deve poter conservare anche il confine nominale che
confronta risultato atteso e osservato e produce l'esito strutturato usato
dalla fase successiva.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Totalizzatori il cui secondo esito è prodotto da un verificatore binario nominato alimentato da una fase scalare |
| Nuova proprietà del compilatore | Una chiamata strutturata annidata è risolta, tipizzata e abbassata come grafo SSA prima di essere passata senza iniezione o costruttore diretto |
| Avvicinamento a `talec` in TALE | Le diagnostiche di fase attraversano due confini nominali distinti prima della totalizzazione, come richiesto da una pipeline reale |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare `errore(...)` nel chiamante | Lascia incorporata la politica di verifica; respinta |
| Aggiungere una nuova procedura | Aumenta la tabella nominale senza una capacità necessaria; respinta |
| Usare `controllaTipi` | Non corrisponde al produttore `sondaSintassi`; respinta |
| Riutilizzare `controllaSintassi` | Esercita una firma binaria già raccolta e rende esplicito il confine; adottata |

## 5. Specifica / soluzione

### 5.1 Forma sorgente candidata

La forma positiva conserva le otto procedure di PNT-0468 e termina con:

```text
restituisce combina(
  coordinaDiagnostica(preparaFase(elemento(sequenza(1, 2), 0, 0))),
  controllaSintassi(0, sondaSintassi(1)),
  sondaTipi(1)
).
```

`sondaSintassi(1)` produce 7; `controllaSintassi(0, 7)` produce `errore(7)`.
Il primo argomento resta `successo(42)` e il ripiego resta 1, quindi l'uscita
osservabile è 42. Nome del verificatore, valore atteso, produttore annidato,
arità o ordine diversi sono fuori dalla classe delimitata.

### 5.2 Confini binari e risorse

T0Z1 deve rappresentare il secondo argomento come chiamata binaria alla
procedura risolta all'indice 2, con letterale zero e chiamata annidata alla
procedura 0. RIG1 deve emettere una chiamata unaria a `sondaSintassi`, una
chiamata binaria a `controllaSintassi`, il ripiego calcolato e la chiamata
ternaria a `combina`, in quest'ordine. Il documento resta di otto procedure;
il limite resta di sedici valori virtuali e 32 celle interne.

La compattazione degli involucri SeedBC usa salti terminali e normalizza le
assegnazioni booleane complementari soltanto quando il tipo è dimostrato. È
una correzione interna dell'emettitore: non cambia bytecode, ABI, formato né
uscite dei programmi e recupera margine sotto `FILE_CAP`.

## 6. Proprietà

### 6.1 Proprietà garantite

- le forme PNT-0449…0468 devono restare byte-identiche;
- T0Z1, RIG1, TALO e Mach-O pre-firma devono essere deterministici;
- il verificatore deve essere risolto nominalmente e ricevere gli argomenti
  nell'ordine sorgente, ciascuno valutato una volta;
- il secondo esito deve attraversare la chiamata a `controllaSintassi`, senza
  una costruzione diretta sostitutiva;
- il comando pubblico deve terminare con 42;
- sorgenti con nome, valore atteso, produttore o arità corrotti devono produrre
  TFD1 senza uscita parziale;
- mutazioni degli indici e degli operandi T0Z1/RIG1 devono essere rifiutate;
- tutti i prodotti SeedBC e l'involucro sorgente massimo devono restare sotto
  `FILE_CAP`.

### 6.2 Proprietà non garantite

La proposta non introduce accumulo di diagnostiche, testo diagnostico,
risultati parametrici, effetti, memoria, moduli della fase o un profilo
pubblico. Non consolida T0Z1 o RIG1 nel canone.

## 7. Verifica

1. Confrontare il T0Z1 Seed con l'oracolo indipendente e ricodificarlo.
2. Verificare indici, arità e operandi della chiamata binaria annidata.
3. Abbassare in RIG1 e verificare ordine, singola valutazione e uso del
   risultato del verificatore nella chiamata ternaria.
4. Ricodificare ed eseguire RIG1 ottenendo 42.
5. Rifiutare le mutazioni sorgente, T0Z1 e RIG1 delimitate.
6. Produrre TALO, collegare il Mach-O ed eseguire il comando pubblico.
7. Ripetere la catena positiva e due casi negativi nella macchina di
   Fondazione.
8. Rieseguire regressioni SeedBC, terminologia e documentazione.

Il vettore
[`osservazioni-fase-esito-secondario-verificato.tale`](../vettori/nucleo-semantico/osservazioni-fase-esito-secondario-verificato.tale)
è stato attraversato dal prodotto Seed, dall'oracolo indipendente, dalla
macchina di Fondazione e dal comando pubblico; l'uscita nativa è 42.

| Confine | Dimensione | SHA-256 |
| --- | ---: | --- |
| T0Z1 | 1.014 byte | `b77a12b306e09c09c4e468428ffdb24597baf4a864c48f4278ebdf268938a501` |
| RIG1 | 1.126 byte | `1b6df3fc73da6fbdca185d7dcbda9a7ca9b995254b328b4c3cc65c430f5d04bb` |
| TALO | 1.772 byte | `d52209a936c19aade78e6d995b487a39269f9c085e12426ca397bc431675b05e` |

I prodotti SeedBC dipendenti misurano 63.750 byte per la parte anteriore
componibile (200 procedure, SHA-256
`fd35c8cc2d88e02c899db8ddb523abb029c32cfd2541473241b1b1ac032430ce`),
19.607 byte per il trasformatore RIG1 (54 procedure, SHA-256
`560ed3f26400b83cd79eb7a4455ec71feb12f63c0de37a92295a674bb8abfbf9`),
64.761 byte per il validatore RIG1 (126 procedure, SHA-256
`d0d19e338f12eaea8c069cac74e962d56f9f3e890bb4232862f91718525d5206`)
e 61.623 byte per la parte posteriore RIG1 (148 procedure, SHA-256
`f7b09e8b2a822fecd643accaeca98c9d96dba756a9fd9b143339521ad4f780f5`).
L'involucro con 2.048 byte di sorgente misura 65.182 byte e lascia 354 byte
sotto `FILE_CAP`.

La verifica attuativa copre quattro sorgenti ostili, tre mutazioni T0Z1 e tre
mutazioni RIG1; due sorgenti ostili attraversano inoltre la macchina di
Fondazione e producono TFD1. Le forme PNT-0449…0468 restano byte-identiche.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Risolvere il verificatore sbagliato | Indice nominale controllato in T0Z1 e RIG1 |
| Scambiare atteso e osservato | Operandi SSA controllati e casi negativi dedicati |
| Duplicare la fase annidata | Una sola chiamata unaria e un solo uso nel verificatore |
| Compattare una coda non equivalente | Esecuzione nella VM di Fondazione e confronto byte per byte degli output |
| Esaurire `FILE_CAP` | Misura del caso massimo e rigenerazione deterministica dei quattro prodotti dipendenti |

## 9. Evoluzione e compatibilità

Il prossimo incremento utile può sostituire anche il terzo argomento con un
risultato strutturato verificato oppure propagare la stessa composizione nelle
altre grammatiche. Ogni variazione osservabile richiede una proposta dedicata.

## 10. Profili

La proposta non introduce un profilo pubblico. Estende soltanto la classe
candidata PNT-0411 riconosciuta dal comando unificato.

## 11. Riferimenti

- [PNT-0468](PNT-0468-ripiego-finale-calcolato-totalizzazione.md)
- [`progetto-tale.md`](../../agentic/progetto-tale.md)
- [`SCALA-AUTOSUFFICIENZA.md`](../../progetto/SCALA-AUTOSUFFICIENZA.md)
- [`STRATEGIA-DI-AUTOCOMPILAZIONE.md`](../../progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md)

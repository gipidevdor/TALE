---
pnt: 0468
titolo: "Ripiego finale calcolato nella totalizzazione distinta"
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
grado: G2
---

# PNT-0468 — Ripiego finale calcolato nella totalizzazione distinta

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0468 |
| Titolo | Ripiego finale calcolato nella totalizzazione distinta |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-15 / 2026-09-15 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0323, PNT-0324, PNT-0351, PNT-0363, PNT-0365, PNT-0366, PNT-0369, PNT-0371, PNT-0372, PNT-0411, PNT-0414, PNT-0416, PNT-0422, PNT-0443, PNT-0445…0467 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta sostituisce il ripiego finale costante di PNT-0467 con il valore
prodotto dalla chiamata unaria nominata `sondaTipi(1)`. `principale` calcola
così due argomenti scalari distinti, costruisce il secondo `RisultatoIntero` e
invoca `combina` conservando ordine e singola valutazione. Non vengono aggiunti
tipi, operazioni, ABI, formati o profili pubblici. La proposta è **Bozza** e non
modifica il canone Accettato.

## 3. Motivazione

PNT-0467 calcola il carico del secondo esito ma lascia incorporato il valore di
ripiego terminale. Un compilatore più autosufficiente deve rappresentare anche
la politica finale come un calcolo nominato, mantenendola distinta dal carico
diagnostico e senza duplicare letterali o chiamate nella RIG1.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Totalizzatori il cui ripiego scalare finale è prodotto da una procedura nominata |
| Nuova proprietà del compilatore | Due chiamate scalari in argomenti eterogenei sono valutate una volta, ordinate e riusano canonicamente il medesimo letterale SSA |
| Avvicinamento a `talec` in TALE | La politica diagnostica può derivare sia il carico sia il ripiego terminale dai risultati di fasi nominate, senza costanti incorporate nel coordinamento |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare il ripiego zero | Non esercita la produzione nominata del terzo argomento; respinta |
| Aggiungere una nona procedura | Amplia la raccolta nominale senza una capacità semantica ulteriore; respinta |
| Riutilizzare `sondaSintassi` | Confonderebbe il produttore del carico con quello del ripiego; respinta |
| Riutilizzare `sondaTipi(1)` | Produce un ripiego distinto con firma già verificata e senza nuovi simboli; adottata |

## 5. Specifica / soluzione

### 5.1 Forma sorgente candidata

La forma positiva conserva le otto procedure di PNT-0467 e termina con:

```text
restituisce combina(
  coordinaDiagnostica(preparaFase(elemento(sequenza(1, 2), 0, 0))),
  errore(sondaSintassi(1)),
  sondaTipi(1)
).
```

`sondaSintassi(1)` produce 7 e alimenta `errore`; `sondaTipi(1)` produce 1 e
alimenta il ripiego terminale. Il primo argomento resta `successo(42)`, quindi
l'uscita osservabile rimane 42. Nome, arità, argomento o composizione diversi
sono fuori dalla classe delimitata.

### 5.2 Confini binari e risorse

T0Z1 deve conservare entrambe le chiamate unarie negli argomenti distinti del
nodo totalizzante. RIG1 deve emettere nell'involucro, in ordine, la chiamata
alla coordinatrice, il carico calcolato, la costruzione dell'errore, il ripiego
calcolato e la chiamata ternaria. Il documento resta di otto procedure; il
letterale uno può alimentare entrambe le chiamate senza una seconda definizione
SSA. Restano vigenti i limiti di sedici valori virtuali e 32 celle interne.

## 6. Proprietà

### 6.1 Proprietà garantite

- le forme PNT-0449…0467 devono restare byte-identiche;
- T0Z1, RIG1, TALO e Mach-O pre-firma devono essere deterministici;
- carico e ripiego devono essere valutati una sola volta e nell'ordine del
  sorgente;
- il letterale uno deve essere riusato nella RIG1 senza definizioni morte;
- il comando pubblico deve terminare con 42;
- sorgenti con nome, arità, argomento o composizione corrotti devono produrre
  TFD1 senza uscita parziale;
- mutazioni degli indici o degli operandi nei confini binari devono essere
  rifiutate;
- i prodotti SeedBC e l'involucro sorgente massimo devono restare sotto
  `FILE_CAP`.

### 6.2 Proprietà non garantite

La proposta non introduce risultati parametrici, diagnostiche testuali,
accumulo di errori, effetti, memoria, compilazione separata della fase o un
profilo pubblico. Non consolida T0Z1 o RIG1 nel canone.

## 7. Verifica

1. Confrontare il T0Z1 Seed con l'oracolo indipendente e ricodificarlo.
2. Verificare le due chiamate unarie, i loro indici, argomenti e posizioni.
3. Abbassare in RIG1 e verificare ordine, singola valutazione e riuso del
   letterale SSA.
4. Ricodificare ed eseguire RIG1 ottenendo 42.
5. Rifiutare le mutazioni sorgente, T0Z1 e RIG1 delimitate.
6. Produrre TALO, collegare il Mach-O ed eseguire il comando pubblico.
7. Ripetere la catena positiva e due casi negativi nella macchina di Fondazione.
8. Rieseguire regressioni SeedBC, terminologia e documentazione.

Il vettore
[`osservazioni-fase-ripiego-finale-calcolato.tale`](../vettori/nucleo-semantico/osservazioni-fase-ripiego-finale-calcolato.tale)
è stato attraversato dal prodotto Seed, dall'oracolo indipendente, dalla
macchina di Fondazione e dal comando pubblico; l'uscita nativa è 42.

| Confine | Dimensione | SHA-256 |
| --- | ---: | --- |
| T0Z1 | 1.000 byte | `642bfac9d3af4717496ec975279158bdb192523513272fd1011db8c419994f67` |
| RIG1 | 1.122 byte | `dbba76798741e5c9bbdf105081e21a8345eda859ad8bc25ee323baf1736120c7` |
| TALO | 1.772 byte | `ade768bb3b2221abcca6724c936a796173cceeaa9b25c243988185c7eecd9ed9` |

I prodotti SeedBC dipendenti misurano 64.102 byte per la parte anteriore
componibile (199 procedure, SHA-256
`85a5d1ad5dda8602539025e00ad5307ca430b2139756359a385f0a962810d607`),
19.607 byte per il trasformatore RIG1 (54 procedure, SHA-256
`560ed3f26400b83cd79eb7a4455ec71feb12f63c0de37a92295a674bb8abfbf9`),
65.331 byte per il validatore RIG1 (126 procedure, SHA-256
`c3f73ada636c9c2497ce8abd795b5924f02ccfe9b327f280c1d84104bef24566`)
e 61.964 byte per la parte posteriore RIG1 (148 procedure, SHA-256
`bb0e8463926513e9d982703b39cd15c243cb62b3796c408141985031fc355841`).
L'involucro con 2.048 byte di sorgente misura 65.534 byte e lascia due byte
sotto `FILE_CAP`. La costruzione T0Z1 del nuovo caso riusa quella di PNT-0467
fino al terzo argomento e aggiunge soltanto il nodo chiamata delimitato.

La verifica attuativa copre quattro sorgenti ostili, due mutazioni T0Z1 e tre
mutazioni RIG1; due sorgenti ostili attraversano inoltre la macchina di
Fondazione e producono TFD1. Le forme PNT-0449…0467 restano byte-identiche.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Invertire carico e ripiego | Controlli sugli indici di procedura e sugli operandi della chiamata ternaria |
| Valutare due volte un calcolo | Una definizione di chiamata per ciascun argomento e riuso del letterale SSA |
| Accettare una forma più ampia di quella proposta | Quattro sorgenti ostili verificano nome, valore, arità e composizione |
| Esaurire `FILE_CAP` | Involucro massimo misurato; ogni incremento successivo dovrà prima recuperare margine strutturale |

## 9. Evoluzione e compatibilità

Il prossimo incremento utile deve recuperare margine nel prodotto componibile
oppure propagare gli esiti strutturati a una seconda grammatica senza ampliare
implicitamente questa classe. Ogni variazione osservabile richiede una proposta
dedicata.

## 10. Profili

La proposta non introduce un profilo pubblico. Estende soltanto la classe
candidata PNT-0411 riconosciuta dal comando unificato.

## 11. Riferimenti

- [PNT-0467](PNT-0467-carico-diagnostico-calcolato-totalizzazione.md)
- [`progetto-tale.md`](../../agentic/progetto-tale.md)
- [`SCALA-AUTOSUFFICIENZA.md`](../../progetto/SCALA-AUTOSUFFICIENZA.md)
- [`STRATEGIA-DI-AUTOCOMPILAZIONE.md`](../../progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md)

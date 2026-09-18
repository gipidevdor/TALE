---
pnt: 0470
titolo: "Ripiego verificato nella totalizzazione distinta"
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
  - 0469
grado: G2
---

# PNT-0470 — Ripiego verificato nella totalizzazione distinta

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0470 |
| Titolo | Ripiego verificato nella totalizzazione distinta |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-15 / 2026-09-15 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0323, PNT-0324, PNT-0351, PNT-0363, PNT-0365, PNT-0366, PNT-0369, PNT-0371, PNT-0372, PNT-0411, PNT-0414, PNT-0416, PNT-0422, PNT-0443, PNT-0445…0469 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta sostituisce il ripiego scalare diretto `sondaTipi(1)` di PNT-0469
con `recupera(controllaTipi(0, sondaTipi(1)), 1)`. Il terzo argomento di
`combina` resta un `Intero`, ma deriva ora da un `RisultatoIntero` prodotto da
un secondo verificatore binario e totalizzato mediante un recupero esplicito.
Non vengono aggiunti tipi, operazioni, ABI, formati o profili pubblici. La
proposta è **Bozza** e non modifica il canone Accettato.

## 3. Motivazione

PNT-0469 rende esplicita la verifica del secondo esito, ma il ripiego terminale
raggiunge ancora la totalizzazione come risultato scalare di una sonda. Una
catena più vicina a `talec` scritto in TALE deve poter mantenere strutturata
anche questa seconda diagnosi fino al punto in cui la politica sceglie fra il
valore verificato e il ripiego locale.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Totalizzatori il cui ripiego scalare deriva da un esito strutturato verificato e da un recupero esplicito |
| Nuova proprietà del compilatore | Una chiamata binaria annidata che restituisce `RisultatoIntero` viene abbassata in un salto su somma, due bracci e unione parametrica prima del consumatore |
| Avvicinamento a `talec` in TALE | Le diagnosi restano tipate attraverso le fasi e vengono totalizzate soltanto al confine di politica che richiede uno scalare |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare `sondaTipi(1)` | Perde il confine di verifica della seconda fase; respinta |
| Passare direttamente `controllaTipi(...)` a `combina` | Cambierebbe la firma pubblica del consumatore; respinta |
| Aggiungere un nuovo costrutto o opcode di recupero | T0Z1 e RIG1 possiedono già le forme necessarie; respinta |
| Comporre verifica e `recupera` esistenti | Mantiene la firma, rende esplicita la politica e riusa i formati; adottata |

## 5. Specifica / soluzione

### 5.1 Forma sorgente candidata

La forma positiva conserva le otto procedure di PNT-0469 e termina con:

```text
restituisce combina(
  coordinaDiagnostica(preparaFase(elemento(sequenza(1, 2), 0, 0))),
  controllaSintassi(0, sondaSintassi(1)),
  recupera(controllaTipi(0, sondaTipi(1)), 1)
).
```

`sondaTipi(1)` produce 1; `controllaTipi(0, 1)` produce `errore(1)` e il
recupero restituisce 1. Il primo argomento resta `successo(42)`, quindi
l'uscita osservabile resta 42. Verificatore, valore atteso, produttore,
letterale di ripiego, arità e ordine diversi sono fuori dalla classe delimitata.

### 5.2 Confini binari e risorse

T0Z1 rappresenta il terzo argomento come nodo `recupera` contenente una
chiamata binaria alla procedura risolta all'indice 3, il letterale zero, la
chiamata annidata alla procedura 1 e il ripiego uno. RIG1 emette le due chiamate,
`salta_somma`, un braccio di successo, un braccio di errore e un blocco di
unione con parametro; soltanto il valore unito alimenta `combina`.

Il documento resta di otto procedure. Il valore virtuale massimo è `%15`, il
limite resta sedici e le celle interne indirizzabili restano 32. Nessun tag,
opcode, tipo o formato viene esteso.

La parte anteriore riusa inoltre gli slot nominali dopo la loro ultima lettura,
evitando estrazioni duplicate. Questa compattazione interna non cambia
grammatica, bytecode, ABI o uscita dei programmi e conserva margine sotto
`FILE_CAP`.

## 6. Proprietà

### 6.1 Proprietà garantite

- le forme PNT-0449…0469 restano byte-identiche;
- T0Z1, RIG1, TALO e Mach-O pre-firma sono deterministici;
- sonda e verificatore sono risolti nominalmente, ordinati e valutati una volta;
- il `RisultatoIntero` attraversa `salta_somma` e converge mediante un parametro
  di blocco prima della chiamata ternaria;
- il ramo di errore usa il ripiego uno e non il carico dell'errore;
- il comando pubblico termina con 42;
- sorgenti e artefatti con verificatore, atteso, sonda, ripiego, indice, arco o
  parametro di unione corrotti vengono rifiutati senza uscita parziale;
- prodotti SeedBC e involucro sorgente massimo restano sotto `FILE_CAP`.

### 6.2 Proprietà non garantite

La proposta non introduce accumulo o testo delle diagnostiche, risultati
parametrici, effetti, memoria, moduli della fase o un profilo pubblico. Non
consolida T0Z1 o RIG1 nel canone.

## 7. Verifica

1. Confrontare il T0Z1 Seed con l'oracolo indipendente e ricodificarlo.
2. Verificare forma, indici e operandi della chiamata binaria dentro `recupera`.
3. Verificare in RIG1 `salta_somma`, i due successori, i due `salta_con`, il
   parametro di unione e il suo unico uso in `combina`.
4. Ricodificare ed eseguire RIG1 ottenendo 42.
5. Rifiutare quattro sorgenti, quattro T0Z1 e quattro RIG1 ostili.
6. Produrre TALO, collegare il Mach-O ed eseguire il comando pubblico.
7. Ripetere la catena positiva e due casi negativi nella macchina di Fondazione.
8. Misurare l'ingresso massimo e rigenerare i quattro prodotti SeedBC dipendenti.

Il vettore
[`osservazioni-fase-ripiego-verificato.tale`](../vettori/nucleo-semantico/osservazioni-fase-ripiego-verificato.tale)
attraversa prodotto Seed, oracolo indipendente, macchina di Fondazione e comando
pubblico; l'uscita nativa è 42.

| Confine | Dimensione | SHA-256 |
| --- | ---: | --- |
| T0Z1 | 1.049 byte | `6834d37be995cc8b6a4b8b4c586bafbc0ec36f07568231a3c032b6236633d73c` |
| RIG1 | 1.218 byte | `c6db03cc97f072291a1cdd640d5134ca8cf67e8c7c4b72de11afc7cdb9be8178` |
| TALO | 1.844 byte | `c2401ebee8d5ab0d767a3ec3b97a8d92320c57b7eb92cc5ca6a33992038324e6` |

I prodotti SeedBC dipendenti misurano 63.905 byte per la parte anteriore
componibile (204 procedure, SHA-256
`919f68486d9f36998318e4445675964cc3df2ff8e82c443efcb44a0ac592ec4a`),
19.607 byte per il trasformatore RIG1 (54 procedure, SHA-256
`560ed3f26400b83cd79eb7a4455ec71feb12f63c0de37a92295a674bb8abfbf9`),
65.359 byte per il validatore RIG1 (126 procedure, SHA-256
`70035e1fc1789bcbbd729193c11c9d50d8ca0aa27171e38b8fdf9d6814f98edc`)
e 62.221 byte per la parte posteriore RIG1 (148 procedure, SHA-256
`374aa762e6d0c861dc9c7828f651708dcb42a68ff31e300df4278d6ab1fbcb83`).
L'involucro con 2.048 byte di sorgente misura 65.337 byte e lascia 199 byte
sotto `FILE_CAP`.

La verifica attuativa copre quattro sorgenti ostili, quattro mutazioni T0Z1 e
quattro mutazioni RIG1; due sorgenti ostili attraversano inoltre la macchina
di Fondazione e producono TFD1. Le forme PNT-0449…0469 restano byte-identiche.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Risolvere sonda o verificatore errati | Indici nominali controllati in T0Z1 e RIG1 |
| Usare il carico dell'errore al posto del ripiego | Operando del braccio negativo e parametro di unione verificati |
| Duplicare la verifica | Una sola catena di chiamate e un solo salto su somma |
| Perdere il valore all'unione | Entrambi i `salta_con` e l'unico parametro del blocco sono controllati |
| Esaurire `FILE_CAP` | Riuso degli slot fuori vita e misura del caso massimo |

## 9. Evoluzione e compatibilità

Il prossimo incremento utile può nominare nel chiamante l'esito verificato
prima del recupero oppure propagare la stessa composizione nelle altre
grammatiche. Ogni variazione osservabile richiede una proposta dedicata.

## 10. Profili

La proposta non introduce un profilo pubblico. Estende soltanto la classe
candidata PNT-0411 riconosciuta dal comando unificato.

## 11. Riferimenti

- [PNT-0469](PNT-0469-esito-secondario-verificato-totalizzazione.md)
- [`progetto-tale.md`](../../agentic/progetto-tale.md)
- [`SCALA-AUTOSUFFICIENZA.md`](../../progetto/SCALA-AUTOSUFFICIENZA.md)
- [`STRATEGIA-DI-AUTOCOMPILAZIONE.md`](../../progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md)

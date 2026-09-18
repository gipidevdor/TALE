---
pnt: 0423
titolo: "Passaggio per valore del vettore compatto nella catena RIG1"
stato: Bozza
tipo: Standard
creata: 2026-09-01
aggiornata: 2026-09-01
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0005
  - 0007
  - 0013
  - 0316
  - 0324
  - 0325
  - 0364
  - 0365
  - 0366
  - 0422
grado: G2
---

# PNT-0423 — Passaggio per valore del vettore compatto nella catena RIG1

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0423 |
| Titolo | Passaggio per valore del vettore compatto nella catena RIG1 |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005, PNT-0007, PNT-0013, PNT-0316, PNT-0324, PNT-0325, PNT-0364…0366, PNT-0422 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato; resta Bozza normativa |

## 2. Abstract

La proposta porta il passaggio per valore PNT-0325 nella stessa catena comune
attuata da PNT-0422. Una procedura riceve un solo
`VettoreCompatto[Intero]`, ne osserva un elemento totalizzato e restituisce un
`Intero`. Il chiamante costruisce il descrittore canonico e lo passa con la
normale istruzione RIG1 `chiama`; il valore attraversa `X0` senza diventare un
indirizzo, senza alias e senza selezione di profilo.

## 3. Motivazione

PNT-0422 conserva finalmente il vettore come un'identità `u64`, ma lo confina
ancora alla procedura che lo costruisce. Il compilatore TALE futuro richiede
invece piccole tabelle immutabili condivise fra analizzatori e classificatori.
Il primo confine utile è una chiamata diretta, prima di introdurre memoria o
risultati aggregati.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Due procedure nelle quali `principale` costruisce un vettore compatto e una procedura unaria ne legge un elemento |
| Nuova proprietà del compilatore | Il tipo del parametro e della chiamata conserva il descrittore da T0Z1 fino al registro `X0` |
| Avvicinamento a `talec` in TALE | Le tabelle finite possono oltrepassare un confine funzionale senza memoria o alias nascosti |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Aggiungere un profilo pubblico T0P1 | Conserva la frammentazione storica che l'ingresso comune sta eliminando; respinta |
| Convertire il vettore in tre parametri interi | Perde identità, cardinalità e compatibilità col descrittore PNT-0324; respinta |
| Passare un indirizzo alla cella locale | Introduce durata e alias impliciti; respinta |
| Riutilizzare `parametro` e `chiama` con tipo `5` | Esprime la copia per valore nella RI esistente e usa l'ABI già Accettata; adottata |

## 5. Specifica / soluzione

### 5.1 Sorgente candidato

Il primo caso comune contiene:

- una procedura con esattamente un parametro `Vettore` e risultato `Intero`;
- un accesso `elemento(parametro, indice, ripiego)` con indice e ripiego
  letterali `u16`;
- `principale` senza parametri, con un solo legame `Vettore` compatto da uno a
  tre membri e una chiamata alla procedura unaria.

Le cardinalità e la canonicalità del descrittore restano quelle di PNT-0324 e
PNT-0422. Firme miste, parametro scalare, risultato vettore e più di un
parametro sono fuori dal candidato.

### 5.2 T0Z1

Il formato non aggiunge etichette. Riusa:

- il tipo `5` `VettoreCompatto[Intero]`;
- l'etichetta `11` per il riferimento al parametro di tipo `5`;
- l'etichetta `12` per l'applicazione con firma parametro `[5]` e risultato
  `Intero`;
- le etichette `18`, `19`, `22` e `23` di PNT-0422 per legame, riferimento
  locale, costante e accesso totalizzato.

La forma T0P1 resta un dettaglio storico incorporato del parser Accettato e
non è un'uscita del comando pubblico.

### 5.3 RIG1

Non vengono aggiunte operazioni. La dichiarazione della procedura usa il tipo
parametro `5`; il corpo usa `parametro` con tipo `5`, quindi
`elemento_vettore_totalizzato` e `restituisci`. `principale` usa
`costante_vettore_compatto`, `chiama` con un argomento di tipo `5` e
`restituisci`.

Il validatore deve confrontare il tipo di ogni argomento con la firma della
destinazione. Sostituire `5` con `1`, cambiare la destinazione o usare un
valore virtuale scalare rende il documento non valido.

### 5.4 ABI e parte posteriore

`chiama` carica il descrittore completo nella parola `X0`; il prologo del
chiamato lo salva nella cella del valore virtuale parametro. Il backend lo
tratta come valore scalare tipato e non come indirizzo. Il risultato `Intero`
torna in `X0` secondo PNT-0318.

## 6. Proprietà

- passaggio per copia di un'unica parola `u64`;
- firma verificata in T0Z1 e RIG1;
- nessun alias, riferimento, allocazione o durata condivisa;
- accesso totalizzato senza indirizzo derivato dall'indice;
- nessun opcode RIG1, profilo o selettore pubblico nuovo;
- compatibilità con i documenti PNT-0422 e con i formati Accettati.

## 7. Verifica

La prova positiva deve attraversare sorgente, T0Z1, RIG1, TALO e Mach-O e
terminare nativamente con stato `42`. Le evidenze devono mostrare una sola
costante vettore nel chiamante, un parametro vettore nel chiamato, una
chiamata diretta e l'accesso totalizzato.

Le prove negative corrompono almeno tipo della firma, tipo del parametro,
tipo dell'argomento, destinazione della chiamata, descrittore e valore
virtuale. Il validatore e il backend Seed devono produrre `TRG1` senza uscita
parziale. Il sorgente con direzione scalare/vettore incompatibile deve
produrre TFD1.

L'attuazione del 2026-09-01 soddisfa il varco con il sorgente
[`accesso-parametro.tale`](../vettori/passaggio-aggregati/accesso-parametro.tale):

- sorgente 202 byte → T0Z1 127 byte → RIG1 135 byte → TALO 411 byte →
  Mach-O pre-firma 20.480 byte;
- esecuzione nativa con stato `42` e descrittore trasferito in `X0`;
- T0Z1 diretta byte-identica alla migrazione interna da T0P1;
- cinque corruzioni RIG1 su firma, parametro, valore virtuale, descrittore e
  destinazione rifiutate dal backend Seed con `TRG1`;
- due corruzioni T0Z1 della firma rifiutate prima della RIG1;
- argomento `Intero` verso parametro `Vettore` rifiutato con
  `TALE-E-TALEC-TIPO-ARGOMENTI-002` in TFD1;
- undici grafi scalari complessivi attraversano lo stesso frontend pubblico,
  senza selettore di profilo.

Evidenze SHA-256 riproducibili:

- sorgente: `890741c61f822436b707fca98bd19d42e5d1747049cc5798266e2c2b546a4735`;
- T0Z1: `9a830656bf05613b335222112938f4653500b73fb534a0f8afb4fdf29be464bd`;
- RIG1: `f2a12c2af1e740a83ff7fae551c19848df48aa0d5556ef93cc0ea575b687a50c`;
- TALO: `5754b0813de04e144b19c373bd27d6bb61b2c4dddd8f198bab0e3561458bb9e7`;
- Mach-O pre-firma: `73ddc936f945c0d4ef7740d190ad3381326268caadb55faa14bdfc0e9963c42a`;
- parte anteriore scalare Seed da 64.658 byte:
  `7036632571203edc08a22dfd35307a113be4a8c05902206d8b2c1bb248dfde1f`.

L'ingresso massimo dichiarato di 485 byte produce un involucro da 65.272
byte, lasciando 264 byte sotto `FILE_CAP`; 486 byte sono rifiutati prima della
materializzazione. Gli artefatti di evidenza sono rigenerati in `build/` dagli
oracoli e non costituiscono canone.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Il tipo `5` venga accettato da una firma scalare | Confronto esatto argomenti/firma nel validatore RIG1 |
| Il descrittore venga interpretato come puntatore | Backend scalarizzato e assenza di carichi indiretti |
| Il percorso storico T0P1 diventi un profilo pubblico | Il solo comando pubblico restituisce RIG1 o diagnostica |
| Il primo incremento venga scambiato per ABI aggregata generale | Un parametro vettore, risultato intero e nessuna firma mista sono limiti espliciti |

## 9. Evoluzione e compatibilità

Il passo successivo nello stesso tema è fondere la memoria posseduta PNT-0326
nella catena comune. L'inoltro del parametro vettore fra due procedure resta
un'estensione successiva della stessa firma e non richiede un profilo
parallelo.

## 10. Profili

Non viene definito alcun profilo.

## 11. Riferimenti

- [PNT-0324](PNT-0324-vettore-immutabile-nominabile.md)
- [PNT-0325](PNT-0325-passaggio-vettore-per-valore.md)
- [PNT-0364](PNT-0364-ri-generale-a-blocchi-v1.md)
- [PNT-0365](PNT-0365-codifica-binaria-tale-zero-semantica.md)
- [PNT-0366](PNT-0366-codifica-binaria-ri-generale.md)
- [PNT-0422](PNT-0422-descrittore-vettore-compatto-catena-rig1.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)

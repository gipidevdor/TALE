---
pnt: 0450
titolo: "Legame locale immutabile negli osservatori"
stato: Bozza
tipo: Standard
creata: 2026-09-10
aggiornata: 2026-09-10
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
  - 0363
  - 0365
  - 0366
  - 0411
  - 0414
  - 0416
  - 0443
  - 0445
  - 0446
  - 0447
  - 0448
  - 0449
grado: G2
---

# PNT-0450 — Legame locale immutabile negli osservatori

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0450 |
| Titolo | Legame locale immutabile negli osservatori |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-10 / 2026-09-10 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0363, PNT-0365, PNT-0366, PNT-0411, PNT-0414, PNT-0416, PNT-0443, PNT-0445…0449 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta consente a ciascuno dei due osservatori nullari PNT-0411 di
anteporre alla restituzione un solo legame locale immutabile `Intero`. Il nome
non è visibile nel proprio inizializzatore, è risolto nell'ambiente locale
comune e deve essere letto almeno una volta dal corpo aritmetico PNT-0449.
T0Z1 riusa i nodi di legame e riferimento già definiti; RIG1 valuta
l'inizializzatore una sola volta e permette al corpo di riusarne il valore
virtuale. Firme, tipi, ABI, formati e profili pubblici non cambiano. La proposta
è **Bozza** e non modifica il canone Accettato.

## 3. Motivazione

PNT-0449 ha sostituito i corpi rigidi degli osservatori con alberi aritmetici,
ma l'ambiente rimaneva vuoto. Un compilatore deve invece nominare e riusare
risultati intermedi senza duplicarne il calcolo. L'incremento applica quindi
la semantica Accettata dei legami immutabili PNT-0319 alla più piccola classe
composta che possiede già analisi, TALE-0 e abbassamento comuni.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Osservatori nullari con un risultato intermedio `Intero` nominato e riusato nel corpo |
| Nuova proprietà del compilatore | La parte anteriore costruisce un ambiente locale reale e RIG1 conserva una singola valutazione condivisa come grafo ad assegnazione singola statica (SSA) |
| Avvicinamento a `talec` in TALE | Conteggi, offset o esiti di analisi possono essere calcolati una volta, nominati e consumati più volte da uno stadio |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Duplicare l'espressione inizializzatrice a ogni riferimento | Perde identità e singola valutazione; respinta |
| Aggiungere un costruttore speciale per il solo vettore di prova | Conserva una grammatica parallela; respinta |
| Consentire subito sedici locali, ombreggiamento e blocchi annidati | Supera il minimo necessario e amplia i casi di dominanza; rinviata |
| Riusare parser, ambiente, nodi T0Z1 e abbassatore RIG1 esistenti | Estensione minima, deterministica e verificabile; adottata |

## 5. Specifica / soluzione

### 5.1 Dominio sorgente candidato

Dopo la testata di ciascun osservatore PNT-0411 sono ammesse le forme:

```tale
funzione osserva() restituisce Intero.
restituisce espressione.
```

oppure:

```tale
funzione osserva() restituisce Intero.
sia nome: Intero = inizializzatore.
restituisce espressione.
```

`inizializzatore` appartiene all'aritmetica pura di letterali PNT-0449 e viene
analizzato con ambiente vuoto. `espressione` appartiene alla stessa aritmetica,
estesa al solo riferimento `nome`, e deve leggerlo almeno una volta. Sono
rifiutati il secondo legame, il tipo diverso da `Intero`, l'autoreferenzialità,
un nome fuori ambito, una sottrazione statica negativa e un legame inutilizzato.

### 5.2 Costruzione T0Z1

La forma con locale usa le codifiche esistenti:

- `[18, 1, 1, 0, inizializzatore, corpo]` per il legame `Intero` di indice 0,
  con i due figli preceduti dalla loro lunghezza `u32`;
- `[19, 1, 2, 0]` per ogni riferimento locale nel corpo.

Il validatore delimita indipendentemente i due figli, convalida
l'inizializzatore in ambiente vuoto e il corpo con un solo locale visibile e
rifiuta indici non canonici o legami annidati. La forma senza locale conserva
gli stessi byte delle istanze precedenti.

### 5.3 Abbassamento RIG1

`AbbassaLegameInteroRIG0` abbassa prima l'inizializzatore, associa il valore
virtuale ottenuto all'indice locale 0 e abbassa poi il corpo. Un riferimento
non emette istruzioni: riusa la destinazione già associata. Il riconoscitore
specializzato accetta perciò un grafo aciclico diretto, non soltanto un albero
postfix: destinazioni dense, operandi già definiti, tipi `Intero`, radice
restituita e assenza di definizioni morte restano obbligatori.

L'istanza positiva produce:

| Confine | Dimensione | SHA-256 |
| --- | ---: | --- |
| T0Z1 | 599 byte | `7971fcc37e83d48c8ae98e3fe31bb9282c841ef5c1f84f67fd7860bc86a3bdb0` |
| RIG1 | 812 byte | `552818408db923bc11acec8c474ff1d61be10f3c6ca3043e94d976a77e6ebdb2` |
| TALO | 1.292 byte | `5394daeeeb6f67a6daa709b6b05c70edfec1ccaa7f790d37bfce8a31050dd86b` |

Il primo inizializzatore valuta `1 più 2` una volta e il corpo legge `base`
due volte, ottenendo 7; il secondo restituisce il locale `scarto`, che vale 2.
Il controllo composto conserva l'uscita nativa 42.

### 5.4 Compatibilità

Restano invariati i prodotti storici da 538/793 byte, nominali da 534/789 e
535/790 byte e aritmetici PNT-0449 da 567/818 byte, con le impronte registrate
nelle rispettive proposte. RIM1, TALI, TALO modulare e TALP non cambiano.

## 6. Proprietà

### 6.1 Proprietà garantite

- l'inizializzatore non può leggere il nome che dichiara;
- il corpo può leggere soltanto il locale corrente e deve leggerlo;
- l'inizializzatore viene valutato una volta anche quando il corpo lo riusa;
- ogni intervallo T0Z1 è delimitato prima della discesa ricorsiva;
- ogni uso RIG1 domina il proprio consumo e ogni definizione è raggiungibile;
- le forme precedenti restano byte-identiche e il risultato nativo resta 42;
- il coordinatore ospite non analizza né costruisce il legame.

### 6.2 Proprietà non garantite

La proposta non introduce più locali, ombreggiamento, assegnazione, parametri
negli osservatori, condizioni, cicli o strutture dati. Non modifica i limiti
generali PNT-0319 e non consolida T0Z1/RIG1 nel canone.

## 7. Verifica

1. Compilare
   [`osservazioni-fase-legami-locali.tale`](../vettori/nucleo-semantico/osservazioni-fase-legami-locali.tale)
   sulla macchina Seed e confrontare T0Z1/RIG1 con il prodotto diretto e con
   l'oracolo ospite indipendente.
2. Convalidare separatamente T0Z1 e RIG1, produrre TALO e Mach-O e attendere
   uscita 42.
3. Verificare che il primo valore virtuale locale sia usato due volte senza
   duplicare le istruzioni dell'inizializzatore.
4. Rifiutare cinque sorgenti: locale inutilizzato, autoreferenziale, secondo
   locale, nome fuori ambito e tipo locale errato.
5. Rifiutare T0Z1 con indice di legame o riferimento non canonico e RIG1 con
   una definizione morta.
6. Rieseguire regressioni PNT-0449, RIM1, T0Z1/RIG1, macchina Seed, comando
   pubblico, documentazione e terminologia.
7. Verificare `FILE_CAP`: la parte anteriore componibile misura 51.515 byte,
   contiene 103 procedure e ha SHA-256
   `725e4ba28098e2adcd3abb17b35c253fa5fc6dabf037f5ebfa763752608ac6a0`;
   il validatore RIG1 misura 61.574 byte, contiene 107 procedure e ha SHA-256
   `f4e2e786c9abd1c3e4ff52e38da403d46cb1d58283557ef8c9037078d84145b5`;
   la parte posteriore RIG1 misura 57.801 byte, contiene 130 procedure e ha
   SHA-256
   `8ff2651ba827b5890f19c8241b8dd6b7b63bb5bfbd42238b0bb76130a8bcdcc3`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Autoreferenzialità o fuga dell'ambito | Inizializzatore letto con ambiente vuoto; corpo con un solo indice visibile |
| Duplicazione della valutazione | Riferimenti abbassati alla stessa destinazione SSA senza nuova istruzione |
| Un DAG malformato supera il controllo storico a pila | Validazione di densità, precedenza degli usi e raggiungibilità di ogni definizione |
| Cambiamento dei prodotti precedenti | Profilo senza locale conserva la costruzione e le impronte esistenti |
| Superamento di `FILE_CAP` | Artefatti rigenerati e dimensioni controllate automaticamente |

## 9. Evoluzione e compatibilità

Il passo successivo utile può portare lo stesso ambiente in una fase con
parametri o in più legami dipendenti soltanto quando una classe concreta del
compilatore ne richiede la dominanza. L'estensione dovrà restare separata dai
formati e dai profili Accettati oppure seguire una nuova proposta normativa.

## 10. Profili

Non viene introdotto né ampliato alcun profilo pubblico. La classe resta
riconosciuta dalla parte anteriore componibile senza discriminanti.

## 11. Sicurezza e determinismo

Sorgente, T0Z1 e RIG1 sono ingressi non fidati. Lunghezze, indici, tipi e
operandi sono convalidati prima dell'accesso; la ricorsione riduce strettamente
gli intervalli. A parità di sorgente, T0Z1, RIG1, TALO e Mach-O pre-firma sono
deterministici.

## 12. Stato attuativo

La candidata è attuata nella parte anteriore Seed componibile, nel validatore
e abbassatore RIG1, nell'oracolo ospite, nei golden e nelle prove differenziali,
di macchina e del comando pubblico. Lo stato **Bozza** rimane invariato:
accettazione e consolidamento richiedono il processo PNT-0000.

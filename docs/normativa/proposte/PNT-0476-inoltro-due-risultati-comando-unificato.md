---
pnt: 0476
titolo: "Inoltro di due risultati nel comando unificato"
stato: Bozza
tipo: Standard
creata: 2026-09-16
aggiornata: 2026-09-16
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
  - 0363
  - 0365
  - 0371
  - 0372
  - 0393
  - 0407
  - 0411
  - 0443
  - 0475
grado: G2
---

# PNT-0476 — Inoltro di due risultati nel comando unificato

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0476 |
| Titolo | Inoltro di due risultati nel comando unificato |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-16 / 2026-09-16 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0363, PNT-0365, PNT-0371, PNT-0372, PNT-0393, PNT-0407, PNT-0411, PNT-0443, PNT-0475 |
| Grado | G2 |
| Stato attuativo | Implementata come candidata; catena diretta, comando pubblico, VM e casi ostili verificati |

## 2. Abstract

La proposta porta la forma PNT-0407, già verificata mediante ingressi Seed
dedicati, nella selezione della parte anteriore e nel successivo abbassatore
RIG1 usati dal comando unificato. Le due somme prodotte da `iniziale` e
`alternativo` raggiungono `gestisce` come argomenti strutturati, distinti e
ordinati. Il coordinatore ospite non interpreta il sorgente: esegue il
riconoscitore Seed come ulteriore candidato e confronta soltanto il formato
dell'uscita. Non vengono introdotti nuovi tipi, opcode, ABI, formati, profili o
limiti pubblici. La proposta è **Bozza** e non modifica il canone Accettato.

## 3. Motivazione

PNT-0475 dimostra il trasporto di tre risultati nella grammatica delle
osservazioni di fase, mentre PNT-0407 conserva ancora un ingresso specializzato
pur esprimendo una proprietà necessaria anche agli stadi del compilatore. Il
passo utile non è aumentare ancora l'arità: è dimostrare che il comando comune
seleziona deterministicamente una seconda grammatica composta e ne attraversa
gli stessi confini T0Z1, RIG1, TALO e nativo.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Due procedure producono risultati e il chiamante li inoltra simultaneamente a una politica ordinata tramite il comando unificato |
| Nuova proprietà del compilatore | Il comando comune seleziona una seconda grammatica Seed senza perdere variante, contenuto, identità o ordine dei due risultati |
| Avvicinamento a `talec` in TALE | Un altro programma composto attraversa il comando reale e riusa il confine comune T0Z1 → RIG1 senza analisi semantica nell'ospite |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Aumentare a quattro i risultati della sola grammatica PNT-0475 | Aumenta cardinalità ma non riuso del compilatore; rinviata |
| Conservare soltanto l'ingresso PNT-0407 dedicato | Non dimostra selezione nel comando reale; respinta |
| Copiare il riconoscitore PNT-0407 nella grammatica di fase | Duplica semantica e altera il sorgente dimostrativo; respinta |
| Rendere entrambi i riconoscitori raggiungibili nello stesso SeedBC | La prova misurata supera `FILE_CAP`; respinta senza ampliare la soglia |
| Provare il riconoscitore Seed esistente come candidato del comando e comporre il suo T0Z1 nel dispatcher RIG1 comune | Conserva i formati, non affida semantica all'ospite e mantiene byte-identico il prodotto componibile; adottata |

## 5. Specifica / soluzione

Il comando pubblico prova la parte anteriore scalare e quella componibile già
esistenti, poi esegue il riconoscitore Seed PNT-0407 attraverso un confine
esterno che restituisce T0Z1 oppure TFD1. In caso di successo consegna il T0Z1
senza ricodifica al dispatcher RIG1 comune; quest'ultimo riconosce il documento
con il validatore strutturale esistente e usa il traduttore PNT-0407. Solo se
anche questo candidato fallisce viene provato il percorso storico. A parità di
rifiuto resta la regola della diagnostica specifica e della posizione sorgente
più avanzata. Il rifiuto sintattico generico del nuovo riconoscitore non
scavalca la diagnostica pubblica preesistente soltanto perché ha consumato più
byte; una sua diagnostica specifica resta invece eleggibile.

Il vettore positivo è
[`inoltro-due-risultati-composti.tale`](../vettori/nucleo-semantico/inoltro-due-risultati-composti.tale).
Il riconoscitore esterno è prodotto su richiesta e non sostituisce alcun
artefatto persistente. La parte anteriore componibile resta byte-identica; il
trasformatore incorporato resta byte-identico e il suo ingresso esterno include
il ramo PNT-0407 entro il limite vigente.

## 6. Proprietà

### 6.1 Proprietà garantite

- i T0Z1/RIG1 PNT-0407 dedicati restano byte-identici;
- le forme componibili PNT-0443…0475 restano accettate e deterministiche;
- variante e contenuto dei due risultati attraversano T0Z1 e RIG1;
- `gestisce` riceve i due valori nell'ordine sorgente;
- il comando pubblico termina con 42;
- la diagnostica sintattica atomica preesistente conserva codice e posizione;
- ingressi con firma, ordine o recupero alterati sono rifiutati;
- ogni prodotto e involucro resta sotto `FILE_CAP` invariato.

### 6.2 Proprietà non garantite

La proposta non generalizza l'analisi sintattica a funzioni arbitrarie, non
introduce arità variabile o collezioni di diagnostiche e non consolida T0Z1 o
RIG1 nel canone.

## 7. Verifica

1. Confrontare T0Z1 e RIG1 del comando unificato con gli oracoli PNT-0407.
2. Verificare identità, ordine, varianti e contenuti delle due somme.
3. Ricodificare ed eseguire RIG1 ottenendo 42.
4. Produrre TALO, collegare il Mach-O ed eseguire il comando pubblico.
5. Rifiutare mutazioni sorgente, T0Z1 e RIG1 mirate.
6. Eseguire regressione delle forme PNT-0443…0475 e degli ingressi dedicati.
7. Misurare prodotto canonico, involucro positivo e ingressi massimi.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-09-16:

| Confine / proprietà | Misura / esito riproducibile |
| --- | --- |
| Sorgente | 457 byte; SHA-256 `12ebb180f64ed66f9cb4b0dbdc73e7168fc248aa4a2bfccac016c05e3fccd04a` |
| Involucro riconoscitore PNT-0476 | 20.138 byte; SHA-256 `e2fbc902eafa140602a41ec076c27bc8256456ae31c0ba3f509a1e061b42032e`; 45.398 byte sotto `FILE_CAP` |
| T0Z1 | 242 byte; SHA-256 `ca1e74533b21008aefe4364a78c73caf9deb25a9f22500d1f8628fcf937668f2`; byte-identica al percorso PNT-0407 |
| Involucro T0Z1 → RIG1 comune | 55.285 byte; SHA-256 `1bb82ca867115849fc6900eef4ee68c65acf5edf6a07d55e728eef8538d5f06d`; 10.251 byte sotto `FILE_CAP` |
| RIG1 | 394 byte; SHA-256 `383532106bc9fd5e6d388e6378d87215e7c78c01c878f22c73d52f40b5d3aaa3`; due parametri somma e cinque blocchi in `gestisce` |
| TALO | 730 byte; SHA-256 `f44d99249b1aab7fa8a5fcb35e3e225f322fdcdd1b4414a411823ae641aecffa` |
| Mach-O pre-firma | 20.480 byte; SHA-256 `71f01dffe6ae15baac5e36faa7971821de49a4143ab6ec63d97f4d3521124dd4` |
| Esecuzione | RIG1 e comando pubblico terminano con 42; le varianti PNT-0407 continuano a produrre 30 e 24 |
| Parte anteriore componibile | 65.121 byte; SHA-256 `93fd367d44bc0f0da2c3aaa3329313f44c9d380b6e0a689bafe4405e7c6ae3ab`; byte-identica a PNT-0475 |
| Trasformatore RIG1 incorporato | 17.306 byte; SHA-256 `d03e2cfc57b236e594f41faff3921d856da3251fe1f2cb751c68940e6e820f94`; byte-identico a PNT-0475 |
| Ingresso sorgente massimo | 2.048 byte → involucro da 19.657 byte; 2.049 byte rifiutati |
| Prove negative | Tre sorgenti, quattro T0Z1 nel dispatcher comune e quattro RIG1 già coperte dal profilo PNT-0407 |

L'esperimento iniziale che rendeva entrambi i riconoscitori raggiungibili nello
stesso SeedBC misurava 68.638 byte sul vettore PNT-0475 e 67.882 byte sul
vettore PNT-0476. È stato scartato: nessuna soglia è stata aumentata e nessuno
di tali artefatti è conservato.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Il riconoscitore chiuso aumenta eccessivamente la raggiungibilità | Prodotto candidato separato e compatto; prodotto componibile precedente byte-identico; `FILE_CAP` invariato |
| Un errore anticipato nasconde la seconda grammatica | Conservazione del rifiuto più avanzato e casi negativi mirati |
| Il dispatcher sceglie un traduttore incompatibile | Validatore T0Z1 specifico prima dell'abbassamento |
| Regressione delle forme di fase | Suite completa e confronto degli artefatti attesi |

## 9. Evoluzione e compatibilità

Il passo successivo può assorbire nel comando anche il ripiego scalare PNT-0408
oppure sostituire i riconoscitori chiusi con un costruttore parametrico e un
unico prodotto Seed, purché una proposta dedicata ne definisca il comportamento
e dimostri il rispetto di `FILE_CAP`.

## 10. Profili

La proposta non introduce un profilo pubblico. Estende la classe candidata
riconosciuta dal comando unificato.

## 11. Riferimenti

- [PNT-0407](PNT-0407-inoltro-due-risultati-composti.md)
- [PNT-0443](PNT-0443-confine-tale-zero-comune-parte-anteriore.md)
- [PNT-0475](PNT-0475-politica-finale-tre-risultati.md)
- [`SCALA-AUTOSUFFICIENZA.md`](../../progetto/SCALA-AUTOSUFFICIENZA.md)
- [`STRATEGIA-DI-AUTOCOMPILAZIONE.md`](../../progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md)

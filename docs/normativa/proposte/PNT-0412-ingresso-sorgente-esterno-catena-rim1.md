---
pnt: 0412
titolo: "Ingresso sorgente esterno per la catena RIM1"
stato: Bozza
tipo: Standard
creata: 2026-08-31
aggiornata: 2026-08-31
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
  - 0350
  - 0351
  - 0352
  - 0353
  - 0354
  - 0355
  - 0356
  - 0357
  - 0358
grado: G2
---

# PNT-0412 — Ingresso sorgente esterno per la catena RIM1

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0412 |
| Titolo | Ingresso sorgente esterno per la catena RIM1 |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-31 / 2026-08-31 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005, PNT-0007, PNT-0013, PNT-0350…0358 |
| Grado | G2 |
| Stato attuativo | Candidato: file sorgente esterno con uno dei dieci profili RIM1 esplicitamente selezionato → parte anteriore Seed → RIM1/TFD1 → parte posteriore Seed → Mach-O/TRD1 |

## 2. Abstract

La proposta rende un file sorgente TALE l'ingresso osservabile della catena
RIM1. Un involucro meccanico materializza i byte, la dimensione e il numero di
profilo scelto esplicitamente, mentre il prodotto Seed esegue analisi,
diagnostica, traduzione e validazione. Il secondo stadio resta quello Accettato
da PNT-0357/0358. La catena compila così sorgenti distinti di tutti i dieci
profili RIM1, invece di eseguire soltanto testi incorporati.

## 3. Motivazione

### 3.1 Problema

Il confine RIM1 è esterno e verificato, ma il primo stadio canonico invoca
`TestoCanoneVisteByteF0`: il sorgente è incorporato nel programma seedbc.
Questa forma dimostra le fasi interne, ma non consente a chi usa la catena di
scegliere un file da compilare. Il divario rende `talec` una collezione di
dimostratori invece di una catena impiegabile.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | File sorgente distinti dei dieci profili coperti da PNT-0318…0323 e PNT-0351…0356 possono attraversare la catena RIM1 |
| Nuova proprietà del compilatore | Il primo stadio riceve ingresso e profilo esterni, produce RIM1 o TFD1 e non dipende da un testo incorporato né dal riconoscimento euristico del profilo |
| Avvicinamento a `talec` in TALE | Parte anteriore e posteriore diventano due prodotti Seed invocabili in sequenza su artefatti scelti dall'utente |

### 3.2 Perché nella catena degli strumenti

La scelta dell'ingresso, il limite meccanico e la discriminazione fra prodotto
e diagnostica sono un contratto osservabile di `talec`; non possono restare una
convenzione privata delle prove. L'analisi del sorgente e la semantica RIM1
restano in TALE-Seed secondo PNT-0005.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare il solo testo incorporato | Non rende utilizzabile il compilatore; respinta |
| Analizzare il sorgente nel coordinatore ospitante | Duplica semantica fuori dal prodotto Seed; respinta |
| Dedurre automaticamente il profilo dal sorgente | Introduce precedenze e ambiguità non normate; respinta |
| Aggiungere lettura file alla VM Seed | Allarga PNT-0007 e il nucleo fidato; rinviata |
| Materializzare byte, dimensione e profilo nell'involucro seedbc | Riusa il meccanismo Accettato per RIM1 e lascia la semantica nel prodotto; scelta adottata |

## 5. Specifica / soluzione

### 5.1 Primo stadio

L'emettitore accetta `--talec-ri-minima-frontend`, facoltativamente
`--source-input PERCORSO` e `--profilo-rim1 NUMERO`. Il coordinatore espone la
stessa scelta con `--profilo NOME`. L'ingresso misura da zero a 2048 byte. In
assenza delle opzioni usa il profilo 9 e il vettore
[`controllo.tale`](../vettori/ri-minima/controllo.tale) per conservare la
generazione riproducibile del golden iniziale.

La selezione è esplicita e deterministica:

| Numero RIM1 | Nome pubblico | Forma TALE-0 |
| ---: | --- | --- |
| 0 | `funzioni` | `T0F1` |
| 1 | `variabili` | `T0V1` |
| 2 | `selezione` | `T0S1` |
| 3 | `controllo` | `T0C1` |
| 4 | `iterazione` | `T0I1` |
| 5 | `dati` | `T0D1` |
| 6 | `sequenza` | `T0Q1` |
| 7 | `sequenza-parametrica` | `T0L1` |
| 8 | `inoltro-sequenza` | `T0N1` |
| 9 | `vista-byte` | `T0W1` |

Il coordinatore non riconosce automaticamente il profilo e usa
`vista-byte` soltanto come valore predefinito compatibile col primo candidato.

L'involucro non riconosce parole, token, tipi o costrutti TALE. Materializza i
byte nell'ordine ricevuto, spinge dimensione e numero di profilo e invoca:

```text
TalecRiMinimaFrontendProfiloEsterno(
  testo: Elenco[Byte], dim: Naturale64, profilo: Naturale64
)
```

La procedura Seed seleziona la parte anteriore corrispondente, produce TALE-0,
traduce in RIM1 e valida la RIM1 prima di restituirla. La procedura storica
`TalecRiMinimaFrontendEsterno` resta un involucro di compatibilità fissato al
profilo 9.

### 5.2 Uscite discriminate

Il primo stadio restituisce esattamente una delle forme seguenti:

- `RIM1` su analisi e traduzione riuscite;
- `TFD1` con codice, offset, riga e colonna per un errore sorgente;
- `TFD1` con codice `TALE-E-TALEC-PROFILO-001`, offset zero, riga 1 e colonna 1
  per un numero di profilo estraneo a `0…9`;
- `TRD1` se la RIM1 prodotta internamente non supera la validazione.

Il secondo stadio riceve soltanto un'uscita `RIM1` e conserva il contratto di
PNT-0357/0358: Mach-O pre-firma su successo oppure `TRD1` su ingresso illecito.
Un coordinatore può presentare le diagnostiche e orchestrare gli stadi, ma non
analizza TALE e non costituisce un'implementazione ospitante del compilatore.

### 5.3 Determinismo e limiti

A parità di sorgente, versione degli strumenti e piattaforma, involucro seedbc,
RIM1 e Mach-O pre-firma devono essere byte-identici. Il limite di 2048 byte è
un vincolo del candidato e non amplia il linguaggio. Ogni prodotto seedbc deve
restare entro `FILE_CAP` 65.536.

## 6. Proprietà

### 6.1 Proprietà garantite

- ingresso sorgente proveniente da un file esterno;
- scelta esplicita di tutti i dieci profili RIM1;
- nessuna analisi TALE nell'involucro ospitante;
- diagnostica TFD1 prodotta dalla parte anteriore Seed;
- RIM1 validata prima di attraversare il confine fra gli stadi;
- riuso senza modifiche della parte posteriore Accettata;
- sorgenti distinti producono RIM1 e Mach-O distinti;
- riproducibilità byte per byte dei confini pre-firma.

### 6.2 Proprietà non garantite

La proposta non rende generale il linguaggio e non deduce automaticamente il
profilo. Non espone ancora tramite RIM1 i profili aggregato, passaggio,
possesso e prestiti `T0A1`/`T0P1`/`T0M1`/`T0R1`/`T0B1`; non aggiunge moduli
multipli, capacità dinamica, streaming, lettura diretta dalla VM o
autocompilazione. Il coordinatore ospitante resta base fidata operativa per
materializzazione, invocazione e firma ad hoc.

## 7. Verifica

La conformità richiede:

1. un file esterno per ciascuno dei dieci profili produce la stessa RIM1 del
   percorso diretto corrispondente;
2. tutti i dieci risultati RIM1 attraversano la parte posteriore, producono un
   Mach-O eseguibile e terminano con stato 42;
3. `controllo.tale` produce i 421 byte RIM1 Accettati;
4. un secondo sorgente valido produce RIM1 e Mach-O diversi e un'uscita nativa distinta;
5. un sorgente illecito e un profilo illecito producono TFD1 con codice e posizione verificati;
6. RIM1 e Mach-O coincidono con il percorso storico sul vettore canonico;
7. il limite sorgente di 2048 byte e `FILE_CAP` sono applicati, incluso il
   confine positivo esatto;
8. i golden seedbc sono rigenerabili byte per byte;
9. le prove PNT-0350…0358 restano verdi.

Collegamenti minimi: questa PNT ↔
`TalecRiMinimaFrontendProfiloEsterno` ↔
`strumenti/seed-emit-strutturato.py` ↔
`strumenti/verifica-ri-minima-tale.py` e
`strumenti/prova-talec-ri-minima-vm.py`.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-08-31 su Apple Silicon:

| Confine | Esito riproducibile |
| --- | --- |
| Sorgente canonico | 309 byte; SHA-256 `eafe5d8b5801a7045f79f373901242d3f7936498d0161b1bd7d4828563fbc24c` |
| Sorgente variante | 309 byte; SHA-256 `fa45e66f584fbaac05ed75b8227ca011055202d0097a5e543715b8f2c8a9919a` |
| Parte anteriore Seed parametrica | 55.638 byte; SHA-256 `b05c2521d7f05690d2c202ef88639b27850303f6b12f471d859c22d53c68d0a5`; sotto `FILE_CAP` |
| Confine dell'ingresso | 2.048 byte accettati → seedbc da 62.594 byte; 2.049 byte rifiutati prima dell'emissione |
| Dieci profili esterni | sorgenti da 92 a 309 byte → RIM1 da 129 a 421 byte, ciascuna identica al percorso diretto del proprio profilo |
| RIM1 canonica / variante | 421 / 421 byte; SHA-256 `e36f5d5c19aca764d6edcce5649d46484effcf0dee793d626fac731c76339ab8` / `15ebc0cf975902a2fed30ffe93d9878b786147421540d09d56a888e2e5d093e9` |
| Mach-O pre-firma | 20.480 / 20.480 byte; SHA-256 `ae3be10531e115c266d0a721981d55f713044386dc529665c8fd85f7f232d78f` / `e77f52bb32b193134fcb47ce658c7844b44feab30d0af085e005c4d78f0ea01b` |
| Esecuzione nativa | sorgente canonico 42; variante 43 |
| Esecuzione multiprofilo | dieci sorgenti esterni → dieci Mach-O da 20.480 byte → stato 42 |
| Diagnostica | sorgente illecito o incompatibile col profilo → TFD1; il caso sintattico produce 52 byte e `TALE-E-TALEC-SINTASSI-FUNZIONE-001`; profilo 10 → `TALE-E-TALEC-PROFILO-001`; posizione iniziale a byte 0, riga 1, colonna 1 |

Comandi riproducibili:

```text
make verifica-ri-minima-tale
make prova-talec-ri-minima-vm
python3 strumenti/seed-emit-strutturato.py --talec-ri-minima-frontend --source-input docs/normativa/vettori/ri-minima/controllo.tale --profilo-rim1 9
python3 strumenti/seed-emit-strutturato.py --talec-ri-minima-frontend --source-input docs/normativa/vettori/funzioni/somma-42.tale --profilo-rim1 0
```

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Il coordinatore diventa il vero compilatore | Il coordinatore trasporta byte e presenta diagnostiche; analisi, RI e generazione restano Seed |
| Profilo implicito o ambiguo | La scelta è obbligatoriamente rappresentata da un numero `0…9`; il valore predefinito è documentato e non deriva dal contenuto |
| Sorgente incompatibile col profilo scelto | La parte anteriore selezionata produce TFD1; il coordinatore non tenta percorsi alternativi |
| Una diagnostica viene inoltrata come RIM1 | La magia discrimina le uscite e il secondo stadio valida comunque l'ingresso |
| Il nuovo candidato viene confuso col canone | PNT e prodotto restano marcati Bozza fino alla decisione formale |
| Il limite 2048 viene interpretato come semantica | È dichiarato vincolo meccanico del candidato |

## 9. Evoluzione e compatibilità

PNT-0318…0358 e i relativi artefatti restano invariati. La selezione esplicita
di questa Bozza resta riproducibile come ingresso di sviluppo, ma PNT-0414
propone di rimuoverla dal comando `talec` e di scegliere la forma in Seed. Una futura lettura diretta dei file dalla
VM, un limite diverso, un involucro comune per più strumenti o l'estensione a
forme non rappresentate da RIM1 richiedono una proposta successiva o una
revisione formale di questa Bozza prima dell'accettazione.

PNT-0413 è la proposta successiva per i profili aggregato, passaggio, possesso
e prestiti: li aggiunge con numeri `10…14` e prodotti Seed separati, senza
modificare questo contratto `0…9` né i relativi artefatti.
PNT-0414 è la proposta successiva per l'ingresso pubblico unificato e non
aggiunge numeri RIM1.

## 10. Profili

Profilo candidato della catena Apple Silicon/AArch64/Mach-O per le dieci forme
RIM1 numerate `0…9` da PNT-0350…0356. Ciascuna forma è selezionabile da ingresso
esterno col nome pubblico della tabella §5.1. La proposta non appartiene al
canone finché PNT-0412 resta Bozza.

## 11. Domande aperte

1. Contratto di invocazione per forme non rappresentate da RIM1 e per i moduli.
2. Riduzione futura dell'involucro tramite ingresso controllato della VM.
3. Stabilizzazione della presentazione testuale delle diagnostiche.

## 12. Riferimenti

PNT-0001 §§40, 50.5; PNT-0005; PNT-0007; PNT-0013; PNT-0350…0358;
[`policy-evidenze.md`](../../agentic/policy-evidenze.md).

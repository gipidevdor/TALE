---
pnt: 0415
titolo: "Prima composizione semantica nell'ingresso del compilatore"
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
  - 0365
  - 0366
  - 0411
  - 0414
grado: G2
---

# PNT-0415 — Prima composizione semantica nell'ingresso del compilatore

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0415 |
| Titolo | Prima composizione semantica nell'ingresso del compilatore |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-31 / 2026-08-31 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005, PNT-0007, PNT-0013, PNT-0365, PNT-0366, PNT-0411, PNT-0414 |
| Grado | G2 |
| Stato attuativo | Candidato attuato: un sorgente semanticamente composto attraversa il comando pubblico, produce RIG1 e arriva al Mach-O nativo |

## 2. Abstract

La proposta porta nel comando unico `talec` la prima classe di programmi che
combina nello stesso modulo funzioni, chiamate, parametri, legami immutabili,
calcoli scalari e risultati composti. La parte anteriore Seed produce
direttamente la RI generale binaria `RIG1`; non introduce un altro profilo, una
nuova firma intermedia o un nuovo numero RIM1.

Il percorso RIM1 di PNT-0414 resta disponibile per le forme storiche. La nuova
classe dimostra però una composizione semantica reale: capacità prima mostrate
in verticali separate condividono una sola rappresentazione generale e una
sola invocazione pubblica.

## 3. Motivazione

### 3.1 Problema

PNT-0414 unifica l'invocazione, ma lascia ogni sorgente entro una delle forme
storiche incompatibili. Nasconde la scelta del profilo senza fondere ancora le
capacità. Un compilatore che prende forma deve poter rappresentare nello stesso
modulo più proprietà semantiche e conservarle fino alla generazione nativa.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Moduli con sei funzioni, chiamate nulle e binarie, parametri scalari e composti, legami locali, somme, confronti, risultati `successo`/`errore` e recupero annidato |
| Nuova proprietà del compilatore | Il comando pubblico produce e consuma RIG1 per un programma composto, senza discriminante di profilo |
| Avvicinamento a `talec` in TALE | Osservazioni di fase, verifiche e raccolta degli esiti possono essere espresse come procedure ordinarie dello stesso programma |

### 3.2 Perché RIG1

RIG1 possiede già valori virtuali, firme, blocchi, chiamate, parametri scalari
e composti, unioni e ritorni. Riutilizzarla evita sia un sedicesimo profilo
RIM1 sia una nuova codifica. T0Z1 resta il confine semantico tipato interno alla
parte anteriore; il file osservabile conservato da `--conserva-ri` è RIG1.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Aggiungere un profilo RIM1 per la combinazione | Moltiplica i discriminanti senza creare una RI componibile; respinta |
| Tradurre la combinazione in una delle RIM1 esistenti | Perde firme, valori composti e chiamate osservabili; respinta |
| Abbassare direttamente a codice macchina | Nasconde tipi e controllo e impedisce la validazione indipendente; respinta |
| Riutilizzare T0Z1 e RIG1 | Conserva le proprietà già candidate e converge su un solo confine generale; adottata |

## 5. Specifica / soluzione

### 5.1 Classe componibile iniziale

L'ingresso candidato deve accettare la classe PNT-0411 rappresentata dal
vettore
`osservazioni-fase-calcolate-risultati-inoltrati.tale`. La classe comprende:

- due osservatori nullari `() → Intero` con calcoli scalari;
- due verifiche `(Intero, Intero) → RisultatoIntero` con alternativa;
- un consumatore `(RisultatoIntero, RisultatoIntero, Intero) → Intero`;
- una funzione `principale` con due legami composti e chiamate annidate.

La sintassi e la semantica restano quelle delle PNT richieste. Questa proposta
non amplia i valori letterali, le firme, le operazioni T0Z1 o i codici RIG1.

### 5.2 Parte anteriore componibile

Il prodotto Seed espone:

```text
TalecRIG1ParteAnterioreComponibileEsterna(
  testo: Elenco[Byte], dim: Naturale64
)
```

Il risultato è una RIG1 valida da 793 byte oppure una diagnostica TFD1. Il
percorso costruisce T0Z1 in memoria e la abbassa con
`TalecRIG1OsservazioniFaseCalcolateRisultatiInoltratiDaT0Z`; T0Z1 non viene
materializzata dall'orchestratore.

Il prodotto riproducibile è
`src/seed/talec-parte-anteriore-componibile.seedbc.bin`. Il limite del sorgente
resta 2.048 byte e ogni programma seedbc resta entro 65.536 byte.

### 5.3 Integrazione nel comando unico

L'interfaccia pubblica resta:

```text
talec sorgente.tale -o programma
```

Il coordinatore invoca prima la parte anteriore componibile. Una RIG1 valida
attraversa gli stadi Seed `RIG1 → TALO` e `TALO → Mach-O`. In assenza di
RIG1 viene invocata la parte anteriore storica PNT-0414; una RIM1 valida usa la
parte posteriore RIM1 esistente. Se entrambe rifiutano il sorgente, viene
presentata la TFD1 che ha raggiunto l'offset maggiore; a parità prevale la
parte componibile.

Il coordinatore riconosce esclusivamente le firme binarie `RIG1`, `RIM1`,
`TFD1`, `TRD1`, `TRG1`, `TALO` e Mach-O. Non analizza parole, tipi o costrutti
del sorgente e non passa numeri di profilo.

La separazione in due prodotti anteriori è imposta dal limite `FILE_CAP`: un
unico seedbc contenente entrambi i grafi raggiungibili misura 76.896 byte. La
separazione non crea due comandi o due profili e resta un vincolo attuativo da
rimuovere quando la parte anteriore condivisa sarà più compatta.

## 6. Proprietà

### 6.1 Proprietà garantite

- il primo programma semanticamente composto attraversa lo stesso `talec`
  usato dai sorgenti storici;
- tutte le sue capacità sono conservate in una sola RIG1;
- nessun numero o nome di profilo appare nell'interfaccia;
- la RIG1 viene validata prima della generazione TALO;
- TALO viene validato prima del collegamento Mach-O;
- `--conserva-ri` conserva byte per byte la RIG1 effettivamente consumata;
- stesso sorgente significa stessa RIG1 e stesso Mach-O pre-firma.

### 6.2 Proprietà non garantite

La parte anteriore componibile iniziale riconosce ancora la classe strutturale
PNT-0411 e non un analizzatore sintattico generale per ogni ordine di dichiarazioni. Non integra
ancora cicli, memoria posseduta, prestiti o moduli separati nella stessa RIG1.
Non elimina l'orchestrazione Python e non cambia lo stato di alcuna PNT Bozza.

## 7. Verifica

La conformità richiede:

1. il vettore composto produce RIG1 da 793 byte nella macchina Seed;
2. la RIG1 coincide byte per byte con l'oracolo PNT-0411;
3. parte posteriore e collegatore Seed producono un Mach-O da 20.480 byte;
4. l'eseguibile nativo termina con 42;
5. `--conserva-ri` materializza la RIG1 effettivamente consumata;
6. un sorgente storico continua a produrre RIM1 e uscita 42;
7. un ingresso illecito produce TFD1 e nessuna uscita parziale;
8. entrambi i prodotti anteriori rispettano il limite di 2.048 byte e
   `FILE_CAP`;
9. gli artefatti RIM1 Accettati restano byte-identici.

Collegamenti minimi: questa PNT ↔
`TalecRIG1ParteAnterioreComponibileEsterna` ↔
`emit_talec_parte_anteriore_componibile` ↔ `strumenti/talec.py` ↔
`strumenti/prova-talec-ri-minima-vm.py`.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-08-31 su Apple Silicon:

| Confine | Esito riproducibile |
| --- | --- |
| Parte anteriore componibile | 38.568 byte dopo l'estensione PNT-0416; SHA-256 `f2b7d6a1b5ef7c129807110376219bb711eedd3ea1308487f333512d25b9568f` |
| Sorgente | 866 byte; sei funzioni e due risultati composti locali |
| RIG1 | 793 byte; SHA-256 `a97f1b141346f6ff15cb64572ef713f682c7c42a85feb9b1aa815a85ed63adcb` |
| TALO | 1.255 byte; prodotto dalla parte posteriore RIG1 Seed |
| Mach-O pre-firma | 20.480 byte; SHA-256 `12d8ab3fbfabb807d5becaa00bd487946d5b8ccea7f57f142c7c7744af2179c0` |
| Esecuzione | uscita nativa 42 |
| Compatibilità | sorgente storico di controllo → RIM1 da 421 byte → uscita 42 |

Comandi riproducibili:

```text
make verifica-talec-seedbc
make prova-talec-ri-minima-vm
make compila SORGENTE=docs/normativa/vettori/nucleo-semantico/osservazioni-fase-calcolate-risultati-inoltrati.tale USCITA=build/talec-composto
```

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Scambiare una classe chiusa per un analizzatore sintattico generale | Limite esplicito in §6.2; le estensioni devono ampliare la grammatica condivisa, non aggiungere selettori |
| Interpretare i due seedbc anteriori come due profili | Nessuna scelta pubblica e nessun discriminante nuovo; entrambi appartengono allo stesso comando |
| Semantica nascosta nell'orchestratore | Il coordinatore riconosce solo firme di formato e confronta offset diagnostici |
| Regressione del canone RIM1 | I prodotti Accettati restano separati e byte-identici |

## 9. Evoluzione e compatibilità

PNT-0416 generalizza l'analizzatore T0Z1 condiviso per i grafi scalari e porta
nella stessa RIG1 il primo controllo con unione tipata. Gli incrementi seguenti
devono portare nella stessa RIG1 legami, iterazione e strutture dati ad
una grammatica comune. L'estensione deve ampliare la grammatica e le operazioni generali già
esistenti; non deve creare PNT per un nuovo profilo numerico.

PNT-0417 realizza a valle la parte relativa ai legami scalari immutabili;
iterazione e strutture dati restano successive.

## 10. Profili

Non viene definito alcun profilo. RIG1 è la rappresentazione generale
candidata già specificata dalle PNT richieste; questa proposta la rende
raggiungibile dal comando pubblico per una prima classe composta.

## 11. Domande aperte

1. Compattazione sufficiente a riunire le parti anteriori scalare,
   componibile e storica sotto `FILE_CAP`.
2. Migrazione dei legami locali e dell'iterazione nella grammatica T0Z1
   parametrica introdotta da PNT-0416.
3. Integrazione progressiva di dati, memoria e moduli nella stessa RIG1.

## 12. Riferimenti

PNT-0001 §§40, 50.5; PNT-0005; PNT-0007; PNT-0013; PNT-0365; PNT-0366;
PNT-0411; PNT-0414;
[`policy-evidenze.md`](../../agentic/policy-evidenze.md).

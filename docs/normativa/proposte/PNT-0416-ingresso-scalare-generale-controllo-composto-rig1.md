---
pnt: 0416
titolo: "Ingresso scalare generale e controllo composto su RIG1"
stato: Bozza
tipo: Standard
creata: 2026-08-31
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
  - 0317
  - 0360
  - 0363
  - 0364
  - 0365
  - 0366
  - 0390
  - 0405
  - 0415
grado: G2
---

# PNT-0416 — Ingresso scalare generale e controllo composto su RIG1

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0416 |
| Titolo | Ingresso scalare generale e controllo composto su RIG1 |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-31 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005, PNT-0007, PNT-0013, PNT-0317, PNT-0360, PNT-0363…0366, PNT-0390, PNT-0405, PNT-0415 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e provato: famiglia scalare generale e controllo con risultato composto nello stesso comando pubblico |

## 2. Abstract

La proposta sostituisce, per il sottoinsieme funzionale scalare, la scelta fra
forme storiche con una parte anteriore comune `sorgente → T0Z1 → RIG1` e
porta nello stesso ingresso anche il controllo che unisce un
`RisultatoIntero`. Il comando resta `talec sorgente.tale -o programma`, non
riceve discriminanti e non introduce profili o formati binari.

## 3. Motivazione

### 3.1 Problema

PNT-0415 dimostra una composizione completa ma la limita a una sola forma
strutturale. Intanto il prodotto Seed possiede già un analizzatore parametrico
per grafi di funzioni intere, chiamate annidate e selezioni espressive:
lasciarlo dietro le vecchie verticali RIM1 mantiene una separazione artificiale
fra capacità che T0Z1 e RIG1 sanno già rappresentare insieme.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Grafi di funzioni intere con nomi sorgente, parametri, chiamate annidate, aritmetica e selezioni espressive; più unione tipata di un risultato composto |
| Nuova proprietà del compilatore | Un solo prodotto Seed costruisce T0Z1 senza numero di forma e la abbassa nella RIG1 effettivamente consumata |
| Avvicinamento a `talec` in TALE | Analisi sintattica, controllo dei nomi, T0Z1 e abbassamento diventano stadi ordinari collegati per firma, non per profilo |

### 3.2 Perché nella catena degli strumenti

La scelta della rappresentazione intermedia e il confine fra parte anteriore e
abbassatore determinano il comportamento osservabile del compilatore. Non
possono essere affidati a una convenzione dello strumento di coordinamento.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Aggiungere discriminanti RIM1 | Prosegue la moltiplicazione delle verticali; respinta |
| Riconoscere i nomi dei vettori nello strumento ospite | Sposta semantica fuori da TALE; respinta |
| Incorporare analisi e abbassamento con emissione non compatta | Il riferimento misura 65.886 byte e supera `FILE_CAP`; respinta |
| Separare T0Z1 e RIG1 in due prodotti Seed | Espone un confine non necessario allo strumento ospite; respinta dopo la misura compatta |
| Tenere T0Z1 interno alla parte anteriore scalare | Conserva il confine semantico, resta sotto `FILE_CAP` e restituisce direttamente RIG1; adottata |

## 5. Specifica / soluzione

### 5.1 Parte anteriore scalare

Il prodotto Seed espone:

```text
TalecRIG1ParteAnterioreScalareEsterna(
  testo: Elenco[Byte], dim: Naturale64
)
```

Il risultato è RIG1 oppure TFD1. L'analisi riusa la grammatica funzionale
parametrica e deve conservare i nomi effettivamente dichiarati, verificarne
usi e arità, costruire T0Z1 e abbassarla senza ricevere un numero di profilo.

Il T0Z1 prodotto viene passato internamente a `TalecRIG1DaT0Z` nello stesso
seedbc. Lo strumento di coordinamento non riceve T0Z1 e riconosce soltanto RIG1
o TFD1. L'opzione `--conserva-ri` espone la RIG1 finale.

### 5.2 Precedenza delle parti anteriori

Il comando prova nell'ordine:

1. la grammatica funzionale scalare generale;
2. la parte anteriore componibile per valori composti;
3. la parte anteriore RIM1 storica per capacità non ancora migrate.

La prima RIG1 valida determina il percorso. Se tutti gli
stadi rifiutano il sorgente, viene mostrata la TFD1 con offset maggiore; a
parità prevale lo stadio più generale nell'ordine sopra indicato.

### 5.3 Controllo con valore composto

La parte anteriore componibile deve accettare, oltre a PNT-0411, la forma di
PNT-0405: un'espressione condizionale produce un `RisultatoIntero`, i due rami
convergono in un parametro di unione e `recupera` ne totalizza l'esito. Il
risultato resta una RIG1 ordinaria; non è ammesso un discriminante aggiuntivo.

### 5.4 Limiti di prodotto

Il comando pubblico conserva il limite di 2.048 byte. La parte anteriore
scalare viene tentata fino a 744 byte, massimo che mantiene il suo seedbc entro
65.536 byte; oltre tale soglia il coordinatore passa alle altre parti anteriori
senza interpretare il sorgente. T0Z1 rimane un confine interno alla parte
anteriore scalare e non modifica le codifiche definite dalle PNT richieste.

PNT-0417 estende successivamente lo stesso prodotto con i legami locali e ne
aggiorna il limite operativo a 1.106 byte; il valore 744 resta l'evidenza di
questo punto di avanzamento, non la misura del prodotto corrente.

## 6. Proprietà

### 6.1 Proprietà garantite

- più programmi scalari con grafi differenti raggiungono RIG1 senza profilo;
- chiamate annidate e selezioni sono conservate in T0Z1 e RIG1;
- il controllo con `RisultatoIntero` raggiunge la stessa RIG1 generale;
- T0Z1 resta interno e la RIG1 viene prodotta da un unico programma Seed deterministico;
- la semantica non viene interpretata dallo strumento ospite;
- i percorsi RIM1 Accettati rimangono disponibili e invariati.

### 6.2 Proprietà non garantite

La proposta non rende ancora generale l'analisi di legami locali, cicli,
memoria posseduta, prestiti o moduli. La forma PNT-0405 resta una classe
strutturale specializzata. T0Z1 e RIG1 restano candidati finché le PNT che li
definiscono non sono Accettate.

PNT-0417 copre a valle i legami scalari immutabili; mutabilità e cicli restano
fuori dal contratto.

## 7. Verifica

La conformità richiede:

1. almeno tre grafi scalari differenti attraversano T0Z1, producono RIG1 e terminano con
   le uscite native attese;
2. il vettore PNT-0390 attraversa il percorso generale e termina con 42;
3. il vettore PNT-0405 produce RIG1 da 325 byte e termina con 42;
4. una variante PNT-0405 esercita il ramo opposto e termina con 30;
5. ingressi con nome non risolto, arità errata e unione illecita producono
   TFD1 senza uscita parziale;
6. `--conserva-ri` coincide byte per byte con la RIG1 Seed;
7. stesso sorgente produce gli stessi T0Z1, RIG1, TALO e Mach-O pre-firma;
8. i prodotti RIM1 Accettati restano byte-identici;
9. 744 byte sono accettati dalla parte scalare, 745 vengono instradati altrove
   e tutti gli stadi rispettano il limite pubblico e `FILE_CAP`.

Collegamenti minimi: questa PNT ↔
`TalecRIG1ParteAnterioreScalareEsterna` ↔ `TalecRIG1DaT0Z` ↔
`TalecRIG1ParteAnterioreComponibileEsterna` ↔ `strumenti/talec.py` ↔
`strumenti/prova-talec-ri-minima-vm.py`.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-09-01 su Apple Silicon:

| Confine | Esito riproducibile |
| --- | --- |
| Parte anteriore scalare | 64.492 byte; SHA-256 `9c99d69aba37918da7b1770f4a87b3f7836f721431ceab4ee1bcf0eb331d3eb3` |
| Parte anteriore componibile | 38.568 byte; SHA-256 `f2b7d6a1b5ef7c129807110376219bb711eedd3ea1308487f333512d25b9568f` |
| Grafo binario | sorgente 140 byte → RIG1 121 byte, SHA-256 `dcb3111806356e02a5054aade06fc4e0bbeae132b04f3661c5b8fa958400f6cc` → uscita nativa 42 |
| Grafo annidato | sorgente 232 byte → RIG1 199 byte, SHA-256 `ea033ae7bc23b13c43ad9541ad4c7b49e3a4d49397ff0447dc6f89e56b59b5a8` → uscita nativa 42 |
| Ventaglio condizionale | sorgente 483 byte → RIG1 438 byte, SHA-256 `c7ba262181af595871d70966af78b6824e9615d9db2caec54470dbcc6974b841` → uscita nativa 42 |
| Controllo con unione | sorgente 263 byte → RIG1 325 byte, SHA-256 `3d50a64c8c3f0fc7c5a22b2ad7c9a1fbeef801373165334cdf019c648273469d` → uscite native 42/30 |
| Mach-O pre-firma | 20.480 byte; SHA-256 del ventaglio `df68784b141d2ebc1c9b5d180975fe9074e293f6fca58e5f89bf231dec68c4dd`; SHA-256 dell'unione `65ce3a410e259cb57abe84f4585f217aa4a3ba5b19b1f7077b91415f8b978204` |
| Limite scalare | 744 byte producono un seedbc da 65.536 byte; 745 byte sono rifiutati dal prodotto scalare e instradati dal comando verso gli altri prodotti |

Comandi riproducibili:

```text
make verifica-talec-seedbc
make prova-talec-ri-minima-vm
make verifica-compilatore
```

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Scambiare il sottoinsieme scalare per tutta TALE | Limiti espliciti in §6.2 e prove negative per capacità non migrate |
| Rendere T0Z1 un formato pubblico accidentale | T0Z1 non esce dal seedbc della parte anteriore scalare |
| Nascondere la scelta di una verticale nello strumento ospite | Nessun numero in ingresso; precedenza basata solo sul successo dei prodotti Seed |
| Regressione RIM1 | Percorso storico conservato come ripiego e confronto byte per byte |
| Superamento `FILE_CAP` | Emissione compatta, dimensioni misurate e controllate nella rigenerazione |

## 9. Evoluzione e compatibilità

PNT-0417 migra i legami scalari. Gli incrementi successivi devono migrare cicli,
dati e memoria verso
lo stesso confine T0Z1/RIG1. Ogni migrazione deve ampliare l'analizzatore o le
operazioni generali, non aggiungere discriminanti RIM1 né riconoscitori basati
sui nomi dei vettori.

## 10. Profili

Non viene definito alcun profilo. Il percorso scalare generale sostituisce la
selezione di forme per i sorgenti che riconosce; RIM1 resta soltanto il confine
compatibile per capacità non ancora migrate.

## 11. Domande aperte

1. Compattazione necessaria per fondere le parti anteriori scalare, composta e
   storica nello stesso seedbc.
2. Migrazione della prima iterazione nella grammatica comune dopo i legami di
   PNT-0417.
3. Unificazione della forma PNT-0405 con l'analisi generale dei risultati.

## 12. Riferimenti

PNT-0001 §§40, 50.5; PNT-0005; PNT-0007; PNT-0013; PNT-0317; PNT-0360;
PNT-0363…0366; PNT-0390; PNT-0405; PNT-0415.

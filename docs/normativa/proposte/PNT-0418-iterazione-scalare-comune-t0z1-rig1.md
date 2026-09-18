---
pnt: 0418
titolo: "Iterazione scalare comune in T0Z1 e RIG1"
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
  - 0319
  - 0322
  - 0364
  - 0365
  - 0366
  - 0417
grado: G2
---

# PNT-0418 — Iterazione scalare comune in T0Z1 e RIG1

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0418 |
| Titolo | Iterazione scalare comune in T0Z1 e RIG1 |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005, PNT-0007, PNT-0013, PNT-0316, PNT-0319, PNT-0322, PNT-0364…0366, PNT-0417 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato; resta Bozza normativa |

## 2. Abstract

La proposta porta la riduzione finita Accettata da PNT-0322 nella grammatica
scalare comune e nello stesso percorso `sorgente → T0Z1 interno → RIG1` di
PNT-0416/0417. Non introduce profili, selettori o formati paralleli: T0I1
resta una rappresentazione storica interna al parser riusato e converge in un
nodo T0Z1; la RIG1 rende osservabili intestazione, corpo, uscita e arco di
rientro.

## 3. Motivazione

I legami rendono nominabili i risultati intermedi, ma un compilatore deve
anche visitare ingressi la cui lunghezza non è fissata nel sorgente. La
verticale PNT-0322 possiede già la semantica, ma termina direttamente in
AArch64 e non si compone con T0Z1 e RIG1.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Funzioni scalari con riduzione crescente e finita `[inizio, limite)`; indice e accumulatore sono disponibili nel corpo |
| Nuova proprietà del compilatore | La RIG1 conserva un ciclo reale, con confronto, blocchi e tre valori trasportati sull'arco all'indietro |
| Avvicinamento a `talec` in TALE | Le fasi possono attraversare sequenze e accumulare classificazioni, offset o conteggi senza quantità incorporate |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Aggiungere un profilo pubblico d'iterazione | Ricrea la verticale che il percorso comune deve assorbire; respinta |
| Riconoscere il solo vettore PNT-0322 | Non rende esprimibile una classe di programmi; respinta |
| Ricomputare il limite a ogni passo | Contraddice PNT-0322, che lo acquisisce una volta; respinta |
| Nascondere indice e accumulatore nel backend | Perde il ciclo nel confine RI e impedisce la verifica; respinta |
| Trasportare esplicitamente stato e controllo in RIG1 | Deterministico, verificabile e componibile; adottata |

## 5. Specifica / soluzione

### 5.1 Sintassi e semantica

La grammatica comune ammette il costrutto PNT-0322:

```text
itera indice da inizio fino limite con accumulatore: Intero = iniziale.
  prosegue corpo.
fine.
```

Inizio, limite e iniziale sono valutati una volta e in quest'ordine. Il corpo
è eseguito per l'intervallo crescente semiaperto; se `inizio >= limite`, il
risultato è l'iniziale. Indice e accumulatore sono legami immutabili per ogni
passo. Restano applicabili diagnostiche, ambiti e limite di sedici legami di
PNT-0319/0322.

### 5.2 Nodo T0Z1

Il tag T0Z1 `20` descrive una riduzione Intero e contiene tipo `1`, indici
locali `u8` di indice e accumulatore, poi quattro figli dimensionati `u32le`:
inizio, limite, iniziale e corpo. I riferimenti del corpo sono nodi locali
T0Z1 `19`. Il T0I1 storico non è un confine del comando pubblico.

### 5.3 Grafo RIG1

Ogni riduzione produce quattro blocchi:

1. `ingresso` valuta i tre ingressi e usa `salta_con`;
2. `intestazione` riceve indice, limite e accumulatore, confronta
   `indice < limite` e dirama trasportando i tre valori;
3. `corpo` riceve i valori, valuta `prosegue`, incrementa l'indice e usa
   `salta_con` verso `intestazione`;
4. `uscita` riceve i valori e restituisce l'accumulatore.

PNT-0366 viene estesa nel candidato con:

| Codice | Istruzione | Carico successivo |
| ---: | --- | --- |
| 17 | `confronta_minore_senza_segno` | destinazione `u16`, tipo Logico `u8`, due Interi `u16` |
| 18 | `salta_se_con` | condizione `u16`, blocchi vero/falso `u16`, arità comune `u8`, argomenti `u16` |

`salta_se_con` consegna gli stessi argomenti, tipati secondo le firme dei due
blocchi, al solo ramo selezionato. Le firme di blocco ammettono fino a tre
parametri Intero consecutivi. Il backend AArch64 usa confronto senza segno e
copie esplicite nei valori virtuali di destinazione prima del ramo.

### 5.4 Ingresso e compatibilità

Il comando resta `talec sorgente.tale -o programma`. La parte scalare usa il
parser Accettato più capace come componente interna e produce soltanto RIG1 o
TFD1. I prodotti storici PNT-0322, RIM1 `0…9` e le estensioni candidate
`10…14` non cambiano byte.

## 6. Proprietà

- l'arco all'indietro è presente nella RIG1 e nel codice macchina;
- limite, indice e accumulatore sono valori espliciti, non stato nascosto;
- l'intervallo vuoto non valuta il corpo;
- firme degli archi, indici locali e tipi sono validati prima del backend;
- T0Z1, RIG1 e Mach-O pre-firma sono deterministici;
- non viene definito alcun profilo.

Il primo incremento resta scalare, non annidato e soggetto al limite RIG1 di
sedici valori virtuali per funzione. Cicli generali, passo variabile,
interruzione anticipata, mutazione e iterazione su memoria non sono proposti.

## 7. Verifica

La conformità richiede:

1. il dimostratore `21 + somma(0…6) = 42` attraversa T0Z1 e RIG1;
2. la RIG1 contiene quattro blocchi, tre parametri di rientro, codice `17`,
   codice `18` e un `salta_con` all'indietro;
3. validatore, backend Seed, TALO e collegatore accettano l'artefatto;
4. il Mach-O termina nativamente con 42;
5. un intervallo vuoto restituisce l'accumulatore iniziale senza valutare il
   corpo;
6. dimensioni, indici locali, arità e destinazioni di blocco corrotti sono
   rifiutati;
7. due compilazioni producono RIG1 e Mach-O pre-firma byte-identici;
8. i quattro grafi scalari PNT-0416/0417 e le quindici classi RIM1 non
   regrediscono.

Evidenze riproducibili dell'attuazione:

| Confine | Esito |
| --- | --- |
| Sorgente | 117 byte; SHA-256 `a17d352996889f8e32e726e46b8cfe281e176f4d7a55250b189038fd69591e3c` |
| Sorgente normalizzato interno | 118 byte; SHA-256 `db72a133ba738b243381927646d14f795490a5fa3dc37b02475e0906e6719959` |
| T0I1 storico interno al parser | 163 byte; SHA-256 `ee84c26db645cd62b3be16f021655ab33cbc0f010c631f1b20fde34a554ea1e9` |
| T0Z1 interno | 87 byte; SHA-256 `752239350fc436163b42f3594a91165f8e0c475593a406f9c2d68c65b6135b62` |
| RIG1 | 230 byte; SHA-256 `fe8f43b0fd01c9d9ae9314ddfd09895d0e6e6fedb547aa18230f14ab3a4bd678` |
| TALO | 444 byte; SHA-256 `c5fe991edbfe3a237e46c930238032918722f6c912107b5021bcc5df98dbf32d` |
| Mach-O pre-firma | 20.480 byte; SHA-256 `963721c3645d12501825b8858b400d6506c4c6c4c4ff6cf34a6642f4af462e24`; uscita nativa 42 |
| Parte anteriore scalare | 63.998 byte; SHA-256 `9391b4d3bd5228d3dfdee0372f1d88847a907011bec31d36af8d5ec7c70de2c1` |
| Parte posteriore RIG1 | 48.801 byte; SHA-256 `c8de982007e0ac709a65ddf0a7d9533f79d7cecd453ff4ce1b3265ecc4d9055b` |
| Limite scalare | 499 byte → seedbc 65.533 byte; 500 byte → rifiuto prima dell'esecuzione |

`make prova-talec-ri-minima-vm` verifica inoltre il risultato 21 per
l'intervallo vuoto, il round-trip RIG1 e quattro corruzioni indipendenti di
dimensione, indice di parametro, arità e destinazione, tutte rifiutate con
`TRG1` dal backend Seed.

Collegamenti minimi: questa PNT ↔ `grafo-scalare-con-iterazione.tale` ↔
`EspressioneCentraleZ0` ↔ `TalecRIG1DaT0Z` ↔
`TalecRIG1ParteAnterioreScalareEsterna` ↔
`strumenti/prova-talec-ri-minima-vm.py`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Perdita della finitezza | Solo incremento implicito di uno e confronto senza segno con limite acquisito una volta |
| Copie di rientro non parallele | Destinazioni SSA distinte e validazione delle firme prima dell'emissione |
| Accettazione di grafi ciclici arbitrari | Il frontend genera soltanto la sagoma a quattro blocchi; il costrutto resta la riduzione PNT-0322 |
| Regressione dei prodotti storici | Nessuna modifica alle firme o agli artefatti storici; regressione byte per byte |
| Nuova verticale mascherata | Un solo ingresso scalare, una sola T0Z1 e una sola RIG1, senza opzioni di profilo |

## 9. Evoluzione e compatibilità

L'incremento successivo deve usare questo ciclo per visitare una struttura dati
nel medesimo percorso. Non deve creare una seconda RI per dati o memoria.

## 10. Profili

Non viene definito alcun profilo.

## 11. Domande aperte

1. Composizione di riduzioni annidate oltre il limite corrente di valori.
2. Generalizzazione della firma dei blocchi a valori composti.

## 12. Riferimenti

- [PNT-0319](PNT-0319-legami-locali-immutabili.md)
- [PNT-0322](PNT-0322-iterazione-limitata-riduzione.md)
- [PNT-0365](PNT-0365-codifica-binaria-tale-zero-semantica.md)
- [PNT-0366](PNT-0366-codifica-binaria-ri-generale.md)
- [PNT-0417](PNT-0417-legami-scalari-grammatica-comune-rig1.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)

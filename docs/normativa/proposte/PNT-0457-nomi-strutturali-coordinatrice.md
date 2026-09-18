---
pnt: 0457
titolo: "Nomi strutturali della coordinatrice"
stato: Bozza
tipo: Standard
creata: 2026-09-11
aggiornata: 2026-09-11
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
  - 0449
  - 0450
  - 0451
  - 0452
  - 0453
  - 0454
  - 0455
  - 0456
grado: G2
---

# PNT-0457 — Nomi strutturali della coordinatrice

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0457 |
| Titolo | Nomi strutturali della coordinatrice |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-11 / 2026-09-11 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0363, PNT-0365, PNT-0366, PNT-0411, PNT-0414, PNT-0416, PNT-0443, PNT-0445…0456 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta rende nominali la coordinatrice unaria PNT-0456, il suo parametro
e i tre legami locali. `principale` conserva il ruolo riservato e deve chiamare
la coordinatrice dichiarata. La risoluzione sorgente controlla unicità e
ambiti; T0Z1 conserva nome della procedura e del parametro, mentre i nomi dei
legami sono risolti negli indici locali `0/1/2`. RIG1 conserva il nome della
coordinatrice e gli stessi valori SSA del profilo precedente. La proposta è
**Bozza**: non modifica codifiche, ABI, effetti, profili pubblici o limiti di
risorse e non cambia il canone Accettato.

## 3. Motivazione

PNT-0456 dimostra il passaggio di una misura attraverso parametro, locali e
chiamata interprocedurale, ma lega la forma sorgente ai nomi `coordina`, `base`,
`misura`, `primo` e `secondo`. Eliminare questi confronti testuali è il passo
minimo per rendere la coordinatrice riusabile come struttura del compilatore,
senza generalizzare la sequenza dei locali né introdurre nuovi contenitori.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Coordinatrici PNT-0456 con identificatori effettivi per procedura, parametro, misura e risultati |
| Nuova proprietà del compilatore | Dichiarazione e riferimenti strutturali sono risolti per ambito invece che riconosciuti per spelling |
| Avvicinamento a `talec` in TALE | Le routine di fase possono adottare nomi di dominio senza cambiare il grafo tipato o il contratto di ingresso |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare i cinque nomi fissi | Mantiene un riconoscitore di esempio invece di una parte anteriore nominale; respinta |
| Rendere nominale anche `principale` | Cambierebbe il ruolo d'ingresso del programma; respinta |
| Conservare i nomi locali in RIG1 | Gli indici e i valori SSA rappresentano già i legami; aggiungere metadati cambierebbe formato; respinta |
| Risolvere i nomi e riusare T0Z1/RIG1 vigenti | Mantiene osservabili solo i nomi già previsti dalle codifiche; adottata |

## 5. Specifica / soluzione

### 5.1 Forma sorgente candidata

La coda delle cinque funzioni PNT-0411 ha la forma:

```text
funzione C(P: Intero) restituisce Intero.
sia M: Intero = P più P.
sia A: RisultatoIntero = verificaA(P, osservaA(M)).
sia B: RisultatoIntero = verificaB(M, osservaB(M)).
restituisce combina(A, B, ripiego).
funzione principale() restituisce Intero.
restituisce C(a).
```

`C`, `P`, `M`, `A` e `B` sono identificatori non vuoti. `C` è distinta dalle
cinque procedure precedenti e da `principale`; `P`, `M`, `A` e `B` sono distinti
nel loro ambito. Ogni uso deve risolvere la dichiarazione corrispondente. Restano
invariati ordine, tipi, operatori, firme, valori attesi e domini di `a` e
`ripiego` definiti da PNT-0456.

### 5.2 T0Z1 e RIG1

Il sesto record T0Z1 conserva `C` e `P` con lunghezze derivate. I legami `M`,
`A` e `B` diventano rispettivamente i locali `0`, `1` e `2`; i riferimenti
successivi usano tali indici. Il settimo record resta `principale` e chiama la
procedura di indice 5. Il validatore ricostruisce il documento a partire dai
nomi serializzati e rifiuta nomi vuoti o collisioni fra procedure.

Il sesto record RIG1 conserva `C`; parametro e locali restano i valori SSA
PNT-0456. La lunghezza della coda è `164 + |C|` byte. Il validatore deriva
dimensione e nome dal record, ricostruisce coordinatrice e involucro e confronta
l'intera coda byte per byte. Il nome del parametro e quelli locali non vengono
aggiunti a RIG1.

### 5.3 Vettore, prodotti e impronte

Il vettore usa `coordinaFasi`, `ingressoFase`, `dimensione`, `esitoSintassi` ed
`esitoTipi`; il risultato resta 42.

| Confine | Dimensione | SHA-256 |
| --- | ---: | --- |
| T0Z1 | 769 byte | `a7b57e8575b47edb41958ff313205b0ec4fc6f9b870e9574d3d9e0be8950af2b` |
| RIG1 | 892 byte | `8fb08007a5cff76cad93cefc2937c2cbe3cb4bc7a6eb567a39c5472f7c6bca58` |
| TALO | 1.441 byte | `7bcea935fd1ec887a7414212edfdc799163383154b90b18ae9c1594531c05253` |

I prodotti SeedBC correnti misurano 54.351 byte per la parte anteriore
componibile (170 procedure, SHA-256
`454bfe0654ef00f0b1f9b27bc9cb509246711811711c4001f579d91e1bb7bc7e`),
59.125 byte per il validatore RIG1 (114 procedure, SHA-256
`558fe53c2fbbae2672451a68060b48076d9f5f36692fd0d14ac06506c7d07cad`)
e 55.625 byte per il backend RIG1 (136 procedure, SHA-256
`e0da6245e5ac6b0a900ca4cf6ba747d6385c76a45f285e0563730e3e74106eee`).
Il trasformatore RIG1 esterno composto con il vettore misura 45.338 byte, con
SHA-256
`09cb196fa7474b7f0b942fb095e37584f94b2fee46113d7ec3a5f17a03075836`.
Le compattazioni strutturali già previste dall'emettitore e l'ingresso in parole
da otto byte portano l'involucro componibile da 2.048 byte a 56.563 byte,
lasciando 8.973 byte sotto `FILE_CAP`.

### 5.4 Compatibilità

Il vettore PNT-0456 resta byte-identico: T0Z1 757 byte, RIG1 888 byte e TALO
1.437 byte con le impronte pubblicate nella proposta precedente. RIM1, TALI,
TALO modulare, TALP, ABI e profili pubblici restano invariati.

## 6. Proprietà

### 6.1 Proprietà garantite

- dichiarazione e chiamata della coordinatrice risolvono lo stesso nome;
- parametro e tre legami sono distinti e ogni riferimento rispetta l'ambito;
- `principale` resta l'unico ingresso nullario riservato;
- T0Z1 conserva i nomi previsti dal formato e risolve i locali in indici densi;
- RIG1 conserva `C` senza duplicare metadati locali;
- validatori e percorso pubblico rifiutano collisioni, nomi vuoti e riferimenti
  incoerenti;
- il vettore PNT-0456 e tutti i prodotti Accettati restano invariati.

### 6.2 Proprietà non garantite

La proposta non ammette sequenze locali arbitrarie, più parametri, assegnazione,
condizioni, cicli, strutture dati o più coordinatrici. Non rende nominale il
ruolo `principale` e non consolida T0Z1 o RIG1 nel canone.

## 7. Verifica

1. Compilare
   [`osservazioni-fase-coordinatrice-nominale.tale`](../vettori/nucleo-semantico/osservazioni-fase-coordinatrice-nominale.tale)
   sulla macchina Seed e confrontare T0Z1, RIG1 e TALO con il §5.3.
2. Confrontare T0Z1 con l'oracolo ospite e ricodificarlo con il decodificatore
   indipendente; ricodificare analogamente RIG1.
3. Ispezionare nomi e lunghezze del sesto record e la chiamata della settima
   procedura.
4. Rifiutare collisioni procedurali e locali, nomi serializzati vuoti e
   riferimenti sorgente incoerenti.
5. Eseguire il comando pubblico fino al Mach-O, confrontare la RIG1 conservata
   e attendere uscita 42.
6. Rieseguire PNT-0449…0456, SeedBC, documentazione, terminologia e caso sorgente
   massimo da 2.048 byte.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Collisione fra coordinatrice e procedura precedente | Tabella nominale condivisa e doppio controllo nei validatori |
| Cattura fra parametro e locale | Controllo incrementale dell'ambiente prima della costruzione T0Z1 |
| Divergenza fra nome dichiarato e chiamato | Risoluzione esatta della chiamata di `principale` |
| Record a dimensione variabile accettato parzialmente | Ricostruzione e confronto byte per byte di T0Z1 e RIG1 |
| Crescita oltre `FILE_CAP` | Compattazione strutturale verificata; margine minimo 8.973 byte sull'ingresso massimo |

## 9. Evoluzione e compatibilità

Il passo successivo utile può rendere parametrica la sequenza dei locali della
coordinatrice entro il limite vigente di componenti, senza introdurre un nuovo
contenitore. Trattandosi di una nuova classe osservabile, richiederà una
proposta dedicata.

## 10. Profili

Non viene introdotto né ampliato alcun profilo pubblico. La forma nominale è
riconosciuta dalla parte anteriore componibile e attraversa gli stessi confini
T0Z1 e RIG1 di PNT-0456.

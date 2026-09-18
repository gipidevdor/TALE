---
pnt: 0459
titolo: "Ingresso strutturato della coordinatrice"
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
  - 0324
  - 0351
  - 0363
  - 0365
  - 0366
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
grado: G2
---

# PNT-0459 — Ingresso strutturato della coordinatrice

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0459 |
| Titolo | Ingresso strutturato della coordinatrice |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-11 / 2026-09-11 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0324, PNT-0351, PNT-0363, PNT-0365, PNT-0366, PNT-0411, PNT-0414, PNT-0416, PNT-0422, PNT-0443, PNT-0445…0458 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta permette all'involucro nullario PNT-0458 di ricavare l'argomento
della coordinatrice da un vettore compatto incorporato mediante accesso
totalizzato, anziché da un solo letterale. La forma candidata
`elemento(sequenza(1, 2), 0, 0)` attraversa T0Z1 come composizione dei nodi già
definiti e RIG1 come vettore, indice, accesso, chiamata e rientro. Nessun nuovo
tag, opcode, profilo, formato o vincolo ABI viene introdotto. La proposta è
**Bozza** e non modifica il canone Accettato.

## 3. Motivazione

PNT-0458 rende facoltativa la misura interna, ma `principale` alimenta ancora la
coordinatrice con un letterale incorporato. Una fase del compilatore deve invece
poter derivare il proprio ingresso da dati strutturati, conservando
totalizzazione, determinismo e validazione prima dell'uso. Il passo minimo
riutilizza il vettore compatto PNT-0351/PNT-0422 e l'accesso PNT-0324 senza
generalizzare la firma della coordinatrice.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Coordinatrici unarie alimentate dall'estrazione totalizzata di un ingresso strutturato compatto |
| Nuova proprietà del compilatore | La parte anteriore compone un descrittore T0Z1, indice e ripiego, poi li abbassa in operazioni RIG1 validate |
| Avvicinamento a `talec` in TALE | La coordinatrice consuma un valore derivato da dati strutturati, non soltanto un letterale incorporato |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare il letterale in `principale` | Non prova alcuna composizione con dati di fase; respinta |
| Aggiungere un parametro vettore alla coordinatrice | Cambia firma e ABI prima che serva; rinviata |
| Introdurre un nuovo nodo T0Z1 o opcode RIG1 | Duplica capacità già disponibili; respinta |
| Comporre vettore compatto e accesso totalizzato vigenti | Minimo incremento semantico, deterministico e verificabile; adottata |

## 5. Specifica / soluzione

### 5.1 Forma sorgente candidata

La coda PNT-0458 ammette, oltre al letterale vigente, la forma delimitata:

```text
funzione principale() restituisce Intero.
restituisce C(elemento(sequenza(a, b), indice, ripiego)).
```

In questa proposta `sequenza` contiene da uno a tre letterali `Byte`; `indice`
e `ripiego` sono letterali `Intero` nell'intervallo `0…32767`. La chiamata
rimane unaria e `principale` rimane nullaria. La forma non ammette nomi, calcoli
o strutture dinamiche all'interno dell'accesso.

### 5.2 T0Z1

L'argomento della chiamata contiene un nodo di accesso totalizzato `Intero`
lungo 32 byte. I suoi figli canonici sono:

1. descrittore di vettore compatto `VettoreInteri` da dieci byte;
2. letterale `Intero` indice da quattro byte;
3. letterale `Intero` ripiego da quattro byte.

Il validatore controlla lunghezze, tipi, cardinalità `1…3`, membri inutilizzati
nulli e ricostruisce l'intero documento prima dell'accettazione. La forma
letterale PNT-0458 resta distinta e byte-identica.

### 5.3 RIG1 e risorse

Il blocco `principale` contiene cinque istruzioni e quattro definizioni:

1. materializzazione del vettore compatto;
2. letterale indice;
3. accesso totalizzato con ripiego incorporato;
4. chiamata unaria alla coordinatrice;
5. rientro del risultato.

Il validatore ricostruisce la coda e il backend applica il conteggio di risorse
per procedura. La coordinatrice PNT-0458 resta il massimo della famiglia con
quindici componenti; il nuovo involucro non somma le proprie definizioni a
quelle della procedura chiamata e non richiede spill.

### 5.4 Vettore, prodotti e impronte

Il vettore usa
`coordinaDiretta(elemento(sequenza(1, 2), 0, 0))`. L'accesso restituisce 1, la
prima verifica produce errore, la seconda successo e `combina` restituisce 42.

| Confine | Dimensione | SHA-256 |
| --- | ---: | --- |
| T0Z1 | 768 byte | `e586aba8b6c292b1ca9cd3b4dbe2599656ab81d1c70dc68d6dfb52aa309bfcbf` |
| RIG1 | 909 byte | `89c5267817ab72bfe484cf1a4943f3f2ef1dde030d28986c662658feb5f09a78` |
| TALO | 1.484 byte | `f186a4f3c83b10b46cbd2fc1aaaf2970f86559e8a0d6a8beae4818d8a5b7ab01` |

I prodotti SeedBC correnti misurano 55.292 byte per la parte anteriore
componibile (173 procedure, SHA-256
`29972402830b242d4e31dcdc1cbafef7a2c880e00fa832241b09171a584e3401`),
59.970 byte per il validatore RIG1 (117 procedure, SHA-256
`c8a4c17d3eadcccc08c0ff4fcc0157c2649a4d3d135652f587894fd73c7da5f8`)
e 56.470 byte per il backend RIG1 (139 procedure, SHA-256
`4f1f79761f95b1860297f0eb3d34c49d4d108082c657b7ba749e045a0154c9c1`).
Il trasformatore RIG1 esterno composto con il vettore misura 47.216 byte, con
SHA-256
`122e8cea29ed7204bab9dfbc378a13e655fdb6a19951f97be8494cc6336314ca`.
L'involucro componibile con 2.048 byte di sorgente misura 57.504 byte e lascia
8.032 byte sotto `FILE_CAP`.

### 5.5 Compatibilità

Il vettore PNT-0458 resta byte-identico: T0Z1 740 byte, RIG1 887 byte e TALO
1.428 byte con le impronte pubblicate. Resta byte-identica anche la forma
misurata PNT-0457. RIM1, TALI, TALO modulare, TALP, ABI, profili pubblici e
limite di sedici componenti rimangono invariati.

## 6. Proprietà

### 6.1 Proprietà garantite

- l'ingresso compatto è validato prima di essere interpretato o abbassato;
- accesso fuori limite e ripiego hanno semantica totalizzata già vigente;
- T0Z1 e RIG1 sono ricostruiti integralmente prima dell'accettazione;
- l'argomento della coordinatrice è calcolato una sola volta in SSA;
- le risorse sono conteggiate separatamente per ogni procedura;
- la forma letterale PNT-0458 e i prodotti precedenti restano byte-identici;
- nessun tag, opcode, formato, ABI o profilo viene aggiunto.

### 6.2 Proprietà non garantite

La proposta non ammette sequenze dinamiche, più di tre elementi, elementi
calcolati, indici o ripieghi non letterali, proprietà, prestiti, memoria
posseduta o un parametro vettore della coordinatrice. Non rende reali le fasi
dimostrative e non consolida T0Z1 o RIG1 nel canone.

## 7. Verifica

1. Compilare
   [`osservazioni-fase-coordinatrice-ingresso-strutturato.tale`](../vettori/nucleo-semantico/osservazioni-fase-coordinatrice-ingresso-strutturato.tale)
   sulla macchina Seed e confrontare T0Z1, RIG1 e TALO con il §5.4.
2. Confrontare T0Z1 con l'oracolo ospite e ricodificare T0Z1/RIG1 byte per byte.
3. Ispezionare il nodo T0Z1 da 32 byte e le cinque istruzioni RIG1 di
   `principale`.
4. Corrompere descrittore, indice, ripiego, opcode, destinazioni e arco di
   chiamata; verificare il rifiuto.
5. Rifiutare sequenza vuota, sequenza da quattro elementi, elemento oltre Byte
   e ripiego oltre 32767 con diagnostica TFD1.
6. Eseguire il comando pubblico fino al Mach-O, confrontare la RIG1 conservata
   e attendere uscita 42.
7. Rieseguire PNT-0449…0458, SeedBC, documentazione, terminologia e sorgente
   massima da 2.048 byte.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Descrittore non canonico interpretato come dato | Cardinalità e membri inutilizzati validati prima dell'abbassamento |
| Accesso oltre limite | Operazione totalizzata con ripiego esplicito |
| Confusione fra risorse del chiamante e chiamato | Conteggio indipendente per procedura e prove sul limite |
| Regressione della forma letterale | Impronte PNT-0458 verificate byte per byte |
| Crescita oltre `FILE_CAP` | Prova sul limite sorgente con margine di 8.032 byte |

## 9. Evoluzione e compatibilità

Il passo successivo utile sostituisce il vettore compatto incorporato con un
valore prodotto da una fase effettiva o con un parametro strutturato, mantenendo
lo stesso accesso totalizzato. Tale estensione osservabile richiederà una
proposta dedicata.

## 10. Profili

Non viene introdotto né ampliato alcun profilo pubblico. La nuova forma è
selezionata dalla sintassi delimitata e attraversa i confini T0Z1 e RIG1 già
esistenti.

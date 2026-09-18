---
pnt: 0462
titolo: "Procedura produttrice di fase distinta"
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
  - 0459
  - 0460
  - 0461
grado: G2
---

# PNT-0462 — Procedura produttrice di fase distinta

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0462 |
| Titolo | Procedura produttrice di fase distinta |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-11 / 2026-09-11 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0324, PNT-0351, PNT-0363, PNT-0365, PNT-0366, PNT-0411, PNT-0414, PNT-0416, PNT-0422, PNT-0443, PNT-0445…0461 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta separa il produttore dell'ingresso della coordinatrice dai due
osservatori del dimostratore. Una terza funzione unaria `Intero → Intero`,
dichiarata dopo il consumatore e prima della coordinatrice, viene risolta per
nome, verificata con la stessa grammatica aritmetica pura e conservata come
procedura distinta nei confini T0Z1 e RIG1. La chiamata annidata usa il suo
indice dichiarativo senza nuovi tag, opcode o modifiche di ABI. La proposta è
**Bozza** e non modifica il canone Accettato.

## 3. Motivazione

PNT-0461 sceglie nominalmente la fase, ma limita il ruolo produttore agli
osservatori già usati dalla coordinatrice. Un compilatore composto deve poter
distinguere uno stadio di trasformazione dalle osservazioni che ne verificano
il risultato.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Coordinatrici alimentate da una funzione di fase unaria distinta dagli osservatori |
| Nuova proprietà del compilatore | Il ruolo produttore è raccolto, risolto e conservato come procedura e indice separati |
| Avvicinamento a `talec` in TALE | Le trasformazioni fra stadi possono avere identità e corpo propri, senza essere mascherate da osservatori |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Continuare a riusare un osservatore | Mantiene accoppiati trasformazione e verifica; superata |
| Introdurre una parola riservata `fase` | Cambia la sintassi generale senza necessità; respinta |
| Aggiungere opcode dedicati | La chiamata unaria vigente rappresenta già il comportamento; respinta |
| Aggiungere una funzione unaria ordinaria con ruolo strutturale chiuso | Estensione minima, nominale e verificabile; adottata |

## 5. Specifica / soluzione

### 5.1 Forma sorgente candidata

Fra il consumatore e la coordinatrice può comparire una funzione unaria pura:

```text
funzione F(x: Intero) restituisce Intero.
restituisce E(x).
```

`E` usa la grammatica aritmetica e gli eventuali legami immutabili già
ammessi per gli osservatori. La coda principale deve essere:

```text
restituisce C(F(elemento(sequenza(a, b), indice, ripiego))).
```

La presenza della dichiarazione separata obbliga a usare quella funzione come
fase: gli osservatori non sono alternative concorrenti nello stesso vettore.
Nome duplicato, arità nulla o maggiore di uno, tipo diverso da `Intero`, corpo
non puro, fase inutilizzata o funzione estranea sono rifiutati.

### 5.2 T0Z1 e RIG1

Il documento contiene otto procedure nell'ordine: due osservatori, due
verificatori, consumatore, fase, coordinatrice e `principale`. La fase occupa
l'indice `5`, la coordinatrice l'indice `6`; la chiamata annidata T0Z1 conserva
`5` e l'arco RIG1 usa lo stesso destinatario. La fase è validata come
procedura aritmetica unaria e ricostruita canonicamente in entrambi i confini.

### 5.3 Vettore e compatibilità

Il vettore
[`osservazioni-fase-produttrice-distinta.tale`](../vettori/nucleo-semantico/osservazioni-fase-produttrice-distinta.tale)
estrae `1`, lo trasforma in `7` mediante `preparaFase` e raggiunge l'uscita
nativa 42. Produce T0Z1 da 837 byte (SHA-256
`d9c56750a5c8e62118a36f1944adb903e993e6d51d65618eac3bdc401dc89e22`),
RIG1 da 982 byte (SHA-256
`c2813b07e6cf4b41c6125119708753840411a2f34cc799056eef85b0fd1e6772`)
e TALO da 1.608 byte (SHA-256
`fed7c1cbf75c5d8c58e689ec5a582fd5768122293db3a5ba01d2066c5f2e4d6c`).

I prodotti SeedBC correnti misurano 57.304 byte per la parte anteriore
componibile (176 procedure, SHA-256
`f3d572fd05195bce1ce61f2f159dc77827e8abfd3600f260f766b2cd1eb2e634`),
60.859 byte per il validatore RIG1 (117 procedure, SHA-256
`fbf0d72bed8cbd7921a67aea4314a03a63a7756cf0e9b2ddbc4bfc04fef5ecb2`)
e 57.359 byte per la parte posteriore RIG1 (139 procedure, SHA-256
`e99abc21e34e3493040fd9e1b4946d2e6c35b48d7e3dd68d9cd2d6a3b52da609`).
L'involucro componibile con 2.048 byte di sorgente misura 59.516 byte e
conserva 6.020 byte di margine sotto `FILE_CAP`.

Le forme PNT-0456…0461 a sette procedure restano invariate. Non cambiano
formati T0Z1/RIG1, TALO, RIM1, TALI, TALP, ABI o profili pubblici.

## 6. Proprietà

### 6.1 Proprietà garantite

- la fase è una procedura dichiarata distinta dagli osservatori;
- firma, corpo, nome e posizione dichiarativa della fase sono verificati;
- l'indice `5` coincide nella chiamata T0Z1 e nell'arco RIG1;
- accesso, fase e coordinatrice sono valutati una volta e in ordine;
- validatori T0Z1 e RIG1 ricostruiscono il documento canonico;
- i vettori precedenti restano byte-identici.

### 6.2 Proprietà non garantite

La proposta non introduce più fasi, riordinamento di fase, dati strutturati in
uscita, effetti, diagnostiche specifiche di fase o compilazione separata della
procedura. Non consolida T0Z1 o RIG1 nel canone.

## 7. Verifica

1. Compilare il vettore sulla macchina Seed e confrontarlo con l'oracolo.
2. Verificare otto procedure e gli indici `5` e `6` in T0Z1/RIG1.
3. Ricodificare T0Z1 e RIG1 byte per byte.
4. Rifiutare nome duplicato, firma illecita, fase inutilizzata e produttore
   estraneo.
5. Corrompere record, indice e destinazioni della fase nei due confini.
6. Eseguire il comando pubblico fino al Mach-O e attendere uscita 42.
7. Rieseguire PNT-0449…0461, SeedBC, documentazione, terminologia e limite
   sorgente da 2.048 byte.

La verifica attuativa eseguita copre inoltre cinque sorgenti ostili e otto
corruzioni T0Z1/RIG1 specifiche della fase distinta, la ricodifica semantica
indipendente, la macchina di Fondazione, il percorso pubblico e l'uscita
nativa 42.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Scambio fra fase e coordinatrice dopo l'inserimento | Ordine chiuso, firme distinte e ricostruzione esatta |
| Slittamento errato degli indici | Asserzioni esplicite su procedura `5` e coordinatrice `6` |
| Accettazione di una fase morta | Forma principale obbligatoria e controllo degli usi SSA |
| Regressione dei documenti a sette procedure | Impronte PNT-0460/PNT-0461 ricontrollate |
| Crescita oltre `FILE_CAP` | Prova del massimo sorgente con margine misurato |

## 9. Evoluzione e compatibilità

Il passo successivo utile permette alla fase distinta di produrre una forma
strutturata oppure introduce una seconda fase soltanto quando ciò aumenta una
classe esprimibile del compilatore. Ogni estensione osservabile richiede una
proposta dedicata.

## 10. Profili

Non viene introdotto né ampliato alcun profilo pubblico. La forma resta una
candidata selezionata dalla sintassi delimitata.

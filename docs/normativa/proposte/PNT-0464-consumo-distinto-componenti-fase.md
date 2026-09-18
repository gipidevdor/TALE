---
pnt: 0464
titolo: "Consumo distinto delle componenti di fase"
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
  - 0323
  - 0324
  - 0351
  - 0363
  - 0365
  - 0366
  - 0369
  - 0371
  - 0372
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
  - 0462
  - 0463
grado: G2
---

# PNT-0464 — Consumo distinto delle componenti di fase

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0464 |
| Titolo | Consumo distinto delle componenti di fase |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-11 / 2026-09-11 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0323, PNT-0324, PNT-0351, PNT-0363, PNT-0365, PNT-0366, PNT-0369, PNT-0371, PNT-0372, PNT-0411, PNT-0414, PNT-0416, PNT-0422, PNT-0443, PNT-0445…0463 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta estende la coordinatrice di PNT-0463 affinché proietti entrambe
le componenti del `Prodotto[Intero,Intero]` ricevuto dalla fase distinta. La
prima componente alimenta la verifica sintattica e il ripiego finale; la
seconda alimenta la verifica dei tipi. Il prodotto viene costruito e caricato
una sola volta, mentre le due proiezioni restano distinte in T0Z1 e RIG1.
Tipi, operazioni, ABI e profili pubblici restano invariati. La proposta è
**Bozza** e non modifica il canone Accettato.

## 3. Motivazione

PNT-0463 dimostra il trasporto di un risultato strutturato, ma ne consuma una
sola componente. Una fase di compilatore deve poter consegnare proprietà
correlate a verifiche diverse senza ricostruire il prodotto o perdere una
parte del risultato.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Coordinatrici che instradano due proprietà di una stessa fase verso consumatori distinti |
| Nuova proprietà del compilatore | Due proiezioni statiche, ordinate e non aliasate attraversano controllo dei tipi, T0Z1, RIG1 e parte posteriore |
| Avvicinamento a `talec` in TALE | Uno stadio può consegnare insieme risultato primario e informazione di supporto a più verifiche successive |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Eseguire due fasi scalari | Duplica la trasformazione e perde l'identità comune; respinta |
| Proiettare due volte lo stesso indice | Non dimostra il consumo dell'intero risultato; respinta |
| Conservare anche un ripiego letterale SSA | Porterebbe la coordinatrice oltre il contratto vigente di sedici posizioni; respinta |
| Riutilizzare la prima componente come ripiego | Mantiene il contratto di risorse e rende la componente osservabile in due usi coerenti; adottata |

## 5. Specifica / soluzione

### 5.1 Forma sorgente candidata

La forma PNT-0463 può avere una coordinatrice con due legami iniziali:

```text
funzione C(ingresso: Vettore) restituisce Intero.
sia sintassi: Intero = elemento(ingresso, 0, 0).
sia tipi: Intero = elemento(ingresso, 1, 0).
sia primo: RisultatoIntero = V0(sintassi, O0(sintassi)).
sia secondo: RisultatoIntero = V1(tipi, O1(tipi)).
restituisce G(primo, secondo, sintassi).
```

Le proiezioni devono comparire nell'ordine `0`, `1`, riferirsi allo stesso
parametro e usare ripiego zero. Ciascun valore alimenta sia l'atteso sia
l'osservatore del proprio cammino. Il terzo argomento del consumatore deve
essere il primo valore proiettato. Nomi duplicati, indici invertiti o ripetuti,
incrocio delle componenti e ripiego tratto dalla seconda componente sono
rifiutati.

### 5.2 T0Z1 e RIG1

T0Z1 conserva otto dichiarazioni. La coordinatrice contiene due legami
`Intero` agli indici locali `0` e `1`, seguiti dai due `RisultatoIntero` agli
indici `2` e `3`. Entrambi gli accessi fanno riferimento al medesimo parametro
`Prodotto[Intero,Intero]`.

RIG1 carica il parametro composto in `%0`, proietta le componenti in `%1` e
`%2`, usa `%1` nel cammino sintattico e `%2` nel cammino dei tipi, quindi passa
`%1` anche come ripiego al consumatore. La procedura contiene otto valori SSA,
un parametro ABI e un limite composto pari a sette: il calcolo di risorsa è
`8 + 1 + 7 = 16`, esattamente entro il contratto vigente.

### 5.3 Vettore ed evidenze

Il vettore
[`osservazioni-fase-due-componenti.tale`](../vettori/nucleo-semantico/osservazioni-fase-due-componenti.tale)
costruisce `(1, 7)`. Il primo cammino produce `errore(7)`, il secondo
`successo(42)` e il consumatore restituisce 42. Gli artefatti sono:

| Confine | Dimensione | SHA-256 |
| --- | ---: | --- |
| T0Z1 | 931 byte | `951223879bee2a1c9dba495d3f7ae810ef1dc43aa7819782807141895f36fc77` |
| RIG1 | 1.001 byte | `9fd2425c915ae3157679fe95c36eb82d8ccb6ec65d67bb3d2ff0b5823d8346dd` |
| TALO | 1.635 byte | `68caf96cee006062b5316447bb2999a1fd00096b96ab4c37453bb1d951b905e8` |

I prodotti SeedBC correnti misurano 62.493 byte per la parte anteriore
componibile (190 procedure, SHA-256
`a7e35642f7cde062de07807126aec478acf798fc9a1e225420e3f706360dc636`),
63.311 byte per il validatore RIG1 (123 procedure, SHA-256
`97fb7db00d526252aac9054dc0e8d8b99c0b44cc828e8d23f5a7ec909db65dd1`)
e 59.797 byte per la parte posteriore RIG1 (145 procedure, SHA-256
`a212e3d874815080a843e3f134878f8ee031c7273cd629fba644f87e26af36a7`).
L'involucro con 2.048 byte di sorgente misura 64.705 byte e conserva 831 byte
sotto `FILE_CAP`.

Le forme PNT-0449…0463 restano byte-identiche. Non cambiano codifica di T0Z1,
RIG1, TALO, RIM1, TALI o TALP, diagnostiche pubbliche, ABI o profili.

## 6. Proprietà

### 6.1 Proprietà garantite

- il prodotto della fase è costruito e inoltrato una sola volta;
- le due proiezioni usano lo stesso parametro e indici statici distinti;
- ogni componente alimenta esclusivamente il cammino di verifica assegnato;
- la prima componente alimenta inoltre il ripiego senza introdurre un valore SSA;
- T0Z1 e RIG1 conservano ordine, tipi, riferimenti e densità SSA;
- validatori e ricodificatori rifiutano scambi, duplicazioni e corruzioni;
- TALO e Mach-O pre-firma sono deterministici;
- i vettori precedenti restano byte-identici.

### 6.2 Proprietà non garantite

La proposta non introduce destrutturazione generale, selezione dinamica delle
componenti, record nominati, vettori di cardinalità variabile, effetti,
memoria, diagnostiche strutturate come valori o compilazione separata della
fase. Non consolida T0Z1 o RIG1 nel canone.

## 7. Verifica

1. Confrontare il T0Z1 della macchina Seed con l'oracolo indipendente.
2. Verificare i due legami locali e gli indici ordinati `0`, `1`.
3. Verificare in RIG1 un solo carico prodotto e due `componente_prodotto`.
4. Verificare che chiamate e ripiego usino rispettivamente `%1`, `%2`, `%1`.
5. Ricodificare RIG1 byte per byte ed eseguirla ottenendo 42.
6. Corrompere indici e riferimenti nei due artefatti e attendere rifiuto.
7. Rifiutare indici invertiti o duplicati, cammini incrociati e ripiego errato.
8. Eseguire parte posteriore, comando pubblico, Mach-O e regressioni SeedBC.

La verifica attuativa copre quattro sorgenti ostili e cinque mutazioni
T0Z1/RIG1; due delle sorgenti ostili attraversano inoltre la macchina di
Fondazione e producono TFD1.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere ordine e significato delle componenti | Ordine `0`, `1` obbligatorio e confrontato con i costruttori canonici |
| Ricostruire o caricare due volte il prodotto | Un solo parametro RIG1 `%0`; entrambe le proiezioni lo referenziano |
| Incrociare atteso e osservato | Ogni coppia deve usare lo stesso locale risolto |
| Superare il fotogramma | Il ripiego riusa `%1`; prova esplicita del limite `16` |
| Ridurre eccessivamente il margine SeedBC | Prova dell'involucro massimo e margine residuo documentato |

## 9. Evoluzione e compatibilità

Il prossimo incremento utile trasporta un esito diagnostico strutturato fra
fasi oppure separa la fase in un'unità compilabile, senza reinterpretare i
formati consolidati. Ogni ampliamento osservabile richiede una proposta
dedicata.

## 10. Profili

Non viene introdotto né ampliato alcun profilo pubblico. La forma resta una
candidata selezionata dalla sintassi delimitata.

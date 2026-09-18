---
pnt: 0454
titolo: "Misura locale del chiamante nelle osservazioni di fase"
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
grado: G2
---

# PNT-0454 — Misura locale del chiamante nelle osservazioni di fase

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0454 |
| Titolo | Misura locale del chiamante nelle osservazioni di fase |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-11 / 2026-09-11 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0363, PNT-0365, PNT-0366, PNT-0411, PNT-0414, PNT-0416, PNT-0443, PNT-0445…0453 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta conserva nel T0Z1 un primo legame locale `Intero` del chiamante,
inizializzato dalla somma di due letterali e passato a entrambi gli osservatori
unari PNT-0452. L'abbassamento RIG1 calcola la somma una sola volta e riusa lo
stesso valore SSA nelle due chiamate. I due risultati composti occupano gli
indici locali successivi. La proposta è **Bozza**, non modifica formati, ABI,
effetti o profili pubblici e non cambia il canone Accettato.

## 3. Motivazione

PNT-0453 normalizza una misura interamente chiusa prima del confine semantico.
Per avvicinare la parte anteriore al lavoro di un compilatore scritto in TALE
serve anche rappresentare esplicitamente un valore prodotto dal chiamante e
riusarlo in più invocazioni, senza duplicarne la valutazione.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Un chiamante con una misura locale `Intero` seguita da due risultati di fase |
| Nuova proprietà del compilatore | T0Z1 conserva legame e indici; RIG1 produce una sola somma SSA dominatrice e due usi |
| Avvicinamento a `talec` in TALE | Una routine coordinatrice può produrre e inoltrare una misura di fase nominata |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Piegare anche il locale come in PNT-0453 | Eliminerebbe proprio il legame e il riuso che la proposta deve rendere osservabili; respinta |
| Duplicare la somma nelle due chiamate | Perderebbe la singola valutazione e introdurrebbe valori morti o ridondanti; respinta |
| Alzare il limite di risorse del backend | Modificherebbe un contratto osservabile senza necessità; respinta |
| Riusare operandi e risultato della somma come valori attesi | Mantiene il profilo entro il limite vigente e rende il DAG minimo; adottata |

## 5. Specifica / soluzione

### 5.1 Forma sorgente candidata

La funzione `principale`, dopo la firma, contiene esattamente tre legami
immutabili e una restituzione:

```text
sia misura: Intero = a più b.
sia primo: RisultatoIntero = verificaA(a, osservaA(misura)).
sia secondo: RisultatoIntero = verificaB(a più b, osservaB(misura)).
restituisce combina(primo, secondo, ripiego).
```

Nella sintassi concreta il secondo valore atteso è il letterale pari alla
somma, non una seconda espressione. `a`, `b`, la somma e il ripiego appartengono
a `0…65535`. Il nome della misura è non vuoto, distinto dai due legami di
risultato e risolto nello stesso ambiente locale di entrambe le chiamate. Le
due firme osservatore sono `Intero → Intero`; verificatori e consumatore
restano quelli PNT-0411. Forme con altro operatore, valore atteso incoerente,
nome libero, riferimento diverso o ordine diverso sono fuori profilo.

### 5.2 T0Z1

`principale` conserva questi indici locali densi:

| Indice | Tipo | Inizializzatore |
| ---: | --- | --- |
| 0 | `Intero` | nodo somma dei due letterali |
| 1 | `Risultato[Intero,Intero]` | prima verifica con riferimento al locale 0 |
| 2 | `Risultato[Intero,Intero]` | seconda verifica con riferimento al locale 0 |

La chiamata finale riferisce i locali 1 e 2. Il validatore ricostruisce il
documento completo e rifiuta cambi di tipo, indice, dimensione, dichiarazione
o argomento prima dell'abbassamento.

### 5.3 RIG1 e risorse

Il blocco di `principale` emette due costanti, una somma e poi le due catene di
chiamata. Il risultato della somma è l'unico argomento di entrambi gli
osservatori. Il primo operando e la somma sono riusati anche come valori attesi,
per un totale di nove definizioni SSA e dieci istruzioni. Il contratto del
backend resta al limite vigente di sedici componenti complessive; non sono
richiesti spill, nuovi registri o nuove istruzioni.

### 5.4 Vettore e impronte

Il vettore usa `1 più 1`: `sondaSintassi(2)` produce 9 e la prima verifica
produce `errore(9)`; `sondaTipi(2)` produce 2 e la seconda verifica produce
`successo(42)`; `combina` termina con 42.

| Confine | Dimensione | SHA-256 |
| --- | ---: | --- |
| T0Z1 | 711 byte | `7e6c11f04a09b7e836df2c62258db168c866f17bb937f032477b3fea8dc64bd9` |
| RIG1 | 838 byte | `3fdeb6a4d83583c6caf18beee42bf1b75b620bf6782ebcfc79afecb168991242` |
| TALO | 1.348 byte | `7a0e780badedbb585e8e752df84785a90b499e5230a78723961af29f6182edd3` |

I tre prodotti SeedBC rigenerati misurano 58.447 byte per la parte anteriore
componibile (106 procedure, SHA-256
`1ea035709e820469a399d5e260c8d5abb1b04c3a7b7961feba4ce92e057d12eb`),
63.962 byte per il validatore RIG1 (109 procedure, SHA-256
`f61157f66e4df594356add09719294c3ca3f4c56a5794381b13f3bee6f2ea9ac`)
e 60.189 byte per il backend RIG1 (132 procedure, SHA-256
`47cf508835a8dff01683ed1a8f5fd26a945dde9819f5a30317ccc613ab2e48f2`).
Il trasformatore RIG1 esterno composto con il vettore misura 41.397 byte, con
SHA-256
`23db17b99da8ea60c85a7a1b157d13812c659789dba056525ac640155c9e1c60`.

### 5.5 Compatibilità

Il vettore PNT-0453 resta byte-identico: T0Z1 679 byte con SHA-256
`751819cc1681db68a9c9d0d6767ea45cb543b266d28db5b7c363622ac3f55de2`,
RIG1 836 byte con SHA-256
`110cd99ce023715c4c4ffc6aca4269d4744ee87ab54564c192f01c9c2eb94773`
e TALO 1.340 byte con SHA-256
`92fbfb8a7be4caa7aee25451ddcd8fca0edc87cf66ce1b674b6e094bb42e578f`.
RIM1, TALI, TALO modulare, TALP, ABI e profili pubblici restano invariati.

## 6. Proprietà

### 6.1 Proprietà garantite

- la misura è inizializzata prima dei due risultati e domina entrambi gli usi;
- T0Z1 conserva la somma e i tre indici locali, senza piegatura anticipata;
- RIG1 calcola la misura una volta e riusa la medesima destinazione SSA;
- operandi, somma e valori attesi sono controllati nel dominio `u16`;
- il validatore specializzato esegue un confronto byte per byte con la forma
  canonica sia in T0Z1 sia in RIG1;
- il limite di risorse del backend resta invariato;
- il comando pubblico produce un eseguibile che termina con uscita 42;
- i prodotti PNT-0453 e precedenti restano byte-identici.

### 6.2 Proprietà non garantite

La proposta non ammette assegnazione, più misure, dipendenze da parametri o
ingressi esterni, operatori diversi dalla somma, più di due consumatori,
condizioni, cicli o strutture dati nel chiamante. Non consolida T0Z1 o RIG1 nel
canone.

## 7. Verifica

1. Compilare
   [`osservazioni-fase-misura-locale.tale`](../vettori/nucleo-semantico/osservazioni-fase-misura-locale.tale)
   sulla macchina Seed e confrontare T0Z1, RIG1 e TALO con il §5.4.
2. Confrontare il T0Z1 con l'oracolo semantico ospite e ricodificare RIG1 con
   l'oracolo indipendente.
3. Ispezionare gli indici T0Z1 `0/1/2` e verificare che le due chiamate RIG1
   usino la stessa destinazione della somma.
4. Corrompere separatamente un riferimento T0Z1 e il secondo uso SSA RIG1 e
   verificarne il rifiuto.
5. Rifiutare operatore dell'inizializzatore, valore atteso, nome o argomento
   incoerenti con diagnostica TFD1.
6. Eseguire il comando pubblico fino al Mach-O e attendere uscita 42.
7. Rieseguire regressioni PNT-0449…0453, verifiche SeedBC, documentazione,
   terminologia e riproducibilità dei prodotti.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Duplicazione della misura in RIG1 | Due chiamate confrontate con la stessa destinazione SSA |
| Cattura o slittamento errato degli indici | Ricostruzione canonica T0Z1 con indici `0/1/2` |
| Superamento del limite di risorse | Riuso dei valori già disponibili; nove definizioni e sedici componenti |
| Divergenza tra sorgente e valori riusati | I due valori attesi sono analizzati e confrontati con operando e somma |
| Regressione PNT-0453 | Dimensioni e tre SHA-256 storici verificati |

## 9. Evoluzione e compatibilità

Un passo successivo potrà rendere la misura dipendente da un parametro o da un
altro valore prodotto dal chiamante, purché mantenga espliciti dominanza,
singola valutazione e contratto di risorse. Tale estensione resta osservabile e
richiede una nuova proposta.

## 10. Profili

Non viene introdotto né ampliato alcun profilo pubblico. La forma è riconosciuta
dalla parte anteriore componibile e attraversa il medesimo confine T0Z1 e il
medesimo backend RIG1 delle proposte precedenti.

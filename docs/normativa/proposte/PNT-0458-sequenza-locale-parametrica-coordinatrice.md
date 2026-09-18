---
pnt: 0458
titolo: "Sequenza locale parametrica della coordinatrice"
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
  - 0457
grado: G2
---

# PNT-0458 — Sequenza locale parametrica della coordinatrice

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0458 |
| Titolo | Sequenza locale parametrica della coordinatrice |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-11 / 2026-09-11 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0363, PNT-0365, PNT-0366, PNT-0411, PNT-0414, PNT-0416, PNT-0443, PNT-0445…0457 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta rende parametrica la sequenza scalare della coordinatrice PNT-0457:
prima dei due risultati di fase possono comparire zero oppure una misura
`Intero`. Nella forma diretta parametro, valori attesi e osservazioni usano lo
stesso riferimento; nella forma misurata resta invariato il locale che somma due
usi del parametro. T0Z1 conserva due o tre locali densi e RIG1 produce sette o
otto definizioni, restando rispettivamente a quindici o sedici componenti. La
proposta è **Bozza**: non modifica codifiche, ABI, effetti, profili pubblici o
limiti di risorse e non cambia il canone Accettato.

## 3. Motivazione

PNT-0457 risolve i nomi ma riconosce ancora esattamente una misura locale. Una
routine di fase deve poter inoltrare direttamente un ingresso già normalizzato,
senza introdurre un calcolo fittizio. Il minimo passo utile generalizza quindi
il conteggio `0…1`, lasciando invariati osservatori, verificatori, consumatore e
involucro d'ingresso.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Coordinatrici unarie con due risultati e una sequenza scalare facoltativa |
| Nuova proprietà del compilatore | Ambiente, indici T0Z1, destinazioni SSA e risorse RIG1 derivano dalla cardinalità `0…1` |
| Avvicinamento a `talec` in TALE | Una fase può consumare direttamente una misura pronta oppure calcolarla una volta, senza cambiare routine |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare sempre una misura identità | Aggiunge lavoro e una dichiarazione priva di significato; respinta |
| Ammettere due o più misure | Supera le sedici componenti con i due risultati composti vigenti; rinviata |
| Introdurre spill o un nuovo contenitore | Cambierebbe contratto rappresentativo per un solo caso; respinta |
| Parametrizzare il conteggio `0…1` | Copre inoltro diretto e forma vigente entro il contratto; adottata |

## 5. Specifica / soluzione

### 5.1 Forme sorgente candidate

La forma misurata resta quella PNT-0457. La nuova coda diretta è:

```text
funzione C(P: Intero) restituisce Intero.
sia A: RisultatoIntero = verificaA(P, osservaA(P)).
sia B: RisultatoIntero = verificaB(P, osservaB(P)).
restituisce combina(A, B, ripiego).
funzione principale() restituisce Intero.
restituisce C(a).
```

`C`, `P`, `A` e `B` sono non vuoti e distinti nei rispettivi ambiti. Non è
ammesso riferire un locale futuro o assente. Nella forma con misura valgono i
vincoli PNT-0457; le due forme condividono lo stesso analizzatore e non possono
essere mescolate parzialmente.

### 5.2 T0Z1

La forma diretta assegna i risultati agli indici locali `0/1`; parametro e
chiamate sono riferimenti di categoria parametro, indice 0. Il corpo della
coordinatrice misura 132 byte. La forma misurata conserva gli indici `0/1/2` e
il corpo da 164 byte. Il validatore deriva la cardinalità dalla lunghezza,
ricostruisce il documento con gli indici corrispondenti e confronta tutti i byte.

### 5.3 RIG1 e risorse

La forma diretta contiene sette definizioni e otto istruzioni: caricamento del
parametro, due osservazioni, due verifiche, ripiego, consumo e rientro. La forma
misurata premette la somma PNT-0457, ottenendo otto definizioni e nove
istruzioni. La coda RIG1 misura rispettivamente `156 + |C|` o `164 + |C|` byte.
Il backend calcola quindici o sedici componenti; non sono necessari spill.

### 5.4 Vettore, prodotti e impronte

Il vettore usa `coordinaDiretta(ingressoFase)` senza misura intermedia. La prima
verifica produce errore, la seconda successo e `combina` restituisce 42.

| Confine | Dimensione | SHA-256 |
| --- | ---: | --- |
| T0Z1 | 740 byte | `22094213e50ba813e750a2bc13fed685748b700bb282fd074754f64c6b4cf7d2` |
| RIG1 | 887 byte | `83d06ade2082f19602ab11247959353386d19e4763ca665aaf7a8fad402d710e` |
| TALO | 1.428 byte | `f3ffaf54d84c16b929d5f4b0602affa352b4feacdf72d07b539e2d0c9d027758` |

I prodotti SeedBC correnti misurano 54.741 byte per la parte anteriore
componibile (170 procedure, SHA-256
`5de4698967644f9f62c8c45ae07a53db7c49314e70fc0d984d449d21d56281f4`),
59.313 byte per il validatore RIG1 (114 procedure, SHA-256
`6851310ecac29a89a7a5fe6342636a7dfdb80f97d4bd9693b2bc7a5a98573bfa`)
e 55.813 byte per il backend RIG1 (136 procedure, SHA-256
`eba89f98de965ff82d7df396b210ea2e6475dd20a12d17a6effff4e24387bb42`).
Il trasformatore RIG1 esterno composto con il vettore misura 45.623 byte, con
SHA-256
`ae8a29bc1946504865236ae5b56d7a7f191e9720576ca748c68664aee86962be`.
L'involucro componibile con 2.048 byte di sorgente misura 56.953 byte e lascia
8.583 byte sotto `FILE_CAP`.

### 5.5 Compatibilità

Il vettore PNT-0457 resta byte-identico: T0Z1 769 byte, RIG1 892 byte e TALO
1.441 byte con le impronte pubblicate. RIM1, TALI, TALO modulare, TALP, ABI e
profili pubblici restano invariati.

## 6. Proprietà

### 6.1 Proprietà garantite

- zero e una misura attraversano lo stesso analizzatore e gli stessi validatori;
- gli indici locali sono densi e derivati dalla cardinalità della sequenza;
- nessun riferimento precede la propria dichiarazione;
- parametro e misura, quando presente, sono valutati una sola volta in SSA;
- T0Z1 e RIG1 sono ricostruiti integralmente prima dell'accettazione;
- il backend rifiuta risorse oltre sedici componenti;
- forma PNT-0457 e prodotti Accettati restano invariati.

### 6.2 Proprietà non garantite

La proposta non ammette più di una misura scalare, assegnazione, selezione,
cicli, strutture dati, più coordinatrici o più di due risultati di fase. Non
introduce spill e non consolida T0Z1 o RIG1 nel canone.

## 7. Verifica

1. Compilare
   [`osservazioni-fase-coordinatrice-diretta.tale`](../vettori/nucleo-semantico/osservazioni-fase-coordinatrice-diretta.tale)
   sulla macchina Seed e confrontare T0Z1, RIG1 e TALO con il §5.4.
2. Confrontare T0Z1 con l'oracolo ospite e ricodificare T0Z1/RIG1 byte per byte.
3. Ispezionare corpo da 132 byte, locali `0/1`, otto istruzioni RIG1 e assenza
   dell'operazione di somma.
4. Corrompere indici T0Z1, prima istruzione di fase e arco RIG1 dell'involucro;
   verificare il rifiuto.
5. Rifiutare nomi futuri, liberi o duplicati con diagnostica TFD1.
6. Eseguire il comando pubblico fino al Mach-O, confrontare la RIG1 conservata
   e attendere uscita 42.
7. Rieseguire PNT-0449…0457, SeedBC, documentazione, terminologia e sorgente
   massima da 2.048 byte.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confusione fra parametro e locale zero | Categoria esplicita nei riferimenti e ricostruzione distinta |
| Indici risultati sfalsati | Cardinalità unica usata da costruttori e validatori |
| Accettazione di una forma ibrida | Confronto integrale contro una delle due ricostruzioni |
| Superamento del frame | Conteggio indipendente del backend: quindici o sedici componenti |
| Crescita oltre `FILE_CAP` | Prova sul limite sorgente con margine di 8.583 byte |

## 9. Evoluzione e compatibilità

Il passo successivo utile collega il valore della coordinatrice a un'operazione
effettiva di fase, così da sostituire una delle chiamate dimostrative con un
confine del compilatore senza aumentare la sequenza locale. L'estensione
osservabile richiederà una proposta dedicata.

## 10. Profili

Non viene introdotto né ampliato alcun profilo pubblico. Le due cardinalità
sono selezionate dalla forma sorgente e attraversano gli stessi confini T0Z1 e
RIG1.

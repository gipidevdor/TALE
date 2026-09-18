---
pnt: 0445
titolo: "Osservatori nominali ed espressioni comuni nella parte anteriore"
stato: Bozza
tipo: Standard
creata: 2026-09-10
aggiornata: 2026-09-10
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
  - 0363
  - 0365
  - 0366
  - 0411
  - 0414
  - 0416
  - 0443
  - 0444
grado: G2
---

# PNT-0445 — Osservatori nominali ed espressioni comuni nella parte anteriore

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0445 |
| Titolo | Osservatori nominali ed espressioni comuni nella parte anteriore |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-10 / 2026-09-10 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0363, PNT-0365, PNT-0366, PNT-0411, PNT-0414, PNT-0416, PNT-0443, PNT-0444 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta sostituisce, per la classe composta PNT-0411, i nomi incorporati
`osservaSintassi` e `osservaTipi` con la lettura delle dichiarazioni effettive,
la risoluzione dei riferimenti nullari e la costruzione parametrica dei record
T0Z1 e RIG1. Le due espressioni di somma letterale sono inoltre prodotte dal
medesimo costruttore T0Z1. Le altre quattro dichiarazioni, i formati, i profili
e la semantica restano invariati. La proposta è **Bozza** e non modifica il
canone Accettato.

## 3. Motivazione

### 3.1 Problema

PNT-0444 introduce una prima analisi nominale parametrica, ma il percorso più
ampio PNT-0411 continua a riconoscere sei dichiarazioni interamente nominate e
a duplicare la costruzione delle sue due somme. Di conseguenza il confine
T0Z1 comune non dimostra ancora il riuso della stessa proprietà su più classi
composte.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Ridenominazioni alfabetiche dei due osservatori nullari nella composizione PNT-0411 |
| Nuova proprietà del compilatore | Dichiarazioni e chiamate dei due osservatori sono associate per nome; record e documenti hanno dimensione derivata |
| Avvicinamento a `talec` in TALE | Due simboli non sono più incorporati e due espressioni transitano da un costruttore T0Z1 condiviso |

### 3.2 Perché nella catena degli strumenti

La risoluzione del riferimento decide gli indici di procedura serializzati e
quindi il significato del programma. La parte anteriore Seed deve compierla
prima del confine T0Z1; il coordinatore ospite non interpreta dichiarazioni o
chiamate.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare i nomi storici | Non estende l'analisi nominale; respinta |
| Copiare il meccanismo PNT-0444 senza condividere espressioni | Riduce un vincolo ma conserva duplicazione evitabile; respinta |
| Generalizzare subito tutte le sei dichiarazioni e ogni espressione | Incremento troppo ampio e meno verificabile; rinviata |
| Parametrizzare i due osservatori e condividere il nodo di somma | Minimo incremento semantico riusabile; adottata |

## 5. Specifica / soluzione

### 5.1 Dominio sorgente candidato

La classe conserva l'ordine e la struttura PNT-0411. Le prime due
dichiarazioni sono funzioni nullarie di risultato `Intero`, ciascuna con corpo
`restituisce <Intero> più <Intero>.`. I due identificatori sono sequenze non
vuote di lettere ASCII, devono essere distinti e non possono coincidere con
`verificaSintassi`, `verificaTipi`, `gestisce` o `principale`. Una prima
dichiarazione chiamata `principale` resta fuori da questa classe e lascia
proseguire il riconoscimento scalare.

Le due chiamate annidate in `principale` devono risolvere rispettivamente la
prima e la seconda dichiarazione. Un riferimento assente produce
`TALE-E-TALEC-NOME-001`; una dichiarazione duplicata o in conflitto con gli
altri nomi riservati dalla classe produce `TALE-E-TALEC-NOME-002`.
Verificatori, consumatore, parametri e grafo di controllo restano nelle forme
PNT-0411.

### 5.2 Costruzione T0Z1

`NodoSommaLetteraliZ0` costruisce entrambe le espressioni a partire dai due
operandi letti. I nomi degli osservatori sono conservati senza normalizzazione
e le chiamate usano gli indici risolti `0` e `1`. Per lunghezze nominali `n0`
e `n1`, ciascuno dei primi due record misura `35 + ni` byte e il documento
misura:

```text
512 + n0 + n1 byte
```

Non vengono introdotti nuovi nodi o tipi T0Z1.

### 5.3 Abbassamento RIG1

Lo stadio comune `TalecRIG1ParteAnterioreDaT0Z` convalida e abbassa il
documento senza ricevere il sorgente. I due simboli sono preservati, le
chiamate mantengono gli stessi indici e la dimensione RIG1 è:

```text
767 + n0 + n1 byte
```

Validatore e parte posteriore riconoscono le dimensioni derivate ricostruendo
l'istanza attesa prima di proseguire verso TALO e Mach-O.

### 5.4 Compatibilità

Il vettore storico conserva byte per byte la T0Z1 da 538 byte con SHA-256
`1dfdc0bf9157335b710e63f4cececac649a5faa589dd818c8fde408a91d4f399`
e la RIG1 da 793 byte con SHA-256
`a97f1b141346f6ff15cb64572ef713f682c7c42a85feb9b1aa815a85ed63adcb`.
Restano invariati i risultati nativi 42/30/24/37 e non cambiano comando
pubblico, TALO, Mach-O o RIM1.

## 6. Proprietà

### 6.1 Proprietà garantite

- i nomi dichiarati sono conservati in T0Z1 e RIG1;
- le due chiamate sono risolte contro le dichiarazioni previste prima
  dell'emissione;
- nomi duplicati, in conflitto o ignoti producono TFD1 e nessuna uscita
  parziale;
- dimensioni e offset dei primi due record dipendono dalle lunghezze effettive;
- entrambe le somme usano un solo costruttore T0Z1;
- il vettore storico e le sue impronte restano invariati;
- il coordinatore ospite non analizza nomi, tipi o espressioni.

### 6.2 Proprietà non garantite

La proposta non definisce una tabella generale delle dichiarazioni, non rende
parametrici i due verificatori o il consumatore, non riordina funzioni e non
estende la grammatica delle espressioni. T0Z1 e RIG1 restano formati candidati,
non canone Accettato.

## 7. Verifica

1. Compilare il vettore con `sondaSintassi` e `sondaTipi` sulla macchina Seed.
2. Confrontare con l'oracolo la T0Z1 da 534 byte, SHA-256
   `5452337f36c245076e92a3d9155e87dd260d67375a3a31cf700fae3838fd8890`,
   e verificare nomi e indici.
3. Abbassare con il prodotto RIG1 comune e confrontare 789 byte, SHA-256
   `9c33a0f8f803726ee5f972e4a4fa0b7ebd4a4f1b31c6c98c616d91ede97100e1`.
4. Convalidare la RIG1, produrre il TALO da 1.251 byte, compilare mediante il
   comando pubblico e osservare lo stato nativo 42.
5. Sostituire la prima chiamata con `assente` e duplicare la seconda
   dichiarazione: attendere `NOME-001` e `NOME-002`, senza prodotto parziale.
6. Rieseguire il vettore storico e confrontare dimensioni, impronte e uscite.
7. Rieseguire regressioni scalari, composte, RIG1 ostili, Seed, terminologia e
   documenti.
8. Verificare esplicitamente `FILE_CAP`: nell'attuazione candidata la parte
   anteriore componibile misura 34.321 byte, il trasformatore esterno arriva a
   28.704 byte, validatore e parte posteriore misurano 59.086/55.313 byte e il
   prodotto centrale migrato resta a 64.688 byte.

Collegamenti: proposta ↔ `LeggiOsservazioneFaseCalcolataNomeF0` ↔
`NodoSommaLetteraliZ0` ↔
`DocumentoOsservazioniFaseCalcolateRisultatiInoltratiNomiZ0` ↔
`TalecRIG1OsservazioniFaseCalcolateRisultatiInoltratiDaT0Z` ↔
`osservazioni-fase-nomi-parametrici.tale` ↔
`strumenti/prova-talec-ri-minima-vm.py`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Un riconoscitore composto intercetta una forma scalare | La dichiarazione iniziale `principale` lascia prevalere il percorso scalare; regressioni comuni |
| Offset errati per nomi di lunghezza diversa | Formule uniche e confronto integrale con il documento ricostruito |
| Riferimenti risolti soltanto per posizione | Confronto esplicito dei byte nominali e caso negativo con nome assente |
| Regressione del vettore canonico PNT-0411 | Impronte SHA-256 e confronto byte per byte sulla macchina Seed |
| Superamento di `FILE_CAP` | Controlli sui prodotti rigenerati e sul prodotto centrale migrato |
| Presentare la forma come grammatica generale | Limiti dichiarati nella proposta, nello stato e nella matrice |

## 9. Evoluzione e compatibilità

Il passo successivo dovrebbe parametrizzare le dichiarazioni di verifica e il
consumatore, facendo convergere la classe verso una tabella nominale unica. Un
incremento separato potrà generalizzare le forme di espressione, senza
aggiungere un profilo o cambiare i formati.

## 10. Profili

Non viene definito alcun profilo. La capacità estende la parte anteriore
componibile PNT-0415/0416/0443 e usa lo stesso confine T0Z1/RIG1.

## 11. Domande aperte

La discussione deve stabilire se la tabella nominale successiva copra prima le
quattro dichiarazioni residue di PNT-0411 oppure venga condivisa fra entrambe
le classi composte. La presente Bozza non rende normativa tale scelta.

## 12. Riferimenti

- [PNT-0411](PNT-0411-osservazioni-fase-calcolate-risultati-inoltrati.md)
- [PNT-0416](PNT-0416-ingresso-scalare-generale-controllo-composto-rig1.md)
- [PNT-0443](PNT-0443-confine-tale-zero-comune-parte-anteriore.md)
- [PNT-0444](PNT-0444-dichiarazioni-composte-parametriche.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
- [`SCALA-AUTOSUFFICIENZA.md`](../../progetto/SCALA-AUTOSUFFICIENZA.md)

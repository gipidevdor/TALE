---
pnt: 0417
titolo: "Legami scalari nella grammatica comune RIG1"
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
  - 0317
  - 0319
  - 0364
  - 0365
  - 0366
  - 0416
grado: G2
---

# PNT-0417 — Legami scalari nella grammatica comune RIG1

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0417 |
| Titolo | Legami scalari nella grammatica comune RIG1 |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005, PNT-0007, PNT-0013, PNT-0316, PNT-0317, PNT-0319, PNT-0364…0366, PNT-0416 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e provato nel comando pubblico |

## 2. Abstract

La proposta porta i legami locali scalari immutabili `sia` nella grammatica
funzionale comune introdotta da PNT-0416. Il percorso resta
`sorgente → T0Z1 interno → RIG1`: non aggiunge profili, discriminanti RIM1,
formati o opzioni pubbliche. I legami diventano nodi lessicali ordinari di
T0Z1 e l'abbassatore RIG1 li risolve nell'ambiente dei valori virtuali già
esistente.

## 3. Motivazione

PNT-0416 unifica grafi scalari, parametri, chiamate, aritmetica e selezioni,
ma disabilita esplicitamente `sia`. La separazione è artificiale: T0Z1
possiede già il nodo di legame Intero e RIG1 possiede già l'ambiente locale.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Grafi di funzioni scalari con fino a sedici legami immutabili per funzione; ogni inizializzatore può usare parametri, chiamate e legami precedenti |
| Nuova proprietà del compilatore | La parte anteriore trasforma le definizioni sequenziali in scope T0Z1 annidati e RIG1 conserva i valori senza memoria implicita |
| Avvicinamento a `talec` in TALE | Le fasi del compilatore possono nominare risultati intermedi e riusarli, requisito minimo per rendere leggibili analizzatore e abbassamenti scritti in TALE |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Aggiungere un profilo RIM1 per i legami | Mantiene la verticale che PNT-0416 deve assorbire; respinta |
| Riconoscere una forma chiusa del vettore | Non generalizza il compilatore e sposta la selezione sulla forma; respinta |
| Sostituire i locali nell'ospite | Sposta semantica fuori dal prodotto Seed; respinta |
| Riusare i nodi T0Z1 e l'ambiente RIG1 esistenti | Minima estensione semantica, verificabile e senza nuovi formati; adottata |

## 5. Specifica / soluzione

### 5.1 Sintassi e visibilità

Nella grammatica scalare comune, dopo la firma e prima di `restituisce`, una
funzione può dichiarare da zero a sedici legami:

```text
sia nome: Intero = espressione.
```

Il nome è visibile negli inizializzatori successivi e nell'espressione
restituita, non nel proprio inizializzatore. Non può coincidere con un
parametro o con un altro legame della stessa funzione. Il legame è immutabile,
non introduce allocazione, indirizzo o memoria osservabile.

### 5.2 Normalizzazione centrale

La forma postfix interna conserva una definizione con il tag storico `15` e
un riferimento con `16`. Il percorso deve:

1. validare nel parser che gli indici siano consecutivi nell'intervallo
   `0…15`;
2. riusare il parser Accettato dei legami mediante una normalizzazione Seed
   interna da `funzione` a `procedura`, con rimappatura degli offset diagnostici;
3. convertire direttamente T0V1 in T0Z1, senza esporre né selezionare la forma
   intermedia;
4. convertire ogni inizializzatore in T0Z1;
5. trasformare i riferimenti in nodi locali T0Z1 `19` di tipo Intero;
6. avvolgere in ordine lessicale il corpo con nodi di legame T0Z1 `18`, tipo
   legame `1`.

Per due dichiarazioni, il primo legame è il nodo esterno e il secondo vive nel
suo corpo. Questa struttura rende la dominanza esplicita senza una tabella
globale o un nuovo formato.

### 5.3 Abbassamento RIG1

`TalecRIG1DaT0Z` usa `AbbassaLegameInteroRIG0`: abbassa l'inizializzatore,
associa l'indice locale al valore virtuale prodotto, abbassa il corpo nello
scope esteso e ripristina l'ambiente all'uscita. Un riferimento locale non
emette un carico di memoria; riusa il valore virtuale dominatore.

### 5.4 Ingresso e limiti

Il comando pubblico resta:

```text
talec sorgente.tale -o programma
```

La parte scalare restituisce RIG1 o TFD1 e non riceve un numero di profilo.
Quando nessuna parte anteriore accetta il sorgente, una TFD1 semantica
specifica prevale sul rifiuto generico
`TALE-E-TALEC-SINTASSI-FUNZIONE-001` prodotto da un ripiego; fra diagnosi
della stessa classe resta l'ordine per offset più avanzato di PNT-0414.
Al checkpoint PNT-0417 la compattazione dei rami semanticamente vuoti porta il
massimo ingresso del prodotto a **1.106 byte**: 1.106 produce un seedbc da
65.535 byte, 1.107 supererebbe `FILE_CAP`. PNT-0418 sostituisce questa misura
operativa con 499 byte per includere il ciclo nel medesimo artefatto; il limite
pubblico complessivo resta 2.048 byte e consente il passaggio alle altre parti
anteriori.

## 6. Proprietà

### 6.1 Proprietà garantite

- più legami scalari possono dipendere da parametri e legami precedenti;
- il corpo può riusare un locale più volte e passarlo a chiamate;
- T0Z1 conserva scope e ordine, RIG1 conserva dominanza e valore;
- duplicati e riferimenti non risolti producono TFD1 specifica senza uscita
  parziale;
- il comando e i formati osservabili non ricevono nuovi profili;
- i prodotti RIM1 Accettati rimangono invariati.

### 6.2 Proprietà non garantite

Non sono introdotti mutabilità, assegnamento, catture, memoria, legami di tipo
composto o iterazione generale. L'iterazione richiede una rappresentazione
esplicita dei blocchi di rientro e costituisce l'incremento successivo. T0Z1 e
RIG1 restano candidati perché le PNT che li definiscono sono Bozze.

## 7. Verifica

La conformità richiede:

1. un programma con due parametri, due legami dipendenti e una chiamata
   attraversa T0Z1 e produce RIG1;
2. il primo legame è visibile nel secondo e il secondo nel corpo finale;
3. il programma termina nativamente con 42;
4. due compilazioni producono RIG1 e Mach-O pre-firma byte-identici;
5. un legame duplicato produce `TALE-E-TALEC-NOME-LOCALE-001` alla posizione
   originale e nessuna uscita;
6. i tre grafi PNT-0416 e le quindici classi RIM1 continuano a compilare;
7. 1.106 byte rispettano `FILE_CAP`, 1.107 vengono rifiutati dal prodotto
   scalare.

Collegamenti minimi: questa PNT ↔ `grafo-scalare-con-legami.tale` ↔
`EspressioneCentraleZ0` ↔ `AbbassaLegameInteroRIG0` ↔
`TalecRIG1ParteAnterioreScalareEsterna` ↔
`strumenti/prova-talec-ri-minima-vm.py`.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-09-01 su Apple Silicon:

| Confine | Esito riproducibile |
| --- | --- |
| Sorgente | 216 byte; SHA-256 `5c6c75ca27e1f2b4a53a9f0b50b0d1aab76b4859186e367e7a549f3cafcc266c` |
| Sorgente normalizzato interno | 218 byte; SHA-256 `f47ab1e11255cfdc358ba7ee3dd3c021ed9bb91f2a8f2124dd29117d352390fa` |
| T0V1 interno del parser Accettato | 290 byte; SHA-256 `0e1b095b03f56b17f132d46aff9636193bd88b855c796655f214b8774bf84970` |
| T0Z1 interno | 158 byte; SHA-256 `4a5b1c892c3dd23f69e84155b619773dc4403ca370f4f4fc7f65358d9f87e880` |
| RIG1 | 144 byte; SHA-256 `d5c47c6745e7de50fcfeb2c107a27229e79388a2b42c754823b7f15fd5b74005` |
| Mach-O pre-firma | 20.480 byte; SHA-256 `541c2e5656bf3bcb367caa2862a7a6efe073c4052094a130a210d8f4affd9878`; uscita nativa 42 dopo firma ad hoc |
| Parte anteriore scalare al checkpoint PNT-0417 | 61.968 byte; SHA-256 `8c5feeef127ba9d41b8d2d688c92e30fc3107f9cda1a8ba5ddcaf7c91c8a47cd` |
| Limite scalare al checkpoint PNT-0417 | 1.106 byte → seedbc 65.535 byte; 1.107 byte → rifiuto per `FILE_CAP` |

Comandi riproducibili:

```text
make verifica-talec-seedbc
make prova-talec-ri-minima-vm
make verifica-compilatore
```

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Perdita dell'ordine dei legami durante la conversione postfix | Record raccolti in ordine inverso e avvolti dal più interno al più esterno; vettore con dipendenza fra due legami |
| Riferimento fuori scope | Ambiente RIG1 esplicito e prova negativa della parte anteriore |
| Confondere un locale con memoria | Il nodo conserva un valore virtuale e non possiede operazioni di carico o scrittura |
| Regressione del limite binario | Soglia esatta misurata e verificata a ogni rigenerazione; la compattazione resta circoscritta al prodotto scalare |
| Nuova verticale nascosta | Stesso ingresso scalare e stessa RIG1; nessun selettore o discriminante |

## 9. Evoluzione e compatibilità

PNT-0418 realizza a valle l'incremento richiesto: l'iterazione entra nella
stessa T0Z1 e nella stessa RIG1 attraverso blocchi, parametri di rientro e
terminali espliciti. Il T0I1 storico resta interno al parser e non viene
selezionato dal comando pubblico.

## 10. Profili

Non viene definito alcun profilo. `sia` amplia la grammatica scalare comune
del prodotto PNT-0416.

## 11. Domande aperte

1. Codifica candidata del ciclo T0Z1 con indice e accumulatore dominanti.
2. Generalizzazione dei legami ai valori composti senza forme chiuse.

## 12. Riferimenti

- [PNT-0316](PNT-0316-granularita-consolidamento-pnt.md)
- [PNT-0319](PNT-0319-legami-locali-immutabili.md)
- [PNT-0365](PNT-0365-codifica-binaria-tale-zero-semantica.md)
- [PNT-0366](PNT-0366-codifica-binaria-ri-generale.md)
- [PNT-0416](PNT-0416-ingresso-scalare-generale-controllo-composto-rig1.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)

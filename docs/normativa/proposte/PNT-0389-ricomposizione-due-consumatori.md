---
pnt: 0389
titolo: "Ricomposizione di due consumatori distinti"
stato: Bozza
tipo: Standard
creata: 2026-08-25
aggiornata: 2026-08-25
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0318
  - 0319
  - 0324
  - 0365
  - 0366
  - 0369
  - 0388
grado: G2
---

# PNT-0389 — Ricomposizione di due consumatori distinti

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0389 |
| Titolo | Ricomposizione di due consumatori distinti |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-25 / 2026-08-25 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369, PNT-0388 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e provato secondo §7; resta Bozza |

## 2. Abstract

La proposta estende il percorso diretto candidato di PNT-0388 con un grafo
interprocedurale a diamante. Un solo risultato alimenta due procedure unarie
distinte; i due risultati derivati vengono conservati in legami separati e
ricomposti, in ordine, da una procedura binaria finale.

La capacità riusa procedure, riferimenti locali, chiamate e valori virtuali
esistenti. Non aggiunge tag T0Z1/RIG1, tipi, formati, rilocazioni o regole ABI.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Procedure pure con diramazione di un valore verso due trasformazioni e successiva ricomposizione |
| Proprietà del compilatore | Un valore dominante può alimentare due consumatori distinti i cui esiti restano separati e ordinati fino alla ricomposizione |
| Avvicinamento a `talec` in TALE | Uno stadio può consegnare lo stesso nodo risolto a due analisi e ricombinarne gli esiti senza duplicare il lavoro comune |

PNT-0388 usa il risultato condiviso presso un solo trasformatore e presso il
consumatore finale. Il nuovo profilo rende entrambi gli archi intermedi
trasformazioni autonome e obbliga la parte anteriore e l'abbassatore a
preservarne destinazioni, risultati e ordine di ricomposizione.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Usare due volte il valore comune nella chiamata finale | Non introduce consumatori intermedi distinti; respinta |
| Eseguire due volte il produttore comune | Perde identità, dominanza e lavoro condiviso; respinta |
| Fondere i due consumatori in una sola procedura | Nasconde il ventaglio e impedisce di verificarne gli archi; respinta |
| Riutilizzare riferimenti locali e valori virtuali esistenti | Mantiene invariati i formati e rende il diamante verificabile; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il documento contiene esattamente cinque procedure, nell'ordine seguente:

1. la procedura binaria senza effetti del profilo PNT-0382;
2. una procedura unaria pura produttrice `Intero → Intero`;
3. una prima procedura unaria pura consumatrice `Intero → Intero`;
4. una seconda procedura unaria pura consumatrice `Intero → Intero`, con nome
   e corpo distinti dalle altre procedure unarie;
5. `principale`, nullaria e con risultato `Intero`.

`principale` dichiara esattamente tre legami immutabili `Intero`. Il primo è
inizializzato dal produttore con un letterale. Il secondo e il terzo sono
inizializzati, nell'ordine, dai due consumatori usando entrambi come unico
argomento il riferimento al primo legame. La chiamata binaria finale riceve,
nell'ordine, il secondo e il terzo legame.

Non sono ammessi letterali equivalenti o ricalcoli al posto del riferimento
comune, inversione o alias degli argomenti finali, consumatori duplicati o con
corpi uguali, un quarto legame, una sesta procedura, arità diverse, ricorsione
o effetti.

### 5.2 Semantica

La chiamata produttrice viene valutata una volta. Il suo risultato inizializza
il legame zero ed è letto una volta da ciascun consumatore. I loro risultati
inizializzano i legami uno e due, letti in ordine dalla chiamata finale.

Nel vettore canonico `incrementa(8)` produce 9, `aumenta(origine)` produce 12,
`raddoppia(origine)` produce 18 e `calcola(12, 18)` restituisce 42. Lo scambio
degli argomenti finali produce 48; gli alias del primo e del secondo risultato
producono rispettivamente 36 e 54.

### 5.3 Confini centrali

La T0Z1 contiene cinque record di procedura e tre legami locali. Il riferimento
locale zero compare come argomento di entrambe le chiamate consumatrici; i
riferimenti locali uno e due compaiono, nell'ordine, nella chiamata finale.

L'abbassamento RIG1 produce una sola chiamata al produttore. Il valore virtuale
risultante alimenta due istruzioni `chiama` distinte e domina entrambi gli usi;
i due valori risultanti alimentano in ordine la chiamata binaria finale.

### 5.4 Compatibilità

TALE-Seed, T0Z1, RIG1, TALO, Mach-O e la convenzione di chiamata esistente non
cambiano. L'ingresso deve restare isolato dai prodotti transitori PNT-0381…0388.

## 6. Proprietà

### 6.1 Proprietà garantite

- determinismo byte per byte degli artefatti prodotti;
- una sola valutazione del produttore comune;
- due usi interprocedurali dello stesso riferimento locale e valore virtuale;
- consumatori, corpi, destinazioni e risultati distinti;
- ordine della ricomposizione verificabile;
- verifica di nomi, tipi, arità, quantità e riferimenti prima dell'abbassamento;
- conservazione del risultato 42 fino all'esecuzione nativa;
- rifiuto totale delle forme sintatticamente valide ma fuori profilo.

### 6.2 Proprietà non garantite

La proposta non definisce un numero generale di consumatori, grafi con
diramazioni condizionali, effetti, ricorsione, mutabilità, provenienza
autenticata nelle diagnostiche o un contratto generale di risorse per il grafo.

## 7. Verifica

Il vettore `vettori/aggregati/ricomposizione-due-consumatori.tale` deve
attraversare:

```text
TALE → T0Z1 → RIG1 → TALO → Mach-O → uscita 42
```

La verifica deve dimostrare:

1. coincidenza byte per byte fra macchina Seed e oracoli per T0Z1, RIG1, TALO
   e Mach-O;
2. cinque record T0Z1, tre legami e due occorrenze del riferimento locale zero;
3. assenza di una nuova costante prima delle due chiamate consumatrici;
4. riuso dello stesso valore virtuale presso entrambi i consumatori;
5. valori virtuali distinti e ordinati presso il ricompositore;
6. una sola chiamata al produttore e uscita RI/nativa 42;
7. rifiuto di letterali equivalenti, ricalcolo, alias, inversioni, corpi uguali,
   arità, quantità e riferimenti fuori profilo;
8. rifiuto di corruzioni T0Z1 su destinazioni, indici locali, argomenti,
   dimensioni e ordine dei legami.

Evidenza eseguita il 2026-08-25:

| Confine | Misura / esito |
| --- | --- |
| Sorgente canonico | 676 byte |
| T0Z1 diretta | 433 byte, byte-identica all'oracolo |
| RIG1 | 365 byte, round-trip canonico e byte-identica all'oracolo |
| TALO | 793 byte, byte-identico all'oracolo |
| Mach-O pre-firma | 20.480 byte, byte-identico all'oracolo |
| Esecuzione RI / nativa | 42 / 42 |
| Prodotto seedbc transitorio dedicato | 57.611 byte; margine 7.925 su 65.536 |

Il percorso dedicato accetta il vettore canonico e una variante testuale e
rifiuta 22 sorgenti fuori profilo e otto corruzioni T0Z1 specifiche. La suite
condivisa raggiunge 44 forme T0Z1, quindici prodotti diretti, sedici varianti,
197 controlli sorgente/storici e 70 T0Z1 ostili; l'abbassatore RIG1 rifiuta 63
T0Z1 ostili. L'oracolo generale verifica 60 positivi e 61 negativi.

Comandi riproducibili:

```text
python3 strumenti/verifica-funzioni-tale.py
python3 strumenti/verifica-nucleo-semantico-tale.py --run
python3 strumenti/verifica-tale0-semantica-seed.py
python3 strumenti/verifica-rig1-seed.py
python3 strumenti/prova-talec-rig1-vm.py
```

## 8. Rischi e interazioni

PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369, PNT-0388 e questa
proposta restano Bozze. Il profilo deve distinguere la dipendenza strutturale
dall'equivalenza numerica e impedire che i due consumatori vengano fusi,
scambiati o aliasati.

## 9. Evoluzione e compatibilità

Un incremento successivo può generalizzare il numero di consumatori, introdurre
rami condizionali, provenienza diagnostica autenticata o un contratto generale
per il grafo dei valori. Nessuno di questi casi è implicato dalla proposta.

## 10. Profili

Cinque procedure: ricompositore binario `(Intero, Intero) → Intero`; produttore
unario; due consumatori unari distinti; `principale` nullaria; tre legami
`Intero`, con i due risultati derivati dipendenti dallo stesso primo legame.

## 11. Domande aperte

1. Più di due consumatori dello stesso risultato.
2. Ventagli condizionali e unioni dei risultati.
3. Provenienza autenticata e contratto generale di risorse del grafo.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366,
PNT-0369, PNT-0388 e questa proposta (Bozze);
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.

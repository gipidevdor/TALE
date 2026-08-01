---
pnt: 0316
titolo: "Granularità, consolidamento e leggibilità delle PNT"
stato: Bozza
tipo: Processo
creata: 2026-08-01
aggiornata: 2026-08-01
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0000
  - 0015
grado: G1
---

# PNT-0316 — Granularità, consolidamento e leggibilità delle PNT

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0316 |
| Titolo | Granularità, consolidamento e leggibilità delle PNT |
| Stato | Bozza |
| Tipo | Processo |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-08-01 |
| Aggiornata | 2026-08-01 |
| Discussione | — |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0000, PNT-0015 |
| Grado | G1 |
| Stato attuativo | Guida panoramica e oracolo F3 consolidato presenti; processo non adottato |

## 2. Abstract

Questa proposta di Processo affronta la frammentazione prodotta da PNT che
registrano singoli punti di una stessa matrice parametrica. Propone che l’unità
normativa corrisponda a una decisione semantica o a un contratto verificabile,
che i casi numerici ripetitivi siano affidati a vettori e prove e che le
famiglie cumulative possano essere consolidate mediante una nuova PNT senza
rinumerare o cancellare la storia. L’INDICE resta la fonte ufficiale degli
stati; le viste tematiche rimangono informative.

## 3. Motivazione

### 3.1 Problema

Il processo PNT ha garantito tracciabilità e disciplina. Nell’Onda F, tuttavia,
la regola «ogni estensione richiede una PNT» è stata applicata alla singola
istanza di prova anziché alla capacità linguistica. L’aumento da una catena di
settanta a una di settantuno operandi, e la replica dello stesso limite con uno,
due o tre binding, hanno prodotto documenti distinti pur condividendo lessico,
grammatica, semantica, diagnostiche e algoritmo.

Il risultato è formalmente ordinato ma sostanzialmente difficile da governare:

1. il lettore deve ricostruire un modello generale attraversando centinaia di
   differenze minime;
2. ogni proposta ripete dipendenze transitive e riferimenti non pertinenti;
3. l’indice cronologico viene usato come se fosse una tassonomia;
4. la quantità di file rende più difficile scoprire contraddizioni reali;
5. la crescita documentale premia il numero di casi registrati più della
   profondità semantica raggiunta.

Questa deriva non invalida le PNT Accettate né le prove che le accompagnano.
Indica però che la granularità scelta non è più ottimale.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

La soluzione modifica il modo in cui il progetto formula e consolida le
decisioni normative. Appartiene quindi al processo PNT, non all’analizzatore, a un
singolo script o a una convenzione editoriale esterna. PNT-0000 resta il canone
del ciclo di vita fino all’eventuale accettazione di questa proposta.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Continuare con una PNT per ogni valore del limite | Conserva la cronologia corrente, ma rende illimitata una duplicazione che non corrisponde a nuove decisioni semantiche |
| Cancellare o fondere retroattivamente le PNT Accettate | Ridurrebbe i file, ma distruggerebbe storia, discussioni e tracciabilità; non ammissibile |
| Trasformare i vettori in norma implicita | Confonderebbe contratto e prova; un vettore da solo non spiega la regola generale |
| Spostare le PNT in cartelle per stato | Duplicherebbe l’informazione dell’INDICE e renderebbe i percorsi instabili, già escluso da PNT-0015 |
| Aggiungere soltanto una guida informativa | Migliora l’orientamento, ma non impedisce che la frammentazione continui |
| Consolidare tramite una nuova PNT e conservare la storia | Mantiene autorità e tracciabilità, offrendo al contempo un nuovo ingresso concettuale; soluzione proposta |

## 5. Specifica / soluzione

### 5.1 Unità normativa

Una nuova PNT deve introdurre, modificare, sostituire o chiarire almeno una
**decisione normativa autonoma**. Sono decisioni autonome, per esempio:

- una nuova forma sintattica;
- una regola semantica o di tipizzazione;
- un nuovo formato o una nuova versione di formato;
- una diagnostica con condizioni osservabili nuove;
- un limite di profilo motivato da un contratto di risorse;
- una regola di compatibilità o di governo.

Non costituisce normalmente una decisione autonoma la semplice aggiunta di un
altro valore a un dominio già descritto da una regola parametrica, quando
lessico, semantica e algoritmo restano invariati. Tali valori devono essere
espressi come casi di conformità, proprietà generative o estremi di un limite
esplicito.

### 5.2 Specifiche parametriche

Quando una capacità varia secondo parametri finiti o intervalli, la PNT deve
definire:

1. i parametri e i relativi domini;
2. gli invarianti comuni;
3. gli eventuali limiti minimi e massimi;
4. gli effetti dei casi estremi;
5. il criterio con cui prove e vettori coprono il dominio.

Una modifica del limite osservabile può richiedere una nuova PNT. Non richiede
però una PNT per ciascun valore interno già ammesso dal limite.

### 5.3 Consolidamento di una famiglia

Una famiglia di PNT cumulative può essere consolidata da una nuova proposta
che:

1. identifica esplicitamente l’intervallo storico coperto;
2. riscrive il contratto completo senza affidarsi a una catena indefinita di
   rinvii;
3. dichiara nel campo `sostituisce` la **testa cumulativa vigente** della
   famiglia;
4. conserva intatti numeri, file, discussioni e vettori storici;
5. descrive come verificare che il contratto consolidato non perda casi già
   Accettati.

Quando la proposta consolidante viene Accettata, la testa precedente passa a
`Sostituita` secondo PNT-0000. Le PNT anteriori restano documenti storici
Accettati salvo sostituzioni specifiche successive; le guide possono indicare
la nuova PNT come ingresso ordinario alla famiglia. Questa soluzione evita di
inventare sostituzioni multiple non previste dai metadati iniziali correnti.

### 5.4 Dipendenze minime

Il campo `richiede` deve elencare soltanto dipendenze normative dirette. Non
deve ripetere automaticamente tutte le PNT di numero inferiore. Una dipendenza
transitiva si raggiunge attraverso la proposta direttamente richiesta.

Una PNT Accettata non deve fondare una propria regola vincolante su una PNT in
stato Bozza o In discussione. Se un documento non Accettato è utile come
contesto, va citato nei riferimenti con il relativo stato, non inserito come
presupposto normativo.

### 5.5 Indice e viste tematiche

`INDICE.md` resta la fonte ufficiale di numero, titolo, stato e percorso. Il
progetto può mantenere viste informative per famiglia, argomento, profilo o
attuazione, purché:

- dichiarino esplicitamente di non essere la fonte degli stati;
- rinviino all’INDICE e alle PNT originali;
- non introducano stati o autorità ulteriori;
- siano controllate per link e coerenza documentale.

### 5.6 Prove e vettori

Il consolidamento normativo non autorizza la perdita di copertura. I casi
storici possono essere eseguiti da un oracolo parametrico o generati da un
manifesto, purché restino individuabili e riproducibili. Il nome di un vecchio
comando pubblico può essere mantenuto come comando compatibile.

L’evidenza deve misurare proprietà significative: estremi del dominio,
combinazioni di classi, errori lessicali, sintattici, di tipo e semantici. La
mera presenza di un file per ciascun caso non costituisce una garanzia
superiore a una prova parametrica equivalente e riesaminabile.

### 5.7 Adozione iniziale

La prima applicazione proposta è la PNT-0317, che consolida la famiglia
F2–F3km. Fino all’accettazione di entrambe le proposte:

- le PNT 0016–0315 conservano il proprio stato e la propria autorità;
- la panoramica e la guida al profilo sono informative;
- l’oracolo consolidato è una rifattorizzazione delle prove, non una nuova
  norma di linguaggio.

## 6. Proprietà

### 6.1 Proprietà garantite

Se Accettata, la proposta rende esplicita la distinzione tra decisione e caso
di prova, impedisce l’espansione indefinita di famiglie puramente numeriche,
mantiene intatta la storia e fornisce un percorso di consolidamento compatibile
con gli stati esistenti.

### 6.2 Proprietà non garantite

La proposta non riduce automaticamente il numero di file storici, non accetta
la PNT-0317, non modifica il linguaggio TALE e non introduce nuovi stati PNT.
Non definisce un archivio separato né una sostituzione multipla nei
metadati iniziali.

## 7. Verifica

La conformità del processo richiede:

- una nuova PNT parametrica per la prossima capacità ripetitiva, non una serie
  di documenti per ogni istanza;
- dipendenze dirette motivate durante la revisione;
- una vista tematica che risolva tutti i collegamenti senza contraddire
  l’INDICE;
- una prova consolidata capace di eseguire i casi storici della famiglia F3;
- `make docs-check` e `make agent-check` con esito positivo.

Collegamenti di tracciabilità:

- PNT ↔ processo: PNT-0000 e PNT-0015;
- PNT ↔ prima adozione: PNT-0317;
- PNT ↔ prove: `strumenti/verifica-profili-f3-tale.py` e obiettivi di
  compatibilità nel `Makefile`;
- affermazioni ↔ evidenze: `docs/agentic/policy-evidenze.md`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Il consolidamento nasconde dettagli storici | Le PNT e i vettori originari non vengono cancellati |
| Una guida informativa viene scambiata per canone | Avvisi espliciti e rinvio costante all’INDICE |
| La parametrizzazione riduce la copertura | Manifesto dei casi, estremi obbligatori e comandi storici mantenuti compatibili |
| La testa cumulativa non rappresenta tutte le PNT anteriori | Revisione di equivalenza richiesta nella PNT consolidante |
| Le dipendenze minime omettono un presupposto reale | Ogni dipendenza diretta deve essere motivata nella revisione |

## 9. Evoluzione e compatibilità

PNT-0000 e PNT-0015 restano in vigore. Questa proposta non rinumera documenti
né cambia i valori ammessi per `stato` e `tipo`. Gli strumenti che leggono il
metadati iniziali non richiedono nuovi campi obbligatori.

Le PNT future dovranno preferire specifiche parametriche. Le famiglie storiche
potranno essere consolidate una alla volta, solo quando una nuova proposta
completa e verificabile giustifichi la sostituzione della relativa testa.

## 10. Profili

La proposta riguarda il processo normativo di tutti i profili TALE. Non cambia
direttamente alcun profilo linguistico o di piattaforma.

## 11. Domande aperte

1. Se una futura revisione di PNT-0000 debba ammettere una lista nel campo
   `sostituisce`; la presente proposta evita di richiederlo.
2. Se i documenti storici sostituiti debbano ricevere in futuro una vista
   d’archivio generata, senza modificarne i percorsi.

## 12. Riferimenti

- [PNT-0000](PNT-0000-processo.md)
- [PNT-0015](PNT-0015-evoluzione-governo-pnt.md)
- [PNT-0317](PNT-0317-profilo-aritmetico-talec-consolidato.md)
- [Panoramica normativa](../PANORAMICA.md)
- [Policy evidenze](../../agentic/policy-evidenze.md)

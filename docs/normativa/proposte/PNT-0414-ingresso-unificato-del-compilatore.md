---
pnt: 0414
titolo: "Ingresso unificato del compilatore"
stato: Bozza
tipo: Standard
creata: 2026-08-31
aggiornata: 2026-08-31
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
  - 0318
  - 0350
  - 0412
  - 0413
grado: G2
---

# PNT-0414 — Ingresso unificato del compilatore

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0414 |
| Titolo | Ingresso unificato del compilatore |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-31 / 2026-08-31 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005, PNT-0007, PNT-0013, PNT-0318…0358, PNT-0412, PNT-0413 |
| Grado | G2 |
| Stato attuativo | Candidato attuato: un file sorgente, nessun profilo pubblico, parte anteriore Seed unificata e catena fino al Mach-O |

## 2. Abstract

La proposta fonde i precedenti ingressi pubblici per profilo in un solo
comando `talec sorgente.tale -o programma`. La parte anteriore Seed determina
in modo riproducibile la forma minima già supportata, produce RIM1 oppure una
diagnostica TFD1 e non riceve dal coordinatore alcun numero o nome di profilo.
Non vengono aggiunti profili, firme TALE-0, numeri RIM1 o costrutti del
linguaggio.

## 3. Motivazione

### 3.1 Problema

PNT-0412 e PNT-0413 rendono invocabili quindici percorsi, ma chiedono alla
persona di conoscere un dettaglio di rappresentazione e di scegliere
`--profilo`. Questa interfaccia trasferisce al chiamante una decisione che
appartiene alla parte anteriore del compilatore e fa apparire quindici piccoli
compilatori dove deve esistere un solo `talec`.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Nessuna sintassi nuova; tutti i file esterni già dimostrati diventano ingressi dello stesso comando |
| Nuova proprietà del compilatore | La selezione della forma minima sufficiente è deterministica, interna a Seed e non configurabile dal coordinatore |
| Avvicinamento a `talec` in TALE | Il confine operativo assomiglia a un compilatore reale: riceve sorgente e percorso d'uscita, non una descrizione del proprio analizzatore |

### 3.2 Perché nella catena degli strumenti

La scelta della rappresentazione semantica dipende dal programma analizzato.
Deve quindi avvenire nella parte anteriore Seed, accanto a sintassi, tipi e
diagnostiche. Il coordinatore ospitante deve limitarsi a trasportare byte,
invocare i due stadi e materializzare gli artefatti.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare `--profilo` con un valore predefinito | Continua a esporre l'architettura interna e può interpretare lo stesso sorgente in modo diverso; respinta |
| Aggiungere un sedicesimo profilo «generale» | Prosegue la frammentazione e cambia i formati senza rendere componibili le capacità; respinta |
| Riconoscere il profilo in Python | Sposta semantica nella base fidata ospitante e viola il confine di prodotto; respinta |
| Provare le forme già normate in Seed e scegliere la minima sufficiente | Non aggiunge formato né sintassi, è deterministica e rimuove la scelta pubblica; adottata |

## 5. Specifica / soluzione

### 5.1 Interfaccia unica

L'interfaccia candidata è:

```text
talec sorgente.tale -o programma
```

Sono ammessi `--conserva-ri PERCORSO` per osservare il confine RIM1 e
`--pre-firma` per conservare il Mach-O deterministico. L'opzione `--profilo`
non appartiene all'interfaccia e deve essere rifiutata senza creare uscite.

La parte anteriore del prodotto espone un solo ingresso:

```text
TalecRiParteAnterioreUnificataEsterna(
  testo: Elenco[Byte], dim: Naturale64
)
```

Il suo risultato è RIM1 valida oppure TFD1. Il coordinatore non analizza il
sorgente e non passa informazioni semantiche aggiuntive.

### 5.2 Regola deterministica

Le forme TALE-0 già esistenti vengono tentate nel seguente ordine di capacità
minima sufficiente:

```text
T0F1, T0V1, T0S1, T0C1, T0I1, T0D1, T0A1, T0P1,
T0M1, T0R1, T0B1, T0Q1, T0L1, T0N1, T0W1
```

La prima analisi valida viene tradotta e validata come RIM1. Questa regola
risolve in modo stabile le sovrapposizioni: un programma di sole funzioni,
per esempio, resta `T0F1` anche se analizzatori successivi saprebbero
accettarlo. I numeri RIM1 `0…14` rimangono discriminanti del formato storico,
non opzioni del linguaggio o del comando.

Se nessuna forma accetta il sorgente, TFD1 deriva dall'analisi che ha raggiunto
l'offset più avanzato; a parità di offset prevale la prima forma dell'ordine.
PNT-0417 aggiorna a valle questa regola per la grammatica scalare: una diagnosi
semantica specifica prevale sul solo rifiuto sintattico generico di un ripiego.

### 5.3 Confini e prodotti

Il prodotto riproducibile della parte anteriore è
`src/seed/talec-parte-anteriore.seedbc.bin`. Il secondo stadio resta
`TalecRiEstesaBackendE2E`: valida RIM1 prima di produrre TALO e Mach-O. Restano
vigenti i limiti candidati di 2.048 byte per il sorgente, 4.096 byte per RIM1
e 65.536 byte per ciascun programma seedbc.

Gli ingressi espliciti di PNT-0412/0413 restano soltanto come riferimenti di
regressione mentre le Bozze sono discusse; non sono usati dal comando `talec`.

## 6. Proprietà

### 6.1 Proprietà garantite

- esiste un solo comando sorgente → eseguibile per tutte le classi già
  attuate;
- nessun profilo viene scelto o trasportato dall'ambiente ospite;
- selezione, analisi, traduzione e diagnostica avvengono in Seed;
- stesso sorgente significa stessa RIM1 e stesso Mach-O pre-firma;
- un ingresso invalido non produce uscite parziali pubblicate;
- non viene introdotto alcun nuovo numero di profilo.

### 6.2 Proprietà non garantite

La proposta fonde il punto d'ingresso, non pretende ancora che costrutti
appartenenti a forme TALE-0 incompatibili possano essere combinati
arbitrariamente nello stesso modulo. Non porta i moduli separati nella stessa
invocazione, non elimina Python dalla sola orchestrazione e non modifica il
canone Accettato di RIM1.

## 7. Verifica

La conformità richiede:

1. i quindici sorgenti esterni esistenti attraversano lo stesso ingresso Seed;
2. ogni RIM1 coincide byte per byte col precedente percorso diretto minimo;
3. le quindici uscite Mach-O misurano 20.480 byte e terminano con stato 42;
4. una variante valida produce stato 43;
5. sorgente illecito produce TFD1 posizionata;
6. `--profilo` viene rifiutato dal comando senza creare il file d'uscita;
7. l'artefatto unificato è riproducibile e resta sotto `FILE_CAP` anche con
   2.048 byte di sorgente incorporato;
8. i prodotti e i golden Accettati di PNT-0350…0358 restano byte-identici.

Collegamenti minimi: questa PNT ↔ `TalecRiParteAnterioreUnificataEsterna` ↔
`emit_talec_parte_anteriore` ↔ `strumenti/talec.py` ↔
`strumenti/verifica-ri-minima-tale.py` /
`strumenti/prova-talec-ri-minima-vm.py`.

### 7.1 Evidenza attuativa

Evidenza eseguita il 2026-08-31 su Apple Silicon:

| Confine | Esito riproducibile |
| --- | --- |
| Parte anteriore unificata | 56.593 byte; SHA-256 `136538d5085af81036f08f821f95cb24719c63028b16671bf2638fbc9f0c5044` |
| Sorgente massimo | 2.048 byte → programma seedbc da 63.549 byte; 2.049 byte rifiutati |
| Classi sorgente | quindici file → RIM1 da 129…462 byte, identiche ai percorsi diretti |
| Parte posteriore | RIM1 validate → quindici Mach-O da 20.480 byte |
| Interfaccia | `talec file.tale -o programma`; `--profilo` rifiutato |
| Compatibilità | nessuna modifica ai quattro prodotti RIM1 Accettati e nessun nuovo numero RIM1 |

Comandi riproducibili:

```text
make verifica-ri-minima-tale
make verifica-talec-seedbc
make prova-talec-ri-minima-vm
make compila SORGENTE=docs/normativa/vettori/doppio-prestito/somma-estremi.tale USCITA=build/prestiti
```

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Chiamare «linguaggio unificato» una sola selezione automatica | Limite dichiarato in §6.2; le combinazioni nuove richiederanno una forma davvero componibile |
| Cambiare RIM1 Accettata di fatto | I numeri e i validatori Accettati restano invariati e coperti da golden |
| Diagnostica instabile su errori accettabili da più analizzatori | Ordine e regola dell'offset fissati in §5.2 |
| Semantica nascosta in Python | L'ambiente ospite passa soltanto il sorgente e invoca l'ingresso Seed unico |

PNT-0414 dipende dalle Bozze PNT-0412/0413 soltanto per il percorso operativo
candidato. Non ne eleva lo stato e non modifica PNT Accettate.

## 9. Evoluzione e compatibilità

Il comando candidato precedente `talec-rim1.py` e `make compila-rim1` vengono
sostituiti da `talec.py` e `make compila`; non erano interfacce Accettate.
PNT-0415 propone il primo incremento di composizione nello stesso comando e fa
convergere una classe con funzioni, chiamate, legami, calcoli e risultati
composti su RIG1. La generalizzazione delle altre capacità deve continuare
senza aggiungere altri profili.

## 10. Profili

Non viene definito alcun nuovo profilo. La proposta si applica al percorso
candidato Apple Silicon/AArch64/Mach-O e rende non pubblica la selezione dei
sottoinsiemi storici già codificati in TALE-0/RIM1.

## 11. Domande aperte

1. Estensione della RIG1 componibile di PNT-0415 a controllo, dati e memoria
   senza riusare ambiguamente un profilo storico.
2. Integrazione di moduli, TALI e TALP nello stesso comando.
3. Riduzione ulteriore dell'orchestrazione ospitante.

## 12. Riferimenti

PNT-0001 §§40, 50.5; PNT-0005; PNT-0007; PNT-0013; PNT-0318…0358;
PNT-0412; PNT-0413; PNT-0415;
[`policy-evidenze.md`](../../agentic/policy-evidenze.md).

---
pnt: 0382
titolo: "Due parametri e legame immutabile nel prodotto"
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
  - 0381
grado: G2
---

# PNT-0382 — Due parametri e legame immutabile nel prodotto

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0382 |
| Titolo | Due parametri e legame immutabile nel prodotto |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-25 / 2026-08-25 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369, PNT-0381 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e provato fino al Mach-O nativo; non estende il canone Accettato né TALE-Seed |

## 2. Abstract

La proposta estende il percorso diretto candidato a una procedura ausiliaria con
due parametri `Intero`. Un legame immutabile locale deriva da entrambi, un
prodotto binario usa il legame e i parametri, e `principale` chiama la procedura
con due argomenti. T0Z1 e RIG1 possiedono già le codifiche e la convenzione di
chiamata necessarie: la proposta rende osservabile il loro uso coordinato senza
aggiungere formati, istruzioni o regole ABI.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Procedure ausiliarie binarie che combinano due ingressi distinti con un risultato intermedio nominato prima di costruire un valore strutturato |
| Proprietà del compilatore | Risoluzione e trasporto indipendente delle due posizioni parametriche attraverso chiamata, T0Z1, RIG1 e ABI |
| Avvicinamento a `talec` in TALE | Permette a una fase di combinare due dati d'ingresso, modello minimo per funzioni di trasformazione con valore e configurazione separati |

La seconda posizione non è una semplice soglia interna: arità della firma,
numero e ordine degli argomenti sono proprietà osservabili ai confini centrali e
nella convenzione di chiamata. Serve quindi una proposta dedicata.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Continuare a incorporare il secondo valore nel sorgente della procedura | Non prova la seconda posizione della firma né il passaggio dell'argomento; respinta |
| Aggiungere insieme un secondo parametro e più legami locali | Confonderebbe il difetto di trasporto parametrico con quello di ambiente lessicale; rinviata |
| Rendere libero il numero di parametri | Richiede un contratto generale di risorse e amplia inutilmente il profilo candidato; rinviata |
| Aggiungere esattamente il secondo parametro al profilo PNT-0381 | È il minimo incremento che attraversa tutti i confini esistenti; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il documento contiene esattamente due procedure, nell'ordine seguente:

1. una procedura ausiliaria senza effetti, con un nome diverso da
   `principale`, due parametri `Intero` distinti e risultato `Intero`;
2. la procedura `principale`, nullaria, senza effetti e con risultato `Intero`.

Il corpo della procedura ausiliaria contiene, nell'ordine:

1. una dichiarazione immutabile `Intero`, il cui inizializzatore puro legge
   entrambi i parametri;
2. una dichiarazione immutabile `Vettore` inizializzata da
   `vettore(e0, e1)`;
3. un unico accesso statico totalizzato al vettore.

Le componenti `e0` ed `e1`, considerate insieme, leggono il legame scalare e
entrambi i parametri. Sono ammessi letterali, parentesi e gli operatori
controllati `più`, `meno`, `per`. Il corpo di `principale` restituisce il
risultato di una sola chiamata alla procedura ausiliaria con due letterali
`Intero` rappresentabili su sedici bit senza segno.

Non sono ammessi nomi duplicati, auto-riferimenti, riferimenti in avanti, un
terzo parametro, un secondo legame scalare, una terza procedura, chiamate
annidate, effetti, indice calcolato, ripiego calcolato o riuso del prodotto.

### 5.2 Semantica

Gli argomenti inizializzano i parametri in ordine lessicale. L'inizializzatore
scalare è valutato una sola volta e legge entrambe le posizioni parametriche; le
componenti sono poi valutate da sinistra a destra. Parametri e legami locali
appartengono ad ambienti distinti e nessun indice può essere risolto nell'altro
ambiente.

### 5.3 Confini centrali

La T0Z1 contiene due record di procedura. Il primo dichiara arità due e usa i
nodi esistenti di riferimento a parametro, legame, prodotto e proiezione; il
secondo dichiara arità zero e usa il nodo esistente di chiamata con due
argomenti. L'abbassamento RIG1 riceve e conserva separatamente i parametri zero
e uno, verifica la corrispondenza tra firma e chiamata e mantiene il legame nel
proprio ambiente locale. Non introduce tag, istruzioni, formati, rilocazioni o
regole ABI nuovi.

### 5.4 Compatibilità

TALE-Seed, T0Z1, RIG1, TALO, Mach-O e la convenzione di chiamata esistente non
cambiano. I profili diretti precedenti e gli ingressi storici T0A1/T0D1 restano
invariati. La capacità è confinata al nuovo ingresso diretto candidato.

## 6. Proprietà

### 6.1 Proprietà garantite

- determinismo byte per byte degli artefatti prodotti;
- ordine lessicale dei due parametri preservato fino all'ABI;
- distinzione tra i due parametri e l'ambiente dei legami locali;
- valutazione singola dell'inizializzatore scalare;
- arità della chiamata verificata prima dell'abbassamento;
- rifiuto totale degli ingressi sintatticamente validi ma fuori profilo.

### 6.2 Proprietà non garantite

La proposta non definisce procedure variadiche, ricorsione, chiamate annidate,
più di due argomenti, più legami scalari, effetti, prodotti riusati, indici
dinamici o un contratto generale di risorse per firme senza limite.

## 7. Verifica

Il vettore `vettori/aggregati/calcolo-con-due-parametri.tale` deve attraversare:

```text
TALE → T0Z1 → RIG1 → TALO → Mach-O → uscita 42
```

La verifica deve dimostrare:

1. coincidenza byte per byte tra macchina Seed e oracoli per T0Z1, RIG1, TALO
   e Mach-O;
2. presenza nella RIG1 di due ricezioni parametriche distinte, calcolo singolo
   del legame, costruzione/proiezione del prodotto, chiamata binaria e ritorno;
3. esecuzione nativa con stato 42;
4. rifiuto di sorgenti con arità, ordine, nomi, usi o corpo fuori profilo;
5. rifiuto di corruzioni T0Z1 che alterano un indice o un tipo di parametro,
   l'indice locale, l'arità dichiarata o il numero degli argomenti; l'ordine
   degli argomenti è provato dalla coincidenza con l'oracolo e dall'esito nativo
   non simmetrico.

I collegamenti riproducibili PNT↔codice↔prove e le misure degli artefatti sono
registrati secondo `docs/agentic/policy-evidenze.md`.

L'attuazione candidata produce le seguenti evidenze riproducibili:

| Confine | Misura / risultato |
| --- | --- |
| Sorgente TALE | 288 byte |
| T0Z1 diretta | 191 byte, byte-identica all'oracolo |
| RIG1 | 159 byte, byte-identica all'oracolo |
| TALO | 436 byte, byte-identico all'oracolo |
| Mach-O pre-firma | 20.480 byte, byte-identico all'oracolo |
| Esecuzione nativa | stato 42 |
| Frontend Seed transitorio | 64.023 byte dopo la generalizzazione condivisa PNT-0386, entro il limite di 65.536 byte |

`make verifica-tale0-semantica-seed` prova il profilo insieme a quarantuno
forme T0Z1 e rifiuta undici variazioni sorgente e cinque corruzioni T0Z1
dedicate; `make verifica-rig1-seed` confronta ogni confine binario e comprende
quarantuno ingressi T0Z1 ostili condivisi. `make prova-talec-rig1-vm` esegue sulla
macchina Seed il percorso diretto completo fino al Mach-O firmato ad hoc. Il
vettore usa valori e impieghi non simmetrici: `calcola(17, 8)` restituisce 42,
mentre lo scambio o l'alias delle posizioni cambia il risultato.

## 8. Rischi e interazioni

PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369, PNT-0381 e questa
proposta restano Bozze. Il rischio principale è aliasare le due posizioni nella
cache parametrica oppure invertirle nella chiamata; le prove devono usare valori
e impieghi distinguibili, non soltanto controllare l'arità.

## 9. Evoluzione e compatibilità

Un incremento successivo può aggiungere più legami dipendenti o generalizzare
le firme senza cambiare il significato dei casi qui definiti, ma deve precisare
separatamente il contratto di risorsa se modifica un limite osservabile. Le
codifiche esistenti sono già sufficienti e non richiedono migrazione.

## 10. Profili

Due procedure; ausiliaria binaria `(Intero, Intero) → Intero`; `principale`
nullaria; un legame `Intero`; un vettore binario locale; componenti aritmetiche
pure che usano i due parametri e il legame; accesso monouso statico; ripiego
letterale; una chiamata con due argomenti letterali.

## 11. Domande aperte

1. Composizione di due parametri con più legami immutabili dipendenti.
2. Generalizzazione a firme limitate da un contratto di risorse esplicito.
3. Composizione con chiamate annidate o ricorsive.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366,
PNT-0369, PNT-0381 e questa proposta (Bozze);
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.

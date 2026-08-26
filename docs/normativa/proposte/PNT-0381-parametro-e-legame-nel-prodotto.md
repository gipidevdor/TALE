---
pnt: 0381
titolo: "Parametro e legame immutabile nel prodotto"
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
  - 0380
grado: G2
---

# PNT-0381 — Parametro e legame immutabile nel prodotto

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0381 |
| Titolo | Parametro e legame immutabile nel prodotto |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-25 / 2026-08-25 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369, PNT-0380 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e provato fino al Mach-O nativo; non estende il canone Accettato né TALE-Seed |

## 2. Abstract

La proposta compone per la prima volta, nel percorso diretto candidato, un
parametro `Intero` di procedura con una dichiarazione immutabile scalare e un
prodotto binario locale. Una procedura `principale` nullaria chiama la procedura
ausiliaria; la T0Z1 conserva parametro, legame, prodotto e chiamata, mentre la
RIG1 li trasforma senza nuove codifiche, istruzioni o convenzioni di chiamata.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Procedure ausiliarie che combinano ingressi e risultati intermedi nominati prima di costruire un valore strutturato |
| Proprietà del compilatore | Risoluzione coordinata di parametro e ambiente lessicale locale lungo chiamata, T0Z1 e RIG1 |
| Avvicinamento a `talec` in TALE | Permette a una fase del compilatore di ricevere un dato, derivarne un valore e assemblare una struttura senza incorporare il dato nel sorgente |

La capacità appartiene alla parte anteriore del compilatore e ai confini
centrali: rende osservabili arità, riferimenti e chiamata, quindi non può essere
introdotta soltanto come dettaglio attuativo di PNT-0380.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Sostituire il parametro con il letterale della chiamata | Elimina la proprietà da verificare e non esercita la convenzione di chiamata; respinta |
| Materializzare prima il descrittore storico T0A1 | Reintroduce un passaggio già eliminato dal percorso diretto; respinta |
| Ammettere subito più procedure, più parametri e un numero libero di locali | Allarga insieme sintassi, risorse e spazio di verifica; rinviata |
| Comporre una procedura unaria, un legame e una chiamata nullaria | È il minimo incremento che attraversa tutti i confini esistenti; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il documento contiene esattamente due procedure, nell'ordine seguente:

1. una procedura ausiliaria senza effetti, con un nome diverso da
   `principale`, un solo parametro `Intero` e risultato `Intero`;
2. la procedura `principale`, nullaria, senza effetti e con risultato `Intero`.

Il corpo della procedura ausiliaria contiene, nell'ordine:

1. una dichiarazione immutabile `Intero`, il cui inizializzatore puro legge il
   parametro;
2. una dichiarazione immutabile `Vettore` inizializzata da
   `vettore(e0, e1)`;
3. un unico accesso statico totalizzato al vettore.

Le componenti `e0` ed `e1`, considerate insieme, leggono sia il parametro sia
il legame scalare. Sono ammessi letterali, parentesi e gli operatori controllati
`più`, `meno`, `per`. Il corpo di `principale` restituisce il risultato di una
sola chiamata alla procedura ausiliaria con un letterale `Intero` rappresentabile
su sedici bit senza segno.

Non sono ammessi auto-riferimenti, riferimenti in avanti, un secondo parametro,
un secondo legame scalare, una terza procedura, chiamate annidate, effetti,
indice calcolato, ripiego calcolato o riuso del prodotto.

### 5.2 Semantica

L'argomento della chiamata inizializza il parametro della procedura ausiliaria.
L'inizializzatore scalare è valutato una sola volta e può leggere il parametro;
le componenti sono poi valutate da sinistra a destra e possono leggere entrambi
i valori. Il parametro e il legame locale appartengono ad ambienti distinti:
un indice locale non può risolvere un parametro e viceversa.

### 5.3 Confini centrali

La T0Z1 contiene due record di procedura. Il primo dichiara arità uno e usa i
nodi esistenti di riferimento a parametro, legame, prodotto e proiezione; il
secondo dichiara arità zero e usa il nodo esistente di chiamata con un argomento.
La trasformazione di livello RIG1 associa separatamente il parametro ricevuto e
il valore virtuale dell'inizializzatore locale. Non introduce tag, istruzioni,
formati, rilocazioni o regole ABI nuovi.

### 5.4 Compatibilità

TALE-Seed, T0Z1, RIG1, TALO, Mach-O e la convenzione di chiamata esistente non
cambiano. I profili diretti precedenti e gli ingressi storici T0A1/T0D1 restano
invariati. La capacità è confinata al nuovo ingresso diretto candidato.

## 6. Proprietà

### 6.1 Proprietà garantite

- determinismo byte per byte degli artefatti prodotti;
- distinzione tra ambiente dei parametri e ambiente dei legami locali;
- valutazione singola dell'inizializzatore scalare;
- arità della chiamata verificata prima della trasformazione di livello;
- rifiuto totale degli ingressi sintatticamente validi ma fuori profilo.

### 6.2 Proprietà non garantite

La proposta non definisce procedure variadiche, ricorsione, chiamate annidate,
più argomenti, più legami scalari, effetti, prodotti riusati, indici dinamici o
un contratto generale di risorse per un ambiente sorgente senza limite.

## 7. Verifica

Il vettore `vettori/aggregati/calcolo-con-parametro.tale` deve attraversare:

```text
TALE → T0Z1 → RIG1 → TALO → Mach-O → uscita 42
```

La verifica deve dimostrare:

1. coincidenza byte per byte tra macchina Seed e oracoli per T0Z1, RIG1, TALO
   e Mach-O;
2. presenza nella RIG1 di ricezione del parametro, calcolo singolo del legame,
   costruzione/proiezione del prodotto, chiamata e ritorno;
3. esecuzione nativa con stato 42;
4. rifiuto di sorgenti con arità, ordine, nome, uso o corpo fuori profilo;
5. rifiuto di corruzioni T0Z1 che confondono indice di parametro, indice locale,
   arità dichiarata o numero di argomenti.

I collegamenti riproducibili PNT↔codice↔prove e le misure degli artefatti sono
registrati secondo `docs/agentic/policy-evidenze.md`.

L'attuazione candidata produce le seguenti evidenze riproducibili:

| Confine | Misura / risultato |
| --- | --- |
| Sorgente TALE | 252 byte |
| T0Z1 diretta | 169 byte, byte-identica all'oracolo |
| RIG1 | 151 byte, byte-identica all'oracolo |
| TALO | 420 byte, byte-identico all'oracolo |
| Mach-O pre-firma | 20.480 byte, byte-identico all'oracolo |
| Esecuzione nativa | stato 42 |
| Frontend Seed transitorio | 63.872 byte dopo la generalizzazione condivisa PNT-0386, entro il limite di 65.536 byte |

`make verifica-tale0-semantica-seed` prova il profilo insieme a quarantuno forme
T0Z1 e rifiuta undici variazioni sorgente e quattro corruzioni T0Z1 dedicate;
`make verifica-rig1-seed` confronta ogni confine binario e comprende quarantuno
ingressi T0Z1 ostili condivisi. `make prova-talec-rig1-vm` esegue sulla macchina
Seed il percorso diretto completo fino al Mach-O firmato ad hoc. Le corruzioni
dedicate coprono arità della procedura, indice del parametro, indice locale e
destinazione/arità della chiamata.

## 8. Rischi e interazioni

PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369, PNT-0380 e questa
proposta restano Bozze. Il rischio principale è confondere i due spazi di
indici o perdere il parametro attraversando un legame annidato; le prove devono
ispezionare entrambi gli ambienti e non soltanto il risultato finale.

## 9. Evoluzione e compatibilità

Un incremento successivo può ammettere più parametri o più legami senza cambiare
il significato dei casi qui definiti, ma deve precisare separatamente il
contratto di risorsa se modifica un limite osservabile. Le codifiche esistenti
sono già sufficienti e non richiedono migrazione.

## 10. Profili

Due procedure; ausiliaria unaria `Intero → Intero`; `principale` nullaria; un
legame `Intero`; un vettore binario locale; componenti aritmetiche pure che
usano parametro e legame; accesso monouso statico; ripiego letterale; una
chiamata con argomento letterale.

## 11. Domande aperte

1. Generalizzazione a due parametri e più dichiarazioni immutabili.
2. Composizione con chiamate annidate o ricorsive.
3. Riuso del prodotto parametrico.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366,
PNT-0369, PNT-0380 e questa proposta (Bozze);
`docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.

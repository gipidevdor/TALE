---
pnt: 0388
titolo: "Riuso interprocedurale di un risultato"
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
  - 0387
grado: G2
---

# PNT-0388 — Riuso interprocedurale di un risultato

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0388 |
| Titolo | Riuso interprocedurale di un risultato |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-25 / 2026-08-25 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369, PNT-0387 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e provato secondo §7; resta Bozza |

## 2. Abstract

La proposta estende il percorso diretto candidato di PNT-0387 permettendo al
risultato del primo produttore di alimentare sia il secondo produttore sia il
consumatore binario finale. Il valore viene calcolato una sola volta, nominato
da un legame immutabile e inoltrato a due chiamate distinte.

La capacità riusa riferimenti locali, chiamate e valori virtuali esistenti. Non
aggiunge tag T0Z1/RIG1, tipi, formati, rilocazioni o regole ABI.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Procedure che distribuiscono un risultato intermedio a più passaggi successivi |
| Proprietà del compilatore | Un solo valore prodotto conserva identità e dominanza mentre alimenta due chiamate interprocedurali |
| Avvicinamento a `talec` in TALE | Uno stadio può condividere nodo, contesto o esito validato fra una trasformazione e il consumatore successivo senza ricalcolo |

PNT-0387 distingue due produttori ma li alimenta con letterali indipendenti. Il
nuovo profilo introduce un arco di dipendenza fra i due legami e un ventaglio
del primo risultato verso due destinazioni, rendendo osservabili duplicazione,
ricalcolo, perdita di dominanza e sostituzione con un letterale equivalente.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Usare due volte un risultato nella stessa espressione | Già coperto da PNT-0384; non attraversa due chiamate |
| Ricalcolare il primo produttore per ogni consumatore | Perde identità e lavoro condiviso; respinta |
| Sostituire il riferimento con un letterale dello stesso valore | Conserva il risultato numerico ma non la dipendenza strutturale; respinta |
| Riutilizzare il riferimento locale T0Z1/RIG1 esistente | Conserva i formati e rende verificabile il minimo ventaglio; proposta |

## 5. Specifica / soluzione

### 5.1 Profilo sorgente

Il documento contiene esattamente quattro procedure, nell'ordine seguente:

1. la procedura binaria senza effetti del profilo PNT-0382;
2. una prima procedura unaria pura `Intero → Intero`;
3. una seconda procedura unaria pura `Intero → Intero`, con nome e corpo
   distinti dalla prima;
4. `principale`, nullaria e con risultato `Intero`.

`principale` dichiara esattamente due legami immutabili `Intero`. Il primo è
inizializzato dalla prima procedura con un letterale. Il secondo è inizializzato
dalla seconda procedura usando come unico argomento il riferimento al primo
legame. La chiamata binaria finale riceve, nell'ordine, il primo e il secondo
legame.

Non sono ammessi un letterale o il secondo legame come argomento del secondo
produttore, ricalcolo del primo produttore, inversione o alias degli argomenti
finali, produttori duplicati o con corpi uguali, un terzo legame, una quinta
procedura, arità diverse, ricorsione o effetti.

### 5.2 Semantica

La prima chiamata viene valutata una volta. Il suo risultato inizializza il
legame zero ed è letto una volta dalla seconda chiamata e una volta dalla
chiamata finale. La seconda chiamata inizializza il legame uno. Nessun
consumatore riesegue il primo produttore.

Nel vettore canonico `incrementa(12)` produce 13, `aumenta(primo)` produce 16 e
`calcola(13, 16)` restituisce 42. Sostituire il riferimento con il letterale 13
mantiene il risultato numerico ma deve essere rifiutato dal profilo diretto.

### 5.3 Confini centrali

La T0Z1 contiene quattro record di procedura e due legami locali. Il riferimento
locale zero compare nell'argomento della chiamata al secondo produttore e nel
primo argomento della chiamata finale; il riferimento locale uno compare nel
secondo argomento finale.

L'abbassamento RIG1 produce una sola chiamata al primo produttore. Il valore
virtuale risultante è usato da due istruzioni `chiama` distinte e domina
entrambi gli usi. Il secondo produttore non riceve una nuova costante.

### 5.4 Compatibilità

TALE-Seed, T0Z1, RIG1, TALO, Mach-O e la convenzione di chiamata esistente non
cambiano. L'ingresso deve restare isolato dai prodotti transitori PNT-0381…0387.

## 6. Proprietà

### 6.1 Proprietà garantite

- determinismo byte per byte degli artefatti prodotti;
- una sola valutazione del primo produttore;
- due usi interprocedurali dello stesso riferimento locale e valore virtuale;
- ordine di valutazione e dominanza verificabili;
- procedure, corpi, destinazioni e legami distinti;
- verifica di nomi, tipi, arità, quantità e riferimenti prima dell'abbassamento;
- conservazione del risultato 42 fino all'esecuzione nativa;
- rifiuto totale delle forme sintatticamente valide ma fuori profilo.

### 6.2 Proprietà non garantite

La proposta non definisce un numero generale di consumatori, grafi con
diramazioni condizionali, effetti, ricorsione, mutabilità, provenienza
autenticata nelle diagnostiche o un contratto generale di risorse per il grafo
dei valori.

## 7. Verifica

Il vettore `vettori/aggregati/riuso-risultato-fra-procedure.tale` deve
attraversare:

```text
TALE → T0Z1 → RIG1 → TALO → Mach-O → uscita 42
```

La verifica deve dimostrare:

1. coincidenza byte per byte fra macchina Seed e oracoli per T0Z1, RIG1, TALO
   e Mach-O;
2. quattro record T0Z1, due legami e due occorrenze del riferimento locale zero;
3. assenza di una costante prima della seconda chiamata nella RIG1;
4. riuso dello stesso valore virtuale nella seconda e nella terza chiamata;
5. una sola chiamata al primo produttore e uscita RI/nativa 42;
6. rifiuto della sostituzione con letterale, del ricalcolo, di alias,
   inversioni, corpi uguali, arità, quantità e riferimenti fuori profilo;
7. rifiuto di corruzioni T0Z1 su destinazioni, indici locali, argomenti,
   dimensioni e ordine dei legami.

Evidenza eseguita il 2026-08-25:

| Confine | Misura / esito |
| --- | --- |
| Sorgente canonico | 546 byte |
| T0Z1 diretta | 352 byte, byte-identica all'oracolo |
| RIG1 | 294 byte, round-trip canonico e byte-identica all'oracolo |
| TALO | 671 byte, byte-identico all'oracolo |
| Mach-O pre-firma | 20.480 byte, byte-identico all'oracolo |
| Esecuzione RI / nativa | 42 / 42 |
| Prodotto seedbc transitorio dedicato | 56.158 byte; margine 9.378 su 65.536 |

Il percorso dedicato accetta il vettore canonico e una variante testuale e
rifiuta 18 sorgenti fuori profilo e sette corruzioni T0Z1 specifiche. La suite
condivisa raggiunge 43 forme T0Z1, quattordici prodotti diretti, quindici
varianti, 175 controlli sorgente/storici e 62 T0Z1 ostili; l'abbassatore RIG1
rifiuta 55 T0Z1 ostili. L'oracolo generale verifica 59 positivi e 61 negativi.

Comandi riproducibili:

```text
python3 strumenti/verifica-funzioni-tale.py
python3 strumenti/verifica-nucleo-semantico-tale.py --run
python3 strumenti/verifica-tale0-semantica-seed.py
python3 strumenti/verifica-rig1-seed.py
python3 strumenti/prova-talec-rig1-vm.py
```

## 8. Rischi e interazioni

PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366, PNT-0369, PNT-0387 e questa
proposta restano Bozze. PNT-0384 resta ortogonale perché riusa un risultato due
volte nella stessa somma locale, senza un secondo consumatore procedurale.

Il profilo deve distinguere dipendenza strutturale ed equivalenza numerica: un
letterale 13 non sostituisce il riferimento al risultato che casualmente vale
13 nel vettore canonico.

## 9. Evoluzione e compatibilità

Un incremento successivo può introdurre due consumatori finali distinti,
ventagli più ampi, provenienza diagnostica autenticata o un contratto generale
per il grafo dei valori. Nessuno di questi casi è implicato dalla proposta.

## 10. Profili

Quattro procedure: consumatrice binaria `(Intero, Intero) → Intero`; due
procedure unarie distinte `(Intero) → Intero`; `principale` nullaria; due legami
`Intero`, con il secondo dipendente dal primo; riuso del primo presso la seconda
procedura e il consumatore binario.

## 11. Domande aperte

1. Più di due consumatori dello stesso risultato.
2. Due consumatori finali distinti e ricomposizione dei loro risultati.
3. Provenienza autenticata e contratto generale di risorse del grafo.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0318, PNT-0319, PNT-0324, PNT-0365, PNT-0366,
PNT-0369, PNT-0387 e questa proposta (Bozze); PNT-0384 (Bozza, interazione
ortogonale); `docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md`;
`docs/agentic/policy-evidenze.md`.

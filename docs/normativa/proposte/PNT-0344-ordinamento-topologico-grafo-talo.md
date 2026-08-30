---
pnt: 0344
titolo: "Ordinamento topologico deterministico del grafo TALO"
stato: Accettata
tipo: Standard
creata: 2026-08-13
aggiornata: 2026-08-30
autori:
  - Giacomo Picchiarelli
discussione: "https://github.com/gpicchiarelli/TALE/issues/353"
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0002
  - 0005
  - 0013
  - 0343
grado: G2
---

# PNT-0344 — Ordinamento topologico deterministico del grafo TALO

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0344 |
| Titolo | Ordinamento topologico deterministico del grafo TALO |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-13 / 2026-08-30 |
| Discussione | [#353](https://github.com/gpicchiarelli/TALE/issues/353) |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0005, PNT-0013, PNT-0343 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed: piano topologico stabile, cicli rifiutati, VM → uscita 42 |

## 2. Abstract

La proposta costruisce un piano di collegamento deterministico da quattro
oggetti TALO senza catalogo di nomi incorporato. Ogni importo deve risolversi
in una sola definizione; i nodi pronti sono estratti in ordine lessicografico
della rispettiva definizione. Se non esiste un nodo pronto prima del consumo
completo, il grafo è rifiutato come ciclico.

## 3. Motivazione

### 3.1 Problema

PNT-0343 ricava il diamante dai metadati, ma riconosce quattro nomi e quattro
ruoli prestabiliti. Non costruisce un ordinamento topologico, non definisce uno
spareggio stabile fra rami pronti e non distingue esplicitamente un ciclo da
un catalogo sconosciuto.

### 3.2 Perché nella catena degli strumenti

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Grafi aciclici di quattro unità, ciascuna con una definizione pubblica e importi risolti univocamente, diventano pianificabili indipendentemente dai nomi storici |
| Nuova proprietà del compilatore | Il linker costruisce adiacenze, applica un ordinamento topologico stabile e rileva stalli ciclici |
| Avanzamento verso `talec` in TALE | Sostituisce il catalogo dei ruoli con un algoritmo di grafo espresso nel prodotto Seed, avvicinando il collegatore generalizzabile richiesto dalla compilazione separata |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare il catalogo `_incrementa`/`_duevolte`/`_trevolte`/`_inizio` | Non pianifica grafi rinominati |
| Usare l'ordine d'ingresso come spareggio | Rende il piano dipendente dal contenitore |
| Accettare la prima definizione per un importo ambiguo | Nasconde una violazione di unicità e rende fragile il risultato |
| Ordinamento topologico con spareggio lessicografico | Deterministico, verificabile e indipendente dalla posizione |

## 5. Specifica / soluzione

Il profilo riceve esattamente quattro TALO. Ciascun oggetto deve superare la
validazione dei metadati di PNT-0343 e rispettare inoltre questi vincoli:

- ogni nome di simbolo è non vuoto, delimitato da NUL e interno a `STRINGHE`;
- ogni record è un importo o una definizione secondo legame e indice di sezione;
- ciascun oggetto contiene esattamente una definizione;
- le quattro definizioni hanno nomi distinti;
- ogni importo coincide con esattamente una delle quattro definizioni.

Esiste un arco dal fornitore all'importatore per ogni importo risolto. Il piano
è costruito per quattro passi. A ogni passo sono pronti i nodi non ancora
emessi i cui fornitori sono già emessi. Fra più nodi pronti viene scelto quello
con nome di definizione lessicograficamente minore, confrontando byte senza
segno fino al NUL. Se nessun nodo è pronto, il piano è invalido per ciclo.

Il risultato interno ha cinque byte: stato `1` seguito dai quattro indici
d'ingresso in ordine topologico; in caso di errore restituisce cinque zeri.
Questa codifica è interna al candidato e non modifica TALO, TALI o TALP.

Il collegamento eseguibile applica il piano al profilo chiuso del diamante e
mantiene la validazione integrale degli oggetti. Il pianificatore è generale
rispetto ai nomi e alle adiacenze entro i vincoli sopra; l'emissione Mach-O non
è ancora generale rispetto a nuovi grafi.

## 6. Proprietà

### 6.1 Proprietà garantite

- Il piano è indipendente dall'ordine dei quattro ingressi.
- Rinomine coerenti non richiedono un catalogo incorporato.
- Lo spareggio fra nodi pronti è deterministico.
- Importi assenti o ambigui, definizioni duplicate e cicli sono rifiutati.
- Ogni lettura di nome avviene dopo la validazione dei relativi limiti.
- Per il diamante canonico, il Mach-O resta byte-identico e termina con 42.

### 6.2 Proprietà non garantite

Non sono definiti quantità diversa da quattro, più definizioni per oggetto,
simboli deboli, visibilità, versionamento, archivi, caricamento incrementale,
diagnostiche testuali pubbliche o emissione generale di nuovi layout Mach-O.

## 7. Verifica

1. Cinque permutazioni rappresentative producono il medesimo ordine logico.
2. Una rinomina coerente che inverte l'ordine lessicografico dei due rami
   pronti inverte soltanto lo spareggio corrispondente.
3. Un'auto-dipendenza con CRC ricalcolato è rifiutata come ciclo.
4. Un importo rinominato senza definizione corrispondente è rifiutato.
5. Il SeedBC coincide byte per byte con il golden ed è sotto `FILE_CAP`.
6. Sulla Seed VM il profilo canonico produce 20.480 byte e termina con stato 42.

Collegamenti: prodotto ↔ `src/seed/taleld-ordinamento-topologico.seed`;
oracolo ↔ `strumenti/verifica-ordinamento-topologico-tale.py`; VM ↔
`strumenti/prova-taleld-ordinamento-topologico-vm.py`.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Piano dipendente dalla permutazione | Spareggio sul nome della definizione, non sull'indice d'ingresso |
| Nome ostile o non terminato | Validazione completa prima di confronti e risoluzione |
| Definizione multipla | Conteggio esatto per oggetto e unicità globale |
| Stallo confuso con input incompleto | Risoluzione totale degli importi prima dell'ordinamento; lo stallo residuo è ciclico |
| Pianificatore più generale dell'emettitore | Confine dichiarato e validazione integrale del diamante prima dell'emissione |
| Confondere profilo moduli e canone aritmetico | Target dedicati; stato Accettata nell'indice |

## 9. Evoluzione e compatibilità

TALO, TALI, TALP e gli ingressi precedenti restano invariati. Una proposta
successiva può rendere parametrico il numero di nodi e sostituire l'emettitore
chiuso con layout e rilocazioni derivati dal piano, preservando la regola di
spareggio qui proposta o versionandola esplicitamente.

## 10. Profili

Profilo prodotto dell'ordinamento topologico del grafo TALO; distinto dal profilo aritmetico F2–F3km e dal nucleo `talec-funzioni*`.

## 11. Domande aperte

Restano aperti conteggio parametrico, più definizioni per oggetto, formato
pubblico del piano, diagnostiche distinte e collegamento generale del risultato.

## 12. Riferimenti

PNT-0000; PNT-0001 §§14, 40, 50.5, 50.7; PNT-0002; PNT-0005; PNT-0013;
PNT-0339; PNT-0340; PNT-0343; `docs/agentic/policy-evidenze.md`.

---
pnt: 0343
titolo: "Grafo di collegamento derivato dai metadati TALO"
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
  - 0333
  - 0339
  - 0340
grado: G2
---

# PNT-0343 — Grafo di collegamento derivato dai metadati TALO

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0343 |
| Titolo | Grafo di collegamento derivato dai metadati TALO |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-13 / 2026-08-30 |
| Discussione | [#353](https://github.com/gpicchiarelli/TALE/issues/353) |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0005, PNT-0013, PNT-0333, PNT-0339, PNT-0340 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed: metadati TALO → ruoli/grafo diamante → Mach-O → uscita 42 |

## 2. Abstract

La proposta separa il piano di collegamento dall'identità binaria completa
degli oggetti. Il linker legge le sezioni `SIMBOLI` e `STRINGHE` di quattro
TALO validati, ricava importi e definizioni del diamante candidato, normalizza
i ruoli e conserva la validazione integrale prima di produrre il Mach-O.

## 3. Motivazione

### 3.1 Problema

PNT-0340 rende irrilevante l'ordine d'ingresso, ma riconosce i ruoli mediante
dimensione e uguaglianza dell'intero oggetto. Il piano resta quindi incorporato
nel linker e non è dedotto dalle dipendenze dichiarate dal formato TALO.

### 3.2 Perché nella catena degli strumenti

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Lo stesso diamante di quattro unità è collegabile quando gli oggetti arrivano in ordine arbitrario e i ruoli sono ricavati dalle dipendenze dichiarate |
| Nuova proprietà del compilatore | Il linker interpreta in modo delimitato simboli e stringhe, distingue importi/definizioni e costruisce un piano separato dalla verifica di autenticità |
| Avanzamento verso `talec` in TALE | Introduce nel prodotto TALE la prima analisi esplicita di un grafo a partire da metadati oggetto, prerequisito per la compilazione separata generale |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Continuare a confrontare oggetti completi | Deterministico ma non generalizza il piano |
| Fidarsi dei soli nomi senza validare TALO | Espone letture fuori limite e accetta oggetti corrotti |
| Collegare qualunque grafo | Anticipa ordinamento, cicli e diagnostiche non ancora attuati |
| Derivare il diamante chiuso e mantenere il validatore finale | Incremento minimo, osservabile e verificabile |

## 5. Specifica / soluzione

Prima di leggere record variabili, il candidato valida intestazione comune,
impronta, tabella dei descrittori e presenza unica delle sezioni di tipo `2`
(`SIMBOLI`) e `4` (`STRINGHE`). La dimensione di `SIMBOLI` deve essere un
multiplo non nullo di 24 byte; `STRINGHE` deve iniziare con NUL, essere non
vuota e terminare esattamente con l'oggetto.

Ogni record simbolo TALO v1 è interpretato come:

| Offset nel record | Dimensione | Campo |
| ---: | ---: | --- |
| 0 | 4 | indice del nome in `STRINGHE` |
| 4 | 4 | indice di sezione, oppure `0xffffffff` per un importo |
| 8 | 8 | valore |
| 16 | 4 | legame |
| 20 | 4 | tipo |

Il nome deve essere interamente compreso nella tabella e seguito da NUL. Ai
fini del piano, un importo ha sezione `0xffffffff` e legame `3`; una definizione
ha sezione diversa da `0xffffffff` e legame `2`.

Il profilo chiuso riconosce esattamente questi ruoli:

| Ruolo | Simboli richiesti |
| --- | --- |
| `algebra` | definisce `_incrementa` |
| `matematica` | importa `_incrementa`, definisce `_duevolte` |
| `calcolo` | importa `_incrementa`, definisce `_trevolte` |
| `principale` | importa `_duevolte` e `_trevolte`, definisce `_inizio` |

Ogni ruolo deve comparire una volta. Dopo la normalizzazione, il linker
canonico di PNT-0339 valida ancora dimensione e contenuto completi dei quattro
oggetti. I metadati determinano il piano, ma non sostituiscono l'autenticazione
attuativa dell'ingresso.

## 6. Proprietà

### 6.1 Proprietà garantite

- Il riconoscimento dei ruoli dipende da nomi, importi e definizioni TALO.
- Tutte le letture variabili sono precedute da controlli di delimitazione.
- L'ordine dei quattro oggetti resta irrilevante.
- Ruoli duplicati, metadati malformati e insiemi incompleti sono rifiutati.
- Una modifica al codice non cambia da sola il ruolo, ma viene rifiutata dalla
  validazione finale dell'oggetto.
- Il Mach-O resta byte-identico al prodotto canonico e misura 20.480 byte.

### 6.2 Proprietà non garantite

Non sono definiti grafi diversi dal diamante chiuso, conteggio arbitrario,
ordinamento topologico, rilevamento dei cicli, simboli deboli, definizioni
multiple, visibilità, versionamento, caricamento incrementale o diagnostiche
testuali pubbliche.

## 7. Verifica

1. I quattro TALO canonici sono classificati esclusivamente tramite
   `SIMBOLI`/`STRINGHE` nei ruoli attesi.
2. Ordine canonico e inverso producono lo stesso Mach-O.
3. Duplicati e indici di stringa fuori limite sono rifiutati.
4. Un oggetto con codice mutato e CRC ricalcolato conserva il ruolo derivato,
   ma il collegamento finale lo rifiuta.
5. Il SeedBC coincide byte per byte con il golden.
6. Sulla Seed VM il Mach-O misura 20.480 byte e termina con stato 42.

Collegamenti: prodotto ↔ `src/seed/taleld-grafo-metadati.seed`; oracolo ↔
`strumenti/verifica-grafo-metadati-tale.py`; VM ↔
`strumenti/prova-taleld-grafo-metadati-vm.py`.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Offset o nome ostile | Validazione di descrittori, sezioni, record, indice, lunghezza e NUL prima del confronto |
| Metadati coerenti ma codice diverso | Secondo livello di validazione integrale prima del collegamento |
| Collisione fra ruoli | Conteggio esatto dei simboli e unicità dei quattro ruoli |
| Generalità apparente | Profilo e nomi chiusi dichiarati esplicitamente |
| Confondere profilo moduli e canone aritmetico | Target dedicati; stato Accettata nell'indice |

## 9. Evoluzione e compatibilità

Gli ingressi posizionali e TALP v1/v2 restano invariati. Una proposta
successiva può sostituire il catalogo chiuso con costruzione di adiacenze,
ordinamento topologico e rilevamento deterministico dei cicli, senza cambiare
retroattivamente questo profilo.

## 10. Profili

Profilo prodotto del grafo derivato dai metadati TALO; distinto dal profilo aritmetico F2–F3km e dal nucleo `talec-funzioni*`.

## 11. Domande aperte

Restano aperti identità generale dei moduli, grafo di dimensione variabile,
ordinamento topologico, cicli, diagnostiche, simboli deboli e interazione con
un indice di pacchetto.

## 12. Riferimenti

PNT-0000; PNT-0001 §§14, 40, 50.5, 50.7; PNT-0002; PNT-0005; PNT-0013;
PNT-0333; PNT-0339; PNT-0340; PNT-0342;
`docs/agentic/policy-evidenze.md`.

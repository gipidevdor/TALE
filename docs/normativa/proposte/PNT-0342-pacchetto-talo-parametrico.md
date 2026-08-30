---
pnt: 0342
titolo: "Pacchetto TALO parametrico per più profili di collegamento"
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
  - 0329
  - 0337
  - 0340
  - 0341
grado: G2
---

# PNT-0342 — Pacchetto TALO parametrico per più profili di collegamento

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0342 |
| Titolo | Pacchetto TALO parametrico per più profili di collegamento |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-13 / 2026-08-30 |
| Discussione | [#353](https://github.com/gpicchiarelli/TALE/issues/353) |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0005, PNT-0013, PNT-0329, PNT-0337, PNT-0340, PNT-0341 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed: TALP v2 con 2–4 TALO, tre profili Mach-O → uscita 42 |

## 2. Abstract

La proposta introduce TALP v2, che rende parametrico fra due e quattro il
conteggio degli oggetti del pacchetto. Il linker valida una tabella di
lunghezze derivata dal conteggio, classifica gli oggetti indipendentemente
dall'ordine e seleziona uno dei tre profili di collegamento già candidati.

## 3. Motivazione

### 3.1 Problema

TALP v1 di PNT-0341 rappresenta un solo grafo con esattamente quattro oggetti.
Non può trasportare mediante la stessa interfaccia il collegamento minimo a due
unità o quello a tre moduli, pur essendo entrambi già attuati nel prodotto.

### 3.2 Perché nella catena degli strumenti

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Programmi modulari a due, tre o quattro TALO collegabili dalla stessa forma di pacchetto |
| Nuova proprietà del compilatore | Conteggio, intestazione e piano di estrazione sono derivati dal pacchetto e selezionano un profilo verificato |
| Avanzamento verso `talec` in TALE | Sostituisce tre interfacce di trasporto con una collezione parametrica validata dal prodotto TALE |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Tre formati non correlati | Duplica parsing e regole di sicurezza |
| Reinterpretare TALP v1 | Cambierebbe retroattivamente un formato candidato già documentato |
| Accettare qualsiasi conteggio senza un linker corrispondente | Prometterebbe capacità non attuata |
| Nuova versione maggiore con dominio chiuso 2–4 | Compatibile, verificabile e semanticamente utile |

## 5. Specifica / soluzione

TALP v2 conserva magia e codifica little-endian, con questa struttura:

| Offset | Dimensione | Campo | Vincolo v2 |
| ---: | ---: | --- | --- |
| 0 | 4 | magia | ASCII `TALP` |
| 4 | 1 | versione maggiore | `2` |
| 5 | 1 | versione minore | `0` |
| 6 | 1 | quantità `N` | `2`, `3` o `4` |
| 7 | 1 | riservato | `0` |
| 8 | `4 × N` | lunghezze | `N` valori `u32` little-endian non nulli |
| `8 + 4 × N` | variabile | oggetti | `N` TALO contigui nelle lunghezze dichiarate |

Il consumo deve essere esatto. Conteggi fuori dal dominio, tabelle incomplete,
lunghezze nulle, troncamenti e code sono errori.

Il conteggio seleziona il profilo chiuso:

| N | Profilo | Ruoli richiesti |
| ---: | --- | --- |
| 2 | PNT-0329 | libreria, principale |
| 3 | PNT-0337 | algebra, matematica, principale |
| 4 | PNT-0339/PNT-0340 | algebra, matematica, calcolo, principale |

In ciascun profilo, dimensione e intero contenuto identificano il ruolo; ogni
ruolo deve comparire esattamente una volta. L'ordine d'ingresso è irrilevante.
Ogni profilo produce il proprio Mach-O deterministico da 20.480 byte.

## 6. Proprietà

### 6.1 Proprietà garantite

- Una sola grammatica di contenitore copre tre quantità significative.
- Intestazione e offset del payload dipendono deterministicamente da `N`.
- Oggetti duplicati, estranei o appartenenti a profili diversi sono rifiutati.
- Ogni profilo conserva il risultato byte-identico del linker precedente.
- TALP v1 non viene reinterpretato né rimosso.

### 6.2 Proprietà non garantite

Non sono definiti conteggio zero, uno o maggiore di quattro, grafi dedotti dai
simboli, ordinamento topologico generale, cicli, indice dei moduli, caricamento
incrementale o diagnostiche testuali pubbliche.

## 7. Verifica

1. Pacchetti non topologici con `N=2`, `N=3` e `N=4` coincidono con i tre linker canonici.
2. Conteggi fuori dal dominio e tabelle incompatibili sono rifiutati.
3. Troncamenti, code, duplicati e insiemi di oggetti incrociati sono rifiutati.
4. Tre SeedBC distinti esercitano lo stesso parser sulla Seed VM.
5. I tre Mach-O misurano 20.480 byte e terminano con stato 42.
6. Ogni SeedBC coincide byte per byte con il proprio golden.

Collegamenti: prodotto ↔ `src/seed/taleld-pacchetto-parametrico.seed`;
oracolo ↔ `strumenti/verifica-pacchetto-parametrico-tale.py`; VM ↔
`strumenti/prova-taleld-pacchetto-parametrico-vm.py`.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Lettura della tabella oltre il pacchetto | Dimensione minima derivata da `N` verificata prima dei campi variabili |
| Oggetto valido nel profilo sbagliato | Classificatori distinti dopo la selezione per conteggio |
| Ambiguità dell'oggetto algebra/libreria condiviso | Il conteggio determina prima l'insieme di ruoli atteso |
| Pressione sull'arena della Seed VM | Un'invocazione produce un solo Mach-O; i tre profili sono provati separatamente |
| Confondere profilo moduli e canone aritmetico | Target dedicati; stato Accettata nell'indice |

## 9. Evoluzione e compatibilità

TALP v1 resta accettato dal suo ingresso dedicato. TALP v2 usa una versione
maggiore distinta. Una proposta successiva può aggiungere un indice di moduli
o derivare il grafo dai simboli, senza estendere implicitamente il dominio 2–4.

## 10. Profili

Profilo prodotto del pacchetto TALP v2 parametrico; distinto dal profilo aritmetico F2–F3km e dal nucleo `talec-funzioni*`.

## 11. Domande aperte

Restano aperti indice dei moduli, deduzione del grafo, conteggio generale,
limite complessivo, streaming, diagnostiche e rilevamento dei cicli.

## 12. Riferimenti

PNT-0000; PNT-0001 §§14, 40, 50.5, 50.7; PNT-0002; PNT-0005; PNT-0013;
PNT-0329; PNT-0337; PNT-0339; PNT-0340; PNT-0341;
`docs/agentic/policy-evidenze.md`.

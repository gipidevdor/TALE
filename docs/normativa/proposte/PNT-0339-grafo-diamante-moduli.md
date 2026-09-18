---
pnt: 0339
titolo: "Grafo a diamante di moduli separati"
stato: Accettata
tipo: Standard
creata: 2026-08-13
aggiornata: 2026-08-30
autori:
  - Giacomo Picchiarelli
discussione: "https://github.com/gpicchiarelli/TALE/issues/352"
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0002
  - 0005
  - 0013
  - 0318
  - 0329
  - 0330
  - 0332
  - 0333
  - 0334
  - 0335
  - 0336
  - 0337
  - 0338
grado: G2
---

# PNT-0339 — Grafo a diamante di moduli separati

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0339 |
| Titolo | Grafo a diamante di moduli separati |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-13 / 2026-08-30 |
| Discussione | [#352](https://github.com/gpicchiarelli/TALE/issues/352) |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0005, PNT-0013, PNT-0318, PNT-0329, PNT-0330, PNT-0332…0338 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed: quattro TALO, sette `CALL26`, diamante, VM → uscita 42 |

## 2. Abstract

La proposta estende la catena lineare di PNT-0338 a un diamante minimo.
`matematica` e `calcolo` consumano entrambe l'interfaccia di `algebra`; il
principale consuma le due interfacce derivate. Il linker risolve sette
rilocazioni provenienti da tre oggetti verso tre definizioni, condividendo una
sola istanza di `_incrementa`.

## 3. Motivazione

### 3.1 Problema

Una catena transitiva non verifica dipendenze condivise né la convergenza di
due rami sulla stessa definizione. Componenti distinti del compilatore devono
poter riusare una libreria fondamentale senza duplicarla.

### 3.2 Perché nella catena degli strumenti

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Applicazioni composte da due librerie che condividono una dipendenza |
| Nuova proprietà del compilatore | Una TALI alimenta due compilazioni indipendenti e il linker converge più riferimenti sulla stessa definizione |
| Avanzamento verso `talec` in TALE | Permette a fasi sorelle del compilatore di riusare servizi comuni mantenendo confini oggetto espliciti |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Allungare la catena di PNT-0338 | Non verifica convergenza o dipendenza condivisa |
| Duplicare `incrementa` nei due rami | Perde identità e riuso della definizione |
| Introdurre subito un algoritmo per grafi arbitrari | Amplia ordinamento, cicli e diagnostiche oltre il minimo verificabile |
| Diamante chiuso di quattro unità | Introduce una sola nuova proprietà strutturale con formati v1 invariati |

## 5. Specifica / soluzione

### 5.1 Unità

Il profilo contiene quattro moduli:

| Modulo | Contratto |
| --- | --- |
| `algebra` | esporta `incrementa(Intero)` |
| `matematica` | importa `incrementa`; esporta `duevolte(Intero)` |
| `calcolo` | importa `incrementa`; esporta `trevolte(Intero)` |
| `applicazione` | importa `duevolte` e `trevolte`; valuta `trevolte(duevolte(37))` |

`algebra` produce una sola TALI da 62 byte. Entrambi i rami devono consumare
quella stessa interfaccia valida. `matematica` e `calcolo` producono TALI da 63
e 60 byte, validate separatamente dal principale.

### 5.2 Oggetti e collegamento

I TALO misurano rispettivamente 173, 303, 327 e 317 byte. Gli oggetti non
foglia salvano e ripristinano `X29`/`X30`; le sezioni successive al codice sono
allineate a otto byte mediante padding nullo deterministico. `matematica`
conserva due `CALL26`, `calcolo` tre e il principale due.

Il linker concatena principale, matematica, calcolo e algebra. Le chiamate del
principale raggiungono i due rami; tutte e cinque le chiamate dei rami
convergono sull'unica definizione `_incrementa`. Il TALO collegato misura 273
byte. Il Mach-O pre-firma misura 20.480 byte e termina con stato 42.

### 5.3 Rifiuti obbligatori

Sono rifiutati interfacce scambiate, identità o firme errate, sorgenti
troncati, oggetti diversi da quelli compilati e rilocazioni alterate. Il
profilo non duplica implicitamente la dipendenza condivisa.

## 6. Proprietà

### 6.1 Proprietà garantite

- Una TALI valida può essere consumata da due compilazioni indipendenti.
- Due rami distinti convergono sulla medesima definizione collegata una volta.
- Rilocazioni dal principale e da entrambe le librerie sono risolte deterministicamente.
- TALI, TALO, SeedBC e Mach-O sono confrontabili byte per byte.

### 6.2 Proprietà non garantite

Non sono definiti grafi di quantità arbitraria, cicli, ordinamento topologico,
scoperta automatica delle unità, simboli duplicati, archivi, collegamento
dinamico o tipi eterogenei.

## 7. Verifica

1. I due rami consumano la TALI `algebra` e producono TALO validi autonomi.
2. Il principale accetta soltanto TALI `matematica` e `calcolo` nelle rispettive posizioni.
3. I quattro TALO rispettano allineamento, simboli e impronte.
4. Le sette `CALL26` sono risolte nelle destinazioni previste.
5. Interfacce scambiate, ramo troncato e rilocazione alterata sono rifiutati.
6. I quattro SeedBC attraversano la Seed VM e il Mach-O risultante termina 42.

Collegamenti: prodotto ↔ `src/seed/talec-grafo-diamante.seed`; vettori ↔
`docs/normativa/vettori/moduli-multipli/{libreria-algebra,libreria-matematica-transitiva,libreria-calcolo-diamante,principale-diamante}.tale`;
oracolo ↔ `strumenti/verifica-grafo-diamante-tale.py`; VM ↔
`strumenti/prova-talec-grafo-diamante-vm.py`.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Duplicazione della dipendenza comune | Un solo oggetto `algebra` e destinazione condivisa verificata |
| Sezioni disallineate dopo codice non multiplo di otto | Padding nullo esplicito e validatore TALO indipendente |
| TALI dei rami scambiate | Identità di modulo e simbolo validate separatamente |
| Confondere profilo moduli e canone aritmetico | Target dedicati; stato Accettata nell'indice |

## 9. Evoluzione e compatibilità

TALI v1 e TALO v1 restano invariati. Una proposta successiva può rendere
parametrici il numero di nodi e l'ordinamento senza reinterpretare gli oggetti
di questo profilo. Nessun profilo Accettato viene modificato.

## 10. Profili

Profilo prodotto del grafo a diamante; distinto dal profilo aritmetico F2–F3km e dal nucleo `talec-funzioni*`.

## 11. Domande aperte

Restano aperti rappresentazione del grafo, ordinamento topologico, rilevamento
dei cicli, politica dei simboli duplicati e caricamento delle unità.

## 12. Riferimenti

PNT-0000; PNT-0001 §§14, 40, 50.5, 50.7; PNT-0002; PNT-0005; PNT-0009;
PNT-0013; PNT-0318; PNT-0329…0338; `docs/agentic/policy-evidenze.md`.

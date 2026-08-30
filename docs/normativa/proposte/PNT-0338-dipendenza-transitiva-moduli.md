---
pnt: 0338
titolo: "Dipendenza transitiva fra moduli separati"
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
grado: G2
---

# PNT-0338 — Dipendenza transitiva fra moduli separati

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0338 |
| Titolo | Dipendenza transitiva fra moduli separati |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-13 / 2026-08-30 |
| Discussione | [#352](https://github.com/gpicchiarelli/TALE/issues/352) |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0005, PNT-0013, PNT-0318, PNT-0329, PNT-0330, PNT-0332…0337 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed: `applicazione → matematica → algebra`, tre `CALL26`, VM → uscita 42 |

## 2. Abstract

La proposta rende transitiva la compilazione separata candidata. `algebra`
esporta `incrementa(Intero)`; `matematica` importa quella procedura, espone
`duevolte(Intero)` e conserva due riferimenti esterni nel proprio TALO;
`applicazione` importa soltanto `matematica.duevolte`. Il linker risolve una
chiamata dal principale e due chiamate originate da una libreria non foglia.

## 3. Motivazione

### 3.1 Problema

PNT-0337 collega tre moduli, ma le due librerie sono indipendenti e soltanto il
principale possiede riferimenti esterni. Non dimostra che una libreria possa
consumare una TALI, produrre a sua volta un TALO rilocabile ed essere chiamata
da un terzo modulo.

### 3.2 Perché nella catena degli strumenti

Le dipendenze transitive sono necessarie per separare frontend, backend e
librerie del compilatore in unità riusabili.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Applicazioni che usano una libreria costruita sopra un'altra libreria |
| Nuova proprietà del compilatore | Un oggetto definisce un simbolo e conserva contemporaneamente riferimenti esterni risolti dal linker |
| Avanzamento verso `talec` in TALE | Consente di stratificare componenti del compilatore senza concentrare tutte le chiamate nel principale |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Incorporare `incrementa` in `matematica` | Elimina il confine transitivo da verificare |
| Far importare entrambe le librerie al principale | Ripete PNT-0337 |
| Generalizzare subito a grafi arbitrari | Amplia ordinamento, cicli e diagnostiche oltre il minimo osservabile |
| Catena lineare di tre moduli | Isola la proprietà con due interfacce e formati v1 invariati |

## 5. Specifica / soluzione

### 5.1 Unità e interfacce

Il profilo contiene esattamente:

| Modulo | Esportazione / uso |
| --- | --- |
| `algebra` | esporta `incrementa(x: Intero) restituisce Intero` |
| `matematica` | usa `algebra.incrementa`; esporta `duevolte(x: Intero) restituisce Intero` |
| `applicazione` | usa soltanto `matematica.duevolte`; restituisce `duevolte(40)` |

La TALI di `algebra` resta quella da 62 byte di PNT-0337. La TALI di
`matematica` misura 63 byte. Ogni consumatore valida magia, CRC, identità del
modulo, nome, arità e tipi prima di produrre il proprio TALO.

### 5.2 Oggetto non foglia e ABI

Il TALO di `matematica` misura 303 byte: contiene 40 byte di codice, il simbolo
definito `_duevolte`, il simbolo esterno `_incrementa` e due rilocazioni
`AARCH64_CALL26` agli offset 20 e 24. Poiché esegue altre chiamate, la procedura
salva e ripristina `X29`/`X30` e i registri preservati impiegati, con frame da
32 byte conforme al candidato PNT-0318. Entrambe le chiamate ricevono in `X0`
il risultato della precedente; la seconda restituisce 42.

Il principale misura 259 byte e possiede una rilocazione verso `_duevolte`.
Il linker concatena principale, matematica e algebra, quindi applica `BL +3`,
`BL +5` e `BL +4`. Il TALO collegato misura 225 byte; il Mach-O pre-firma
misura 20.480 byte e termina con stato 42.

### 5.3 Rifiuti obbligatori

Sono rifiutati TALI con identità o firma errata, CRC alterato, sorgenti
troncati, oggetti diversi dagli oggetti compilati attesi e rilocazioni con tipo
non supportato. Nessuna risoluzione implicita attraversa un'interfaccia assente.

## 6. Proprietà

### 6.1 Proprietà garantite

- `matematica` è insieme produttore di un simbolo e consumatore di un altro.
- Il link risolve riferimenti provenienti sia dal principale sia da una libreria.
- La procedura non foglia conserva correttamente l'indirizzo di ritorno.
- TALI, TALO, SeedBC e Mach-O sono deterministici e confrontabili byte per byte.

### 6.2 Proprietà non garantite

Non sono definiti grafi arbitrari, cicli, ordinamento automatico delle unità,
simboli duplicati, archivi, collegamento incrementale o dinamico, arità oltre
due e tipi eterogenei.

## 7. Verifica

1. `matematica` consuma la TALI di `algebra` e produce TALI da 63 byte e TALO da 303 byte.
2. Le due rilocazioni della libreria sono esterne e puntano a `_incrementa`.
3. Il principale consuma soltanto TALI `matematica` e produce il TALO da 259 byte.
4. Il linker risolve le tre `CALL26`; il payload coincide byte per byte con l'oracolo.
5. Interfacce, firme, CRC, sorgenti, oggetti e rilocazioni corrotti sono rifiutati.
6. I quattro SeedBC attraversano la Seed VM e il Mach-O risultante termina 42.

Collegamenti: prodotto ↔ `src/seed/talec-dipendenza-transitiva.seed`; vettori ↔
`docs/normativa/vettori/moduli-multipli/{libreria-algebra,libreria-matematica-transitiva,principale-transitivo}.tale`;
oracolo ↔ `strumenti/verifica-dipendenza-transitiva-tale.py`; VM ↔
`strumenti/prova-talec-dipendenza-transitiva-vm.py`.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| `BL` sovrascrive `X30` nella libreria | Prologo/epilogo non foglia con salvataggio esplicito |
| Rilocazioni della libreria ignorate | Due record conservati fino al link e payload golden |
| Dipendenza transitiva resa implicita | TALI di `algebra` passata esplicitamente alla compilazione di `matematica` |
| Confondere profilo moduli e canone aritmetico | Target dedicati; stato Accettata nell'indice |

## 9. Evoluzione e compatibilità

TALI v1 e TALO v1 non cambiano. Una proposta successiva può introdurre un
ordinamento topologico e quantità arbitrarie senza reinterpretare gli oggetti
di questa catena. Nessun profilo Accettato viene modificato.

## 10. Profili

Profilo prodotto della dipendenza transitiva; distinto dal profilo aritmetico F2–F3km e dal nucleo `talec-funzioni*`.

## 11. Domande aperte

Restano aperti rappresentazione del grafo, rilevamento dei cicli, politica dei
simboli duplicati, ordinamento automatico e caricamento di raccolte di TALI.

## 12. Riferimenti

PNT-0000; PNT-0001 §§14, 40, 50.5, 50.7; PNT-0002; PNT-0005; PNT-0009;
PNT-0013; PNT-0318; PNT-0329…0337; `docs/agentic/policy-evidenze.md`.

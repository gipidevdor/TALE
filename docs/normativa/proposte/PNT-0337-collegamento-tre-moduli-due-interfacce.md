---
pnt: 0337
titolo: "Collegamento di tre moduli guidato da due interfacce"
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
  - 0331
  - 0332
  - 0333
  - 0334
  - 0335
  - 0336
grado: G2
---

# PNT-0337 — Collegamento di tre moduli guidato da due interfacce

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0337 |
| Titolo | Collegamento di tre moduli guidato da due interfacce |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-13 / 2026-08-30 |
| Discussione | [#352](https://github.com/gpicchiarelli/TALE/issues/352) |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0005, PNT-0013, PNT-0318, PNT-0329…0336 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed: due TALI, tre TALO, `somma(incrementa(19),22)`, VM → uscita 42 |

## 2. Abstract

La proposta estende la compilazione separata candidata da una a due librerie.
`algebra` esporta `incrementa(Intero)`, `matematica` esporta
`somma(Intero, Intero)` e `applicazione` compone entrambe tramite due
interfacce TALI autonome. Il linker risolve due simboli provenienti da oggetti
distinti e produce un Mach-O deterministico.

## 3. Motivazione

### 3.1 Problema

PNT-0329…0336 mantengono tutte le definizioni importate in un solo oggetto
libreria. Non dimostrano che identità di modulo, interfacce e risoluzione dei
simboli restino corretti quando le dipendenze provengono da unità diverse.

### 3.2 Perché nella catena degli strumenti

La composizione di più librerie è una proprietà pubblica del compilatore e del
linker, non una convenzione di un programma applicativo.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Applicazioni che compongono procedure esportate da due librerie separate |
| Nuova proprietà del compilatore | Due TALI vengono validate per identità/firma e tre TALO sono collegati deterministicamente |
| Avanzamento verso `talec` in TALE | Le fasi del compilatore possono essere separate in più unità con dipendenze esplicite |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Aggiungere altri simboli alla libreria `matematica` | Non attraversa un nuovo confine di unità |
| Unire le due TALI in un contenitore non normato | Introduce un formato superfluo e non verificato |
| Generalizzare subito a un grafo arbitrario | Amplia algoritmo, formato e diagnostiche oltre il minimo dimostrabile |
| Due TALI autonome passate esplicitamente | Conserva TALI v1 e rende osservabili identità e provenienza |

## 5. Specifica / soluzione

### 5.1 Unità e interfacce

Il profilo contiene esattamente tre unità:

| Modulo | Esportazione / uso |
| --- | --- |
| `algebra` | esporta `incrementa(x: Intero) restituisce Intero` |
| `matematica` | esporta `somma(x: Intero, y: Intero) restituisce Intero` |
| `applicazione` | usa entrambe e restituisce `somma(incrementa(19), 22)` |

`algebra` produce una TALI da 62 byte con firma unaria; `matematica` una TALI
da 60 byte con firma binaria omogenea. Il consumatore valida separatamente
magia, CRC, nome modulo, nome simbolo, arità, parametro e risultato. Scambiare
le due interfacce è un errore.

### 5.2 Oggetti, ABI e collegamento

I TALO di `algebra`, `matematica` e `applicazione` misurano rispettivamente
173, 168 e 316 byte. Il principale emette `MOVZ X0,#19`, chiama
`_incrementa`, dispone `22` in `X1` e chiama `_somma`. Il collegamento concatena
codice principale, algebra e matematica: le destinazioni sono agli offset 24
e 32 e le due `CALL26` diventano entrambe `BL +5`.

Il TALO collegato misura 201 byte. Il Mach-O pre-firma misura 20.480 byte e
termina con stato 42.

### 5.3 Rifiuti obbligatori

Sono rifiutati interfacce scambiate, modulo o simbolo assente, firma di
`somma` non binaria, CRC errato, sorgenti troncati, oggetti con nomi o sezioni
incoerenti e riferimenti non risolti.

## 6. Proprietà

### 6.1 Proprietà garantite

- Ogni libreria conserva identità, TALI e TALO autonomi.
- La composizione annidata rispetta l'ordine degli argomenti e l'ABI `X0`/`X1`.
- Entrambe le rilocazioni sono risolte verso l'oggetto che definisce il nome.
- TALI, TALO, SeedBC e Mach-O sono deterministici e verificabili byte per byte.

### 6.2 Proprietà non garantite

Non sono definiti più di due moduli libreria, grafi ciclici, ordine automatico
delle unità, simboli duplicati fra librerie, caricamento dinamico, archivi,
tipi eterogenei o un contenitore multi-TALI.

## 7. Verifica

1. Le due librerie producono TALI da 62 e 60 byte uguali agli oracoli.
2. Il principale produce il TALO da 316 byte soltanto con entrambe le TALI corrette.
3. I tre oggetti superano il validatore TALO indipendente.
4. Interfacce scambiate, firma errata, sorgente troncato e oggetto corrotto sono rifiutati.
5. Le due `CALL26` risolvono agli offset 24 e 32; il payload coincide byte per byte.
6. I quattro SeedBC attraversano la Seed VM e il Mach-O risultante termina 42.

Collegamenti: prodotto ↔ `src/seed/talec-tre-moduli.seed`; vettori ↔
`docs/normativa/vettori/moduli-multipli/{libreria-algebra,libreria-matematica-somma,principale-tre-moduli}.tale`;
oracolo ↔ `strumenti/verifica-tre-moduli-tale.py`; VM ↔
`strumenti/prova-talec-tre-moduli-vm.py`.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Risoluzione per solo indice locale | Oggetti e TALI separati; confronto dei nomi e destinazioni distinte |
| Interfacce attribuite al modulo errato | Nome modulo validato prima della firma |
| Argomento `22` perso dopo la prima chiamata | Caricamento in `X1` dopo il ritorno di `_incrementa` |
| Confondere profilo moduli e canone aritmetico | Target dedicati; stato Accettata nell'indice |

## 9. Evoluzione e compatibilità

TALI v1 e TALO v1 non cambiano. Una proposta successiva può generalizzare
quantità e ordinamento delle unità senza reinterpretare gli oggetti prodotti.
Nessun profilo Accettato viene modificato.

## 10. Profili

Profilo prodotto del collegamento a tre moduli; distinto dal profilo aritmetico F2–F3km e dal nucleo `talec-funzioni*`.

## 11. Domande aperte

Restano aperti il grafo generale delle dipendenze, il rilevamento dei cicli,
la politica per simboli duplicati e un contratto per raccolte di interfacce.

## 12. Riferimenti

PNT-0000; PNT-0001 §§14, 40, 50.5, 50.7; PNT-0002; PNT-0005; PNT-0009;
PNT-0013; PNT-0318; PNT-0329…0336; `docs/agentic/policy-evidenze.md`.

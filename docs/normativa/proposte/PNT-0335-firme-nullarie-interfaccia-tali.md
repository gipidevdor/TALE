---
pnt: 0335
titolo: "Firme nullarie nell'interfaccia TALI"
stato: Accettata
tipo: Standard
creata: 2026-08-13
aggiornata: 2026-08-13
autori:
  - Giacomo Picchiarelli
discussione: "https://github.com/gpicchiarelli/TALE/issues/351"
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
grado: G2
---

# PNT-0335 — Firme nullarie nell'interfaccia TALI

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0335 |
| Titolo | Firme nullarie nell'interfaccia TALI |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata | 2026-08-13 |
| Aggiornata | 2026-08-13 |
| Discussione | [#351](https://github.com/gpicchiarelli/TALE/issues/351) |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0005, PNT-0013, PNT-0318, PNT-0329…0334 |
| Grado | G2 |
| Stato attuativo | Accettata; prodotto Seed: firme `[1,1,0]`, `costante()` senza argomento sintetico, VM → uscita 42 |

## 2. Abstract

La proposta rende l'arità registrata in TALI un vincolo effettivamente
consumato dal compilatore. Una libreria può esportare insieme procedure
unarie e nullarie; il principale può importare `costante()` soltanto quando il
record corrispondente dichiara zero parametri. Il codegen emette direttamente
la chiamata senza predisporre un valore in `X0`.

## 3. Motivazione

### 3.1 Problema

PNT-0332 codifica arità, risultato e tipo del parametro nei record TALI, ma i
profili fino a PNT-0334 ammettono esclusivamente `(Intero) → Intero`. Un
consumatore può quindi ignorare la firma e risolvere soltanto il nome senza che
le prove lo rilevino.

### 3.2 Perché nella catena degli strumenti

La corrispondenza fra dichiarazione esportata, chiamata sorgente e convenzione
di chiamata è un contratto pubblico fra compilazioni separate.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Moduli che importano una procedura nullaria intera, per esempio `costante()` |
| Nuova proprietà del compilatore | L'arità TALI seleziona e valida la forma della chiamata e il codegen degli argomenti |
| Avanzamento verso `talec` in TALE | Le fasi del compilatore possono esporre servizi senza argomenti accanto a trasformazioni unarie |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Aggiungere un terzo nome unario | Aumenta il catalogo ma non prova il consumo della firma |
| Trattare `costante()` come `costante(0)` implicito | Introduce comportamento nascosto e rende falsa l'interfaccia |
| Generalizzare subito a più parametri e tipi | Cambia insieme parsing, ABI e codifica dei tipi |
| Ammettere arità zero e uno con risultato `Intero` | Minima differenza semantica verificabile nel record esistente |

## 5. Specifica / soluzione

### 5.1 Record TALI

Nel record TALI v1 di 12 byte, `arità` può valere `0` oppure `1`. Il tipo di
risultato resta `1` (`Intero`). Se l'arità è zero, il byte del tipo parametro
deve essere `0`; se è uno, deve essere `1` (`Intero`). Ogni altra combinazione
è rifiutata. Flag e riservati restano zero.

L'interfaccia candidata `matematica` contiene:

| Nome | Arità | Parametro | Risultato |
| --- | ---: | ---: | ---: |
| `incrementa` | 1 | `Intero` | `Intero` |
| `raddoppia` | 1 | `Intero` | `Intero` |
| `costante` | 0 | assente | `Intero` |

Il file TALI risultante misura 108 byte e conserva CRC32, nomi contigui e
ordinamento dichiarato.

### 5.2 Sorgenti e codegen

La libreria aggiunge `esporta procedura costante() restituisce Intero.` con
corpo `restituisce 42.`. Il principale importa `matematica.costante` e usa
`costante()` come restituzione. La compilazione è ammessa soltanto se nome,
arità, assenza del tipo parametro e risultato coincidono col record TALI.

Il TALO principale contiene una `CALL26` a offset zero, senza istruzione per
caricare un argomento in `X0`, e misura 259 byte. La libreria contiene tre
definizioni e misura 258 byte. Il linker risolve `_costante` all'offset 28 del
codice collegato; l'istruzione è `BL +7`.

### 5.3 Rifiuti obbligatori

Sono rifiutati: chiamata con argomento a una firma nullaria, chiamata senza
argomento a firma unaria, tipo parametro non zero con arità zero, arità oltre
uno, risultato diverso da `Intero`, nome assente, CRC errato e oggetti TALO
incoerenti o troncati.

## 6. Proprietà

### 6.1 Proprietà garantite

- L'arità TALI non è più un metadato ignorabile.
- Firma sorgente e record binario devono coincidere prima del codegen.
- Una chiamata nullaria non introduce un argomento sintetico.
- Interfaccia, due oggetti, collegamento e Mach-O sono deterministici.
- Gli artefatti SeedBC attraversano la Seed VM e restano sotto `FILE_CAP`.

### 6.2 Proprietà non garantite

Non sono definite arità oltre uno, tipi diversi da `Intero`, sovraccarico,
valori predefiniti, chiamate variadiche, più moduli libreria o un AST generale
delle firme. Il profilo contiene ancora un catalogo chiuso di tre nomi.

## 7. Verifica

1. Il produttore Seed genera la TALI da 108 byte uguale all'oracolo indipendente.
2. I record espongono arità `[1, 1, 0]` e tipi parametro `[1, 1, 0]`.
3. Il principale produce il TALO da 259 byte senza caricamento di `X0`.
4. Firma dichiarata unaria, parametro spurio e sorgente con argomento sono rifiutati.
5. TALI, TALO libreria/principale e Mach-O coincidono byte per byte con gli oracoli.
6. I tre SeedBC sono riproducibili; la Seed VM produce un eseguibile che termina `42`.

Collegamenti: prodotto ↔ `src/seed/talec-firme-interfaccia.seed`; vettori ↔
`docs/normativa/vettori/moduli-multipli/{libreria-firme,principale-costante}.tale`;
oracolo ↔ `strumenti/verifica-firme-interfaccia-tale.py`; VM ↔
`strumenti/prova-talec-firme-interfaccia-vm.py`.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Arità validata ma ignorata dal codegen | TALO nullario inizia con `BL`, senza `MOVZ X0` |
| Zero confuso con tipo mancante invalido | Regola accoppiata `arità=0 ↔ parametro=0` |
| Regressione delle TALI unarie | Artefatti PNT-0332…0334 rigenerati e regressioni dedicate |
| Confondere profilo moduli e canone aritmetico | Target dedicati; stato Accettata nell'indice |

## 9. Evoluzione e compatibilità

I record unari esistenti mantengono la stessa codifica. Una fase successiva può
introdurre una tabella dei tipi parametro per arità maggiore di uno oppure più
unità, senza reinterpretare il valore zero qui definito. Nessun profilo
Accettato viene modificato.

## 10. Profili

Profilo prodotto delle firme nullarie TALI; distinto dal profilo aritmetico F2–F3km e dal nucleo `talec-funzioni*`.

## 11. Domande aperte

Restano aperte la codifica di più parametri, tipi diversi da `Intero`, più
unità e la rappresentazione autonoma dell'albero delle firme.

## 12. Riferimenti

PNT-0000; PNT-0001 §§14, 40, 50.5, 50.7; PNT-0002; PNT-0005; PNT-0009;
PNT-0013; PNT-0318; PNT-0329; PNT-0330; PNT-0331; PNT-0332; PNT-0333;
PNT-0334; `docs/agentic/policy-evidenze.md`.

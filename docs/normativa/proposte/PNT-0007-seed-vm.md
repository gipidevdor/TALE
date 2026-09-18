---
pnt: 0007
titolo: "VM seedbc — bytecode Seed e interprete macchina"
stato: Accettata
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Progetto TALE
discussione: https://github.com/gpicchiarelli/TALE/issues/6
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0002
  - 0003
  - 0004
  - 0005
  - 0006
---

# PNT-0007 — VM seedbc — bytecode Seed e interprete macchina

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0007 |
| Titolo | VM seedbc — bytecode Seed e interprete macchina |
| Stato | Accettata |
| Tipo | Standard |
| Autori | Progetto TALE |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | https://github.com/gpicchiarelli/TALE/issues/6 |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0003, PNT-0004, PNT-0005, PNT-0006 |

## 2. Abstract

Questa proposta introduce **seedbc** (Seed ByteCode) e una **VM macchina**
Mach-O AArch64 che lo esegue. I sorgenti `.seed` restano ufficiali (PNT-0006);
il seedbc è artefatto di abbassamento documentato. La VM è nucleo di bootstrap
in codice macchina / hex (PNT-0005 §5.3), non una reimplementazione ospite di
`taleas` / `taleld`. Fissa ABI a stack con `Elenco[Byte]` e l’insieme minimo di
opcode per il profilo exit42.

## 3. Motivazione

### 3.1 Problema

Con Onda B esistono `taleas.seed` / `taleld.seed`, ma non girano: manca un
runtime conforme a PNT-0005. Parsare testo Seed in A64 alla prima slice è troppo
ampio. Un interprete Python/C del Seed come «prodotto» violerebbe PNT-0005.

### 3.2 Perché nella catena

seedbc e la VM appartengono al **bootstrap** della toolchain (PNT-0001 §35,
PNT-0005 §5.3): eseguono il Seed abbassato fino ai golden TALO/Mach-O, senza
toolchain ospite permanente.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto |
| --- | --- |
| Interprete Seed in Python/C come prodotto | Viola PNT-0005. |
| Abbassamento diretto Seed→A64 senza IR | Troppo ampio per la prima slice; meno ispezionabile. |
| Solo hex oracolo senza VM Seed | Non esegue i `.seed` ufficiali; non scala a autocompilazione. |
| Non fare nulla | Blocca il traguardo 42 via Seed. |

## 5. Specifica / soluzione

### 5.1 Ruoli

| Artefatto | Ruolo |
| --- | --- |
| `.seed` | Sorgente ufficiale TALE-Seed (PNT-0006) |
| `.seedbc` / `.seedbc.bin` | Bytecode versionato prodotto da abbassamento **documentato** (profilo exit42 e successivi) |
| VM seedbc | Interprete Mach-O AArch64 (nucleo macchina / hex sotto `src/bootstrap/`) che carica ed esegue seedbc |

Vietato presentare un programma ospite che reimplementa `taleas`/`taleld` come
sostituto della catena (PNT-0005 §5.5). Ammesso: packing di tabelle già fissate,
verificatori di formato, oracoli di confronto byte — senza semantica assemblatore.

### 5.2 Formato seedbc (contratto)

1. Nome: **seedbc**; layout versionato; **little-endian**.
2. File = intestazione + sezione codice (dettaglio layout in
   [`docs/normativa/vettori/seedbc-v1.md`](../vettori/seedbc-v1.md)).
3. Magia e campi di versione/offset devono essere validati; ingresso ostile →
   rifiuto, nessun comportamento indefinito.
4. Estensioni di layout → nuova versione o PNT.

### 5.3 ABI di esecuzione

1. **Macchina a stack** di valori.
2. Tipi di valore minimi allineati a Seed v1 (PNT-0006):
   - interi senza segno usati come `Naturale64` / `Byte` (e forme pack);
   - buffer: **`Elenco[Byte]`** (unica struttura composta Seed v1).
3. **Frame di chiamata:** ogni `call` crea un frame (ritorno + locali); `ret`
   ripristina il chiamante e lascia il risultato sullo stack secondo la
   convenzione della SPEC VM.
4. **Locali:** caricamento/deposito per indice di slot (`sia` Seed → slot).
5. **Determinismo:** a parità di seedbc e di ingresso dichiarato, stessa storia
   di stack/uscita (nessuna euristica, nessun I/O nascosto obbligatorio).
6. Dettaglio semantico degli opcode e layout frame:
   [`src/bootstrap/SPEC-seed-vm.md`](../../../src/bootstrap/SPEC-seed-vm.md)
   (non duplicato qui).

### 5.4 Opcode minimi (congelati)

L’insieme minimo obbligatorio per il profilo exit42 (`taleas` / `taleld` Seed)
comprende le seguenti **classi**. Gli id numerici e i mnemonici esatti vivono in
[`docs/normativa/vettori/seedbc-opcode.yml`](../vettori/seedbc-opcode.yml); non si
aggiungono né si rinumerano classi senza allineamento a questa PNT e alla SPEC.

| Classe | Capacità normativa |
| --- | --- |
| **Push immediato** | Spinge costanti intere sullo stack (`imm` a larghezze fissate). |
| **Pack / concat / Elenco** | Costruisce e concatena `Elenco[Byte]` (pack 16/32/64, concat, elenco vuoto, da byte, indice); sufficiente a `Unisci`, `Pack*`, letterali byte dei `.seed`. |
| **Call / ret** | Chiamata a routine (spiazzamento relativo) e ritorno; parametri/risultato via stack. |
| **Confronta** | `uguale`, `diverso`, `minore`, `maggiore` su valori interi (esito usabile dai salti). |
| **Salto** | Salto incondizionato e condizionato (zero / non-zero) con operando relativo. |
| **Aritmetica** | `più`, `meno`, `per`, `diviso` su `Naturale64` (operatori Seed v1). |
| **Locali** | Carica / deposita slot del frame corrente. |
| **Halt + buffer uscita** | Termina l’esecuzione lasciando il **buffer di uscita** (`Elenco[Byte]`) in memoria/stack secondo la SPEC, pronto per scrittura file o confronto golden. |

Ogni altra classe opcode è fuori ambito v1 finché non arriva una PNT o un
aggiornamento esplicito del lessico allineato.

### 5.5 Piattaforma della VM

- Piattaforma: **AArch64 / Mach-O** (prima piattaforma del progetto).
- La VM è binario di bootstrap macchina, non dipendenza LLVM/Clang/GCC
  (PNT-0005 §5.4).
- Caricamento del seedbc: path fissato o incorporato (dettaglio implementativo
  in bootstrap / Onda C), non altera questa norma.

### 5.6 Criterio di adeguatezza (profilo exit42)

La soluzione è adeguata quando:

1. esiste seedbc abbassato da `TaleasExit42` / equivalente taleld che la VM esegue;
2. l’uscita è byte-identica ai golden (`exit42.talo.bin`, Mach-O pre correlato);
3. dopo firma/collegamento documentato, l’eseguibile termina con stato **42**.

## 6. Proprietà

### 6.1 Proprietà garantite

- Percorso normativo Seed → seedbc → VM macchina senza `taleas`/`taleld` ospite.
- ABI stack + `Elenco[Byte]` allineata a PNT-0006.
- Opcode minimi congelati per exit42 (§5.4).
- Validazione di magia/layout; rifiuto deterministico su ingresso non conforme.

### 6.2 Proprietà non garantite

- Parser testo `.seed` → seedbc (Onda successiva / PNT dedicata).
- Completezza rispetto a tutto TALE utente.
- Prestazioni della VM.
- I/O di rete, concorrenza, GC.

## 7. Verifica

1. Lessico opcode v1 = tabella in `seedbc-opcode.yml` (quando presente) ⊆ classi §5.4.
2. Header seedbc conforme a `seedbc-v1.md` (quando presente).
3. SPEC VM descrive semantica di ogni mnemonico usato dal profilo exit42.
4. Nessun `*.c`/`*.rs`/`*.zig` sotto `src/`/`prove/` come `taleas`/`taleld`.
5. Smoke futuri: VM + seedbc → `cmp` vs golden; exit 42 sul Mach-O collegato.
6. `make docs-check` verde sui documenti normativi toccati.

## 8. Rischi e interazioni

| Rischio / interazione | Nota |
| --- | --- |
| Duplicazione host | Mitigato da PNT-0005; VM = macchina, non seconda toolchain. |
| Opcode insufficienti | Mitigato dal profilo exit42 sui `.seed` esistenti; estensioni via lessico + PNT. |
| PNT-0006 | Seed resta sorgente; seedbc non la sostituisce. |
| PNT-0002–0004 | Golden TALO/A64/Mach-O restano canone di confronto. |
| PNT-0008 / grammatica | Fuori ambito runtime; nessuna dipendenza circolare. |

## 9. Evoluzione e compatibilità

- **Versionamento:** `versione_formato` seedbc e `versione_opcode` separate;
  breaking change → incremento di versione e aggiornamento documenti vettore.
- **Migrazione:** abbassamenti a mano restano validi finché il lessico v1 non
  cambia; un frontend `.seed`→seedbc li sostituirà senza cambiare l’ABI VM.
- **Deprecazione:** nessuna deprecazione verso interprete ospite.

## 10. Profili

Obbligatoria per il bootstrap toolchain e il profilo exit42. Irrilevante per
programmi utente TALE completo una volta che la catena non dipende più dalla VM
seed come unico runtime.

## 11. Domande aperte

Nessuna. Decisioni fissate in questa accettazione:

| Domanda | Decisione |
| --- | --- |
| Forma del runtime Seed v1 | Bytecode **seedbc** + VM Mach-O AArch64 |
| ABI | Stack; buffer = `Elenco[Byte]` |
| Opcode minimi | Classi §5.4 (push, Elenco/pack/concat, call/ret, confronta/salto, aritmetica, locali, halt+uscita) |
| Linguaggio della VM | Solo bootstrap macchina/hex (PNT-0005); vietato ospite come prodotto |

## 12. Riferimenti

- PNT-0001 §§35–36, §48
- PNT-0005 — strumenti in TALE; bootstrap macchina
- PNT-0006 — TALE-Seed; `Elenco[Byte]`
- PNT-0002, PNT-0003, PNT-0004 — TALO, AArch64, Mach-O minimi
- `docs/normativa/vettori/seedbc-v1.md` (formato, quando presente)
- `docs/normativa/vettori/seedbc-opcode.yml` (lessico id, quando presente)
- `src/bootstrap/SPEC-seed-vm.md` (semantica, quando presente)
- Discussione: https://github.com/gpicchiarelli/TALE/issues/6

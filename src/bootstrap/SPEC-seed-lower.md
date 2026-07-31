# Specifica algoritmica — lower Seed (`.seed` → seedbc v1)

**Ambito:** abbassamento documentato di un modulo Seed (UTF-8) a programma
**seedbc** v1 eseguibile dalla VM (profilo exit42).  
**Prodotto logico:** file seedbc (header + SezioneCodice) conforme a
[`seedbc-v1.md`](../../docs/normativa/vettori/seedbc-v1.md) e
[`seedbc-opcode.yml`](../../docs/normativa/vettori/seedbc-opcode.yml).  
**Non è** un’implementazione di `taleas`/`taleld` in linguaggio ospite
(PNT-0005 Accettata): questa specifica è solo Markdown italiano. L’oracolo
host (`strumenti/seed-lower.py`, Onda D4) è prova di riproducibilità, non
prodotto della catena.

**Versione specifica:** 1 (Onda D3; profilo exit42).

**Norme di riferimento (Accettate):** [PNT-0005](../../docs/normativa/proposte/PNT-0005-strumenti-in-tale.md),
[PNT-0006](../../docs/normativa/proposte/PNT-0006-tale-seed.md) (lessico
`procedura` / `restituisce`), [PNT-0007](../../docs/normativa/proposte/PNT-0007-seed-vm.md),
[PNT-0008](../../docs/normativa/proposte/PNT-0008-grammatica-ll1-seed.md),
[PNT-0009](../../docs/normativa/proposte/PNT-0009-forma-moduli-seed.md).  
**Semantica VM:** [`SPEC-seed-vm.md`](SPEC-seed-vm.md).  
**Mappa procedure ↔ codice:** [`MAPPA-seedbc.md`](../seed/MAPPA-seedbc.md).

In conflitto sul contratto normativo della VM o del contenitore, prevalgono
PNT-0007 e i vettori seedbc; questa SPEC fissa l’**abbassamento**.

---

## 0. Criterio di accettazione (profilo exit42)

Sia `L` l’algoritmo lower definito sotto. Su ciascun modulo ufficiale:

| Ingresso UTF-8 | Uscita attesa (confronto **byte-identico**) |
| --- | --- |
| [`src/seed/taleas.seed`](../seed/taleas.seed) | [`src/seed/taleas.seedbc.bin`](../seed/taleas.seedbc.bin) (742 byte; SezioneCodice 710) |
| [`src/seed/taleld.seed`](../seed/taleld.seed) | [`src/seed/taleld.seedbc.bin`](../seed/taleld.seedbc.bin) (1930 byte; SezioneCodice 1898) |

1. `L(ingresso)` produce una sequenza di byte `B` uguale al `.seedbc.bin`
   corrispondente (nessuna differenza di padding, ordine opcode o immediates).
2. Equivalente tipografico: `B` coincide con la decodifica esadecimale del
   rispettivo `.seedbc.hex` (righe non commento).
3. A parità di byte UTF-8 in ingresso e di questa SPEC v1, l’uscita è unica
   (nessuna euristica, timestamp, path incorporato nel seedbc).

**Preferenza normativa:** mantenere i golden C2 e richiedere **byte-identico**.
Un layout strutturato diverso (entry per procedura, `call`/`ret` nominati)
richiede **PNT esplicita** di bump golden e aggiornamento di
[`MAPPA-seedbc.md`](../seed/MAPPA-seedbc.md) — non è ammissibile silenziosamente
in Onda D. Questa SPEC **non** introduce opcode né campi header nuovi: nessuna
PNT di formato aggiuntiva.

Fuori da questo criterio: smoke e2e VM (Onda C3 / D5), codice oracolo (D4),
lower prodotto (Onda E).

---

## 1. Pipeline (ordine fisso)

```text
testo UTF-8 del modulo .seed
  → [Passo 1] Lexer Seed (PNT-0008 § token / lessico)
  → [Passo 2] Parser LL(1) → AST UnitàSeed (PNT-0008)
  → [Passo 3] Controllo modulo (PNT-0009) + IR procedure
  → [Passo 4] Emissione seedbc v1 (header + SezioneCodice)
```

Determinismo: a parità di testo e di regole §4–§6, i byte emessi sono unici.

### 1.1 Lessico obbligatorio

- Dichiarazione: `procedura Nome(…) restituisce Tipo.`
- Restituzione in corpo: `restituisce Espressione.`
- Vietato nel testo Seed e nella documentazione di abbassamento: `routine`,
  freccia `->` come marcatore di firma (PNT-0006 §5.2.1; PNT-0008/0009).

### 1.2 Punti d’ingresso (contratto seedbc)

| Modulo | Procedura Seed di profilo | Ruolo nel seedbc exit42 |
| --- | --- | --- |
| `taleas` | `TaleasExit42` | Valore di `uscita` a `halt` = TALO 177 byte |
| `taleld` | equivalente documentale su canone (`Taleld` + `TaloCanone`) | `uscita` = Mach-O pre 20480 byte |

Il campo header `ingresso` punta all’offset relativo del **frame radice**
eseguito dalla VM (`_ingresso` in MAPPA). Nei golden C2: `ingresso = 0`.

---

## 2. Passo 1–2 — Lexer e parser

1. Alfabeto, token, produzioni, FIRST/FOLLOW: **PNT-0008** (Accettata).
2. Rifiuto deterministico su grammatica invalida: stessi codici / corpus
   negativo documentati con PNT-0008 (`docs/normativa/vettori/negativi/seed/`
   ove presenti). Il lower **non** emette seedbc su rifiuto.
3. AST: elenco ordinato di `DichiarazioneProcedura` (corpo = proposizioni
   `sia` / `se` / `mentre` / `restituisce`).

Questa SPEC non ridichiarare la grammatica: cita PNT-0008.

---

## 3. Passo 3 — IR procedure

### 3.1 Modulo IR

```text
ModuloIR {
  nome_modulo : Testo          // nome file senza .seed
  procedure   : Elenco[ProcIR]
  ingresso    : Identificatore // TaleasExit42 | stub taleld profilo
}
```

### 3.2 Procedura IR

```text
ProcIR {
  nome       : Identificatore
  parametri  : Elenco[Identificatore]   // ordine dichiarativo = slot 0..arity-1
  locali     : Elenco[Identificatore]   // da `sia` nel corpo (slot successivi)
  corpo      : Elenco[StmtIR]
  restituisce: TipoIR                   // da `restituisce Tipo` in firma
}
```

Visibilità: tutte le `procedura` del modulo (PNT-0009 §5.3); risoluzione per
nome nell’ambito del file.

### 3.3 Statement / espressione IR (minimo exit42)

| Forma Seed | Forma IR tipica |
| --- | --- |
| `sia x = E.` | `Assegna(slot(x), E)` |
| `se C; allora A; altrimenti B` | `Se(C, A, B)` |
| `mentre C; ripeti Corpo.` | `Mentre(C, Corpo)` |
| `restituisce E.` | `Restituisci(E)` |
| chiamata `F(a, …)` | `Chiama(F, [a, …])` |
| letterale / aritmetica / `e[i]` / `a più b` | nodi espressione allineati a SPEC-vm |

Tipi IR: `Naturale64` (e sottoinsiemi `Byte`) e `Elenco[Byte]` — unici tag
valore della VM (SPEC-seed-vm §1.2).

### 3.4 Allocazione slot (ABI frame)

Allineata a SPEC-seed-vm §2:

- `slot[0 .. arity)` = parametri sinistra→destra;
- `slot[arity .. N)` = locali nell’ordine di prima `sia` nel corpo;
- `carica k` / `deposita k` (`0x50` / `0x51`, `imm16`) usano `k` come indice
  slot;
- `N` deve essere sufficiente al profilo; lettura di slot non scritto →
  trappola VM `TALE-E-SEEDVM-0012` (il lower non deve emettere tali letture
  nei percorsi validi exit42).

---

## 4. Passo 4 — Emissione seedbc v1

### 4.1 Header (32 byte LE)

Allineato a [`seedbc-v1.md`](../../docs/normativa/vettori/seedbc-v1.md):

| Campo | Valore profilo exit42 (golden) |
| --- | --- |
| `magia` | `SBCv` (`53 42 43 76`) |
| `versione_formato` | `1` |
| `ordine_byte` | `1` |
| `riservato0` | `0` |
| `offset_codice` | `32` |
| `dimensione_codice` | lunghezza SezioneCodice |
| `ingresso` | `0` (offset relativo di `_ingresso`) |
| `dimensione_file` | `32 + dimensione_codice` |

Nessun padding tra header e codice nei golden (`offset_codice = 32`).

### 4.2 Stream istruzioni

Ogni istruzione: `opcode` u8 + operando secondo classe in
`seedbc-opcode.yml` (`versione_opcode: 1`). Solo id elencati lì; opcode
sconosciuto = errore di lower (non inventare id).

### 4.3 `rel32` (call e salti)

Per `call` (`0x20`), `salto` (`0x34`), `salto_se_zero` (`0x35`),
`salto_se_nonzero` (`0x36`):

```text
rel32 = destinazione - (indirizzo_byte_successivo_all_operando)
```

con `destinazione` e indirizzi **relativi all’inizio della SezioneCodice**,
signed 32 bit LE (seedbc-v1 § SezioneCodice).  
Equivale a: dopo aver letto i 4 byte dell’operando, `IP ← IP + rel32` dove
`IP` è già avanzato oltre l’operando.

Destinazione fuori SezioneCodice → seedbc illegale (VM: `TALE-E-SEEDVM-0008`).

### 4.4 ABI chiamata (`call` / `ret`) — layout strutturato

Quando si emettono procedure disgiunte (layout **strutturato**, non usato dai
golden C2 attuali):

1. Prima di `call`: in cima allo stack esattamente `arity` argomenti
   (argomento 0 più in basso; SPEC-seed-vm §2.2).
2. `call rel32` crea frame, poppa gli argomenti negli slot, salta all’entry.
3. Prima di `ret` (`0x21`): un valore risultato in cima (anche `Elenco` vuoto).
4. Ogni `procedura … restituisce Tipo` abbassa a percorso che termina con
   `ret` (o, sul solo frame radice del profilo, con `halt` — mai `ret` sul
   radice senza halt: `TALE-E-SEEDVM-0005`).

### 4.5 `halt` (`0xFE`)

Precondizione semantica (SPEC-seed-vm §5): cima stack = `ELENCO` = buffer di
uscita. Effetto: pop → `uscita`; fine esecuzione.  
Nel profilo exit42 il frame radice **deve** terminare con `halt` (non con
`ret`).

### 4.6 Pattern di abbassamento (costrutti → opcode)

| Costrutto Seed / IR | Opcode tipici (`seedbc-opcode.yml`) |
| --- | --- |
| Letterale `Naturale64` / piccolo | `push_u64` (`0x02`) o `push_u8` (`0x01`) |
| `[]` | `elenco_vuoto` (`0x14`) |
| mono-byte da `NAT` | `da_byte` (`0x15`) |
| `a più b` / `Unisci` | `concat` (`0x13`) |
| `Pack16`/`Pack32`/`Pack64` | `pack16`/`pack32`/`pack64` |
| `e[i]` | `indice` (`0x16`) |
| `più`/`meno`/`per`/`diviso` | `piu`/`meno`/`per`/`diviso` |
| confronti | `uguale`…`maggiore` |
| `se` / `mentre` | confronti + `salto*` (`rel32`) |
| `sia` / uso variabile | `deposita` / `carica` (`imm16`) |
| chiamata procedura | `call` (`rel32`) + `ret` |
| fine profilo (uscita) | `halt` |

**Letterali lunghi** (`TestoCanoneA64`, payload TALO/Mach-O, …): in v1 **non**
esiste opcode pool (`ELENCO_DA_POOL` in SPEC-vm è mappa semantica; il lessico
numerico congelato non lo espone). Forma ammessa e usata dai golden:

- costruzione con `elenco_vuoto` + (`push_*` + `da_byte`|`pack*` + `concat`)*; oppure
- forma equivalente **fissata** dal golden C2 (vedi §5).

---

## 5. Profilo exit42 — layout **flattened** (vincolante per D4)

I binari C2 nel tree collassano la catena di `procedura` in un unico stream da
`_ingresso` a `halt`, **senza** `call`/`ret` verso etichette nominate. La MAPPA
segna le procedure con offset `n/d`.

### 5.1 `taleas.seed` → `taleas.seedbc.bin`

Comportamento osservabile del golden (misurato):

```text
elenco_vuoto
( push_u8 imm8 ; da_byte ; concat ) × 177   // byte del TALO canone in ordine
halt
```

- Header: `offset_codice=32`, `dimensione_codice=710`, `ingresso=0`,
  `dimensione_file=742`.
- Nessun `call`/`ret`/`carica`/`deposita`/salto.
- Semantica: equivalente a valutare `TaleasExit42()` e porre il risultato in
  cima allo stack prima di `halt` (uscita = `exit42.talo.bin`).

Il lower accettato da §0 deve riprodurre **questa** sequenza di byte, non una
riscrittura strutturata della pipeline `Passo1…Passo4`.

### 5.2 `taleld.seed` → `taleld.seedbc.bin`

Comportamento osservabile del golden (misurato): stream che costruisce i
20480 byte Mach-O pre-firma con `push_u64`, `pack32`, `concat`, e segmenti di
zeri via `elenco_vuoto` / `carica`/`deposita` / confronti / `salto*` / `da_byte`,
terminato da `halt`. Nessun `call`/`ret`.

- Header: `offset_codice=32`, `dimensione_codice=1898`, `ingresso=0`,
  `dimensione_file=1930`.
- Semantica: equivalente all’ingresso profilo su canone TALO → prefirma
  (`exit42.macho.pre.bin`).

Dettaglio offset per-procedura: [`MAPPA-seedbc.md`](../seed/MAPPA-seedbc.md).

### 5.3 Relazione flattened ↔ strutturato

Norma: [PNT-0012](../../docs/normativa/proposte/PNT-0012-seedbc-strutturato.md)
(**Accettata**). Affiancamento: i C2 flattened restano regressione D; i golden
strutturati ufficiali sono `abbassa.seedbc.*` / `abbassa-taleld.seedbc.*`
(PNT-0012 §5.4/§5.6). Un bump C2 richiede PNT-0012 §5.5.

| Aspetto | Flattened (C2 / accettazione D) | Strutturato (PNT-0012) |
| --- | --- | --- |
| Entry procedure | `n/d` (solo `_ingresso`) | offset dedicati + `call`/`ret` |
| Byte vs golden C2 | **identici** obbligatori (oracolo D) | non richiesti vs C2; `abbassa*` ≡ uscita C2 a `halt` |
| Equivalenza VM | stesso `uscita` a `halt` | stesso `uscita` a `halt` |
| Opcode/header | seedbc v1 invariato | seedbc v1 invariato (finché non serve pool/sezioni) |

---

## 6. Diagnosi del lower (documentali)

| Codice | Condizione |
| --- | --- |
| `TALE-E-SEEDLOW-0001` | Rifiuto lexer/parser (PNT-0008) |
| `TALE-E-SEEDLOW-0002` | Modulo non conforme PNT-0009 (duplicati, niente ingresso profilo, …) |
| `TALE-E-SEEDLOW-0003` | Nome procedura / variabile irrisolto |
| `TALE-E-SEEDLOW-0004` | Tipo o arità incongruente rispetto al profilo |
| `TALE-E-SEEDLOW-0005` | Overflow `rel32` o destinazione fuori codice |
| `TALE-E-SEEDLOW-0006` | Tentativo di emettere opcode/id non in `seedbc-opcode.yml` v1 |
| `TALE-E-SEEDLOW-0007` | Uscita ≠ golden byte-identico (solo oracolo / verifica D4) |

Su 0001–0006: nessun file seedbc di successo. Su 0007: fallimento della prova
di riproducibilità, non della VM.

---

## 7. Fuori ambito (questa SPEC)

- Implementazione `strumenti/seed-lower.py` e target Make (Onda D4 — fatta).
- Job CI / smoke e2e (Onda D5 — fatta; vedi `onda-d/LEGGIMI.md`).
- Lower **prodotto** in nucleo/hex o Seed-su-VM (Onda E).
- Estensione formato (nuova sezione, pool, `versione_formato` > 1): richiede
  PNT dedicata — **non** aperta da D3.
- Grammatica TALE oltre Seed; PNT-0011 concorrenza.

---

## 8. Riferimenti di lavoro

- [`SPEC-seed-vm.md`](SPEC-seed-vm.md) — stack, frame, halt, trappole
- [`MAPPA-seedbc.md`](../seed/MAPPA-seedbc.md) — contratto lower ↔ golden
- [`seedbc-v1.md`](../../docs/normativa/vettori/seedbc-v1.md) — contenitore
- [`seedbc-opcode.yml`](../../docs/normativa/vettori/seedbc-opcode.yml) — lessico id
- [`taleas.seed`](../seed/taleas.seed), [`taleld.seed`](../seed/taleld.seed)
- Issue tracking: [#10](https://github.com/gpicchiarelli/TALE/issues/10) (Onda D)

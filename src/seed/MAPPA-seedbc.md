# MAPPA-seedbc — routine Seed ↔ offset SezioneCodice (profilo exit42)

Abbassamento **documentato** (Onda C / C2c): corrispondenza tra le routine dei
sorgenti ufficiali `.seed` e le etichette / offset relativi nella
**SezioneCodice** dei file seedbc. Non è un’implementazione ospite di
`taleas` / `taleld` ([PNT-0005](../../docs/normativa/proposte/PNT-0005-strumenti-in-tale.md)).

| Campo | Valore |
| --- | --- |
| Profilo | exit42 |
| Formato | seedbc v1 ([`seedbc-v1.md`](../../docs/normativa/vettori/seedbc-v1.md)) |
| Lessico opcode | [`seedbc-opcode.yml`](../../docs/normativa/vettori/seedbc-opcode.yml) (`versione_opcode: 1`) |
| Norma | [PNT-0007](../../docs/normativa/proposte/PNT-0007-seed-vm.md) (Accettata) |
| Semantica VM | [`SPEC-seed-vm.md`](../bootstrap/SPEC-seed-vm.md) |
| Artefatti C2a / C2b | `taleas.seedbc.bin`, `taleld.seedbc.bin` (+ `.hex`) |

## Nota sugli offset (stato C2c)

In questo worktree **non** sono presenti i binari C2a/C2b. Gli **offset relativi**
nella SezioneCodice sono quindi **placeholder** (`TBD`). L’ordine delle etichette,
i ruoli e il layout opcode previsto restano vincolanti per il lower; gli offset
numerici finali si **allineano** ai bin quando C2a/C2b li pubblicano (e si
aggiornano qui in un passaggio successivo senza cambiare i nomi etichetta).

Convenzione placeholder:

| Simbolo | Significato |
| --- | --- |
| `TBD` | Offset relativo (byte dall’inizio SezioneCodice) da leggere da `.seedbc.bin` |
| `ingresso` | Campo header `ingresso` ([seedbc-v1](../../docs/normativa/vettori/seedbc-v1.md)): offset relativo del primo opcode eseguito |
| `call → Etichetta` | `call` (`0x20`, operando `rel32`) verso l’entry dell’etichetta |

## Layout file seedbc (comune)

Allineato a [seedbc-v1.md](../../docs/normativa/vettori/seedbc-v1.md):

```text
IntestazioneSeedbc   (32 byte; magia SBCv; versione_formato=1; LE)
SezioneCodice        (dimensione_codice byte; offset_codice tipico = 32)
```

- Endianness: little-endian.
- Stream istruzioni: `opcode` u8 + operando secondo classe in
  [`seedbc-opcode.yml`](../../docs/normativa/vettori/seedbc-opcode.yml).
- `call` / salti: `rel32` = spiazzamento con segno rispetto al **byte successivo**
  all’operando (seedbc-v1 § SezioneCodice).
- Terminazione profilo exit42: `halt` (`0xFE`) con `Elenco[Byte]` in cima allo
  stack (SPEC-seed-vm §5; PNT-0007 §5.4).

### Opcode usati dal profilo (riferimento rapido)

| Id | Mnemonico | Classe | Uso tipico Seed |
| ---: | --- | --- | --- |
| `0x01` | `push_u8` | imm8 | letterali byte piccoli |
| `0x02` | `push_u64` | imm64 | `Naturale64`, indici, costanti encode |
| `0x10`–`0x12` | `pack16` / `pack32` / `pack64` | nessuno | `Pack16` / `Pack32` / `Pack64` |
| `0x13` | `concat` | nessuno | `Unisci` / `a più b` su `Elenco[Byte]` |
| `0x14` | `elenco_vuoto` | nessuno | `[]` |
| `0x15` | `da_byte` | nessuno | elenco mono-byte da `NAT`/`Byte` |
| `0x16` | `indice` | nessuno | `e[i]` |
| `0x20` / `0x21` | `call` / `ret` | rel32 / nessuno | routine Seed |
| `0x30`–`0x33` | `uguale`…`maggiore` | nessuno | confronti |
| `0x34`–`0x36` | `salto` / `salto_se_zero` / `salto_se_nonzero` | rel32 | `se` / `mentre` |
| `0x40`–`0x43` | `piu` / `meno` / `per` / `diviso` | nessuno | aritmetica `Naturale64` |
| `0x50` / `0x51` | `carica` / `deposita` | imm16 | `sia` → slot frame |
| `0xFE` | `halt` | nessuno | buffer uscita |

Letterali lunghi (`TestoCanoneA64`, `TaloCanone`, …): sequenza `elenco_vuoto` +
`push_*` + `da_byte` + `concat` (o forma equivalente fissata dal lower C2a/C2b);
non esiste opcode pool dedicato in `seedbc-opcode.yml` v1.

---

## 1. `taleas.seedbc` ← `taleas.seed`

| Artefatto | Percorso atteso |
| --- | --- |
| Sorgente | [`taleas.seed`](taleas.seed) |
| Seedbc | `taleas.seedbc.bin` (+ `.hex`) — ownership C2a |
| Uscita `halt` | 177 byte = `docs/normativa/vettori/exit42.talo.bin` |

### 1.1 Punto d’ingresso e stub radice

| Etichetta | Offset rel. | Ruolo | Abbassamento previsto |
| --- | ---: | --- | --- |
| `_ingresso` | = header `ingresso` (`TBD`, tipicamente `0`) | Frame radice del profilo | `call` → `TaleasExit42`; poi `halt` sul `Elenco[Byte]` restituito |
| `TaleasExit42` | `TBD` | Convenienza Seed: `Taleas(TestoCanoneA64())` | `call TestoCanoneA64`; `call Taleas`; `ret` |

Header atteso (dopo C2a): `versione_formato=1`, `ordine_byte=1`,
`offset_codice=32` (o multiplo di 8 ≥ 32), `ingresso` = offset di `_ingresso`.

### 1.2 Mappa routine → etichetta / offset

Ordine di layout **previsto** (helpers prima, pipeline poi). Offset da allineare
al bin C2a.

| # | Routine Seed | Etichetta seedbc | Offset rel. | Arità (slot) | Ruolo |
| ---: | --- | --- | ---: | --- | --- |
| 1 | `Resto256` | `Resto256` | `TBD` | 1 → 1 | `n meno ((n diviso 256) per 256)` |
| 2 | `ByteDi` | `ByteDi` | `TBD` | 1 → 1 | wrapper su `Resto256` |
| 3 | `Unisci` | `Unisci` | `TBD` | 2 → 1 | `concat` (`0x13`) |
| 4 | `Pack16` | `Pack16` | `TBD` | 1 → 1 | `pack16` o due `ByteDi` + `concat` |
| 5 | `Pack32` | `Pack32` | `TBD` | 1 → 1 | `pack32` (`0x11`) preferito |
| 6 | `UgualeIntervallo` | `UgualeIntervallo` | `TBD` | 5 → 1 | ciclo `mentre` + `indice` + `diverso` + salti |
| 7 | `TestoCanoneA64` | `TestoCanoneA64` | `TBD` | 0 → 1 | letterale 171 byte UTF-8 canone A64 |
| 8 | `TokenExit42` | `TokenExit42` | `TBD` | 0 → 1 | stream token 27 byte profilo |
| 9 | `Passo1Lexer` | `Passo1Lexer` | `TBD` | 1 → 1 | SPEC passo 1; rifiuto → `[]` |
| 10 | `Passo2Analizzatore` | `Passo2Analizzatore` | `TBD` | 1 → 1 | SPEC passo 2; AST fisso exit42 |
| 11 | `EncodeMovz64` | `EncodeMovz64` | `TBD` | 3 → 1 | formula MOVZ_64 |
| 12 | `EncodeSvc` | `EncodeSvc` | `TBD` | 1 → 1 | formula SVC |
| 13 | `Passo3Encode` | `Passo3Encode` | `TBD` | 1 → 1 | SPEC passo 3; 12 byte codice |
| 14 | `PayloadStringhe` | `PayloadStringhe` | `TBD` | 0 → 1 | `_\0inizio\0` (9 byte) |
| 15 | `RecordSimboloInizio` | `RecordSimboloInizio` | `TBD` | 0 → 1 | record simbolo TALO |
| 16 | `DescrittoreCodice` | `DescrittoreCodice` | `TBD` | 0 → 1 | descrittore sezione codice |
| 17 | `DescrittoreSimboli` | `DescrittoreSimboli` | `TBD` | 0 → 1 | descrittore simboli |
| 18 | `DescrittoreStringhe` | `DescrittoreStringhe` | `TBD` | 0 → 1 | descrittore stringhe |
| 19 | `IntestazioneTalo` | `IntestazioneTalo` | `TBD` | 1 → 1 | header TALO + impronta |
| 20 | `Passo4WriterTalo` | `Passo4WriterTalo` | `TBD` | 1 → 1 | SPEC passo 4 writer |
| 21 | `VerificaTaloExit42` | `VerificaTaloExit42` | `TBD` | 1 → 1 | `UgualeIntervallo` vs canone 177 |
| 22 | `Taleas` | `Taleas` | `TBD` | 1 → 1 | pipeline completa A64→TALO |
| 23 | `TaleasExit42` | `TaleasExit42` | `TBD` | 0 → 1 | ingresso profilo (vedi §1.1) |
| — | _(sintetica)_ | `_ingresso` | `TBD` | 0 | `call TaleasExit42` + `halt` |

### 1.3 Catena di chiamate (profilo)

```text
_ingresso
  └─ call TaleasExit42
        ├─ call TestoCanoneA64
        └─ call Taleas
              ├─ call Passo1Lexer ──► TestoCanoneA64, UgualeIntervallo, TokenExit42
              ├─ call Passo2Analizzatore ──► TokenExit42, UgualeIntervallo
              ├─ call Passo3Encode ──► EncodeMovz64, EncodeSvc, Pack32, Unisci
              ├─ call Passo4WriterTalo ──► descrittori, Pack*, Unisci, …
              └─ call VerificaTaloExit42 ──► UgualeIntervallo (+ letterale canone)
  └─ halt   // uscita = TALO 177 byte
```

Helpers aritmetici / pack (`Resto256`, `ByteDi`, `Pack16`, `Pack32`, `Unisci`)
sono foglie o quasi-foglie raggiungibili da più routine.

### 1.4 Pattern opcode per classe di routine (taleas)

| Classe Seed | Pattern seedbc tipico |
| --- | --- |
| Aritmetica pura (`Resto256`, encode) | `carica` slot; `push_u64` costanti; `diviso`/`per`/`meno`/`piu`; `ret` |
| Pack | `carica` → `pack16`/`pack32` → `ret` (oppure `call ByteDi` + `da_byte` + `concat`) |
| `Unisci` | `carica` 0, `carica` 1, `concat`, `ret` |
| Letterale `Elenco` | costruzione con `elenco_vuoto` / `da_byte` / `concat` (o bulk fissato dal lower) |
| `se` / `mentre` | confronti `0x30`–`0x33` + `salto_se_zero` / `salto_se_nonzero` / `salto` |
| `sia` | `deposita` / `carica` con indice slot imm16 |
| Rifiuto `[]` | `elenco_vuoto` + `ret` (o salto al path vuoto) |

---

## 2. `taleld.seedbc` ← `taleld.seed`

| Artefatto | Percorso atteso |
| --- | --- |
| Sorgente | [`taleld.seed`](taleld.seed) |
| Seedbc | `taleld.seedbc.bin` (+ `.hex`) — ownership C2b |
| Uscita `halt` | 20480 byte = `docs/normativa/vettori/exit42.macho.pre.bin` |

### 2.1 Punto d’ingresso e stub radice

Nel `.seed` il punto d’ingresso dichiarato è `Taleld(ingresso)`
([`taleld.LEGGIMI.md`](taleld.LEGGIMI.md)). Per il profilo exit42 puro (canone
già in costante, SPEC-seed-vm §5.2) il seedbc espone uno **stub sintetico**
non presente come routine nominata nel testo Seed:

| Etichetta | Offset rel. | Ruolo | Abbassamento previsto |
| --- | ---: | --- | --- |
| `_ingresso` | = header `ingresso` (`TBD`) | Frame radice profilo | `call TaloCanone`; `call Taleld`; `halt` |
| _(sintetica)_ | — | Equiv. documentale `TaleldExit42` | `Taleld(TaloCanone())` → Mach-O pre 20480 byte |

### 2.2 Mappa routine → etichetta / offset

| # | Routine Seed | Etichetta seedbc | Offset rel. | Arità | Ruolo |
| ---: | --- | --- | ---: | --- | --- |
| 1 | `Resto256` | `Resto256` | `TBD` | 1 → 1 | resto modulo 256 |
| 2 | `ByteDi` | `ByteDi` | `TBD` | 1 → 1 | byte basso |
| 3 | `Unisci` | `Unisci` | `TBD` | 2 → 1 | `concat` |
| 4 | `Pack32` | `Pack32` | `TBD` | 1 → 1 | `pack32` |
| 5 | `Basso32` | `Basso32` | `TBD` | 1 → 1 | maschera 32 bit via div/mul/sub |
| 6 | `Pack64` | `Pack64` | `TBD` | 1 → 1 | `pack64` (`0x12`) o due `Pack32` |
| 7 | `Zeri` | `Zeri` | `TBD` | 1 → 1 | ciclo: `n` byte zero |
| 8 | `Leggi16` | `Leggi16` | `TBD` | 2 → 1 | due `indice` + `piu`/`per` |
| 9 | `Leggi32` | `Leggi32` | `TBD` | 2 → 1 | due `Leggi16` |
| 10 | `Leggi64` | `Leggi64` | `TBD` | 2 → 1 | due `Leggi32` |
| 11 | `UgualeIntervallo` | `UgualeIntervallo` | `TBD` | 5 → 1 | come taleas |
| 12 | `TaloCanone` | `TaloCanone` | `TBD` | 0 → 1 | letterale 177 byte TALO golden |
| 13 | `ValidaTalo` | `ValidaTalo` | `TBD` | 1 → 1 | controlli campo + payload canone |
| 14 | `NomeSegmentoPagezero` | `NomeSegmentoPagezero` | `TBD` | 0 → 1 | nome 16 byte |
| 15 | `NomeSegmentoText` | `NomeSegmentoText` | `TBD` | 0 → 1 | nome 16 byte |
| 16 | `NomeSezioneText` | `NomeSezioneText` | `TBD` | 0 → 1 | nome 16 byte |
| 17 | `NomeSegmentoLinkedit` | `NomeSegmentoLinkedit` | `TBD` | 0 → 1 | nome 16 byte |
| 18 | `PayloadCodice` | `PayloadCodice` | `TBD` | 0 → 1 | 12 byte A64 exit42 |
| 19 | `DylinkerPercorso` | `DylinkerPercorso` | `TBD` | 0 → 1 | path dyld padded |
| 20 | `UuidFisso` | `UuidFisso` | `TBD` | 0 → 1 | UUID fisso profilo |
| 21 | `ComandoPagezero` | `ComandoPagezero` | `TBD` | 0 → 1 | LC_SEGMENT_64 PAGEZERO |
| 22 | `ComandoSezioneText` | `ComandoSezioneText` | `TBD` | 0 → 1 | section `__text` |
| 23 | `ComandoText` | `ComandoText` | `TBD` | 0 → 1 | LC_SEGMENT_64 TEXT |
| 24 | `ComandoLinkedit` | `ComandoLinkedit` | `TBD` | 0 → 1 | LC_SEGMENT_64 LINKEDIT |
| 25 | `ComandoDyldInfo` | `ComandoDyldInfo` | `TBD` | 0 → 1 | LC_DYLD_INFO_ONLY + zeri |
| 26 | `ComandoSymtab` | `ComandoSymtab` | `TBD` | 0 → 1 | LC_SYMTAB |
| 27 | `ComandoDysymtab` | `ComandoDysymtab` | `TBD` | 0 → 1 | LC_DYSYMTAB + zeri |
| 28 | `ComandoDylinker` | `ComandoDylinker` | `TBD` | 0 → 1 | LC_LOAD_DYLINKER |
| 29 | `ComandoUuid` | `ComandoUuid` | `TBD` | 0 → 1 | LC_UUID |
| 30 | `ComandoBuildVersion` | `ComandoBuildVersion` | `TBD` | 0 → 1 | LC_BUILD_VERSION |
| 31 | `ComandoSourceVersion` | `ComandoSourceVersion` | `TBD` | 0 → 1 | LC_SOURCE_VERSION |
| 32 | `ComandoMain` | `ComandoMain` | `TBD` | 0 → 1 | LC_MAIN |
| 33 | `IntestazioneMachO` | `IntestazioneMachO` | `TBD` | 0 → 1 | mach_header_64 |
| 34 | `ComandiCaricamento` | `ComandiCaricamento` | `TBD` | 0 → 1 | concat di tutti i LC |
| 35 | `EmettiMachOPrefirma` | `EmettiMachOPrefirma` | `TBD` | 0 → 1 | immagine 20480 byte |
| 36 | `VerificaPrefirma` | `VerificaPrefirma` | `TBD` | 1 → 1 | controlli minimi pre-firma |
| 37 | `Taleld` | `Taleld` | `TBD` | 1 → 1 | valida TALO → emetti Mach-O |
| — | _(sintetica)_ | `_ingresso` | `TBD` | 0 | `TaloCanone` + `Taleld` + `halt` |

### 2.3 Catena di chiamate (profilo)

```text
_ingresso
  ├─ call TaloCanone
  └─ call Taleld
        ├─ call ValidaTalo ──► TaloCanone, UgualeIntervallo, Leggi16/32/64, indice
        ├─ call EmettiMachOPrefirma
        │     ├─ IntestazioneMachO, ComandiCaricamento (→ Comando*)
        │     ├─ Zeri, PayloadCodice, Unisci, Pack32/Pack64
        │     └─ …
        └─ call VerificaPrefirma ──► Leggi32/64, indice
  └─ halt   // uscita = Mach-O pre 20480 byte
```

### 2.4 Pattern opcode aggiuntivi (taleld)

| Classe Seed | Pattern seedbc tipico |
| --- | --- |
| `Pack64` / `Basso32` | `pack64` oppure `call Pack32` ×2 + `concat`; aritmetica `2^32` |
| `Leggi16/32/64` | `indice` + `push_u64` 256/65536/… + `per`/`piu` |
| `Zeri(n)` | `elenco_vuoto`; ciclo `mentre` + `da_byte(0)` + `concat` |
| Catena LC Mach-O | molte `call` a builder + `Unisci`/`concat` |

---

## 3. Allineamento ai binari (checklist post-C2a/C2b)

Quando `taleas.seedbc.bin` / `taleld.seedbc.bin` sono nel tree:

1. Verificare header (`magia`, `versione_formato`, `offset_codice`, `ingresso`,
   `dimensione_codice`) contro [seedbc-v1.md](../../docs/normativa/vettori/seedbc-v1.md).
2. Sostituire ogni `TBD` di questa mappa con l’offset relativo reale
   (disassemblaggio stream secondo [`seedbc-opcode.yml`](../../docs/normativa/vettori/seedbc-opcode.yml)).
3. Confermare che `ingresso` punti a `_ingresso` e che il primo `call` raggiunga
   `TaleasExit42` / (`TaloCanone`+`Taleld`).
4. Non modificare `.bin`/`.hex` da C2c: ownership esclusiva di questa mappa è
   solo il presente file Markdown.

Validazione formato (senza eseguire la VM): ownership C2d
(`strumenti/verifica-seedbc.py`, `make verifica-seedbc`).

---

## 4. Riferimenti

- [PNT-0007](../../docs/normativa/proposte/PNT-0007-seed-vm.md) — VM seedbc, ABI stack, opcode minimi
- [PNT-0005](../../docs/normativa/proposte/PNT-0005-strumenti-in-tale.md) — vietato `taleas`/`taleld` ospite
- [PNT-0006](../../docs/normativa/proposte/PNT-0006-tale-seed.md) — sorgenti `.seed`
- [`seedbc-v1.md`](../../docs/normativa/vettori/seedbc-v1.md) — contenitore LE, SezioneCodice, `rel32`
- [`seedbc-opcode.yml`](../../docs/normativa/vettori/seedbc-opcode.yml) — id → mnemonico
- [`SPEC-seed-vm.md`](../bootstrap/SPEC-seed-vm.md) — semantica, halt, criterio exit42
- [`taleas.seed`](taleas.seed), [`taleld.seed`](taleld.seed), [`LEGGIMI.md`](LEGGIMI.md)

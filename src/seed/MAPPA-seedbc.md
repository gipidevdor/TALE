# MAPPA-seedbc — sorgenti Seed ↔ artefatti seedbc

Abbassamento **documentato** (Onda C / C2): corrispondenza tra le procedure dei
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
| Lower (SPEC) | [`SPEC-seed-lower.md`](../bootstrap/SPEC-seed-lower.md) (Onda D3) |
| Artefatti C2 | `taleas.seedbc.bin`, `taleld.seedbc.bin` (+ `.hex`) — presenti in tree |

## Contratto lower (Onda D3 / D4)

Il lower `.seed` → seedbc è definito in
[`SPEC-seed-lower.md`](../bootstrap/SPEC-seed-lower.md). Contratto verso questa
mappa e i golden:

| Vincolo | Regola |
| --- | --- |
| Accettazione D4 | L’uscita del lower (oracolo incluso) deve essere **byte-identica** a `taleas.seedbc.bin` e `taleld.seedbc.bin` |
| Layout attuale | **Flattened** C2: solo `_ingresso` a offset `0`; procedure nominate = `n/d` |
| Layout strutturato | Ufficiale per `abbassa*`, `talec*` e `taleld-strutturato` (PNT-0012 Accettata); C2 flattened invariati |
| Formato | Nessuna estensione opcode/header in D3: seedbc v1 + `versione_opcode: 1` invariati |
| Lessico Seed | `procedura` / `restituisce` (PNT-0006 / 0008 / 0009) |

Preferire sempre il criterio **byte-identico** ai `.seedbc.bin` C2 esistenti.
Equivalenza semantica VM (stesso `uscita` a `halt`) **non** basta per chiudere
D4 se i byte differiscono.

## Nota sugli offset (stato post-C2)

I binari C2 sono nel tree. Header misurati (LE):

| Artefatto | `offset_codice` | `dimensione_codice` | `ingresso` | `dimensione_file` |
| --- | ---: | ---: | ---: | ---: |
| `taleas.seedbc.bin` | 32 | 710 | **0** | 742 |
| `taleld.seedbc.bin` | 32 | 1898 | **0** | 1930 |

Layout C2 effettivo: **stream flattened** da `_ingresso` (= header `ingresso` =
`0`) fino a `halt`, senza `call`/`ret` verso etichette nominate. Quindi:

| Simbolo | Significato |
| --- | --- |
| offset numerico | Offset relativo (byte dall’inizio SezioneCodice) letto dal `.seedbc.bin` |
| `n/d` | Procedura **non disgiunta** nel bin C2 flattened (nessun entry dedicato) |
| `ingresso` | Campo header `ingresso`: offset relativo del primo opcode eseguito |
| `call → Etichetta` | `call` (`0x20`, operando `rel32`) verso l’entry dell’etichetta (layout strutturato futuro) |

La tabella «layout previsto» sotto resta vincolante per un lower strutturato
successivo; gli offset per-procedura restano `n/d` finché il bin non espone
entry separate. Non inventare offset fittizi. Per l’accettazione Onda D vedi
§ Contratto lower e [`SPEC-seed-lower.md`](../bootstrap/SPEC-seed-lower.md) §0 / §5.

## Layout file seedbc (comune)

Allineato a [seedbc-v1.md](../../docs/normativa/vettori/seedbc-v1.md) e ai bin:

```text
IntestazioneSeedbc   (32 byte; magia SBCv; versione_formato=1; LE)
SezioneCodice        (dimensione_codice byte; offset_codice = 32)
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
| `0x20` / `0x21` | `call` / `ret` | rel32 / nessuno | procedura Seed |
| `0x30`–`0x33` | `uguale`…`maggiore` | nessuno | confronti |
| `0x34`–`0x36` | `salto` / `salto_se_zero` / `salto_se_nonzero` | rel32 | `se` / `mentre` |
| `0x40`–`0x43` | `piu` / `meno` / `per` / `diviso` | nessuno | aritmetica `Naturale64` |
| `0x50` / `0x51` | `carica` / `deposita` | imm16 | `sia` → slot frame |
| `0xFE` | `halt` | nessuno | buffer uscita |

Letterali lunghi (`TestoCanoneA64`, `TaloCanone`, …): sequenza `elenco_vuoto` +
`push_*` + `da_byte` + `concat` (o forma equivalente fissata dal lower C2);
non esiste opcode pool dedicato in `seedbc-opcode.yml` v1.

---

## 1. `taleas.seedbc` ← `taleas.seed`

| Artefatto | Percorso |
| --- | --- |
| Sorgente | [`taleas.seed`](taleas.seed) |
| Seedbc | [`taleas.seedbc.bin`](taleas.seedbc.bin) (+ `.hex`) |
| Uscita `halt` | 177 byte = `docs/normativa/vettori/exit42.talo.bin` |

### 1.1 Punto d’ingresso (misurato sul bin)

| Etichetta | Offset rel. | Ruolo | Abbassamento C2 (flattened) |
| --- | ---: | --- | --- |
| `_ingresso` | **0** (= header `ingresso`) | Frame radice del profilo | `elenco_vuoto` + (`push_u8`/`da_byte`/`concat`)×177 + `halt` |
| `TaleasExit42` | `n/d` | Convenienza Seed: `Taleas(TestoCanoneA64())` | non disgiunta nel bin C2 |

Header (bin): `versione_formato=1`, `ordine_byte=1`, `offset_codice=32`,
`dimensione_codice=710`, `ingresso=0`, `dimensione_file=742`.

### 1.2 Mappa procedura → etichetta / offset

Ordine di layout **previsto** per un lower strutturato. Offset C2 = `n/d`
(flattened; vedi nota sopra).

| # | Procedura Seed | Etichetta seedbc | Offset rel. | Arità (slot) | Ruolo |
| ---: | --- | --- | ---: | --- | --- |
| 1 | `Resto256` | `Resto256` | `n/d` | 1 → 1 | `n meno ((n diviso 256) per 256)` |
| 2 | `ByteDi` | `ByteDi` | `n/d` | 1 → 1 | wrapper su `Resto256` |
| 3 | `Unisci` | `Unisci` | `n/d` | 2 → 1 | `concat` (`0x13`) |
| 4 | `Pack16` | `Pack16` | `n/d` | 1 → 1 | `pack16` o due `ByteDi` + `concat` |
| 5 | `Pack32` | `Pack32` | `n/d` | 1 → 1 | `pack32` (`0x11`) preferito |
| 6 | `UgualeIntervallo` | `UgualeIntervallo` | `n/d` | 5 → 1 | ciclo `mentre` + `indice` + `diverso` + salti |
| 7 | `TestoCanoneA64` | `TestoCanoneA64` | `n/d` | 0 → 1 | letterale 171 byte UTF-8 canone A64 |
| 8 | `TokenExit42` | `TokenExit42` | `n/d` | 0 → 1 | stream token 27 byte profilo |
| 9 | `Passo1Lexer` | `Passo1Lexer` | `n/d` | 1 → 1 | SPEC passo 1; rifiuto → `[]` |
| 10 | `Passo2Analizzatore` | `Passo2Analizzatore` | `n/d` | 1 → 1 | SPEC passo 2; AST fisso exit42 |
| 11 | `EncodeMovz64` | `EncodeMovz64` | `n/d` | 3 → 1 | formula MOVZ_64 |
| 12 | `EncodeSvc` | `EncodeSvc` | `n/d` | 1 → 1 | formula SVC |
| 13 | `Passo3Encode` | `Passo3Encode` | `n/d` | 1 → 1 | SPEC passo 3; 12 byte codice |
| 14 | `PayloadStringhe` | `PayloadStringhe` | `n/d` | 0 → 1 | `_\0inizio\0` (9 byte) |
| 15 | `RecordSimboloInizio` | `RecordSimboloInizio` | `n/d` | 0 → 1 | record simbolo TALO |
| 16 | `DescrittoreCodice` | `DescrittoreCodice` | `n/d` | 0 → 1 | descrittore sezione codice |
| 17 | `DescrittoreSimboli` | `DescrittoreSimboli` | `n/d` | 0 → 1 | descrittore simboli |
| 18 | `DescrittoreStringhe` | `DescrittoreStringhe` | `n/d` | 0 → 1 | descrittore stringhe |
| 19 | `IntestazioneTalo` | `IntestazioneTalo` | `n/d` | 1 → 1 | header TALO + impronta |
| 20 | `Passo4WriterTalo` | `Passo4WriterTalo` | `n/d` | 1 → 1 | SPEC passo 4 writer |
| 21 | `VerificaTaloExit42` | `VerificaTaloExit42` | `n/d` | 1 → 1 | `UgualeIntervallo` vs canone 177 |
| 22 | `Taleas` | `Taleas` | `n/d` | 1 → 1 | pipeline completa A64→TALO |
| 23 | `TaleasExit42` | `TaleasExit42` | `n/d` | 0 → 1 | ingresso profilo (vedi §1.1) |
| — | _(sintetica)_ | `_ingresso` | **0** | 0 | stream flattened + `halt` @ 709 |

### 1.3 Catena di chiamate (profilo strutturato previsto)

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

Nel bin C2 attuale la catena è collassata: nessuna `call`; solo costruzione
letterale dell’uscita + `halt`.

Helpers aritmetici / pack (`Resto256`, `ByteDi`, `Pack16`, `Pack32`, `Unisci`)
sono foglie o quasi-foglie raggiungibili da più procedure (layout strutturato).

### 1.4 Pattern opcode per classe di procedura (taleas)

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

| Artefatto | Percorso |
| --- | --- |
| Sorgente | [`taleld.seed`](taleld.seed) |
| Seedbc | [`taleld.seedbc.bin`](taleld.seedbc.bin) (+ `.hex`) |
| Uscita `halt` | 20480 byte = `docs/normativa/vettori/exit42.macho.pre.bin` |

### 2.1 Punto d’ingresso (misurato sul bin)

Nel `.seed` il punto d’ingresso dichiarato è `Taleld(ingresso)`
([`taleld.LEGGIMI.md`](taleld.LEGGIMI.md)). Per il profilo exit42 puro (canone
già in costante, SPEC-seed-vm §5.2) il seedbc espone uno **stub sintetico**
non presente come procedura nominata nel testo Seed:

| Etichetta | Offset rel. | Ruolo | Abbassamento C2 (flattened) |
| --- | ---: | --- | --- |
| `_ingresso` | **0** (= header `ingresso`) | Frame radice profilo | header Mach-O Pack32 + zeri/payload + `halt` |
| _(sintetica)_ | `n/d` | Equiv. documentale `TaleldExit42` | non disgiunta nel bin C2 |

Header (bin): `versione_formato=1`, `ordine_byte=1`, `offset_codice=32`,
`dimensione_codice=1898`, `ingresso=0`, `dimensione_file=1930`.

### 2.2 Mappa procedura → etichetta / offset

| # | Procedura Seed | Etichetta seedbc | Offset rel. | Arità | Ruolo |
| ---: | --- | --- | ---: | --- | --- |
| 1 | `Resto256` | `Resto256` | `n/d` | 1 → 1 | resto modulo 256 |
| 2 | `ByteDi` | `ByteDi` | `n/d` | 1 → 1 | byte basso |
| 3 | `Unisci` | `Unisci` | `n/d` | 2 → 1 | `concat` |
| 4 | `Pack32` | `Pack32` | `n/d` | 1 → 1 | `pack32` |
| 5 | `Basso32` | `Basso32` | `n/d` | 1 → 1 | maschera 32 bit via div/mul/sub |
| 6 | `Pack64` | `Pack64` | `n/d` | 1 → 1 | `pack64` (`0x12`) o due `Pack32` |
| 7 | `Zeri` | `Zeri` | `n/d` | 1 → 1 | ciclo: `n` byte zero |
| 9 | `Leggi32` | `Leggi32` | `n/d` | 2 → 1 | due `Leggi16` |
| 10 | `Leggi64` | `Leggi64` | `n/d` | 2 → 1 | due `Leggi32` |
| 11 | `UgualeIntervallo` | `UgualeIntervallo` | `n/d` | 5 → 1 | come taleas |
| 12 | `TaloCanone` | `TaloCanone` | `n/d` | 0 → 1 | letterale 177 byte TALO golden |
| 13 | `ValidaTalo` | `ValidaTalo` | `n/d` | 1 → 1 | controlli campo + payload canone |
| 14 | `NomeSegmentoPagezero` | `NomeSegmentoPagezero` | `n/d` | 0 → 1 | nome 16 byte |
| 15 | `NomeSegmentoText` | `NomeSegmentoText` | `n/d` | 0 → 1 | nome 16 byte |
| 16 | `NomeSezioneText` | `NomeSezioneText` | `n/d` | 0 → 1 | nome 16 byte |
| 17 | `NomeSegmentoLinkedit` | `NomeSegmentoLinkedit` | `n/d` | 0 → 1 | nome 16 byte |
| 18 | `PayloadCodice` | `PayloadCodice` | `n/d` | 0 → 1 | 12 byte A64 exit42 |
| 19 | `DylinkerPercorso` | `DylinkerPercorso` | `n/d` | 0 → 1 | path dyld padded |
| 20 | `UuidFisso` | `UuidFisso` | `n/d` | 0 → 1 | UUID fisso profilo |
| 21 | `ComandoPagezero` | `ComandoPagezero` | `n/d` | 0 → 1 | LC_SEGMENT_64 PAGEZERO |
| 22 | `ComandoSezioneText` | `ComandoSezioneText` | `n/d` | 0 → 1 | section `__text` |
| 23 | `ComandoText` | `ComandoText` | `n/d` | 0 → 1 | LC_SEGMENT_64 TEXT |
| 24 | `ComandoLinkedit` | `ComandoLinkedit` | `n/d` | 0 → 1 | LC_SEGMENT_64 LINKEDIT |
| 25 | `ComandoDyldInfo` | `ComandoDyldInfo` | `n/d` | 0 → 1 | LC_DYLD_INFO_ONLY + zeri |
| 26 | `ComandoSymtab` | `ComandoSymtab` | `n/d` | 0 → 1 | LC_SYMTAB |
| 27 | `ComandoDysymtab` | `ComandoDysymtab` | `n/d` | 0 → 1 | LC_DYSYMTAB + zeri |
| 28 | `ComandoDylinker` | `ComandoDylinker` | `n/d` | 0 → 1 | LC_LOAD_DYLINKER |
| 29 | `ComandoUuid` | `ComandoUuid` | `n/d` | 0 → 1 | LC_UUID |
| 30 | `ComandoBuildVersion` | `ComandoBuildVersion` | `n/d` | 0 → 1 | LC_BUILD_VERSION |
| 31 | `ComandoSourceVersion` | `ComandoSourceVersion` | `n/d` | 0 → 1 | LC_SOURCE_VERSION |
| 32 | `ComandoMain` | `ComandoMain` | `n/d` | 0 → 1 | LC_MAIN |
| 33 | `IntestazioneMachO` | `IntestazioneMachO` | `n/d` | 0 → 1 | mach_header_64 |
| 34 | `ComandiCaricamento` | `ComandiCaricamento` | `n/d` | 0 → 1 | concat di tutti i LC |
| 35 | `EmettiMachOPrefirma` | `EmettiMachOPrefirma` | `n/d` | 0 → 1 | immagine 20480 byte |
| 36 | `VerificaPrefirma` | `VerificaPrefirma` | `n/d` | 1 → 1 | controlli minimi pre-firma |
| 37 | `Taleld` | `Taleld` | `n/d` | 1 → 1 | valida TALO → emetti Mach-O |
| — | _(sintetica)_ | `_ingresso` | **0** | 0 | stream flattened + `halt` @ 1897 |

### 2.3 Catena di chiamate (profilo strutturato previsto)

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

Nel bin C2 attuale la catena è collassata in un unico stream di
`push_u64`/`pack32`/`concat` (+ cicli `Zeri` via `carica`/`deposita`/salti) +
`halt`.

### 2.4 Pattern opcode aggiuntivi (taleld)

| Classe Seed | Pattern seedbc tipico |
| --- | --- |
| `Pack64` / `Basso32` | `pack64` oppure `call Pack32` ×2 + `concat`; aritmetica `2^32` |
| `Leggi16/32/64` | `indice` + `push_u64` 256/65536/… + `per`/`piu` |
| `Zeri(n)` | `elenco_vuoto`; ciclo `mentre` + `da_byte(0)` + `concat` |
| Catena LC Mach-O | molte `call` a builder + `Unisci`/`concat` |

---

## 3. Layout strutturato ufficiale (PNT-0012 Accettata)

Artefatti misurati nel deposito. Non sostituiscono i golden C2 flattened:

| Artefatto | Ingresso | Uscita a `halt` | Byte |
| --- | --- | --- | ---: |
| [`abbassa.seedbc.bin`](abbassa.seedbc.bin) | `AbbassaFixture` | `taleas.seedbc.bin` | 8.745 |
| [`abbassa-taleld.seedbc.bin`](abbassa-taleld.seedbc.bin) | `AbbassaFixtureTaleld` | `taleld.seedbc.bin` | 8.809 |
| [`talec.seedbc.bin`](talec.seedbc.bin) | `TalecExit42` | A64 canonico | 8.123 |
| [`talec-talo.seedbc.bin`](talec-talo.seedbc.bin) | `TalecTaloExit42` | TALO canonico | 9.028 |
| [`abbassa-talec.seedbc.bin`](abbassa-talec.seedbc.bin) | `AbbassaFixtureTalec` | `talec.seedbc.bin` | 32.538 |
| [`taleld-strutturato.seedbc.bin`](taleld-strutturato.seedbc.bin) | `TaleldExit42` | Mach-O pre-firma | 5.533 |
| [`abbassa-taleld-strutturato.seedbc.bin`](abbassa-taleld-strutturato.seedbc.bin) | fixture `taleld` | `taleld-strutturato.seedbc.bin` | 22.178 |

Tutti sono sotto il `FILE_CAP` di 65.536 byte. Le procedure raggiungibili hanno
entry dedicate e usano `call`/`ret`; gli offset sono proprietà dell’emissione
deterministica e vengono controllati meccanicamente, non duplicati qui.

Rigenerazione e verifica:

```bash
python3 strumenti/seed-emit-strutturato.py --write
python3 strumenti/seed-emit-strutturato.py --talec --write
python3 strumenti/seed-emit-strutturato.py --talec-talo --write
make verifica-talec-seedbc verifica-seed-lower-prodotto verifica-seed-lower-talec
```

Norma: [PNT-0012](../../docs/normativa/proposte/PNT-0012-seedbc-strutturato.md)
(Accettata; affiancamento, non bump C2).

---

## 4. Allineamento ai binari (checklist)

Con `taleas.seedbc.bin` / `taleld.seedbc.bin` nel tree:

1. Header verificati (`magia`, `versione_formato`, `offset_codice=32`,
   `ingresso=0`, `dimensione_codice` / `dimensione_file` come tabella sopra).
2. Offset `_ingresso` = `0`; procedure nominate = `n/d` finché il lower resta
   flattened (nessuna tabella simboli in seedbc v1).
3. Confermare che lo stream termina con `halt` e che l’uscita attesa resta
   TALO 177 / Mach-O pre 20480 (smoke C3c/C3d).
4. Lower (D4): `cmp`/SHA byte-identico verso questi `.bin` (SPEC-seed-lower §0);
   non modificare `.bin`/`.hex` da questa mappa.
5. Ownership di questa mappa: solo il presente file Markdown per il contratto
   documentale; bump golden solo con PNT/issue espliciti.

Validazione formato (senza eseguire la VM):
`strumenti/verifica-seedbc.py`, `make verifica-seedbc`.

---

## 5. Riferimenti

- [PNT-0007](../../docs/normativa/proposte/PNT-0007-seed-vm.md) — VM seedbc, ABI stack, opcode minimi
- [PNT-0005](../../docs/normativa/proposte/PNT-0005-strumenti-in-tale.md) — vietato `taleas`/`taleld` ospite
- [PNT-0006](../../docs/normativa/proposte/PNT-0006-tale-seed.md) — sorgenti `.seed`; lessico `procedura` / `restituisce`
- [PNT-0008](../../docs/normativa/proposte/PNT-0008-grammatica-ll1-seed.md) — grammatica LL(1) Seed
- [PNT-0009](../../docs/normativa/proposte/PNT-0009-forma-moduli-seed.md) — forma moduli / ingressi
- [PNT-0012](../../docs/normativa/proposte/PNT-0012-seedbc-strutturato.md) — seedbc strutturato (Accettata)
- [`seedbc-v1.md`](../../docs/normativa/vettori/seedbc-v1.md) — contenitore LE, SezioneCodice, `rel32`
- [`seedbc-opcode.yml`](../../docs/normativa/vettori/seedbc-opcode.yml) — id → mnemonico
- [`SPEC-seed-vm.md`](../bootstrap/SPEC-seed-vm.md) — semantica, halt, criterio exit42
- [`SPEC-seed-lower.md`](../bootstrap/SPEC-seed-lower.md) — pipeline lower e criterio byte-identico
- [`taleas.seed`](taleas.seed), [`talec.seed`](talec.seed),
  [`taleld.seed`](taleld.seed), [`abbassa.seed`](abbassa.seed),
  [`LEGGIMI.md`](LEGGIMI.md)

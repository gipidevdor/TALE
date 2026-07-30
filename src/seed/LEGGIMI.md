# `src/seed/` — sorgenti TALE-Seed

Sorgenti ufficiali **algoritmiche** degli strumenti della catena, in lessico
[PNT-0006](../../docs/normativa/proposte/PNT-0006-tale-seed.md) §5.2.1.
Estensione file: **`.seed`**.

Sono eseguibili via oracolo Onda C (`make verifica-onda-c`) e via VM seedbc
(`make seed-run-*`); non sono ancora il prodotto `taleas`/`taleld` in TALE
(PNT-0005). Non sono implementazioni ospite.

## Indice

| File | Ruolo |
| --- | --- |
| [`abbassa.seed`](abbassa.seed) | Lower reale Seed (Passo 1–3 + emit flattened `taleas`); host di sviluppo |
| [`taleas.seed`](taleas.seed) | Assemblatore Seed, profilo exit42 → TALO v1 |
| [`taleas.seedbc.bin`](taleas.seedbc.bin) / [`.hex`](taleas.seedbc.hex) | Abbassamento seedbc v1 di `TaleasExit42` (artefatto; non sostituisce `.seed`) |
| [`taleld.seed`](taleld.seed) | Collegatore Seed, profilo exit42 → Mach-O pre-firma |
| [`taleld.LEGGIMI.md`](taleld.LEGGIMI.md) | Sezione satellite: dettaglio `taleld` |

Lessico machine-readable: [`lessico-seed-v1.yml`](../../docs/normativa/vettori/lessico-seed-v1.yml).
Verifica (non esegue Seed): `make verifica-seed`.

## `abbassa` (`abbassa.seed`)

Lower **algoritmico** in Seed (Onda E3 / slice 1B): legge un modulo `.seed` come
`Elenco[Byte]`, esegue Passo 1–3 di
[`SPEC-seed-lower.md`](../bootstrap/SPEC-seed-lower.md) (lexer / parser ridotto /
controllo modulo PNT-0009) e, per profilo `taleas` (punto d’ingresso
`TaleasExit42`), emette seedbc **flattened** byte-identico a
`taleas.seedbc.bin`.

- **Host di sviluppo:** eseguibile via
  [`seed-interprete.py`](../../strumenti/seed-interprete.py) (analogia Onda C).
- **Non** è ancora un golden `abbassa.seedbc.*` né il path prodotto su seed-vm
  (quello è slice 2 / E5). Non bumpare i `*.seedbc.*` di `taleas`/`taleld`.
- **Non** è `taleas`/`taleld` (PNT-0005). Diagnosi documentali:
  `TALE-E-SEEDLOW-*` (il Seed restituisce `[]` su rifiuto).

### Procedure principali

| Procedura | Ruolo |
| --- | --- |
| `Abbassa(ingresso, n)` | Pipeline completa: UTF-8 + lunghezza → seedbc flattened o `[]` |
| `Passo1Lexer` / `Passo2Parser` / `Passo3ControlloModulo` | Passi SPEC 1–3 |
| `EmettiSeedbcTaleasCanone` | Solo emit flattened dal TALO canone (177 byte) |
| `AbbassaFixture` / `ProvaPassiFixture` | Smoke host senza passare i byte di `taleas.seed` |

Seed v1 non espone un operatore lunghezza: il chiamante passa `n` = numero di
byte UTF-8 di `ingresso`.

### Ponte host (traccia C)

Hook di regressione:
[`strumenti/verifica-abbassa-host.py`](../../strumenti/verifica-abbassa-host.py)
— **host di sviluppo**, analogia PNT-0010 / `seed-lower.py`. **Non** è
`taleas`/`taleld`/`abbassa` prodotto né path seed-vm (slice 2). **Non**
sostituisce `make verifica-seed-lower-prodotto` (hex E2). Emissione
strutturata: norma parallela PNT-0012 (Bozza).

```text
load abbassa.seed
ingresso ← byte di src/seed/taleas.seed
uscita  ← Abbassa(ingresso, len(ingresso))
cmp uscita ≡ src/seed/taleas.seedbc.bin
```

```bash
make verifica-abbassa-host
python3 strumenti/seed-interprete.py --seed src/seed/abbassa.seed --call AbbassaFixture
python3 strumenti/seed-interprete.py --seed src/seed/abbassa.seed --call EmettiSeedbcTaleasCanone
```

### Mappa sui passi SPEC

| Passo SPEC | Procedura Seed |
| --- | --- |
| 1 Lexer | `Passo1Lexer` (rifiuta `routine` / `->`; tabella nomi `procedura`) |
| 2 Parser | `Passo2Parser` (valida tabella) |
| 3 Controllo modulo | `Passo3ControlloModulo` (univocità + `TaleasExit42`) |
| 4 Emissione flattened taleas | `EmettiSeedbcFlattenedTaleas` / `EmettiSeedbcTaleasCanone` |

## `taleas` (questo file / `taleas.seed`)

Sorgente ufficiale di `taleas` per il caso unico exit42. Implementa la pipeline
di [`SPEC-assemblatore.md`](../bootstrap/SPEC-assemblatore.md):

```text
testo UTF-8 → Lexer → Analizzatore → Encode catalogo → Writer TALO v1
```

Uscita logica byte-identica a
[`exit42.talo.bin`](../../docs/normativa/vettori/exit42.talo.bin) (177 byte,
CRC-32 `0x891900BB`).

### Procedure principali

| Procedura | Ruolo |
| --- | --- |
| `Taleas(ingresso: Elenco[Byte]) -> Elenco[Byte]` | Punto d’ingresso: A64 testo → TALO, oppure `[]` se rifiuto |
| `TaleasExit42() -> Elenco[Byte]` | Convenienza: assembla il canone `exit42.a64.txt` incorporato |
| `Passo1Lexer` … `Passo4WriterTalo` | Passi SPEC 1–4 |
| `TestoCanoneA64` | Byte UTF-8 del canone vettori (171 byte) |

Ingresso atteso (traguardo 42): buffer byte-identico a
`docs/normativa/vettori/exit42.a64.txt`.

### Mappa sui passi SPEC

| Passo SPEC | Procedura Seed |
| --- | --- |
| 1 Lexer A64 minimo | `Passo1Lexer`, `TokenExit42`, `TestoCanoneA64` |
| 2 Analizzatore LL(1) | `Passo2Analizzatore` |
| 3 Encode catalogo v1 | `EncodeMovz64`, `EncodeSvc`, `Passo3Encode` |
| 4 Writer TALO v1 | `Passo4WriterTalo`, descrittori, `VerificaTaloExit42` |

Profilo congelato: tre istruzioni (`movz X0, #42`; `movz X16, #1`; `svc #0x80`);
simbolo `_inizio` iniettato dal writer (non letto dal testo).

### Convenzioni Seed

Lessico chiuso PNT-0006 §5.2.1; unica struttura composta `Elenco[Byte]`.

- letterale `Elenco[Byte]`: `[…]` / `[]`;
- indice: `e[i]` → `Byte`;
- `più` tra due `Elenco[Byte]`: concatenazione (`Unisci`);
- interi little-endian: `Pack16` / `Pack32`.

Impronta CRC-32 (SPEC §5.6): Seed v1 non ha operatori bit a bit; si usa il
valore normativo del golden (`0x891900BB`). Un CRC bit-a-bit completo richiederà
estensione normativa oltre il lessico congelato.

### Nota seedbc — `TaleasExit42` → 177 byte

Artefatto di abbassamento documentato (Onda C2a / PNT-0007), non prodotto
`taleas` ospite (PNT-0005). I `.seed` restano sorgente ufficiale.

| Artefatto | Ruolo |
| --- | --- |
| [`taleas.seedbc.bin`](taleas.seedbc.bin) | seedbc v1 (magia `SBCv`), little-endian |
| [`taleas.seedbc.hex`](taleas.seedbc.hex) | Stesso contenuto in hex tipografico |

**Mappa mentale (profilo exit42):** punto d’ingresso = `TaleasExit42` (come in
`taleas.seed`). Il body abbassato costruisce un `Elenco[Byte]` byte-identico a
[`exit42.talo.bin`](../../docs/normativa/vettori/exit42.talo.bin) (**177** byte)
tramite `elenco_vuoto` + (`push_u8` · `da_byte` · `concat`)×177, poi `halt`
(buffer di uscita = quel `Elenco`). Opcode: `seedbc-opcode.yml`; semantica:
`SPEC-seed-vm.md`; contenitore: `seedbc-v1.md`.

### Oracolo lower (Onda D) — non è prodotto

La riproducibilità `.seed` → seedbc è verificata da
[`strumenti/seed-lower.py`](../../strumenti/seed-lower.py) /
`make verifica-seed-lower` secondo
[`SPEC-seed-lower.md`](../bootstrap/SPEC-seed-lower.md).

- **Oracolo ≠ prodotto:** lo script host **non** è `taleas`/`taleld`
  (PNT-0005); non abilita da solo `TOOLCHAIN_READY`. Il lower prodotto è Onda E.
- Criterio: uscita **byte-identica** a `taleas.seedbc.bin` /
  `taleld.seedbc.bin` (layout flattened C2).
- Catena e2e: `.seed --(verifica-seed-lower)--> ≡ .seedbc.bin
  --(seed-run-*)--> golden / exit 42`.
- Documentazione onda: [`src/bootstrap/onda-d/LEGGIMI.md`](../bootstrap/onda-d/LEGGIMI.md).

### Riferimenti

- SPEC: `src/bootstrap/SPEC-assemblatore.md`
- Canone: `docs/normativa/vettori/exit42.a64.txt`, `exit42.talo.bin`
- Catalogo: `docs/normativa/vettori/catalogo-a64-minimo.yml`
- Collegatore Seed: [`taleld.LEGGIMI.md`](taleld.LEGGIMI.md)
- PNT-0002, PNT-0003, PNT-0005, PNT-0006, PNT-0007

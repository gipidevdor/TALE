# `src/seed/` — sorgenti TALE-Seed

Sorgenti ufficiali **algoritmiche** degli strumenti della catena, in lessico
[PNT-0006](../../docs/normativa/proposte/PNT-0006-tale-seed.md) §5.2.1.
Estensione file: **`.seed`**.

Sorgenti ufficiali Seed (PNT-0005): non sono implementazioni ospite.

**Onda C (PNT-0010):** eseguibili tramite interprete host di verifica
[`strumenti/seed-interprete.py`](../../strumenti/seed-interprete.py)
(`make verifica-onda-c`). L’interprete **non** è `taleas`/`taleld` e **non**
attiva `.github/TOOLCHAIN_READY`. Dettaglio: [`../bootstrap/onda-c/LEGGIMI.md`](../bootstrap/onda-c/LEGGIMI.md).

## Indice

| File | Ruolo |
| --- | --- |
| [`taleas.seed`](taleas.seed) | Assemblatore Seed, profilo exit42 → TALO v1 |
| [`taleld.seed`](taleld.seed) | Collegatore Seed, profilo exit42 → Mach-O pre-firma |
| [`taleld.LEGGIMI.md`](taleld.LEGGIMI.md) | Sezione satellite: dettaglio `taleld` |

Lessico machine-readable: [`lessico-seed-v1.yml`](../../docs/normativa/vettori/lessico-seed-v1.yml).
Verifica lessicale (non esegue Seed): `make verifica-seed`.  
Esecuzione profilo exit42 + confronto golden: `make verifica-onda-c`.

## `taleas` (questo file / `taleas.seed`)

Sorgente ufficiale di `taleas` per il caso unico exit42. Implementa la pipeline
di [`SPEC-assemblatore.md`](../bootstrap/SPEC-assemblatore.md):

```text
testo UTF-8 → Lexer → Analizzatore → Encode catalogo → Writer TALO v1
```

Uscita logica byte-identica a
[`exit42.talo.bin`](../../docs/normativa/vettori/exit42.talo.bin) (177 byte,
CRC-32 `0x891900BB`).

### Routine principali

| Routine | Ruolo |
| --- | --- |
| `Taleas(ingresso: Elenco[Byte]) restituisce Elenco[Byte]` | Punto d’ingresso: A64 testo → TALO, oppure `[]` se rifiuto |
| `TaleasExit42() restituisce Elenco[Byte]` | Convenienza: assembla il canone `exit42.a64.txt` incorporato |
| `Passo1Lexer` … `Passo4WriterTalo` | Passi SPEC 1–4 |
| `TestoCanoneA64` | Byte UTF-8 del canone vettori (171 byte) |

Ingresso atteso (traguardo 42): buffer byte-identico a
`docs/normativa/vettori/exit42.a64.txt`.

### Mappa sui passi SPEC

| Passo SPEC | Routine Seed |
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

### Riferimenti

- SPEC: `src/bootstrap/SPEC-assemblatore.md`
- Canone: `docs/normativa/vettori/exit42.a64.txt`, `exit42.talo.bin`
- Catalogo: `docs/normativa/vettori/catalogo-a64-minimo.yml`
- Collegatore Seed: [`taleld.LEGGIMI.md`](taleld.LEGGIMI.md)
- PNT-0002, PNT-0003, PNT-0005, PNT-0006

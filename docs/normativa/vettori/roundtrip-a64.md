# Round-trip AArch64 minimo (Fase 1 documentale)

Documento di prova testuale per **encode → decode → encode** sul catalogo
dichiarativo [`catalogo-a64-minimo.yml`](catalogo-a64-minimo.yml).

Normativa: PNT-0003 §5.7–§7; PNT-0001 Fase 1 (codificatore / decodificatore /
prove di corrispondenza). Questo file **non** è `taleas`: è la tabella di prove
documentali. L’oracolo host eseguibile (non prodotto ufficiale) è
[`../../../strumenti/verifica-decode.py`](../../../strumenti/verifica-decode.py)
(`make verifica-decode`): applica le stesse formule, verifica i vettori del
catalogo e le 3 istruzioni exit42 contro `exit42.codice.bin`.

## Invarianti

Per ogni vettore positivo `(c, w)` di una forma `F`:

1. `encode_F(c) = w`
2. `decode_F(w) = c`
3. `encode_F(decode_F(w)) = w`
4. `decode_F(encode_F(c)) = c`

Word in esadecimale big-endian tipografico (come nel catalogo); in memoria le
istruzioni sono **little-endian** (PNT-0003 §5.1).

Decodifica globale: applicare `ordine_match` del catalogo; prima forma con
`(word & mask) == value` vince; poi validare i campi. Nessuna match →
`TALE-E-A64-0001`. Campo fuori vincolo → `TALE-E-A64-0002`. Immediato non
cifabile in encode → `TALE-E-A64-0003`. Divergenza round-trip →
`TALE-E-A64-0004`.

## MOVZ_64

| Passo | Formula |
| --- | --- |
| Encode | `word = 0xD2800000 \| (hw << 21) \| (imm16 << 5) \| Rd` |
| Decode | `hw = (word >> 21) & 3`; `imm16 = (word >> 5) & 0xFFFF`; `Rd = word & 0x1F` |
| Match | `(word & 0xFF800000) == 0xD2800000` |

### Vettori positivi

| id | Campi | Word | Testo | Round-trip |
| --- | --- | --- | --- | --- |
| MOVZ-P1 | `hw=0`, `imm16=42`, `Rd=0` | `0xD2800540` | `movz X0, #42` | sì (exit42) |
| MOVZ-P2 | `hw=0`, `imm16=1`, `Rd=16` | `0xD2800030` | `movz X16, #1` | sì (exit42) |
| MOVZ-P3 | `hw=1`, `imm16=0xABCD`, `Rd=1` | `0xD2B579A1` | `movz X1, #0xABCD, lsl #16` | sì |
| MOVZ-P4 | `hw=3`, `imm16=0xFFFF`, `Rd=30` | `0xD2FFFFFE` | `movz X30, #0xFFFF, lsl #48` | sì |

Esempio completo (MOVZ-P1):

```text
c  = { hw: 0, imm16: 42, Rd: 0 }
w  = encode(c) = 0xD2800540
c' = decode(w) = { hw: 0, imm16: 42, Rd: 0 }
w' = encode(c') = 0xD2800540
⇒ w' = w ∧ c' = c
```

### Vettori negativi

| id | Ingresso | Diagnosi | Motivo |
| --- | --- | --- | --- |
| MOVZ-N1 | word `0x52800540` | `TALE-E-A64-0001` | MOVZ 32 bit (`sf=0`), fuori sottoinsieme |
| MOVZ-N2 | encode `imm16=0x10000` | `TALE-E-A64-0003` | immediato non cifabile in 16 bit |

## MOVK_64

| Passo | Formula |
| --- | --- |
| Encode | `word = 0xF2800000 \| (hw << 21) \| (imm16 << 5) \| Rd` |
| Decode | stessi estrattori di `MOVZ_64` |
| Match | `(word & 0xFF800000) == 0xF2800000` |

### Vettori positivi

| id | Campi | Word | Testo | Round-trip |
| --- | --- | --- | --- | --- |
| MOVK-P1 | `hw=0`, `imm16=0`, `Rd=0` | `0xF2800000` | `movk X0, #0` | sì |
| MOVK-P2 | `hw=2`, `imm16=0xFFFF`, `Rd=2` | `0xF2DFFFE2` | `movk X2, #0xFFFF, lsl #32` | sì |
| MOVK-P3 | `hw=1`, `imm16=1`, `Rd=16` | `0xF2A00030` | `movk X16, #1, lsl #16` | sì |

### Vettori negativi

| id | Ingresso | Diagnosi | Motivo |
| --- | --- | --- | --- |
| MOVK-N1 | word `0x72800000` | `TALE-E-A64-0001` | MOVK 32 bit (`sf=0`) |
| MOVK-N2 | encode `imm16=-1` | `TALE-E-A64-0003` | immediato non rappresentabile |

## SVC

| Passo | Formula |
| --- | --- |
| Encode | `word = 0xD4000001 \| (imm16 << 5)` |
| Decode | `imm16 = (word >> 5) & 0xFFFF` |
| Match | `(word & 0xFFE0001F) == 0xD4000001` |

### Vettori positivi

| id | Campi | Word | Testo | Round-trip |
| --- | --- | --- | --- | --- |
| SVC-P1 | `imm16=0x80` | `0xD4001001` | `svc #0x80` | sì (exit42) |
| SVC-P2 | `imm16=0` | `0xD4000001` | `svc #0` | sì |
| SVC-P3 | `imm16=0xFFFF` | `0xD41FFFE1` | `svc #0xFFFF` | sì |

### Vettori negativi

| id | Ingresso | Diagnosi | Motivo |
| --- | --- | --- | --- |
| SVC-N1 | word `0xD4000000` | `TALE-E-A64-0001` | bit 4–0 ≠ `00001` |
| SVC-N2 | encode `imm16=0x10000` | `TALE-E-A64-0003` | immediato fuori range |

## RET_Xn

| Passo | Formula |
| --- | --- |
| Encode | `word = 0xD65F0000 \| (Xn << 5)` |
| Decode | `Xn = (word >> 5) & 0x1F` |
| Match | `(word & 0xFFFFFC1F) == 0xD65F0000` |
| Vincolo | `Xn ∈ 0..30` (PNT-0003 §5.4.4) |

### Vettori positivi

| id | Campi | Word | Testo | Round-trip |
| --- | --- | --- | --- | --- |
| RET-P1 | `Xn=30` | `0xD65F03C0` | `ret` / `ret X30` | sì |
| RET-P2 | `Xn=0` | `0xD65F0000` | `ret X0` | sì |
| RET-P3 | `Xn=16` | `0xD65F0200` | `ret X16` | sì |

### Vettori negativi

| id | Ingresso | Diagnosi | Motivo |
| --- | --- | --- | --- |
| RET-N1 | word `0xD65F03E0` (`Xn=31`) | `TALE-E-A64-0002` | registro vietato |
| RET-N2 | word `0xD65F0001` | `TALE-E-A64-0001` | bit fissi non soddisfatti |

## Negativi globali (nessuna forma)

| id | Word | Diagnosi | Motivo |
| --- | --- | --- | --- |
| GLOB-N1 | `0x00000000` | `TALE-E-A64-0001` | word nulla |
| GLOB-N2 | `0xD503201F` | `TALE-E-A64-0001` | NOP A64 fuori catalogo |

## Coerenza exit42 (invariata)

Il payload golden resta quello di PNT-0003 §5.5 / `vettori_golden.exit42`:

| # | Forma | Word | Vettore |
| ---: | --- | --- | --- |
| 0 | MOVZ_64 | `0xD2800540` | MOVZ-P1 |
| 1 | MOVZ_64 | `0xD2800030` | MOVZ-P2 |
| 2 | SVC | `0xD4001001` | SVC-P1 |

`payload_le_hex`: `400580D2300080D2011000D4` (12 byte, non modificato).

## Ambiguità maschere

Con `ordine_match` `[RET_Xn, SVC, MOVZ_64, MOVK_64]` e `value` distinti, nessuna
word del sottoinsieme soddisfa due forme contemporaneamente (PNT-0003 §7.5).
MOVZ e MOVK condividono `mask` ma differiscono sul nibble di opcode
(`0xD28…` vs `0xF28…`).

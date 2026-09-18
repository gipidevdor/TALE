# Encode macchina exit42 (documentale)

Superficie pre-Seed **encode** ristretta al programma campione di
[PNT-0003](../../../docs/normativa/proposte/PNT-0003-aarch64-minimo.md) §5.5
([PNT-0006](../../../docs/normativa/proposte/PNT-0006-tale-seed.md) §5.3).

**Non** è un lexer né un assemblatore generale. Non legge testo assembly:
emette (o documenta) le **tre word canoniche** già fissate dal catalogo.
Il percorso testo → campi → word resta in Seed `taleas`
([SPEC-assemblatore.md](../SPEC-assemblatore.md)).

## Tabella mnemonico → word

Allineata a `vettori_golden.exit42` e ai vettori positivi del catalogo
([catalogo-a64-minimo.yml](../../../docs/normativa/vettori/catalogo-a64-minimo.yml),
`versione_catalogo: 1`).

| # | Mnemonico (testo canone) | Forma `id` | Campi | Word (BE) | Vettore |
| ---: | --- | --- | --- | --- | --- |
| 0 | `movz X0, #42` | `MOVZ_64` | `hw=0`, `imm16=42`, `Rd=0` | `0xD2800540` | MOVZ-P1 |
| 1 | `movz X16, #1` | `MOVZ_64` | `hw=0`, `imm16=1`, `Rd=16` | `0xD2800030` | MOVZ-P2 |
| 2 | `svc #0x80` | `SVC` | `imm16=0x80` | `0xD4001001` | SVC-P1 |

Formule di encode (catalogo / SPEC §4.2):

| `id` | Formula |
| --- | --- |
| `MOVZ_64` | `0xD2800000 \| (hw << 21) \| (imm16 << 5) \| Rd` |
| `SVC` | `0xD4000001 \| (imm16 << 5)` |

Verifica puntuale:

- `0xD2800000 | (0 << 21) | (42 << 5) | 0` = `0xD2800540`
- `0xD2800000 | (0 << 21) | (1 << 5) | 16` = `0xD2800030`
- `0xD4000001 | (0x80 << 5)` = `0xD4001001`

## Serializzazione memoria

Ordine di esecuzione = ordine delle word. Ogni word è 4 byte
**little-endian** (PNT-0003 §5.4, catalogo `endianness: little`).

Payload `CODICE` (12 byte), identico a
[`exit42.codice.hex`](../../../docs/normativa/vettori/exit42.codice.hex):

```text
40 05 80 D2  30 00 80 D2  01 10 00 D4
```

`payload_le_hex`: `400580D2300080D2011000D4`.

File machine-readable delle tre word (notazione catalogo BE):
[`encode-exit42.words.hex`](encode-exit42.words.hex).

## Ambito e non-ambito

| In ambito | Fuori ambito |
| --- | --- |
| Emissione / tabella delle 3 word exit42 | Lexer, parser, etichette, direttive |
| Forme `MOVZ_64` e `SVC` usate sopra | `MOVK_64`, `RET_Xn` (catalogo completo, non usate da exit42) |
| Coerenza con golden PNT-0003 §5.5 | Assemblatore generale oltre il sottoinsieme |

Sorgente testuale di riferimento (non parsata da questo nucleo):
[`exit42.a64.txt`](../../../docs/normativa/vettori/exit42.a64.txt).

## Riferimenti

- PNT-0003 §5.4–§5.5, §6.1 (round-trip encode↔decode sul sottoinsieme)
- [catalogo-a64-minimo.yml](../../../docs/normativa/vettori/catalogo-a64-minimo.yml) — `forme`, `vettori_golden.exit42`
- [roundtrip-a64.md](../../../docs/normativa/vettori/roundtrip-a64.md) — coerenza exit42
- [SPEC-assemblatore.md](../SPEC-assemblatore.md) §4 — algoritmo `encode` completo (Seed)

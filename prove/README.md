# Prove

Le prove della **catena ufficiale** saranno in TALE (e vettori golden
documentali sotto `docs/normativa/vettori/`).

**Non** si mantiene un’implementazione parallela in C/Zig/Rust degli strumenti
(`taleas`, `taleld`, …). Vedi [PNT-0005](../docs/normativa/proposte/PNT-0005-strumenti-in-tale.md).

Bootstrap ammesso (PNT-0001 §35): codice macchina → assemblatore minimo →
TALE-Seed → strumenti in TALE.

## Oracolo host ≠ `taleld`

[`strumenti/macho42-ref.py`](../strumenti/macho42-ref.py) (`make exit42-ref`) è un
**oracolo di prova** su host Python: genera/verifica un Mach-O di riferimento
allineato a PNT-0003/0004. **Non** è `taleld`, non sostituisce il collegatore
ufficiale e non autorizza il marker `.github/TOOLCHAIN_READY`.

Stesso confine per gli script di verifica:

| Script | Ruolo | Non è |
| --- | --- | --- |
| `macho42-ref.py` | oracolo Mach-O exit 42 | `taleld` |
| `verifica-vettori.py` | coerenza golden positivi | `taleas` / `taleld` |
| `verifica-negativi.py` | corpus negativo deve essere rifiutato | `taleas` / `taleld` |

## Corpus negativo

Path condiviso Binario B/C:
[`docs/normativa/vettori/negativi/`](../docs/normativa/vettori/negativi/LEGGIMI.md)
(A64 rifiutato, TALO malformati, Mach-O pre-firma invalidi).

```bash
make verifica-negativi
```

Policy: solo artefatti documentali e script host; **niente** sorgenti C/Zig/Rust
sotto `prove/` o `src/` (già controllato da `make docs-check`).

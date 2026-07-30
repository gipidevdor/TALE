# Prove

Le prove della **catena ufficiale** saranno in TALE (e vettori golden
documentali sotto `docs/normativa/vettori/`).

**Non** si mantiene un’implementazione parallela in C/Zig/Rust degli strumenti
(`taleas`, `taleld`, …). Vedi [PNT-0005](../docs/normativa/proposte/PNT-0005-strumenti-in-tale.md).

Bootstrap ammesso (PNT-0001 §35): codice macchina → assemblatore minimo →
TALE-Seed → strumenti in TALE.

## Oracolo Onda C ≠ prodotto finale

Finché gli strumenti non sono emessi in TALE, le prove sotto questa directory
(e i target Makefile collegati) usano l’**interprete Seed host**
([PNT-0010](../docs/normativa/proposte/PNT-0010-onda-c-runtime-seed.md)): è un
oracolo di verifica, **non** `taleas`/`taleld` ufficiali, e **non** attiva
`.github/TOOLCHAIN_READY`.

| Prova | Target | Note |
| --- | --- | --- |
| [taleas-exit42.md](taleas-exit42.md) | `make prova-taleas-exit42` | Binario E: `exit42.a64.txt` → golden TALO |

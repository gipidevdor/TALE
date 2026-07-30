# Prove

Le prove della **catena ufficiale** saranno in TALE (e vettori golden
documentali sotto `docs/normativa/vettori/`).

**Non** si mantiene un’implementazione parallela in C/Zig/Rust degli strumenti
(`taleas`, `taleld`, …). Vedi [PNT-0005](../docs/normativa/proposte/PNT-0005-strumenti-in-tale.md).

Bootstrap ammesso (PNT-0001 §35): codice macchina → assemblatore minimo →
TALE-Seed → strumenti in TALE.

## Oracoli host ≠ prodotti ufficiali

| Comando | Cosa fa | È `taleld` / `taleas`? |
| --- | --- | --- |
| `make exit42-ref` | Genera Mach-O (Python), firma ad hoc, exit 42 | No |
| `make verifica-onda-c` | Interprete Seed vs golden TALO/Mach-O pre | No |
| `make prova-exit42-run` | Firma ad hoc + run su Mach-O **pre** esistente | No |

Procedura firma/run (Binario G):
[`docs/normativa/vettori/firma-e-run-exit42.md`](../docs/normativa/vettori/firma-e-run-exit42.md).
Solo Darwin arm64; CI Linux non lo esegue (condizione
`runner.os == 'macOS' && runner.arch == 'ARM64'`). Nessuna certificazione né
`TOOLCHAIN_READY`.

# Prove

Le prove della **catena ufficiale** saranno in TALE (e vettori golden
documentali sotto `docs/normativa/vettori/`).

**Non** si mantiene un’implementazione parallela in C/Zig/Rust degli strumenti
(`taleas`, `taleld`, …). Vedi [PNT-0005](../docs/normativa/proposte/PNT-0005-strumenti-in-tale.md).

Bootstrap ammesso (PNT-0001 §35): codice macchina → assemblatore minimo →
TALE-Seed → strumenti in TALE.

## Binario F — `taleld` profilo exit42

Dopo Onda C (PNT-0010), la prova focalizzata sul collegatore Seed:

```bash
make prova-taleld-exit42
```

Esegue `Taleld(exit42.talo.bin)` via interprete host e richiede bit-identità
con [`exit42.macho.pre.bin`](../docs/normativa/vettori/exit42.macho.pre.bin)
(SHA-256 `46c8ec584e935aa0ffdf97e32061591bd7cab22285339e24552dbb858aaa4679`),
con riferimento alla mappa
[`exit42.macho.mappa.md`](../docs/normativa/vettori/exit42.macho.mappa.md).

È un oracolo di verifica, **non** il prodotto `taleld`; non attiva
`.github/TOOLCHAIN_READY`.

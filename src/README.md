<!--
SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
SPDX-License-Identifier: BSD-3-Clause
-->

# Sorgenti ufficiali della catena TALE

Questa directory è **riservata** all’implementazione ufficiale degli strumenti
della catena (`talec`, `taleas`, `taleld`, `talear`, `taleobj`, `taledis`, …)
e al bootstrap documentato (nucleo in codice macchina → assemblatore minimo →
TALE-Seed), secondo PNT-0001 §35–36 e **PNT-0005**.

## Vincoli

- Linguaggio di implementazione ufficiale: **TALE** (dopo TALE-Seed /
  compilatore iniziale), non C/Zig/Rust/altro come prodotto.
- Nessuna dipendenza obbligatoria da LLVM, Clang o GCC per costruire il
  prodotto (PNT-0001 §27, PNT-0005).
- Materiale host temporaneo (oracoli, diagnostica) sta in
  [`prove/ospite/`](../prove/ospite/README.md), **non** qui.

Finché il bootstrap non produce sorgenti TALE o codice macchina ufficiali,
questa directory può contenere solo documentazione di riserva (questo file).

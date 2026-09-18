<!--
SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
SPDX-License-Identifier: BSD-3-Clause
-->

# Onda E — lower prodotto

**Cammino primario (E4/E5):** `abbassa.seed` → golden strutturato
`abbassa.seedbc.*` / `abbassa-taleld.seedbc.*` (PNT-0012 Accettata) → **seed-vm**
≡ `taleas.seedbc.bin` / `taleld.seedbc.bin`.
Hex E2 deprecato come path primario (`make verifica-seed-lower-hex-e2`).

Tracking: [#21](https://github.com/gpicchiarelli/TALE/issues/21) (**chiusa**).

## Nota umana — CI Actions / billing

Actions su `main` bloccata da billing/spending; verifica in locale.

## Target

| Target | Ruolo |
| --- | --- |
| `make verifica-seed-lower-prodotto` | **Primario** — abbassa@VM ≡ taleas **e** taleld (macOS arm64) |
| `make verifica-abbassa-host` | Host interprete (file completi + fixture; profilo-4 TaleldExit42) |

| `make verifica-seed-lower` | Oracolo D (invariato) |
| `make verifica-seed-lower-hex-e2` | Hex E2 intermedio (deprecato) |

Rigenerare golden strutturato WIP:

```bash
python3 strumenti/seed-emit-strutturato.py --write
```

## Ambito onesto (Slice 2)

- Parse reale su VM: `AbbassaFixture` / `AbbassaFixtureTaleld` → emit flattened ≡ golden.
- Parse `taleas.seed` / `taleld.seed` completo: host (`verifica-abbassa-host`) ≡ golden.
- Hex E2 / oracolo D restano regressione; PNT-0012 è **Accettata**.

## Checklist E0–E5

| Slice | Stato | Nota |
| --- | --- | --- |
| E0–E3 | In main | igiene, hex, abbassa host (taleas+taleld), PNT-0012 Accettata |
| E4 | Questa slice | Make prodotto = abbassa@VM taleas+taleld |
| E5 | Chiusa (#21) | VM+host taleas/taleld; hex deprecato |

## Catena

```text
abbassa.seed --(seed-emit-strutturato, una tantum)--> abbassa.seedbc
     --(seed-vm: AbbassaFixture)--> ≡ taleas.seedbc.bin
abbassa.seed --(seed-emit-strutturato)--> abbassa-taleld.seedbc
     --(seed-vm: AbbassaFixtureTaleld)--> ≡ taleld.seedbc.bin
```

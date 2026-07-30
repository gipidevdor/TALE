<!--
SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
SPDX-License-Identifier: BSD-3-Clause
-->

# Onda E — lower prodotto

**Cammino primario (E4/E5):** `abbassa.seed` → golden strutturato
`abbassa.seedbc.*` (PNT-0012 Bozza) → **seed-vm** ≡ `taleas.seedbc.bin`.
Hex E2 deprecato come path primario (`make verifica-seed-lower-hex-e2`).

Tracking: [#21](https://github.com/gpicchiarelli/TALE/issues/21).

## Nota umana — CI Actions / billing

Actions su `main` bloccata da billing/spending; verifica in locale.

## Target

| Target | Ruolo |
| --- | --- |
| `make verifica-seed-lower-prodotto` | **Primario** — abbassa@VM ≡ taleas (macOS arm64) |
| `make verifica-abbassa-host` | Host interprete (file completo + fixture) |
| `make verifica-seed-lower` | Oracolo D (invariato) |
| `make verifica-seed-lower-hex-e2` | Hex E2 intermedio (deprecato) |

Rigenerare golden strutturato WIP:

```bash
python3 strumenti/seed-emit-strutturato.py --write
```

## Ambito onesto (Slice 2)

- Parse reale su VM: `AbbassaFixture` (Passo 1–3) → emit flattened ≡ golden taleas.
- Parse `taleas.seed` completo: host (`verifica-abbassa-host`).
- `taleld` via abbassa: **gap** (hex E2 / oracolo D restano).
- PNT-0012 resta **Bozza**.

## Checklist E0–E5

| Slice | Stato | Nota |
| --- | --- | --- |
| E0–E3 | In main | igiene, hex, abbassa host, PNT-0012 Bozza |
| E4 | Questa slice | Make prodotto = abbassa@VM |
| E5 | Parziale | primario VM; hex deprecato; gap taleld; #21 aperta |

## Catena

```text
abbassa.seed --(seed-emit-strutturato, una tantum)--> abbassa.seedbc
     --(seed-vm: AbbassaFixture)--> ≡ taleas.seedbc.bin
```

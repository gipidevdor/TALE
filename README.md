<!--
SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
SPDX-License-Identifier: BSD-3-Clause
-->

![TALE — italiano tecnico normato](docs/assets/tale-hero.svg)

# TALE

[![CI](https://github.com/gpicchiarelli/TALE/actions/workflows/ci.yml/badge.svg)](https://github.com/gpicchiarelli/TALE/actions/workflows/ci.yml)
[![License: BSD-3-Clause](https://img.shields.io/badge/license-BSD--3--Clause-blue.svg)](LICENSE)

**TALE** è un linguaggio di programmazione nativo italiano, compilato e
staticamente tipizzato, memory-safe, su **italiano tecnico normato**, con
catena di compilazione autonoma (non dipendente da LLVM/Clang/GCC):

`TALE → TALE-0 → RI → AArch64 → TALO → Mach-O`

Primo bersaglio: Apple Silicon / binari Mach-O. Nessun runtime, VM o GC
obbligatorio.


## Stato

| Area | Stato |
| --- | --- |
| Documento fondativo (PNT-0001) | Accettata / Fondativa |
| Processo normativo (PNT-0000) | Accettata |
| Bootstrap formato (PNT-0002/0003/0004) | Accettate |
| Strumenti in TALE (PNT-0005) | Bozza |
| Fase roadmap | Fase 1 — fondazione binaria (verso exit 42) |
| Prodotto (`src/`) | Riservato a TALE (dopo Seed); vuoto di codice ospite |
| Oracolo ospite | `prove/ospite/` (C99, non rilascio) — `make test` |

Prossimo lavoro: bootstrap macchina → TALE-Seed → `taleas`/`taleld` in TALE; Mach-O reale e firma ad hoc.

## Documentazione

| Risorsa | Percorso |
| --- | --- |
| Normativa (ingresso) | [`NORMATIVA.md`](NORMATIVA.md) · [`docs/normativa/`](docs/normativa/README.md) |
| Processo (PNT-0000) | [`docs/normativa/proposte/PNT-0000-processo.md`](docs/normativa/proposte/PNT-0000-processo.md) |
| Documento fondativo (PNT-0001) | [`docs/normativa/proposte/PNT-0001-documento-fondativo.md`](docs/normativa/proposte/PNT-0001-documento-fondativo.md) |
| Indice PNT | [`docs/normativa/INDICE.md`](docs/normativa/INDICE.md) |
| Panoramica docs | [`docs/README.md`](docs/README.md) |

Decisioni di linguaggio e toolchain passano da **PNT**. Non duplicare il
corpo di PNT-0001 fuori da quel file.

## Sviluppo agentic

Guide per agent e collaboratori umani:

- [`AGENTS.md`](AGENTS.md) — guida unica per agent (Cursor, Claude, Codex, …)
- [`docs/agentic/`](docs/agentic/README.md) — playbook operativi
- Controlli locali: `make docs-check` · `make test-ospite` (oracolo, non prodotto) · `make agent-check`

Contributi: [`CONTRIBUTING.md`](CONTRIBUTING.md) · Sicurezza: [`SECURITY.md`](SECURITY.md).

> Se la fatturazione GitHub Actions è sospesa, i workflow restano in-tree ma
> i run possono non partire.

## Licenza

Distribuito sotto **BSD 3-Clause** — [`LICENSE`](LICENSE)
(SPDX: `BSD-3-Clause`).

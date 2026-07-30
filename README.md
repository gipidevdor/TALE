<!--
SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
SPDX-License-Identifier: BSD-3-Clause
-->

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/tale-hero-dark.svg">
    <img src="docs/assets/tale-hero.svg" alt="TALE — linguaggio e toolchain: italiano tecnico normato, catena TALE→TALE-0→RI→AArch64→TALO→Mach-O" width="100%">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/gpicchiarelli/TALE/actions/workflows/ci.yml"><img src="https://github.com/gpicchiarelli/TALE/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  &nbsp;
  <a href="LICENSE"><img src="https://img.shields.io/badge/licenza-BSD--3--Clause-0b3d91?style=flat" alt="Licenza BSD-3-Clause"></a>
</p>

# TALE

**TALE** è un **linguaggio di programmazione** nativo in **italiano tecnico normato**
e la relativa **toolchain** di compilazione (`taleas`, `taleld`, formato **TALO**)
verso eseguibili **Mach-O** su **Apple Silicon** (**AArch64**).

Compilato, staticamente tipizzato, memory-safe. Catena proprietaria — niente LLVM,
Clang o GCC obbligatori; niente runtime, VM o GC obbligatori sul prodotto finale.

```text
TALE  →  TALE-0  →  RI  →  AArch64  →  TALO  →  Mach-O
```

Asset hero / Open Graph: [`docs/assets/LEGGIMI.md`](docs/assets/LEGGIMI.md).

---

## Stato

| Area | Stato |
| :--- | :--- |
| Documento fondativo ([PNT-0001](docs/normativa/proposte/PNT-0001-documento-fondativo.md)) | Accettata / Fondativa |
| Processo normativo ([PNT-0000](docs/normativa/proposte/PNT-0000-processo.md)) | Accettata |
| Bootstrap formato ([PNT-0002](docs/normativa/proposte/PNT-0002-talo-minimo.md) · [0003](docs/normativa/proposte/PNT-0003-aarch64-minimo.md) · [0004](docs/normativa/proposte/PNT-0004-mach-o-minimo.md)) | Accettate |
| Strumenti in TALE ([PNT-0005](docs/normativa/proposte/PNT-0005-strumenti-in-tale.md)) | Accettata |
| TALE-Seed ([PNT-0006](docs/normativa/proposte/PNT-0006-tale-seed.md)) | Accettata |
| Seed VM / seedbc ([PNT-0007](docs/normativa/proposte/PNT-0007-seed-vm.md)) | Accettata |
| Lower Seed — norma ([PNT-0008](docs/normativa/proposte/PNT-0008-grammatica-ll1-seed.md) · [0009](docs/normativa/proposte/PNT-0009-forma-moduli-seed.md)) | Accettate (Onda D chiusa) |
| Roadmap | Hex → Seed → oracoli/VM → lower **prodotto** (E) → TALE oltre Seed (F) |
| Prodotto (`src/`) | Bootstrap + Seed + nuclei macchina; oracoli host ≠ prodotti ufficiali |

Prossimo passo: lower **prodotto** (Onda E) e, oltre Seed, `talec` / §50 residue
solo per norma (Onda F). Il cammino dimostrabile exit **42** resta via
`taleas`/`taleld` (Seed) e catena Mach-O.

---

## Documentazione

| Risorsa | Percorso |
| :--- | :--- |
| Ingresso normativa | [`NORMATIVA.md`](NORMATIVA.md) |
| Indice PNT | [`docs/normativa/INDICE.md`](docs/normativa/INDICE.md) |
| Processo | [`PNT-0000`](docs/normativa/proposte/PNT-0000-processo.md) |
| Documento fondativo | [`PNT-0001`](docs/normativa/proposte/PNT-0001-documento-fondativo.md) |
| Panoramica docs | [`docs/README.md`](docs/README.md) |

Le decisioni di linguaggio e toolchain passano da **PNT**.
Il corpo di PNT-0001 non si duplica fuori da quel file.

---

## Collaborazione

| Ruolo | Riferimento |
| :--- | :--- |
| Agent — metodo | [`AGENTS.md`](AGENTS.md) |
| Agent — prodotto TALE | [`docs/agentic/progetto-tale.md`](docs/agentic/progetto-tale.md) |
| Agent — cultura / leave-better | [`docs/agentic/mandato-sviluppo.md`](docs/agentic/mandato-sviluppo.md) |
| Playbook operativi | [`docs/agentic/`](docs/agentic/README.md) |
| Contributi | [`CONTRIBUTING.md`](CONTRIBUTING.md) |
| Sicurezza | [`SECURITY.md`](SECURITY.md) |

```bash
make docs-check
make agent-check
```

> Se la fatturazione GitHub Actions è sospesa, i workflow restano in-tree
> ma i run possono non partire.

---

## Licenza

**BSD 3-Clause** — [`LICENSE`](LICENSE) · SPDX `BSD-3-Clause`.

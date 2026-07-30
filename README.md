<!--
SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
SPDX-License-Identifier: BSD-3-Clause
-->

![TALE](docs/assets/tale-hero.svg)

# TALE

[![CI](https://github.com/gpicchiarelli/TALE/actions/workflows/ci.yml/badge.svg)](https://github.com/gpicchiarelli/TALE/actions/workflows/ci.yml)
[![License: BSD-3-Clause](https://img.shields.io/badge/license-BSD--3--Clause-blue.svg)](LICENSE)
[![OpenSSF Scorecard](https://api.securityscorecards.dev/projects/github.com/gpicchiarelli/TALE/badge)](https://securityscorecards.dev/viewer/?uri=github.com/gpicchiarelli/TALE)
[![CodeQL](https://github.com/gpicchiarelli/TALE/actions/workflows/codeql.yml/badge.svg)](https://github.com/gpicchiarelli/TALE/actions/workflows/codeql.yml)
[![GitHub last commit](https://img.shields.io/github/last-commit/gpicchiarelli/TALE)](https://github.com/gpicchiarelli/TALE/commits/main)
[![GitHub release](https://img.shields.io/github/v/release/gpicchiarelli/TALE?include_prereleases&sort=semver)](https://github.com/gpicchiarelli/TALE/releases)
[![Issues](https://img.shields.io/github/issues/gpicchiarelli/TALE)](https://github.com/gpicchiarelli/TALE/issues)
[![Pull requests](https://img.shields.io/github/issues-pr/gpicchiarelli/TALE)](https://github.com/gpicchiarelli/TALE/pulls)
[![Repo size](https://img.shields.io/github/repo-size/gpicchiarelli/TALE)](https://github.com/gpicchiarelli/TALE)
[![Languages](https://img.shields.io/github/languages/top/gpicchiarelli/TALE)](https://github.com/gpicchiarelli/TALE)
[![Target: macOS AArch64](https://img.shields.io/badge/target-macOS%20AArch64-black.svg)](docs/normativa/proposte/PNT-0001-documento-fondativo.md)
[![Docs](https://img.shields.io/badge/docs-PNT%20normativa-informational.svg)](docs/README.md)
[![REUSE](https://img.shields.io/badge/REUSE-compliant-green.svg)](REUSE.toml)
[![Repo: Private](https://img.shields.io/badge/repo-private-important.svg)](https://github.com/gpicchiarelli/TALE)

**TALE** è un linguaggio di programmazione **nativo italiano**, compilato e
staticamente tipizzato, memory-safe, su **italiano tecnico normato**, con
catena di compilazione autonoma (non dipendente da LLVM/Clang/GCC):

`TALE → TALE-0 → RI → AArch64 → TALO → Mach-O`

Primo bersaglio: **Apple Silicon** / binari **Mach-O**. Nessun runtime/VM/GC
obbligatorio.

> Licenza **[BSD 3-Clause](LICENSE)** (SPDX: `BSD-3-Clause`). Repository
> attualmente **privato** su GitHub — alcuni badge pubblici possono richiedere
> autenticazione per collaboratori.

## Indice

- [Panoramica](#panoramica)
- [Stato](#stato)
- [Quick start](#quick-start)
- [Documentazione](#documentazione)
- [Struttura del repository](#struttura-del-repository)
- [Sviluppo e CI](#sviluppo-e-ci)
- [Roadmap](#roadmap)
- [Sicurezza e supporto](#sicurezza-e-supporto)
- [Citazione](#citazione)
- [Licenza](#licenza)
- [Contributi](#contributi)

## Panoramica

| Aspetto | Direzione |
| --- | --- |
| Lingua del linguaggio | Italiano tecnico normato (lessico chiuso) |
| Esecuzione | Compilato |
| Tipizzazione | Statica, tipi espliciti |
| Memoria | Memory-safe (sicurezza statica) |
| Toolchain | Autonoma verso AArch64 / Mach-O (`taleas`, `taleld`, …) |
| Governance | Proposte Normative TALE (**PNT**) |
| Licenza | BSD-3-Clause |

Il quadro fondativo è **PNT-0001** (Accettata / Fondativa). Il processo
decisionale è **PNT-0000** (Accettata).

## Stato

| Area | Stato |
| --- | --- |
| Documento fondativo (PNT-0001) | Accettata / Fondativa |
| Processo normativo (PNT-0000) | Accettata |
| Bootstrap binario (PNT-0002…0004) | Bozza — TALO, AArch64, Mach-O minimi |
| Fase roadmap | Fase 0 (specificazione) → verso traguardo «eseguibile 42» |
| Compilatore / toolchain | Non ancora nel repository (implementazione fuori da questo lotto normativo) |
| CI | Validazione documentazione e struttura repo |
| SBOM / attestazioni | Previsti in futuro (vedi [docs/RELEASE.md](docs/RELEASE.md)) |

La CI **non** inventa test del compilatore: verifica encoding UTF-8, presenza
della struttura documentale obbligatoria e link Markdown interni. Un job su
`macos-latest` resta allineato al bersaglio Apple Silicon; un job docs su
Ubuntu resta rapido per le PR.

## Quick start

Prerequisiti: Git, `bash`, `python3`, `make` (opzionale).

```bash
git clone https://github.com/gpicchiarelli/TALE.git
cd TALE
make docs-check          # oppure: ./strumenti/valida-docs.sh
```

Contributi: [CONTRIBUTING.md](CONTRIBUTING.md) · Agent: [AGENTS.md](AGENTS.md) ·
Supporto: [.github/SUPPORT.md](.github/SUPPORT.md).

## Documentazione

| Risorsa | Percorso |
| --- | --- |
| Ingresso normativa | [`NORMATIVA.md`](NORMATIVA.md) |
| PNT — panoramica | [`docs/normativa/README.md`](docs/normativa/README.md) |
| Indice PNT | [`docs/normativa/INDICE.md`](docs/normativa/INDICE.md) |
| Processo (PNT-0000) | [`docs/normativa/proposte/PNT-0000-processo.md`](docs/normativa/proposte/PNT-0000-processo.md) |
| Documento fondativo (PNT-0001) | [`docs/normativa/proposte/PNT-0001-documento-fondativo.md`](docs/normativa/proposte/PNT-0001-documento-fondativo.md) |
| TALO minimo (PNT-0002) | [`docs/normativa/proposte/PNT-0002-talo-minimo.md`](docs/normativa/proposte/PNT-0002-talo-minimo.md) |
| AArch64 minimo (PNT-0003) | [`docs/normativa/proposte/PNT-0003-aarch64-minimo.md`](docs/normativa/proposte/PNT-0003-aarch64-minimo.md) |
| Mach-O minimo (PNT-0004) | [`docs/normativa/proposte/PNT-0004-mach-o-minimo.md`](docs/normativa/proposte/PNT-0004-mach-o-minimo.md) |
| Template nuova PNT | [`docs/normativa/template.md`](docs/normativa/template.md) |
| Roadmap (§48 PNT-0001) | [Roadmap generale](docs/normativa/proposte/PNT-0001-documento-fondativo.md#48-roadmap-generale) |
| Istruzioni ChatGPT | [`docs/chatgpt/`](docs/chatgpt/LEGGIMI.md) |
| Materiale fondativo ausiliario | [`documentazione/fondativi/`](documentazione/fondativi/LEGGIMI.md) |
| Changelog | [`CHANGELOG.md`](CHANGELOG.md) |
| Release | [`docs/RELEASE.md`](docs/RELEASE.md) |

Panoramica docs: [`docs/README.md`](docs/README.md). Wiki GitHub: **disabilitata** —
la fonte di verità resta in-tree sotto `docs/`.

## Struttura del repository

```text
TALE/
├── .github/           # CI, security, Dependabot, template, CODEOWNERS
├── docs/              # Documentazione (normativa PNT, release, …)
├── documentazione/    # Materiale fondativo ausiliario
├── chatgpt/           # Appunti di lavoro (se presenti)
├── src/               # Scaffold Fase 1 (C99)
├── prove/             # Prove round-trip
├── strumenti/         # Script di supporto (validazione docs)
├── AGENTS.md          # Guida per agent Cursor
├── CHANGELOG.md
├── CITATION.cff
├── CONTRIBUTING.md
├── LICENSE            # BSD 3-Clause
├── Makefile
├── NORMATIVA.md
├── README.md
├── REUSE.toml
└── SECURITY.md
```

Scaffold Fase 1 in `src/` (vedi [`src/README.md`](src/README.md)).
Prossimo lavoro: completare TALO (CRC, sezioni), Mach-O minimo, poi `taleas`/`taleld`.

## Sviluppo e CI

### Target locali

| Target | Descrizione |
| --- | --- |
| `make docs-check` | Esegue `strumenti/valida-docs.sh` |
| `make test` | Compila ed esegue le prove Fase 1 |
| `make help` | Elenco target |

### Workflow GitHub Actions

| Workflow | Ruolo |
| --- | --- |
| `CI` | Validazione docs (Ubuntu + macOS), path-filter toolchain |
| `CodeQL` | Analisi statica (anche su albero docs-heavy) |
| `Dependency Review` | Review dipendenze sulle PR |
| `OpenSSF Scorecard` | Supply-chain scorecard |
| `Release` | Pubblicazione release da tag `v*` |

> Se la fatturazione GitHub Actions è sospesa o assente, i workflow restano
> pronti nel repository ma i run possono fallire all’accodamento.

## Roadmap

La roadmap ufficiale è la **§48 Roadmap generale** di
[PNT-0001](docs/normativa/proposte/PNT-0001-documento-fondativo.md#48-roadmap-generale):
Fase 0 (specificazione) → … → primo eseguibile AArch64 che restituisce **42**.

## Sicurezza e supporto

- Policy: [SECURITY.md](SECURITY.md)
- Come ottenere aiuto: [.github/SUPPORT.md](.github/SUPPORT.md)
- Codice di condotta: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)

## Citazione

Vedi [CITATION.cff](CITATION.cff). In BibTeX/APA usare i metadati CFF del repo.

## Licenza

Distribuito sotto **BSD 3-Clause** — [LICENSE](LICENSE)
(SPDX: `BSD-3-Clause`).

## Contributi

Flusso branch → PR → review CODEOWNERS. Le proposte di linguaggio o processo
devono seguire le **PNT**. Dettagli: [CONTRIBUTING.md](CONTRIBUTING.md).

# TALE

[![CI](https://github.com/gpicchiarelli/TALE/actions/workflows/ci.yml/badge.svg)](https://github.com/gpicchiarelli/TALE/actions/workflows/ci.yml)
[![License: Proprietary](https://img.shields.io/badge/license-Proprietary-red.svg)](LICENSE)
[![Repo: Private](https://img.shields.io/badge/repo-private-important.svg)](https://github.com/gpicchiarelli/TALE)

**TALE** è un linguaggio di programmazione **nativo italiano**, compilato e
staticamente tipizzato, memory-safe, su **italiano tecnico normato**, con
catena di compilazione proprietaria:

`TALE → TALE-0 → RI → AArch64 → TALO → Mach-O`

Primo bersaglio: **Apple Silicon** / binari **Mach-O**. Nessun LLVM/Clang/GCC
obbligatorio; nessun runtime/VM/GC obbligatorio.

> Repository **privato** e **proprietario**. L’accesso non concede diritti
> oltre allo sviluppo interno autorizzato — vedi [LICENSE](LICENSE).

## Panoramica

| Aspetto | Direzione |
| --- | --- |
| Lingua del linguaggio | Italiano tecnico normato (lessico chiuso) |
| Esecuzione | Compilato |
| Tipizzazione | Statica, tipi espliciti |
| Memoria | Memory-safe (sicurezza statica) |
| Toolchain | Proprietaria verso AArch64 / Mach-O (`taleas`, `taleld`, …) |
| Governance | Proposte Normative TALE (**PNT**) |

Il quadro fondativo è **PNT-0001**. Il processo decisionale è **PNT-0000**.

## Stato

| Area | Stato |
| --- | --- |
| Documento fondativo (PNT-0001) | Vedi [`INDICE.md`](docs/normativa/INDICE.md) |
| Processo normativo (PNT-0000) | Accettata |
| Compilatore / runtime | Non ancora nel repository (scaffold futuro) |
| CI | Validazione documentazione e struttura repo |

La CI **non** inventa test del compilatore: verifica encoding UTF-8, presenza
della struttura documentale obbligatoria e link Markdown interni. Un job su
`macos-latest` resta allineato al bersaglio Apple Silicon; un job docs su
Ubuntu resta rapido per le PR.

## Documentazione

| Risorsa | Percorso |
| --- | --- |
| Ingresso normativa | [`NORMATIVA.md`](NORMATIVA.md) |
| PNT — panoramica | [`docs/normativa/README.md`](docs/normativa/README.md) |
| Indice PNT | [`docs/normativa/INDICE.md`](docs/normativa/INDICE.md) |
| Processo (PNT-0000) | [`docs/normativa/proposte/PNT-0000-processo.md`](docs/normativa/proposte/PNT-0000-processo.md) |
| Documento fondativo (PNT-0001) | [`docs/normativa/proposte/PNT-0001-documento-fondativo.md`](docs/normativa/proposte/PNT-0001-documento-fondativo.md) |
| Template nuova PNT | [`docs/normativa/template.md`](docs/normativa/template.md) |
| Istruzioni progetto (ChatGPT) | [`docs/chatgpt/`](docs/chatgpt/LEGGIMI.md) |
| Materiale fondativo ausiliario | [`documentazione/fondativi/`](documentazione/fondativi/LEGGIMI.md) |
| Appunti / esportazioni | [`chatgpt/`](chatgpt/README.md) |

Panoramica docs: [`docs/README.md`](docs/README.md).

## Struttura del repository

```text
TALE/
├── .github/           # CI, Dependabot, template issue/PR, CODEOWNERS
├── docs/              # Documentazione (normativa PNT, …)
├── documentazione/    # Materiale fondativo ausiliario
├── chatgpt/           # Appunti di lavoro (se presenti)
├── strumenti/         # Script di supporto (validazione docs)
├── AGENTS.md          # Guida per agent Cursor
├── CONTRIBUTING.md
├── LICENSE            # Proprietary — tutti i diritti riservati
├── NORMATIVA.md       # Punto di ingresso normativa
├── README.md
└── SECURITY.md
```

La directory `src/` per il compilatore **non** è forzata vuota: comparirà
quando inizierà l’implementazione; la CI ha già un job predisposto con
path-filter.

## Sviluppo

Prerequisiti minimi oggi: Git, un editor, e (per CI locale) `bash` + `python3`.

```bash
# Validazione locale analoga al job docs
./strumenti/valida-docs.sh
```

Contributi interni: [CONTRIBUTING.md](CONTRIBUTING.md).  
Agent Cursor: [AGENTS.md](AGENTS.md).  
Sicurezza: [SECURITY.md](SECURITY.md).

### Workflow CI

- **Nome workflow:** `CI` (file `.github/workflows/ci.yml`) — usato dal badge sopra.
- Job `docs` (`ubuntu-latest`): UTF-8, struttura obbligatoria, link Markdown relativi.
- Job `macos-align` (`macos-latest`): stessi controlli su runner allineato al target futuro.
- Job `toolchain` (path-filter su `src/**`): placeholder che si attiva quando compare codice.

## Licenza

**Proprietary / Tutti i diritti riservati** — [LICENSE](LICENSE).  
Non è software open source. Non applicare licenze MIT/Apache a questo albero
senza accordo scritto del titolare.

## Contributi (privato)

Solo membri autorizzati. Flusso branch → PR → review CODEOWNERS. Le proposte
di linguaggio o processo devono seguire le PNT. Codice di condotta:
[CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

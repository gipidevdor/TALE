# AGENTS.md — guida per agent Cursor

Questo repository è **TALE**: linguaggio di programmazione nativo italiano e
toolchain di compilazione autonoma (piattaforma prevista AArch64 / Mach-O).

## Prima di modificare

1. **Non distruggere documentazione esistente.** Esplora `docs/`, `NORMATIVA.md`,
   `documentazione/` e proposte PNT prima di riscrivere.
2. **Normativa:** le decisioni di linguaggio/toolchain passano da PNT.
   Entrata: [`docs/normativa/README.md`](docs/normativa/README.md).
   Processo: [`PNT-0000`](docs/normativa/proposte/PNT-0000-processo.md).
   Documento fondativo (Accettata / Fondativa): [`PNT-0001`](docs/normativa/proposte/PNT-0001-documento-fondativo.md).
   Bootstrap binario: PNT-0002 (TALO), PNT-0003 (AArch64), PNT-0004 (Mach-O) — Accettate.
   Strumenti ufficiali in TALE: [`PNT-0005`](docs/normativa/proposte/PNT-0005-strumenti-in-tale.md) (Accettata; discussione [#4](https://github.com/gpicchiarelli/TALE/issues/4) chiusa).
   TALE-Seed: [`PNT-0006`](docs/normativa/proposte/PNT-0006-tale-seed.md) (Accettata; discussione [#5](https://github.com/gpicchiarelli/TALE/issues/5) chiusa).
   Seed VM / seedbc: [`PNT-0007`](docs/normativa/proposte/PNT-0007-seed-vm.md) (Accettata; discussione [#6](https://github.com/gpicchiarelli/TALE/issues/6) chiusa).
   SPEC VM: [`src/bootstrap/SPEC-seed-vm.md`](src/bootstrap/SPEC-seed-vm.md); formato [`seedbc-v1`](docs/normativa/vettori/seedbc-v1.md) / [`seedbc-opcode.yml`](docs/normativa/vettori/seedbc-opcode.yml).
   Onda C runtime (oracolo host): [`PNT-0010`](docs/normativa/proposte/PNT-0010-onda-c-runtime-seed.md) (Accettata; distinto da PNT-0007).
   Concorrenza (§50.15, Bozza): [`PNT-0011`](docs/normativa/proposte/PNT-0011-concorrenza-strutturata.md);
   playbook: [`playbook-concorrenza.md`](docs/agentic/playbook-concorrenza.md).
   Freeze onde: [`coordinamento-onde.md`](docs/agentic/coordinamento-onde.md).
   Materiali ChatGPT: [`docs/chatgpt/`](docs/chatgpt/LEGGIMI.md).
   Agentic: [`docs/agentic/`](docs/agentic/README.md) —
   [`mappa-ingresso.md`](docs/agentic/mappa-ingresso.md) / skill `orizzonte`;
   regola [`.cursor/rules/agent-entrypoint.mdc`](.cursor/rules/agent-entrypoint.mdc).
   Regola fondamenti: [`.cursor/rules/tale-fondamenti.mdc`](.cursor/rules/tale-fondamenti.mdc).
3. **Non duplicare** il documento fondativo fuori da PNT-0001.
4. **Italiano** nei testi utente-facing; path GitHub standard in inglese
   sotto `.github/`.
5. **Licenza BSD-3-Clause** — non introdurre dipendenze con licenze
   incompatibili senza istruzione esplicita; non duplicare LICENSE.
6. **CI onesta** — non fingere test del compilatore. Vedi `.github/workflows/ci.yml`.
7. **PNT-0005 (Accettata):** vietato C/Zig/Rust per gli strumenti (anche sotto `prove/`).
   Percorso: [`src/bootstrap/`](src/bootstrap/LEGGIMI.md) → [`src/seed/`](src/README.md) (TALE-Seed) → TALE.
   Oracoli: `make exit42-ref`, `make verifica-vettori`, `make verifica-decode`,
   `make verifica-talo`, `make verifica-negativi`, `make verifica-onda-c`,
   `make prova-taleas-exit42`, `make prova-taleld-exit42`,
   `make prova-exit42-run` (firma+run pre-firma; non sono `taleld`/`taleas`).
   Onda B: algoritmi Seed in `src/seed/`; nuclei macchina (writer TALO/Mach-O, encode) in `src/bootstrap/nucleo/`; `make verifica-seed` quando presente.
   Onda C seedbc/VM (PNT-0007): `make verifica-seedbc`; smoke `make seed-run-taleas` / `make seed-run-taleld` (VM macchina, non ospite).
   Onda C (PNT-0010): interprete Seed host sotto `strumenti/seed-interprete.py` — oracolo, non prodotto.
   Marker `.github/TOOLCHAIN_READY` solo con prodotto reale (smoke VM verdi; non per solo oracolo PNT-0010).
8. **Freeze onde parallele:** non modificare senza sync
   `src/seed/**`, `src/bootstrap/nucleo/**`, `docs/assets/tale-hero.*`,
   `docs/normativa/proposte/PNT-0007*`. Mappa owner e path consentiti (binari A–D):
   [`docs/agentic/coordinamento-onde.md`](docs/agentic/coordinamento-onde.md).
   Terminologia: **piattaforma**, non «bersaglio».

## Struttura rilevante

| Percorso | Ruolo |
| --- | --- |
| `docs/normativa/` | PNT, template, indice, vettori |
| `docs/agentic/` | Playbook e policy per agent |
| `docs/chatgpt/` | Istruzioni e guida per il progetto ChatGPT |
| `documentazione/fondativi/` | Puntatore al fondativo (canone = PNT-0001) |
| `src/` | Prodotto TALE; vedi [`src/README.md`](src/README.md) |
| `src/bootstrap/` | Hex / SPEC documentate (pre-Seed) |
| `src/bootstrap/nucleo/` | Nuclei macchina Onda B (writer / encode) |
| `src/seed/` | Sorgenti ufficiali TALE-Seed (`.seed`) |
| `prove/` | Policy prove (niente toolchain ospite parallela) |
| `.github/` | CI, template issue/PR, Dependabot, CODEOWNERS |
| `strumenti/` | Script di supporto (docs, agent-check, oracoli, verifica-seed) |

## Commit e remote

Commit solo se richiesto dall’utente. Non force-push su `main`. Non aggiornare
la git config globale. Repository GitHub: **privato**
([gpicchiarelli/TALE](https://github.com/gpicchiarelli/TALE)).

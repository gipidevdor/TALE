<!--
SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
SPDX-License-Identifier: BSD-3-Clause
-->

# Contesto di prodotto — TALE

Questo documento governa il **prodotto** TALE (linguaggio, toolchain, normativa).
Il **metodo** di lavoro degli agenti è in [`AGENTS.md`](../../AGENTS.md).

Regole Cursor di prodotto: `.cursor/rules/tale-fondamenti.mdc`,
`italiano-tecnico.mdc`, `toolchain-src.mdc`, `docs-normativa-pnt.mdc`,
`sicurezza-catena.mdc`, `agent-entrypoint.mdc`.

## Identità

Repository **TALE**: linguaggio nativo italiano, compilato, staticamente tipizzato,
memory-safe, su italiano tecnico normato. Piattaforma prevista: AArch64 / Mach-O.

## Prima di modificare (prodotto)

1. **Non distruggere la documentazione esistente.** Esplorare `docs/`, `NORMATIVA.md`,
   `documentazione/` e le proposte PNT prima di riscrivere.
2. **Normativa:** le decisioni di linguaggio/toolchain passano da PNT.
   Entrata: [`docs/normativa/README.md`](../normativa/README.md).
   Processo: [`PNT-0000`](../normativa/proposte/PNT-0000-processo.md).
   Documento fondativo (Accettata / Fondativa):
   [`PNT-0001`](../normativa/proposte/PNT-0001-documento-fondativo.md).
   Bootstrap binario: PNT-0002 (TALO), PNT-0003 (AArch64), PNT-0004 (Mach-O) —
   Accettate.
   Strumenti ufficiali in TALE:
   [`PNT-0005`](../normativa/proposte/PNT-0005-strumenti-in-tale.md)
   (Accettata; discussione [#4](https://github.com/gpicchiarelli/TALE/issues/4) chiusa).
   TALE-Seed: [`PNT-0006`](../normativa/proposte/PNT-0006-tale-seed.md)
   (Accettata; discussione [#5](https://github.com/gpicchiarelli/TALE/issues/5) chiusa).
   Seed VM / seedbc: [`PNT-0007`](../normativa/proposte/PNT-0007-seed-vm.md)
   (Accettata; discussione [#6](https://github.com/gpicchiarelli/TALE/issues/6) chiusa).
   SPEC VM: [`src/bootstrap/SPEC-seed-vm.md`](../../src/bootstrap/SPEC-seed-vm.md);
   formato [`seedbc-v1`](../normativa/vettori/seedbc-v1.md) /
   [`seedbc-opcode.yml`](../normativa/vettori/seedbc-opcode.yml).
   Onda C3 runtime prodotto: chiusa
   ([#8](https://github.com/gpicchiarelli/TALE/issues/8)); marker
   `.github/TOOLCHAIN_READY` giustificato dagli smoke VM.
   Onda C runtime (oracolo host):
   [`PNT-0010`](../normativa/proposte/PNT-0010-onda-c-runtime-seed.md)
   (Accettata; distinto da PNT-0007).
   **Onda D** (lower `.seed`→seedbc — norma + oracolo): chiusa
   ([#10](https://github.com/gpicchiarelli/TALE/issues/10));
   [`PNT-0008`](../normativa/proposte/PNT-0008-grammatica-ll1-seed.md) e
   [`PNT-0009`](../normativa/proposte/PNT-0009-forma-moduli-seed.md)
   **Accettate**; SPEC
   [`SPEC-seed-lower.md`](../../src/bootstrap/SPEC-seed-lower.md);
   oracolo `make verifica-seed-lower` (≠ prodotto).
   **Onda E** (lower prodotto): **aperta / WIP — E4/E5 parziale**
   ([#21](https://github.com/gpicchiarelli/TALE/issues/21)); cammino =
   `abbassa` su seed-vm; hex E2 deprecato; PNT-0012 Bozza; gap taleld;
   guida [`onda-e/LEGGIMI.md`](../../src/bootstrap/onda-e/LEGGIMI.md).
   Concorrenza (§50.15, Bozza):
   [`PNT-0011`](../normativa/proposte/PNT-0011-concorrenza-strutturata.md);
   playbook: [`playbook-concorrenza.md`](playbook-concorrenza.md).
   Freeze / E aperta: [`coordinamento-onde.md`](coordinamento-onde.md).
   Materiali ChatGPT: [`docs/chatgpt/`](../chatgpt/LEGGIMI.md).
   Agentic: [`README.md`](README.md) —
   [`mappa-ingresso.md`](mappa-ingresso.md) / skill `orizzonte`.
3. **Non duplicare** il documento fondativo fuori da PNT-0001.
4. **Italiano** nei testi utente-facing; path GitHub standard in inglese sotto
   `.github/`.
5. **Licenza BSD-3-Clause** — non introdurre dipendenze con licenze incompatibili
   senza istruzione esplicita; non duplicare LICENSE.
6. **CI onesta** — non fingere test del compilatore. Vedi `.github/workflows/ci.yml`.
7. **PNT-0005 (Accettata):** vietato C/Zig/Rust per gli strumenti (anche sotto
   `prove/`). Percorso: [`src/bootstrap/`](../../src/bootstrap/LEGGIMI.md) →
   [`src/seed/`](../../src/README.md) (TALE-Seed) → TALE.
   Oracoli: `make exit42-ref`, `make verifica-vettori`, `make verifica-decode`,
   `make verifica-talo`, `make verifica-negativi`, `make verifica-onda-c`,
   `make verifica-seed-lower`, `make prova-taleas-exit42`,
   `make prova-taleld-exit42`, `make prova-exit42-run` (firma+run pre-firma;
   non sono `taleld`/`taleas`).
   Onda B: algoritmi Seed in `src/seed/`; nuclei macchina (writer TALO/Mach-O,
   encode) in `src/bootstrap/nucleo/`; `make verifica-seed` quando presente.
   Onda C seedbc/VM (PNT-0007): `make verifica-seedbc`; smoke
   `make seed-run-taleas` / `make seed-run-taleld` (VM macchina, non ospite).
   Onda C (PNT-0010): interprete Seed host sotto `strumenti/seed-interprete.py` —
   oracolo, non prodotto.
   Onda D: oracolo lower `strumenti/seed-lower.py` — riproducibilità golden
   seedbc; non lower prodotto.
   Marker `.github/TOOLCHAIN_READY` solo con prodotto reale (smoke VM verdi; non
   per solo oracolo PNT-0010/D4; **non** = compilatore TALE completo).
8. **Freeze / path caldi:** vedi
   [`coordinamento-onde.md`](coordinamento-onde.md) (E aperta: sync su lower
   prodotto / body `.seed` / golden seedbc). Terminologia: **piattaforma**,
   non «bersaglio».
9. **Mappa onde D→E→F**:

   | Onda | Stato | Obiettivo |
   | --- | --- | --- |
   | **D** | Chiusa (#10) | Norma 0008/0009; SPEC lower; oracolo `verifica-seed-lower`; CI + smoke C3 |
   | **E** | **Aperta / WIP** (#21); E4/E5 parziale | `abbassa`@VM; hex E2 deprecato; PNT-0012 Bozza; gap taleld via abbassa |
   | **F** | **Aperta (norma)** | PNT-0013 Bozza (`talec` / Fase 6) — [#33](https://github.com/gpicchiarelli/TALE/issues/33); solo norma, non codice `talec` |

   Catena e2e dimostrata (D5):
   `.seed --(verifica-seed-lower)--> ≡ .seedbc.bin --(seed-run-*)--> golden / exit 42`.
   Catena prodotto E (parziale): `abbassa.seedbc --(seed-vm)--> ≡ taleas.seedbc.bin`;
   hex E2 deprecato come path primario
   ([`onda-e/LEGGIMI.md`](../../src/bootstrap/onda-e/LEGGIMI.md)). Gate D5-su-`main`
   soddisfatto. Non chiudere §50 «di fatto» in 0008/0009;
   PNT-0011 resta Bozza fuori dal cammino exit42.

## Struttura rilevante

| Percorso | Ruolo |
| --- | --- |
| `docs/normativa/` | PNT, template, indice, vettori |
| `docs/agentic/` | Playbook e policy per agent |
| `docs/chatgpt/` | Istruzioni e guida per il progetto ChatGPT |
| `documentazione/fondativi/` | Puntatore al fondativo (canone = PNT-0001) |
| `src/` | Prodotto TALE; vedi [`src/README.md`](../../src/README.md) |
| `src/bootstrap/` | Hex / SPEC documentate (pre-Seed) |
| `src/bootstrap/nucleo/` | Nuclei macchina Onda B (writer / encode) |
| `src/seed/` | Sorgenti ufficiali TALE-Seed (`.seed`) |
| `prove/` | Policy prove (niente toolchain ospite parallela) |
| `.github/` | CI, template issue/PR, Dependabot, CODEOWNERS |
| `strumenti/` | Script di supporto (docs, agent-check, oracoli, verifica-seed) |

## Commit e remote (prodotto)

Commit solo se richiesto dall’utente (vedi anche `AGENTS.md` §14). Non fare
force-push su `main`. Non aggiornare la git config globale. Repository GitHub:
**privato** ([gpicchiarelli/TALE](https://github.com/gpicchiarelli/TALE)).

## Avvio rapido agent

1. [`AGENTS.md`](../../AGENTS.md) — metodo
2. Questo file — prodotto
3. [`mappa-ingresso.md`](mappa-ingresso.md) — un playbook
4. `make agent-check`

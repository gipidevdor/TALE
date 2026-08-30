<!--
SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
SPDX-License-Identifier: BSD-3-Clause
-->

# Contesto di prodotto — TALE

Questo documento governa il **prodotto** TALE (linguaggio, catena degli strumenti, normativa).
Il **metodo** di lavoro degli agenti è in [`AGENTS.md`](../../AGENTS.md).

Regole Cursor di prodotto: `.cursor/rules/tale-fondamenti.mdc`,
`italiano-tecnico.mdc`, `toolchain-src.mdc`, `docs-normativa-pnt.mdc`,
`sicurezza-catena.mdc`, `agent-entrypoint.mdc`.

## Identità

Repository **TALE**: linguaggio nativo italiano, compilato, staticamente tipizzato,
con sicurezza della memoria e italiano tecnico normato. Piattaforma prevista:
AArch64 / Mach-O.

I nomi pubblici storici `talec`, `taleas`, `taleld`, TALO e `seedbc`, così come
percorsi, estensioni e comandi documentati, non vanno rinominati senza processo
e migrazione espliciti. **Fondazione** è il termine concettuale preferito;
`Seed` resta parte dei nomi storici e delle interfacce esistenti.

## Prima di modificare (prodotto)

1. **Non distruggere la documentazione esistente.** Esplorare `docs/`, `NORMATIVA.md`,
   `documentazione/` e le proposte PNT prima di riscrivere.
2. **Normativa:** le decisioni di linguaggio e della catena degli strumenti passano da PNT.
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
   `.github/TOOLCHAIN_READY` giustificato dalle prove minime sulla macchina Seed.
   Onda C di esecuzione (oracolo nell’ambiente ospite):
   [`PNT-0010`](../normativa/proposte/PNT-0010-onda-c-runtime-seed.md)
   (Accettata; distinto da PNT-0007).
   **Onda D** (abbassamento `.seed`→seedbc — norma e oracolo): chiusa
   ([#10](https://github.com/gpicchiarelli/TALE/issues/10));
   [`PNT-0008`](../normativa/proposte/PNT-0008-grammatica-ll1-seed.md) e
   [`PNT-0009`](../normativa/proposte/PNT-0009-forma-moduli-seed.md)
   **Accettate**; SPEC
   [`SPEC-seed-lower.md`](../../src/bootstrap/SPEC-seed-lower.md);
   oracolo `make verifica-seed-lower` (≠ prodotto).
   **Onda E** (abbassamento nel prodotto): **chiusa**
   ([#21](https://github.com/gpicchiarelli/TALE/issues/21)); `abbassa` su
   seed-vm (taleas+taleld); ambiente ospite ≡ riferimento binario; esadecimale E2 deprecato; PNT-0012 Accettata;
   guida [`onda-e/LEGGIMI.md`](../../src/bootstrap/onda-e/LEGGIMI.md).
   Concorrenza (§50.15, Bozza):
   [`PNT-0011`](../normativa/proposte/PNT-0011-concorrenza-strutturata.md);
   playbook: [`playbook-concorrenza.md`](playbook-concorrenza.md).
   Freeze / post-E: [`coordinamento-onde.md`](coordinamento-onde.md).
   Materiali ChatGPT/Codex: [`docs/chatgpt/LEGGIMI.md`](../chatgpt/LEGGIMI.md)
   (ISTRUZIONI, governo PNT, deposito).
   Agentic: [`README.md`](README.md) —
   [`mappa-ingresso.md`](mappa-ingresso.md) / skill `orizzonte`.
3. **Non duplicare** il documento fondativo fuori da PNT-0001.
4. **Italiano** nei testi rivolti alle persone; percorsi GitHub standard in inglese sotto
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
   Onda C seedbc/VM (PNT-0007): `make verifica-seedbc`; prove minime
   `make seed-run-taleas` / `make seed-run-taleld` (VM macchina, non ospite).
   Onda C (PNT-0010): interprete Seed nell’ambiente ospite sotto `strumenti/seed-interprete.py` —
   oracolo, non prodotto.
   Onda D: oracolo di abbassamento `strumenti/seed-lower.py` — riproducibilità
   del riferimento seedbc; non è l’abbassatore del prodotto.
   Onda F: `talec.seed` attua F2 e i profili F3a…F3km accettati. L’oracolo
   consolidato `make verifica-profili-f3-tale` copre 299 canoni e 841 negativi;
   `make verifica-onda-f-vm` verifica la catena prodotto su Apple Silicon.
   Marcatore `.github/TOOLCHAIN_READY` solo con prodotto reale (prove minime sulla macchina verdi; non
   per solo oracolo PNT-0010/D4; **non** = compilatore TALE completo).
8. **Freeze — congelamento dei percorsi critici:** vedi
   [`coordinamento-onde.md`](coordinamento-onde.md) (post-E: coordinamento su abbassatore
   del prodotto, corpi `.seed` e riferimenti seedbc). Terminologia: **piattaforma**,
   non «bersaglio».
9. **Mappa onde D→E→F**:

   | Onda | Stato | Obiettivo |
   | --- | --- | --- |
   | **D** | Chiusa (#10) | Norma 0008/0009; specifica dell’abbassamento; oracolo `verifica-seed-lower`; integrazione continua e prove minime C3 |
   | **E** | **Chiusa** (#21) | `abbassa` sulla macchina per taleas e taleld; ambiente ospite ≡ riferimento; esadecimale E2 deprecato; PNT-0012 Accettata |
   | **F** | **F3km + nucleo** | PNT-0013 e PNT-0016…0314 Accettate; PNT-0315 **Sostituita**; [PNT-0316](../normativa/proposte/PNT-0316-granularita-consolidamento-pnt.md)/[0317](../normativa/proposte/PNT-0317-profilo-aritmetico-talec-consolidato.md) Accettate ([#346](https://github.com/gpicchiarelli/TALE/issues/346)); [PNT-0318](../normativa/proposte/PNT-0318-funzioni-intere-minime.md)…[0322](../normativa/proposte/PNT-0322-iterazione-limitata-riduzione.md) Accettate ([#347](https://github.com/gpicchiarelli/TALE/issues/347)); [PNT-0323](../normativa/proposte/PNT-0323-coppia-indicizzabile-totalizzata.md)…[0325](../normativa/proposte/PNT-0325-passaggio-vettore-per-valore.md) Accettate ([#348](https://github.com/gpicchiarelli/TALE/issues/348)); [PNT-0326](../normativa/proposte/PNT-0326-vettore-posseduto-nel-frame.md)…[0328](../normativa/proposte/PNT-0328-doppio-prestito-immutabile.md) Accettate ([#349](https://github.com/gpicchiarelli/TALE/issues/349)); [PNT-0329](../normativa/proposte/PNT-0329-collegamento-due-oggetti-talo.md)…[0332](../normativa/proposte/PNT-0332-interfaccia-binaria-parametrica-moduli.md) Accettate ([#350](https://github.com/gpicchiarelli/TALE/issues/350)); [PNT-0333](../normativa/proposte/PNT-0333-codegen-collegamento-guidati-interfaccia.md)…[0336](../normativa/proposte/PNT-0336-firma-binaria-omogenea-tali.md) Accettate ([#351](https://github.com/gpicchiarelli/TALE/issues/351)); [PNT-0337](../normativa/proposte/PNT-0337-collegamento-tre-moduli-due-interfacce.md)…[0340](../normativa/proposte/PNT-0340-ordine-oggetti-indipendente.md) Accettate ([#352](https://github.com/gpicchiarelli/TALE/issues/352)); [PNT-0341](../normativa/proposte/PNT-0341-pacchetto-oggetti-talo.md)…[0344](../normativa/proposte/PNT-0344-ordinamento-topologico-grafo-talo.md) Accettate ([#353](https://github.com/gpicchiarelli/TALE/issues/353)); [PNT-0345](../normativa/proposte/PNT-0345-piano-topologico-parametrico.md)…[0349](../normativa/proposte/PNT-0349-pacchetto-topologico-cinque-oggetti.md) Accettate ([#354](https://github.com/gpicchiarelli/TALE/issues/354)); [PNT-0350](../normativa/proposte/PNT-0350-rappresentazione-intermedia-minima.md)…[0358](../normativa/proposte/PNT-0358-diagnostica-rim1-strutturata.md) Accettate ([#355](https://github.com/gpicchiarelli/TALE/issues/355)); profilo canone `talec-funzioni*` + moduli fino a 0349 + RIM1 fino a 0358 + `talec.seed` aritmetico; **non** F3kn. Prossimo: **stop** pre-0360 (ricorsione/T0Z1/RIG1); autocompilazione; [`onda-f/LEGGIMI.md`](../../src/bootstrap/onda-f/LEGGIMI.md) |

   Catena e2e dimostrata (D5):
   `.seed --(verifica-seed-lower)--> ≡ .seedbc.bin --(seed-run-*)--> riferimento / uscita 42`.
   Catena prodotto E: `abbassa.seedbc --(seed-vm)--> ≡ taleas.seedbc.bin`;
   `abbassa-taleld.seedbc --(seed-vm)--> ≡ taleld.seedbc.bin`;
   esadecimale E2 deprecato come percorso primario
   ([`onda-e/LEGGIMI.md`](../../src/bootstrap/onda-e/LEGGIMI.md)). Gate D5-su-`main`
   soddisfatto. Non chiudere §50 «di fatto» in 0008/0009;
   PNT-0011 resta Bozza fuori dal cammino exit42.

## Struttura rilevante

| Percorso | Ruolo |
| --- | --- |
| `docs/progetto/` | Architettura, stato effettivo e orientamento umano al prodotto |
| `docs/terminologia/` | Repertorio, corrispondenze e regole per la nuova prosa |
| `docs/linguaggio/` | Guide informative ai profili di linguaggio realmente attuati |
| `docs/normativa/` | PNT, template, indice, vettori |
| `docs/agentic/` | Playbook e policy per agent |
| `docs/chatgpt/` | Prompt ChatGPT/Codex (ISTRUZIONI, governo PNT, deposito) |
| `documentazione/fondativi/` | Puntatore al fondativo (canone = PNT-0001) |
| `src/` | Prodotto TALE; vedi [`src/README.md`](../../src/README.md) |
| `src/bootstrap/` | Hex / SPEC documentate (pre-Seed) |
| `src/bootstrap/nucleo/` | Nuclei macchina Onda B (writer / encode) |
| `src/seed/` | Sorgenti ufficiali TALE-Seed (`.seed`) |
| `prove/` | Politica delle prove; nessuna catena parallela nell’ambiente ospite |
| `.github/` | Integrazione continua, modelli per segnalazioni e richieste, Dependabot, CODEOWNERS |
| `strumenti/` | Script di supporto (docs, agent-check, oracoli, verifica-seed) |

## Commit e remote (prodotto)

Commit solo se richiesto dall’utente (vedi anche `AGENTS.md` §14). Non fare
force-push su `main`. Non aggiornare la git config globale. Repository GitHub:
**privato** ([gpicchiarelli/TALE](https://github.com/gpicchiarelli/TALE)).

## Avvio rapido agent

1. [`AGENTS.md`](../../AGENTS.md) — metodo (§19–§23: autorità normativa, quando
   serve una PNT, normazione incrementale, principi/catena, sicurezza binaria)
2. Questo file — prodotto (dettaglio sotto)
3. [`mappa-ingresso.md`](mappa-ingresso.md) — un playbook
4. `make agent-check`

### Regole permanenti agente (prodotto; dettaglio di AGENTS §19–§23)

- **Autorità:** PNT Accettate + INDICE; Bozza ≠ canone; codice ≠ norma;
  PNT-0001 Fondativa prevale; non duplicarne il corpo.
- **Serve PNT** per sintassi/semantica/formati/bootstrap/processo; correzioni
  attuative ok se non cambiano la norma (PNT-0000).
- **Normazione incrementale:** non riscrivere una Accettata in loco; non chiudere
  §50 senza PNT; non elevare Bozza senza processo.
- **Catena / dipendenze:** `TALE → TALE-0 → RI → AArch64 → TALO → Mach-O`; no
  LLVM/Clang/GCC obbligatori; no runtime obbligatorio; PNT-0005 — strumenti in
  TALE (`taleas`/`taleld`/…), ospite solo oracolo.
- **Sicurezza binaria:** ingressi non fidati; validatori; determinismo pre-firma
  (PNT-0001 §40, PNT-0004); niente «42» / TOOLCHAIN_READY senza evidenza
  (`policy-evidenze.md`).
- **Prompt ChatGPT/Codex:** [`docs/chatgpt/LEGGIMI.md`](../chatgpt/LEGGIMI.md).

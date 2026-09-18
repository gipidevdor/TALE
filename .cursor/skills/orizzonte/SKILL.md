---
name: orizzonte
description: >-
  Entrypoint agentic TALE: mappa 30s/profondo, decision tree playbook/skill,
  freeze onde. Usare all’avvio sessione, quando non sai cosa leggere prima,
  o per orientare un subagent senza duplicare PNT-0001.
---

# Skill orizzonte — ingresso agentic

## Prima lettura (obbligatoria se disorientati)

1. `AGENTS.md` — **metodo** (come lavorare)
2. `docs/agentic/progetto-tale.md` — **prodotto** (vincoli TALE)
3. `docs/agentic/mandato-sviluppo.md` — **cultura** (spirito critico, leave-better)
4. `docs/agentic/mappa-ingresso.md` (+ `mappa-ingresso.yaml` se serve routing)
5. `make agent-check`

## Scegli un solo ramo

Apri **un** playbook dalla mappa (albero in `mappa-ingresso.md`). Non caricare
tutte le PNT Accettate «per completezza».

| Segnale utente | Destinazione |
| --- | --- |
| PNT / decisione | skill `pnt` + `docs/agentic/playbook-pnt.md` |
| Concorrenza / §50.15 | `docs/agentic/playbook-concorrenza.md` (Bozza ≠ canone) |
| 42 / taleas / Seed | skill `primo-traguardo` |
| Docs / link | skill `tale-docs` |
| Subagent | `docs/agentic/template-brief-subagent.md` |
| Path caldi | `docs/agentic/coordinamento-onde.md` |

## Vincoli fissi

- Non duplicare PNT-0001.
- Bozza ≠ Accettata (fonte: `docs/normativa/INDICE.md`).
- Freeze: `docs/agentic/coordinamento-onde.md` e `docs/agentic/progetto-tale.md`.
- Commit solo se l’utente lo chiede (`AGENTS.md` §14).
- CI onesta: niente test finti del compilatore.

## Chiusura

Prima di dichiarare il task fatto: `docs/agentic/definition-of-done.md`.
Se hai toccato docs/meta: `make docs-check` e, se infrastruttura agentic,
`make agent-check`.

---
name: orizzonte
description: >-
  Entrypoint agentic TALE: mappa 30s/profondo, decision tree playbook/skill,
  freeze onde. Usare all’avvio sessione, quando non sai cosa leggere prima,
  o per orientare un subagent senza duplicare PNT-0001.
---

# Skill orizzonte — ingresso agentic

## Prima lettura (obbligatoria se disorientati)

1. `AGENTS.md`
2. `docs/agentic/mappa-ingresso.md` (+ `mappa-ingresso.yaml` se serve routing automatico)
3. `make agent-check`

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
- Freeze: vedi `docs/agentic/coordinamento-onde.md` e `AGENTS.md`.
- Commit solo se l’utente lo chiede.
- CI onesta: niente test finti del compilatore.

## Chiusura

Prima di dichiarare il task fatto: `docs/agentic/definition-of-done.md`.
Se hai toccato docs/meta: `make docs-check` e, se infrastruttura agentic,
`make agent-check`.

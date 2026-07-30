# Mappa ingresso — routing agent (30 s / profondo)

Indice operativo per scegliere **cosa leggere prima**. Non sostituisce
[`AGENTS.md`](../../AGENTS.md) (metodo),
[`progetto-tale.md`](progetto-tale.md) (prodotto) né PNT-0001.
Versione macchina-leggibile: [`mappa-ingresso.yaml`](mappa-ingresso.yaml).

## Percorso a 30 secondi

1. [`AGENTS.md`](../../AGENTS.md) — metodo.
2. [`progetto-tale.md`](progetto-tale.md) — prodotto / vincoli TALE.
3. [`mandato-sviluppo.md`](mandato-sviluppo.md) — cultura (spirito critico, leave-better).
4. Questa mappa: albero sotto → apri **un** playbook.
5. `make agent-check` (e `make docs-check` se tocchi docs).

Stop. Non leggere tutto il fondativo «per abitudine»: aprilo solo se il compito
tocca canone o §50.

## Percorso profondo (quando serve)

| Ordine | Documento | Perché |
| --- | --- | --- |
| 1 | [PNT-0000](../normativa/proposte/PNT-0000-processo.md) | Stati e processo |
| 2 | [PNT-0001](../normativa/proposte/PNT-0001-documento-fondativo.md) | Canone (citare, non duplicare) |
| 3 | [INDICE.md](../normativa/INDICE.md) | Stati reali delle PNT |
| 4 | [definition-of-done.md](definition-of-done.md) | Checklist chiusura task |
| 5 | [coordinamento-onde.md](coordinamento-onde.md) | Freeze path / owner |
| 6 | [policy-evidenze.md](policy-evidenze.md) | Cosa conta come prova |

## Albero decisionale

```text
Compito?
├─ Prima sessione / clone          → onboarding-agent.md (+ skill orizzonte)
├─ Nuova o aggiorna PNT            → playbook-pnt.md (+ skill pnt)
├─ Concorrenza / §50.15            → playbook-concorrenza.md (Bozza ≠ canone)
├─ Bootstrap / 42 / taleas / Seed  → skill primo-traguardo + investigazione
├─ Docs / link / INDICE            → skill tale-docs + playbook-ci.md
├─ Review PR / diff                → playbook-review.md
├─ CI / Actions                    → playbook-ci.md
├─ Gap / causa / stato repo        → playbook-investigazione.md
├─ Lanciare subagent               → template-brief-subagent.md
└─ Path in freeze / onde           → coordinamento-onde.md ⚠ sync prima
```

## Skill Cursor (progetto)

| Skill | Quando |
| --- | --- |
| [`orizzonte`](../../.cursor/skills/orizzonte/SKILL.md) | Orientamento; punta qui e agli entrypoint |
| [`pnt`](../../.cursor/skills/pnt/SKILL.md) | Proposte normative |
| [`tale-docs`](../../.cursor/skills/tale-docs/SKILL.md) | `make docs-check` |
| [`primo-traguardo`](../../.cursor/skills/primo-traguardo/SKILL.md) | Fasi 0–4 / Mach-O 42 |

## Regole anti-deriva

- **Bozza ≠ Accettata.** Controlla `INDICE.md` prima di trattare una PNT come canone.
- **Freeze:** non riscrivere path caldi senza sync ([coordinamento-onde.md](coordinamento-onde.md)).
- Terminologia: **piattaforma**, non «bersaglio».
- Decisioni nuove → PNT (PNT-0000), non codice vincolante inventato.
- Numeri PNT: sempre da file + INDICE (mai da memoria di chat).

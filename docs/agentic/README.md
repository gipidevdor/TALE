# Sviluppo agentic — indice

Infrastruttura operativa per gli agent (Cursor e compatibili) sul repository
TALE. Non è materiale di marketing: playbook, checklist e policy verificabili.

## Avvio rapido

1. [`../../AGENTS.md`](../../AGENTS.md) — **metodo** (come l’agente lavora)
2. [`progetto-tale.md`](progetto-tale.md) — **prodotto** (vincoli TALE)
3. [`mandato-sviluppo.md`](mandato-sviluppo.md) — **cultura** (orizzonte, spirito critico, leave-better)
4. [`mappa-ingresso.md`](mappa-ingresso.md) — routing 30 s (regola `agent-entrypoint`)
5. `make agent-check` — completezza ambiente agentic
6. Per capacità o terminologia: strategia e repertorio indicati sotto
7. Playbook adatto al compito (sotto)

## Playbook

| Documento | Quando |
| --- | --- |
| [progetto-tale.md](progetto-tale.md) | Contesto prodotto / PNT / freeze / struttura |
| [mandato-sviluppo.md](mandato-sviluppo.md) | Cultura operativa / leave-better / spirito critico |
| [onboarding-agent.md](onboarding-agent.md) | Prima sessione / nuovo clone |
| [mappa-ingresso.md](mappa-ingresso.md) | Routing compito → playbook |
| [playbook-investigazione.md](playbook-investigazione.md) | Capire stato, gap, cause |
| [playbook-pnt.md](playbook-pnt.md) | Aprire o aggiornare una PNT |
| [playbook-concorrenza.md](playbook-concorrenza.md) | §50.15 / PNT-0011 |
| [playbook-review.md](playbook-review.md) | Review di PR / diff |
| [playbook-ci.md](playbook-ci.md) | CI locale e GitHub Actions |
| [definition-of-done.md](definition-of-done.md) | Checklist DoD agentica |
| [template-brief-subagent.md](template-brief-subagent.md) | Brief per Task/subagent |
| [policy-evidenze.md](policy-evidenze.md) | Evidenze, determinismo, no API inventate |
| [mcp.md](mcp.md) | Quali MCP usare e quando |
| [coordinamento-onde.md](coordinamento-onde.md) | Freeze path caldi e owner chat parallele |
| [Strategia di autocompilazione](../progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md) | Traguardo, condizioni e misure qualitative |
| [Repertorio terminologico](../terminologia/README.md) | Italiano tecnico, nomi storici e controllo automatico |

## Skill di progetto

| Skill | Percorso |
| --- | --- |
| `orizzonte` | [`.cursor/skills/orizzonte/`](../../.cursor/skills/orizzonte/SKILL.md) |
| `pnt` | [`.cursor/skills/pnt/`](../../.cursor/skills/pnt/SKILL.md) |
| `tale-docs` | [`.cursor/skills/tale-docs/`](../../.cursor/skills/tale-docs/SKILL.md) |
| `primo-traguardo` | [`.cursor/skills/primo-traguardo/`](../../.cursor/skills/primo-traguardo/SKILL.md) |

## Tooling

```bash
make help
make docs-check
make agent-check
make verifica-terminologia
```

Script: [`../../strumenti/agent-check.sh`](../../strumenti/agent-check.sh),
[`../../strumenti/valida-docs.sh`](../../strumenti/valida-docs.sh).

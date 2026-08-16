# Mappa ingresso — routing agent (30 s / profondo)

Indice operativo per scegliere **cosa leggere prima**. Non sostituisce
[`AGENTS.md`](../../AGENTS.md) (metodo),
[`progetto-tale.md`](progetto-tale.md) (prodotto) né PNT-0001.
Versione macchina-leggibile: [`mappa-ingresso.yaml`](mappa-ingresso.yaml).

## Percorso a 30 secondi

1. [`AGENTS.md`](../../AGENTS.md) — metodo.
2. [`docs/progetto/STATO.md`](../progetto/STATO.md) — stato effettivo del prodotto.
3. [`progetto-tale.md`](progetto-tale.md) — vincoli operativi specifici di TALE.
4. [`mandato-sviluppo.md`](mandato-sviluppo.md) — cultura (spirito critico, miglioramento circoscritto).
5. Questa mappa: albero sotto → apri **un** playbook.
6. Per nuove capacità, leggere la
   [strategia di autocompilazione](../progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md).
7. Per nuova prosa, consultare il
   [repertorio terminologico](../terminologia/REPERTORIO.md).
8. `make agent-check` (e `make docs-check` se tocchi la documentazione).

Stop. Non leggere tutto il fondativo «per abitudine»: aprilo solo se il compito
tocca canone o §50.

## Percorso profondo (quando serve)

| Ordine | Documento | Perché |
| --- | --- | --- |
| 1 | [PNT-0000](../normativa/proposte/PNT-0000-processo.md) | Stati e processo |
| 2 | [PNT-0001](../normativa/proposte/PNT-0001-documento-fondativo.md) | Canone (citare, non duplicare) |
| 3 | [INDICE.md](../normativa/INDICE.md) | Stati reali delle PNT |
| 4 | [PANORAMICA.md](../normativa/PANORAMICA.md) | Mappa tematica del canone |
| 5 | [ARCHITETTURA.md](../progetto/ARCHITETTURA.md) | Confini e dipendenze dei componenti |
| 6 | [definition-of-done.md](definition-of-done.md) | Lista di controllo per la chiusura dell’incarico |
| 7 | [coordinamento-onde.md](coordinamento-onde.md) | Percorsi temporaneamente riservati e responsabilità |
| 8 | [policy-evidenze.md](policy-evidenze.md) | Cosa conta come prova |

## Albero decisionale

```text
Compito?
├─ Prima sessione / clone          → onboarding-agent.md (+ skill orizzonte)
├─ Nuova o aggiorna PNT            → playbook-pnt.md (+ skill pnt)
├─ Concorrenza / §50.15            → playbook-concorrenza.md (Bozza ≠ canone)
├─ Bootstrap / 42 / taleas / Seed  → skill primo-traguardo + investigazione
├─ Docs / link / INDICE            → skill tale-docs + playbook-ci.md
├─ Revisione richiesta / differenza → playbook-review.md
├─ CI / Actions                    → playbook-ci.md
├─ Gap / causa / stato repo        → playbook-investigazione.md
├─ Lanciare subagent               → template-brief-subagent.md
└─ Percorsi congelati / onde       → coordinamento-onde.md ⚠ coordinarsi prima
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
- **Freeze:** non riscrivere percorsi critici senza coordinamento ([coordinamento-onde.md](coordinamento-onde.md)).
- Terminologia: **piattaforma**, non «bersaglio».
- Nuova prosa: repertorio + `make verifica-terminologia`.
- Nuova capacità: motivazione rispetto al Profilo di autocompilazione TALE.
- Decisioni nuove → PNT (PNT-0000), non codice vincolante inventato.
- Numeri PNT: sempre da file + INDICE (mai da memoria di chat).

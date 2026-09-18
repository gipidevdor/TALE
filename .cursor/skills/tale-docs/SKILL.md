---
name: tale-docs
description: >-
  Valida la documentazione TALE con strumenti/valida-docs.sh e make docs-check.
  Usare dopo modifiche a Markdown/YAML di progetto, PNT, README, o prima di una PR.
---

# Skill tale-docs — validazione documentazione

## Comando

```bash
make docs-check
# equivalente:
./strumenti/valida-docs.sh
```

## Cosa verifica lo script

- Presenza file obbligatori (README, LICENSE, PNT-0000/0001, AGENTS.md, CI, …)
- Encoding UTF-8 senza BOM su Markdown/YAML rilevanti
- Link Markdown relativi interni risolvibili
- `talenorma`: frontmatter PNT ↔ INDICE, stati/tipi, `richiede`/`sostituisce`
  (PNT-0015 §5.5); anche `make talenorma`

## Workflow

1. Apporta le modifiche documentali.
2. Esegui `make docs-check`.
3. Se FAIL: correggi path mancanti, link spezzati, BOM, o indice PNT.
4. Solo dopo OK: considera la parte docs pronta per commit/PR.

## Note

- Non aggiunge test finti del compilatore.
- Per l’infrastruttura agentic completa usa anche `make agent-check`
  (skill orfane, mappa ingresso, playbook obbligatori).
- Routing: `docs/agentic/mappa-ingresso.md`.

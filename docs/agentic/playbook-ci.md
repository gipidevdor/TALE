# Playbook — CI

## Obiettivo

Usare e mantenere la CI in modo **onesto** rispetto allo stato del repo.

## Locale

```bash
make docs-check      # valida-docs.sh
make agent-check     # completezza agentic
```

## GitHub Actions

Workflow: `.github/workflows/ci.yml` (nome: `CI`).

| Job | Ruolo |
| --- | --- |
| `docs` | Validazione docs su Ubuntu + actionlint |
| `macos-align` | Stessi controlli docs su macOS (allineamento di piattaforma) |
| `agent-check` | Verifica infrastruttura agentic |
| `changes` / `toolchain` | Path-filter; placeholder finché non c’è codice reale |

## Regole

- Non aggiungere job «build toolchain» verdi senza sorgenti e test reali.
- Marker `.github/TOOLCHAIN_READY` solo quando la build è davvero cablata.
- Badge README devono riflettere job esistenti (nessun badge decorativo falso).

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
| `docs` | Validazione docs su Ubuntu + actionlint + Onda F host + abbassa host |
| `macos-align` | Stessi controlli docs su macOS; su arm64 anche smoke VM C3/E/F |
| `changes` / `prodotto` | Path-filter; gate `src/` senza ospite C |

Su **macOS arm64**: `seed-run-taleas`/`taleld`, `verifica-seed-lower-prodotto`,
`verifica-onda-f-vm` (talec + fixture + e2e).

## Regole

- Non aggiungere job «build toolchain» verdi senza sorgenti e test reali.
- Marker `.github/TOOLCHAIN_READY` solo quando la build è davvero cablata.
- Badge README devono riflettere job esistenti (nessun badge decorativo falso).

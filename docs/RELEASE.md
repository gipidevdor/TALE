# Release — TALE

## Politica attuale

Il progetto è in **fase fondativa** (normativa PNT + infrastruttura repo).
Non esistono ancora artefatti di compilatore rilasciabili.

Le release GitHub possono essere:

- **docs-only / fondazione** (es. `v0.0.0`) — marcatura dello stato normativo
  e dell’infrastruttura;
- future release di toolchain quando esisteranno binari/test onesti.

## Come creare una release

1. Aggiornare [CHANGELOG.md](../CHANGELOG.md) (spostare voci da Unreleased).
2. Aggiornare `version` / `date-released` in [CITATION.cff](../CITATION.cff) se utile.
3. Creare un tag annotato e pusharlo:

   ```bash
   git tag -a v0.0.0 -m "Fondazione documentale TALE (PNT-0000/0001)"
   git push origin v0.0.0
   ```

4. Il workflow [`.github/workflows/release.yml`](../.github/workflows/release.yml)
   crea la GitHub Release dal tag `v*` (note da CHANGELOG o body del tag).

In alternativa: `gh release create v0.0.0 --title "…" --notes-file …`.

## Note di fondazione (template)

```markdown
## Fondazione v0.0.0

- PNT-0000 — Processo normativo (Accettata)
- PNT-0001 — Documento fondativo (Accettata / Fondativa)
- Licenza BSD-3-Clause
- CI docs + workflow security (CodeQL, Scorecard, Dependency Review)

Nessun binario compilatore in questo tag.
```

## SBOM e attestazioni (futuro)

Quando la toolchain produrrà artefatti:

- generare SBOM (es. SPDX / CycloneDX) nel job di release;
- abilitare artifact attestations / provenance GitHub Actions;
- firmare checksum dei binari.

Finché non c’è codice sotto `src/`, non si pubblicano SBOM fittizi.

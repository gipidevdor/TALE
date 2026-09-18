# Release — TALE

## Politica attuale

Il progetto è in sviluppo attivo e non ha ancora pubblicato alcun rilascio
versionato. Il deposito contiene la normativa (PNT), la catena di avvio, la
macchina Seed e un primo `talec` su profili ristretti; non contiene binari
installabili né una catena di strumenti distribuibile. Il compilatore si
esegue dal deposito su macOS Apple Silicon, come descritto nel
[`README.md`](../README.md).

Una release GitHub può quindi essere:

- **di stato normativo e documentale** (per esempio `v0.0.0`): fissa un punto
  dell’indice PNT, della documentazione e delle prove, senza artefatti
  compilati;
- **di catena di strumenti**, in futuro: soltanto quando esisteranno binari,
  prove e condizioni di riproducibilità che possano essere dichiarati onestamente.

Il versionamento segue il [Versionamento Semantico](https://semver.org/lang/it/)
dal primo artefatto versionato della catena degli strumenti.

## Come creare una release

1. Aggiornare [`CHANGELOG.md`](../CHANGELOG.md): spostare le voci di
   `[Unreleased]` sotto la nuova versione e la data.
2. Aggiornare `version` e `date-released` in [`CITATION.cff`](../CITATION.cff).
3. Eseguire `make docs-check` e `make agent-check`; su macOS Apple Silicon
   anche `make verifica-onda-f-vm`.
4. Creare un tag annotato e pubblicarlo:

   ```bash
   git tag -a v0.0.0 -m "Punto di riferimento normativo e documentale TALE"
   git push origin v0.0.0
   ```

5. Il flusso di lavoro [`.github/workflows/release.yml`](../.github/workflows/release.yml)
   crea la GitHub Release dal tag `v*`, con rinvio al `CHANGELOG.md`.

In alternativa: `gh release create v0.0.0 --title "…" --notes-file …`.

## Note di release (modello)

```markdown
## TALE vX.Y.Z

- Normativa: stato dell’indice PNT a questa data (Accettate, Bozze).
- Attuazione: profili e catene verificati, con rinvio a `docs/progetto/STATO.md`.
- Evidenze: comandi eseguiti e loro esito.
- Limiti noti: che cosa non è ancora attuato.
- Licenza BSD-3-Clause.
```

Le note non devono presentare una Bozza come canone né un oracolo ospite come
strumento ufficiale.

## SBOM e attestazioni (futuro)

Quando la catena di strumenti produrrà artefatti distribuibili:

- generare SBOM (per esempio SPDX o CycloneDX) nel job di release;
- abilitare le attestazioni degli artefatti e la provenienza di GitHub Actions;
- firmare i checksum dei binari.

Finché non esistono artefatti distribuibili non si pubblicano SBOM fittizi.

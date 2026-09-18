## Sintesi

<!-- Che cosa cambia e perché, in una–tre righe. Indicare se l’affermazione riguarda visione, norma, attuazione o evidenza. -->

-

## Tipo di modifica

- [ ] Documentazione
- [ ] Normativa (PNT)
- [ ] Compilatore o strumenti ufficiali (`src/`)
- [ ] Oracoli, generatori o controlli (`strumenti/`)
- [ ] Prove o vettori
- [ ] Automazione del deposito (`.github/`, `Makefile`)
- [ ] Altro:

## PNT e questioni collegate

<!-- Per esempio PNT-0001, #123; oppure «n/a». Una Bozza non è canone. -->

-

## Evidenze

<!-- Comandi eseguiti e loro esito. Se una prova necessaria non è eseguibile nell’ambiente, dichiararlo: non si presenta come eseguito ciò che è dedotto. -->

```text

```

## Lista di controllo

- [ ] `make docs-check` passa, se la modifica tocca documentazione, PNT o file di configurazione
- [ ] `make agent-check` passa, se la modifica tocca `docs/agentic/`, `AGENTS.md` o `.cursor/`
- [ ] `make verifica-onda-f-host` passa, se la modifica tocca `talec` o gli strumenti collegati
- [ ] `docs/normativa/INDICE.md` aggiornato, se cambia il numero o lo stato di una PNT
- [ ] `CHANGELOG.md` aggiornato, se la modifica è rilevante per chi legge la cronologia
- [ ] Nessun segreto, `.env` o artefatto di `build/` aggiunto
- [ ] Contributo compatibile con la licenza BSD-3-Clause; nessuna nuova dipendenza senza accordo
- [ ] Nessun sorgente C, Zig o Rust in `src/` o `prove/` (PNT-0005)

## Note per chi revisiona

<!-- Contesto, rischi, alternative scartate. -->

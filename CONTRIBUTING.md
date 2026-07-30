# Contribuire a TALE

Repository **privato** e **proprietario**. I contributi sono riservati ai
membri autorizzati del progetto.

## Principi

1. **Normativa prima del codice** — le decisioni rilevanti su linguaggio,
   toolchain, profili e governance passano dalle **PNT**
   (*Proposte Normative TALE*). Vedi [`docs/normativa/`](docs/normativa/README.md)
   e il processo in [PNT-0000](docs/normativa/proposte/PNT-0000-processo.md).
2. **Italiano dove ha senso** — messaggi utente, documentazione e proposte
   normative in italiano; identificatori di piattaforma GitHub (workflow,
   template path) restano in inglese dove richiesto.
3. **Niente segreti** — nessun commit di `.env`, chiavi o credenziali.
4. **CI verde** — le PR devono passare i job di documentazione/validazione
   definiti in `.github/workflows/ci.yml`.

## Flusso di lavoro

1. Creare un branch da `main` (`feat/…`, `fix/…`, `docs/…`, `pnt/…`).
2. Per cambi normativi: copiare `docs/normativa/template.md`, aggiornare
   `INDICE.md`, rispettare gli stati ammessi (Bozza → …).
3. Aprire una Pull Request usando il template; collegare issue/PNT se esistono.
4. Richiedere review ai CODEOWNERS; merge solo su `main` dopo approvazione.

## Tipi di contributo

| Tipo | Dove | Note |
| --- | --- | --- |
| Proposta normativa (PNT) | `docs/normativa/proposte/` | Usare issue template «Proposta normativa» |
| Documentazione | `docs/`, root `*.md` | Non duplicare PNT-0001 |
| Tooling / CI | `.github/`, `strumenti/` | Mantenere CI onesta (niente test finti) |
| Compilatore (futuro) | `src/` (quando esisterà) | Attivare path-filter CI codice |

## Stile commit

Preferire [Conventional Commits](https://www.conventionalcommits.org/) con
messaggio chiaro, in italiano o inglese coerente col branch:

```text
docs: collega README alla normativa PNT
ci: aggiungi controllo UTF-8 e struttura docs
feat(pnt): bozza PNT-0002 su …
```

## Sicurezza

Vedi [SECURITY.md](SECURITY.md). Non discutere vulnerabilità sfruttabili in
issue/PR pubbliche del mirror (se esistessero): usare canali privati.

## Licenza

Contribuendo, accetti che il materiale rientri sotto la licenza proprietaria
del progetto ([LICENSE](LICENSE)). Non è prevista riassegnazione open source
senza accordo scritto.

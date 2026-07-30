# Playbook — review

## Obiettivo

Revisionare un diff o una PR con i criteri TALE: correttezza, normativa, onestà della CI.

## Checklist

- [ ] Il cambiamento rispetta PNT accettate e non inventa canone
- [ ] Docs/PNT: indice aggiornato; niente duplicazione di PNT-0001
- [ ] Scope [`AGENTS.md`](../../AGENTS.md) §8: modifiche circoscritte; niente rifattorizzazioni estranee
- [ ] Leave-better solo sui file/moduli già toccati ([`mandato-sviluppo.md`](mandato-sviluppo.md) §6)
- [ ] Freeze rispettato o sync documentato ([`coordinamento-onde.md`](coordinamento-onde.md))
- [ ] Miglioramenti fuori perimetro: solo proposti (resoconto / issue), non implementati di nascosto
- [ ] Spirito critico: difetti rilevati segnalati o risolti in-scope (resoconto §17)
- [ ] Nessun secret, nessun binario, nessun `--no-verify`
- [ ] CI: nessun test finto del compilatore
- [ ] Italiano nei testi utente-facing
- [ ] LICENSE/badge: non regressioni accidentali rispetto al lavoro parallelo
- [ ] `make docs-check` / `make agent-check` se toccati i path relativi

## Severità suggerita

| Livello | Significato |
| --- | --- |
| Bloccante | Viola fondamenti, secret, CI bugiarda, distruzione docs |
| Maggiore | Lacuna normativa, link spezzati, DoD incompleto |
| Minore | Stile, chiarezza, dettaglio non bloccante |

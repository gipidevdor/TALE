# Playbook — review

## Obiettivo

Revisionare un diff/PR con criteri TALE (correttezza, normativa, onestà CI).

## Checklist

- [ ] Il cambiamento rispetta PNT accettate e non inventa canone
- [ ] Docs/PNT: indice aggiornato; niente duplicazione di PNT-0001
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
| Minore | Stile, chiarezza, nicety |

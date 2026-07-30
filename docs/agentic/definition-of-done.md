# Definition of Done — agentica

Una sessione/agent task è «fatta» solo se:

## Contenuto

- [ ] Obiettivo dell’utente soddisfatto o blocco esplicito documentato
- [ ] Affermazioni sostenute da evidenze nel repo (path / PNT / CI)
- [ ] Distinzione chiaro tra approvato, aperto, proposta
- [ ] Nessuna API/formato/stato inventato

## Normativa e lingua

- [ ] Decisioni nuove → PNT (o issue PNT) se di ambito normativo
- [ ] Nessuna duplicazione di PNT-0001
- [ ] Testi utente-facing in italiano tecnico coerente

## Qualità repo

- [ ] `make docs-check` OK se toccati docs/meta
- [ ] `make agent-check` OK se toccata infrastruttura agentic
- [ ] Nessun secret / `.env` reale / chiave privata
- [ ] Nessun codice compilatore fittizio; CI non bugiarda
- [ ] Coordinamento con lavori paralleli (LICENSE, badge, PNT altrui)

## Git

- [ ] Commit solo se richiesto; messaggi chiari
- [ ] Nessun force-push su `main`
- [ ] PR con template compilato se si apre una PR

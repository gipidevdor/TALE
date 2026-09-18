# Definition of Done — agentica

Una sessione o un task agent è «fatto» solo se:

## Contenuto

- [ ] Obiettivo dell’utente soddisfatto o blocco esplicito documentato
- [ ] Affermazioni sostenute da evidenze nel repo (path / PNT / CI)
- [ ] Distinzione chiara tra **approvato**, **aperto**, **proposta**
- [ ] Nessuna API/formato/stato inventato
- [ ] Difetti rilevati segnalati o risolti in-scope
      ([`mandato-sviluppo.md`](mandato-sviluppo.md) §6/§9)
- [ ] Routing: playbook/skill coerenti con [`mappa-ingresso.md`](mappa-ingresso.md)
      (non «tutto il fondativo» per abitudine)

## Normativa e lingua

- [ ] Decisioni nuove → PNT (o issue PNT) se di ambito normativo
- [ ] Nessuna duplicazione di PNT-0001
- [ ] Stati PNT allineati a [`INDICE.md`](../normativa/INDICE.md) (Bozza ≠ Accettata)
- [ ] Testi utente-facing in italiano tecnico coerente (lessico chiuso)
- [ ] Terminologia: **piattaforma**, non «bersaglio»
- [ ] Repertorio consultato; nomi storici e forme preferite distinti
- [ ] `make verifica-terminologia` OK per i documenti controllati

## Qualità repo

- [ ] `make docs-check` OK se toccati docs/meta
- [ ] `make agent-check` OK se toccata infrastruttura agentic
- [ ] Nessun secret / `.env` reale / chiave privata
- [ ] Nessun codice compilatore fittizio; CI non bugiarda
- [ ] Freeze rispettato o sync documentato
      ([coordinamento-onde.md](coordinamento-onde.md))
- [ ] Nuova capacità motivata rispetto al Profilo di autocompilazione TALE
- [ ] Prove positive, negative ed evidenze collegate nella matrice di conformità

## Git

- [ ] Commit solo se richiesto; messaggi chiari
- [ ] Nessun force-push su `main`
- [ ] PR con template compilato se si apre una PR

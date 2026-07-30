# Playbook — onboarding agent

## Obiettivo

Mettere un agent in condizione di lavorare senza reinventare il contesto TALE.

## Passi

1. Leggere [`AGENTS.md`](../../AGENTS.md) (e opzionale `CLAUDE.md`, che punta lì).
2. Leggere PNT-0000 e PNT-0001 (canone; non duplicare).
3. Eseguire:
   ```bash
   make agent-check
   make docs-check
   ```
4. Aprire [`docs/agentic/README.md`](README.md) e scegliere il playbook del compito.
5. Verificare `git status`: non mischiare lavoro di altri agent senza coordinamento
   (LICENSE, badge README, PNT in bozza altrui).

## Esito atteso

- Contesto normativo caricato
- Ambiente agentic verificato
- Ambito del compito chiaro (docs / PNT / CI / futuro `src/`)

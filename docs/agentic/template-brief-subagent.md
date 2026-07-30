# Template brief — subagent / Task

Copia e compila prima di lanciare un subagent. L’obiettivo è un contesto
completo, senza dipendere dalla cronologia della chat padre.
Routing di ingresso: [`mappa-ingresso.md`](mappa-ingresso.md).

## Brief

```text
Obiettivo (1 frase):
…
Criterio di successo verificabile:
…
Ambito file (includi / escludi):
…
Vincoli normativi (PNT da rispettare + stato da INDICE):
…
Path in freeze toccati? (sì/no; se sì → owner/sync):
…
Skill / playbook da applicare (da mappa-ingresso):
…
Cosa NON fare:
…
Output atteso (formato, path, commit sì/no):
…
Evidenze da allegare (comandi, log, diff):
…
DoD: spuntare docs/agentic/definition-of-done.md alla fine (sì/no):
…
```

## Regole

1. Non inventare API, path o stati PNT: citare file esistenti e `INDICE.md`.
2. Distinguere **approvato / aperto / proposta** (Bozza ≠ Accettata).
3. Se serve una decisione nuova → bozza PNT, non codice vincolante.
4. Non creare toolchain ospite parallela vietata da PNT-0005; Marker
   `.github/TOOLCHAIN_READY` solo con prodotto reale.
5. Se l’ambito include path in freeze → leggere
   [coordinamento-onde.md](coordinamento-onde.md) prima di scrivere.
6. Commit/push solo se il brief lo autorizza esplicitamente.

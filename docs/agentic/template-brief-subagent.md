# Template brief — subagent / Task

Copia e compila prima di lanciare un subagent. Obiettivo: contesto completo
senza dipendere dalla cronologia della chat padre.

## Brief

```text
Obiettivo (1 frase):
…
Criterio di successo verificabile:
…
Ambito file (includi / escludi):
…
Vincoli normativi (PNT da rispettare):
…
Cosa NON fare:
…
Output atteso (formato, path, commit sì/no):
…
Evidenze da allegare (comandi, log, diff):
…
```

## Regole

1. Non inventare API, path o stati PNT: citare file esistenti.
2. Distinguere **approvato / aperto / proposta**.
3. Se serve una decisione nuova → bozza PNT, non codice vincolante.
4. Non creare `src/` senza `.github/TOOLCHAIN_READY` e PNT di costruzione.

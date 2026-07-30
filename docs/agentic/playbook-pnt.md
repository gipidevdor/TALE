# Playbook — PNT

## Obiettivo

Aprire o aggiornare una Proposta Normativa TALE in modo conforme al processo.

## Passi

1. Applicare la skill [`.cursor/skills/pnt/SKILL.md`](../../.cursor/skills/pnt/SKILL.md).
2. Verificare il prossimo numero in [`../normativa/INDICE.md`](../normativa/INDICE.md).
3. Copiare [`../normativa/template.md`](../normativa/template.md).
4. Compilare frontmatter + sezioni; aggiornare l’indice.
5. `make docs-check`.
6. Aprire PR con tipo «Normativa (PNT)» e issue collegata se esiste.

## Regole d’oro

- PNT-0001 non si duplica.
- §50 non si chiude di nascosto.
- Stato iniziale tipico: **Bozza**.

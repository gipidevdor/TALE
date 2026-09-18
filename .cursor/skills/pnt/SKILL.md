---
name: pnt
description: >-
  Apre o aggiorna una Proposta Normativa TALE (PNT): template, stati, INDICE,
  vincoli su PNT-0001. Usare quando si crea/modifica una PNT, si discute una
  decisione di linguaggio/toolchain, o l'utente chiede una proposta normativa.
---

# Skill PNT — Proposte Normative TALE

## Quando usarla

- Nuova decisione su linguaggio, catena, formato, processo.
- Aggiornamento stato di una PNT esistente.
- Issue «Proposta normativa» o label correlata.

## Procedura nuova PNT

1. Leggi `docs/normativa/proposte/PNT-0000-processo.md` (stati e regole).
2. Controlla `docs/normativa/INDICE.md` **e** i file in `proposte/` per il
   prossimo numero libero (evitare collisioni con bozze parallele).
3. Copia `docs/normativa/template.md` → `docs/normativa/proposte/PNT-NNNN-titolo-breve.md`.
4. Compila frontmatter YAML **e** sezione metadati (allineati).
5. Completa tutte le sezioni; se non applicabili: «Non applicabile» + motivazione.
6. Aggiorna `docs/normativa/INDICE.md`.
7. Esegui `make docs-check` (include `talenorma`).
8. Non copiare il corpo di PNT-0001; citane sezioni per riferimento.

## Aggiornamento PNT esistente

1. Modifica solo il file della PNT e l’indice se cambia stato/titolo.
2. Aggiorna `aggiornata` nel frontmatter.
3. Non elevare a «Accettata» senza processo esplicito del progetto
   (PNT-0000 §9; maintainer). PNT-0015: grado/attuativo opzionali ≠ `stato`.
4. `make docs-check`.

## Concorrenza / §50.15

- Playbook: `docs/agentic/playbook-concorrenza.md`.
- Individua la PNT da INDICE / glob `*concorrenza*`; se assente, §50.15 resta aperta.
- Path in freeze: sync prima di riscrivere (`docs/agentic/coordinamento-onde.md`).

## Anti-pattern

- Chiudere il §50 di PNT-0001 «di fatto» senza PNT.
- Trattare una Bozza come canone.
- Inventare stati non previsti da PNT-0000.
- Duplicare il documento fondativo fuori da PNT-0001.
- Riusare un numero PNT già assegnato (controllare file + INDICE).

## Riferimenti

- Processo: `docs/normativa/proposte/PNT-0000-processo.md`
- Fondativo: `docs/normativa/proposte/PNT-0001-documento-fondativo.md`
- Playbook: `docs/agentic/playbook-pnt.md`
- Routing: `docs/agentic/mappa-ingresso.md` · skill `orizzonte`

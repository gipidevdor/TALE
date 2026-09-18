# Playbook — concorrenza (§50.15)

## Obiettivo

Orientare un agent sul modello di **concorrenza strutturata**, senza elevare
una Bozza a canone e senza inventare numeri di PNT.

## Come individuare la PNT

1. Apri [`INDICE.md`](../normativa/INDICE.md) e cerca «concorrenza».
2. Elenca i file `docs/normativa/proposte/PNT-*-concorrenza*.md` se presenti.
3. Se **nessuna** PNT dedicata: la questione PNT-0001 §50.15 resta **aperta**;
   per chiuderla serve una PNT (skill `pnt` + [playbook-pnt.md](playbook-pnt.md)),
   non codice o dialetti.

## Vincoli già canone (citare, non riassumere inventando)

- PNT-0001 §38 (concorrenza non automatica; sottoinsieme sicuro senza corse)
- PNT-0001 §20 (programmi senza concorrenza restano possibili)
- PNT-0006: Seed v1 **senza** concorrenza

## Cosa fare

1. Leggere il file PNT trovatoato **nel repo**, non da memoria di chat.
2. Distinguere canone (§38/§20) vs proposta (Bozza in INDICE).
3. Se il path è in freeze → [coordinamento-onde.md](coordinamento-onde.md) prima di scrivere.
4. `make docs-check` dopo tocchi a normativa/docs.

## Cosa non fare

- Trattare una Bozza come Accettata o «§50.15 già chiusa».
- Introdurre fili grezzi, mutex, memoria condivisa mutabile o scheduling
  non deterministico come norma TALE.
- Anticipare concorrenza in Seed o nel traguardo Mach-O 42.
- Duplicare PNT-0001 (o il body della PNT di concorrenza) nelle guide agentic.

## Riferimenti

- Processo: [PNT-0000](../normativa/proposte/PNT-0000-processo.md)
- Mappa routing: [mappa-ingresso.md](mappa-ingresso.md)

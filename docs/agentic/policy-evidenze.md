# Policy evidenze

Ogni affermazione operativa (CI verde, binario che restituisce 42, PNT
Accettata, link valido) deve poggiare su un’**evidenza riproducibile**.

## Cosa conta come evidenza

| Affermazione | Evidenza minima |
| --- | --- |
| Docs OK | `./strumenti/valida-docs.sh` / `make docs-check` (include `talenorma`) exit 0 |
| Ambiente agentic OK | `./strumenti/agent-check.sh` exit 0 |
| Eseguibile 42 | `echo $?` → 42 dopo run su Apple Silicon + (se serve) `codesign` |
| Encoding AArch64 | payload byte-identico a PNT-0003 §5.5 |
| Stato PNT | riga in `docs/normativa/INDICE.md` + frontmatter del file |

## Vietato

- Dichiarare «test del compilatore» senza codice e job reali.
- Citare workflow/badge per file assenti.
- Trattare bozze PNT come Accettate.
- Inventare output di comandi non eseguiti.

## Determinismo

A parità di input e versione strumenti, artefatti pre-firma devono essere
confrontabili byte-a-byte (PNT-0001 §40, PNT-0004 §5.9).

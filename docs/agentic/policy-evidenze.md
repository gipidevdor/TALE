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
| Terminologia controllata | `make verifica-terminologia` exit 0, comprese prove positive, negative ed eccezioni |
| Capacità attuata | riga nella matrice di conformità, prova positiva e negativa, artefatto o uscita osservabile |
| Autocompilazione riproducibile | due generazioni indipendenti con ingressi dichiarati e confronto byte per byte degli artefatti pre-firma |

## Vietato

- Dichiarare «test del compilatore» senza codice e job reali.
- Citare workflow/badge per file assenti.
- Trattare bozze PNT come Accettate.
- Usare il codice o una prova come fonte normativa implicita.
- Inventare output di comandi non eseguiti.

## Determinismo

A parità di input e versione strumenti, artefatti pre-firma devono essere
confrontabili byte-a-byte (PNT-0001 §40, PNT-0004 §5.9).

Una dichiarazione di autocompilazione deve inoltre identificare compilatore,
sorgenti, profilo, rappresentazioni intermedie, ambiente ospite residuo e base
fidata. L'esecuzione di un solo binario non dimostra l'indipendenza della catena.

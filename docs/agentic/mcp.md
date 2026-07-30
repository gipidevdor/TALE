# MCP — uso nel progetto TALE

## Principio

Usare MCP solo quando serve evidenza esterna o automazione IDE/browser.
La fonte normativa resta nel repository (`docs/normativa/`).

## Server tipici in Cursor

| Server | Quando |
| --- | --- |
| `cursor-app-control` | Spostare root progetto, dialoghi Cursor |
| `cursor-ide-browser` | Solo se l’utente chiede verifica UI web; non per normativa |

## Non usare MCP per

- Sostituire la lettura di PNT-0001 / INDICE.
- «Scoprire» stati di accettazione senza leggere i file.
- Bypassare `valida-docs.sh` / `agent-check.sh`.

## Autenticazione

Se un server è in `needsAuth`, autenticare una volta (`mcp_auth`) e riprovare.
Non ripetere in loop se fallisce.

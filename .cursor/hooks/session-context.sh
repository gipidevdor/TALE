#!/usr/bin/env bash
# session-context.sh — ricorda all'agent il contesto TALE all'avvio sessione
set -euo pipefail

# Consuma stdin (payload JSON Cursor); non fallire se vuoto
cat >/dev/null || true

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
msg="TALE: metodo=AGENTS.md; prodotto=docs/agentic/progetto-tale.md; canone PNT-0001; processo PNT-0000; playbook docs/agentic/. Prima di codice fittizio o chiusura §50: apri una PNT. Comandi: make agent-check && make docs-check."

if [[ -f "$ROOT/AGENTS.md" ]]; then
  python3 -c 'import json,sys; print(json.dumps({"additional_context": sys.argv[1]}, ensure_ascii=False))' "$msg"
else
  echo '{"additional_context": "AGENTS.md mancante — verificare il clone del repository TALE."}'
fi
exit 0

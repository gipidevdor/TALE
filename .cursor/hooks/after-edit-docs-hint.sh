#!/usr/bin/env bash
# after-edit-docs-hint.sh — dopo edit a docs/normativa, ricorda validazione e INDICE
set -euo pipefail

input="$(cat || true)"

path="$(
  python3 -c '
import json,sys
try:
    d=json.loads(sys.stdin.read() or "{}")
except Exception:
    d={}
# Cursor può passare file_path / path / paths
p = d.get("file_path") or d.get("path") or ""
if not p and isinstance(d.get("paths"), list) and d["paths"]:
    p = d["paths"][0]
print(p)
' <<<"$input"
)"

ctx=""
case "$path" in
  *docs/normativa*|*NORMATIVA.md*|*docs/agentic*|*AGENTS.md*|*CLAUDE.md*)
    ctx="File documentale modificato ($path). Esegui make docs-check; se è una PNT, aggiorna docs/normativa/INDICE.md e non duplicare PNT-0001."
    ;;
esac

if [[ -n "$ctx" ]]; then
  python3 -c 'import json,sys; print(json.dumps({"additional_context": sys.argv[1]}, ensure_ascii=False))' "$ctx"
else
  echo '{}'
fi
exit 0

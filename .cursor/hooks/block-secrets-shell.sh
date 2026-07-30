#!/usr/bin/env bash
# block-secrets-shell.sh — blocca comandi che rischiano di esporre/committare secret
set -euo pipefail

input="$(cat || true)"

permission="allow"
user_message=""
agent_message=""

# Parsing senza dipendere da jq obbligatorio in CI locale
cmd="$(
  python3 -c '
import json,sys
try:
    d=json.loads(sys.stdin.read() or "{}")
except Exception:
    d={}
print(d.get("command") or "")
' <<<"$input"
)"

deny() {
  permission="deny"
  user_message="$1"
  agent_message="$2"
}

# Pattern ad alto rischio (deterministici, fail-open su errori di parse)
if [[ -n "$cmd" ]]; then
  if echo "$cmd" | grep -Eiq '(^|[;&|[:space:]])(curl|wget).*(api[_-]?key|token|password|secret|authorization)'; then
    deny "Comando HTTP con possibile secret in chiaro." "Rimuovere secret dalla riga di comando; usare variabili d'ambiente non stampate."
  fi
  if echo "$cmd" | grep -Eiq 'git\s+add\s+.*(\.env$|\.env\.|/secrets/|credentials\.json|\.pem\b|\.key\b)'; then
    deny "Tentativo di git add su file sensibile." "Non stageare .env, chiavi o credentials. Usa .env.example."
  fi
  if echo "$cmd" | grep -Eiq 'git\s+(commit|push).*--no-verify'; then
    deny "Bypass hook git non ammesso senza istruzione esplicita." "Non usare --no-verify."
  fi
  if echo "$cmd" | grep -Eiq 'git\s+push\s+.*(--force|-f)([[:space:]]|$)' && echo "$cmd" | grep -Eiq '(main|master)'; then
    deny "Force-push su main/master bloccato dalla policy TALE." "Non fare force-push sul branch principale."
  fi
fi

python3 -c '
import json,sys
print(json.dumps({
  "permission": sys.argv[1],
  "user_message": sys.argv[2],
  "agent_message": sys.argv[3],
}, ensure_ascii=False))
' "$permission" "$user_message" "$agent_message"
exit 0

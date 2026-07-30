#!/usr/bin/env bash
# agent-check.sh — verifica minima dell’ambiente agentic del repository
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

ERR=0
ok() { printf 'OK  %s\n' "$*"; }
fail() { printf 'FAIL %s\n' "$*" >&2; ERR=1; }

echo "== TALE: agent-check =="

REQUIRED=(
  "AGENTS.md"
  "CLAUDE.md"
  "Makefile"
  "LICENSE"
  "strumenti/valida-docs.sh"
  "strumenti/agent-check.sh"
  "docs/agentic/README.md"
  "docs/agentic/definition-of-done.md"
  "docs/agentic/onboarding-agent.md"
  "docs/agentic/playbook-pnt.md"
  "docs/agentic/playbook-ci.md"
  "docs/agentic/playbook-review.md"
  "docs/agentic/playbook-investigazione.md"
  ".cursor/rules/tale-fondamenti.mdc"
  ".cursor/rules/italiano-tecnico.mdc"
  ".cursor/rules/sicurezza-catena.mdc"
  ".cursor/rules/docs-normativa-pnt.mdc"
  ".cursor/skills/pnt/SKILL.md"
  ".cursor/skills/tale-docs/SKILL.md"
  ".cursor/hooks.json"
  ".devcontainer/devcontainer.json"
  ".vscode/extensions.json"
  ".github/workflows/ci.yml"
  "docs/normativa/proposte/PNT-0000-processo.md"
  "docs/normativa/proposte/PNT-0001-documento-fondativo.md"
)

for p in "${REQUIRED[@]}"; do
  if [[ -e "$p" ]]; then
    ok "presente: $p"
  else
    fail "manca: $p"
  fi
done

# LICENSE deve essere BSD-3-Clause riconoscibile
if grep -qi 'BSD 3-Clause' LICENSE && grep -qi 'Redistribution and use' LICENSE; then
  ok "LICENSE: testo BSD 3-Clause"
else
  fail "LICENSE: non sembra BSD 3-Clause completo"
fi

if grep -qi 'all rights reserved' LICENSE; then
  fail "LICENSE: contiene 'All rights reserved'"
fi

# Nessun "All rights reserved" residuo nelle guide agentic
hits="$(grep -RniE 'all rights reserved'   AGENTS.md CONTRIBUTING.md SECURITY.md CODE_OF_CONDUCT.md   docs/agentic .cursor/rules 2>/dev/null || true)"
if [[ -n "$hits" ]]; then
  printf '%s\n' "$hits" >&2
  fail "riferimenti 'All rights reserved' residui in guide agentic"
else
  ok "nessun 'All rights reserved' nelle guide agentic"
fi

# Script eseguibili
for s in strumenti/valida-docs.sh strumenti/agent-check.sh; do
  if [[ -x "$s" ]] || chmod +x "$s"; then
    ok "eseguibile: $s"
  else
    fail "non eseguibile: $s"
  fi
done

# Makefile targets
if grep -qE '^docs-check:' Makefile && grep -qE '^agent-check:' Makefile; then
  ok "Makefile: target docs-check e agent-check"
else
  fail "Makefile: mancano target docs-check e/o agent-check"
fi

# CI deve invocare entrambi gli script
if grep -q 'valida-docs.sh' .github/workflows/ci.yml \
  && grep -q 'agent-check.sh' .github/workflows/ci.yml; then
  ok "CI: valida-docs e agent-check presenti"
else
  fail "CI: manca step valida-docs e/o agent-check"
fi

# PNT-0001: numerazione §1..§N (non obbligatoriamente heading ##)
SEZ="$(grep -cE '^[0-9]+\. ' docs/normativa/proposte/PNT-0001-documento-fondativo.md || true)"
BYTES="$(wc -c < docs/normativa/proposte/PNT-0001-documento-fondativo.md | tr -d ' ')"
if [[ "$SEZ" -ge 45 && "$BYTES" -ge 20000 ]]; then
  ok "PNT-0001: $SEZ sezioni numerate, ${BYTES} byte (integro)"
else
  fail "PNT-0001: sospetto troncamento (sezioni=$SEZ byte=$BYTES)"
fi

echo
if [[ "$ERR" -ne 0 ]]; then
  echo "agent-check: FALLITO"
  exit 1
fi
echo "agent-check: OK"
exit 0

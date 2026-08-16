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
  "docs/agentic/progetto-tale.md"
  "docs/agentic/mandato-sviluppo.md"
  "docs/agentic/mappa-ingresso.md"
  "docs/agentic/mappa-ingresso.yaml"
  "docs/agentic/definition-of-done.md"
  "docs/agentic/onboarding-agent.md"
  "docs/agentic/template-brief-subagent.md"
  "docs/agentic/playbook-pnt.md"
  "docs/agentic/playbook-concorrenza.md"
  "docs/agentic/playbook-ci.md"
  "docs/agentic/playbook-review.md"
  "docs/agentic/playbook-investigazione.md"
  "docs/agentic/policy-evidenze.md"
  "docs/agentic/mcp.md"
  "docs/agentic/coordinamento-onde.md"
  "docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md"
  "docs/progetto/PIANO-DELLE-CAPACITA.md"
  "docs/progetto/MATRICE-DI-CONFORMITA.md"
  "docs/progetto/BASE-FIDATA.md"
  "docs/terminologia/README.md"
  "docs/terminologia/REPERTORIO.md"
  "docs/terminologia/regole-controllo.json"
  "strumenti/verifica-terminologia.py"
  ".cursor/rules/autonomia.mdc"
  ".cursor/rules/qualità.mdc"
  ".cursor/rules/sicurezza.mdc"
  ".cursor/rules/tale-fondamenti.mdc"
  ".cursor/rules/italiano-tecnico.mdc"
  ".cursor/rules/sicurezza-catena.mdc"
  ".cursor/rules/docs-normativa-pnt.mdc"
  ".cursor/rules/agent-entrypoint.mdc"
  ".cursor/skills/orizzonte/SKILL.md"
  ".cursor/skills/pnt/SKILL.md"
  ".cursor/skills/tale-docs/SKILL.md"
  ".cursor/skills/primo-traguardo/SKILL.md"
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

if grep -qi 'BSD 3-Clause' LICENSE && grep -qi 'Redistribution and use' LICENSE; then
  ok "LICENSE: testo BSD 3-Clause"
else
  fail "LICENSE: non sembra BSD 3-Clause completo"
fi

if grep -qi 'all rights reserved' LICENSE; then
  fail "LICENSE: contiene 'All rights reserved'"
fi

hits="$(grep -RniE 'all rights reserved' AGENTS.md CONTRIBUTING.md SECURITY.md CODE_OF_CONDUCT.md docs/agentic .cursor/rules 2>/dev/null || true)"
if [[ -n "$hits" ]]; then
  printf '%s\n' "$hits" >&2
  fail "riferimenti 'All rights reserved' residui in guide agentic"
else
  ok "nessun 'All rights reserved' nelle guide agentic"
fi

for s in strumenti/valida-docs.sh strumenti/agent-check.sh; do
  if [[ -x "$s" ]] || chmod +x "$s"; then
    ok "eseguibile: $s"
  else
    fail "non eseguibile: $s"
  fi
done

if grep -qE '^docs-check:' Makefile && grep -qE '^agent-check:' Makefile; then
  ok "Makefile: target docs-check e agent-check"
else
  fail "Makefile: mancano target docs-check e/o agent-check"
fi

if grep -q 'valida-docs.sh' .github/workflows/ci.yml && grep -q 'agent-check.sh' .github/workflows/ci.yml; then
  ok "CI: valida-docs e agent-check presenti"
else
  fail "CI: manca step valida-docs e/o agent-check"
fi

SEZ="$(grep -cE '^[0-9]+\. ' docs/normativa/proposte/PNT-0001-documento-fondativo.md || true)"
BYTES="$(wc -c < docs/normativa/proposte/PNT-0001-documento-fondativo.md | tr -d ' ')"
if [[ "$SEZ" -ge 45 && "$BYTES" -ge 20000 ]]; then
  ok "PNT-0001: $SEZ sezioni numerate, ${BYTES} byte (integro)"
else
  fail "PNT-0001: sospetto troncamento (sezioni=$SEZ byte=$BYTES)"
fi

echo
echo "== Drift infrastruttura agentic =="
python3 - <<'PY'
import re, sys
from pathlib import Path

err = 0

def fail(msg):
    global err
    print(f"FAIL {msg}", file=sys.stderr)
    err = 1

def ok(msg):
    print(f"OK  {msg}")

root = Path(".").resolve()
readme = (root / "docs/agentic/README.md").read_text(encoding="utf-8")
mappa_md = (root / "docs/agentic/mappa-ingresso.md").read_text(encoding="utf-8")
mappa_yaml = (root / "docs/agentic/mappa-ingresso.yaml").read_text(encoding="utf-8")
agents = (root / "AGENTS.md").read_text(encoding="utf-8")
progetto = (root / "docs/agentic/progetto-tale.md").read_text(encoding="utf-8")
strategia = (root / "docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md").read_text(encoding="utf-8")
regola_italiano = (root / ".cursor/rules/italiano-tecnico.mdc").read_text(encoding="utf-8")

skill_ids = {p.name for p in (root / ".cursor/skills").iterdir() if p.is_dir() and (p / "SKILL.md").is_file()}

for sid in sorted(skill_ids):
    text = (root / ".cursor/skills" / sid / "SKILL.md").read_text(encoding="utf-8")
    if not text.lstrip().startswith("---"):
        fail(f"skill senza frontmatter YAML: {sid}")
    else:
        m = re.search(r"(?m)^name:\s*[\"']?([^\s\"']+)", text)
        if not m:
            fail(f"skill senza name in frontmatter: {sid}")
        elif m.group(1) != sid:
            fail(f"skill name={m.group(1)!r} != directory {sid!r}")
        else:
            ok(f"skill frontmatter: {sid}")
    if sid not in readme and f".cursor/skills/{sid}" not in readme:
        fail(f"skill orfana (non in docs/agentic/README.md): {sid}")
    else:
        ok(f"skill in README: {sid}")
    if sid not in mappa_yaml:
        fail(f"skill orfana (non in mappa-ingresso.yaml): {sid}")
    else:
        ok(f"skill in mappa YAML: {sid}")

for sid in sorted(set(re.findall(r"\.cursor/skills/([a-z0-9-]+)/", readme))):
    if sid not in skill_ids:
        fail(f"README cita skill assente: {sid}")

in_block = False
required_playbooks = []
for line in mappa_yaml.splitlines():
    if re.match(r"^playbook_obbligatori:\s*$", line):
        in_block = True
        continue
    if in_block:
        if re.match(r"^[a-zA-Z0-9_]+:", line):
            break
        m = re.match(r"^\s+-\s+(\S+)\s*$", line)
        if m:
            required_playbooks.append(m.group(1))

if not required_playbooks:
    fail("mappa-ingresso.yaml: playbook_obbligatori vuoto o non parsabile")
else:
    for rel in required_playbooks:
        if not (root / rel).is_file():
            fail(f"playbook obbligatorio mancante: {rel}")
        else:
            ok(f"playbook obbligatorio: {rel}")

seen = set()
for raw in re.findall(r"(?:^|\s)((?:AGENTS\.md|docs/[^\s\"'#]+|\.cursor/[^\s\"'#]+))", mappa_yaml):
    rel = raw.strip().rstrip(",").strip("\"'")
    if not rel or rel in seen:
        continue
    seen.add(rel)
    if not (root / rel).exists():
        fail(f"mappa YAML path assente: {rel}")
ok("scansione path mappa YAML completata")

# AGENTS.md = metodo generale (non deve contenere architettura prodotto).
if re.search(r"(?m)^## 1\. Mandato generale", agents) and re.search(r"(?m)^## 18\. Principio conclusivo", agents):
    ok("AGENTS.md: sezioni mandato e principio conclusivo")
else:
    fail("AGENTS.md: mancano sezioni 1 o 18 della politica operativa")

if "PNT-0001" in agents or "taleas" in agents.lower():
    fail("AGENTS.md contiene dettagli di prodotto TALE (spostarli in progetto-tale.md)")
else:
    ok("AGENTS.md indipendente dal prodotto TALE")

if "mappa-ingresso" not in progetto:
    fail("progetto-tale.md non punta a mappa-ingresso")
else:
    ok("progetto-tale.md punta a mappa-ingresso")

if "PNT-0005" not in progetto or "Freeze" not in progetto:
    fail("progetto-tale.md manca vincoli PNT-0005 / Freeze")
else:
    ok("progetto-tale.md contiene vincoli prodotto (PNT-0005, Freeze)")

if "progetto-tale" not in readme:
    fail("README agentic non elenca progetto-tale")
else:
    ok("README elenca progetto-tale")

if "Profilo di autocompilazione TALE" not in strategia:
    fail("strategia priva della definizione del profilo di autocompilazione")
else:
    ok("strategia definisce il profilo di autocompilazione")

if "docs/terminologia/REPERTORIO.md" not in agents or "verifica-terminologia" not in agents:
    fail("AGENTS.md non impone repertorio e controllo terminologico")
else:
    ok("AGENTS.md impone repertorio e controllo terminologico")

if "REPERTORIO.md" not in regola_italiano or "verifica-terminologia" not in regola_italiano:
    fail("italiano-tecnico.mdc non collega repertorio e controllo")
else:
    ok("regola italiano collega repertorio e controllo")

conc = (root / "docs/agentic/playbook-concorrenza.md").read_text(encoding="utf-8")
if "50.15" not in conc:
    fail("playbook-concorrenza.md non cita 50.15")
else:
    ok("playbook-concorrenza.md cita 50.15")

if "playbook-concorrenza" not in readme:
    fail("README agentic non elenca playbook-concorrenza")
else:
    ok("README elenca playbook-concorrenza")

if "Bozza" not in mappa_md and "Bozza" not in conc:
    fail("manca avviso Bozza su concorrenza/mappa")
else:
    ok("avviso Bozza presente")

ep = root / ".cursor/rules/agent-entrypoint.mdc"
ep_text = ep.read_text(encoding="utf-8") if ep.is_file() else ""
if "mappa-ingresso" not in ep_text or "progetto-tale" not in ep_text:
    fail("agent-entrypoint.mdc assente o senza mappa-ingresso/progetto-tale")
else:
    ok("regola agent-entrypoint punta a mappa e prodotto")

for rule in ("autonomia.mdc", "qualità.mdc", "sicurezza.mdc"):
    rp = root / ".cursor" / "rules" / rule
    if not rp.is_file() or "AGENTS.md" not in rp.read_text(encoding="utf-8"):
        fail(f"regola metodo assente o senza rimando ad AGENTS.md: {rule}")
    else:
        ok(f"regola metodo: {rule}")

link_re = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
scan = list((root / "docs/agentic").glob("*.md")) + [root / "AGENTS.md"] + list((root / ".cursor/skills").glob("*/SKILL.md"))
for md in scan:
    text = md.read_text(encoding="utf-8")
    for m in link_re.finditer(text):
        target = m.group(2).strip()
        if not target or target.startswith("#") or re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
            continue
        path_part = target.split("#", 1)[0]
        if not path_part:
            continue
        dest = (md.parent / path_part).resolve()
        try:
            dest.relative_to(root)
        except ValueError:
            continue
        if not dest.exists():
            fail(f"link spezzato: {md.relative_to(root)} -> {target}")
ok("link relativi agentic/skill scansionati")
sys.exit(err)
PY

echo
if [[ "$ERR" -ne 0 ]]; then
  echo "agent-check: FALLITO"
  exit 1
fi
echo "agent-check: OK"
exit 0

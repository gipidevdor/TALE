#!/usr/bin/env bash
# valida-docs.sh — controlli onesti per lo stato attuale (docs + struttura)
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

ERR=0

ok() { printf 'OK  %s\n' "$*"; }
fail() { printf 'FAIL %s\n' "$*" >&2; ERR=1; }

echo "== TALE: validazione documentazione =="

# --- File / directory obbligatori ---
REQUIRED_PATHS=(
  "README.md"
  "LICENSE"
  "NORMATIVA.md"
  "docs/README.md"
  "docs/normativa/README.md"
  "docs/normativa/INDICE.md"
  "docs/normativa/template.md"
  "docs/normativa/proposte/PNT-0000-processo.md"
  "docs/normativa/proposte/PNT-0001-documento-fondativo.md"
  "CONTRIBUTING.md"
  "SECURITY.md"
  "AGENTS.md"
  ".github/workflows/ci.yml"
)

for p in "${REQUIRED_PATHS[@]}"; do
  if [[ -e "$p" ]]; then
    ok "presente: $p"
  else
    fail "manca percorso obbligatorio: $p"
  fi
done

# --- Encoding UTF-8 (senza BOM) sui Markdown e YAML di progetto ---
echo
echo "== Controllo UTF-8 =="
while IFS= read -r -d '' f; do
  # Skip binary-ish via file(1) when available
  if command -v file >/dev/null 2>&1; then
    ft="$(file -b --mime-encoding "$f" 2>/dev/null || true)"
    case "$ft" in
      utf-8|us-ascii|ascii|"")
        ;;
      *)
        fail "encoding non UTF-8/ASCII ($ft): $f"
        continue
        ;;
    esac
  fi
  # BOM UTF-8
  if [[ "$(head -c 3 "$f" | wc -c | tr -d ' ')" -ge 3 ]]; then
    bom="$(head -c 3 "$f" | od -An -tx1 | tr -d ' \n')"
    if [[ "$bom" == "efbbbf" ]]; then
      fail "BOM UTF-8 non ammesso: $f"
    fi
  fi
done < <(find . \
  \( -path './.git' -o -path './.github/workflows' -o -name node_modules \) -prune -o \
  \( -name '*.md' -o -name '*.yml' -o -name '*.yaml' -o -name '.editorconfig' -o -name '.gitignore' -o -name '.gitattributes' \) \
  -type f -print0)

# Re-scan workflows too
while IFS= read -r -d '' f; do
  if command -v file >/dev/null 2>&1; then
    ft="$(file -b --mime-encoding "$f" 2>/dev/null || true)"
    case "$ft" in
      utf-8|us-ascii|ascii|"") ;;
      *) fail "encoding non UTF-8/ASCII ($ft): $f" ;;
    esac
  fi
done < <(find .github -type f \( -name '*.yml' -o -name '*.yaml' -o -name '*.md' \) -print0 2>/dev/null || true)

ok "scansione encoding completata"

# --- Link Markdown relativi interni ---
echo
echo "== Link Markdown relativi =="
python3 - <<'PY'
import re, sys
from pathlib import Path

root = Path(".").resolve()
link_re = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
# skip http(s), mailto, anchors-only, github user links already absolute
err = 0
files = list(root.rglob("*.md"))
# ignore .git
files = [f for f in files if ".git" not in f.parts]

for md in sorted(files):
    text = md.read_text(encoding="utf-8", errors="replace")
    for m in link_re.finditer(text):
        target = m.group(2).strip()
        if not target or target.startswith("#"):
            continue
        if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
            # scheme: http, https, mailto, …
            continue
        path_part = target.split("#", 1)[0]
        if not path_part:
            continue
        dest = (md.parent / path_part).resolve()
        try:
            dest.relative_to(root)
        except ValueError:
            # outside repo — ignore
            continue
        if not dest.exists():
            print(f"FAIL link spezzato: {md.relative_to(root)} -> {target}")
            err = 1

if err:
    sys.exit(1)
print("OK  tutti i link relativi risolti")
PY

# --- INDICE.md menziona PNT-0000 e PNT-0001 ---
echo
echo "== Coerenza indice PNT =="
if grep -q 'PNT-0000' docs/normativa/INDICE.md && grep -q 'PNT-0001' docs/normativa/INDICE.md; then
  ok "INDICE.md riferisce PNT-0000 e PNT-0001"
else
  fail "INDICE.md deve elencare PNT-0000 e PNT-0001"
fi

echo
if [[ "$ERR" -ne 0 ]]; then
  echo "Validazione FALLITA." >&2
  exit 1
fi
echo "Validazione OK."

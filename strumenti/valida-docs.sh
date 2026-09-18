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
  "docs/progetto/README.md"
  "docs/progetto/ARCHITETTURA.md"
  "docs/progetto/STATO.md"
  "docs/progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md"
  "docs/progetto/PIANO-DELLE-CAPACITA.md"
  "docs/progetto/MATRICE-DI-CONFORMITA.md"
  "docs/progetto/BASE-FIDATA.md"
  "docs/terminologia/README.md"
  "docs/terminologia/REPERTORIO.md"
  "docs/terminologia/regole-controllo.json"
  "docs/linguaggio/README.md"
  "docs/linguaggio/profilo-aritmetico.md"
  "docs/linguaggio/profilo-nucleo-controllo.md"
  "docs/normativa/README.md"
  "docs/normativa/PANORAMICA.md"
  "docs/normativa/INDICE.md"
  "docs/normativa/template.md"
  "docs/normativa/proposte/PNT-0000-processo.md"
  "docs/normativa/proposte/PNT-0001-documento-fondativo.md"
  "docs/normativa/proposte/PNT-0002-talo-minimo.md"
  "docs/normativa/proposte/PNT-0003-aarch64-minimo.md"
  "docs/normativa/proposte/PNT-0004-mach-o-minimo.md"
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
  if [[ "$(head -c 3 "$f" | wc -c | tr -d ' ')" -ge 3 ]]; then
    bom="$(head -c 3 "$f" | od -An -tx1 | tr -d ' \n')"
    if [[ "$bom" == "efbbbf" ]]; then
      fail "BOM UTF-8 non ammesso: $f"
    fi
  fi
done < <(find . \
  \( -path './.git' -o -path './.github/workflows' -o -name node_modules -o -path './build' \) -prune -o \
  \( -name '*.md' -o -name '*.yml' -o -name '*.yaml' -o -name '*.json' -o -name '.editorconfig' -o -name '.gitignore' -o -name '.gitattributes' \) \
  -type f -print0)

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
import os, re, sys
from pathlib import Path

root = Path(".").resolve()
link_re = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
err = 0
files = []
for directory, subdirectories, names in os.walk(root):
    subdirectories[:] = [
        name for name in subdirectories if name not in {".git", "build"}
    ]
    files.extend(
        Path(directory) / name for name in names if name.endswith(".md")
    )

for md in sorted(files):
    text = md.read_text(encoding="utf-8", errors="replace")
    for m in link_re.finditer(text):
        target = m.group(2).strip()
        if not target or target.startswith("#"):
            continue
        if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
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
            print(f"FAIL link spezzato: {md.relative_to(root)} -> {target}")
            err = 1

if err:
    sys.exit(1)
print("OK  tutti i link relativi risolti")
PY

# --- Coerenza fra stato dichiarato, implementazione e artefatti Onda F ---
echo
echo "== Coerenza stato Onda F =="
python3 - <<'PY'
from pathlib import Path
import sys

errors: list[str] = []

def require(condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)

talec = Path("src/seed/talec.seed").read_text(encoding="utf-8")
readme = Path("README.md").read_text(encoding="utf-8")
makefile = Path("Makefile").read_text(encoding="utf-8")

require("F3a…F3km" in talec.splitlines()[0],
        "talec.seed: intestazione non allineata a F3km")
require("F3a…F3km" in readme or "F2–F3km" in readme,
        "README.md: stato Onda F non allineato a F3km")
require("verifica-f3%-tale:" in makefile,
        "Makefile: manca compatibilità parametrica verifica-f3X-tale")
require("verifica-profili-f3-tale.py --all" in makefile,
        "Makefile: manca aggregato dell’oracolo F3")
require(Path("strumenti/verifica-profili-f3-tale.py").is_file(),
        "manca l’oracolo F3 consolidato")
legacy = sorted(Path("strumenti").glob("verifica-f3*-tale.py"))
require(not legacy,
        f"oracoli F3 duplicati residui: {len(legacy)}")

for name in ("talec", "talec-talo", "abbassa-talec"):
    path = Path("src/seed") / f"{name}.seedbc.bin"
    require(path.is_file(), f"manca artefatto {path}")
    if path.is_file():
        require(path.stat().st_size <= 65_536,
                f"{path}: supera FILE_CAP ({path.stat().st_size} byte)")

if errors:
    for error in errors:
        print(f"FAIL {error}", file=sys.stderr)
    raise SystemExit(1)
print("OK  stato F3km, oracolo unico e artefatti sotto FILE_CAP")
PY

# --- Canone attuato: INDICE, documentazione operativa, CI e artefatti RIM1 ---
echo
echo "== Coerenza stato del canone attuato =="
if ! python3 strumenti/verifica-stato-canone.py; then
  ERR=1
fi

# --- Terminologia della nuova prosa ---
echo
echo "== Terminologia =="
if ! python3 strumenti/verifica-terminologia.py --self-test; then
  ERR=1
fi
if ! python3 strumenti/verifica-terminologia.py; then
  ERR=1
fi

# --- Coerenza PNT (talenorma: frontmatter ↔ INDICE; PNT-0015 §5.5) ---
echo
if ! python3 strumenti/talenorma.py; then
  ERR=1
fi

echo
if [[ "$ERR" -ne 0 ]]; then
  echo "Validazione FALLITA." >&2
  exit 1
fi
echo "Validazione OK."

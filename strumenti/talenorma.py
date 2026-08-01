#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
# SPDX-License-Identifier: BSD-3-Clause
"""talenorma — controllo documentale PNT (PNT-0015 §5.5).

Ingresso: path di una PNT, di INDICE.md, o (default) tutte le proposte.
Controlli meccanici: frontmatter, allineamento INDICE, richiede/sostituisce,
stati/tipi ∈ PNT-0000, sezioni template (Bozza / In discussione), grado opzionale.

NON fa: accettare/respingere; modificare INDICE; sostituire governance umana.
PNT-0005: script ospite; non è strumento ufficiale in TALE.
"""
from __future__ import annotations

import argparse
import re
import sys
import tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROPOSTE = ROOT / "docs" / "normativa" / "proposte"
INDICE = ROOT / "docs" / "normativa" / "INDICE.md"

STATI = frozenset(
    {"Bozza", "In discussione", "Accettata", "Respinta", "Sostituita", "Ritirata"}
)
TIPI = frozenset({"Standard", "Informativa", "Processo"})
GRADI = frozenset({"G0", "G1", "G2", "G3", "G4"})

# Sezioni obbligatorie del template (PNT-0000 §7 / template.md) per Bozza /
# In discussione. Le Accettate storiche possono avere titoli di sezione
# leggermente diversi; non si riscrivono in questo passo.
SEZIONI_TEMPLATE = (
    "1. Metadati",
    "2. Abstract",
    "3. Motivazione",
    "4. Alternative considerate",
    "5. Specifica / soluzione",
    "6. Proprietà",
    "7. Verifica",
    "8. Rischi e interazioni",
    "9. Evoluzione e compatibilità",
    "10. Profili",
)

# Forma legacy / processo: niente controllo sezioni template.
ECCEZIONI_SEZIONI = frozenset({"0000", "0001"})

# Stati per cui si impone il template completo.
STATI_TEMPLATE_STRETTI = frozenset({"Bozza", "In discussione"})


def _strip_quotes(v: str) -> str:
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    return v


def parse_frontmatter(text: str) -> dict | None:
    """Parser YAML minimale per il sottoinsieme usato dalle PNT (stdlib only)."""
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end < 0:
        return None
    block = text[4:end]
    out: dict = {}
    i = 0
    lines = block.splitlines()
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.strip().startswith("#"):
            i += 1
            continue
        m = re.match(r"^([a-z_]+):\s*(.*)$", line)
        if not m:
            i += 1
            continue
        key, raw = m.group(1), m.group(2).strip()
        if raw == "":
            items: list = []
            i += 1
            while i < len(lines):
                lm = re.match(r"^(\s+)-\s+(.*)$", lines[i])
                if not lm:
                    break
                items.append(_strip_quotes(lm.group(2)))
                i += 1
            out[key] = items
            continue
        if raw in ("null", "~"):
            out[key] = None
        elif raw == "[]":
            out[key] = []
        else:
            out[key] = _strip_quotes(raw)
        i += 1
    return out


def normalize_num(raw) -> str | None:
    if raw is None:
        return None
    s = str(raw).strip()
    m = re.search(r"(\d{4})", s)
    return m.group(1) if m else None


def normalize_ref(raw) -> str | None:
    """Riferimento PNT → NNNN; null/nessuno/— → None."""
    if raw is None:
        return None
    s = str(raw).strip().lower()
    if s in ("", "null", "~", "nessuno", "—", "-", "none"):
        return None
    return normalize_num(raw)


def normalize_stato(raw: str | None) -> tuple[str | None, str]:
    """Restituisce (stato_base, testo_completo). Accetta «Accettata / Fondativa»."""
    if raw is None:
        return None, ""
    full = str(raw).strip()
    base = full.split("/", 1)[0].strip()
    return (base if base in STATI else None), full


def parse_indice(text: str) -> dict[str, dict]:
    """Mappa NNNN → {titolo, stato, file} dalle righe tabella INDICE."""
    rows: dict[str, dict] = {}
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) < 4:
            continue
        if parts[0] in ("Numero", ":---", "---") or parts[0].startswith(":"):
            continue
        num = normalize_num(parts[0])
        if not num:
            continue
        rows[num] = {
            "titolo": parts[1],
            "stato": parts[2],
            "file": parts[3],
        }
    return rows


def extract_indice_link_file(cell: str) -> str | None:
    m = re.search(r"\]\(([^)]+)\)", cell)
    if not m:
        return None
    return Path(m.group(1)).name


def headings(text: str) -> list[str]:
    return re.findall(r"^##\s+(.+)$", text, re.M)


def rel_path(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


class Reporter:
    def __init__(self) -> None:
        self.err = 0

    def ok(self, msg: str) -> None:
        print(f"OK  {msg}")

    def fail(self, msg: str) -> None:
        print(f"FAIL {msg}", file=sys.stderr)
        self.err = 1


def check_pnt(
    path: Path, indice: dict[str, dict], all_nums: set[str], rep: Reporter
) -> None:
    rel = rel_path(path)
    text = path.read_text(encoding="utf-8")
    fm = parse_frontmatter(text)
    if fm is None:
        rep.fail(f"{rel}: frontmatter YAML assente o malformato")
        return

    num = normalize_num(fm.get("pnt") or fm.get("numero"))
    if not num:
        rep.fail(f"{rel}: manca pnt/numero nel frontmatter")
        return

    file_ok = True
    name_m = re.match(r"PNT-(\d{4})-", path.name)
    if not name_m or name_m.group(1) != num:
        rep.fail(f"{rel}: nome file non allineato a numero {num}")
        file_ok = False

    titolo = fm.get("titolo")
    if not titolo:
        rep.fail(f"{rel}: manca titolo nel frontmatter")
        file_ok = False

    stato_base, stato_full = normalize_stato(fm.get("stato"))
    if stato_base is None:
        rep.fail(f"{rel}: stato non ammissibile ({fm.get('stato')!r})")
        file_ok = False

    if num == "0001":
        if "tipo" in fm and fm["tipo"] not in TIPI:
            rep.fail(f"{rel}: tipo non ammissibile ({fm.get('tipo')!r})")
            file_ok = False
    else:
        tipo = fm.get("tipo")
        if tipo not in TIPI:
            rep.fail(f"{rel}: tipo non ammissibile ({tipo!r})")
            file_ok = False

    grado = fm.get("grado")
    if grado is not None and grado not in GRADI:
        rep.fail(f"{rel}: grado non ammissibile ({grado!r}; attesi {sorted(GRADI)})")
        file_ok = False

    for key in ("sostituisce", "sostituita_da"):
        ref = normalize_ref(fm.get(key))
        if ref is not None and ref not in all_nums:
            rep.fail(f"{rel}: {key} punta a PNT-{ref} assente")
            file_ok = False

    richiede = fm.get("richiede")
    if richiede is None:
        richiede = []
    if isinstance(richiede, str):
        richiede = [richiede]
    if not isinstance(richiede, list):
        rep.fail(f"{rel}: richiede non è elenco")
        file_ok = False
        richiede = []
    normalized_requirements = [normalize_ref(item) for item in richiede]
    present_requirements = [ref for ref in normalized_requirements if ref is not None]
    if len(present_requirements) != len(set(present_requirements)):
        rep.fail(f"{rel}: richiede contiene riferimenti duplicati")
        file_ok = False
    for item in richiede:
        ref = normalize_ref(item)
        if ref is None:
            rep.fail(f"{rel}: richiede contiene riferimento vuoto ({item!r})")
            file_ok = False
        elif ref == num:
            rep.fail(f"{rel}: richiede contiene un autoriferimento a PNT-{num}")
            file_ok = False
        elif ref not in all_nums:
            rep.fail(f"{rel}: richiede punta a PNT-{ref} assente")
            file_ok = False

    if num not in indice:
        rep.fail(f"{rel}: assente da INDICE.md")
        file_ok = False
    else:
        row = indice[num]
        if titolo and row["titolo"] != titolo:
            rep.fail(
                f"{rel}: titolo frontmatter ≠ INDICE "
                f"({titolo!r} vs {row['titolo']!r})"
            )
            file_ok = False
        _idx_base, idx_full = normalize_stato(row["stato"])
        if stato_full and idx_full != stato_full:
            rep.fail(
                f"{rel}: stato frontmatter ≠ INDICE "
                f"({stato_full!r} vs {row['stato']!r})"
            )
            file_ok = False
        link_file = extract_indice_link_file(row["file"])
        if link_file and link_file != path.name:
            rep.fail(f"{rel}: file INDICE ({link_file}) ≠ {path.name}")
            file_ok = False

    if (
        num not in ECCEZIONI_SEZIONI
        and stato_base in STATI_TEMPLATE_STRETTI
    ):
        heads = headings(text)
        for need in SEZIONI_TEMPLATE:
            if need not in heads:
                rep.fail(f"{rel}: manca sezione template «## {need}»")
                file_ok = False

    if file_ok:
        rep.ok(f"pnt: PNT-{num} ({path.name})")


def check_indice_bijection(
    indice: dict[str, dict], files: list[Path], rep: Reporter
) -> None:
    by_num: dict[str, Path] = {}
    for p in files:
        m = re.match(r"PNT-(\d{4})-", p.name)
        if m:
            by_num[m.group(1)] = p
    for num, row in sorted(indice.items()):
        if num not in by_num:
            rep.fail(f"INDICE: PNT-{num} senza file in proposte/")
        link = extract_indice_link_file(row["file"])
        if link and num in by_num and link != by_num[num].name:
            rep.fail(f"INDICE: PNT-{num} link ({link}) ≠ {by_num[num].name}")
    for num, p in sorted(by_num.items()):
        if num not in indice:
            rep.fail(f"proposte/{p.name}: assente da INDICE")


def check_indice_date(indice_text: str, files: list[Path], rep: Reporter) -> None:
    """L’INDICE non può dichiarare una data anteriore alle PNT elencate."""
    match = re.search(
        r"^Ultimo aggiornamento:\s*(\d{4}-\d{2}-\d{2})\.$",
        indice_text,
        re.M,
    )
    if not match:
        rep.fail("INDICE.md: manca «Ultimo aggiornamento: YYYY-MM-DD.»")
        return
    try:
        index_date = date.fromisoformat(match.group(1))
    except ValueError:
        rep.fail(f"INDICE.md: data non valida ({match.group(1)!r})")
        return

    newest: date | None = None
    for path in files:
        fm = parse_frontmatter(path.read_text(encoding="utf-8"))
        if not fm or not fm.get("aggiornata"):
            continue
        try:
            updated = date.fromisoformat(str(fm["aggiornata"]))
        except ValueError:
            rep.fail(f"{rel_path(path)}: data aggiornata non valida")
            continue
        newest = updated if newest is None else max(newest, updated)
    if newest is not None and index_date < newest:
        rep.fail(
            f"INDICE.md: aggiornato al {index_date}, ma una PNT arriva al {newest}"
        )
    else:
        rep.ok(f"INDICE: data {index_date} non anteriore alle PNT")


def run_corpus(paths: list[Path] | None = None) -> int:
    rep = Reporter()
    if not INDICE.is_file():
        rep.fail(f"manca {rel_path(INDICE)}")
        return 1
    indice_text = INDICE.read_text(encoding="utf-8")
    indice = parse_indice(indice_text)
    if not indice:
        rep.fail("INDICE.md: nessuna riga PNT riconosciuta")
        return 1

    proposte = sorted(PROPOSTE.glob("PNT-*.md"))
    if paths:
        files: list[Path] = []
        for p in paths:
            p = p.resolve()
            if p == INDICE.resolve():
                files = proposte
                break
            files.append(p)
    else:
        files = proposte

    all_nums = set(indice.keys()) | {
        m.group(1)
        for p in proposte
        if (m := re.match(r"PNT-(\d{4})-", p.name))
    }

    print("== talenorma: coerenza PNT (PNT-0015 §5.5) ==")
    check_indice_bijection(indice, proposte, rep)
    check_indice_date(indice_text, proposte, rep)
    for p in files:
        if not p.is_file():
            rep.fail(f"file assente: {p}")
            continue
        check_pnt(p, indice, all_nums, rep)

    if rep.err:
        print("talenorma: FALLITA.", file=sys.stderr)
        return 1
    print("talenorma: OK.")
    return 0


def self_test() -> int:
    """Prove negative/positive (directory temporanea; non tocca il deposito)."""
    print("== talenorma --self-test ==")
    if run_corpus() != 0:
        print("FAIL self-test: corpus reale non passa", file=sys.stderr)
        return 1

    rep = Reporter()
    base, _ = normalize_stato("Accettatissima")
    if base is not None:
        rep.fail("self-test: stato inventato doveva essere rifiutato")
    else:
        rep.ok("self-test: stato inventato rifiutato")

    grado = "G9"
    if grado in GRADI:
        rep.fail("self-test: grado G9 doveva essere fuori insieme")
    else:
        rep.ok("self-test: grado fuori insieme rilevato")

    with tempfile.TemporaryDirectory(prefix="talenorma-") as tmp:
        bad = Path(tmp) / "PNT-9999-test.md"
        bad.write_text(
            "---\n"
            "pnt: 9999\n"
            'titolo: "Test"\n'
            "stato: Bozza\n"
            "tipo: Standard\n"
            "sostituisce: null\n"
            "sostituita_da: null\n"
            "richiede:\n"
            "  - 0001\n"
            "---\n\n# PNT-9999 — Test\n\n## 1. Metadati\n",
            encoding="utf-8",
        )
        fm = parse_frontmatter(bad.read_text(encoding="utf-8"))
        assert fm is not None
        heads = headings(bad.read_text(encoding="utf-8"))
        missing = [s for s in SEZIONI_TEMPLATE if s not in heads]
        if not missing:
            rep.fail("self-test: bozza incompleta doveva mancare sezioni")
        else:
            rep.ok(f"self-test: bozza incompleta ({len(missing)} sezioni assenti)")

    if rep.err:
        print("talenorma --self-test: FALLITA.", file=sys.stderr)
        return 1
    print("talenorma --self-test: OK.")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Controllo documentale PNT (talenorma; PNT-0015 §5.5)."
    )
    ap.add_argument(
        "paths",
        nargs="*",
        type=Path,
        help="PNT o INDICE.md (default: tutte le proposte)",
    )
    ap.add_argument(
        "--self-test",
        action="store_true",
        help="Esegue prove interne + corpus reale",
    )
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    return run_corpus(args.paths or None)


if __name__ == "__main__":
    sys.exit(main())

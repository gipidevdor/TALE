#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
# SPDX-License-Identifier: BSD-3-Clause
"""Impedisce che il prodotto operativo arretri rispetto allo stato PNT."""

from __future__ import annotations

import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "docs/normativa/INDICE.md"
TEXT_SUFFIXES = {".md", ".py", ".seed", ".sh", ".yml", ".yaml"}
SCAN_ROOTS = (
    ROOT / "docs/agentic",
    ROOT / "docs/linguaggio",
    ROOT / "docs/progetto",
    ROOT / "docs/terminologia",
    ROOT / "docs/normativa/vettori",
    ROOT / "src",
    ROOT / "strumenti",
)


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def italian_size(size: int) -> str:
    return f"{size:,}".replace(",", ".")


def index_statuses() -> dict[int, str]:
    statuses: dict[int, str] = {}
    row = re.compile(r"^\|\s*(\d{4})\s*\|.*?\|\s*([^|]+?)\s*\|")
    for line in INDEX.read_text(encoding="utf-8").splitlines():
        match = row.match(line)
        if match:
            statuses[int(match.group(1))] = match.group(2).strip()
    return statuses


def operational_files() -> list[Path]:
    files = [ROOT / "Makefile", ROOT / ".github/workflows/ci.yml"]
    for base in SCAN_ROOTS:
        for path in base.rglob("*"):
            if not path.is_file() or path.suffix not in TEXT_SUFFIXES:
                continue
            if "docs/normativa/proposte" in path.as_posix():
                continue
            files.append(path)
    return sorted(set(files))


def main() -> int:
    errors: list[str] = []
    statuses = index_statuses()

    for number in range(318, 359):
        status = statuses.get(number)
        if status is None or not status.startswith("Accettata"):
            fail(errors, f"INDICE: PNT-{number:04d} non risulta Accettata ({status!r})")

    exact_draft = re.compile(r"PNT-(\d{4})\s*(?:\(\s*)?Bozz(?:a|e)\b")
    range_draft = re.compile(
        r"PNT-(\d{4})(?:…|/)(\d{4})\s*(?:\(\s*)?Bozz(?:a|e)\b"
    )
    for path in operational_files():
        relative = path.relative_to(ROOT)
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for match in exact_draft.finditer(line):
                pnt = int(match.group(1))
                if statuses.get(pnt, "").startswith("Accettata"):
                    fail(errors, f"{relative}:{number}: PNT-{pnt:04d} Accettata marcata Bozza")
            for match in range_draft.finditer(line):
                first, last = map(int, match.groups())
                lower, upper = sorted((first, last))
                accepted = [
                    pnt
                    for pnt in range(lower, upper + 1)
                    if statuses.get(pnt, "").startswith("Accettata")
                ]
                if accepted:
                    fail(
                        errors,
                        f"{relative}:{number}: intervallo marcato Bozza contiene "
                        f"PNT Accettate ({accepted[0]:04d}…{accepted[-1]:04d})",
                    )

    required = {
        "Makefile": (
            "PNT-0350…0358 Accettate: RIM1/TRD1",
            "verifica-compilatore: verifica-exit42-tale verifica-profili-f3-tale verifica-ri-minima-tale",
        ),
        ".github/workflows/ci.yml": (
            "Verifica RI minima canonica RIM1",
            "Prova catena RIM1 canonica sulla macchina Seed",
        ),
        "docs/progetto/PIANO-DELLE-CAPACITA.md": (
            "RIM1 è canone Accettato PNT-0350…0358",
        ),
        "docs/progetto/SCALA-AUTOSUFFICIENZA.md": (
            "RIM1 canonica per dieci discriminanti",
        ),
        "docs/progetto/MATRICE-DI-CONFORMITA.md": (
            "| RI minima | PNT-0350…0358 Accettate |",
        ),
        "docs/normativa/vettori/ri-minima/README.md": (
            "PNT-0350…0358 **Accettate**",
        ),
        "src/seed/LEGGIMI.md": (
            "Profilo canone nominato PNT-0318…0358 Accettate",
        ),
    }
    for name, fragments in required.items():
        text = (ROOT / name).read_text(encoding="utf-8")
        for fragment in fragments:
            if fragment not in text:
                fail(errors, f"{name}: manca dichiarazione operativa {fragment!r}")

    first = ROOT / "src/seed/talec-ri-minima.seedbc.bin"
    backend = ROOT / "src/seed/talec-ri-minima-backend-e2e.seedbc.bin"
    for artifact in (first, backend):
        if not artifact.is_file():
            fail(errors, f"manca artefatto RIM1: {artifact.relative_to(ROOT)}")
    if first.is_file() and backend.is_file():
        sizes = (italian_size(first.stat().st_size), italian_size(backend.stat().st_size))
        for name in (
            "docs/progetto/BASE-FIDATA.md",
            "docs/progetto/SCALA-AUTOSUFFICIENZA.md",
            "docs/normativa/vettori/ri-minima/README.md",
        ):
            text = (ROOT / name).read_text(encoding="utf-8")
            for size in sizes:
                if size not in text:
                    fail(errors, f"{name}: manca dimensione RIM1 corrente {size} byte")

    if errors:
        for error in errors:
            print(f"FAIL {error}", file=sys.stderr)
        return 1
    print("OK  canone PNT-0318…0358, RIM1 operativa e misure degli stadi allineati")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

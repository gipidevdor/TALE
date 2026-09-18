#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""verifica-exit42-tale.py — oracolo PNT-0016 (NON talec prodotto).

Controlla:
  - canone docs/normativa/vettori/exit42.tale.txt → RestituzioneProcesso(42);
  - corpus negativo docs/normativa/vettori/negativi/tale/catalogo.yml.

PNT-0005: questo script non è talec. Nessun TOOLCHAIN_READY.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANONE = ROOT / "docs" / "normativa" / "vettori" / "exit42.tale.txt"
NEG_CAT = ROOT / "docs" / "normativa" / "vettori" / "negativi" / "tale" / "catalogo.yml"
NEG_DIR = ROOT / "docs" / "normativa" / "vettori" / "negativi" / "tale"

ERR = 0


def ok(msg: str) -> None:
    print(f"OK  {msg}")


def fail(msg: str) -> None:
    global ERR
    print(f"FAIL {msg}", file=sys.stderr)
    ERR = 1


class Diag(Exception):
    def __init__(self, code: str, detail: str = "") -> None:
        self.code = code
        self.detail = detail
        super().__init__(f"{code}: {detail}" if detail else code)


def tokenize(src: str) -> list[str]:
    """Lessico PNT-0016 §5.2: commenti ;, spazi/NL, restituisce, cifre, ."""
    i = 0
    n = len(src)
    out: list[str] = []
    while i < n:
        c = src[i]
        if c in " \t\r\n":
            i += 1
            continue
        if c == ";":
            while i < n and src[i] not in "\n\r":
                i += 1
            continue
        if src.startswith("restituisce", i):
            # confine di parola: fine stringa o non lettera ASCII dopo
            end = i + len("restituisce")
            if end < n and src[end].isalpha():
                raise Diag("TALE-E-TALEC-LESSICO-001", f"prefisso a {i}")
            out.append("restituisce")
            i = end
            continue
        if c.isdigit():
            j = i
            while j < n and src[j].isdigit():
                j += 1
            out.append(src[i:j])
            i = j
            continue
        if c == ".":
            out.append(".")
            i += 1
            continue
        raise Diag("TALE-E-TALEC-LESSICO-001", f"carattere {c!r} a {i}")
    return out


def parse_modulo(src: str) -> int:
    """Restituisce valore Naturale64; alza Diag su errore."""
    toks = tokenize(src)
    if len(toks) != 3 or toks[0] != "restituisce" or toks[2] != ".":
        raise Diag("TALE-E-TALEC-SINTASSI-001", f"token={toks!r}")
    lit = toks[1]
    if not lit.isdigit():
        raise Diag("TALE-E-TALEC-TIPO-001", lit)
    # leading zeros ok; denotazione base 10
    try:
        valore = int(lit, 10)
    except ValueError as e:
        raise Diag("TALE-E-TALEC-TIPO-001", lit) from e
    if valore < 0 or valore > 255:
        raise Diag("TALE-E-TALEC-SEMANTICA-001", str(valore))
    return valore


def _yaml_cases(text: str) -> list[dict]:
    items: list[dict] = []
    cur: dict | None = None
    for line in text.splitlines():
        if re.match(r"^- ", line):
            if cur:
                items.append(cur)
            cur = {}
            rest = line[2:].strip()
            if rest and ":" in rest:
                k, _, v = rest.partition(":")
                cur[k.strip()] = v.strip().strip("'\"")
        elif cur is not None and re.match(r"^  \S", line):
            k, _, v = line.strip().partition(":")
            cur[k.strip()] = v.strip().strip("'\"")
    if cur:
        items.append(cur)
    return items


def main() -> int:
    if not CANONE.is_file():
        fail(f"manca canone {CANONE}")
        return 1
    try:
        v = parse_modulo(CANONE.read_text(encoding="utf-8"))
    except Diag as d:
        fail(f"canone: {d}")
        return 1
    if v != 42:
        fail(f"canone: atteso RestituzioneProcesso(42), ottenuto {v}")
        return 1
    ok(f"canone → RestituzioneProcesso(42) ({CANONE.relative_to(ROOT)})")

    if not NEG_CAT.is_file():
        fail(f"manca {NEG_CAT}")
        return 1
    cases = _yaml_cases(NEG_CAT.read_text(encoding="utf-8"))
    if not cases:
        fail("catalogo negativo tale vuoto")
        return 1
    for case in cases:
        rel = case.get("file", "")
        expect = case.get("diagnosi", "")
        path = NEG_DIR / rel
        if not path.is_file():
            fail(f"negativo mancante: {rel}")
            continue
        try:
            parse_modulo(path.read_text(encoding="utf-8"))
            fail(f"{rel}: doveva rifiutare con {expect}, accettato")
        except Diag as d:
            if d.code != expect:
                fail(f"{rel}: atteso {expect}, ottenuto {d.code}")
            else:
                ok(f"rifiuto {rel} → {d.code}")
    if ERR:
        return 1
    ok("verifica-exit42-tale OK (oracolo PNT-0016; ≠ talec)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

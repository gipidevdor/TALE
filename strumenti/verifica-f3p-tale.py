#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""verifica-f3p-tale.py — oracolo PNT-0032 Accettata (NON talec prodotto).

Controlla:
  - canone docs/normativa/vettori/exit42-lit-catena4.tale.txt → 42;
  - corpus negativo catalogo-f3p.yml;
  - smoke meno/per e letterale a sinistra → 42.

PNT-0005: questo script non è talec. Nessun TOOLCHAIN_READY.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANONE = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena4.tale.txt"
NEG_CAT = ROOT / "docs" / "normativa" / "vettori" / "negativi" / "tale" / "catalogo-f3p.yml"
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


def _word(src: str, i: int, word: str) -> int | None:
    end = i + len(word)
    if not src.startswith(word, i):
        return None
    if end < len(src) and src[end].isalpha():
        return None
    return end


def tokenize(src: str) -> list[str]:
    """Lessico F3p = F3o (PNT-0032 §5.2)."""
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
        for w in ("restituisce", "Intero", "sia", "più", "meno", "per"):
            end = _word(src, i, w)
            if end is not None:
                out.append(w)
                i = end
                break
        else:
            if c.isalpha():
                j = i
                while j < n and src[j].isalpha():
                    j += 1
                if j < n and src[j].isdigit():
                    raise Diag("TALE-E-TALEC-LESSICO-001", f"ident+cifra a {i}")
                out.append(src[i:j])
                i = j
                continue
            if c.isdigit():
                j = i
                while j < n and src[j].isdigit():
                    j += 1
                if j < n and src[j].isalpha():
                    raise Diag("TALE-E-TALEC-LESSICO-001", f"cifra+lettera a {i}")
                out.append(src[i:j])
                i = j
                continue
            if c in ".:=":
                out.append(c)
                i += 1
                continue
            raise Diag("TALE-E-TALEC-LESSICO-001", f"carattere {c!r} a {i}")
    return out


def _parse_binding(toks: list[str], i: int) -> tuple[str, int, int]:
    if i + 6 >= len(toks):
        raise Diag("TALE-E-TALEC-SINTASSI-002", f"binding corto @ {i}")
    if toks[i] != "sia":
        raise Diag("TALE-E-TALEC-SINTASSI-002", f"atteso sia @ {i}")
    nome = toks[i + 1]
    if not nome.isalpha():
        raise Diag("TALE-E-TALEC-LESSICO-001", nome)
    if toks[i + 2] != ":" or toks[i + 4] != "=" or toks[i + 6] != ".":
        raise Diag("TALE-E-TALEC-SINTASSI-002", f"binding {toks[i:i+7]!r}")
    if toks[i + 3] != "Intero":
        raise Diag("TALE-E-TALEC-TIPO-001", toks[i + 3])
    lit = toks[i + 5]
    if not lit.isdigit():
        raise Diag("TALE-E-TALEC-TIPO-001", lit)
    valore = int(lit, 10)
    if valore < 0 or valore > 255:
        raise Diag("TALE-E-TALEC-SEMANTICA-001", str(valore))
    return nome, valore, i + 7


def _operando(tok: str, env: dict[str, int]) -> int:
    if tok.isdigit():
        v = int(tok, 10)
        if v < 0 or v > 255:
            raise Diag("TALE-E-TALEC-SEMANTICA-001", str(v))
        return v
    if tok.isalpha():
        if tok not in env:
            raise Diag("TALE-E-TALEC-SEMANTICA-002", tok)
        return env[tok]
    raise Diag("TALE-E-TALEC-LESSICO-001", tok)


def _applica(op: str, a: int, b: int) -> int:
    if op == "più":
        r = a + b
    elif op == "meno":
        r = a - b
    elif op == "per":
        r = a * b
    else:
        raise Diag("TALE-E-TALEC-SINTASSI-002", f"op {op!r}")
    if r < 0 or r > 255:
        raise Diag("TALE-E-TALEC-SEMANTICA-001", str(r))
    return r


def parse_f3p(src: str) -> int:
    """ModuloF3p canone → (((A OP1 B) OP2 C) OP3 D) letterali; alza Diag."""
    toks = tokenize(src)
    # restituisce Lit Op Lit Op Lit Op Lit . = 9
    if len(toks) != 9:
        raise Diag("TALE-E-TALEC-SINTASSI-002", f"token={len(toks)} {toks!r}")
    if toks[0] != "restituisce" or toks[8] != ".":
        raise Diag("TALE-E-TALEC-SINTASSI-002", f"periodo {toks!r}")
    ops = (toks[2], toks[4], toks[6])
    if any(op not in ("più", "meno", "per") for op in ops):
        raise Diag("TALE-E-TALEC-SINTASSI-002", f"op {ops!r}")
    if not all(toks[i].isdigit() for i in (1, 3, 5, 7)):
        raise Diag(
            "TALE-E-TALEC-SINTASSI-002",
            f"operandi {toks[1]!r}/{toks[3]!r}/{toks[5]!r}/{toks[7]!r}",
        )
    a = _operando(toks[1], {})
    b = _operando(toks[3], {})
    c = _operando(toks[5], {})
    d = _operando(toks[7], {})
    mid1 = _applica(ops[0], a, b)
    mid2 = _applica(ops[1], mid1, c)
    return _applica(ops[2], mid2, d)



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
    print("verifica-f3p-tale — oracolo PNT-0032 Accettata (≠ talec prodotto)")
    if not CANONE.is_file():
        fail(f"manca canone {CANONE}")
        return 1
    try:
        v = parse_f3p(CANONE.read_text(encoding="utf-8"))
    except Diag as d:
        fail(f"canone: {d}")
        return 1
    if v != 42:
        fail(f"canone: atteso 42, ottenuto {v}")
        return 1
    ok(f"canone F3p → RestituzioneProcesso(42) ({CANONE.relative_to(ROOT)})")

    for label, src in (
        ("meno", "restituisce 45 meno 1 meno 1 meno 1.\n"),
        ("misto", "restituisce 10 più 10 più 1 per 2.\n"),
        ("piu", "restituisce 39 più 1 più 1 più 1.\n"),
    ):
        try:
            r = parse_f3p(src)
        except Diag as d:
            fail(f"smoke {label}: {d}")
            continue
        if r != 42:
            fail(f"smoke {label}: atteso 42, ottenuto {r}")
        else:
            ok(f"smoke F3p {label} → 42")

    if not NEG_CAT.is_file():
        fail(f"manca {NEG_CAT}")
        return 1
    cases = _yaml_cases(NEG_CAT.read_text(encoding="utf-8"))
    if not cases:
        fail("catalogo-f3p vuoto")
        return 1
    for case in cases:
        rel = case.get("file", "")
        expect = case.get("diagnosi", "")
        path = NEG_DIR / rel
        if not path.is_file():
            fail(f"negativo mancante: {rel}")
            continue
        try:
            parse_f3p(path.read_text(encoding="utf-8"))
            fail(f"{rel}: doveva rifiutare con {expect}, accettato")
        except Diag as d:
            if d.code != expect:
                fail(f"{rel}: atteso {expect}, ottenuto {d.code}")
            else:
                ok(f"rifiuto {rel} → {d.code}")
    if ERR:
        return 1
    ok("verifica-f3p-tale OK (oracolo PNT-0032 Accettata; ≠ talec prodotto)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

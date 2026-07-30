#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""
prova-taleas-exit42.py — Binario E (post–Onda C).

Esercita il percorso «taleas» profilo exit42 via interprete Seed oracolo
(PNT-0010): legge docs/normativa/vettori/exit42.a64.txt, esegue Taleas /
TaleasExit42 da src/seed/taleas.seed, confronta bit-a-bit con
exit42.talo.bin.

Classificazione:
  - Oracolo Onda C / host Python (stdlib) — NON è il prodotto taleas in TALE.
  - NON abilita .github/TOOLCHAIN_READY.
  - Analogia: macho42-ref.py e seed-interprete.py (PNT-0005 §5.5).
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INTERPRETE = ROOT / "strumenti" / "seed-interprete.py"
SEED = ROOT / "src" / "seed" / "taleas.seed"
A64 = ROOT / "docs" / "normativa" / "vettori" / "exit42.a64.txt"
GOLDEN = ROOT / "docs" / "normativa" / "vettori" / "exit42.talo.bin"

# SHA-256 noto del golden autoritativo (177 byte).
GOLDEN_SHA256 = (
    "90a11121487720d9aa2add25812567a759079c56182f836500a2d3beb4bf0ea0"
)


def _load_interprete():
    spec = importlib.util.spec_from_file_location("seed_interprete", INTERPRETE)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"impossibile caricare {INTERPRETE}")
    mod = importlib.util.module_from_spec(spec)
    # Necessario affinché @dataclass risolva correttamente il modulo.
    sys.modules["seed_interprete"] = mod
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    for p in (INTERPRETE, SEED, A64, GOLDEN):
        if not p.is_file():
            print(f"FAIL: manca {p}", file=sys.stderr)
            return 2

    si = _load_interprete()
    want = GOLDEN.read_bytes()
    h_want = si.sha256_bytes(want)

    print("prova-taleas-exit42 — oracolo Onda C (NON prodotto taleas; PNT-0010)")
    print(f"ingresso A64  : {A64.relative_to(ROOT)} ({len(A64.read_bytes())} byte)")
    print(f"sorgente Seed : {SEED.relative_to(ROOT)}")
    print(f"golden TALO   : {GOLDEN.relative_to(ROOT)} ({len(want)} byte)")
    print(f"golden sha256 : {h_want}")

    if h_want != GOLDEN_SHA256:
        print(
            f"FAIL: SHA golden inatteso (atteso {GOLDEN_SHA256})",
            file=sys.stderr,
        )
        return 1

    prog = si.load_seed(SEED)
    interp = si.Interpreter(prog)

    a64 = list(A64.read_bytes())
    da_file = si.elenco_to_bytes(interp.call("Taleas", [a64]))
    da_exit42 = si.elenco_to_bytes(interp.call("TaleasExit42", []))

    h_file = si.sha256_bytes(da_file)
    h_exit = si.sha256_bytes(da_exit42)

    print(f"Taleas(a64)   → {len(da_file)} byte  sha256={h_file}")
    print(f"TaleasExit42  → {len(da_exit42)} byte  sha256={h_exit}")

    err = 0
    if da_file != want:
        print("FAIL: Taleas(exit42.a64.txt) ≠ golden exit42.talo.bin", file=sys.stderr)
        err = 1
    else:
        print("OK  Taleas(exit42.a64.txt) bit-identico al golden")

    if da_exit42 != want:
        print("FAIL: TaleasExit42() ≠ golden exit42.talo.bin", file=sys.stderr)
        err = 1
    else:
        print("OK  TaleasExit42() bit-identico al golden")

    if da_file != da_exit42:
        print("FAIL: Taleas(a64) ≠ TaleasExit42()", file=sys.stderr)
        err = 1
    else:
        print("OK  Taleas(a64) ≡ TaleasExit42()")

    if err == 0:
        print(
            "prova-taleas-exit42 OK "
            "(oracolo ≠ prodotto TALE; TOOLCHAIN_READY non attivato)"
        )
    return err


if __name__ == "__main__":
    sys.exit(main())

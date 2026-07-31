#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""
prova-taleld-exit42.py — Binario F (post Onda C).

Esegue la routine Seed `Taleld` sul golden TALO exit42 e richiede
bit-identità con `exit42.macho.pre.bin`, più presenza della mappa di
riferimento.

Usa l’interprete host Onda C (PNT-0010) come veicolo di esecuzione.
NON è il prodotto `taleld`. NON attiva TOOLCHAIN_READY.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VETTORI = ROOT / "docs" / "normativa" / "vettori"
SEED_DIR = ROOT / "src" / "seed"

# SHA-256 canone Mach-O pre-firma exit42 (20480 byte).
GOLDEN_MACHO_SHA256 = (
    "46c8ec584e935aa0ffdf97e32061591bd7cab22285339e24552dbb858aaa4679"
)

MAPPA = VETTORI / "exit42.macho.mappa.md"
GOLDEN_TALO = VETTORI / "exit42.talo.bin"
GOLDEN_MACHO = VETTORI / "exit42.macho.pre.bin"
TALELD_SEED = SEED_DIR / "taleld.seed"
INTERPRETE = ROOT / "strumenti" / "seed-interprete.py"


def _load_interprete():
    spec = importlib.util.spec_from_file_location("seed_interprete", INTERPRETE)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"impossibile caricare {INTERPRETE}")
    mod = importlib.util.module_from_spec(spec)
    # Necessario per dataclass / annotazioni durante exec_module.
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    print("prova-taleld-exit42 — Binario F (oracolo Seed; NON taleld prodotto)")

    missing = [
        p
        for p in (TALELD_SEED, GOLDEN_TALO, GOLDEN_MACHO, MAPPA, INTERPRETE)
        if not p.is_file()
    ]
    if missing:
        for p in missing:
            print(f"FAIL manca: {p.relative_to(ROOT)}", file=sys.stderr)
        return 2

    print(f"mappa riferimento: {MAPPA.relative_to(ROOT)}")

    si = _load_interprete()
    talo = GOLDEN_TALO.read_bytes()
    want = GOLDEN_MACHO.read_bytes()
    want_sha = si.sha256_bytes(want)

    if want_sha != GOLDEN_MACHO_SHA256:
        print(
            f"FAIL golden Mach-O sha256={want_sha} ≠ canone {GOLDEN_MACHO_SHA256}",
            file=sys.stderr,
        )
        return 1

    prog = si.load_seed(TALELD_SEED)
    interp = si.Interpreter(prog)
    out_val = interp.call("Taleld", [list(talo)])
    got = si.elenco_to_bytes(out_val)
    got_sha = si.sha256_bytes(got)

    print(f"ingresso TALO  → {len(talo)} byte  sha256={si.sha256_bytes(talo)}")
    print(f"Taleld(...)    → {len(got)} byte  sha256={got_sha}")
    print(f"golden Mach-O  → {len(want)} byte  sha256={want_sha}")

    if got != want:
        print(
            "FAIL Taleld(exit42.talo.bin) ≠ exit42.macho.pre.bin (bit)",
            file=sys.stderr,
        )
        return 1

    if got_sha != GOLDEN_MACHO_SHA256:
        print(
            f"FAIL sha256 prodotto={got_sha} ≠ canone {GOLDEN_MACHO_SHA256}",
            file=sys.stderr,
        )
        return 1

    print("OK  Taleld profilo exit42 bit-identico al golden Mach-O pre-firma")
    print(f"OK  sha256={GOLDEN_MACHO_SHA256}")

    got42 = si.elenco_to_bytes(interp.call("TaleldExit42", []))
    if got42 != want:
        print("FAIL: TaleldExit42() ≠ exit42.macho.pre.bin", file=sys.stderr)
        return 1
    print("OK  TaleldExit42() ≡ exit42.macho.pre.bin")

    print("OK  mappa presente (exit42.macho.mappa.md)")
    print("prova-taleld-exit42 OK (TOOLCHAIN_READY non attivato)")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(2)

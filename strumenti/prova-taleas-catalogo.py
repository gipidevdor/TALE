#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""
prova-taleas-catalogo.py — Slice 3: encode A64 oltre exit42 in taleas.seed.

Esercita via seed-interprete (host, PNT-0010) le procedure Seed
VerificaEncode* / VerificaEncodeCatalogoOltreExit42 contro i word del
catalogo-a64-minimo.yml (MOVZ-P3, MOVK-P1/P2, RET-P1).

NON è prodotto taleas. NON bump golden C2. NON abilita TOOLCHAIN_READY.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INTERPRETE = ROOT / "strumenti" / "seed-interprete.py"
SEED = ROOT / "src" / "seed" / "taleas.seed"

# Word LE attesi (catalogo, little-endian memory order as Naturale64 values).
ATTESI = {
    "VerificaEncodeMovzP3": 1,
    "VerificaEncodeMovkP1": 1,
    "VerificaEncodeMovkP2": 1,
    "VerificaEncodeRetP1": 1,
    "VerificaEncodeCatalogoOltreExit42": 1,
}


def _load_interprete():
    spec = importlib.util.spec_from_file_location("seed_interprete", INTERPRETE)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"impossibile caricare {INTERPRETE}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["seed_interprete"] = mod
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    for p in (INTERPRETE, SEED):
        if not p.is_file():
            print(f"FAIL: manca {p}", file=sys.stderr)
            return 2

    print(
        "prova-taleas-catalogo — oracolo host (NON prodotto; catalogo oltre exit42)"
    )
    si = _load_interprete()
    prog = si.load_seed(SEED)
    interp = si.Interpreter(prog)
    err = 0
    for nome, want in ATTESI.items():
        got = interp.call(nome, [])
        ok = got == want
        stato = "OK " if ok else "FAIL"
        print(f"{stato} {nome}() → {got} (atteso {want})")
        if not ok:
            err = 1

    # Invariante: TaleasExit42 resta il golden exit42 (nessun bump C2 laterale).
    golden = (ROOT / "docs" / "normativa" / "vettori" / "exit42.talo.bin").read_bytes()
    talo = si.elenco_to_bytes(interp.call("TaleasExit42", []))
    if talo != golden:
        print(
            "FAIL TaleasExit42() ≠ exit42.talo.bin (regressione profilo 42)",
            file=sys.stderr,
        )
        err = 1
    else:
        print(f"OK  TaleasExit42() invariato ({len(talo)} byte ≡ golden)")

    if err == 0:
        print("prova-taleas-catalogo OK")
    return err


if __name__ == "__main__":
    sys.exit(main())

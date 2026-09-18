#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""
prova-talec-catena-vm.py — F2b-3: seed-vm(talec) → Taleas → Taleld ≡ golden.

1) Esegue seed-vm su talec.seedbc (TalecExit42) → testo A64
2) Host: Taleas(A64) → TALO; Taleld(TALO) → Mach-O pre
3) Confronta goldens exit42

macOS Darwin arm64. NON bump C2. NON TOOLCHAIN_READY talec completo.
"""

from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INTERPRETE = ROOT / "strumenti" / "seed-interprete.py"
TALEAS = ROOT / "src" / "seed" / "taleas.seed"
TALELD = ROOT / "src" / "seed" / "taleld.seed"
SEEDBC = ROOT / "src" / "seed" / "talec.seedbc.bin"
VM_PRE = ROOT / "src" / "bootstrap" / "nucleo" / "seed-vm.macho.pre.bin"
A64 = ROOT / "docs" / "normativa" / "vettori" / "exit42.a64.txt"
GOLDEN_TALO = ROOT / "docs" / "normativa" / "vettori" / "exit42.talo.bin"
GOLDEN_MACHO = ROOT / "docs" / "normativa" / "vettori" / "exit42.macho.pre.bin"

SEED_VM_SEEDBC = Path("/tmp/tale-seed-vm.seedbc")
SEED_VM_OUT = Path("/tmp/tale-seed-vm.out")
SEED_VM_RUN = ROOT / "build" / "seed-vm-run-talec-catena"


def _load_interprete():
    spec = importlib.util.spec_from_file_location("seed_interprete", INTERPRETE)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"impossibile caricare {INTERPRETE}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["seed_interprete"] = mod
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    print("prova-talec-catena-vm — F2b-3 (VM talec → host taleas/taleld)")
    u = f"{os.uname().sysname}-{os.uname().machine}"
    if u not in ("Darwin-arm64", "Darwin-aarch64"):
        print(f"FAIL: richiede macOS Darwin arm64 (ora {u})", file=sys.stderr)
        return 2

    for p in (INTERPRETE, TALEAS, TALELD, SEEDBC, VM_PRE, A64, GOLDEN_TALO, GOLDEN_MACHO):
        if not p.is_file():
            print(f"FAIL: manca {p}", file=sys.stderr)
            return 2

    SEED_VM_RUN.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(VM_PRE, SEED_VM_RUN)
    SEED_VM_RUN.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(SEED_VM_RUN)],
        check=True,
        capture_output=True,
    )
    shutil.copy2(SEEDBC, SEED_VM_SEEDBC)
    if SEED_VM_OUT.exists():
        SEED_VM_OUT.unlink()
    r = subprocess.run([str(SEED_VM_RUN)], capture_output=True)
    if r.returncode != 0:
        print(f"FAIL: seed-vm exit {r.returncode}", file=sys.stderr)
        return 1
    if not SEED_VM_OUT.is_file():
        print("FAIL: VM non ha scritto uscita", file=sys.stderr)
        return 1

    a64_vm = SEED_VM_OUT.read_bytes()
    want_a64 = A64.read_bytes()
    if a64_vm != want_a64:
        print("FAIL: VM(talec) ≠ exit42.a64.txt", file=sys.stderr)
        return 1
    print("OK  VM(talec.seedbc) ≡ exit42.a64.txt")

    si = _load_interprete()
    ia = si.Interpreter(si.load_seed(TALEAS))
    talo = si.elenco_to_bytes(ia.call("Taleas", [list(a64_vm)]))
    want_talo = GOLDEN_TALO.read_bytes()
    if talo != want_talo:
        print("FAIL: Taleas(VM(talec)) ≠ exit42.talo.bin", file=sys.stderr)
        return 1
    print("OK  Taleas(VM(talec)) ≡ exit42.talo.bin")

    il = si.Interpreter(si.load_seed(TALELD))
    macho = si.elenco_to_bytes(il.call("Taleld", [list(talo)]))
    want_macho = GOLDEN_MACHO.read_bytes()
    if macho != want_macho:
        print("FAIL: Taleld(…) ≠ exit42.macho.pre.bin", file=sys.stderr)
        return 1
    print("OK  Taleld(Taleas(VM(talec))) ≡ exit42.macho.pre.bin")
    print("prova-talec-catena-vm OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())

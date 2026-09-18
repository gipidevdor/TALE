#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""
prova-talec-e2e-vm.py — F2b-10: catena exit42 solo seed-vm (senza host interprete).

1) VM(talec.seedbc)              → ≡ exit42.a64.txt
2) VM(talec-talo.seedbc)         → ≡ exit42.talo.bin
3) VM(taleld-strutturato.seedbc) → ≡ exit42.macho.pre.bin
4) firma ad hoc + run            → exit 42

macOS Darwin arm64. NON bump C2. NON TOOLCHAIN_READY talec completo.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VM_PRE = ROOT / "src" / "bootstrap" / "nucleo" / "seed-vm.macho.pre.bin"
SEEDBC_TALEC = ROOT / "src" / "seed" / "talec.seedbc.bin"
SEEDBC_TALO = ROOT / "src" / "seed" / "talec-talo.seedbc.bin"
SEEDBC_TALELD = ROOT / "src" / "seed" / "taleld-strutturato.seedbc.bin"
GOLDEN_A64 = ROOT / "docs" / "normativa" / "vettori" / "exit42.a64.txt"
GOLDEN_TALO = ROOT / "docs" / "normativa" / "vettori" / "exit42.talo.bin"
GOLDEN_MACHO = ROOT / "docs" / "normativa" / "vettori" / "exit42.macho.pre.bin"

SEED_VM_SEEDBC = Path("/tmp/tale-seed-vm.seedbc")
SEED_VM_OUT = Path("/tmp/tale-seed-vm.out")
SEED_VM_RUN = ROOT / "build" / "seed-vm-run-talec-e2e"
EXIT42_RUN = ROOT / "build" / "prova-talec-e2e-run"


def _run_vm(seedbc: Path, golden: Path, label: str) -> int:
    if SEED_VM_OUT.exists():
        SEED_VM_OUT.unlink()
    shutil.copy2(seedbc, SEED_VM_SEEDBC)
    r = subprocess.run([str(SEED_VM_RUN)], capture_output=True)
    if r.returncode != 0:
        print(f"FAIL: seed-vm exit {r.returncode} ({label})", file=sys.stderr)
        return 1
    if not SEED_VM_OUT.is_file():
        print(f"FAIL: VM non ha scritto uscita ({label})", file=sys.stderr)
        return 1
    got = SEED_VM_OUT.read_bytes()
    want = golden.read_bytes()
    if got != want:
        print(f"FAIL: VM({label}) ≠ {golden.name}", file=sys.stderr)
        return 1
    print(f"OK  VM({seedbc.name}) ≡ {golden.name}")
    return 0


def main() -> int:
    print("prova-talec-e2e-vm — F2b-10 (solo seed-vm; ≠ host interprete)")
    u = f"{os.uname().sysname}-{os.uname().machine}"
    if u not in ("Darwin-arm64", "Darwin-aarch64"):
        print(f"FAIL: richiede macOS Darwin arm64 (ora {u})", file=sys.stderr)
        return 2

    for p in (
        VM_PRE,
        SEEDBC_TALEC,
        SEEDBC_TALO,
        SEEDBC_TALELD,
        GOLDEN_A64,
        GOLDEN_TALO,
        GOLDEN_MACHO,
    ):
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

    if _run_vm(SEEDBC_TALEC, GOLDEN_A64, "talec"):
        return 1
    if _run_vm(SEEDBC_TALO, GOLDEN_TALO, "talec-talo"):
        return 1
    if _run_vm(SEEDBC_TALELD, GOLDEN_MACHO, "taleld-strutturato"):
        return 1

    # Firma + run sul Mach-O prodotto dalla VM (copia da golden-equivalente out).
    macho = SEED_VM_OUT.read_bytes()
    if macho != GOLDEN_MACHO.read_bytes():
        print("FAIL: buffer Mach-O non ≡ golden prima del run", file=sys.stderr)
        return 1
    EXIT42_RUN.write_bytes(macho)
    EXIT42_RUN.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(EXIT42_RUN)],
        check=True,
        capture_output=True,
    )
    r = subprocess.run([str(EXIT42_RUN)], capture_output=True)
    if r.returncode != 42:
        print(f"FAIL: eseguibile exit {r.returncode} ≠ 42", file=sys.stderr)
        return 1
    print("OK  firma ad hoc + run → exit 42")
    print("prova-talec-e2e-vm OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())

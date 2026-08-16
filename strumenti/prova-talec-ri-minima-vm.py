#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Esegue sulla macchina di fondazione il percorso RIM1 candidato."""
from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VM_PRE = ROOT / "src/bootstrap/nucleo/seed-vm.macho.pre.bin"
SEEDBC_RI = ROOT / "src/seed/talec-ri-minima.seedbc.bin"
SEEDBC_E2E = ROOT / "src/seed/talec-ri-minima-e2e.seedbc.bin"
ANTERIORE = ROOT / "src/seed/talec-funzioni-frontend.seed"
POSTERIORE = ROOT / "src/seed/talec-funzioni.seed"
INTERPRETE = ROOT / "strumenti/seed-interprete.py"
VM_INPUT = Path("/tmp/tale-seed-vm.seedbc")
VM_OUTPUT = Path("/tmp/tale-seed-vm.out")


def carica(nome: str, path: Path):
    spec = importlib.util.spec_from_file_location(nome, path)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def esegui_vm(vm: Path, programma: Path) -> bytes:
    shutil.copy2(programma, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    return VM_OUTPUT.read_bytes()


def main() -> int:
    piattaforma = f"{os.uname().sysname}-{os.uname().machine}"
    if piattaforma not in ("Darwin-arm64", "Darwin-aarch64"):
        print(f"FAIL: richiede macOS arm64, ora {piattaforma}", file=sys.stderr)
        return 2
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    vm = build / "seed-vm-run-ri-minima"
    shutil.copy2(VM_PRE, vm)
    vm.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(vm)], check=True, capture_output=True)

    si = carica("seed_ri_vm_interprete", INTERPRETE)
    programma = si.load_seed(ANTERIORE)
    posteriore = si.load_seed(POSTERIORE)
    programma.routines.update(posteriore.routines)
    riferimento = si.Interpreter(programma)

    ri_vm = esegui_vm(vm, SEEDBC_RI)
    ri_attesa = bytes(riferimento.call("TalecRiMinimaCanone", []))
    if ri_vm != ri_attesa or ri_vm[:4] != b"RIM1":
        print("FAIL: macchina e riferimento divergono sulla RIM1", file=sys.stderr)
        return 1

    macho = esegui_vm(vm, SEEDBC_E2E)
    if len(macho) != 20480 or macho[:4] != b"\xcf\xfa\xed\xfe":
        print("FAIL: percorso RIM1 non produce il Mach-O atteso", file=sys.stderr)
        return 1
    eseguibile = build / "talec-ri-minima-exit42"
    eseguibile.write_bytes(macho)
    eseguibile.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile)], check=True, capture_output=True)
    esito = subprocess.run([str(eseguibile)], check=False).returncode
    if esito != 42:
        print(f"FAIL: Mach-O tramite RIM1 termina con {esito}, atteso 42", file=sys.stderr)
        return 1

    print(f"OK  macchina di fondazione → RIM1 byte-identica ({len(ri_vm)} byte)")
    print("OK  sorgente → TALE-0 → RIM1 → TALO → Mach-O → uscita 42")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

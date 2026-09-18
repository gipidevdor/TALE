#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Esegue sulla VM Seed produzione e consumo TALI del PNT-0332."""
from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VM_PRE = ROOT / "src/bootstrap/nucleo/seed-vm.macho.pre.bin"
ARTEFATTI = (
    ("talec-interfaccia-matematica.seedbc.bin", "TalecInterfacciaLibreriaCanone"),
    ("talec-principale-da-interfaccia.seedbc.bin", "TalecPrincipaleDaInterfacciaCanone"),
    ("talec-moduli-interfaccia-e2e.seedbc.bin", "TalecModuliConInterfacciaCanone"),
)
FILES = tuple(
    ROOT / "src/seed" / nome
    for nome in (
        "talec-funzioni.seed",
        "taleld-moduli.seed",
        "talec-moduli-sorgente.seed",
        "taleld-moduli-multipli.seed",
        "talec-moduli-multipli-sorgente.seed",
        "talec-interfaccia-moduli.seed",
    )
)
INTERPRETE = ROOT / "strumenti/seed-interprete.py"
VALIDATORE = ROOT / "strumenti/verifica-talo.py"
VERIFICA_INTERFACCIA = ROOT / "strumenti/verifica-interfaccia-moduli-tale.py"
VM_INPUT = Path("/tmp/tale-seed-vm.seedbc")
VM_OUTPUT = Path("/tmp/tale-seed-vm.out")


def carica(nome: str, path: Path):
    spec = importlib.util.spec_from_file_location(nome, path)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def esegui(vm: Path, path: Path) -> bytes:
    shutil.copy2(path, VM_INPUT)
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
    vm = build / "seed-vm-run-interfaccia-moduli"
    shutil.copy2(VM_PRE, vm)
    vm.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(vm)], check=True, capture_output=True)

    si = carica("interfaccia_moduli_vm_interprete", INTERPRETE)
    vt = carica("interfaccia_moduli_vm_talo", VALIDATORE)
    vi = carica("interfaccia_moduli_vm_formato", VERIFICA_INTERFACCIA)
    programma = si.load_seed(FILES[0])
    for path in FILES[1:]:
        programma.routines.update(si.load_seed(path).routines)
    riferimento = si.Interpreter(programma)
    uscite: list[bytes] = []
    for nome, ingresso in ARTEFATTI:
        ottenuto = esegui(vm, ROOT / "src/seed" / nome)
        if ottenuto != bytes(riferimento.call(ingresso, [])):
            print(f"FAIL: VM({nome}) diversa dal riferimento Seed", file=sys.stderr)
            return 1
        uscite.append(ottenuto)
    interfaccia, principale, immagine = uscite
    if not vi.valida_oracolo(interfaccia) or len(interfaccia) != 87:
        print("FAIL: TALI prodotta dalla VM non valida", file=sys.stderr)
        return 1
    if not vt.valida_talo(principale).ok:
        print("FAIL: TALO consumatore prodotto dalla VM non valido", file=sys.stderr)
        return 1
    exe = build / "talec-interfaccia-moduli-vm-42"
    exe.write_bytes(immagine)
    exe.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
    rc = subprocess.run([str(exe)], check=False).returncode
    if rc != 42:
        print(f"FAIL: eseguibile via TALI termina {rc}, atteso 42", file=sys.stderr)
        return 1
    print(f"OK  VM(libreria) → TALI v1 ({len(interfaccia)} byte)")
    print(f"OK  VM(principale + TALI) → TALO ({len(principale)} byte)")
    print(f"OK  VM(catena TALI) → Mach-O ({len(immagine)} byte) → 42")
    print("prova-talec-interfaccia-moduli-vm OK (prodotto Seed; PNT-0332 Accettata)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

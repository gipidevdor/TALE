#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Esegue sulla VM Seed i tre ingressi sorgente candidati PNT-0330."""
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
    ("talec-modulo-libreria-sorgente.seedbc.bin", "TalecModuloLibreriaSorgenteCanone"),
    ("talec-modulo-principale-sorgente.seedbc.bin", "TalecModuloPrincipaleSorgenteCanone"),
    ("talec-moduli-sorgente-e2e.seedbc.bin", "TalecModuliSorgenteCanone"),
)
BACKEND = ROOT / "src/seed/talec-funzioni.seed"
LINKER = ROOT / "src/seed/taleld-moduli.seed"
FRONTEND = ROOT / "src/seed/talec-moduli-sorgente.seed"
INTERPRETE = ROOT / "strumenti/seed-interprete.py"
VALIDATORE = ROOT / "strumenti/verifica-talo.py"
VM_INPUT = Path("/tmp/tale-seed-vm.seedbc")
VM_OUTPUT = Path("/tmp/tale-seed-vm.out")


def carica(nome: str, path: Path):
    spec = importlib.util.spec_from_file_location(nome, path)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def esegui(vm: Path, ingresso: Path) -> bytes:
    shutil.copy2(ingresso, VM_INPUT)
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
    vm = build / "seed-vm-run-moduli-sorgente"
    shutil.copy2(VM_PRE, vm)
    vm.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(vm)], check=True, capture_output=True)

    si = carica("moduli_sorgente_vm_interprete", INTERPRETE)
    vt = carica("moduli_sorgente_vm_talo", VALIDATORE)
    programma = si.load_seed(BACKEND)
    for path in (LINKER, FRONTEND):
        programma.routines.update(si.load_seed(path).routines)
    riferimento = si.Interpreter(programma)

    uscite: list[bytes] = []
    for nome, ingresso in ARTEFATTI:
        path = ROOT / "src/seed" / nome
        ottenuto = esegui(vm, path)
        atteso = bytes(riferimento.call(ingresso, []))
        if ottenuto != atteso:
            print(f"FAIL: VM({nome}) diversa dal riferimento Seed", file=sys.stderr)
            return 1
        uscite.append(ottenuto)

    libreria, principale, immagine = uscite
    if not vt.valida_talo(libreria, richiede_inizio=False).ok or not vt.valida_talo(principale).ok:
        print("FAIL: oggetti sorgente prodotti dalla VM non validi", file=sys.stderr)
        return 1
    exe = build / "talec-moduli-sorgente-vm-42"
    exe.write_bytes(immagine)
    exe.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
    rc = subprocess.run([str(exe)], check=False).returncode
    if rc != 42:
        print(f"FAIL: eseguibile da sorgenti termina {rc}, atteso 42", file=sys.stderr)
        return 1

    print(f"OK  VM(frontend libreria) → TALO ({len(libreria)} byte)")
    print(f"OK  VM(frontend principale) → TALO esterno ({len(principale)} byte)")
    print(f"OK  VM(sorgenti separati e linker) → Mach-O ({len(immagine)} byte) → 42")
    print("prova-talec-moduli-sorgente-vm OK (prodotto Seed; PNT-0330 Bozza)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

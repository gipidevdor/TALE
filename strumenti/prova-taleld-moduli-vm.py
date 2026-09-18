#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Esegue sulla VM Seed i tre ingressi attuati secondo PNT-0329."""
from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VM_PRE = ROOT / "src/bootstrap/nucleo/seed-vm.macho.pre.bin"
SEED_LIB = ROOT / "src/seed/talec-modulo-libreria.seedbc.bin"
SEED_MAIN = ROOT / "src/seed/talec-modulo-principale.seedbc.bin"
SEED_LINK = ROOT / "src/seed/taleld-moduli.seedbc.bin"
BACKEND = ROOT / "src/seed/talec-funzioni.seed"
MODULI = ROOT / "src/seed/taleld-moduli.seed"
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
    vm = build / "seed-vm-run-moduli"
    shutil.copy2(VM_PRE, vm)
    vm.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(vm)], check=True, capture_output=True)

    si = carica("moduli_vm_interprete", INTERPRETE)
    vt = carica("moduli_vm_talo", VALIDATORE)
    programma = si.load_seed(BACKEND)
    programma.routines.update(si.load_seed(MODULI).routines)
    riferimento = si.Interpreter(programma)

    libreria = esegui(vm, SEED_LIB)
    principale = esegui(vm, SEED_MAIN)
    immagine = esegui(vm, SEED_LINK)
    if libreria != bytes(riferimento.call("TalecModuloLibreriaCanone", [])):
        print("FAIL: oggetto libreria VM diverso dal riferimento Seed", file=sys.stderr)
        return 1
    if principale != bytes(riferimento.call("TalecModuloPrincipaleCanone", [])):
        print("FAIL: oggetto principale VM diverso dal riferimento Seed", file=sys.stderr)
        return 1
    if immagine != bytes(riferimento.call("TaleldModuliCanone", [])):
        print("FAIL: Mach-O collegato VM diverso dal riferimento Seed", file=sys.stderr)
        return 1
    if not vt.valida_talo(libreria, richiede_inizio=False).ok or not vt.valida_talo(principale).ok:
        print("FAIL: oggetti TALO prodotti dalla VM non validi", file=sys.stderr)
        return 1

    exe = build / "taleld-moduli-vm-42"
    exe.write_bytes(immagine)
    exe.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
    rc = subprocess.run([str(exe)], check=False).returncode
    if rc != 42:
        print(f"FAIL: eseguibile collegato termina {rc}, atteso 42", file=sys.stderr)
        return 1

    print(f"OK  VM({SEED_LIB.name}) → TALO libreria ({len(libreria)} byte)")
    print(f"OK  VM({SEED_MAIN.name}) → TALO principale con esterno ({len(principale)} byte)")
    print(f"OK  VM({SEED_LINK.name}) → Mach-O pre-firma ({len(immagine)} byte) → 42")
    print("prova-taleld-moduli-vm OK (prodotto Seed; PNT-0329 Accettata)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

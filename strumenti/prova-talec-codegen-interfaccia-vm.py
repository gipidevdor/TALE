#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Esegue sulla VM Seed il codegen name-driven PNT-0333."""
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
    ("talec-principale-importi-invertiti.seedbc.bin", "TalecPrincipaleImportiInvertitiCanone"),
    ("talec-moduli-codegen-interfaccia.seedbc.bin", "TalecModuliCodegenInterfacciaCanone"),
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
        "talec-codegen-interfaccia.seed",
    )
)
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
    vm = build / "seed-vm-run-codegen-interfaccia"
    shutil.copy2(VM_PRE, vm)
    vm.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(vm)], check=True, capture_output=True)

    si = carica("codegen_interfaccia_vm_interprete", INTERPRETE)
    vt = carica("codegen_interfaccia_vm_talo", VALIDATORE)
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
    principale, immagine = uscite
    if not vt.valida_talo(principale).ok:
        print("FAIL: TALO name-driven prodotto dalla VM non valido", file=sys.stderr)
        return 1
    if principale[288:320] != b"\0_raddoppia\0_incrementa\0_inizio\0":
        print("FAIL: la VM non conserva l'ordine importi", file=sys.stderr)
        return 1
    exe = build / "talec-codegen-interfaccia-vm-42"
    exe.write_bytes(immagine)
    exe.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
    rc = subprocess.run([str(exe)], check=False).returncode
    if rc != 42:
        print(f"FAIL: eseguibile name-driven termina {rc}, atteso 42", file=sys.stderr)
        return 1
    print(f"OK  VM(importi invertiti) → TALO ({len(principale)} byte; rilocazioni [1,0])")
    print(f"OK  VM(linker per nome) → Mach-O ({len(immagine)} byte) → 42")
    print("prova-talec-codegen-interfaccia-vm OK (prodotto Seed; PNT-0333 Accettata)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Esegue sulla VM Seed le firme TALI attuate secondo PNT-0335."""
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
    ("talec-interfaccia-firme.seedbc.bin", "TalecInterfacciaFirmeCanone"),
    ("talec-principale-firma-nullaria.seedbc.bin", "TalecPrincipaleFirmaNullariaCanone"),
    ("talec-moduli-firma-nullaria.seedbc.bin", "TalecModuliFirmaNullariaCanone"),
)
FILES = tuple(ROOT / "src/seed" / nome for nome in (
    "talec-funzioni.seed", "taleld-moduli.seed", "talec-moduli-sorgente.seed",
    "taleld-moduli-multipli.seed", "talec-moduli-multipli-sorgente.seed",
    "talec-interfaccia-moduli.seed", "talec-codegen-interfaccia.seed",
    "talec-importi-parametrici.seed", "talec-firme-interfaccia.seed",
))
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
    shutil.copy2(path, VM_INPUT); VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    return VM_OUTPUT.read_bytes()


def main() -> int:
    piattaforma = f"{os.uname().sysname}-{os.uname().machine}"
    if piattaforma not in ("Darwin-arm64", "Darwin-aarch64"):
        print(f"FAIL: richiede macOS arm64, ora {piattaforma}", file=sys.stderr); return 2
    build = ROOT / "build"; build.mkdir(exist_ok=True)
    vm = build / "seed-vm-run-firme-interfaccia"
    shutil.copy2(VM_PRE, vm); vm.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(vm)], check=True, capture_output=True)
    si = carica("firme_interfaccia_vm_interprete", INTERPRETE)
    vt = carica("firme_interfaccia_vm_talo", VALIDATORE)
    programma = si.load_seed(FILES[0])
    for path in FILES[1:]:
        programma.routines.update(si.load_seed(path).routines)
    riferimento = si.Interpreter(programma); uscite = []
    for nome, ingresso in ARTEFATTI:
        ottenuto = esegui(vm, ROOT / "src/seed" / nome)
        if ottenuto != bytes(riferimento.call(ingresso, [])):
            print(f"FAIL: VM({nome}) diversa dal riferimento Seed", file=sys.stderr); return 1
        uscite.append(ottenuto)
    tali, principale, immagine = uscite
    if len(tali) != 108 or tali[72] != 0 or tali[74] != 0:
        print("FAIL: firma nullaria TALI prodotta dalla VM non valida", file=sys.stderr); return 1
    if len(principale) != 259 or not vt.valida_talo(principale).ok:
        print("FAIL: TALO nullario prodotto dalla VM non valido", file=sys.stderr); return 1
    exe = build / "talec-firme-interfaccia-vm-42"
    exe.write_bytes(immagine); exe.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
    rc = subprocess.run([str(exe)], check=False).returncode
    if rc != 42:
        print(f"FAIL: eseguibile nullario termina {rc}, atteso 42", file=sys.stderr); return 1
    print("OK  VM(libreria) → TALI firme miste (108 byte)")
    print("OK  VM(costante()) → TALO nullario (259 byte)")
    print(f"OK  VM(catena firme) → Mach-O ({len(immagine)} byte) → 42")
    print("prova-talec-firme-interfaccia-vm OK (prodotto Seed; PNT-0335 Accettata)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

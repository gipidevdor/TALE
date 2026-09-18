#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Esegue sulla VM Seed gli importi parametrici attuati secondo PNT-0334."""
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
    ("talec-principale-un-importo.seedbc.bin", "TalecPrincipaleUnImportoCanone"),
    ("talec-moduli-importi-parametrici.seedbc.bin", "TalecModuliImportiParametriciCanone"),
)
FILES = tuple(ROOT / "src/seed" / nome for nome in (
    "talec-funzioni.seed", "taleld-moduli.seed", "talec-moduli-sorgente.seed",
    "taleld-moduli-multipli.seed", "talec-moduli-multipli-sorgente.seed",
    "talec-interfaccia-moduli.seed", "talec-codegen-interfaccia.seed",
    "talec-importi-parametrici.seed",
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
    shutil.copy2(path, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    return VM_OUTPUT.read_bytes()


def main() -> int:
    piattaforma = f"{os.uname().sysname}-{os.uname().machine}"
    if piattaforma not in ("Darwin-arm64", "Darwin-aarch64"):
        print(f"FAIL: richiede macOS arm64, ora {piattaforma}", file=sys.stderr)
        return 2
    build = ROOT / "build"; build.mkdir(exist_ok=True)
    vm = build / "seed-vm-run-importi-parametrici"
    shutil.copy2(VM_PRE, vm); vm.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(vm)], check=True, capture_output=True)
    si = carica("importi_parametrici_vm_interprete", INTERPRETE)
    vt = carica("importi_parametrici_vm_talo", VALIDATORE)
    programma = si.load_seed(FILES[0])
    for path in FILES[1:]:
        programma.routines.update(si.load_seed(path).routines)
    riferimento = si.Interpreter(programma)
    uscite = []
    for nome, ingresso in ARTEFATTI:
        ottenuto = esegui(vm, ROOT / "src/seed" / nome)
        if ottenuto != bytes(riferimento.call(ingresso, [])):
            print(f"FAIL: VM({nome}) diversa dal riferimento Seed", file=sys.stderr); return 1
        uscite.append(ottenuto)
    principale, immagine = uscite
    if len(principale) != 261 or not vt.valida_talo(principale).ok:
        print("FAIL: TALO parametrico prodotto dalla VM non valido", file=sys.stderr); return 1
    exe = build / "talec-importi-parametrici-vm-42"
    exe.write_bytes(immagine); exe.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
    rc = subprocess.run([str(exe)], check=False).returncode
    if rc != 42:
        print(f"FAIL: eseguibile parametrico termina {rc}, atteso 42", file=sys.stderr); return 1
    print(f"OK  VM(un importo) → TALO ({len(principale)} byte)")
    print(f"OK  VM(catena parametrica) → Mach-O ({len(immagine)} byte) → 42")
    print("prova-talec-importi-parametrici-vm OK (prodotto Seed; PNT-0334 Accettata)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

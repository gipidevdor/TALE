#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Esegue sulla VM Seed gli ingressi multi-simbolo PNT-0331."""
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
    ("talec-modulo-libreria-multipla.seedbc.bin", "TalecModuloLibreriaMultiplaSorgenteCanone"),
    ("talec-modulo-principale-multiplo.seedbc.bin", "TalecModuloPrincipaleMultiploSorgenteCanone"),
    ("talec-moduli-multipli-e2e.seedbc.bin", "TalecModuliMultipliSorgenteCanone"),
)
FILES = (
    ROOT / "src/seed/talec-funzioni.seed",
    ROOT / "src/seed/taleld-moduli.seed",
    ROOT / "src/seed/talec-moduli-sorgente.seed",
    ROOT / "src/seed/taleld-moduli-multipli.seed",
    ROOT / "src/seed/talec-moduli-multipli-sorgente.seed",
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
    vm = build / "seed-vm-run-moduli-multipli"
    shutil.copy2(VM_PRE, vm)
    vm.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(vm)], check=True, capture_output=True)

    si = carica("moduli_multipli_vm_interprete", INTERPRETE)
    vt = carica("moduli_multipli_vm_talo", VALIDATORE)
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
    libreria, principale, immagine = uscite
    if not vt.valida_talo(libreria, richiede_inizio=False).ok or not vt.valida_talo(principale).ok:
        print("FAIL: TALO multi-simbolo prodotti dalla VM non validi", file=sys.stderr)
        return 1
    exe = build / "talec-moduli-multipli-vm-42"
    exe.write_bytes(immagine)
    exe.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
    rc = subprocess.run([str(exe)], check=False).returncode
    if rc != 42:
        print(f"FAIL: eseguibile multi-simbolo termina {rc}, atteso 42", file=sys.stderr)
        return 1
    print(f"OK  VM(libreria a 2 simboli) → TALO ({len(libreria)} byte)")
    print(f"OK  VM(principale a 2 rilocazioni) → TALO ({len(principale)} byte)")
    print(f"OK  VM(link multi-simbolo) → Mach-O ({len(immagine)} byte) → 42")
    print("prova-talec-moduli-multipli-vm OK (prodotto Seed; PNT-0331 Accettata)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Esegue sulla Seed VM la catena con dipendenza transitiva attuata secondo PNT-0338."""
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
    ("talec-interfaccia-matematica-transitiva.seedbc.bin", "TalecInterfacciaMatematicaTransitivaCanone"),
    ("talec-matematica-transitiva.seedbc.bin", "TalecMatematicaTransitivaCanone"),
    ("talec-principale-transitivo.seedbc.bin", "TalecPrincipaleTransitivoCanone"),
    ("talec-dipendenza-transitiva.seedbc.bin", "TalecDipendenzaTransitivaCanone"),
)
FILES = tuple(ROOT / "src/seed" / nome for nome in (
    "talec-funzioni.seed", "taleld-moduli.seed", "talec-moduli-sorgente.seed",
    "taleld-moduli-multipli.seed", "talec-moduli-multipli-sorgente.seed",
    "talec-interfaccia-moduli.seed", "talec-codegen-interfaccia.seed",
    "talec-importi-parametrici.seed", "talec-firme-interfaccia.seed",
    "talec-firme-binarie.seed", "talec-tre-moduli.seed",
    "talec-dipendenza-transitiva.seed",
))
INTERPRETE = ROOT / "strumenti/seed-interprete.py"
VM_INPUT = Path("/tmp/tale-seed-vm.seedbc")
VM_OUTPUT = Path("/tmp/tale-seed-vm.out")


def carica():
    spec = importlib.util.spec_from_file_location("dipendenza_transitiva_vm_interprete", INTERPRETE)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def prodotto(si):
    programma = si.load_seed(FILES[0])
    for path in FILES[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(programma.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate: {sorted(duplicati)}")
        programma.routines.update(aggiunta.routines)
    return si.Interpreter(programma)


def esegui(vm: Path, artefatto: Path) -> bytes:
    shutil.copyfile(artefatto, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    return VM_OUTPUT.read_bytes()


def main() -> int:
    if f"{os.uname().sysname}-{os.uname().machine}" not in ("Darwin-arm64", "Darwin-aarch64"):
        print("SKIP prova-talec-dipendenza-transitiva-vm (richiede Darwin arm64)")
        return 0
    if not VM_PRE.exists():
        print(f"FAIL: manca {VM_PRE}", file=sys.stderr)
        return 1
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    vm = build / "seed-vm-dipendenza-transitiva"
    shutil.copyfile(VM_PRE, vm)
    vm.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(vm)], check=True, capture_output=True)
    interprete = prodotto(carica())
    for nome, ingresso in ARTEFATTI:
        ottenuto = esegui(vm, ROOT / "src/seed" / nome)
        atteso = bytes(interprete.call(ingresso, []))
        if ottenuto != atteso:
            print(f"FAIL: VM diversa dall'oracolo per {nome}", file=sys.stderr)
            return 1
        print(f"OK  VM {nome} → {len(ottenuto)} byte")
    exe = build / "talec-dipendenza-transitiva-vm-42"
    exe.write_bytes(esegui(vm, ROOT / "src/seed" / ARTEFATTI[-1][0]))
    exe.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
    if subprocess.run([str(exe)], check=False).returncode != 42:
        print("FAIL: prodotto VM transitivo non termina 42", file=sys.stderr)
        return 1
    print("prova-talec-dipendenza-transitiva-vm OK (prodotto Seed; PNT-0338 Accettata)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

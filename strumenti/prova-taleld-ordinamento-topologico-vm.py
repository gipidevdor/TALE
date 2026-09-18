#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Esegue sulla Seed VM il piano topologico attuato secondo PNT-0344."""
from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VM_PRE = ROOT / "src/bootstrap/nucleo/seed-vm.macho.pre.bin"
ARTEFATTO = ROOT / "src/seed/taleld-ordinamento-topologico.seedbc.bin"
FILES = tuple(ROOT / "src/seed" / nome for nome in (
    "talec-funzioni.seed", "taleld-moduli.seed", "talec-moduli-sorgente.seed",
    "taleld-moduli-multipli.seed", "talec-moduli-multipli-sorgente.seed",
    "talec-interfaccia-moduli.seed", "talec-codegen-interfaccia.seed",
    "talec-importi-parametrici.seed", "talec-firme-interfaccia.seed",
    "talec-firme-binarie.seed", "talec-tre-moduli.seed",
    "talec-dipendenza-transitiva.seed", "talec-grafo-diamante.seed",
    "taleld-ordine-oggetti.seed", "taleld-grafo-metadati.seed",
    "taleld-ordinamento-topologico.seed",
))
INTERPRETE = ROOT / "strumenti/seed-interprete.py"
VM_INPUT = Path("/tmp/tale-seed-vm.seedbc")
VM_OUTPUT = Path("/tmp/tale-seed-vm.out")


def carica():
    spec = importlib.util.spec_from_file_location("topologico_vm_interprete", INTERPRETE)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def prodotto(si):
    programma = si.load_seed(FILES[0])
    for path in FILES[1:]:
        aggiunta = si.load_seed(path)
        programma.routines.update(aggiunta.routines)
    return si.Interpreter(programma)


def main() -> int:
    if f"{os.uname().sysname}-{os.uname().machine}" not in ("Darwin-arm64", "Darwin-aarch64"):
        print("SKIP prova-taleld-ordinamento-topologico-vm (richiede Darwin arm64)")
        return 0
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    vm = build / "seed-vm-ordinamento-topologico"
    shutil.copyfile(VM_PRE, vm)
    vm.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(vm)], check=True, capture_output=True)
    shutil.copyfile(ARTEFATTO, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    ottenuto = VM_OUTPUT.read_bytes()
    atteso = bytes(prodotto(carica()).call("TaleldGrafoTopologicoCanone", []))
    if ottenuto != atteso:
        print("FAIL: VM diversa dall'oracolo", file=sys.stderr)
        return 1
    exe = build / "taleld-ordinamento-topologico-vm-42"
    exe.write_bytes(ottenuto)
    exe.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
    if subprocess.run([str(exe)], check=False).returncode != 42:
        print("FAIL: prodotto VM non termina 42", file=sys.stderr)
        return 1
    print(f"OK  VM taleld-ordinamento-topologico.seedbc.bin → {len(ottenuto)} byte, uscita 42")
    print("prova-taleld-ordinamento-topologico-vm OK (prodotto Seed; PNT-0344 Accettata)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Esegue il produttore T0Z1 sulla macchina Seed (PNT-0365…0411 Bozze)."""
from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VM_PRE = ROOT / "src/bootstrap/nucleo/seed-vm.macho.pre.bin"
PROGRAMMA = ROOT / "src/seed/talec-tale0-semantica.seedbc.bin"
SORGENTE = ROOT / "src/seed/talec-funzioni-frontend.seed"
INTERPRETE = ROOT / "strumenti/seed-interprete.py"
EMETTITORE = ROOT / "strumenti/seed-emit-strutturato.py"
VM_INPUT = Path("/tmp/tale-seed-vm.seedbc")
VM_OUTPUT = Path("/tmp/tale-seed-vm.out")


def carica(nome: str, percorso: Path):
    specifica = importlib.util.spec_from_file_location(nome, percorso)
    assert specifica and specifica.loader
    modulo = importlib.util.module_from_spec(specifica)
    sys.modules[nome] = modulo
    specifica.loader.exec_module(modulo)
    return modulo


def main() -> int:
    piattaforma = f"{os.uname().sysname}-{os.uname().machine}"
    if piattaforma not in ("Darwin-arm64", "Darwin-aarch64"):
        print(f"FAIL: richiede macOS arm64, ora {piattaforma}", file=sys.stderr)
        return 2
    emettitore = carica("emettitore_tale0_semantica", EMETTITORE)
    ricostruito = emettitore.emit_talec_tale0_semantica(write=False, verbose=False)
    if ricostruito != PROGRAMMA.read_bytes():
        print("FAIL: seedbc T0Z1 non riproducibile", file=sys.stderr)
        return 1
    seed = carica("interprete_tale0_semantica_vm", INTERPRETE)
    riferimento = seed.Interpreter(seed.load_seed(SORGENTE))
    atteso = bytes(riferimento.call("TalecTale0SemanticaCanone", []))

    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    vm = build / "seed-vm-run-tale0-semantica"
    shutil.copy2(VM_PRE, vm)
    vm.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(vm)], check=True, capture_output=True)
    shutil.copy2(PROGRAMMA, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    ottenuto = VM_OUTPUT.read_bytes()
    if ottenuto != atteso or ottenuto[:4] != b"T0Z1":
        print("FAIL: macchina Seed e riferimento divergono su T0Z1", file=sys.stderr)
        return 1
    if len(ottenuto) != int.from_bytes(ottenuto[6:10], "little"):
        print("FAIL: dimensione T0Z1 prodotta dalla macchina incoerente", file=sys.stderr)
        return 1
    print(f"OK  macchina Seed → T0Z1 byte-identica ({len(ottenuto)} byte)")
    print(f"OK  artefatto seedbc riproducibile ({len(ricostruito)} byte)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

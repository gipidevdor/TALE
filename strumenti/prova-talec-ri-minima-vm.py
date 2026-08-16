#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Esegue sulla macchina di fondazione il percorso RIM1 candidato."""
from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VM_PRE = ROOT / "src/bootstrap/nucleo/seed-vm.macho.pre.bin"
SEEDBC_RI = ROOT / "src/seed/talec-ri-minima.seedbc.bin"
SEEDBC_E2E = ROOT / "src/seed/talec-ri-minima-e2e.seedbc.bin"
SEEDBC_BACKEND_E2E = ROOT / "src/seed/talec-ri-minima-backend-e2e.seedbc.bin"
ANTERIORE = ROOT / "src/seed/talec-funzioni-frontend.seed"
POSTERIORE = ROOT / "src/seed/talec-funzioni.seed"
INTERPRETE = ROOT / "strumenti/seed-interprete.py"
EMETTITORE = ROOT / "strumenti/seed-emit-strutturato.py"
VM_INPUT = Path("/tmp/tale-seed-vm.seedbc")
VM_OUTPUT = Path("/tmp/tale-seed-vm.out")


def carica(nome: str, path: Path):
    spec = importlib.util.spec_from_file_location(nome, path)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def esegui_vm(vm: Path, programma: Path) -> bytes:
    shutil.copy2(programma, VM_INPUT)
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
    vm = build / "seed-vm-run-ri-minima"
    shutil.copy2(VM_PRE, vm)
    vm.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(vm)], check=True, capture_output=True)

    si = carica("seed_ri_vm_interprete", INTERPRETE)
    programma = si.load_seed(ANTERIORE)
    posteriore = si.load_seed(POSTERIORE)
    programma.routines.update(posteriore.routines)
    riferimento = si.Interpreter(programma)

    ri_vm = esegui_vm(vm, SEEDBC_RI)
    ri_attesa = bytes(riferimento.call("TalecRiMinimaCanone", []))
    if ri_vm != ri_attesa or ri_vm[:4] != b"RIM1":
        print("FAIL: macchina e riferimento divergono sulla RIM1", file=sys.stderr)
        return 1
    emettitore = carica("seed_ri_vm_emettitore", EMETTITORE)
    programma_posteriore = build / "talec-ri-minima-posteriore-input.seedbc"
    involucro = emettitore.emit_talec_ri_minima_backend_e2e(
        write=False, verbose=False, input_ri=ri_vm
    )
    programma_posteriore.write_bytes(involucro)
    if involucro != SEEDBC_BACKEND_E2E.read_bytes():
        print("FAIL: ingresso RIM1 esterno non riproduce l'artefatto canonico", file=sys.stderr)
        return 1

    macho = esegui_vm(vm, programma_posteriore)
    if len(macho) != 20480 or macho[:4] != b"\xcf\xfa\xed\xfe":
        print("FAIL: lo stadio posteriore RIM1 non produce il Mach-O atteso", file=sys.stderr)
        return 1
    macho_monolitico = esegui_vm(vm, SEEDBC_E2E)
    if macho != macho_monolitico:
        print("FAIL: prodotto separato e prodotto monolitico divergono", file=sys.stderr)
        return 1

    corrotti = (
        (b"", 0),
        (bytes((0,)) + ri_vm[1:], 0),
        (ri_vm[:-1], len(ri_vm) - 1),
        (ri_vm + b"\0", len(ri_vm)),
    )
    for indice, (ri_ostile, posizione_attesa) in enumerate(corrotti):
        ostile = build / f"talec-ri-minima-posteriore-ostile-{indice}.seedbc"
        ostile.write_bytes(
            emettitore.emit_talec_ri_minima_backend_e2e(
                write=False, verbose=False, input_ri=ri_ostile
            )
        )
        diagnostica = esegui_vm(vm, ostile)
        if (
            diagnostica[:6] != b"TRD1\x19\x00"
            or diagnostica[6:31] != b"TALE-E-TALEC-RI-FORMA-001"
            or len(diagnostica) != 35
            or int.from_bytes(diagnostica[31:35], "little") != posizione_attesa
        ):
            print(f"FAIL: diagnostica RIM1 esterna inattesa, caso {indice}", file=sys.stderr)
            return 1
    eseguibile = build / "talec-ri-minima-exit42"
    eseguibile.write_bytes(macho)
    eseguibile.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile)], check=True, capture_output=True)
    esito = subprocess.run([str(eseguibile)], check=False).returncode
    if esito != 42:
        print(f"FAIL: Mach-O tramite RIM1 termina con {esito}, atteso 42", file=sys.stderr)
        return 1

    print(f"OK  macchina di fondazione → RIM1 byte-identica ({len(ri_vm)} byte)")
    print("OK  ingresso RIM1 esterno → parte posteriore byte-identica al prodotto monolitico")
    print("OK  quattro ingressi RIM1 esterni ostili producono diagnostiche TRD1 posizionate")
    print("OK  VistaByte con legame di lunghezza → T0W1 → RIM1 profilo 9 → TALO diretto → Mach-O → uscita 42")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

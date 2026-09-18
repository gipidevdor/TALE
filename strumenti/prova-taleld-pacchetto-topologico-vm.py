#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Esegue sulla Seed VM gli ingressi TALP topologici attuati secondo PNT-0346/0349."""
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
    ROOT / "src/seed/taleld-pacchetto-topologico-due.seedbc.bin",
    ROOT / "src/seed/taleld-pacchetto-topologico-tre.seedbc.bin",
    ROOT / "src/seed/taleld-pacchetto-topologico.seedbc.bin",
    ROOT / "src/seed/taleld-pacchetto-topologico-cinque.seedbc.bin",
)
FILES = tuple(ROOT / "src/seed" / nome for nome in (
    "talec-funzioni.seed", "taleld-moduli.seed", "talec-moduli-sorgente.seed",
    "taleld-moduli-multipli.seed", "talec-moduli-multipli-sorgente.seed",
    "talec-interfaccia-moduli.seed", "talec-codegen-interfaccia.seed",
    "talec-importi-parametrici.seed", "talec-firme-interfaccia.seed",
    "talec-firme-binarie.seed", "talec-tre-moduli.seed",
    "talec-dipendenza-transitiva.seed", "talec-grafo-diamante.seed",
    "talec-grafo-cinque.seed",
    "taleld-ordine-oggetti.seed", "taleld-pacchetto-oggetti.seed",
    "taleld-pacchetto-parametrico.seed", "taleld-grafo-metadati.seed",
    "taleld-ordinamento-topologico.seed", "taleld-piano-parametrico.seed",
    "taleld-emissione-generale.seed",
    "taleld-pacchetto-topologico.seed",
))


def carica():
    path = ROOT / "strumenti/seed-interprete.py"
    spec = importlib.util.spec_from_file_location("pacchetto_topologico_vm_interprete", path)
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
        print("SKIP prova-taleld-pacchetto-topologico-vm (richiede Darwin arm64)")
        return 0
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    vm = build / "seed-vm-pacchetto-topologico"
    shutil.copyfile(VM_PRE, vm)
    vm.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(vm)], check=True, capture_output=True)
    ingresso = Path("/tmp/tale-seed-vm.seedbc")
    uscita = Path("/tmp/tale-seed-vm.out")
    interprete = prodotto(carica())
    routines = (
        "TaleldPacchettoTopologicoDueCanone",
        "TaleldPacchettoTopologicoTreCanone",
        "TaleldPacchettoTopologicoCanone",
        "TaleldPacchettoTopologicoCinqueCanone",
    )
    for indice, (artefatto, routine) in enumerate(zip(ARTEFATTI, routines, strict=True), 2):
        shutil.copyfile(artefatto, ingresso)
        uscita.unlink(missing_ok=True)
        subprocess.run([str(vm)], check=True)
        ottenuto = uscita.read_bytes()
        atteso = bytes(interprete.call(routine, []))
        if ottenuto != atteso or len(ottenuto) != 20480:
            print(f"FAIL: VM diversa dall'oracolo TALP topologico N={indice}", file=sys.stderr)
            return 1
        exe = build / f"taleld-pacchetto-topologico-vm-{indice}-42"
        exe.write_bytes(ottenuto)
        exe.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
        if subprocess.run([str(exe)], check=False).returncode != 42:
            print(f"FAIL: prodotto TALP topologico N={indice} non termina 42", file=sys.stderr)
            return 1
    print("OK  VM TALP topologico N=2…5 → quattro Mach-O da 20480 byte, ciascuno con uscita 42")
    print("prova-taleld-pacchetto-topologico-vm OK (prodotto Seed; PNT-0346/0349 Accettate)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

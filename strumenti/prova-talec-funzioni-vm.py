#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Smoke prodotto del backend funzioni Seed candidato PNT-0318.

Esegue davvero i due ingressi seedbc sulla VM macchina, confronta TALO e
Mach-O con l'esecuzione di riferimento dello stesso sorgente Seed, valida
simboli e codice, firma il Mach-O prodotto e lo esegue.
"""
from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VM_PRE = ROOT / "src/bootstrap/nucleo/seed-vm.macho.pre.bin"
SEEDBC = ROOT / "src/seed/talec-funzioni.seedbc.bin"
SEEDBC_FRONTEND = ROOT / "src/seed/talec-funzioni-frontend.seedbc.bin"
SEEDBC_E2E = ROOT / "src/seed/talec-funzioni-e2e.seedbc.bin"
SEEDBC_MACHO = ROOT / "src/seed/talec-funzioni-macho.seedbc.bin"
SEED = ROOT / "src/seed/talec-funzioni.seed"
SEED_FRONTEND = ROOT / "src/seed/talec-funzioni-frontend.seed"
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


def main() -> int:
    piattaforma = f"{os.uname().sysname}-{os.uname().machine}"
    if piattaforma not in ("Darwin-arm64", "Darwin-aarch64"):
        print(f"FAIL: richiede macOS arm64, ora {piattaforma}", file=sys.stderr)
        return 2
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    vm = build / "seed-vm-run-funzioni"
    shutil.copy2(VM_PRE, vm)
    vm.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(vm)], check=True, capture_output=True)
    # Prima tratta prodotto: sorgente incorporato → TALE-0 sulla VM macchina.
    shutil.copy2(SEEDBC_FRONTEND, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    tale0_vm = VM_OUTPUT.read_bytes()
    si = carica("seed_funzioni_interprete", INTERPRETE)
    frontend = si.Interpreter(si.load_seed(SEED_FRONTEND))
    tale0_attesa = bytes(frontend.call("TalecFunzioniFrontendCanone", []))
    if tale0_vm != tale0_attesa or tale0_vm[:4] != b"T0F1":
        print("FAIL: frontend VM e riferimento Seed producono TALE-0 diverse", file=sys.stderr)
        return 1

    shutil.copy2(SEEDBC, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    ottenuto = VM_OUTPUT.read_bytes()

    interprete = si.Interpreter(si.load_seed(SEED))
    atteso = bytes(interprete.call("TalecFunzioniTalo", [20, 22]))
    if ottenuto != atteso:
        print("FAIL: VM e riferimento Seed producono TALO diversi", file=sys.stderr)
        return 1
    # Il backend non incorpora l'esito: ingressi diversi cambiano il codice.
    altro = bytes(interprete.call("TalecFunzioniTalo", [19, 23]))
    if altro == atteso:
        print("FAIL: il backend non dipende dagli argomenti", file=sys.stderr)
        return 1
    # Il linker prodotto rifiuta prima dell'accesso sia ingressi troncati sia
    # oggetti completi con impronta, layout o simboli alterati.
    if interprete.call("TaleldFunzioni", [list(atteso[:64]), 64]) != []:
        print("FAIL: il linker accetta un TALO troncato", file=sys.stderr)
        return 1
    for posizione in (24, 48, 176, 249):
        corrotto = bytearray(atteso)
        corrotto[posizione] ^= 1
        if interprete.call("TaleldFunzioni", [list(corrotto), 274]) != []:
            print(f"FAIL: il linker accetta TALO corrotto a {posizione}", file=sys.stderr)
            return 1

    vt = carica("talo_funzioni_validatore", VALIDATORE)
    esito = vt.valida_talo(ottenuto)
    if not esito.ok:
        print(f"FAIL: TALO {esito.codice}: {esito.dettaglio}", file=sys.stderr)
        return 1
    codice = ottenuto[128:176]
    parole = [int.from_bytes(codice[i:i + 4], "little") for i in range(0, 48, 4)]
    if sum((p & 0xFC000000) == 0x94000000 for p in parole) != 2:
        print("FAIL: attese due istruzioni BL", file=sys.stderr)
        return 1
    if parole.count(0xD65F03C0) != 2 or 0x8B010000 not in parole:
        print("FAIL: RET/ADD mancanti", file=sys.stderr)
        return 1

    shutil.copy2(SEEDBC_MACHO, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    immagine = VM_OUTPUT.read_bytes()
    attesa_immagine = bytes(interprete.call("TalecFunzioniMachOExit42", []))
    if immagine != attesa_immagine:
        print("FAIL: Mach-O VM diverso dal riferimento Seed", file=sys.stderr)
        return 1
    exe = build / "funzioni-seed-42"
    exe.write_bytes(immagine)
    exe.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
    rc = subprocess.run([str(exe)], check=False).returncode
    if rc != 42:
        print(f"FAIL: eseguibile uscita {rc}, attesa 42", file=sys.stderr)
        return 1

    # Catena verticale unica: lo stesso seedbc parte dal testo sorgente,
    # costruisce TALE-0, genera TALO, collega e restituisce il Mach-O.
    shutil.copy2(SEEDBC_E2E, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    immagine_e2e = VM_OUTPUT.read_bytes()
    programma_e2e = si.load_seed(SEED_FRONTEND)
    programma_e2e.routines.update(si.load_seed(SEED).routines)
    riferimento_e2e = si.Interpreter(programma_e2e)
    attesa_e2e = bytes(riferimento_e2e.call("TalecFunzioniE2ECanone", []))
    if immagine_e2e != attesa_e2e:
        print("FAIL: catena E2E VM diversa dal riferimento Seed", file=sys.stderr)
        return 1
    exe_e2e = build / "funzioni-seed-e2e-42"
    exe_e2e.write_bytes(immagine_e2e)
    exe_e2e.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(exe_e2e)], check=True, capture_output=True)
    rc_e2e = subprocess.run([str(exe_e2e)], check=False).returncode
    if rc_e2e != 42:
        print(f"FAIL: catena E2E uscita {rc_e2e}, attesa 42", file=sys.stderr)
        return 1
    print(f"OK  VM({SEEDBC_FRONTEND.name}) → TALE-0 valida ({len(tale0_vm)} byte)")
    print(f"OK  VM({SEEDBC.name}) → TALO valido ({len(ottenuto)} byte)")
    print("OK  AArch64 prodotto: 2 BL, 2 RET, ADD; argomenti non costanti")
    print("OK  linker Seed: rifiuto di TALO troncato e corrotto")
    print(f"OK  VM({SEEDBC_MACHO.name}) → Mach-O pre-firma ({len(immagine)} byte)")
    print("OK  firma ad hoc + esecuzione del prodotto → 42")
    print(f"OK  VM({SEEDBC_E2E.name}) sorgente → TALE-0 → TALO → Mach-O → 42")
    print("prova-talec-funzioni-vm OK (catena funzioni interamente prodotto Seed)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

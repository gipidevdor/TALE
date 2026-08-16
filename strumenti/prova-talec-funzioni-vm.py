#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Smoke prodotto dei candidati Seed PNT-0318…0328.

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
SEEDBC_VARIABILI_FRONTEND = ROOT / "src/seed/talec-variabili-frontend.seedbc.bin"
SEEDBC_VARIABILI_E2E = ROOT / "src/seed/talec-variabili-e2e.seedbc.bin"
SEEDBC_SELEZIONE_FRONTEND = ROOT / "src/seed/talec-selezione-frontend.seedbc.bin"
SEEDBC_SELEZIONE_E2E = ROOT / "src/seed/talec-selezione-e2e.seedbc.bin"
SEEDBC_CONTROLLO_FRONTEND = ROOT / "src/seed/talec-controllo-frontend.seedbc.bin"
SEEDBC_CONTROLLO_E2E = ROOT / "src/seed/talec-controllo-e2e.seedbc.bin"
SEEDBC_ITERAZIONE_FRONTEND = ROOT / "src/seed/talec-iterazione-frontend.seedbc.bin"
SEEDBC_ITERAZIONE_E2E = ROOT / "src/seed/talec-iterazione-e2e.seedbc.bin"
SEEDBC_DATI_FRONTEND = ROOT / "src/seed/talec-dati-frontend.seedbc.bin"
SEEDBC_DATI_E2E = ROOT / "src/seed/talec-dati-e2e.seedbc.bin"
SEEDBC_AGGREGATI_FRONTEND = ROOT / "src/seed/talec-aggregati-frontend.seedbc.bin"
SEEDBC_AGGREGATI_E2E = ROOT / "src/seed/talec-aggregati-e2e.seedbc.bin"
SEEDBC_PASSAGGIO_AGGREGATI_FRONTEND = ROOT / "src/seed/talec-passaggio-aggregati-frontend.seedbc.bin"
SEEDBC_PASSAGGIO_AGGREGATI_E2E = ROOT / "src/seed/talec-passaggio-aggregati-e2e.seedbc.bin"
SEEDBC_MEMORIA_FRONTEND = ROOT / "src/seed/talec-memoria-frontend.seedbc.bin"
SEEDBC_MEMORIA_E2E = ROOT / "src/seed/talec-memoria-e2e.seedbc.bin"
SEEDBC_PRESTITI_FRONTEND = ROOT / "src/seed/talec-prestiti-frontend.seedbc.bin"
SEEDBC_PRESTITI_E2E = ROOT / "src/seed/talec-prestiti-e2e.seedbc.bin"
SEEDBC_DOPPIO_PRESTITO_FRONTEND = ROOT / "src/seed/talec-doppio-prestito-frontend.seedbc.bin"
SEEDBC_DOPPIO_PRESTITO_E2E = ROOT / "src/seed/talec-doppio-prestito-e2e.seedbc.bin"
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

    # Profilo locale candidato: il frontend emette la forma distinta T0V1.
    shutil.copy2(SEEDBC_VARIABILI_FRONTEND, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    tale0_variabili_vm = VM_OUTPUT.read_bytes()
    tale0_variabili_attesa = bytes(
        frontend.call("TalecVariabiliFrontendCanone", [])
    )
    if tale0_variabili_vm != tale0_variabili_attesa or tale0_variabili_vm[:4] != b"T0V1":
        print("FAIL: frontend variabili VM e riferimento Seed divergono", file=sys.stderr)
        return 1

    shutil.copy2(SEEDBC_SELEZIONE_FRONTEND, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    tale0_selezione_vm = VM_OUTPUT.read_bytes()
    tale0_selezione_attesa = bytes(frontend.call("TalecSelezioneFrontendCanone", []))
    if tale0_selezione_vm != tale0_selezione_attesa or tale0_selezione_vm[:4] != b"T0S1":
        print("FAIL: frontend selezione VM e riferimento Seed divergono", file=sys.stderr)
        return 1

    shutil.copy2(SEEDBC_CONTROLLO_FRONTEND, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    tale0_controllo_vm = VM_OUTPUT.read_bytes()
    tale0_controllo_attesa = bytes(frontend.call("TalecControlloFrontendCanone", []))
    if tale0_controllo_vm != tale0_controllo_attesa or tale0_controllo_vm[:4] != b"T0C1":
        print("FAIL: frontend controllo VM e riferimento Seed divergono", file=sys.stderr)
        return 1

    shutil.copy2(SEEDBC_ITERAZIONE_FRONTEND, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    tale0_iterazione_vm = VM_OUTPUT.read_bytes()
    tale0_iterazione_attesa = bytes(frontend.call("TalecIterazioneFrontendCanone", []))
    if tale0_iterazione_vm != tale0_iterazione_attesa or tale0_iterazione_vm[:4] != b"T0I1":
        print("FAIL: frontend iterazione VM e riferimento Seed divergono", file=sys.stderr)
        return 1

    shutil.copy2(SEEDBC_DATI_FRONTEND, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    tale0_dati_vm = VM_OUTPUT.read_bytes()
    tale0_dati_attesa = bytes(frontend.call("TalecDatiFrontendCanone", []))
    if tale0_dati_vm != tale0_dati_attesa or tale0_dati_vm[:4] != b"T0D1":
        print("FAIL: frontend dati VM e riferimento Seed divergono", file=sys.stderr)
        return 1

    shutil.copy2(SEEDBC_AGGREGATI_FRONTEND, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    tale0_aggregati_vm = VM_OUTPUT.read_bytes()
    tale0_aggregati_attesa = bytes(frontend.call("TalecAggregatiFrontendCanone", []))
    if tale0_aggregati_vm != tale0_aggregati_attesa or tale0_aggregati_vm[:4] != b"T0A1":
        print("FAIL: frontend aggregati VM e riferimento Seed divergono", file=sys.stderr)
        return 1

    shutil.copy2(SEEDBC_PASSAGGIO_AGGREGATI_FRONTEND, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    tale0_passaggio_vm = VM_OUTPUT.read_bytes()
    tale0_passaggio_attesa = bytes(frontend.call("TalecPassaggioAggregatiFrontendCanone", []))
    if tale0_passaggio_vm != tale0_passaggio_attesa or tale0_passaggio_vm[:4] != b"T0P1":
        print("FAIL: frontend passaggio aggregati VM e riferimento Seed divergono", file=sys.stderr)
        return 1

    shutil.copy2(SEEDBC_MEMORIA_FRONTEND, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    tale0_memoria_vm = VM_OUTPUT.read_bytes()
    tale0_memoria_attesa = bytes(frontend.call("TalecMemoriaFrontendCanone", []))
    if tale0_memoria_vm != tale0_memoria_attesa or tale0_memoria_vm[:4] != b"T0M1":
        print("FAIL: frontend memoria VM e riferimento Seed divergono", file=sys.stderr)
        return 1

    shutil.copy2(SEEDBC_PRESTITI_FRONTEND, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    tale0_prestiti_vm = VM_OUTPUT.read_bytes()
    tale0_prestiti_attesa = bytes(frontend.call("TalecPrestitiFrontendCanone", []))
    if tale0_prestiti_vm != tale0_prestiti_attesa or tale0_prestiti_vm[:4] != b"T0R1":
        print("FAIL: frontend prestiti VM e riferimento Seed divergono", file=sys.stderr)
        return 1

    shutil.copy2(SEEDBC_DOPPIO_PRESTITO_FRONTEND, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    tale0_doppio_prestito_vm = VM_OUTPUT.read_bytes()
    tale0_doppio_prestito_attesa = bytes(frontend.call("TalecDoppioPrestitoFrontendCanone", []))
    if tale0_doppio_prestito_vm != tale0_doppio_prestito_attesa or tale0_doppio_prestito_vm[:4] != b"T0B1":
        print("FAIL: frontend doppio prestito VM e riferimento Seed divergono", file=sys.stderr)
        return 1

    shutil.copy2(SEEDBC, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    ottenuto = VM_OUTPUT.read_bytes()

    interprete = si.Interpreter(si.load_seed(SEED))
    if interprete.call(
        "ValidaTale0FormaFunzioni", [list(tale0_variabili_vm), len(tale0_variabili_vm)]
    ) != 1:
        print("FAIL: backend rifiuta la forma T0V1 valida", file=sys.stderr)
        return 1
    for guasto in (tale0_variabili_vm[:12], b"T0X1" + tale0_variabili_vm[4:]):
        if interprete.call("ValidaTale0FormaFunzioni", [list(guasto), len(guasto)]) != 0:
            print("FAIL: backend accetta una forma T0V1 ostile", file=sys.stderr)
            return 1
    if interprete.call("ValidaTale0FormaFunzioni", [list(tale0_controllo_vm), len(tale0_controllo_vm)]) != 1:
        print("FAIL: backend rifiuta la forma T0C1 valida", file=sys.stderr)
        return 1
    for guasto in (tale0_controllo_vm[:12], b"T0X1" + tale0_controllo_vm[4:]):
        if interprete.call("ValidaTale0FormaFunzioni", [list(guasto), len(guasto)]) != 0:
            print("FAIL: backend accetta una forma T0C1 ostile", file=sys.stderr)
            return 1
    if interprete.call("ValidaTale0FormaFunzioni", [list(tale0_iterazione_vm), len(tale0_iterazione_vm)]) != 1:
        print("FAIL: backend rifiuta la forma T0I1 valida", file=sys.stderr)
        return 1
    for guasto in (tale0_iterazione_vm[:12], b"T0X1" + tale0_iterazione_vm[4:]):
        if interprete.call("ValidaTale0FormaFunzioni", [list(guasto), len(guasto)]) != 0:
            print("FAIL: backend accetta una forma T0I1 ostile", file=sys.stderr)
            return 1
    if interprete.call("ValidaTale0FormaFunzioni", [list(tale0_dati_vm), len(tale0_dati_vm)]) != 1:
        print("FAIL: backend rifiuta la forma T0D1 valida", file=sys.stderr)
        return 1
    for guasto in (tale0_dati_vm[:12], b"T0X1" + tale0_dati_vm[4:]):
        if interprete.call("ValidaTale0FormaFunzioni", [list(guasto), len(guasto)]) != 0:
            print("FAIL: backend accetta una forma T0D1 ostile", file=sys.stderr)
            return 1
    if interprete.call("ValidaTale0FormaFunzioni", [list(tale0_aggregati_vm), len(tale0_aggregati_vm)]) != 1:
        print("FAIL: backend rifiuta la forma T0A1 valida", file=sys.stderr)
        return 1
    tag_aggregato = tale0_aggregati_vm.index(22, 8 + int.from_bytes(tale0_aggregati_vm[6:8], "little"))
    aggregato_corrotto = bytearray(tale0_aggregati_vm)
    aggregato_corrotto[tag_aggregato + 7] = 0
    for guasto in (tale0_aggregati_vm[:12], b"T0X1" + tale0_aggregati_vm[4:], bytes(aggregato_corrotto)):
        if interprete.call("ValidaTale0FormaFunzioni", [list(guasto), len(guasto)]) != 0:
            print("FAIL: backend accetta una forma T0A1 ostile", file=sys.stderr)
            return 1
    if interprete.call("ValidaTale0FormaFunzioni", [list(tale0_passaggio_vm), len(tale0_passaggio_vm)]) != 1:
        print("FAIL: backend rifiuta la forma T0P1 valida", file=sys.stderr)
        return 1
    inizio_passaggio = 8 + int.from_bytes(tale0_passaggio_vm[6:8], "little")
    firma_scalare = bytearray(tale0_passaggio_vm)
    firma_scalare[inizio_passaggio + 7] &= 0x7F
    tag_passaggio = tale0_passaggio_vm.index(25, inizio_passaggio)
    chiamata_scalare = bytearray(tale0_passaggio_vm)
    chiamata_scalare[tag_passaggio] = 12
    for guasto in (tale0_passaggio_vm[:12], bytes(firma_scalare), bytes(chiamata_scalare)):
        if interprete.call("ValidaTale0FormaFunzioni", [list(guasto), len(guasto)]) != 0:
            print("FAIL: backend accetta una forma T0P1 ostile", file=sys.stderr)
            return 1
    if interprete.call("ValidaTale0FormaFunzioni", [list(tale0_memoria_vm), len(tale0_memoria_vm)]) != 1:
        print("FAIL: backend rifiuta la forma T0M1 valida", file=sys.stderr)
        return 1
    inizio_memoria = 8 + int.from_bytes(tale0_memoria_vm[6:8], "little")
    tag_memoria = tale0_memoria_vm.index(26, inizio_memoria)
    memoria_compatta = bytearray(tale0_memoria_vm)
    memoria_compatta[tag_memoria] = 22
    for guasto in (tale0_memoria_vm[:12], b"T0X1" + tale0_memoria_vm[4:], bytes(memoria_compatta)):
        if interprete.call("ValidaTale0FormaFunzioni", [list(guasto), len(guasto)]) != 0:
            print("FAIL: backend accetta una forma T0M1 ostile", file=sys.stderr)
            return 1
    if interprete.call("ValidaTale0FormaFunzioni", [list(tale0_prestiti_vm), len(tale0_prestiti_vm)]) != 1:
        print("FAIL: backend rifiuta la forma T0R1 valida", file=sys.stderr)
        return 1
    inizio_prestiti = 8 + int.from_bytes(tale0_prestiti_vm[6:8], "little")
    tag_prestito = tale0_prestiti_vm.index(29, inizio_prestiti)
    riferimento_ostile = bytearray(tale0_prestiti_vm)
    riferimento_ostile[tag_prestito + 1] = 255
    tag_accesso = tale0_prestiti_vm.index(31, inizio_prestiti)
    accesso_diretto = bytearray(tale0_prestiti_vm)
    accesso_diretto[tag_accesso] = 28
    for guasto in (tale0_prestiti_vm[:12], b"T0X1" + tale0_prestiti_vm[4:], bytes(riferimento_ostile), bytes(accesso_diretto)):
        if interprete.call("ValidaTale0FormaFunzioni", [list(guasto), len(guasto)]) != 0:
            print("FAIL: backend accetta una forma T0R1 ostile", file=sys.stderr)
            return 1
    if interprete.call("ValidaTale0FormaFunzioni", [list(tale0_doppio_prestito_vm), len(tale0_doppio_prestito_vm)]) != 1:
        print("FAIL: backend rifiuta la forma T0B1 valida", file=sys.stderr)
        return 1
    inizio_doppio = 8 + int.from_bytes(tale0_doppio_prestito_vm[6:8], "little")
    tag_chiamata_doppia = tale0_doppio_prestito_vm.index(25, inizio_doppio)
    prestito_duplicato = bytearray(tale0_doppio_prestito_vm)
    prestito_duplicato[tag_chiamata_doppia - 1] = prestito_duplicato[tag_chiamata_doppia - 3]
    chiamata_doppia_scalare = bytearray(tale0_doppio_prestito_vm)
    chiamata_doppia_scalare[tag_chiamata_doppia] = 12
    for guasto in (tale0_doppio_prestito_vm[:12], b"T0X1" + tale0_doppio_prestito_vm[4:], bytes(prestito_duplicato), bytes(chiamata_doppia_scalare)):
        if interprete.call("ValidaTale0FormaFunzioni", [list(guasto), len(guasto)]) != 0:
            print("FAIL: backend accetta una forma T0B1 ostile", file=sys.stderr)
            return 1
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

    # Stessa evidenza verticale per il profilo con legami locali: la VM
    # esegue il seedbc dedicato, non un risultato precalcolato dall'host.
    shutil.copy2(SEEDBC_VARIABILI_E2E, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    immagine_variabili = VM_OUTPUT.read_bytes()
    attesa_variabili = bytes(
        riferimento_e2e.call("TalecVariabiliE2ECanone", [])
    )
    if immagine_variabili != attesa_variabili:
        print("FAIL: catena variabili E2E VM diversa dal riferimento Seed", file=sys.stderr)
        return 1
    exe_variabili = build / "variabili-seed-e2e-42"
    exe_variabili.write_bytes(immagine_variabili)
    exe_variabili.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(exe_variabili)],
        check=True,
        capture_output=True,
    )
    rc_variabili = subprocess.run([str(exe_variabili)], check=False).returncode
    if rc_variabili != 42:
        print(
            f"FAIL: catena variabili E2E uscita {rc_variabili}, attesa 42",
            file=sys.stderr,
        )
        return 1

    shutil.copy2(SEEDBC_SELEZIONE_E2E, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    immagine_selezione = VM_OUTPUT.read_bytes()
    attesa_selezione = bytes(riferimento_e2e.call("TalecSelezioneE2ECanone", []))
    if immagine_selezione != attesa_selezione:
        print("FAIL: catena selezione E2E VM diversa dal riferimento Seed", file=sys.stderr)
        return 1
    exe_selezione = build / "selezione-seed-e2e-42"
    exe_selezione.write_bytes(immagine_selezione)
    exe_selezione.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(exe_selezione)], check=True, capture_output=True)
    rc_selezione = subprocess.run([str(exe_selezione)], check=False).returncode
    if rc_selezione != 42:
        print(f"FAIL: catena selezione E2E uscita {rc_selezione}, attesa 42", file=sys.stderr)
        return 1

    shutil.copy2(SEEDBC_CONTROLLO_E2E, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    immagine_controllo = VM_OUTPUT.read_bytes()
    attesa_controllo = bytes(riferimento_e2e.call("TalecControlloE2ECanone", []))
    if immagine_controllo != attesa_controllo:
        print("FAIL: catena controllo E2E VM diversa dal riferimento Seed", file=sys.stderr)
        return 1
    exe_controllo = build / "controllo-seed-e2e-42"
    exe_controllo.write_bytes(immagine_controllo)
    exe_controllo.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(exe_controllo)], check=True, capture_output=True)
    rc_controllo = subprocess.run([str(exe_controllo)], check=False).returncode
    if rc_controllo != 42:
        print(f"FAIL: catena controllo E2E uscita {rc_controllo}, attesa 42", file=sys.stderr)
        return 1
    shutil.copy2(SEEDBC_ITERAZIONE_E2E, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    immagine_iterazione = VM_OUTPUT.read_bytes()
    attesa_iterazione = bytes(riferimento_e2e.call("TalecIterazioneE2ECanone", []))
    if immagine_iterazione != attesa_iterazione:
        print("FAIL: catena iterazione E2E VM diversa dal riferimento Seed", file=sys.stderr)
        return 1
    exe_iterazione = build / "iterazione-seed-e2e-42"
    exe_iterazione.write_bytes(immagine_iterazione)
    exe_iterazione.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(exe_iterazione)], check=True, capture_output=True)
    rc_iterazione = subprocess.run([str(exe_iterazione)], check=False).returncode
    if rc_iterazione != 42:
        print(f"FAIL: catena iterazione E2E uscita {rc_iterazione}, attesa 42", file=sys.stderr)
        return 1
    shutil.copy2(SEEDBC_DATI_E2E, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    immagine_dati = VM_OUTPUT.read_bytes()
    attesa_dati = bytes(riferimento_e2e.call("TalecDatiE2ECanone", []))
    if immagine_dati != attesa_dati:
        print("FAIL: catena dati E2E VM diversa dal riferimento Seed", file=sys.stderr)
        return 1
    exe_dati = build / "dati-seed-e2e-42"
    exe_dati.write_bytes(immagine_dati)
    exe_dati.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(exe_dati)], check=True, capture_output=True)
    rc_dati = subprocess.run([str(exe_dati)], check=False).returncode
    if rc_dati != 42:
        print(f"FAIL: catena dati E2E uscita {rc_dati}, attesa 42", file=sys.stderr)
        return 1
    shutil.copy2(SEEDBC_AGGREGATI_E2E, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    immagine_aggregati = VM_OUTPUT.read_bytes()
    attesa_aggregati = bytes(riferimento_e2e.call("TalecAggregatiE2ECanone", []))
    if immagine_aggregati != attesa_aggregati:
        print("FAIL: catena aggregati E2E VM diversa dal riferimento Seed", file=sys.stderr)
        return 1
    exe_aggregati = build / "aggregati-seed-e2e-42"
    exe_aggregati.write_bytes(immagine_aggregati)
    exe_aggregati.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(exe_aggregati)], check=True, capture_output=True)
    rc_aggregati = subprocess.run([str(exe_aggregati)], check=False).returncode
    if rc_aggregati != 42:
        print(f"FAIL: catena aggregati E2E uscita {rc_aggregati}, attesa 42", file=sys.stderr)
        return 1
    shutil.copy2(SEEDBC_PASSAGGIO_AGGREGATI_E2E, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    immagine_passaggio = VM_OUTPUT.read_bytes()
    attesa_passaggio = bytes(riferimento_e2e.call("TalecPassaggioAggregatiE2ECanone", []))
    if immagine_passaggio != attesa_passaggio:
        print("FAIL: catena passaggio aggregati E2E VM diversa dal riferimento Seed", file=sys.stderr)
        return 1
    exe_passaggio = build / "passaggio-aggregati-seed-e2e-42"
    exe_passaggio.write_bytes(immagine_passaggio)
    exe_passaggio.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(exe_passaggio)], check=True, capture_output=True)
    rc_passaggio = subprocess.run([str(exe_passaggio)], check=False).returncode
    if rc_passaggio != 42:
        print(f"FAIL: catena passaggio aggregati E2E uscita {rc_passaggio}, attesa 42", file=sys.stderr)
        return 1
    shutil.copy2(SEEDBC_MEMORIA_E2E, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    immagine_memoria = VM_OUTPUT.read_bytes()
    attesa_memoria = bytes(riferimento_e2e.call("TalecMemoriaE2ECanone", []))
    if immagine_memoria != attesa_memoria:
        print("FAIL: catena memoria E2E VM diversa dal riferimento Seed", file=sys.stderr)
        return 1
    exe_memoria = build / "memoria-seed-e2e-42"
    exe_memoria.write_bytes(immagine_memoria)
    exe_memoria.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(exe_memoria)], check=True, capture_output=True)
    rc_memoria = subprocess.run([str(exe_memoria)], check=False).returncode
    if rc_memoria != 42:
        print(f"FAIL: catena memoria E2E uscita {rc_memoria}, attesa 42", file=sys.stderr)
        return 1
    shutil.copy2(SEEDBC_PRESTITI_E2E, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    immagine_prestiti = VM_OUTPUT.read_bytes()
    attesa_prestiti = bytes(riferimento_e2e.call("TalecPrestitiE2ECanone", []))
    if immagine_prestiti != attesa_prestiti:
        print("FAIL: catena prestiti E2E VM diversa dal riferimento Seed", file=sys.stderr)
        return 1
    exe_prestiti = build / "prestiti-seed-e2e-42"
    exe_prestiti.write_bytes(immagine_prestiti)
    exe_prestiti.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(exe_prestiti)], check=True, capture_output=True)
    rc_prestiti = subprocess.run([str(exe_prestiti)], check=False).returncode
    if rc_prestiti != 42:
        print(f"FAIL: catena prestiti E2E uscita {rc_prestiti}, attesa 42", file=sys.stderr)
        return 1
    shutil.copy2(SEEDBC_DOPPIO_PRESTITO_E2E, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    immagine_doppio_prestito = VM_OUTPUT.read_bytes()
    attesa_doppio_prestito = bytes(riferimento_e2e.call("TalecDoppioPrestitoE2ECanone", []))
    if immagine_doppio_prestito != attesa_doppio_prestito:
        print("FAIL: catena doppio prestito E2E VM diversa dal riferimento Seed", file=sys.stderr)
        return 1
    exe_doppio_prestito = build / "doppio-prestito-seed-e2e-42"
    exe_doppio_prestito.write_bytes(immagine_doppio_prestito)
    exe_doppio_prestito.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(exe_doppio_prestito)], check=True, capture_output=True)
    rc_doppio_prestito = subprocess.run([str(exe_doppio_prestito)], check=False).returncode
    if rc_doppio_prestito != 42:
        print(f"FAIL: catena doppio prestito E2E uscita {rc_doppio_prestito}, attesa 42", file=sys.stderr)
        return 1
    print(f"OK  VM({SEEDBC_FRONTEND.name}) → TALE-0 valida ({len(tale0_vm)} byte)")
    print(
        f"OK  VM({SEEDBC_VARIABILI_FRONTEND.name}) → T0V1 valida "
        f"({len(tale0_variabili_vm)} byte); ingressi ostili rifiutati"
    )
    print(f"OK  VM({SEEDBC_SELEZIONE_FRONTEND.name}) → T0S1 valida ({len(tale0_selezione_vm)} byte)")
    print(f"OK  VM({SEEDBC_CONTROLLO_FRONTEND.name}) → T0C1 valida ({len(tale0_controllo_vm)} byte)")
    print(f"OK  VM({SEEDBC_ITERAZIONE_FRONTEND.name}) → T0I1 valida ({len(tale0_iterazione_vm)} byte)")
    print(f"OK  VM({SEEDBC_DATI_FRONTEND.name}) → T0D1 valida ({len(tale0_dati_vm)} byte)")
    print(f"OK  VM({SEEDBC_AGGREGATI_FRONTEND.name}) → T0A1 valida ({len(tale0_aggregati_vm)} byte); descrittore ostile rifiutato")
    print(f"OK  VM({SEEDBC_PASSAGGIO_AGGREGATI_FRONTEND.name}) → T0P1 valida ({len(tale0_passaggio_vm)} byte); firma/chiamata ostili rifiutate")
    print(f"OK  VM({SEEDBC_MEMORIA_FRONTEND.name}) → T0M1 valida ({len(tale0_memoria_vm)} byte); tag/profilo ostili rifiutati")
    print(f"OK  VM({SEEDBC_PRESTITI_FRONTEND.name}) → T0R1 valida ({len(tale0_prestiti_vm)} byte); riferimento/accesso ostili rifiutati")
    print(f"OK  VM({SEEDBC_DOPPIO_PRESTITO_FRONTEND.name}) → T0B1 valida ({len(tale0_doppio_prestito_vm)} byte); alias/chiamata ostili rifiutati")
    print(f"OK  VM({SEEDBC.name}) → TALO valido ({len(ottenuto)} byte)")
    print("OK  AArch64 prodotto: 2 BL, 2 RET, ADD; argomenti non costanti")
    print("OK  linker Seed: rifiuto di TALO troncato e corrotto")
    print(f"OK  VM({SEEDBC_MACHO.name}) → Mach-O pre-firma ({len(immagine)} byte)")
    print("OK  firma ad hoc + esecuzione del prodotto → 42")
    print(f"OK  VM({SEEDBC_E2E.name}) sorgente → TALE-0 → TALO → Mach-O → 42")
    print(f"OK  VM({SEEDBC_VARIABILI_E2E.name}) sorgente → T0V1 → TALO → Mach-O → 42")
    print(f"OK  VM({SEEDBC_SELEZIONE_E2E.name}) sorgente → T0S1 → TALO → Mach-O → 42")
    print(f"OK  VM({SEEDBC_CONTROLLO_E2E.name}) sorgente → T0C1 → TALO → Mach-O → 42")
    print(f"OK  VM({SEEDBC_ITERAZIONE_E2E.name}) sorgente → T0I1 → TALO → Mach-O → 42")
    print(f"OK  VM({SEEDBC_DATI_E2E.name}) sorgente → T0D1 → TALO → Mach-O → 42")
    print(f"OK  VM({SEEDBC_AGGREGATI_E2E.name}) sorgente → T0A1 → TALO → Mach-O → 42")
    print(f"OK  VM({SEEDBC_PASSAGGIO_AGGREGATI_E2E.name}) sorgente → T0P1 → TALO → Mach-O → 42")
    print(f"OK  VM({SEEDBC_MEMORIA_E2E.name}) sorgente → T0M1 → TALO → Mach-O → 42")
    print(f"OK  VM({SEEDBC_PRESTITI_E2E.name}) sorgente → T0R1 → TALO → Mach-O → 42")
    print(f"OK  VM({SEEDBC_DOPPIO_PRESTITO_E2E.name}) sorgente → T0B1 → TALO → Mach-O → 42")
    print("prova-talec-funzioni-vm OK (catene candidate interamente prodotto Seed; PNT-0318…0328)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

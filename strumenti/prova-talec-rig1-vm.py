#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Esegue la catena RIG1 PNT-0366…0375 sulla macchina Seed."""
from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VM_PRE = ROOT / "src/bootstrap/nucleo/seed-vm.macho.pre.bin"
PROGRAMMA = ROOT / "src/seed/talec-rig1.seedbc.bin"
VALIDATORE = ROOT / "src/seed/talec-rig1-validatore.seedbc.bin"
BACKEND = ROOT / "src/seed/talec-rig1-backend.seedbc.bin"
LINKER = ROOT / "src/seed/taleld-rig1.seedbc.bin"
SORGENTE = ROOT / "src/seed/talec-funzioni-frontend.seed"
INTERPRETE = ROOT / "strumenti/seed-interprete.py"
EMETTITORE = ROOT / "strumenti/seed-emit-strutturato.py"
SEMANTICA = ROOT / "strumenti/verifica-nucleo-semantico-tale.py"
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
    emettitore = carica("emettitore_rig1", EMETTITORE)
    ricostruito = emettitore.emit_talec_rig1(write=False, verbose=False)
    if ricostruito != PROGRAMMA.read_bytes():
        print("FAIL: seedbc RIG1 non riproducibile", file=sys.stderr)
        return 1
    ricostruito_validatore = emettitore.emit_talec_rig1_validatore(
        write=False, verbose=False
    )
    if ricostruito_validatore != VALIDATORE.read_bytes():
        print("FAIL: seedbc validatore RIG1 non riproducibile", file=sys.stderr)
        return 1
    ricostruito_backend = emettitore.emit_talec_rig1_backend(
        write=False, verbose=False
    )
    if ricostruito_backend != BACKEND.read_bytes():
        print("FAIL: seedbc parte posteriore RIG1 non riproducibile", file=sys.stderr)
        return 1
    ricostruito_linker = emettitore.emit_taleld_rig1(
        write=False, verbose=False
    )
    if ricostruito_linker != LINKER.read_bytes():
        print("FAIL: seedbc collegatore RIG1 non riproducibile", file=sys.stderr)
        return 1
    seed = carica("interprete_rig1_vm", INTERPRETE)
    riferimento = seed.Interpreter(seed.load_seed(SORGENTE))
    atteso = bytes(riferimento.call("TalecRIG1Canone", []))

    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    vm = build / "seed-vm-run-rig1"
    shutil.copy2(VM_PRE, vm)
    vm.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(vm)], check=True, capture_output=True)
    shutil.copy2(PROGRAMMA, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    ottenuto = VM_OUTPUT.read_bytes()
    if ottenuto != atteso or ottenuto[:4] != b"RIG1":
        print("FAIL: macchina Seed e riferimento divergono su RIG1", file=sys.stderr)
        return 1
    if len(ottenuto) != int.from_bytes(ottenuto[6:10], "little"):
        print("FAIL: dimensione RIG1 prodotta dalla macchina incoerente", file=sys.stderr)
        return 1
    shutil.copy2(VALIDATORE, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    validazione = VM_OUTPUT.read_bytes()
    if validazione != b"\x01":
        print("FAIL: validatore RIG1 sulla macchina Seed", file=sys.stderr)
        return 1
    semantica = carica("semantica_rig1_vm", SEMANTICA)
    documento = semantica.decodifica_ri_binaria(atteso)
    codice, simboli = semantica.A64DaRI(documento).costruisci()
    talo_atteso = semantica.tale.crea_talo(codice, simboli)
    shutil.copy2(BACKEND, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    talo = VM_OUTPUT.read_bytes()
    if talo != talo_atteso:
        print("FAIL: parte posteriore RIG1 sulla macchina Seed", file=sys.stderr)
        return 1
    macho_atteso = semantica.tale.crea_macho(codice)
    shutil.copy2(LINKER, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    macho = VM_OUTPUT.read_bytes()
    if macho != macho_atteso:
        print("FAIL: collegatore TALO RIG1 sulla macchina Seed", file=sys.stderr)
        return 1
    eseguibile = build / "nucleo-fibonacci-55.seed.macho.run"
    eseguibile.write_bytes(macho)
    eseguibile.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(eseguibile)],
        check=True,
        capture_output=True,
    )
    esito = subprocess.run([str(eseguibile)], check=False).returncode
    if esito != 55:
        print(f"FAIL: Mach-O RIG1 termina con {esito}, atteso 55", file=sys.stderr)
        return 1
    procedure_prodotto = semantica.tale.analizza(
        semantica.VETTORE_PRODOTTO.read_text(encoding="utf-8")
    )
    ri_prodotto = semantica.abbassa_ri(procedure_prodotto)
    rig1_prodotto = semantica.codifica_ri_binaria(ri_prodotto)
    codice_prodotto, simboli_prodotto = semantica.A64DaRI(
        ri_prodotto
    ).costruisci()
    talo_prodotto_atteso = semantica.tale.crea_talo(
        codice_prodotto, simboli_prodotto
    )
    seedbc_prodotto = emettitore.emit_talec_rig1_backend(
        write=False, verbose=False, input_rig1=rig1_prodotto
    )
    VM_INPUT.write_bytes(seedbc_prodotto)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    talo_prodotto = VM_OUTPUT.read_bytes()
    if talo_prodotto != talo_prodotto_atteso:
        print("FAIL: macchina Seed e oracolo divergono sul TALO del fattoriale", file=sys.stderr)
        return 1
    seedbc_link_prodotto = emettitore.emit_taleld_rig1(
        write=False, verbose=False, input_talo=talo_prodotto
    )
    VM_INPUT.write_bytes(seedbc_link_prodotto)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    macho_prodotto = VM_OUTPUT.read_bytes()
    if macho_prodotto != semantica.tale.crea_macho(codice_prodotto):
        print("FAIL: macchina Seed e oracolo divergono sul Mach-O del fattoriale", file=sys.stderr)
        return 1
    eseguibile_prodotto = build / "nucleo-fattoriale-120.seed.macho.run"
    eseguibile_prodotto.write_bytes(macho_prodotto)
    eseguibile_prodotto.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(eseguibile_prodotto)],
        check=True,
        capture_output=True,
    )
    esito_prodotto = subprocess.run(
        [str(eseguibile_prodotto)], check=False
    ).returncode
    if esito_prodotto != 120:
        print(
            f"FAIL: Mach-O RIG1 del fattoriale termina con {esito_prodotto}, atteso 120",
            file=sys.stderr,
        )
        return 1
    procedure_unione = semantica.tale.analizza(
        semantica.VETTORE_UNIONE.read_text(encoding="utf-8")
    )
    ri_unione = semantica.abbassa_ri(procedure_unione)
    rig1_unione = semantica.codifica_ri_binaria(ri_unione)
    codice_unione, simboli_unione = semantica.A64DaRI(ri_unione).costruisci()
    talo_unione_atteso = semantica.tale.crea_talo(codice_unione, simboli_unione)
    seedbc_unione = emettitore.emit_talec_rig1_backend(
        write=False, verbose=False, input_rig1=rig1_unione
    )
    VM_INPUT.write_bytes(seedbc_unione)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    talo_unione = VM_OUTPUT.read_bytes()
    if talo_unione != talo_unione_atteso:
        print("FAIL: macchina Seed e oracolo divergono sul TALO dell'unione", file=sys.stderr)
        return 1
    seedbc_link_unione = emettitore.emit_taleld_rig1(
        write=False, verbose=False, input_talo=talo_unione
    )
    VM_INPUT.write_bytes(seedbc_link_unione)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    macho_unione = VM_OUTPUT.read_bytes()
    if macho_unione != semantica.tale.crea_macho(codice_unione):
        print("FAIL: macchina Seed e oracolo divergono sul Mach-O dell'unione", file=sys.stderr)
        return 1
    eseguibile_unione = build / "nucleo-unione-42.seed.macho.run"
    eseguibile_unione.write_bytes(macho_unione)
    eseguibile_unione.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(eseguibile_unione)],
        check=True,
        capture_output=True,
    )
    esito_unione = subprocess.run([str(eseguibile_unione)], check=False).returncode
    if esito_unione != 42:
        print(
            f"FAIL: Mach-O RIG1 dell'unione termina con {esito_unione}, atteso 42",
            file=sys.stderr,
        )
        return 1
    sorgente_prodotto_centrale = semantica.VETTORE_PRODOTTO_SEED.read_text(
        encoding="utf-8"
    )
    procedure_prodotto_sorgente = semantica.tale.analizza(
        sorgente_prodotto_centrale
    )
    ri_prodotto_sorgente = semantica.abbassa_ri(procedure_prodotto_sorgente)
    rig1_prodotto_sorgente_attesa = semantica.codifica_ri_binaria(
        ri_prodotto_sorgente
    )
    seedbc_frontend_prodotto = emettitore.emit_talec_rig1(
        write=False,
        verbose=False,
        ingresso="TalecRIG1ProdottoCentraleCanone",
    )
    VM_INPUT.write_bytes(seedbc_frontend_prodotto)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    rig1_prodotto_sorgente = VM_OUTPUT.read_bytes()
    if rig1_prodotto_sorgente != rig1_prodotto_sorgente_attesa:
        print("FAIL: parte anteriore Seed del prodotto centrale diversa dall'oracolo", file=sys.stderr)
        return 1
    codice_prodotto_sorgente, simboli_prodotto_sorgente = semantica.A64DaRI(
        ri_prodotto_sorgente
    ).costruisci()
    talo_prodotto_sorgente_atteso = semantica.tale.crea_talo(
        codice_prodotto_sorgente, simboli_prodotto_sorgente
    )
    seedbc_prodotto_sorgente = emettitore.emit_talec_rig1_backend(
        write=False, verbose=False, input_rig1=rig1_prodotto_sorgente
    )
    VM_INPUT.write_bytes(seedbc_prodotto_sorgente)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    talo_prodotto_sorgente = VM_OUTPUT.read_bytes()
    if talo_prodotto_sorgente != talo_prodotto_sorgente_atteso:
        print("FAIL: macchina Seed e oracolo divergono sul prodotto sorgente", file=sys.stderr)
        return 1
    seedbc_link_prodotto_sorgente = emettitore.emit_taleld_rig1(
        write=False, verbose=False, input_talo=talo_prodotto_sorgente
    )
    VM_INPUT.write_bytes(seedbc_link_prodotto_sorgente)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    macho_prodotto_sorgente = VM_OUTPUT.read_bytes()
    if macho_prodotto_sorgente != semantica.tale.crea_macho(codice_prodotto_sorgente):
        print("FAIL: macchina Seed e oracolo divergono sul Mach-O del prodotto sorgente", file=sys.stderr)
        return 1
    eseguibile_prodotto_sorgente = build / "nucleo-prodotto-sorgente-42.seed.macho.run"
    eseguibile_prodotto_sorgente.write_bytes(macho_prodotto_sorgente)
    eseguibile_prodotto_sorgente.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(eseguibile_prodotto_sorgente)],
        check=True,
        capture_output=True,
    )
    esito_prodotto_sorgente = subprocess.run(
        [str(eseguibile_prodotto_sorgente)], check=False
    ).returncode
    if esito_prodotto_sorgente != 42:
        print(
            f"FAIL: prodotto sorgente termina con {esito_prodotto_sorgente}, atteso 42",
            file=sys.stderr,
        )
        return 1
    sorgente_prodotto_nominato = semantica.VETTORE_PRODOTTO_NOMINATO.read_text(
        encoding="utf-8"
    )
    procedure_prodotto_nominato = semantica.tale.analizza(
        sorgente_prodotto_nominato
    )
    ri_prodotto_nominato = semantica.abbassa_ri(procedure_prodotto_nominato)
    rig1_prodotto_nominato_attesa = semantica.codifica_ri_binaria(
        ri_prodotto_nominato
    )
    seedbc_frontend_prodotto_nominato = emettitore.emit_talec_rig1(
        write=False,
        verbose=False,
        ingresso="TalecRIG1ProdottoNominatoCanone",
    )
    VM_INPUT.write_bytes(seedbc_frontend_prodotto_nominato)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    rig1_prodotto_nominato = VM_OUTPUT.read_bytes()
    if rig1_prodotto_nominato != rig1_prodotto_nominato_attesa:
        print("FAIL: parte anteriore Seed del prodotto nominato diversa dall'oracolo", file=sys.stderr)
        return 1
    codice_prodotto_nominato, simboli_prodotto_nominato = semantica.A64DaRI(
        ri_prodotto_nominato
    ).costruisci()
    talo_prodotto_nominato_atteso = semantica.tale.crea_talo(
        codice_prodotto_nominato, simboli_prodotto_nominato
    )
    seedbc_prodotto_nominato = emettitore.emit_talec_rig1_backend(
        write=False, verbose=False, input_rig1=rig1_prodotto_nominato
    )
    VM_INPUT.write_bytes(seedbc_prodotto_nominato)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    talo_prodotto_nominato = VM_OUTPUT.read_bytes()
    if talo_prodotto_nominato != talo_prodotto_nominato_atteso:
        print("FAIL: macchina Seed e oracolo divergono sul prodotto nominato", file=sys.stderr)
        return 1
    seedbc_link_prodotto_nominato = emettitore.emit_taleld_rig1(
        write=False, verbose=False, input_talo=talo_prodotto_nominato
    )
    VM_INPUT.write_bytes(seedbc_link_prodotto_nominato)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    macho_prodotto_nominato = VM_OUTPUT.read_bytes()
    if macho_prodotto_nominato != semantica.tale.crea_macho(codice_prodotto_nominato):
        print("FAIL: macchina Seed e oracolo divergono sul Mach-O del prodotto nominato", file=sys.stderr)
        return 1
    eseguibile_prodotto_nominato = build / "nucleo-prodotto-nominato-42.seed.macho.run"
    eseguibile_prodotto_nominato.write_bytes(macho_prodotto_nominato)
    eseguibile_prodotto_nominato.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(eseguibile_prodotto_nominato)],
        check=True,
        capture_output=True,
    )
    esito_prodotto_nominato = subprocess.run(
        [str(eseguibile_prodotto_nominato)], check=False
    ).returncode
    if esito_prodotto_nominato != 42:
        print(
            f"FAIL: prodotto nominato termina con {esito_prodotto_nominato}, atteso 42",
            file=sys.stderr,
        )
        return 1
    sorgente_prodotto_riusato = semantica.VETTORE_PRODOTTO_RIUSATO.read_text(
        encoding="utf-8"
    )
    procedure_prodotto_riusato = semantica.tale.analizza(
        sorgente_prodotto_riusato
    )
    ri_prodotto_riusato = semantica.abbassa_ri(procedure_prodotto_riusato)
    rig1_prodotto_riusato_attesa = semantica.codifica_ri_binaria(
        ri_prodotto_riusato
    )
    seedbc_frontend_prodotto_riusato = emettitore.emit_talec_rig1(
        write=False,
        verbose=False,
        ingresso="TalecRIG1ProdottoRiusatoCanone",
    )
    VM_INPUT.write_bytes(seedbc_frontend_prodotto_riusato)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    rig1_prodotto_riusato = VM_OUTPUT.read_bytes()
    if rig1_prodotto_riusato != rig1_prodotto_riusato_attesa:
        print("FAIL: parte anteriore Seed del prodotto riusato diversa dall'oracolo", file=sys.stderr)
        return 1
    codice_prodotto_riusato, simboli_prodotto_riusato = semantica.A64DaRI(
        ri_prodotto_riusato
    ).costruisci()
    talo_prodotto_riusato_atteso = semantica.tale.crea_talo(
        codice_prodotto_riusato, simboli_prodotto_riusato
    )
    seedbc_prodotto_riusato = emettitore.emit_talec_rig1_backend(
        write=False, verbose=False, input_rig1=rig1_prodotto_riusato
    )
    VM_INPUT.write_bytes(seedbc_prodotto_riusato)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    talo_prodotto_riusato = VM_OUTPUT.read_bytes()
    if talo_prodotto_riusato != talo_prodotto_riusato_atteso:
        print("FAIL: macchina Seed e oracolo divergono sul prodotto riusato", file=sys.stderr)
        return 1
    seedbc_link_prodotto_riusato = emettitore.emit_taleld_rig1(
        write=False, verbose=False, input_talo=talo_prodotto_riusato
    )
    VM_INPUT.write_bytes(seedbc_link_prodotto_riusato)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    macho_prodotto_riusato = VM_OUTPUT.read_bytes()
    if macho_prodotto_riusato != semantica.tale.crea_macho(codice_prodotto_riusato):
        print("FAIL: macchina Seed e oracolo divergono sul Mach-O del prodotto riusato", file=sys.stderr)
        return 1
    eseguibile_prodotto_riusato = build / "nucleo-prodotto-riusato-42.seed.macho.run"
    eseguibile_prodotto_riusato.write_bytes(macho_prodotto_riusato)
    eseguibile_prodotto_riusato.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(eseguibile_prodotto_riusato)],
        check=True,
        capture_output=True,
    )
    esito_prodotto_riusato = subprocess.run(
        [str(eseguibile_prodotto_riusato)], check=False
    ).returncode
    if esito_prodotto_riusato != 42:
        print(
            f"FAIL: prodotto riusato termina con {esito_prodotto_riusato}, atteso 42",
            file=sys.stderr,
        )
        return 1
    ri_coppia = semantica.json.loads(
        semantica.VETTORE_COPPIA_RI.read_text(encoding="utf-8")
    )
    rig1_coppia = semantica.codifica_ri_binaria(ri_coppia)
    codice_coppia, simboli_coppia = semantica.A64DaRI(ri_coppia).costruisci()
    talo_coppia_atteso = semantica.tale.crea_talo(codice_coppia, simboli_coppia)
    seedbc_coppia = emettitore.emit_talec_rig1_backend(
        write=False, verbose=False, input_rig1=rig1_coppia
    )
    VM_INPUT.write_bytes(seedbc_coppia)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    talo_coppia = VM_OUTPUT.read_bytes()
    if talo_coppia != talo_coppia_atteso:
        print("FAIL: macchina Seed e oracolo divergono sul TALO del prodotto binario", file=sys.stderr)
        return 1
    seedbc_link_coppia = emettitore.emit_taleld_rig1(
        write=False, verbose=False, input_talo=talo_coppia
    )
    VM_INPUT.write_bytes(seedbc_link_coppia)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    macho_coppia = VM_OUTPUT.read_bytes()
    if macho_coppia != semantica.tale.crea_macho(codice_coppia):
        print("FAIL: macchina Seed e oracolo divergono sul Mach-O del prodotto binario", file=sys.stderr)
        return 1
    eseguibile_coppia = build / "nucleo-prodotto-binario-42.seed.macho.run"
    eseguibile_coppia.write_bytes(macho_coppia)
    eseguibile_coppia.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(eseguibile_coppia)],
        check=True,
        capture_output=True,
    )
    esito_coppia = subprocess.run([str(eseguibile_coppia)], check=False).returncode
    if esito_coppia != 42:
        print(
            f"FAIL: Mach-O RIG1 del prodotto binario termina con {esito_coppia}, atteso 42",
            file=sys.stderr,
        )
        return 1
    ri_somma = semantica.json.loads(
        semantica.VETTORE_SOMMA_RI.read_text(encoding="utf-8")
    )
    rig1_somma = semantica.codifica_ri_binaria(ri_somma)
    codice_somma, simboli_somma = semantica.A64DaRI(ri_somma).costruisci()
    talo_somma_atteso = semantica.tale.crea_talo(codice_somma, simboli_somma)
    seedbc_somma = emettitore.emit_talec_rig1_backend(
        write=False, verbose=False, input_rig1=rig1_somma
    )
    VM_INPUT.write_bytes(seedbc_somma)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    talo_somma = VM_OUTPUT.read_bytes()
    if talo_somma != talo_somma_atteso:
        print("FAIL: macchina Seed e oracolo divergono sul TALO della somma binaria", file=sys.stderr)
        return 1
    seedbc_link_somma = emettitore.emit_taleld_rig1(
        write=False, verbose=False, input_talo=talo_somma
    )
    VM_INPUT.write_bytes(seedbc_link_somma)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    macho_somma = VM_OUTPUT.read_bytes()
    if macho_somma != semantica.tale.crea_macho(codice_somma):
        print("FAIL: macchina Seed e oracolo divergono sul Mach-O della somma binaria", file=sys.stderr)
        return 1
    eseguibile_somma = build / "nucleo-somma-binaria-42.seed.macho.run"
    eseguibile_somma.write_bytes(macho_somma)
    eseguibile_somma.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(eseguibile_somma)],
        check=True,
        capture_output=True,
    )
    esito_somma = subprocess.run([str(eseguibile_somma)], check=False).returncode
    if esito_somma != 42:
        print(
            f"FAIL: Mach-O RIG1 della somma binaria termina con {esito_somma}, atteso 42",
            file=sys.stderr,
        )
        return 1
    rig1_corrotto = bytearray(atteso)
    rig1_corrotto[0] = ord("X")
    seedbc_diagnostico = emettitore.emit_talec_rig1_backend(
        write=False, verbose=False, input_rig1=bytes(rig1_corrotto)
    )
    VM_INPUT.write_bytes(seedbc_diagnostico)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    diagnostica_rig1 = VM_OUTPUT.read_bytes()
    if diagnostica_rig1[:8] != b"TRG1\x01\x01\x1d\x00":
        print("FAIL: diagnostica RIG1 sulla macchina Seed", file=sys.stderr)
        return 1
    talo_corrotto = bytearray(talo)
    talo_corrotto[24] ^= 1
    seedbc_diagnostico = emettitore.emit_taleld_rig1(
        write=False, verbose=False, input_talo=bytes(talo_corrotto)
    )
    VM_INPUT.write_bytes(seedbc_diagnostico)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    diagnostica_talo = VM_OUTPUT.read_bytes()
    if diagnostica_talo[:8] != b"TRG1\x02\x01\x1e\x00":
        print("FAIL: diagnostica TALO sulla macchina Seed", file=sys.stderr)
        return 1
    print(f"OK  macchina Seed → RIG1 byte-identica ({len(ottenuto)} byte)")
    print(f"OK  artefatto seedbc riproducibile ({len(ricostruito)} byte)")
    print(
        "OK  validatore RIG1 sulla macchina Seed; "
        f"seedbc riproducibile ({len(ricostruito_validatore)} byte)"
    )
    print(
        f"OK  macchina Seed → AArch64/TALO byte-identico ({len(talo)} byte); "
        f"seedbc riproducibile ({len(ricostruito_backend)} byte)"
    )
    print(
        f"OK  macchina Seed TALO → Mach-O pre-firma byte-identico "
        f"({len(macho)} byte) → uscita 55; seedbc riproducibile "
        f"({len(ricostruito_linker)} byte)"
    )
    print(
        f"OK  macchina Seed: RIG1 con prodotto → TALO {len(talo_prodotto)} byte "
        "→ Mach-O → uscita 120"
    )
    print(
        f"OK  macchina Seed: valori fra blocchi → TALO {len(talo_unione)} byte "
        "→ Mach-O → uscita 42"
    )
    print(
        f"OK  macchina Seed: prodotto binario → TALO {len(talo_coppia)} byte "
        "→ Mach-O → uscita 42"
    )
    print(
        f"OK  macchina Seed: coppia TALE → T0D1 → T0Z1 → RIG1 "
        f"{len(rig1_prodotto_sorgente)} byte → TALO "
        f"{len(talo_prodotto_sorgente)} byte → Mach-O → uscita 42"
    )
    print(
        f"OK  macchina Seed: prodotto nominato TALE → T0A1 → T0Z1 → RIG1 "
        f"{len(rig1_prodotto_nominato)} byte → TALO "
        f"{len(talo_prodotto_nominato)} byte → Mach-O → uscita 42; "
        f"seedbc transitorio {len(seedbc_frontend_prodotto_nominato)} byte"
    )
    print(
        f"OK  macchina Seed: prodotto riusato TALE → legame T0Z1 diretto → RIG1 "
        f"{len(rig1_prodotto_riusato)} byte → TALO "
        f"{len(talo_prodotto_riusato)} byte → Mach-O → uscita 42; "
        f"seedbc transitorio {len(seedbc_frontend_prodotto_riusato)} byte"
    )
    print(
        f"OK  macchina Seed: somma binaria → TALO {len(talo_somma)} byte "
        "→ Mach-O → uscita 42"
    )
    print("OK  macchina Seed: diagnostiche TRG1 distinte per RIG1 e TALO")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

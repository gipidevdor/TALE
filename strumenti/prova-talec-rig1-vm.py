#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Esegue la catena RIG1 PNT-0366…0411 sulla macchina Seed."""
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
TALE0_SEMANTICA = ROOT / "strumenti/verifica-tale0-semantica-seed.py"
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
    tale0_semantica = carica("tale0_semantica_rig1_vm", TALE0_SEMANTICA)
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
    seedbc_frontend_prodotto_migrato = emettitore.emit_talec_rig1(
        write=False,
        verbose=False,
        ingresso="TalecRIG1ProdottoCentraleMigratoCanone",
    )
    if len(seedbc_frontend_prodotto) >= len(seedbc_frontend_prodotto_migrato):
        print("FAIL: il percorso diretto della coppia non riduce il seedbc", file=sys.stderr)
        return 1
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
    seedbc_frontend_prodotto_nominato_migrato = emettitore.emit_talec_rig1(
        write=False,
        verbose=False,
        ingresso="TalecRIG1ProdottoNominatoMigratoCanone",
    )
    if len(seedbc_frontend_prodotto_nominato) >= len(seedbc_frontend_prodotto_nominato_migrato):
        print("FAIL: il percorso diretto del prodotto nominato non riduce il seedbc", file=sys.stderr)
        return 1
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
    seedbc_frontend_prodotto_riusato_migrato = emettitore.emit_talec_rig1(
        write=False,
        verbose=False,
        ingresso="TalecRIG1ProdottoRiusatoMigratoCanone",
    )
    if len(seedbc_frontend_prodotto_riusato) >= len(seedbc_frontend_prodotto_riusato_migrato):
        print("FAIL: il percorso diretto del prodotto riusato non riduce il seedbc", file=sys.stderr)
        return 1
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
    sorgente_prodotto_calcolato = semantica.VETTORE_PRODOTTO_CALCOLATO.read_text(
        encoding="utf-8"
    )
    procedure_prodotto_calcolato = semantica.tale.analizza(
        sorgente_prodotto_calcolato
    )
    ri_prodotto_calcolato = semantica.abbassa_ri(procedure_prodotto_calcolato)
    rig1_prodotto_calcolato_attesa = semantica.codifica_ri_binaria(
        ri_prodotto_calcolato
    )
    seedbc_frontend_prodotto_calcolato = emettitore.emit_talec_rig1(
        write=False,
        verbose=False,
        ingresso="TalecRIG1ProdottoCalcolatoCanone",
    )
    VM_INPUT.write_bytes(seedbc_frontend_prodotto_calcolato)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    rig1_prodotto_calcolato = VM_OUTPUT.read_bytes()
    if rig1_prodotto_calcolato != rig1_prodotto_calcolato_attesa:
        print("FAIL: parte anteriore Seed del prodotto calcolato diversa dall'oracolo", file=sys.stderr)
        return 1
    codice_prodotto_calcolato, simboli_prodotto_calcolato = semantica.A64DaRI(
        ri_prodotto_calcolato
    ).costruisci()
    talo_prodotto_calcolato_atteso = semantica.tale.crea_talo(
        codice_prodotto_calcolato, simboli_prodotto_calcolato
    )
    seedbc_prodotto_calcolato = emettitore.emit_talec_rig1_backend(
        write=False, verbose=False, input_rig1=rig1_prodotto_calcolato
    )
    VM_INPUT.write_bytes(seedbc_prodotto_calcolato)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    talo_prodotto_calcolato = VM_OUTPUT.read_bytes()
    if talo_prodotto_calcolato != talo_prodotto_calcolato_atteso:
        print("FAIL: macchina Seed e oracolo divergono sul prodotto calcolato", file=sys.stderr)
        return 1
    seedbc_link_prodotto_calcolato = emettitore.emit_taleld_rig1(
        write=False, verbose=False, input_talo=talo_prodotto_calcolato
    )
    VM_INPUT.write_bytes(seedbc_link_prodotto_calcolato)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    macho_prodotto_calcolato = VM_OUTPUT.read_bytes()
    if macho_prodotto_calcolato != semantica.tale.crea_macho(codice_prodotto_calcolato):
        print("FAIL: macchina Seed e oracolo divergono sul Mach-O del prodotto calcolato", file=sys.stderr)
        return 1
    eseguibile_prodotto_calcolato = build / "nucleo-prodotto-calcolato-42.seed.macho.run"
    eseguibile_prodotto_calcolato.write_bytes(macho_prodotto_calcolato)
    eseguibile_prodotto_calcolato.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(eseguibile_prodotto_calcolato)],
        check=True,
        capture_output=True,
    )
    esito_prodotto_calcolato = subprocess.run(
        [str(eseguibile_prodotto_calcolato)], check=False
    ).returncode
    if esito_prodotto_calcolato != 42:
        print(
            f"FAIL: prodotto calcolato termina con {esito_prodotto_calcolato}, atteso 42",
            file=sys.stderr,
        )
        return 1
    sorgente_prodotto_con_legame = semantica.VETTORE_PRODOTTO_CON_LEGAME.read_text(
        encoding="utf-8"
    )
    procedure_prodotto_con_legame = semantica.tale.analizza(
        sorgente_prodotto_con_legame
    )
    ri_prodotto_con_legame = semantica.abbassa_ri(procedure_prodotto_con_legame)
    rig1_prodotto_con_legame_attesa = semantica.codifica_ri_binaria(
        ri_prodotto_con_legame
    )
    seedbc_frontend_prodotto_con_legame = emettitore.emit_talec_rig1(
        write=False,
        verbose=False,
        ingresso="TalecRIG1ProdottoConLegameCanone",
    )
    VM_INPUT.write_bytes(seedbc_frontend_prodotto_con_legame)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    rig1_prodotto_con_legame = VM_OUTPUT.read_bytes()
    if rig1_prodotto_con_legame != rig1_prodotto_con_legame_attesa:
        print("FAIL: parte anteriore Seed del prodotto con legame diversa dall'oracolo", file=sys.stderr)
        return 1
    codice_prodotto_con_legame, simboli_prodotto_con_legame = semantica.A64DaRI(
        ri_prodotto_con_legame
    ).costruisci()
    talo_prodotto_con_legame_atteso = semantica.tale.crea_talo(
        codice_prodotto_con_legame, simboli_prodotto_con_legame
    )
    seedbc_prodotto_con_legame = emettitore.emit_talec_rig1_backend(
        write=False, verbose=False, input_rig1=rig1_prodotto_con_legame
    )
    VM_INPUT.write_bytes(seedbc_prodotto_con_legame)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    talo_prodotto_con_legame = VM_OUTPUT.read_bytes()
    if talo_prodotto_con_legame != talo_prodotto_con_legame_atteso:
        print("FAIL: macchina Seed e oracolo divergono sul prodotto con legame", file=sys.stderr)
        return 1
    seedbc_link_prodotto_con_legame = emettitore.emit_taleld_rig1(
        write=False, verbose=False, input_talo=talo_prodotto_con_legame
    )
    VM_INPUT.write_bytes(seedbc_link_prodotto_con_legame)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    macho_prodotto_con_legame = VM_OUTPUT.read_bytes()
    if macho_prodotto_con_legame != semantica.tale.crea_macho(codice_prodotto_con_legame):
        print("FAIL: macchina Seed e oracolo divergono sul Mach-O del prodotto con legame", file=sys.stderr)
        return 1
    eseguibile_prodotto_con_legame = build / "nucleo-prodotto-con-legame-42.seed.macho.run"
    eseguibile_prodotto_con_legame.write_bytes(macho_prodotto_con_legame)
    eseguibile_prodotto_con_legame.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(eseguibile_prodotto_con_legame)],
        check=True,
        capture_output=True,
    )
    esito_prodotto_con_legame = subprocess.run(
        [str(eseguibile_prodotto_con_legame)], check=False
    ).returncode
    if esito_prodotto_con_legame != 42:
        print(
            f"FAIL: prodotto con legame termina con {esito_prodotto_con_legame}, atteso 42",
            file=sys.stderr,
        )
        return 1
    sorgente_prodotto_con_due_legami = semantica.VETTORE_PRODOTTO_CON_DUE_LEGAMI.read_text(
        encoding="utf-8"
    )
    procedure_prodotto_con_due_legami = semantica.tale.analizza(
        sorgente_prodotto_con_due_legami
    )
    ri_prodotto_con_due_legami = semantica.abbassa_ri(procedure_prodotto_con_due_legami)
    rig1_prodotto_con_due_legami_attesa = semantica.codifica_ri_binaria(
        ri_prodotto_con_due_legami
    )
    seedbc_frontend_prodotto_con_due_legami = emettitore.emit_talec_rig1(
        write=False,
        verbose=False,
        ingresso="TalecRIG1ProdottoConDueLegamiCanone",
    )
    VM_INPUT.write_bytes(seedbc_frontend_prodotto_con_due_legami)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    rig1_prodotto_con_due_legami = VM_OUTPUT.read_bytes()
    if rig1_prodotto_con_due_legami != rig1_prodotto_con_due_legami_attesa:
        print("FAIL: parte anteriore Seed del prodotto con due legami diversa dall'oracolo", file=sys.stderr)
        return 1
    codice_prodotto_con_due_legami, simboli_prodotto_con_due_legami = semantica.A64DaRI(
        ri_prodotto_con_due_legami
    ).costruisci()
    talo_prodotto_con_due_legami_atteso = semantica.tale.crea_talo(
        codice_prodotto_con_due_legami, simboli_prodotto_con_due_legami
    )
    seedbc_prodotto_con_due_legami = emettitore.emit_talec_rig1_backend(
        write=False, verbose=False, input_rig1=rig1_prodotto_con_due_legami
    )
    VM_INPUT.write_bytes(seedbc_prodotto_con_due_legami)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    talo_prodotto_con_due_legami = VM_OUTPUT.read_bytes()
    if talo_prodotto_con_due_legami != talo_prodotto_con_due_legami_atteso:
        print("FAIL: macchina Seed e oracolo divergono sul prodotto con due legami", file=sys.stderr)
        return 1
    seedbc_link_prodotto_con_due_legami = emettitore.emit_taleld_rig1(
        write=False, verbose=False, input_talo=talo_prodotto_con_due_legami
    )
    VM_INPUT.write_bytes(seedbc_link_prodotto_con_due_legami)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    macho_prodotto_con_due_legami = VM_OUTPUT.read_bytes()
    if macho_prodotto_con_due_legami != semantica.tale.crea_macho(codice_prodotto_con_due_legami):
        print("FAIL: macchina Seed e oracolo divergono sul Mach-O del prodotto con due legami", file=sys.stderr)
        return 1
    eseguibile_prodotto_con_due_legami = build / "nucleo-prodotto-con-due-legami-42.seed.macho.run"
    eseguibile_prodotto_con_due_legami.write_bytes(macho_prodotto_con_due_legami)
    eseguibile_prodotto_con_due_legami.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(eseguibile_prodotto_con_due_legami)],
        check=True,
        capture_output=True,
    )
    esito_prodotto_con_due_legami = subprocess.run(
        [str(eseguibile_prodotto_con_due_legami)], check=False
    ).returncode
    if esito_prodotto_con_due_legami != 42:
        print(
            f"FAIL: prodotto con due legami termina con {esito_prodotto_con_due_legami}, atteso 42",
            file=sys.stderr,
        )
        return 1
    sorgente_prodotto_con_parametro = semantica.VETTORE_PRODOTTO_CON_PARAMETRO.read_text(
        encoding="utf-8"
    )
    procedure_prodotto_con_parametro = semantica.tale.analizza(
        sorgente_prodotto_con_parametro
    )
    ri_prodotto_con_parametro = semantica.abbassa_ri(procedure_prodotto_con_parametro)
    rig1_prodotto_con_parametro_attesa = semantica.codifica_ri_binaria(
        ri_prodotto_con_parametro
    )
    seedbc_frontend_prodotto_con_parametro = emettitore.emit_talec_rig1(
        write=False,
        verbose=False,
        ingresso="TalecRIG1ProdottoConParametroCanone",
    )
    VM_INPUT.write_bytes(seedbc_frontend_prodotto_con_parametro)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    rig1_prodotto_con_parametro = VM_OUTPUT.read_bytes()
    if rig1_prodotto_con_parametro != rig1_prodotto_con_parametro_attesa:
        print("FAIL: parte anteriore Seed del prodotto parametrico diversa dall'oracolo", file=sys.stderr)
        return 1
    codice_prodotto_con_parametro, simboli_prodotto_con_parametro = semantica.A64DaRI(
        ri_prodotto_con_parametro
    ).costruisci()
    talo_prodotto_con_parametro_atteso = semantica.tale.crea_talo(
        codice_prodotto_con_parametro, simboli_prodotto_con_parametro
    )
    seedbc_prodotto_con_parametro = emettitore.emit_talec_rig1_backend(
        write=False, verbose=False, input_rig1=rig1_prodotto_con_parametro
    )
    VM_INPUT.write_bytes(seedbc_prodotto_con_parametro)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    talo_prodotto_con_parametro = VM_OUTPUT.read_bytes()
    if talo_prodotto_con_parametro != talo_prodotto_con_parametro_atteso:
        print("FAIL: macchina Seed e oracolo divergono sul prodotto parametrico", file=sys.stderr)
        return 1
    seedbc_link_prodotto_con_parametro = emettitore.emit_taleld_rig1(
        write=False, verbose=False, input_talo=talo_prodotto_con_parametro
    )
    VM_INPUT.write_bytes(seedbc_link_prodotto_con_parametro)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    macho_prodotto_con_parametro = VM_OUTPUT.read_bytes()
    if macho_prodotto_con_parametro != semantica.tale.crea_macho(codice_prodotto_con_parametro):
        print("FAIL: macchina Seed e oracolo divergono sul Mach-O del prodotto parametrico", file=sys.stderr)
        return 1
    eseguibile_prodotto_con_parametro = build / "nucleo-prodotto-con-parametro-42.seed.macho.run"
    eseguibile_prodotto_con_parametro.write_bytes(macho_prodotto_con_parametro)
    eseguibile_prodotto_con_parametro.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(eseguibile_prodotto_con_parametro)],
        check=True,
        capture_output=True,
    )
    esito_prodotto_con_parametro = subprocess.run(
        [str(eseguibile_prodotto_con_parametro)], check=False
    ).returncode
    if esito_prodotto_con_parametro != 42:
        print(
            f"FAIL: prodotto parametrico termina con {esito_prodotto_con_parametro}, atteso 42",
            file=sys.stderr,
        )
        return 1
    sorgente_prodotto_con_due_parametri = semantica.VETTORE_PRODOTTO_CON_DUE_PARAMETRI.read_text(
        encoding="utf-8"
    )
    procedure_prodotto_con_due_parametri = semantica.tale.analizza(
        sorgente_prodotto_con_due_parametri
    )
    ri_prodotto_con_due_parametri = semantica.abbassa_ri(procedure_prodotto_con_due_parametri)
    rig1_prodotto_con_due_parametri_attesa = semantica.codifica_ri_binaria(
        ri_prodotto_con_due_parametri
    )
    seedbc_frontend_prodotto_con_due_parametri = emettitore.emit_talec_rig1(
        write=False,
        verbose=False,
        ingresso="TalecRIG1ProdottoConDueParametriCanone",
    )
    VM_INPUT.write_bytes(seedbc_frontend_prodotto_con_due_parametri)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    rig1_prodotto_con_due_parametri = VM_OUTPUT.read_bytes()
    if rig1_prodotto_con_due_parametri != rig1_prodotto_con_due_parametri_attesa:
        print("FAIL: parte anteriore Seed del prodotto con due parametri diversa dall'oracolo", file=sys.stderr)
        return 1
    codice_prodotto_con_due_parametri, simboli_prodotto_con_due_parametri = semantica.A64DaRI(
        ri_prodotto_con_due_parametri
    ).costruisci()
    talo_prodotto_con_due_parametri_atteso = semantica.tale.crea_talo(
        codice_prodotto_con_due_parametri, simboli_prodotto_con_due_parametri
    )
    seedbc_prodotto_con_due_parametri = emettitore.emit_talec_rig1_backend(
        write=False, verbose=False, input_rig1=rig1_prodotto_con_due_parametri
    )
    VM_INPUT.write_bytes(seedbc_prodotto_con_due_parametri)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    talo_prodotto_con_due_parametri = VM_OUTPUT.read_bytes()
    if talo_prodotto_con_due_parametri != talo_prodotto_con_due_parametri_atteso:
        print("FAIL: macchina Seed e oracolo divergono sul prodotto con due parametri", file=sys.stderr)
        return 1
    seedbc_link_prodotto_con_due_parametri = emettitore.emit_taleld_rig1(
        write=False, verbose=False, input_talo=talo_prodotto_con_due_parametri
    )
    VM_INPUT.write_bytes(seedbc_link_prodotto_con_due_parametri)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    macho_prodotto_con_due_parametri = VM_OUTPUT.read_bytes()
    if macho_prodotto_con_due_parametri != semantica.tale.crea_macho(codice_prodotto_con_due_parametri):
        print("FAIL: macchina Seed e oracolo divergono sul Mach-O del prodotto con due parametri", file=sys.stderr)
        return 1
    eseguibile_prodotto_con_due_parametri = build / "nucleo-prodotto-con-due-parametri-42.seed.macho.run"
    eseguibile_prodotto_con_due_parametri.write_bytes(macho_prodotto_con_due_parametri)
    eseguibile_prodotto_con_due_parametri.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(eseguibile_prodotto_con_due_parametri)],
        check=True,
        capture_output=True,
    )
    esito_prodotto_con_due_parametri = subprocess.run(
        [str(eseguibile_prodotto_con_due_parametri)], check=False
    ).returncode
    if esito_prodotto_con_due_parametri != 42:
        print(
            f"FAIL: prodotto con due parametri termina con {esito_prodotto_con_due_parametri}, atteso 42",
            file=sys.stderr,
        )
        return 1
    sorgente_prodotto_composto = semantica.VETTORE_PRODOTTO_COMPOSTO.read_text(
        encoding="utf-8"
    )
    procedure_prodotto_composto = semantica.tale.analizza(
        sorgente_prodotto_composto
    )
    ri_prodotto_composto = semantica.abbassa_ri(procedure_prodotto_composto)
    rig1_prodotto_composto_attesa = semantica.codifica_ri_binaria(
        ri_prodotto_composto
    )
    seedbc_frontend_prodotto_composto = emettitore.emit_talec_rig1(
        write=False,
        verbose=False,
        ingresso="TalecRIG1ProdottoCompostoCanone",
    )
    VM_INPUT.write_bytes(seedbc_frontend_prodotto_composto)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    rig1_prodotto_composto = VM_OUTPUT.read_bytes()
    if rig1_prodotto_composto != rig1_prodotto_composto_attesa:
        print(
            "FAIL: parte anteriore Seed del prodotto composto diversa dall'oracolo",
            file=sys.stderr,
        )
        return 1
    codice_prodotto_composto, simboli_prodotto_composto = semantica.A64DaRI(
        ri_prodotto_composto
    ).costruisci()
    talo_prodotto_composto_atteso = semantica.tale.crea_talo(
        codice_prodotto_composto, simboli_prodotto_composto
    )
    seedbc_prodotto_composto = emettitore.emit_talec_rig1_backend(
        write=False, verbose=False, input_rig1=rig1_prodotto_composto
    )
    VM_INPUT.write_bytes(seedbc_prodotto_composto)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    talo_prodotto_composto = VM_OUTPUT.read_bytes()
    if talo_prodotto_composto != talo_prodotto_composto_atteso:
        print(
            "FAIL: macchina Seed e oracolo divergono sul prodotto composto",
            file=sys.stderr,
        )
        return 1
    seedbc_link_prodotto_composto = emettitore.emit_taleld_rig1(
        write=False, verbose=False, input_talo=talo_prodotto_composto
    )
    VM_INPUT.write_bytes(seedbc_link_prodotto_composto)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    macho_prodotto_composto = VM_OUTPUT.read_bytes()
    if macho_prodotto_composto != semantica.tale.crea_macho(
        codice_prodotto_composto
    ):
        print(
            "FAIL: macchina Seed e oracolo divergono sul Mach-O del prodotto composto",
            file=sys.stderr,
        )
        return 1
    eseguibile_prodotto_composto = (
        build / "nucleo-prodotto-composto-42.seed.macho.run"
    )
    eseguibile_prodotto_composto.write_bytes(macho_prodotto_composto)
    eseguibile_prodotto_composto.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(eseguibile_prodotto_composto)],
        check=True,
        capture_output=True,
    )
    esito_prodotto_composto = subprocess.run(
        [str(eseguibile_prodotto_composto)], check=False
    ).returncode
    if esito_prodotto_composto != 42:
        print(
            f"FAIL: prodotto composto termina con {esito_prodotto_composto}, atteso 42",
            file=sys.stderr,
        )
        return 1
    sorgente_prodotto_composto_nominato = (
        semantica.VETTORE_PRODOTTO_COMPOSTO_NOMINATO.read_text(encoding="utf-8")
    )
    procedure_prodotto_composto_nominato = semantica.tale.analizza(
        sorgente_prodotto_composto_nominato
    )
    ri_prodotto_composto_nominato = semantica.abbassa_ri(
        procedure_prodotto_composto_nominato
    )
    rig1_prodotto_composto_nominato_attesa = semantica.codifica_ri_binaria(
        ri_prodotto_composto_nominato
    )
    seedbc_frontend_prodotto_composto_nominato = emettitore.emit_talec_rig1(
        write=False,
        verbose=False,
        ingresso="TalecRIG1ProdottoCompostoNominatoCanone",
    )
    VM_INPUT.write_bytes(seedbc_frontend_prodotto_composto_nominato)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    rig1_prodotto_composto_nominato = VM_OUTPUT.read_bytes()
    if rig1_prodotto_composto_nominato != rig1_prodotto_composto_nominato_attesa:
        print(
            "FAIL: parte anteriore Seed del prodotto composto nominato diversa dall'oracolo",
            file=sys.stderr,
        )
        return 1
    codice_prodotto_composto_nominato, simboli_prodotto_composto_nominato = (
        semantica.A64DaRI(ri_prodotto_composto_nominato).costruisci()
    )
    talo_prodotto_composto_nominato_atteso = semantica.tale.crea_talo(
        codice_prodotto_composto_nominato, simboli_prodotto_composto_nominato
    )
    seedbc_prodotto_composto_nominato = emettitore.emit_talec_rig1_backend(
        write=False, verbose=False, input_rig1=rig1_prodotto_composto_nominato
    )
    VM_INPUT.write_bytes(seedbc_prodotto_composto_nominato)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    talo_prodotto_composto_nominato = VM_OUTPUT.read_bytes()
    if talo_prodotto_composto_nominato != talo_prodotto_composto_nominato_atteso:
        print(
            "FAIL: macchina Seed e oracolo divergono sul prodotto composto nominato",
            file=sys.stderr,
        )
        return 1
    seedbc_link_prodotto_composto_nominato = emettitore.emit_taleld_rig1(
        write=False, verbose=False, input_talo=talo_prodotto_composto_nominato
    )
    VM_INPUT.write_bytes(seedbc_link_prodotto_composto_nominato)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    macho_prodotto_composto_nominato = VM_OUTPUT.read_bytes()
    if macho_prodotto_composto_nominato != semantica.tale.crea_macho(
        codice_prodotto_composto_nominato
    ):
        print(
            "FAIL: macchina Seed e oracolo divergono sul Mach-O del prodotto composto nominato",
            file=sys.stderr,
        )
        return 1
    eseguibile_prodotto_composto_nominato = (
        build / "nucleo-prodotto-composto-nominato-42.seed.macho.run"
    )
    eseguibile_prodotto_composto_nominato.write_bytes(macho_prodotto_composto_nominato)
    eseguibile_prodotto_composto_nominato.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(eseguibile_prodotto_composto_nominato)],
        check=True,
        capture_output=True,
    )
    esito_prodotto_composto_nominato = subprocess.run(
        [str(eseguibile_prodotto_composto_nominato)], check=False
    ).returncode
    if esito_prodotto_composto_nominato != 42:
        print(
            f"FAIL: prodotto composto nominato termina con {esito_prodotto_composto_nominato}, atteso 42",
            file=sys.stderr,
        )
        return 1
    sorgente_due_risultati_calcolati = (
        semantica.VETTORE_DUE_RISULTATI_CALCOLATI.read_text(encoding="utf-8")
    )
    procedure_due_risultati_calcolati = semantica.tale.analizza(
        sorgente_due_risultati_calcolati
    )
    ri_due_risultati_calcolati = semantica.abbassa_ri(
        procedure_due_risultati_calcolati
    )
    rig1_due_risultati_calcolati_attesa = semantica.codifica_ri_binaria(
        ri_due_risultati_calcolati
    )
    seedbc_frontend_due_risultati_calcolati = emettitore.emit_talec_rig1(
        write=False,
        verbose=False,
        ingresso="TalecRIG1DueRisultatiCalcolatiCanone",
    )
    VM_INPUT.write_bytes(seedbc_frontend_due_risultati_calcolati)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    rig1_due_risultati_calcolati = VM_OUTPUT.read_bytes()
    if rig1_due_risultati_calcolati != rig1_due_risultati_calcolati_attesa:
        print(
            "FAIL: parte anteriore Seed dei due risultati calcolati diversa dall'oracolo",
            file=sys.stderr,
        )
        return 1
    codice_due_risultati_calcolati, simboli_due_risultati_calcolati = (
        semantica.A64DaRI(ri_due_risultati_calcolati).costruisci()
    )
    talo_due_risultati_calcolati_atteso = semantica.tale.crea_talo(
        codice_due_risultati_calcolati, simboli_due_risultati_calcolati
    )
    seedbc_due_risultati_calcolati = emettitore.emit_talec_rig1_backend(
        write=False, verbose=False, input_rig1=rig1_due_risultati_calcolati
    )
    VM_INPUT.write_bytes(seedbc_due_risultati_calcolati)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    talo_due_risultati_calcolati = VM_OUTPUT.read_bytes()
    if talo_due_risultati_calcolati != talo_due_risultati_calcolati_atteso:
        print(
            "FAIL: macchina Seed e oracolo divergono sui due risultati calcolati",
            file=sys.stderr,
        )
        return 1
    seedbc_link_due_risultati_calcolati = emettitore.emit_taleld_rig1(
        write=False, verbose=False, input_talo=talo_due_risultati_calcolati
    )
    VM_INPUT.write_bytes(seedbc_link_due_risultati_calcolati)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    macho_due_risultati_calcolati = VM_OUTPUT.read_bytes()
    if macho_due_risultati_calcolati != semantica.tale.crea_macho(
        codice_due_risultati_calcolati
    ):
        print(
            "FAIL: macchina Seed e oracolo divergono sul Mach-O dei due risultati calcolati",
            file=sys.stderr,
        )
        return 1
    eseguibile_due_risultati_calcolati = (
        build / "nucleo-due-risultati-calcolati-42.seed.macho.run"
    )
    eseguibile_due_risultati_calcolati.write_bytes(macho_due_risultati_calcolati)
    eseguibile_due_risultati_calcolati.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(eseguibile_due_risultati_calcolati)],
        check=True,
        capture_output=True,
    )
    esito_due_risultati_calcolati = subprocess.run(
        [str(eseguibile_due_risultati_calcolati)], check=False
    ).returncode
    if esito_due_risultati_calcolati != 42:
        print(
            f"FAIL: due risultati calcolati terminano con {esito_due_risultati_calcolati}, atteso 42",
            file=sys.stderr,
        )
        return 1
    sorgente_due_risultati_calcolati_nominati = (
        semantica.VETTORE_DUE_RISULTATI_CALCOLATI_NOMINATI.read_text(
            encoding="utf-8"
        )
    )
    procedure_due_risultati_calcolati_nominati = semantica.tale.analizza(
        sorgente_due_risultati_calcolati_nominati
    )
    ri_due_risultati_calcolati_nominati = semantica.abbassa_ri(
        procedure_due_risultati_calcolati_nominati
    )
    rig1_due_risultati_calcolati_nominati_attesa = (
        semantica.codifica_ri_binaria(ri_due_risultati_calcolati_nominati)
    )
    seedbc_frontend_due_risultati_calcolati_nominati = emettitore.emit_talec_rig1(
        write=False,
        verbose=False,
        ingresso="TalecRIG1DueRisultatiCalcolatiNominatiCanone",
    )
    VM_INPUT.write_bytes(seedbc_frontend_due_risultati_calcolati_nominati)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    rig1_due_risultati_calcolati_nominati = VM_OUTPUT.read_bytes()
    if (
        rig1_due_risultati_calcolati_nominati
        != rig1_due_risultati_calcolati_nominati_attesa
        or rig1_due_risultati_calcolati_nominati
        != rig1_due_risultati_calcolati
    ):
        print(
            "FAIL: parte anteriore Seed dei due risultati calcolati nominati diversa dall'oracolo",
            file=sys.stderr,
        )
        return 1
    (
        codice_due_risultati_calcolati_nominati,
        simboli_due_risultati_calcolati_nominati,
    ) = semantica.A64DaRI(ri_due_risultati_calcolati_nominati).costruisci()
    talo_due_risultati_calcolati_nominati_atteso = semantica.tale.crea_talo(
        codice_due_risultati_calcolati_nominati,
        simboli_due_risultati_calcolati_nominati,
    )
    seedbc_due_risultati_calcolati_nominati = emettitore.emit_talec_rig1_backend(
        write=False,
        verbose=False,
        input_rig1=rig1_due_risultati_calcolati_nominati,
    )
    VM_INPUT.write_bytes(seedbc_due_risultati_calcolati_nominati)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    talo_due_risultati_calcolati_nominati = VM_OUTPUT.read_bytes()
    if (
        talo_due_risultati_calcolati_nominati
        != talo_due_risultati_calcolati_nominati_atteso
    ):
        print(
            "FAIL: macchina Seed e oracolo divergono sui due risultati calcolati nominati",
            file=sys.stderr,
        )
        return 1
    seedbc_link_due_risultati_calcolati_nominati = emettitore.emit_taleld_rig1(
        write=False,
        verbose=False,
        input_talo=talo_due_risultati_calcolati_nominati,
    )
    VM_INPUT.write_bytes(seedbc_link_due_risultati_calcolati_nominati)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    macho_due_risultati_calcolati_nominati = VM_OUTPUT.read_bytes()
    if macho_due_risultati_calcolati_nominati != semantica.tale.crea_macho(
        codice_due_risultati_calcolati_nominati
    ):
        print(
            "FAIL: macchina Seed e oracolo divergono sul Mach-O dei due risultati calcolati nominati",
            file=sys.stderr,
        )
        return 1
    eseguibile_due_risultati_calcolati_nominati = (
        build / "nucleo-due-risultati-calcolati-nominati-42.seed.macho.run"
    )
    eseguibile_due_risultati_calcolati_nominati.write_bytes(
        macho_due_risultati_calcolati_nominati
    )
    eseguibile_due_risultati_calcolati_nominati.chmod(0o755)
    subprocess.run(
        [
            "codesign",
            "-s",
            "-",
            "--force",
            str(eseguibile_due_risultati_calcolati_nominati),
        ],
        check=True,
        capture_output=True,
    )
    esito_due_risultati_calcolati_nominati = subprocess.run(
        [str(eseguibile_due_risultati_calcolati_nominati)], check=False
    ).returncode
    if esito_due_risultati_calcolati_nominati != 42:
        print(
            f"FAIL: due risultati calcolati nominati terminano con {esito_due_risultati_calcolati_nominati}, atteso 42",
            file=sys.stderr,
        )
        return 1
    sorgente_due_produttori_distinti = (
        semantica.VETTORE_DUE_PRODUTTORI_DISTINTI.read_text(encoding="utf-8")
    )
    procedure_due_produttori_distinti = semantica.tale.analizza(
        sorgente_due_produttori_distinti
    )
    ri_due_produttori_distinti = semantica.abbassa_ri(
        procedure_due_produttori_distinti
    )
    rig1_due_produttori_distinti_attesa = semantica.codifica_ri_binaria(
        ri_due_produttori_distinti
    )
    seedbc_frontend_due_produttori_distinti = emettitore.emit_talec_rig1(
        write=False,
        verbose=False,
        ingresso="TalecRIG1DueProduttoriDistintiNominatiCanone",
    )
    VM_INPUT.write_bytes(seedbc_frontend_due_produttori_distinti)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    rig1_due_produttori_distinti = VM_OUTPUT.read_bytes()
    if rig1_due_produttori_distinti != rig1_due_produttori_distinti_attesa:
        print(
            "FAIL: parte anteriore Seed dei due produttori distinta dall'oracolo",
            file=sys.stderr,
        )
        return 1
    codice_due_produttori_distinti, simboli_due_produttori_distinti = (
        semantica.A64DaRI(ri_due_produttori_distinti).costruisci()
    )
    talo_due_produttori_distinti_atteso = semantica.tale.crea_talo(
        codice_due_produttori_distinti,
        simboli_due_produttori_distinti,
    )
    seedbc_due_produttori_distinti = emettitore.emit_talec_rig1_backend(
        write=False,
        verbose=False,
        input_rig1=rig1_due_produttori_distinti,
    )
    VM_INPUT.write_bytes(seedbc_due_produttori_distinti)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    talo_due_produttori_distinti = VM_OUTPUT.read_bytes()
    if talo_due_produttori_distinti != talo_due_produttori_distinti_atteso:
        print(
            "FAIL: macchina Seed e oracolo divergono sui due produttori distinti",
            file=sys.stderr,
        )
        return 1
    seedbc_link_due_produttori_distinti = emettitore.emit_taleld_rig1(
        write=False,
        verbose=False,
        input_talo=talo_due_produttori_distinti,
    )
    VM_INPUT.write_bytes(seedbc_link_due_produttori_distinti)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    macho_due_produttori_distinti = VM_OUTPUT.read_bytes()
    if macho_due_produttori_distinti != semantica.tale.crea_macho(
        codice_due_produttori_distinti
    ):
        print(
            "FAIL: macchina Seed e oracolo divergono sul Mach-O dei due produttori distinti",
            file=sys.stderr,
        )
        return 1
    eseguibile_due_produttori_distinti = (
        build / "nucleo-due-produttori-distinti-42.seed.macho.run"
    )
    eseguibile_due_produttori_distinti.write_bytes(macho_due_produttori_distinti)
    eseguibile_due_produttori_distinti.chmod(0o755)
    subprocess.run(
        [
            "codesign",
            "-s",
            "-",
            "--force",
            str(eseguibile_due_produttori_distinti),
        ],
        check=True,
        capture_output=True,
    )
    esito_due_produttori_distinti = subprocess.run(
        [str(eseguibile_due_produttori_distinti)], check=False
    ).returncode
    if esito_due_produttori_distinti != 42:
        print(
            f"FAIL: due produttori distinti terminano con {esito_due_produttori_distinti}, atteso 42",
            file=sys.stderr,
        )
        return 1
    sorgente_riuso_risultato = semantica.VETTORE_RIUSO_RISULTATO.read_text(
        encoding="utf-8"
    )
    procedure_riuso_risultato = semantica.tale.analizza(sorgente_riuso_risultato)
    ri_riuso_risultato = semantica.abbassa_ri(procedure_riuso_risultato)
    rig1_riuso_risultato_attesa = semantica.codifica_ri_binaria(
        ri_riuso_risultato
    )
    seedbc_frontend_riuso_risultato = emettitore.emit_talec_rig1(
        write=False,
        verbose=False,
        ingresso="TalecRIG1RiusoRisultatoFraProcedureCanone",
    )
    VM_INPUT.write_bytes(seedbc_frontend_riuso_risultato)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    rig1_riuso_risultato = VM_OUTPUT.read_bytes()
    if rig1_riuso_risultato != rig1_riuso_risultato_attesa:
        print(
            "FAIL: parte anteriore Seed del riuso interprocedurale diversa dall'oracolo",
            file=sys.stderr,
        )
        return 1
    codice_riuso_risultato, simboli_riuso_risultato = (
        semantica.A64DaRI(ri_riuso_risultato).costruisci()
    )
    talo_riuso_risultato_atteso = semantica.tale.crea_talo(
        codice_riuso_risultato,
        simboli_riuso_risultato,
    )
    seedbc_riuso_risultato = emettitore.emit_talec_rig1_backend(
        write=False,
        verbose=False,
        input_rig1=rig1_riuso_risultato,
    )
    VM_INPUT.write_bytes(seedbc_riuso_risultato)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    talo_riuso_risultato = VM_OUTPUT.read_bytes()
    if talo_riuso_risultato != talo_riuso_risultato_atteso:
        print(
            "FAIL: macchina Seed e oracolo divergono sul riuso interprocedurale",
            file=sys.stderr,
        )
        return 1
    seedbc_link_riuso_risultato = emettitore.emit_taleld_rig1(
        write=False,
        verbose=False,
        input_talo=talo_riuso_risultato,
    )
    VM_INPUT.write_bytes(seedbc_link_riuso_risultato)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    macho_riuso_risultato = VM_OUTPUT.read_bytes()
    if macho_riuso_risultato != semantica.tale.crea_macho(codice_riuso_risultato):
        print(
            "FAIL: macchina Seed e oracolo divergono sul Mach-O del riuso interprocedurale",
            file=sys.stderr,
        )
        return 1
    eseguibile_riuso_risultato = (
        build / "nucleo-riuso-risultato-42.seed.macho.run"
    )
    eseguibile_riuso_risultato.write_bytes(macho_riuso_risultato)
    eseguibile_riuso_risultato.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(eseguibile_riuso_risultato)],
        check=True,
        capture_output=True,
    )
    esito_riuso_risultato = subprocess.run(
        [str(eseguibile_riuso_risultato)], check=False
    ).returncode
    if esito_riuso_risultato != 42:
        print(
            f"FAIL: riuso interprocedurale termina con {esito_riuso_risultato}, atteso 42",
            file=sys.stderr,
        )
        return 1
    sorgente_ricomposizione = (
        semantica.VETTORE_RICOMPOSIZIONE_DUE_CONSUMATORI.read_text(
            encoding="utf-8"
        )
    )
    procedure_ricomposizione = semantica.tale.analizza(sorgente_ricomposizione)
    ri_ricomposizione = semantica.abbassa_ri(procedure_ricomposizione)
    rig1_ricomposizione_attesa = semantica.codifica_ri_binaria(
        ri_ricomposizione
    )
    seedbc_frontend_ricomposizione = emettitore.emit_talec_rig1(
        write=False,
        verbose=False,
        ingresso="TalecRIG1RicomposizioneDueConsumatoriCanone",
    )
    VM_INPUT.write_bytes(seedbc_frontend_ricomposizione)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    rig1_ricomposizione = VM_OUTPUT.read_bytes()
    if rig1_ricomposizione != rig1_ricomposizione_attesa:
        print(
            "FAIL: parte anteriore Seed della ricomposizione diversa dall'oracolo",
            file=sys.stderr,
        )
        return 1
    codice_ricomposizione, simboli_ricomposizione = (
        semantica.A64DaRI(ri_ricomposizione).costruisci()
    )
    talo_ricomposizione_atteso = semantica.tale.crea_talo(
        codice_ricomposizione,
        simboli_ricomposizione,
    )
    seedbc_ricomposizione = emettitore.emit_talec_rig1_backend(
        write=False,
        verbose=False,
        input_rig1=rig1_ricomposizione,
    )
    VM_INPUT.write_bytes(seedbc_ricomposizione)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    talo_ricomposizione = VM_OUTPUT.read_bytes()
    if talo_ricomposizione != talo_ricomposizione_atteso:
        print(
            "FAIL: macchina Seed e oracolo divergono sulla ricomposizione",
            file=sys.stderr,
        )
        return 1
    seedbc_link_ricomposizione = emettitore.emit_taleld_rig1(
        write=False,
        verbose=False,
        input_talo=talo_ricomposizione,
    )
    VM_INPUT.write_bytes(seedbc_link_ricomposizione)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    macho_ricomposizione = VM_OUTPUT.read_bytes()
    if macho_ricomposizione != semantica.tale.crea_macho(codice_ricomposizione):
        print(
            "FAIL: macchina Seed e oracolo divergono sul Mach-O della ricomposizione",
            file=sys.stderr,
        )
        return 1
    eseguibile_ricomposizione = (
        build / "nucleo-ricomposizione-consumatori-42.seed.macho.run"
    )
    eseguibile_ricomposizione.write_bytes(macho_ricomposizione)
    eseguibile_ricomposizione.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(eseguibile_ricomposizione)],
        check=True,
        capture_output=True,
    )
    esito_ricomposizione = subprocess.run(
        [str(eseguibile_ricomposizione)], check=False
    ).returncode
    if esito_ricomposizione != 42:
        print(
            f"FAIL: ricomposizione termina con {esito_ricomposizione}, atteso 42",
            file=sys.stderr,
        )
        return 1
    sorgente_ventaglio_condizionale = (
        semantica.VETTORE_VENTAGLIO_CONDIZIONALE_DUE_CONSUMATORI.read_text(
            encoding="utf-8"
        )
    )
    sorgente_ventaglio_condizionale_bytes = sorgente_ventaglio_condizionale.encode(
        "utf-8"
    )
    procedure_ventaglio_condizionale = semantica.tale.analizza(
        sorgente_ventaglio_condizionale
    )
    ri_ventaglio_condizionale = semantica.abbassa_ri(
        procedure_ventaglio_condizionale
    )
    rig1_ventaglio_condizionale_attesa = semantica.codifica_ri_binaria(
        ri_ventaglio_condizionale
    )
    t0k1_ventaglio_condizionale_attesa = bytes(riferimento.call(
        "TalecVentaglioCondizionaleDueConsumatoriT0K1Canone", []
    ))
    t0z_storica_ventaglio_condizionale_attesa = bytes(riferimento.call(
        "TalecTale0SemanticaDaT0",
        [
            list(t0k1_ventaglio_condizionale_attesa),
            len(t0k1_ventaglio_condizionale_attesa),
        ],
    ))
    t0z_ventaglio_condizionale_attesa = bytes(riferimento.call(
        "TalecTale0VentaglioCondizionaleDueConsumatoriCanone", []
    ))
    if t0z_storica_ventaglio_condizionale_attesa != t0z_ventaglio_condizionale_attesa:
        print("FAIL: percorso monostadio e oracolo T0K1 divergono", file=sys.stderr)
        return 1
    seedbc_frontend_ventaglio_condizionale = (
        emettitore.emit_talec_funzioni_frontend(
            write=False,
            verbose=False,
            ingresso="TalecTale0VentaglioCondizionaleDueConsumatoriDiretto",
            input_sorgente=sorgente_ventaglio_condizionale_bytes,
        )
    )
    if seedbc_frontend_ventaglio_condizionale != (
        emettitore.emit_talec_funzioni_frontend(
            write=False,
            verbose=False,
            ingresso="TalecTale0VentaglioCondizionaleDueConsumatoriDiretto",
            input_sorgente=sorgente_ventaglio_condizionale_bytes,
        )
    ):
        print("FAIL: parte anteriore monostadio non riproducibile", file=sys.stderr)
        return 1
    VM_INPUT.write_bytes(seedbc_frontend_ventaglio_condizionale)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    t0z_ventaglio_condizionale = VM_OUTPUT.read_bytes()
    if t0z_ventaglio_condizionale != t0z_ventaglio_condizionale_attesa:
        print("FAIL: macchina Seed e riferimento divergono sulla T0Z1 condizionale", file=sys.stderr)
        return 1
    seedbc_rig1_ventaglio_condizionale = emettitore.emit_talec_rig1(
        write=False,
        verbose=False,
        input_t0z=t0z_ventaglio_condizionale,
    )
    VM_INPUT.write_bytes(seedbc_rig1_ventaglio_condizionale)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    rig1_ventaglio_condizionale = VM_OUTPUT.read_bytes()
    if rig1_ventaglio_condizionale != rig1_ventaglio_condizionale_attesa:
        print("FAIL: macchina Seed e oracolo divergono sulla RIG1 condizionale", file=sys.stderr)
        return 1
    codice_ventaglio_condizionale, simboli_ventaglio_condizionale = (
        semantica.A64DaRI(ri_ventaglio_condizionale).costruisci()
    )
    talo_ventaglio_condizionale_atteso = semantica.tale.crea_talo(
        codice_ventaglio_condizionale,
        simboli_ventaglio_condizionale,
    )
    seedbc_backend_ventaglio_condizionale = emettitore.emit_talec_rig1_backend(
        write=False,
        verbose=False,
        input_rig1=rig1_ventaglio_condizionale,
    )
    VM_INPUT.write_bytes(seedbc_backend_ventaglio_condizionale)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    talo_ventaglio_condizionale = VM_OUTPUT.read_bytes()
    if talo_ventaglio_condizionale != talo_ventaglio_condizionale_atteso:
        print("FAIL: macchina Seed e oracolo divergono sul TALO condizionale", file=sys.stderr)
        return 1
    seedbc_link_ventaglio_condizionale = emettitore.emit_taleld_rig1(
        write=False,
        verbose=False,
        input_talo=talo_ventaglio_condizionale,
    )
    VM_INPUT.write_bytes(seedbc_link_ventaglio_condizionale)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    macho_ventaglio_condizionale = VM_OUTPUT.read_bytes()
    if macho_ventaglio_condizionale != semantica.tale.crea_macho(
        codice_ventaglio_condizionale
    ):
        print("FAIL: macchina Seed e oracolo divergono sul Mach-O condizionale", file=sys.stderr)
        return 1
    eseguibile_ventaglio_condizionale = (
        build / "nucleo-ventaglio-condizionale-42.seed.macho.run"
    )
    eseguibile_ventaglio_condizionale.write_bytes(macho_ventaglio_condizionale)
    eseguibile_ventaglio_condizionale.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(eseguibile_ventaglio_condizionale)],
        check=True,
        capture_output=True,
    )
    esito_ventaglio_condizionale = subprocess.run(
        [str(eseguibile_ventaglio_condizionale)], check=False
    ).returncode
    if esito_ventaglio_condizionale != 42:
        print(
            f"FAIL: ventaglio condizionale termina con {esito_ventaglio_condizionale}, atteso 42",
            file=sys.stderr,
        )
        return 1

    def prova_risultato_interprocedurale(
        sorgente_risultato: str,
        uscita_attesa: int,
        suffisso: str,
        ingresso_frontend: str = "TalecTale0RisultatoInterproceduraleDiretto",
        ingresso_rig1: str = "TalecRIG1RisultatoInterproceduraleDaT0Z",
    ) -> tuple[bytes, bytes, bytes, bytes, bytes, bytes, bytes]:
        sorgente_bytes = sorgente_risultato.encode("utf-8")
        procedure_risultato = semantica.tale.analizza(sorgente_risultato)
        semantica.tale.verifica_tipi(procedure_risultato)
        documento_tale0 = semantica.tale0_centrale(procedure_risultato)
        t0z_attesa = tale0_semantica.codifica_risultato_interprocedurale(
            documento_tale0
        )
        ri_risultato = semantica.abbassa_ri(procedure_risultato)
        rig1_attesa = semantica.codifica_ri_binaria(ri_risultato)

        seedbc_frontend = emettitore.emit_talec_funzioni_frontend(
            write=False,
            verbose=False,
            ingresso=ingresso_frontend,
            input_sorgente=sorgente_bytes,
        )
        if seedbc_frontend != emettitore.emit_talec_funzioni_frontend(
            write=False,
            verbose=False,
            ingresso=ingresso_frontend,
            input_sorgente=sorgente_bytes,
        ):
            raise AssertionError("parte anteriore risultato non riproducibile")
        VM_INPUT.write_bytes(seedbc_frontend)
        VM_OUTPUT.unlink(missing_ok=True)
        subprocess.run([str(vm)], check=True)
        t0z_risultato = VM_OUTPUT.read_bytes()
        if t0z_risultato != t0z_attesa:
            raise AssertionError(
                "macchina Seed e oracolo divergono sulla T0Z1 risultato"
            )

        seedbc_rig1 = emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            ingresso=ingresso_rig1,
            input_t0z=t0z_risultato,
        )
        VM_INPUT.write_bytes(seedbc_rig1)
        VM_OUTPUT.unlink(missing_ok=True)
        subprocess.run([str(vm)], check=True)
        rig1_risultato = VM_OUTPUT.read_bytes()
        if rig1_risultato != rig1_attesa:
            raise AssertionError(
                "macchina Seed e oracolo divergono sulla RIG1 risultato"
            )

        codice_risultato, simboli_risultato = semantica.A64DaRI(
            ri_risultato
        ).costruisci()
        talo_atteso = semantica.tale.crea_talo(
            codice_risultato, simboli_risultato
        )
        seedbc_backend = emettitore.emit_talec_rig1_backend(
            write=False, verbose=False, input_rig1=rig1_risultato
        )
        VM_INPUT.write_bytes(seedbc_backend)
        VM_OUTPUT.unlink(missing_ok=True)
        subprocess.run([str(vm)], check=True)
        talo_risultato = VM_OUTPUT.read_bytes()
        if talo_risultato != talo_atteso:
            raise AssertionError(
                "macchina Seed e oracolo divergono sul TALO risultato"
            )

        seedbc_link = emettitore.emit_taleld_rig1(
            write=False, verbose=False, input_talo=talo_risultato
        )
        VM_INPUT.write_bytes(seedbc_link)
        VM_OUTPUT.unlink(missing_ok=True)
        subprocess.run([str(vm)], check=True)
        macho_risultato = VM_OUTPUT.read_bytes()
        if macho_risultato != semantica.tale.crea_macho(codice_risultato):
            raise AssertionError(
                "macchina Seed e oracolo divergono sul Mach-O risultato"
            )

        eseguibile_risultato = (
            build / f"nucleo-risultato-{suffisso}.seed.macho.run"
        )
        eseguibile_risultato.write_bytes(macho_risultato)
        eseguibile_risultato.chmod(0o755)
        subprocess.run(
            ["codesign", "-s", "-", "--force", str(eseguibile_risultato)],
            check=True,
            capture_output=True,
        )
        uscita = subprocess.run(
            [str(eseguibile_risultato)], check=False
        ).returncode
        if uscita != uscita_attesa:
            raise AssertionError(
                f"risultato {suffisso} termina con {uscita}, atteso {uscita_attesa}"
            )
        return (
            t0z_risultato,
            rig1_risultato,
            talo_risultato,
            seedbc_frontend,
            seedbc_rig1,
            seedbc_backend,
            seedbc_link,
        )

    sorgente_risultato = (
        semantica.VETTORE_RISULTATO_ERRORE_INTERPROCEDURALE.read_text(
            encoding="utf-8"
        )
    )
    (
        t0z_risultato,
        rig1_risultato,
        talo_risultato,
        seedbc_frontend_risultato,
        seedbc_rig1_risultato,
        seedbc_backend_risultato,
        seedbc_link_risultato,
    ) = prova_risultato_interprocedurale(sorgente_risultato, 42, "errore-42")
    (
        t0z_successo,
        rig1_successo,
        talo_successo,
        seedbc_frontend_successo,
        seedbc_rig1_successo,
        seedbc_backend_successo,
        seedbc_link_successo,
    ) = prova_risultato_interprocedurale(
        sorgente_risultato.replace("errore(7)", "successo(24)", 1),
        24,
        "successo-24",
    )
    sorgente_risultato_locale = (
        semantica.VETTORE_RISULTATO_LOCALE_INTERPROCEDURALE.read_text(
            encoding="utf-8"
        )
    )
    (
        t0z_risultato_locale,
        rig1_risultato_locale,
        talo_risultato_locale,
        seedbc_frontend_risultato_locale,
        seedbc_rig1_risultato_locale,
        seedbc_backend_risultato_locale,
        seedbc_link_risultato_locale,
    ) = prova_risultato_interprocedurale(
        sorgente_risultato_locale,
        42,
        "locale-errore-42",
        "TalecTale0RisultatoLocaleDiretto",
        "TalecRIG1RisultatoLocaleDaT0Z",
    )
    (
        t0z_risultato_locale_successo,
        rig1_risultato_locale_successo,
        talo_risultato_locale_successo,
        seedbc_frontend_risultato_locale_successo,
        seedbc_rig1_risultato_locale_successo,
        seedbc_backend_risultato_locale_successo,
        seedbc_link_risultato_locale_successo,
    ) = prova_risultato_interprocedurale(
        sorgente_risultato_locale.replace("errore(7)", "successo(24)", 1),
        24,
        "locale-successo-24",
        "TalecTale0RisultatoLocaleDiretto",
        "TalecRIG1RisultatoLocaleDaT0Z",
    )
    if (
        rig1_risultato_locale != rig1_risultato
        or talo_risultato_locale != talo_risultato
        or rig1_risultato_locale_successo != rig1_successo
        or talo_risultato_locale_successo != talo_successo
    ):
        raise AssertionError("il legame risultato non scompare prima della parte posteriore")
    sorgente_parametro_risultato = (
        semantica.VETTORE_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_text(
            encoding="utf-8"
        )
    )
    (
        t0z_parametro_risultato,
        rig1_parametro_risultato,
        talo_parametro_risultato,
        seedbc_frontend_parametro_risultato,
        seedbc_rig1_parametro_risultato,
        seedbc_backend_parametro_risultato,
        seedbc_link_parametro_risultato,
    ) = prova_risultato_interprocedurale(
        sorgente_parametro_risultato,
        42,
        "parametro-errore-42",
        "TalecTale0ParametroRisultatoDiretto",
        "TalecRIG1ParametroRisultatoDaT0Z",
    )
    (
        t0z_parametro_risultato_successo,
        rig1_parametro_risultato_successo,
        talo_parametro_risultato_successo,
        seedbc_frontend_parametro_risultato_successo,
        seedbc_rig1_parametro_risultato_successo,
        seedbc_backend_parametro_risultato_successo,
        seedbc_link_parametro_risultato_successo,
    ) = prova_risultato_interprocedurale(
        sorgente_parametro_risultato.replace("errore(7)", "successo(24)", 1),
        24,
        "parametro-successo-24",
        "TalecTale0ParametroRisultatoDiretto",
        "TalecRIG1ParametroRisultatoDaT0Z",
    )
    sorgente_ripiego_parametro = (
        semantica.VETTORE_RIPIEGO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_text(
            encoding="utf-8"
        )
    )
    (
        t0z_ripiego_parametro,
        rig1_ripiego_parametro,
        talo_ripiego_parametro,
        seedbc_frontend_ripiego_parametro,
        seedbc_rig1_ripiego_parametro,
        seedbc_backend_ripiego_parametro,
        seedbc_link_ripiego_parametro,
    ) = prova_risultato_interprocedurale(
        sorgente_ripiego_parametro,
        42,
        "ripiego-parametro-errore-42",
        "TalecTale0RipiegoParametroRisultatoDiretto",
        "TalecRIG1RipiegoParametroRisultatoDaT0Z",
    )
    (
        t0z_ripiego_parametro_successo,
        rig1_ripiego_parametro_successo,
        talo_ripiego_parametro_successo,
        seedbc_frontend_ripiego_parametro_successo,
        seedbc_rig1_ripiego_parametro_successo,
        seedbc_backend_ripiego_parametro_successo,
        seedbc_link_ripiego_parametro_successo,
    ) = prova_risultato_interprocedurale(
        sorgente_ripiego_parametro.replace("errore(7)", "successo(24)", 1),
        24,
        "ripiego-parametro-successo-24",
        "TalecTale0RipiegoParametroRisultatoDiretto",
        "TalecRIG1RipiegoParametroRisultatoDaT0Z",
    )
    (
        t0z_ripiego_parametro_37,
        rig1_ripiego_parametro_37,
        talo_ripiego_parametro_37,
        seedbc_frontend_ripiego_parametro_37,
        seedbc_rig1_ripiego_parametro_37,
        seedbc_backend_ripiego_parametro_37,
        seedbc_link_ripiego_parametro_37,
    ) = prova_risultato_interprocedurale(
        sorgente_ripiego_parametro.replace(
            "gestisce(esito, 42)", "gestisce(esito, 37)", 1
        ),
        37,
        "ripiego-parametro-errore-37",
        "TalecTale0RipiegoParametroRisultatoDiretto",
        "TalecRIG1RipiegoParametroRisultatoDaT0Z",
    )
    sorgente_ripiego_calcolato = (
        semantica.VETTORE_RIPIEGO_CALCOLATO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_text(
            encoding="utf-8"
        )
    )
    (
        t0z_ripiego_calcolato,
        rig1_ripiego_calcolato,
        talo_ripiego_calcolato,
        seedbc_frontend_ripiego_calcolato,
        seedbc_rig1_ripiego_calcolato,
        seedbc_backend_ripiego_calcolato,
        seedbc_link_ripiego_calcolato,
    ) = prova_risultato_interprocedurale(
        sorgente_ripiego_calcolato,
        42,
        "ripiego-calcolato-errore-42",
        "TalecTale0RipiegoCalcolatoParametroRisultatoDiretto",
        "TalecRIG1RipiegoCalcolatoParametroRisultatoDaT0Z",
    )
    (
        t0z_ripiego_calcolato_successo,
        rig1_ripiego_calcolato_successo,
        talo_ripiego_calcolato_successo,
        seedbc_frontend_ripiego_calcolato_successo,
        seedbc_rig1_ripiego_calcolato_successo,
        seedbc_backend_ripiego_calcolato_successo,
        seedbc_link_ripiego_calcolato_successo,
    ) = prova_risultato_interprocedurale(
        sorgente_ripiego_calcolato.replace("errore(7)", "successo(24)", 1),
        24,
        "ripiego-calcolato-successo-24",
        "TalecTale0RipiegoCalcolatoParametroRisultatoDiretto",
        "TalecRIG1RipiegoCalcolatoParametroRisultatoDaT0Z",
    )
    (
        t0z_ripiego_calcolato_37,
        rig1_ripiego_calcolato_37,
        talo_ripiego_calcolato_37,
        seedbc_frontend_ripiego_calcolato_37,
        seedbc_rig1_ripiego_calcolato_37,
        seedbc_backend_ripiego_calcolato_37,
        seedbc_link_ripiego_calcolato_37,
    ) = prova_risultato_interprocedurale(
        sorgente_ripiego_calcolato.replace(
            "gestisce(esito, 40, 2)", "gestisce(esito, 35, 2)", 1
        ),
        37,
        "ripiego-calcolato-errore-37",
        "TalecTale0RipiegoCalcolatoParametroRisultatoDiretto",
        "TalecRIG1RipiegoCalcolatoParametroRisultatoDaT0Z",
    )
    sorgente_ripiego_locale_calcolato = (
        semantica.VETTORE_RIPIEGO_LOCALE_CALCOLATO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_text(
            encoding="utf-8"
        )
    )
    (
        t0z_ripiego_locale_calcolato,
        rig1_ripiego_locale_calcolato,
        talo_ripiego_locale_calcolato,
        seedbc_frontend_ripiego_locale_calcolato,
        seedbc_rig1_ripiego_locale_calcolato,
        seedbc_backend_ripiego_locale_calcolato,
        seedbc_link_ripiego_locale_calcolato,
    ) = prova_risultato_interprocedurale(
        sorgente_ripiego_locale_calcolato,
        42,
        "ripiego-locale-calcolato-errore-42",
        "TalecTale0RipiegoLocaleCalcolatoParametroRisultatoDiretto",
        "TalecRIG1RipiegoLocaleCalcolatoParametroRisultatoDaT0Z",
    )
    (
        t0z_ripiego_locale_calcolato_successo,
        rig1_ripiego_locale_calcolato_successo,
        talo_ripiego_locale_calcolato_successo,
        seedbc_frontend_ripiego_locale_calcolato_successo,
        seedbc_rig1_ripiego_locale_calcolato_successo,
        seedbc_backend_ripiego_locale_calcolato_successo,
        seedbc_link_ripiego_locale_calcolato_successo,
    ) = prova_risultato_interprocedurale(
        sorgente_ripiego_locale_calcolato.replace(
            "errore(7)", "successo(24)", 1
        ),
        24,
        "ripiego-locale-calcolato-successo-24",
        "TalecTale0RipiegoLocaleCalcolatoParametroRisultatoDiretto",
        "TalecRIG1RipiegoLocaleCalcolatoParametroRisultatoDaT0Z",
    )
    (
        t0z_ripiego_locale_calcolato_37,
        rig1_ripiego_locale_calcolato_37,
        talo_ripiego_locale_calcolato_37,
        seedbc_frontend_ripiego_locale_calcolato_37,
        seedbc_rig1_ripiego_locale_calcolato_37,
        seedbc_backend_ripiego_locale_calcolato_37,
        seedbc_link_ripiego_locale_calcolato_37,
    ) = prova_risultato_interprocedurale(
        sorgente_ripiego_locale_calcolato.replace(
            "gestisce(esito, 40, 2)", "gestisce(esito, 35, 2)", 1
        ),
        37,
        "ripiego-locale-calcolato-errore-37",
        "TalecTale0RipiegoLocaleCalcolatoParametroRisultatoDiretto",
        "TalecRIG1RipiegoLocaleCalcolatoParametroRisultatoDaT0Z",
    )
    if (
        rig1_ripiego_locale_calcolato != rig1_ripiego_calcolato
        or talo_ripiego_locale_calcolato != talo_ripiego_calcolato
        or rig1_ripiego_locale_calcolato_successo
        != rig1_ripiego_calcolato_successo
        or talo_ripiego_locale_calcolato_successo
        != talo_ripiego_calcolato_successo
        or rig1_ripiego_locale_calcolato_37 != rig1_ripiego_calcolato_37
        or talo_ripiego_locale_calcolato_37 != talo_ripiego_calcolato_37
    ):
        raise AssertionError(
            "il legame locale puro non è stato eliminato canonicamente"
        )
    sorgente_due_legami_ripiego = (
        semantica.VETTORE_DUE_LEGAMI_RIPIEGO_CALCOLATO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_text(
            encoding="utf-8"
        )
    )
    (
        t0z_due_legami_ripiego,
        rig1_due_legami_ripiego,
        talo_due_legami_ripiego,
        seedbc_frontend_due_legami_ripiego,
        seedbc_rig1_due_legami_ripiego,
        seedbc_backend_due_legami_ripiego,
        seedbc_link_due_legami_ripiego,
    ) = prova_risultato_interprocedurale(
        sorgente_due_legami_ripiego,
        42,
        "due-legami-ripiego-errore-42",
        "TalecTale0DueLegamiRipiegoCalcolatoParametroRisultatoDiretto",
        "TalecRIG1DueLegamiRipiegoCalcolatoParametroRisultatoDaT0Z",
    )
    (
        t0z_due_legami_ripiego_successo,
        rig1_due_legami_ripiego_successo,
        talo_due_legami_ripiego_successo,
        seedbc_frontend_due_legami_ripiego_successo,
        seedbc_rig1_due_legami_ripiego_successo,
        seedbc_backend_due_legami_ripiego_successo,
        seedbc_link_due_legami_ripiego_successo,
    ) = prova_risultato_interprocedurale(
        sorgente_due_legami_ripiego.replace("errore(7)", "successo(24)", 1),
        24,
        "due-legami-ripiego-successo-24",
        "TalecTale0DueLegamiRipiegoCalcolatoParametroRisultatoDiretto",
        "TalecRIG1DueLegamiRipiegoCalcolatoParametroRisultatoDaT0Z",
    )
    (
        t0z_due_legami_ripiego_37,
        rig1_due_legami_ripiego_37,
        talo_due_legami_ripiego_37,
        seedbc_frontend_due_legami_ripiego_37,
        seedbc_rig1_due_legami_ripiego_37,
        seedbc_backend_due_legami_ripiego_37,
        seedbc_link_due_legami_ripiego_37,
    ) = prova_risultato_interprocedurale(
        sorgente_due_legami_ripiego.replace(
            "gestisce(esito, 40, 2)", "gestisce(esito, 35, 2)", 1
        ),
        37,
        "due-legami-ripiego-errore-37",
        "TalecTale0DueLegamiRipiegoCalcolatoParametroRisultatoDiretto",
        "TalecRIG1DueLegamiRipiegoCalcolatoParametroRisultatoDaT0Z",
    )
    if (
        rig1_due_legami_ripiego != rig1_ripiego_locale_calcolato
        or talo_due_legami_ripiego != talo_ripiego_locale_calcolato
        or rig1_due_legami_ripiego_successo != rig1_ripiego_locale_calcolato_successo
        or talo_due_legami_ripiego_successo != talo_ripiego_locale_calcolato_successo
        or rig1_due_legami_ripiego_37 != rig1_ripiego_locale_calcolato_37
        or talo_due_legami_ripiego_37 != talo_ripiego_locale_calcolato_37
    ):
        raise AssertionError("l'alias locale non è stato eliminato canonicamente")
    sorgente_due_calcoli_ripiego = (
        semantica.VETTORE_DUE_CALCOLI_RIPIEGO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_text(
            encoding="utf-8"
        )
    )
    (
        t0z_due_calcoli_ripiego,
        rig1_due_calcoli_ripiego,
        talo_due_calcoli_ripiego,
        seedbc_frontend_due_calcoli_ripiego,
        seedbc_rig1_due_calcoli_ripiego,
        seedbc_backend_due_calcoli_ripiego,
        seedbc_link_due_calcoli_ripiego,
    ) = prova_risultato_interprocedurale(
        sorgente_due_calcoli_ripiego,
        42,
        "due-calcoli-ripiego-errore-42",
        "TalecTale0DueCalcoliRipiegoParametroRisultatoDiretto",
        "TalecRIG1DueCalcoliRipiegoParametroRisultatoDaT0Z",
    )
    (
        t0z_due_calcoli_ripiego_successo,
        rig1_due_calcoli_ripiego_successo,
        talo_due_calcoli_ripiego_successo,
        seedbc_frontend_due_calcoli_ripiego_successo,
        seedbc_rig1_due_calcoli_ripiego_successo,
        seedbc_backend_due_calcoli_ripiego_successo,
        seedbc_link_due_calcoli_ripiego_successo,
    ) = prova_risultato_interprocedurale(
        sorgente_due_calcoli_ripiego.replace("errore(7)", "successo(24)", 1),
        24,
        "due-calcoli-ripiego-successo-24",
        "TalecTale0DueCalcoliRipiegoParametroRisultatoDiretto",
        "TalecRIG1DueCalcoliRipiegoParametroRisultatoDaT0Z",
    )
    (
        t0z_due_calcoli_ripiego_37,
        rig1_due_calcoli_ripiego_37,
        talo_due_calcoli_ripiego_37,
        seedbc_frontend_due_calcoli_ripiego_37,
        seedbc_rig1_due_calcoli_ripiego_37,
        seedbc_backend_due_calcoli_ripiego_37,
        seedbc_link_due_calcoli_ripiego_37,
    ) = prova_risultato_interprocedurale(
        sorgente_due_calcoli_ripiego.replace(
            "gestisce(esito, 38, 2)", "gestisce(esito, 33, 2)", 1
        ),
        37,
        "due-calcoli-ripiego-errore-37",
        "TalecTale0DueCalcoliRipiegoParametroRisultatoDiretto",
        "TalecRIG1DueCalcoliRipiegoParametroRisultatoDaT0Z",
    )
    if (
        len(t0z_due_calcoli_ripiego) != 281
        or len(rig1_due_calcoli_ripiego) != 310
        or len(talo_due_calcoli_ripiego) != 691
        or rig1_due_calcoli_ripiego == rig1_due_legami_ripiego
        or talo_due_calcoli_ripiego == talo_due_legami_ripiego
    ):
        raise AssertionError("il secondo calcolo non resta osservabile nella catena Seed")
    sorgente_riuso_locale_ripiego = (
        semantica.VETTORE_RIUSO_LOCALE_RIPIEGO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_text(
            encoding="utf-8"
        )
    )
    (
        t0z_riuso_locale_ripiego,
        rig1_riuso_locale_ripiego,
        talo_riuso_locale_ripiego,
        seedbc_frontend_riuso_locale_ripiego,
        seedbc_rig1_riuso_locale_ripiego,
        seedbc_backend_riuso_locale_ripiego,
        seedbc_link_riuso_locale_ripiego,
    ) = prova_risultato_interprocedurale(
        sorgente_riuso_locale_ripiego,
        42,
        "riuso-locale-ripiego-errore-42",
        "TalecTale0RiusoLocaleRipiegoParametroRisultatoDiretto",
        "TalecRIG1RiusoLocaleRipiegoParametroRisultatoDaT0Z",
    )
    (
        t0z_riuso_locale_ripiego_successo,
        rig1_riuso_locale_ripiego_successo,
        talo_riuso_locale_ripiego_successo,
        seedbc_frontend_riuso_locale_ripiego_successo,
        seedbc_rig1_riuso_locale_ripiego_successo,
        seedbc_backend_riuso_locale_ripiego_successo,
        seedbc_link_riuso_locale_ripiego_successo,
    ) = prova_risultato_interprocedurale(
        sorgente_riuso_locale_ripiego.replace("errore(7)", "successo(24)", 1),
        24,
        "riuso-locale-ripiego-successo-24",
        "TalecTale0RiusoLocaleRipiegoParametroRisultatoDiretto",
        "TalecRIG1RiusoLocaleRipiegoParametroRisultatoDaT0Z",
    )
    (
        t0z_riuso_locale_ripiego_37,
        rig1_riuso_locale_ripiego_37,
        talo_riuso_locale_ripiego_37,
        seedbc_frontend_riuso_locale_ripiego_37,
        seedbc_rig1_riuso_locale_ripiego_37,
        seedbc_backend_riuso_locale_ripiego_37,
        seedbc_link_riuso_locale_ripiego_37,
    ) = prova_risultato_interprocedurale(
        sorgente_riuso_locale_ripiego.replace(
            "gestisce(esito, 18, 2)", "gestisce(esito, 17, 1)", 1
        ),
        37,
        "riuso-locale-ripiego-errore-37",
        "TalecTale0RiusoLocaleRipiegoParametroRisultatoDiretto",
        "TalecRIG1RiusoLocaleRipiegoParametroRisultatoDaT0Z",
    )
    if (
        len(t0z_riuso_locale_ripiego) != 313
        or len(rig1_riuso_locale_ripiego) != 318
        or len(talo_riuso_locale_ripiego) != 707
        or rig1_riuso_locale_ripiego == rig1_due_calcoli_ripiego
        or talo_riuso_locale_ripiego == talo_due_calcoli_ripiego
    ):
        raise AssertionError("il diamante locale non resta osservabile nella catena Seed")
    sorgente_blocchi_dominati = (
        semantica.VETTORE_RIUSO_LOCALE_BLOCCHI_DOMINATI_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_text(
            encoding="utf-8"
        )
    )
    (
        t0z_blocchi_dominati,
        rig1_blocchi_dominati,
        talo_blocchi_dominati,
        seedbc_frontend_blocchi_dominati,
        seedbc_rig1_blocchi_dominati,
        seedbc_backend_blocchi_dominati,
        seedbc_link_blocchi_dominati,
    ) = prova_risultato_interprocedurale(
        sorgente_blocchi_dominati,
        42,
        "blocchi-dominati-errore-42",
        "TalecTale0RiusoLocaleBlocchiDominatiParametroRisultatoDiretto",
        "TalecRIG1RiusoLocaleBlocchiDominatiParametroRisultatoDaT0Z",
    )
    (
        t0z_blocchi_dominati_successo,
        rig1_blocchi_dominati_successo,
        talo_blocchi_dominati_successo,
        seedbc_frontend_blocchi_dominati_successo,
        seedbc_rig1_blocchi_dominati_successo,
        seedbc_backend_blocchi_dominati_successo,
        seedbc_link_blocchi_dominati_successo,
    ) = prova_risultato_interprocedurale(
        sorgente_blocchi_dominati.replace("errore(7)", "successo(24)", 1),
        24,
        "blocchi-dominati-successo-24",
        "TalecTale0RiusoLocaleBlocchiDominatiParametroRisultatoDiretto",
        "TalecRIG1RiusoLocaleBlocchiDominatiParametroRisultatoDaT0Z",
    )
    (
        t0z_blocchi_dominati_37,
        rig1_blocchi_dominati_37,
        talo_blocchi_dominati_37,
        seedbc_frontend_blocchi_dominati_37,
        seedbc_rig1_blocchi_dominati_37,
        seedbc_backend_blocchi_dominati_37,
        seedbc_link_blocchi_dominati_37,
    ) = prova_risultato_interprocedurale(
        sorgente_blocchi_dominati.replace(
            "gestisce(esito, 38, 2)", "gestisce(esito, 18, 1)", 1
        ),
        37,
        "blocchi-dominati-errore-37",
        "TalecTale0RiusoLocaleBlocchiDominatiParametroRisultatoDiretto",
        "TalecRIG1RiusoLocaleBlocchiDominatiParametroRisultatoDaT0Z",
    )
    if (
        len(t0z_blocchi_dominati) != 334
        or len(rig1_blocchi_dominati) != 385
        or len(talo_blocchi_dominati) != 771
        or rig1_blocchi_dominati == rig1_riuso_locale_ripiego
        or talo_blocchi_dominati == talo_riuso_locale_ripiego
    ):
        raise AssertionError("i blocchi dominati non restano osservabili nella catena Seed")
    sorgente_unione_post_ramo = (
        semantica.VETTORE_UNIONE_LOCALE_POST_RAMO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_text(
            encoding="utf-8"
        )
    )
    (
        t0z_unione_post_ramo,
        rig1_unione_post_ramo,
        talo_unione_post_ramo,
        seedbc_frontend_unione_post_ramo,
        seedbc_rig1_unione_post_ramo,
        seedbc_backend_unione_post_ramo,
        seedbc_link_unione_post_ramo,
    ) = prova_risultato_interprocedurale(
        sorgente_unione_post_ramo,
        42,
        "unione-post-ramo-errore-42",
        "TalecTale0UnioneLocalePostRamoParametroRisultatoDiretto",
        "TalecRIG1UnioneLocalePostRamoParametroRisultatoDaT0Z",
    )
    (
        t0z_unione_post_ramo_successo,
        rig1_unione_post_ramo_successo,
        talo_unione_post_ramo_successo,
        seedbc_frontend_unione_post_ramo_successo,
        seedbc_rig1_unione_post_ramo_successo,
        seedbc_backend_unione_post_ramo_successo,
        seedbc_link_unione_post_ramo_successo,
    ) = prova_risultato_interprocedurale(
        sorgente_unione_post_ramo.replace("errore(7)", "successo(24)", 1),
        24,
        "unione-post-ramo-successo-24",
        "TalecTale0UnioneLocalePostRamoParametroRisultatoDiretto",
        "TalecRIG1UnioneLocalePostRamoParametroRisultatoDaT0Z",
    )
    (
        t0z_unione_post_ramo_40,
        rig1_unione_post_ramo_40,
        talo_unione_post_ramo_40,
        seedbc_frontend_unione_post_ramo_40,
        seedbc_rig1_unione_post_ramo_40,
        seedbc_backend_unione_post_ramo_40,
        seedbc_link_unione_post_ramo_40,
    ) = prova_risultato_interprocedurale(
        sorgente_unione_post_ramo.replace(
            "gestisce(esito, 19, 2)", "gestisce(esito, 10, 10)", 1
        ),
        40,
        "unione-post-ramo-errore-40",
        "TalecTale0UnioneLocalePostRamoParametroRisultatoDiretto",
        "TalecRIG1UnioneLocalePostRamoParametroRisultatoDaT0Z",
    )
    if (
        len(t0z_unione_post_ramo) != 366
        or len(rig1_unione_post_ramo) != 416
        or len(talo_unione_post_ramo) != 779
        or rig1_unione_post_ramo == rig1_blocchi_dominati
        or talo_unione_post_ramo == talo_blocchi_dominati
    ):
        raise AssertionError("l'unione post-ramo non resta osservabile nella catena Seed")
    sorgente_riuso_post_unione = (
        semantica.VETTORE_RIUSO_LOCALE_CONTINUAZIONE_UNIONE_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_text(
            encoding="utf-8"
        )
    )
    (
        t0z_riuso_post_unione,
        rig1_riuso_post_unione,
        talo_riuso_post_unione,
        seedbc_frontend_riuso_post_unione,
        seedbc_rig1_riuso_post_unione,
        seedbc_backend_riuso_post_unione,
        seedbc_link_riuso_post_unione,
    ) = prova_risultato_interprocedurale(
        sorgente_riuso_post_unione,
        42,
        "riuso-post-unione-errore-42",
        "TalecTale0RiusoLocaleContinuazioneUnioneParametroRisultatoDiretto",
        "TalecRIG1RiusoLocaleContinuazioneUnioneParametroRisultatoDaT0Z",
    )
    (
        t0z_riuso_post_unione_successo,
        rig1_riuso_post_unione_successo,
        talo_riuso_post_unione_successo,
        seedbc_frontend_riuso_post_unione_successo,
        seedbc_rig1_riuso_post_unione_successo,
        seedbc_backend_riuso_post_unione_successo,
        seedbc_link_riuso_post_unione_successo,
    ) = prova_risultato_interprocedurale(
        sorgente_riuso_post_unione.replace("errore(7)", "successo(24)", 1),
        24,
        "riuso-post-unione-successo-24",
        "TalecTale0RiusoLocaleContinuazioneUnioneParametroRisultatoDiretto",
        "TalecRIG1RiusoLocaleContinuazioneUnioneParametroRisultatoDaT0Z",
    )
    (
        t0z_riuso_post_unione_70,
        rig1_riuso_post_unione_70,
        talo_riuso_post_unione_70,
        seedbc_frontend_riuso_post_unione_70,
        seedbc_rig1_riuso_post_unione_70,
        seedbc_backend_riuso_post_unione_70,
        seedbc_link_riuso_post_unione_70,
    ) = prova_risultato_interprocedurale(
        sorgente_riuso_post_unione.replace(
            "gestisce(esito, 18, 2)", "gestisce(esito, 10, 10)", 1
        ),
        70,
        "riuso-post-unione-errore-70",
        "TalecTale0RiusoLocaleContinuazioneUnioneParametroRisultatoDiretto",
        "TalecRIG1RiusoLocaleContinuazioneUnioneParametroRisultatoDaT0Z",
    )
    if (
        len(t0z_riuso_post_unione) != 382
        or len(rig1_riuso_post_unione) != 416
        or len(talo_riuso_post_unione) != 779
        or rig1_riuso_post_unione == rig1_unione_post_ramo
        or talo_riuso_post_unione == talo_unione_post_ramo
    ):
        raise AssertionError("il riuso post-unione non resta osservabile nella catena Seed")
    sorgente_due_componenti = (
        semantica.VETTORE_DUE_COMPONENTI_UNIONE_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_text(
            encoding="utf-8"
        )
    )
    (
        t0z_due_componenti,
        rig1_due_componenti,
        talo_due_componenti,
        seedbc_frontend_due_componenti,
        seedbc_rig1_due_componenti,
        seedbc_backend_due_componenti,
        seedbc_link_due_componenti,
    ) = prova_risultato_interprocedurale(
        sorgente_due_componenti,
        42,
        "due-componenti-unione-errore-42",
        "TalecTale0DueComponentiUnioneParametroRisultatoDiretto",
        "TalecRIG1DueComponentiUnioneParametroRisultatoDaT0Z",
    )
    (
        t0z_due_componenti_successo,
        rig1_due_componenti_successo,
        talo_due_componenti_successo,
        seedbc_frontend_due_componenti_successo,
        seedbc_rig1_due_componenti_successo,
        seedbc_backend_due_componenti_successo,
        seedbc_link_due_componenti_successo,
    ) = prova_risultato_interprocedurale(
        sorgente_due_componenti.replace("errore(7)", "successo(24)", 1),
        24,
        "due-componenti-unione-successo-24",
        "TalecTale0DueComponentiUnioneParametroRisultatoDiretto",
        "TalecRIG1DueComponentiUnioneParametroRisultatoDaT0Z",
    )
    (
        t0z_due_componenti_30,
        rig1_due_componenti_30,
        talo_due_componenti_30,
        seedbc_frontend_due_componenti_30,
        seedbc_rig1_due_componenti_30,
        seedbc_backend_due_componenti_30,
        seedbc_link_due_componenti_30,
    ) = prova_risultato_interprocedurale(
        sorgente_due_componenti.replace(
            "gestisce(esito, 10, 6)", "gestisce(esito, 10, 10)", 1
        ),
        30,
        "due-componenti-unione-errore-30",
        "TalecTale0DueComponentiUnioneParametroRisultatoDiretto",
        "TalecRIG1DueComponentiUnioneParametroRisultatoDaT0Z",
    )
    if (
        len(t0z_due_componenti) != 403
        or len(rig1_due_componenti) != 417
        or len(talo_due_componenti) != 779
        or rig1_due_componenti == rig1_riuso_post_unione
        or talo_due_componenti == talo_riuso_post_unione
    ):
        raise AssertionError(
            "le due componenti non restano osservabili nella catena Seed"
        )
    sorgente_risultato_composto_unione = (
        semantica.VETTORE_RISULTATO_COMPOSTO_ATTRAVERSO_UNIONE.read_text(
            encoding="utf-8"
        )
    )
    (
        t0z_risultato_composto_unione,
        rig1_risultato_composto_unione,
        talo_risultato_composto_unione,
        seedbc_frontend_risultato_composto_unione,
        seedbc_rig1_risultato_composto_unione,
        seedbc_backend_risultato_composto_unione,
        seedbc_link_risultato_composto_unione,
    ) = prova_risultato_interprocedurale(
        sorgente_risultato_composto_unione,
        42,
        "composto-unione-errore-42",
        "TalecTale0RisultatoCompostoAttraversoUnioneDiretto",
        "TalecRIG1RisultatoCompostoAttraversoUnioneDaT0Z",
    )
    (
        t0z_risultato_composto_unione_successo,
        rig1_risultato_composto_unione_successo,
        talo_risultato_composto_unione_successo,
        seedbc_frontend_risultato_composto_unione_successo,
        seedbc_rig1_risultato_composto_unione_successo,
        seedbc_backend_risultato_composto_unione_successo,
        seedbc_link_risultato_composto_unione_successo,
    ) = prova_risultato_interprocedurale(
        sorgente_risultato_composto_unione.replace(
            "errore(7)", "successo(24)", 1
        ),
        24,
        "composto-unione-successo-24",
        "TalecTale0RisultatoCompostoAttraversoUnioneDiretto",
        "TalecRIG1RisultatoCompostoAttraversoUnioneDaT0Z",
    )
    (
        t0z_risultato_composto_unione_30,
        rig1_risultato_composto_unione_30,
        talo_risultato_composto_unione_30,
        seedbc_frontend_risultato_composto_unione_30,
        seedbc_rig1_risultato_composto_unione_30,
        seedbc_backend_risultato_composto_unione_30,
        seedbc_link_risultato_composto_unione_30,
    ) = prova_risultato_interprocedurale(
        sorgente_risultato_composto_unione.replace(
            "42 uguale 0", "42 uguale 42", 1
        ),
        30,
        "composto-unione-ramo-vero-30",
        "TalecTale0RisultatoCompostoAttraversoUnioneDiretto",
        "TalecRIG1RisultatoCompostoAttraversoUnioneDaT0Z",
    )
    if (
        len(t0z_risultato_composto_unione) != 160
        or len(rig1_risultato_composto_unione) != 325
        or len(talo_risultato_composto_unione) != 610
        or rig1_risultato_composto_unione == rig1_due_componenti
        or talo_risultato_composto_unione == talo_due_componenti
    ):
        raise AssertionError(
            "il risultato composto non resta osservabile attraverso l'unione"
        )
    sorgente_due_risultati_locali = (
        semantica.VETTORE_DUE_RISULTATI_LOCALI_COMPOSTI.read_text(
            encoding="utf-8"
        )
    )
    (
        t0z_due_risultati_locali,
        rig1_due_risultati_locali,
        talo_due_risultati_locali,
        seedbc_frontend_due_risultati_locali,
        seedbc_rig1_due_risultati_locali,
        seedbc_backend_due_risultati_locali,
        seedbc_link_due_risultati_locali,
    ) = prova_risultato_interprocedurale(
        sorgente_due_risultati_locali,
        42,
        "due-risultati-locali-42",
        "TalecTale0DueRisultatiLocaliCompostiDiretto",
        "TalecRIG1DueRisultatiLocaliCompostiDaT0Z",
    )
    (
        t0z_due_risultati_locali_30,
        rig1_due_risultati_locali_30,
        talo_due_risultati_locali_30,
        seedbc_frontend_due_risultati_locali_30,
        seedbc_rig1_due_risultati_locali_30,
        seedbc_backend_due_risultati_locali_30,
        seedbc_link_due_risultati_locali_30,
    ) = prova_risultato_interprocedurale(
        sorgente_due_risultati_locali.replace(
            "errore(7)", "successo(30)", 1
        ),
        30,
        "due-risultati-locali-primo-30",
        "TalecTale0DueRisultatiLocaliCompostiDiretto",
        "TalecRIG1DueRisultatiLocaliCompostiDaT0Z",
    )
    (
        t0z_due_risultati_locali_24,
        rig1_due_risultati_locali_24,
        talo_due_risultati_locali_24,
        seedbc_frontend_due_risultati_locali_24,
        seedbc_rig1_due_risultati_locali_24,
        seedbc_backend_due_risultati_locali_24,
        seedbc_link_due_risultati_locali_24,
    ) = prova_risultato_interprocedurale(
        sorgente_due_risultati_locali.replace(
            "successo(42)", "errore(9)", 1
        ),
        24,
        "due-risultati-locali-ripiego-24",
        "TalecTale0DueRisultatiLocaliCompostiDiretto",
        "TalecRIG1DueRisultatiLocaliCompostiDaT0Z",
    )
    if (
        len(t0z_due_risultati_locali) != 176
        or len(rig1_due_risultati_locali) != 330
        or len(talo_due_risultati_locali) != 585
        or rig1_due_risultati_locali == rig1_risultato_composto_unione
        or talo_due_risultati_locali == talo_risultato_composto_unione
    ):
        raise AssertionError(
            "i due risultati locali non restano distinti nella catena Seed"
        )
    sorgente_inoltro_due_risultati = (
        semantica.VETTORE_INOLTRO_DUE_RISULTATI_COMPOSTI.read_text(
            encoding="utf-8"
        )
    )
    (
        t0z_inoltro_due_risultati,
        rig1_inoltro_due_risultati,
        talo_inoltro_due_risultati,
        seedbc_frontend_inoltro_due_risultati,
        seedbc_rig1_inoltro_due_risultati,
        seedbc_backend_inoltro_due_risultati,
        seedbc_link_inoltro_due_risultati,
    ) = prova_risultato_interprocedurale(
        sorgente_inoltro_due_risultati,
        42,
        "inoltro-due-risultati-42",
        "TalecTale0InoltroDueRisultatiCompostiDiretto",
        "TalecRIG1InoltroDueRisultatiCompostiDaT0Z",
    )
    (
        t0z_inoltro_due_risultati_30,
        rig1_inoltro_due_risultati_30,
        talo_inoltro_due_risultati_30,
        seedbc_frontend_inoltro_due_risultati_30,
        seedbc_rig1_inoltro_due_risultati_30,
        seedbc_backend_inoltro_due_risultati_30,
        seedbc_link_inoltro_due_risultati_30,
    ) = prova_risultato_interprocedurale(
        sorgente_inoltro_due_risultati.replace(
            "errore(7)", "successo(30)", 1
        ),
        30,
        "inoltro-due-risultati-primo-30",
        "TalecTale0InoltroDueRisultatiCompostiDiretto",
        "TalecRIG1InoltroDueRisultatiCompostiDaT0Z",
    )
    (
        t0z_inoltro_due_risultati_24,
        rig1_inoltro_due_risultati_24,
        talo_inoltro_due_risultati_24,
        seedbc_frontend_inoltro_due_risultati_24,
        seedbc_rig1_inoltro_due_risultati_24,
        seedbc_backend_inoltro_due_risultati_24,
        seedbc_link_inoltro_due_risultati_24,
    ) = prova_risultato_interprocedurale(
        sorgente_inoltro_due_risultati.replace(
            "successo(42)", "errore(9)", 1
        ),
        24,
        "inoltro-due-risultati-ripiego-24",
        "TalecTale0InoltroDueRisultatiCompostiDiretto",
        "TalecRIG1InoltroDueRisultatiCompostiDaT0Z",
    )
    if (
        len(t0z_inoltro_due_risultati) != 242
        or len(rig1_inoltro_due_risultati) != 394
        or len(talo_inoltro_due_risultati) != 730
        or rig1_inoltro_due_risultati == rig1_due_risultati_locali
        or talo_inoltro_due_risultati == talo_due_risultati_locali
    ):
        raise AssertionError(
            "i due risultati non attraversano distintamente il confine di chiamata"
        )
    sorgente_ripiego_inoltro = (
        semantica.VETTORE_RIPIEGO_SCALARE_INOLTRO_DUE_RISULTATI_COMPOSTI
        .read_text(encoding="utf-8")
    )
    catena_ripiego_inoltro = prova_risultato_interprocedurale(
        sorgente_ripiego_inoltro,
        42,
        "ripiego-inoltro-due-risultati-42",
        "TalecTale0RipiegoScalareInoltroDueRisultatiCompostiDiretto",
        "TalecRIG1RipiegoScalareInoltroDueRisultatiCompostiDaT0Z",
    )
    catena_ripiego_inoltro_30 = prova_risultato_interprocedurale(
        sorgente_ripiego_inoltro.replace("errore(7)", "successo(30)", 1),
        30,
        "ripiego-inoltro-due-risultati-primo-30",
        "TalecTale0RipiegoScalareInoltroDueRisultatiCompostiDiretto",
        "TalecRIG1RipiegoScalareInoltroDueRisultatiCompostiDaT0Z",
    )
    sorgente_ripiego_inoltro_errore = sorgente_ripiego_inoltro.replace(
        "successo(42)", "errore(9)", 1
    )
    catena_ripiego_inoltro_24 = prova_risultato_interprocedurale(
        sorgente_ripiego_inoltro_errore,
        24,
        "ripiego-inoltro-due-risultati-ripiego-24",
        "TalecTale0RipiegoScalareInoltroDueRisultatiCompostiDiretto",
        "TalecRIG1RipiegoScalareInoltroDueRisultatiCompostiDaT0Z",
    )
    catena_ripiego_inoltro_37 = prova_risultato_interprocedurale(
        sorgente_ripiego_inoltro_errore.replace(
            "gestisce(primo, secondo, 24)",
            "gestisce(primo, secondo, 37)",
            1,
        ),
        37,
        "ripiego-inoltro-due-risultati-ripiego-37",
        "TalecTale0RipiegoScalareInoltroDueRisultatiCompostiDiretto",
        "TalecRIG1RipiegoScalareInoltroDueRisultatiCompostiDaT0Z",
    )
    (
        t0z_ripiego_inoltro,
        rig1_ripiego_inoltro,
        talo_ripiego_inoltro,
        seedbc_frontend_ripiego_inoltro,
        seedbc_rig1_ripiego_inoltro,
        seedbc_backend_ripiego_inoltro,
        seedbc_link_ripiego_inoltro,
    ) = catena_ripiego_inoltro
    if (
        len(t0z_ripiego_inoltro) != 261
        or len(rig1_ripiego_inoltro) != 402
        or len(talo_ripiego_inoltro) != 746
        or rig1_ripiego_inoltro == rig1_inoltro_due_risultati
        or talo_ripiego_inoltro == talo_inoltro_due_risultati
    ):
        raise AssertionError("il ripiego scalare non usa il quinto slot ABI")
    sorgente_verifiche_parametriche = (
        semantica.VETTORE_VERIFICHE_PARAMETRICHE_RISULTATI_INOLTRATI
        .read_text(encoding="utf-8")
    )
    catena_verifiche_parametriche = prova_risultato_interprocedurale(
        sorgente_verifiche_parametriche,
        42,
        "verifiche-parametriche-risultati-inoltrati-42",
        "TalecTale0VerificheParametricheRisultatiInoltratiDiretto",
        "TalecRIG1VerificheParametricheRisultatiInoltratiDaT0Z",
    )
    catena_verifiche_parametriche_30 = prova_risultato_interprocedurale(
        sorgente_verifiche_parametriche.replace(
            "verificaSintassi(7)", "verificaSintassi(0)", 1
        ),
        30,
        "verifiche-parametriche-prima-successo-30",
        "TalecTale0VerificheParametricheRisultatiInoltratiDiretto",
        "TalecRIG1VerificheParametricheRisultatiInoltratiDaT0Z",
    )
    sorgente_verifiche_parametriche_errore = (
        sorgente_verifiche_parametriche.replace(
            "verificaTipi(0)", "verificaTipi(9)", 1
        )
    )
    catena_verifiche_parametriche_24 = prova_risultato_interprocedurale(
        sorgente_verifiche_parametriche_errore,
        24,
        "verifiche-parametriche-entrambe-errore-24",
        "TalecTale0VerificheParametricheRisultatiInoltratiDiretto",
        "TalecRIG1VerificheParametricheRisultatiInoltratiDaT0Z",
    )
    catena_verifiche_parametriche_37 = prova_risultato_interprocedurale(
        sorgente_verifiche_parametriche_errore.replace(
            "gestisce(primo, secondo, 24)",
            "gestisce(primo, secondo, 37)",
            1,
        ),
        37,
        "verifiche-parametriche-entrambe-errore-37",
        "TalecTale0VerificheParametricheRisultatiInoltratiDiretto",
        "TalecRIG1VerificheParametricheRisultatiInoltratiDaT0Z",
    )
    (
        t0z_verifiche_parametriche,
        rig1_verifiche_parametriche,
        talo_verifiche_parametriche,
        seedbc_frontend_verifiche_parametriche,
        seedbc_rig1_verifiche_parametriche,
        seedbc_backend_verifiche_parametriche,
        seedbc_link_verifiche_parametriche,
    ) = catena_verifiche_parametriche
    if (
        len(t0z_verifiche_parametriche) != 394
        or len(rig1_verifiche_parametriche) != 643
        or len(talo_verifiche_parametriche) != 1003
        or rig1_verifiche_parametriche == rig1_ripiego_inoltro
        or talo_verifiche_parametriche == talo_ripiego_inoltro
    ):
        raise AssertionError("le verifiche parametriche non restano distinte")
    sorgente_verifiche_fase = (
        semantica.VETTORE_VERIFICHE_FASE_ATTESO_OSSERVATO_RISULTATI_INOLTRATI
        .read_text(encoding="utf-8")
    )
    catena_verifiche_fase = prova_risultato_interprocedurale(
        sorgente_verifiche_fase,
        42,
        "verifiche-fase-atteso-osservato-42",
        "TalecTale0VerificheFaseAttesoOsservatoRisultatiInoltratiDiretto",
        "TalecRIG1VerificheFaseAttesoOsservatoRisultatiInoltratiDaT0Z",
    )
    catena_verifiche_fase_30 = prova_risultato_interprocedurale(
        sorgente_verifiche_fase.replace(
            "verificaSintassi(4, 7)", "verificaSintassi(4, 4)", 1
        ),
        30,
        "verifiche-fase-prima-successo-30",
        "TalecTale0VerificheFaseAttesoOsservatoRisultatiInoltratiDiretto",
        "TalecRIG1VerificheFaseAttesoOsservatoRisultatiInoltratiDaT0Z",
    )
    sorgente_verifiche_fase_errore = sorgente_verifiche_fase.replace(
        "verificaTipi(2, 2)", "verificaTipi(2, 9)", 1
    )
    catena_verifiche_fase_24 = prova_risultato_interprocedurale(
        sorgente_verifiche_fase_errore,
        24,
        "verifiche-fase-entrambe-errore-24",
        "TalecTale0VerificheFaseAttesoOsservatoRisultatiInoltratiDiretto",
        "TalecRIG1VerificheFaseAttesoOsservatoRisultatiInoltratiDaT0Z",
    )
    catena_verifiche_fase_37 = prova_risultato_interprocedurale(
        sorgente_verifiche_fase_errore.replace(
            "gestisce(primo, secondo, 24)",
            "gestisce(primo, secondo, 37)", 1,
        ),
        37,
        "verifiche-fase-entrambe-errore-37",
        "TalecTale0VerificheFaseAttesoOsservatoRisultatiInoltratiDiretto",
        "TalecRIG1VerificheFaseAttesoOsservatoRisultatiInoltratiDaT0Z",
    )
    (
        t0z_verifiche_fase,
        rig1_verifiche_fase,
        talo_verifiche_fase,
        seedbc_frontend_verifiche_fase,
        seedbc_rig1_verifiche_fase,
        seedbc_backend_verifiche_fase,
        seedbc_link_verifiche_fase,
    ) = catena_verifiche_fase
    if (
        len(t0z_verifiche_fase) != 436
        or len(rig1_verifiche_fase) != 659
        or len(talo_verifiche_fase) != 1035
        or rig1_verifiche_fase == rig1_verifiche_parametriche
        or talo_verifiche_fase == talo_verifiche_parametriche
    ):
        raise AssertionError("le verifiche di fase non restano distinte")
    sorgente_osservazioni_fase = (
        semantica.VETTORE_OSSERVAZIONI_FASE_CALCOLATE_RISULTATI_INOLTRATI
        .read_text(encoding="utf-8")
    )
    catena_osservazioni_fase = prova_risultato_interprocedurale(
        sorgente_osservazioni_fase,
        42,
        "osservazioni-fase-calcolate-42",
        "TalecTale0OsservazioniFaseCalcolateRisultatiInoltratiDiretto",
        "TalecRIG1OsservazioniFaseCalcolateRisultatiInoltratiDaT0Z",
    )
    catena_osservazioni_fase_30 = prova_risultato_interprocedurale(
        sorgente_osservazioni_fase.replace(
            "restituisce 3 più 4.", "restituisce 2 più 2.", 1
        ),
        30,
        "osservazioni-fase-prima-successo-30",
        "TalecTale0OsservazioniFaseCalcolateRisultatiInoltratiDiretto",
        "TalecRIG1OsservazioniFaseCalcolateRisultatiInoltratiDaT0Z",
    )
    sorgente_osservazioni_fase_errore = sorgente_osservazioni_fase.replace(
        "restituisce 1 più 1.", "restituisce 2 più 2.", 1
    )
    catena_osservazioni_fase_24 = prova_risultato_interprocedurale(
        sorgente_osservazioni_fase_errore,
        24,
        "osservazioni-fase-entrambe-errore-24",
        "TalecTale0OsservazioniFaseCalcolateRisultatiInoltratiDiretto",
        "TalecRIG1OsservazioniFaseCalcolateRisultatiInoltratiDaT0Z",
    )
    catena_osservazioni_fase_37 = prova_risultato_interprocedurale(
        sorgente_osservazioni_fase_errore.replace(
            "gestisce(primo, secondo, 24)",
            "gestisce(primo, secondo, 37)", 1,
        ),
        37,
        "osservazioni-fase-entrambe-errore-37",
        "TalecTale0OsservazioniFaseCalcolateRisultatiInoltratiDiretto",
        "TalecRIG1OsservazioniFaseCalcolateRisultatiInoltratiDaT0Z",
    )
    (
        t0z_osservazioni_fase,
        rig1_osservazioni_fase,
        talo_osservazioni_fase,
        seedbc_frontend_osservazioni_fase,
        seedbc_rig1_osservazioni_fase,
        seedbc_backend_osservazioni_fase,
        seedbc_link_osservazioni_fase,
    ) = catena_osservazioni_fase
    if (
        len(t0z_osservazioni_fase) != 538
        or len(rig1_osservazioni_fase) != 793
        or len(talo_osservazioni_fase) != 1255
        or rig1_osservazioni_fase == rig1_verifiche_fase
        or talo_osservazioni_fase == talo_verifiche_fase
    ):
        raise AssertionError("le osservazioni di fase non restano distinte")
    sorgente_osservazioni_nomi = (
        ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico"
        / "osservazioni-fase-nomi-parametrici.tale"
    ).read_text(encoding="utf-8")
    catena_osservazioni_nomi = prova_risultato_interprocedurale(
        sorgente_osservazioni_nomi,
        42,
        "osservazioni-fase-nomi-parametrici-42",
        "TalecTale0OsservazioniFaseCalcolateRisultatiInoltratiDiretto",
        "TalecRIG1OsservazioniFaseCalcolateRisultatiInoltratiDaT0Z",
    )
    (
        t0z_osservazioni_nomi,
        rig1_osservazioni_nomi,
        talo_osservazioni_nomi,
        seedbc_frontend_osservazioni_nomi,
        seedbc_rig1_osservazioni_nomi,
        seedbc_backend_osservazioni_nomi,
        seedbc_link_osservazioni_nomi,
    ) = catena_osservazioni_nomi
    if (
        len(t0z_osservazioni_nomi) != 534
        or len(rig1_osservazioni_nomi) != 789
        or b"sondaSintassi" not in t0z_osservazioni_nomi
        or b"sondaTipi" not in t0z_osservazioni_nomi
        or b"sondaSintassi" not in rig1_osservazioni_nomi
        or b"sondaTipi" not in rig1_osservazioni_nomi
    ):
        raise AssertionError("i nomi degli osservatori non attraversano la catena VM")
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
        f"OK  macchina Seed: coppia TALE → T0Z1 diretto → RIG1 "
        f"{len(rig1_prodotto_sorgente)} byte → TALO "
        f"{len(talo_prodotto_sorgente)} byte → Mach-O → uscita 42; "
        f"seedbc transitorio {len(seedbc_frontend_prodotto)} byte "
        f"(migrato {len(seedbc_frontend_prodotto_migrato)} byte)"
    )
    print(
        f"OK  macchina Seed: prodotto nominato TALE → T0Z1 diretto → RIG1 "
        f"{len(rig1_prodotto_nominato)} byte → TALO "
        f"{len(talo_prodotto_nominato)} byte → Mach-O → uscita 42; "
        f"seedbc transitorio {len(seedbc_frontend_prodotto_nominato)} byte "
        f"(migrato {len(seedbc_frontend_prodotto_nominato_migrato)} byte)"
    )
    print(
        f"OK  macchina Seed: prodotto riusato TALE → legame T0Z1 diretto → RIG1 "
        f"{len(rig1_prodotto_riusato)} byte → TALO "
        f"{len(talo_prodotto_riusato)} byte → Mach-O → uscita 42; "
        f"seedbc transitorio {len(seedbc_frontend_prodotto_riusato)} byte "
        f"(migrato {len(seedbc_frontend_prodotto_riusato_migrato)} byte)"
    )
    print(
        f"OK  macchina Seed: prodotto calcolato TALE → T0Z1 diretto → RIG1 "
        f"{len(rig1_prodotto_calcolato)} byte → TALO "
        f"{len(talo_prodotto_calcolato)} byte → Mach-O → uscita 42; "
        f"seedbc transitorio {len(seedbc_frontend_prodotto_calcolato)} byte"
    )
    print(
        f"OK  macchina Seed: prodotto con legame TALE → T0Z1 diretto → RIG1 "
        f"{len(rig1_prodotto_con_legame)} byte → TALO "
        f"{len(talo_prodotto_con_legame)} byte → Mach-O → uscita 42; "
        f"seedbc transitorio {len(seedbc_frontend_prodotto_con_legame)} byte"
    )
    print(
        f"OK  macchina Seed: prodotto con due legami TALE → T0Z1 diretto → RIG1 "
        f"{len(rig1_prodotto_con_due_legami)} byte → TALO "
        f"{len(talo_prodotto_con_due_legami)} byte → Mach-O → uscita 42; "
        f"seedbc transitorio {len(seedbc_frontend_prodotto_con_due_legami)} byte"
    )
    print(
        f"OK  macchina Seed: prodotto parametrico TALE → T0Z1 diretto → RIG1 "
        f"{len(rig1_prodotto_con_parametro)} byte → TALO "
        f"{len(talo_prodotto_con_parametro)} byte → Mach-O → uscita 42; "
        f"seedbc transitorio {len(seedbc_frontend_prodotto_con_parametro)} byte"
    )
    print(
        f"OK  macchina Seed: prodotto con due parametri TALE → T0Z1 diretto → RIG1 "
        f"{len(rig1_prodotto_con_due_parametri)} byte → TALO "
        f"{len(talo_prodotto_con_due_parametri)} byte → Mach-O → uscita 42; "
        f"seedbc transitorio {len(seedbc_frontend_prodotto_con_due_parametri)} byte"
    )
    print(
        f"OK  macchina Seed: prodotto composto TALE → T0Z1 diretto → RIG1 "
        f"{len(rig1_prodotto_composto)} byte → TALO "
        f"{len(talo_prodotto_composto)} byte → Mach-O → uscita 42; "
        f"seedbc transitorio {len(seedbc_frontend_prodotto_composto)} byte"
    )
    print(
        f"OK  macchina Seed: prodotto composto nominato TALE → T0Z1 diretto → RIG1 "
        f"{len(rig1_prodotto_composto_nominato)} byte → TALO "
        f"{len(talo_prodotto_composto_nominato)} byte → Mach-O → uscita 42; "
        f"seedbc transitorio {len(seedbc_frontend_prodotto_composto_nominato)} byte"
    )
    print(
        f"OK  macchina Seed: due risultati calcolati TALE → T0Z1 diretto → RIG1 "
        f"{len(rig1_due_risultati_calcolati)} byte → TALO "
        f"{len(talo_due_risultati_calcolati)} byte → Mach-O → uscita 42; "
        f"seedbc transitorio {len(seedbc_frontend_due_risultati_calcolati)} byte"
    )
    print(
        f"OK  macchina Seed: due risultati calcolati nominati TALE → due legami T0Z1 → RIG1 "
        f"{len(rig1_due_risultati_calcolati_nominati)} byte → TALO "
        f"{len(talo_due_risultati_calcolati_nominati)} byte → Mach-O → uscita 42; "
        f"seedbc transitorio {len(seedbc_frontend_due_risultati_calcolati_nominati)} byte"
    )
    print(
        f"OK  macchina Seed: due produttori distinti TALE → due legami T0Z1 → RIG1 "
        f"{len(rig1_due_produttori_distinti)} byte → TALO "
        f"{len(talo_due_produttori_distinti)} byte → Mach-O → uscita 42; "
        f"seedbc transitorio {len(seedbc_frontend_due_produttori_distinti)} byte"
    )
    print(
        f"OK  macchina Seed: riuso interprocedurale TALE → ventaglio T0Z1 → RIG1 "
        f"{len(rig1_riuso_risultato)} byte → TALO "
        f"{len(talo_riuso_risultato)} byte → Mach-O → uscita 42; "
        f"seedbc transitorio {len(seedbc_frontend_riuso_risultato)} byte"
    )
    print(
        f"OK  macchina Seed: due consumatori TALE → diamante T0Z1 → RIG1 "
        f"{len(rig1_ricomposizione)} byte → TALO "
        f"{len(talo_ricomposizione)} byte → Mach-O → uscita 42; "
        f"seedbc transitorio {len(seedbc_frontend_ricomposizione)} byte"
    )
    print(
        "OK  macchina Seed: ventaglio condizionale TALE → "
        f"T0Z1 diretta {len(t0z_ventaglio_condizionale)} byte → "
        f"RIG1 {len(rig1_ventaglio_condizionale)} byte → "
        f"TALO {len(talo_ventaglio_condizionale)} byte → Mach-O → uscita 42; "
        "quattro stadi Seed osservabili "
        f"{len(seedbc_frontend_ventaglio_condizionale)}/"
        f"{len(seedbc_rig1_ventaglio_condizionale)}/"
        f"{len(seedbc_backend_ventaglio_condizionale)}/"
        f"{len(seedbc_link_ventaglio_condizionale)} byte; T0K1 solo oracolo storico"
    )
    print(
        "OK  macchina Seed: risultato interprocedurale TALE → "
        f"T0Z1 {len(t0z_risultato)} byte → RIG1 {len(rig1_risultato)} byte → "
        f"TALO {len(talo_risultato)} byte → Mach-O; errore → 42 e successo → 24; "
        "quattro stadi Seed osservabili "
        f"{len(seedbc_frontend_risultato)}/{len(seedbc_rig1_risultato)}/"
        f"{len(seedbc_backend_risultato)}/{len(seedbc_link_risultato)} byte, "
        "variante successo "
        f"{len(seedbc_frontend_successo)}/{len(seedbc_rig1_successo)}/"
        f"{len(seedbc_backend_successo)}/{len(seedbc_link_successo)} byte"
    )
    print(
        "OK  macchina Seed: risultato locale TALE → "
        f"T0Z1 {len(t0z_risultato_locale)} byte → RIG1 {len(rig1_risultato_locale)} byte → "
        f"TALO {len(talo_risultato_locale)} byte → Mach-O; errore → 42 e successo → 24; "
        "quattro stadi Seed osservabili "
        f"{len(seedbc_frontend_risultato_locale)}/{len(seedbc_rig1_risultato_locale)}/"
        f"{len(seedbc_backend_risultato_locale)}/{len(seedbc_link_risultato_locale)} byte, "
        "variante successo "
        f"{len(seedbc_frontend_risultato_locale_successo)}/{len(seedbc_rig1_risultato_locale_successo)}/"
        f"{len(seedbc_backend_risultato_locale_successo)}/{len(seedbc_link_risultato_locale_successo)} byte"
    )
    print(
        "OK  macchina Seed: parametro risultato TALE → "
        f"T0Z1 {len(t0z_parametro_risultato)} byte → "
        f"RIG1 {len(rig1_parametro_risultato)} byte → "
        f"TALO {len(talo_parametro_risultato)} byte → Mach-O; "
        "errore → 42 e successo → 24; quattro stadi Seed osservabili "
        f"{len(seedbc_frontend_parametro_risultato)}/"
        f"{len(seedbc_rig1_parametro_risultato)}/"
        f"{len(seedbc_backend_parametro_risultato)}/"
        f"{len(seedbc_link_parametro_risultato)} byte, variante successo "
        f"{len(seedbc_frontend_parametro_risultato_successo)}/"
        f"{len(seedbc_rig1_parametro_risultato_successo)}/"
        f"{len(seedbc_backend_parametro_risultato_successo)}/"
        f"{len(seedbc_link_parametro_risultato_successo)} byte"
    )
    print(
        "OK  macchina Seed: ripiego parametro TALE → "
        f"T0Z1 {len(t0z_ripiego_parametro)} byte → "
        f"RIG1 {len(rig1_ripiego_parametro)} byte → "
        f"TALO {len(talo_ripiego_parametro)} byte → Mach-O; "
        "errore → 42/37 e successo → 24; quattro stadi Seed osservabili "
        f"{len(seedbc_frontend_ripiego_parametro)}/"
        f"{len(seedbc_rig1_ripiego_parametro)}/"
        f"{len(seedbc_backend_ripiego_parametro)}/"
        f"{len(seedbc_link_ripiego_parametro)} byte, variante successo "
        f"{len(seedbc_frontend_ripiego_parametro_successo)}/"
        f"{len(seedbc_rig1_ripiego_parametro_successo)}/"
        f"{len(seedbc_backend_ripiego_parametro_successo)}/"
        f"{len(seedbc_link_ripiego_parametro_successo)} byte, ripiego 37 "
        f"{len(seedbc_frontend_ripiego_parametro_37)}/"
        f"{len(seedbc_rig1_ripiego_parametro_37)}/"
        f"{len(seedbc_backend_ripiego_parametro_37)}/"
        f"{len(seedbc_link_ripiego_parametro_37)} byte"
    )
    print(
        "OK  macchina Seed: ripiego calcolato TALE → "
        f"T0Z1 {len(t0z_ripiego_calcolato)} byte → "
        f"RIG1 {len(rig1_ripiego_calcolato)} byte → "
        f"TALO {len(talo_ripiego_calcolato)} byte → Mach-O; "
        "errore → 42/37 e successo → 24; quattro stadi Seed osservabili "
        f"{len(seedbc_frontend_ripiego_calcolato)}/"
        f"{len(seedbc_rig1_ripiego_calcolato)}/"
        f"{len(seedbc_backend_ripiego_calcolato)}/"
        f"{len(seedbc_link_ripiego_calcolato)} byte, variante successo "
        f"{len(seedbc_frontend_ripiego_calcolato_successo)}/"
        f"{len(seedbc_rig1_ripiego_calcolato_successo)}/"
        f"{len(seedbc_backend_ripiego_calcolato_successo)}/"
        f"{len(seedbc_link_ripiego_calcolato_successo)} byte, ripiego 37 "
        f"{len(seedbc_frontend_ripiego_calcolato_37)}/"
        f"{len(seedbc_rig1_ripiego_calcolato_37)}/"
        f"{len(seedbc_backend_ripiego_calcolato_37)}/"
        f"{len(seedbc_link_ripiego_calcolato_37)} byte"
    )
    print(
        "OK  macchina Seed: ripiego locale calcolato TALE → "
        f"T0Z1 {len(t0z_ripiego_locale_calcolato)} byte → "
        f"RIG1 {len(rig1_ripiego_locale_calcolato)} byte → "
        f"TALO {len(talo_ripiego_locale_calcolato)} byte → Mach-O; "
        "errore → 42/37 e successo → 24; legame puro eliminato; quattro stadi Seed osservabili "
        f"{len(seedbc_frontend_ripiego_locale_calcolato)}/"
        f"{len(seedbc_rig1_ripiego_locale_calcolato)}/"
        f"{len(seedbc_backend_ripiego_locale_calcolato)}/"
        f"{len(seedbc_link_ripiego_locale_calcolato)} byte, variante successo "
        f"{len(seedbc_frontend_ripiego_locale_calcolato_successo)}/"
        f"{len(seedbc_rig1_ripiego_locale_calcolato_successo)}/"
        f"{len(seedbc_backend_ripiego_locale_calcolato_successo)}/"
        f"{len(seedbc_link_ripiego_locale_calcolato_successo)} byte, ripiego 37 "
        f"{len(seedbc_frontend_ripiego_locale_calcolato_37)}/"
        f"{len(seedbc_rig1_ripiego_locale_calcolato_37)}/"
        f"{len(seedbc_backend_ripiego_locale_calcolato_37)}/"
        f"{len(seedbc_link_ripiego_locale_calcolato_37)} byte"
    )
    print(
        "OK  macchina Seed: due legami di ripiego TALE → "
        f"T0Z1 {len(t0z_due_legami_ripiego)} byte → "
        f"RIG1 {len(rig1_due_legami_ripiego)} byte → "
        f"TALO {len(talo_due_legami_ripiego)} byte → Mach-O; "
        "errore → 42/37 e successo → 24; alias puro eliminato; quattro stadi Seed osservabili "
        f"{len(seedbc_frontend_due_legami_ripiego)}/"
        f"{len(seedbc_rig1_due_legami_ripiego)}/"
        f"{len(seedbc_backend_due_legami_ripiego)}/"
        f"{len(seedbc_link_due_legami_ripiego)} byte, variante successo "
        f"{len(seedbc_frontend_due_legami_ripiego_successo)}/"
        f"{len(seedbc_rig1_due_legami_ripiego_successo)}/"
        f"{len(seedbc_backend_due_legami_ripiego_successo)}/"
        f"{len(seedbc_link_due_legami_ripiego_successo)} byte, ripiego 37 "
        f"{len(seedbc_frontend_due_legami_ripiego_37)}/"
        f"{len(seedbc_rig1_due_legami_ripiego_37)}/"
        f"{len(seedbc_backend_due_legami_ripiego_37)}/"
        f"{len(seedbc_link_due_legami_ripiego_37)} byte"
    )
    print(
        "OK  macchina Seed: due calcoli di ripiego TALE → "
        f"T0Z1 {len(t0z_due_calcoli_ripiego)} byte → "
        f"RIG1 {len(rig1_due_calcoli_ripiego)} byte → "
        f"TALO {len(talo_due_calcoli_ripiego)} byte → Mach-O; "
        "errore → 42/37 e successo → 24; due somme dipendenti osservabili; quattro stadi Seed osservabili "
        f"{len(seedbc_frontend_due_calcoli_ripiego)}/"
        f"{len(seedbc_rig1_due_calcoli_ripiego)}/"
        f"{len(seedbc_backend_due_calcoli_ripiego)}/"
        f"{len(seedbc_link_due_calcoli_ripiego)} byte, variante successo "
        f"{len(seedbc_frontend_due_calcoli_ripiego_successo)}/"
        f"{len(seedbc_rig1_due_calcoli_ripiego_successo)}/"
        f"{len(seedbc_backend_due_calcoli_ripiego_successo)}/"
        f"{len(seedbc_link_due_calcoli_ripiego_successo)} byte, ripiego 37 "
        f"{len(seedbc_frontend_due_calcoli_ripiego_37)}/"
        f"{len(seedbc_rig1_due_calcoli_ripiego_37)}/"
        f"{len(seedbc_backend_due_calcoli_ripiego_37)}/"
        f"{len(seedbc_link_due_calcoli_ripiego_37)} byte"
    )
    print(
        "OK  macchina Seed: riuso locale nel ripiego TALE → "
        f"T0Z1 {len(t0z_riuso_locale_ripiego)} byte → "
        f"RIG1 {len(rig1_riuso_locale_ripiego)} byte → "
        f"TALO {len(talo_riuso_locale_ripiego)} byte → Mach-O; "
        "errore → 42/37 e successo → 24; tre somme e due consumatori osservabili; quattro stadi Seed osservabili "
        f"{len(seedbc_frontend_riuso_locale_ripiego)}/"
        f"{len(seedbc_rig1_riuso_locale_ripiego)}/"
        f"{len(seedbc_backend_riuso_locale_ripiego)}/"
        f"{len(seedbc_link_riuso_locale_ripiego)} byte, variante successo "
        f"{len(seedbc_frontend_riuso_locale_ripiego_successo)}/"
        f"{len(seedbc_rig1_riuso_locale_ripiego_successo)}/"
        f"{len(seedbc_backend_riuso_locale_ripiego_successo)}/"
        f"{len(seedbc_link_riuso_locale_ripiego_successo)} byte, ripiego 37 "
        f"{len(seedbc_frontend_riuso_locale_ripiego_37)}/"
        f"{len(seedbc_rig1_riuso_locale_ripiego_37)}/"
        f"{len(seedbc_backend_riuso_locale_ripiego_37)}/"
        f"{len(seedbc_link_riuso_locale_ripiego_37)} byte"
    )
    print(
        "OK  macchina Seed: riuso locale attraverso blocchi dominati TALE → "
        f"T0Z1 {len(t0z_blocchi_dominati)} byte → "
        f"RIG1 {len(rig1_blocchi_dominati)} byte → "
        f"TALO {len(talo_blocchi_dominati)} byte → Mach-O; "
        "errore vero → 42, errore falso → 37 e successo → 24; definizione dominante condivisa; quattro stadi Seed osservabili "
        f"{len(seedbc_frontend_blocchi_dominati)}/"
        f"{len(seedbc_rig1_blocchi_dominati)}/"
        f"{len(seedbc_backend_blocchi_dominati)}/"
        f"{len(seedbc_link_blocchi_dominati)} byte, variante successo "
        f"{len(seedbc_frontend_blocchi_dominati_successo)}/"
        f"{len(seedbc_rig1_blocchi_dominati_successo)}/"
        f"{len(seedbc_backend_blocchi_dominati_successo)}/"
        f"{len(seedbc_link_blocchi_dominati_successo)} byte, ramo falso 37 "
        f"{len(seedbc_frontend_blocchi_dominati_37)}/"
        f"{len(seedbc_rig1_blocchi_dominati_37)}/"
        f"{len(seedbc_backend_blocchi_dominati_37)}/"
        f"{len(seedbc_link_blocchi_dominati_37)} byte"
    )
    print(
        "OK  macchina Seed: unione locale post-ramo TALE → "
        f"T0Z1 {len(t0z_unione_post_ramo)} byte → "
        f"RIG1 {len(rig1_unione_post_ramo)} byte → "
        f"TALO {len(talo_unione_post_ramo)} byte → Mach-O; "
        "errore falso → 42, errore vero → 40 e successo → 24; valore unito consumato dopo i rami; quattro stadi Seed osservabili "
        f"{len(seedbc_frontend_unione_post_ramo)}/"
        f"{len(seedbc_rig1_unione_post_ramo)}/"
        f"{len(seedbc_backend_unione_post_ramo)}/"
        f"{len(seedbc_link_unione_post_ramo)} byte, variante successo "
        f"{len(seedbc_frontend_unione_post_ramo_successo)}/"
        f"{len(seedbc_rig1_unione_post_ramo_successo)}/"
        f"{len(seedbc_backend_unione_post_ramo_successo)}/"
        f"{len(seedbc_link_unione_post_ramo_successo)} byte, ramo vero 40 "
        f"{len(seedbc_frontend_unione_post_ramo_40)}/"
        f"{len(seedbc_rig1_unione_post_ramo_40)}/"
        f"{len(seedbc_backend_unione_post_ramo_40)}/"
        f"{len(seedbc_link_unione_post_ramo_40)} byte"
    )
    print(
        "OK  macchina Seed: riuso locale nella continuazione dell'unione TALE → "
        f"T0Z1 {len(t0z_riuso_post_unione)} byte → "
        f"RIG1 {len(rig1_riuso_post_unione)} byte → "
        f"TALO {len(talo_riuso_post_unione)} byte → Mach-O; "
        "errore falso → 42, errore vero → 70 e successo → 24; valore unito consumato da due somme; quattro stadi Seed osservabili "
        f"{len(seedbc_frontend_riuso_post_unione)}/"
        f"{len(seedbc_rig1_riuso_post_unione)}/"
        f"{len(seedbc_backend_riuso_post_unione)}/"
        f"{len(seedbc_link_riuso_post_unione)} byte, variante successo "
        f"{len(seedbc_frontend_riuso_post_unione_successo)}/"
        f"{len(seedbc_rig1_riuso_post_unione_successo)}/"
        f"{len(seedbc_backend_riuso_post_unione_successo)}/"
        f"{len(seedbc_link_riuso_post_unione_successo)} byte, ramo vero 70 "
        f"{len(seedbc_frontend_riuso_post_unione_70)}/"
        f"{len(seedbc_rig1_riuso_post_unione_70)}/"
        f"{len(seedbc_backend_riuso_post_unione_70)}/"
        f"{len(seedbc_link_riuso_post_unione_70)} byte"
    )
    print(
        "OK  macchina Seed: due componenti nella stessa unione TALE → "
        f"T0Z1 {len(t0z_due_componenti)} byte → "
        f"RIG1 {len(rig1_due_componenti)} byte → "
        f"TALO {len(talo_due_componenti)} byte → Mach-O; "
        "errore falso → 42, errore vero → 30 e successo → 24; due parametri di blocco copiati in ordine; quattro stadi Seed osservabili "
        f"{len(seedbc_frontend_due_componenti)}/"
        f"{len(seedbc_rig1_due_componenti)}/"
        f"{len(seedbc_backend_due_componenti)}/"
        f"{len(seedbc_link_due_componenti)} byte, variante successo "
        f"{len(seedbc_frontend_due_componenti_successo)}/"
        f"{len(seedbc_rig1_due_componenti_successo)}/"
        f"{len(seedbc_backend_due_componenti_successo)}/"
        f"{len(seedbc_link_due_componenti_successo)} byte, ramo vero 30 "
        f"{len(seedbc_frontend_due_componenti_30)}/"
        f"{len(seedbc_rig1_due_componenti_30)}/"
        f"{len(seedbc_backend_due_componenti_30)}/"
        f"{len(seedbc_link_due_componenti_30)} byte"
    )
    print(
        "OK  macchina Seed: risultato composto attraverso l'unione TALE → "
        f"T0Z1 {len(t0z_risultato_composto_unione)} byte → "
        f"RIG1 {len(rig1_risultato_composto_unione)} byte → "
        f"TALO {len(talo_risultato_composto_unione)} byte → Mach-O; "
        "errore → 42, successo inoltrato → 24 e ramo vero → 30; "
        "variante e contenuto copiati nello stesso parametro di blocco; quattro stadi Seed osservabili "
        f"{len(seedbc_frontend_risultato_composto_unione)}/"
        f"{len(seedbc_rig1_risultato_composto_unione)}/"
        f"{len(seedbc_backend_risultato_composto_unione)}/"
        f"{len(seedbc_link_risultato_composto_unione)} byte, variante successo "
        f"{len(seedbc_frontend_risultato_composto_unione_successo)}/"
        f"{len(seedbc_rig1_risultato_composto_unione_successo)}/"
        f"{len(seedbc_backend_risultato_composto_unione_successo)}/"
        f"{len(seedbc_link_risultato_composto_unione_successo)} byte, ramo vero 30 "
        f"{len(seedbc_frontend_risultato_composto_unione_30)}/"
        f"{len(seedbc_rig1_risultato_composto_unione_30)}/"
        f"{len(seedbc_backend_risultato_composto_unione_30)}/"
        f"{len(seedbc_link_risultato_composto_unione_30)} byte"
    )
    print(
        "OK  macchina Seed: due risultati locali composti TALE → "
        f"T0Z1 {len(t0z_due_risultati_locali)} byte → "
        f"RIG1 {len(rig1_due_risultati_locali)} byte → "
        f"TALO {len(talo_due_risultati_locali)} byte → Mach-O; "
        "secondo successo → 42, primo successo → 30 e doppio errore → 24; "
        "due valori composti conservati e analizzati in ordine; quattro stadi Seed osservabili "
        f"{len(seedbc_frontend_due_risultati_locali)}/"
        f"{len(seedbc_rig1_due_risultati_locali)}/"
        f"{len(seedbc_backend_due_risultati_locali)}/"
        f"{len(seedbc_link_due_risultati_locali)} byte, primo successo "
        f"{len(seedbc_frontend_due_risultati_locali_30)}/"
        f"{len(seedbc_rig1_due_risultati_locali_30)}/"
        f"{len(seedbc_backend_due_risultati_locali_30)}/"
        f"{len(seedbc_link_due_risultati_locali_30)} byte, doppio errore "
        f"{len(seedbc_frontend_due_risultati_locali_24)}/"
        f"{len(seedbc_rig1_due_risultati_locali_24)}/"
        f"{len(seedbc_backend_due_risultati_locali_24)}/"
        f"{len(seedbc_link_due_risultati_locali_24)} byte"
    )
    print(
        "OK  macchina Seed: inoltro di due risultati composti TALE → "
        f"T0Z1 {len(t0z_inoltro_due_risultati)} byte → "
        f"RIG1 {len(rig1_inoltro_due_risultati)} byte → "
        f"TALO {len(talo_inoltro_due_risultati)} byte → Mach-O; "
        "secondo successo → 42, primo successo → 30 e doppio errore → 24; "
        "due valori composti inoltrati in ordine al consumatore; quattro stadi Seed osservabili "
        f"{len(seedbc_frontend_inoltro_due_risultati)}/"
        f"{len(seedbc_rig1_inoltro_due_risultati)}/"
        f"{len(seedbc_backend_inoltro_due_risultati)}/"
        f"{len(seedbc_link_inoltro_due_risultati)} byte, primo successo "
        f"{len(seedbc_frontend_inoltro_due_risultati_30)}/"
        f"{len(seedbc_rig1_inoltro_due_risultati_30)}/"
        f"{len(seedbc_backend_inoltro_due_risultati_30)}/"
        f"{len(seedbc_link_inoltro_due_risultati_30)} byte, doppio errore "
        f"{len(seedbc_frontend_inoltro_due_risultati_24)}/"
        f"{len(seedbc_rig1_inoltro_due_risultati_24)}/"
        f"{len(seedbc_backend_inoltro_due_risultati_24)}/"
        f"{len(seedbc_link_inoltro_due_risultati_24)} byte"
    )
    print(
        "OK  macchina Seed: ripiego scalare con due risultati TALE → "
        f"T0Z1 {len(t0z_ripiego_inoltro)} byte → "
        f"RIG1 {len(rig1_ripiego_inoltro)} byte → "
        f"TALO {len(talo_ripiego_inoltro)} byte → Mach-O; "
        "uscite 42/30/24/37 e quinto registro ABI verificati; quattro stadi Seed "
        f"{len(seedbc_frontend_ripiego_inoltro)}/"
        f"{len(seedbc_rig1_ripiego_inoltro)}/"
        f"{len(seedbc_backend_ripiego_inoltro)}/"
        f"{len(seedbc_link_ripiego_inoltro)} byte; varianti "
        f"{len(catena_ripiego_inoltro_30[0])}/"
        f"{len(catena_ripiego_inoltro_24[0])}/"
        f"{len(catena_ripiego_inoltro_37[0])} byte T0Z1"
    )
    print(
        "OK  macchina Seed: verifiche parametriche con risultati inoltrati TALE → "
        f"T0Z1 {len(t0z_verifiche_parametriche)} byte → "
        f"RIG1 {len(rig1_verifiche_parametriche)} byte → "
        f"TALO {len(talo_verifiche_parametriche)} byte → Mach-O; "
        "uscite 42/30/24/37 e produttori unari distinti verificati; quattro stadi Seed "
        f"{len(seedbc_frontend_verifiche_parametriche)}/"
        f"{len(seedbc_rig1_verifiche_parametriche)}/"
        f"{len(seedbc_backend_verifiche_parametriche)}/"
        f"{len(seedbc_link_verifiche_parametriche)} byte; varianti "
        f"{len(catena_verifiche_parametriche_30[0])}/"
        f"{len(catena_verifiche_parametriche_24[0])}/"
        f"{len(catena_verifiche_parametriche_37[0])} byte T0Z1"
    )
    print(
        "OK  macchina Seed: verifiche di fase atteso/osservato TALE → "
        f"T0Z1 {len(t0z_verifiche_fase)} byte → "
        f"RIG1 {len(rig1_verifiche_fase)} byte → "
        f"TALO {len(talo_verifiche_fase)} byte → Mach-O; "
        "uscite 42/30/24/37 e produttori binari distinti verificati; quattro stadi Seed "
        f"{len(seedbc_frontend_verifiche_fase)}/"
        f"{len(seedbc_rig1_verifiche_fase)}/"
        f"{len(seedbc_backend_verifiche_fase)}/"
        f"{len(seedbc_link_verifiche_fase)} byte; varianti "
        f"{len(catena_verifiche_fase_30[0])}/"
        f"{len(catena_verifiche_fase_24[0])}/"
        f"{len(catena_verifiche_fase_37[0])} byte T0Z1"
    )
    print(
        "OK  macchina Seed: osservazioni di fase calcolate TALE → "
        f"T0Z1 {len(t0z_osservazioni_fase)} byte → "
        f"RIG1 {len(rig1_osservazioni_fase)} byte → "
        f"TALO {len(talo_osservazioni_fase)} byte → Mach-O; "
        "uscite 42/30/24/37 e chiamate annidate ordinate verificate; quattro stadi Seed "
        f"{len(seedbc_frontend_osservazioni_fase)}/"
        f"{len(seedbc_rig1_osservazioni_fase)}/"
        f"{len(seedbc_backend_osservazioni_fase)}/"
        f"{len(seedbc_link_osservazioni_fase)} byte; varianti "
        f"{len(catena_osservazioni_fase_30[0])}/"
        f"{len(catena_osservazioni_fase_24[0])}/"
        f"{len(catena_osservazioni_fase_37[0])} byte T0Z1"
    )
    print(
        "OK  macchina Seed: osservatori nominali parametrici TALE → "
        f"T0Z1 {len(t0z_osservazioni_nomi)} byte → "
        f"RIG1 {len(rig1_osservazioni_nomi)} byte → "
        f"TALO {len(talo_osservazioni_nomi)} byte → Mach-O → uscita 42; quattro stadi Seed "
        f"{len(seedbc_frontend_osservazioni_nomi)}/"
        f"{len(seedbc_rig1_osservazioni_nomi)}/"
        f"{len(seedbc_backend_osservazioni_nomi)}/"
        f"{len(seedbc_link_osservazioni_nomi)} byte"
    )
    print(
        f"OK  macchina Seed: somma binaria → TALO {len(talo_somma)} byte "
        "→ Mach-O → uscita 42"
    )
    print("OK  macchina Seed: diagnostiche TRG1 distinte per RIG1 e TALO")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

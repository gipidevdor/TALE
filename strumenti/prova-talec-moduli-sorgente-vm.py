#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Esegue sulla VM Seed i tre ingressi sorgente attuati secondo PNT-0330."""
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
    ("talec-modulo-libreria-sorgente.seedbc.bin", "TalecModuloLibreriaSorgenteCanone"),
    ("talec-modulo-principale-sorgente.seedbc.bin", "TalecModuloPrincipaleSorgenteCanone"),
    ("talec-moduli-sorgente-e2e.seedbc.bin", "TalecModuliSorgenteCanone"),
)
ARTEFATTO_RIG1 = ROOT / "src/seed/talec-moduli-rig1.seedbc.bin"
BACKEND = ROOT / "src/seed/talec-funzioni.seed"
LINKER = ROOT / "src/seed/taleld-moduli.seed"
FRONTEND = ROOT / "src/seed/talec-moduli-sorgente.seed"
FRONTEND_COMUNE = ROOT / "src/seed/talec-funzioni-frontend.seed"
INTERPRETE = ROOT / "strumenti/seed-interprete.py"
EMETTITORE = ROOT / "strumenti/seed-emit-strutturato.py"
TALEC = ROOT / "strumenti/talec.py"
VALIDATORE = ROOT / "strumenti/verifica-talo.py"
LIBRERIA = ROOT / "docs/normativa/vettori/moduli/libreria.tale"
PRINCIPALE = ROOT / "docs/normativa/vettori/moduli/principale.tale"
NEGATIVO_LIBRERIA = ROOT / "docs/normativa/vettori/moduli/negativi/esporta-assente.tale"
NEGATIVI = NEGATIVO_LIBRERIA.parent
NEGATIVI_LIBRERIA = {
    "modulo-libreria-errato.tale",
    "esporta-assente.tale",
    "firma-esportata-errata.tale",
    "corpo-esportato-errato.tale",
}
VM_INPUT = Path("/tmp/tale-seed-vm.seedbc")
VM_OUTPUT = Path("/tmp/tale-seed-vm.out")


def carica(nome: str, path: Path):
    spec = importlib.util.spec_from_file_location(nome, path)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def esegui(vm: Path, ingresso: Path) -> bytes:
    shutil.copy2(ingresso, VM_INPUT)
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
    vm = build / "seed-vm-run-moduli-sorgente"
    shutil.copy2(VM_PRE, vm)
    vm.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(vm)], check=True, capture_output=True)

    si = carica("moduli_sorgente_vm_interprete", INTERPRETE)
    vt = carica("moduli_sorgente_vm_talo", VALIDATORE)
    emettitore = carica("moduli_sorgente_vm_emettitore", EMETTITORE)
    programma = si.load_seed(FRONTEND_COMUNE)
    for path in (BACKEND, LINKER, FRONTEND):
        programma.routines.update(si.load_seed(path).routines)
    riferimento = si.Interpreter(programma)

    uscite: list[bytes] = []
    for nome, ingresso in ARTEFATTI:
        path = ROOT / "src/seed" / nome
        ottenuto = esegui(vm, path)
        atteso = bytes(riferimento.call(ingresso, []))
        if ottenuto != atteso:
            print(f"FAIL: VM({nome}) diversa dal riferimento Seed", file=sys.stderr)
            return 1
        uscite.append(ottenuto)

    libreria, principale, immagine = uscite
    if not vt.valida_talo(libreria, richiede_inizio=False).ok or not vt.valida_talo(principale).ok:
        print("FAIL: oggetti sorgente prodotti dalla VM non validi", file=sys.stderr)
        return 1
    exe = build / "talec-moduli-sorgente-vm-42"
    exe.write_bytes(immagine)
    exe.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
    rc = subprocess.run([str(exe)], check=False).returncode
    if rc != 42:
        print(f"FAIL: eseguibile da sorgenti termina {rc}, atteso 42", file=sys.stderr)
        return 1

    rig1 = esegui(vm, ARTEFATTO_RIG1)
    rig1_attesa = bytes(riferimento.call("TalecModuliSorgenteRIG1Canone", []))
    if rig1 != rig1_attesa or not rig1.startswith(b"RIG1"):
        print("FAIL: frontend modulare VM diverso dalla RIG1 Seed", file=sys.stderr)
        return 1
    talo_comune = bytes(riferimento.call(
        "TalecRIG1BackendDiagnostico", [list(rig1), len(rig1)]
    ))
    if not vt.valida_talo(talo_comune).ok:
        print("FAIL: TALO comune da RIG1 modulare non valido", file=sys.stderr)
        return 1
    immagine_comune = bytes(riferimento.call(
        "TaleldRIG1TaloDiagnostico", [list(talo_comune), len(talo_comune)]
    ))

    negativo_path = build / "talec-moduli-rig1-negativo.seedbc"
    for path in sorted(NEGATIVI.glob("*.tale")):
        libreria_input = path.read_bytes() if path.name in NEGATIVI_LIBRERIA else LIBRERIA.read_bytes()
        principale_input = PRINCIPALE.read_bytes() if path.name in NEGATIVI_LIBRERIA else path.read_bytes()
        negativo_seedbc = emettitore.emit_talec_moduli_rig1(
            write=False,
            verbose=False,
            input_libreria=libreria_input,
            input_principale=principale_input,
        )
        negativo_path.write_bytes(negativo_seedbc)
        diagnostica = esegui(vm, negativo_path)
        ruolo = b"MODULO-LIBRERIA" if path.name in NEGATIVI_LIBRERIA else b"MODULO-PRINCIPALE"
        if not diagnostica.startswith(b"TFD1") or ruolo not in diagnostica:
            print(f"FAIL: prodotto VM non diagnostica {path.name}", file=sys.stderr)
            return 1

    uscite_pubbliche: list[bytes] = []
    for indice in (1, 2):
        uscita = build / f"talec-moduli-rig1-pubblico-{indice}"
        ri_path = build / f"talec-moduli-rig1-pubblico-{indice}.rig1"
        esito = subprocess.run(
            [
                sys.executable,
                str(TALEC),
                str(LIBRERIA),
                str(PRINCIPALE),
                "-o",
                str(uscita),
                "--conserva-ri",
                str(ri_path),
                "--pre-firma",
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        if esito.returncode != 0:
            print(esito.stderr or "FAIL: talec pubblico rifiuta due unità", file=sys.stderr)
            return 1
        if ri_path.read_bytes() != rig1 or uscita.read_bytes() != immagine:
            print(
                "FAIL: talec pubblico non conserva la RIG1 o diverge dai TALO separati",
                file=sys.stderr,
            )
            return 1
        uscite_pubbliche.append(uscita.read_bytes())
    if uscite_pubbliche[0] != uscite_pubbliche[1]:
        print("FAIL: pre-firma modulare non deterministico", file=sys.stderr)
        return 1

    negativo_pubblico = subprocess.run(
        [
            sys.executable,
            str(TALEC),
            str(NEGATIVO_LIBRERIA),
            str(PRINCIPALE),
            "-o",
            str(build / "talec-moduli-rig1-negativo"),
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    if (
        negativo_pubblico.returncode != 1
        or str(NEGATIVO_LIBRERIA) not in negativo_pubblico.stderr
        or "TALE-E-TALEC-MODULO-LIBRERIA-001" not in negativo_pubblico.stderr
    ):
        print("FAIL: talec pubblico non attribuisce la diagnostica alla libreria", file=sys.stderr)
        return 1
    troppi_ingressi = subprocess.run(
        [
            sys.executable,
            str(TALEC),
            str(LIBRERIA),
            str(PRINCIPALE),
            str(PRINCIPALE),
            str(PRINCIPALE),
            str(PRINCIPALE),
            "-o",
            str(build / "talec-moduli-rig1-troppi"),
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    if (
        troppi_ingressi.returncode != 2
        or "da uno a quattro sorgenti" not in troppi_ingressi.stderr
    ):
        print("FAIL: talec pubblico non rifiuta cinque unità", file=sys.stderr)
        return 1
    ruoli_invertiti = subprocess.run(
        [
            sys.executable,
            str(TALEC),
            str(PRINCIPALE),
            str(LIBRERIA),
            "-o",
            str(build / "talec-moduli-rig1-invertiti"),
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    if (
        ruoli_invertiti.returncode != 1
        or str(PRINCIPALE) not in ruoli_invertiti.stderr
        or "MODULO-LIBRERIA" not in ruoli_invertiti.stderr
    ):
        print("FAIL: talec pubblico non rifiuta i ruoli invertiti", file=sys.stderr)
        return 1
    percorso_sovrapposto = subprocess.run(
        [
            sys.executable,
            str(TALEC),
            str(LIBRERIA),
            str(PRINCIPALE),
            "-o",
            str(LIBRERIA),
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    if percorso_sovrapposto.returncode != 2 or "percorsi distinti" not in percorso_sovrapposto.stderr:
        print("FAIL: talec pubblico non protegge i percorsi sorgente", file=sys.stderr)
        return 1

    exe_comune = build / "talec-moduli-rig1-vm-42"
    exe_comune.write_bytes(immagine_comune)
    exe_comune.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(exe_comune)], check=True, capture_output=True)
    if subprocess.run([str(exe_comune)], check=False).returncode != 42:
        print("FAIL: eseguibile dalla RIG1 modulare non termina 42", file=sys.stderr)
        return 1

    print(f"OK  VM(frontend libreria) → TALO ({len(libreria)} byte)")
    print(f"OK  VM(frontend principale) → TALO esterno ({len(principale)} byte)")
    print(f"OK  VM(sorgenti separati e linker) → Mach-O ({len(immagine)} byte) → 42")
    print(f"OK  VM(due unità) → RIG1 comune ({len(rig1)} byte) → TALO ({len(talo_comune)} byte) → 42")
    print(
        "OK  talec pubblico: due TALO separati, diagnostica per unità, "
        "RIG1 conservabile e pre-firma riproducibile"
    )
    print(
        "prova-talec-moduli-sorgente-vm OK "
        "(PNT-0330 Accettata; PNT-0427/0438 Bozze)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

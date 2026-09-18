#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
# SPDX-License-Identifier: BSD-3-Clause
"""Compilatore operativo TALE: sorgenti -> RI/prodotti modulari -> Mach-O."""

from __future__ import annotations

import argparse
import fcntl
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VM_PRE = ROOT / "src/bootstrap/nucleo/seed-vm.macho.pre.bin"
EMETTITORE = ROOT / "strumenti/seed-emit-strutturato.py"
VM_INPUT = Path("/tmp/tale-seed-vm.seedbc")
VM_OUTPUT = Path("/tmp/tale-seed-vm.out")
VM_LOCK = Path("/tmp/tale-seed-vm.lock")


def carica_emettitore():
    spec = importlib.util.spec_from_file_location("seed_emit_talec", EMETTITORE)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"impossibile caricare {EMETTITORE}")
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def prepara_vm(build: Path) -> Path:
    piattaforma = f"{os.uname().sysname}-{os.uname().machine}"
    if piattaforma not in ("Darwin-arm64", "Darwin-aarch64"):
        raise RuntimeError(f"la macchina Seed nativa richiede macOS arm64, ora {piattaforma}")
    vm = build / "seed-vm"
    shutil.copy2(VM_PRE, vm)
    vm.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(vm)],
        check=True,
        capture_output=True,
    )
    return vm


def esegui_vm(vm: Path, programma: bytes) -> bytes:
    VM_LOCK.touch(exist_ok=True)
    with VM_LOCK.open("r+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        VM_INPUT.write_bytes(programma)
        VM_OUTPUT.unlink(missing_ok=True)
        esito = subprocess.run([str(vm)], check=False, capture_output=True)
        if esito.returncode != 0:
            dettaglio = esito.stderr.decode("utf-8", errors="replace").strip()
            raise RuntimeError(
                f"macchina Seed terminata con {esito.returncode}"
                + (f": {dettaglio}" if dettaglio else "")
            )
        if not VM_OUTPUT.is_file():
            raise RuntimeError("la macchina Seed non ha prodotto un'uscita")
        return VM_OUTPUT.read_bytes()


def abbassa_tale0(vm: Path, emettitore, candidato: bytes) -> bytes:
    """Trasferisce una T0Z1 al solo abbassatore RIG1 della catena pubblica."""
    if not candidato.startswith(b"T0Z1"):
        return candidato
    abbassatore = emettitore.emit_talec_rig1(
        write=False,
        verbose=False,
        input_t0z=candidato,
    )
    return esegui_vm(vm, abbassatore)


def presenta_diagnostica(dati: bytes, sorgente: Path) -> str | None:
    if dati.startswith(b"TFD1") and len(dati) >= 18:
        dimensione = int.from_bytes(dati[4:6], "little")
        fine = 6 + dimensione
        if len(dati) != fine + 12:
            return "diagnostica TFD1 malformata"
        codice = dati[6:fine].decode("utf-8", errors="replace")
        posizione = int.from_bytes(dati[fine : fine + 4], "little")
        riga = int.from_bytes(dati[fine + 4 : fine + 8], "little")
        colonna = int.from_bytes(dati[fine + 8 : fine + 12], "little")
        return f"{sorgente}:{riga}:{colonna}: {codice} (byte {posizione})"
    if dati.startswith(b"TRD1") and len(dati) >= 10:
        dimensione = int.from_bytes(dati[4:6], "little")
        fine = 6 + dimensione
        if len(dati) != fine + 4:
            return "diagnostica TRD1 malformata"
        codice = dati[6:fine].decode("utf-8", errors="replace")
        posizione = int.from_bytes(dati[fine : fine + 4], "little")
        return f"{sorgente}: {codice} (byte RIM1 {posizione})"
    if dati.startswith(b"TRG1") and len(dati) >= 12:
        stadio = dati[4]
        categoria = dati[5]
        dimensione = int.from_bytes(dati[6:8], "little")
        fine = 8 + dimensione
        if len(dati) != fine + 4:
            return "diagnostica TRG1 malformata"
        codice = dati[8:fine].decode("utf-8", errors="replace")
        posizione = int.from_bytes(dati[fine : fine + 4], "little")
        return (
            f"{sorgente}: {codice} "
            f"(stadio {stadio}, categoria {categoria}, byte {posizione})"
        )
    return None


def chiave_diagnostica_frontend(dati: bytes) -> tuple[int, int]:
    if not dati.startswith(b"TFD1") or len(dati) < 18:
        return (-1, -1)
    dimensione = int.from_bytes(dati[4:6], "little")
    fine = 6 + dimensione
    if len(dati) != fine + 12:
        return (-1, -1)
    codice = dati[6:fine]
    # Un errore semantico specifico non deve essere nascosto dal rifiuto
    # sintattico generico di una parte anteriore usata come ripiego.
    specifica = int(codice != b"TALE-E-TALEC-SINTASSI-FUNZIONE-001")
    posizione = int.from_bytes(dati[fine : fine + 4], "little")
    return (specifica, posizione)


def scrivi_atomico(percorso: Path, dati: bytes, *, eseguibile: bool = False) -> None:
    percorso.parent.mkdir(parents=True, exist_ok=True)
    temporaneo: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            dir=percorso.parent,
            prefix=f".{percorso.name}.",
            suffix=".tmp",
            delete=False,
        ) as file:
            file.write(dati)
            file.flush()
            os.fsync(file.fileno())
            temporaneo = Path(file.name)
        if eseguibile:
            temporaneo.chmod(0o755)
        os.replace(temporaneo, percorso)
        temporaneo = None
    finally:
        if temporaneo is not None:
            temporaneo.unlink(missing_ok=True)


def scrivi_macho(percorso: Path, dati: bytes, *, firma: bool) -> None:
    percorso.parent.mkdir(parents=True, exist_ok=True)
    temporaneo: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            dir=percorso.parent,
            prefix=f".{percorso.name}.",
            suffix=".tmp",
            delete=False,
        ) as file:
            file.write(dati)
            file.flush()
            os.fsync(file.fileno())
            temporaneo = Path(file.name)
        temporaneo.chmod(0o755)
        if firma:
            subprocess.run(
                ["codesign", "-s", "-", "--force", str(temporaneo)],
                check=True,
                capture_output=True,
            )
        os.replace(temporaneo, percorso)
        temporaneo = None
    finally:
        if temporaneo is not None:
            temporaneo.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compila da uno a quattro sorgenti TALE usando gli stadi Seed."
    )
    parser.add_argument(
        "sorgenti",
        type=Path,
        nargs="+",
        help=(
            "un sorgente; libreria e principale; algebra, matematica e "
            "applicazione; oppure algebra, matematica, calcolo e applicazione"
        ),
    )
    parser.add_argument("-o", "--uscita", type=Path, required=True)
    parser.add_argument(
        "--conserva-ri",
        type=Path,
        metavar="PERCORSO",
        help="salva anche la rappresentazione intermedia prodotta",
    )
    parser.add_argument(
        "--conserva-prodotti-modulari",
        type=Path,
        metavar="DIRECTORY",
        help="salva TALI, TALO e l'eventuale TALP della compilazione separata",
    )
    parser.add_argument(
        "--pre-firma",
        action="store_true",
        help="conserva il Mach-O deterministico senza applicare la firma ad hoc",
    )
    args = parser.parse_args()

    try:
        if len(args.sorgenti) not in (1, 2, 3, 4):
            raise RuntimeError("talec accetta da uno a quattro sorgenti")
        sorgenti = [path.resolve(strict=True) for path in args.sorgenti]
        for sorgente in sorgenti:
            if not sorgente.is_file():
                raise RuntimeError(f"ingresso non regolare: {sorgente}")
        uscita = args.uscita.resolve(strict=False)
        ri_uscita = (
            args.conserva_ri.resolve(strict=False)
            if args.conserva_ri is not None
            else None
        )
        directory_prodotti = (
            args.conserva_prodotti_modulari.resolve(strict=False)
            if args.conserva_prodotti_modulari is not None
            else None
        )
        if directory_prodotti is not None and directory_prodotti.exists():
            if not directory_prodotti.is_dir():
                raise RuntimeError(
                    "la destinazione dei prodotti modulari non è una directory"
                )
        if directory_prodotti is None:
            percorsi_prodotti: list[Path] = []
        elif len(args.sorgenti) == 4:
            percorsi_prodotti = [
                directory_prodotti / "algebra.tali",
                directory_prodotti / "matematica.tali",
                directory_prodotti / "calcolo.tali",
                directory_prodotti / "algebra.talo",
                directory_prodotti / "matematica.talo",
                directory_prodotti / "calcolo.talo",
                directory_prodotti / "applicazione.talo",
                directory_prodotti / "oggetti.talp",
            ]
        elif len(args.sorgenti) == 3:
            percorsi_prodotti = [
                directory_prodotti / "algebra.tali",
                directory_prodotti / "matematica.tali",
                directory_prodotti / "algebra.talo",
                directory_prodotti / "matematica.talo",
                directory_prodotti / "applicazione.talo",
                directory_prodotti / "oggetti.talp",
            ]
        else:
            percorsi_prodotti = [
                directory_prodotti / "matematica.tali",
                directory_prodotti / "matematica.talo",
                directory_prodotti / "applicazione.talo",
                directory_prodotti / "oggetti.talp",
            ]
        percorsi = [*sorgenti, uscita]
        if ri_uscita is not None:
            percorsi.append(ri_uscita)
        if directory_prodotti is not None:
            percorsi.append(directory_prodotti)
            percorsi.extend(percorsi_prodotti)
        if len(set(percorsi)) != len(percorsi):
            raise RuntimeError(
                "sorgenti, uscite e prodotti conservati devono avere percorsi distinti"
            )
        testi = [sorgente.read_bytes() for sorgente in sorgenti]
        sorgente_diagnostica = sorgenti[-1]
        build = ROOT / "build/talec"
        build.mkdir(parents=True, exist_ok=True)
        emettitore = carica_emettitore()
        with tempfile.TemporaryDirectory(
            dir=build, prefix="invocazione-"
        ) as invocazione:
            vm = prepara_vm(Path(invocazione))
            ri: bytes | None = None
            ri_conservata: bytes | None = None
            macho: bytes | None = None
            prodotti_modulari: tuple[bytes, ...] | None = None
            percorsi_prodotti_scelti: list[Path] = []
            if len(sorgenti) == 4:
                if ri_uscita is not None:
                    raise RuntimeError(
                        "--conserva-ri non si applica alla catena TALI/TALO"
                    )
                interfacce: list[bytes] = []
                for indice, dimensione in ((0, 62), (1, 63), (2, 60)):
                    programma_tali = emettitore.emit_talec_interfaccia_pubblica(
                        write=False,
                        verbose=False,
                        input_source=testi[indice],
                        expected_modular_role=indice,
                    )
                    tali = esegui_vm(vm, programma_tali)
                    if not (
                        tali.startswith(b"TALI") and len(tali) == dimensione
                    ):
                        diagnostica = presenta_diagnostica(tali, sorgenti[indice])
                        if diagnostica is not None:
                            print(diagnostica, file=sys.stderr)
                            return 1
                        raise RuntimeError(
                            "il produttore d'interfaccia non ha prodotto la TALI attesa"
                        )
                    interfacce.append(tali)

                programma_algebra = (
                    emettitore.emit_talec_oggetto_libreria_interfaccia(
                        write=False,
                        verbose=False,
                        input_source=testi[0],
                        expected_modular_role=0,
                    )
                )
                oggetto_algebra = esegui_vm(vm, programma_algebra)
                if not (
                    oggetto_algebra.startswith(b"TALO")
                    and len(oggetto_algebra) == 173
                ):
                    diagnostica = presenta_diagnostica(
                        oggetto_algebra, sorgenti[0]
                    )
                    if diagnostica is not None:
                        print(diagnostica, file=sys.stderr)
                        return 1
                    raise RuntimeError(
                        "il compilatore di algebra non ha prodotto il TALO atteso"
                    )

                oggetti_ramo: list[bytes] = []
                for indice, dimensione in ((1, 303), (2, 327)):
                    programma_ramo = (
                        emettitore.emit_talec_oggetto_matematica_tre_interfaccia(
                            write=False,
                            verbose=False,
                            input_source=testi[indice],
                            input_tali_algebra=interfacce[0],
                        )
                    )
                    oggetto_ramo = esegui_vm(vm, programma_ramo)
                    if not (
                        oggetto_ramo.startswith(b"TALO")
                        and len(oggetto_ramo) == dimensione
                    ):
                        diagnostica = presenta_diagnostica(
                            oggetto_ramo, sorgenti[indice]
                        )
                        if diagnostica is not None:
                            print(diagnostica, file=sys.stderr)
                            return 1
                        raise RuntimeError(
                            "il compilatore di ramo non ha prodotto il TALO atteso"
                        )
                    oggetti_ramo.append(oggetto_ramo)

                programma_principale = (
                    emettitore.emit_talec_oggetto_principale_diamante_interfaccia(
                        write=False,
                        verbose=False,
                        input_source=testi[3],
                        input_tali_matematica=interfacce[1],
                        input_tali_calcolo=interfacce[2],
                    )
                )
                oggetto_principale = esegui_vm(vm, programma_principale)
                if not (
                    oggetto_principale.startswith(b"TALO")
                    and len(oggetto_principale) == 317
                ):
                    diagnostica = presenta_diagnostica(
                        oggetto_principale, sorgenti[3]
                    )
                    if diagnostica is not None:
                        print(diagnostica, file=sys.stderr)
                        return 1
                    raise RuntimeError(
                        "il compilatore del principale non ha prodotto il TALO atteso"
                    )

                programma_pacchetto = (
                    emettitore.emit_taleld_crea_pacchetto_interfaccia_pubblica(
                        write=False,
                        verbose=False,
                        input_objects=(
                            oggetti_ramo[1],
                            oggetto_principale,
                            oggetto_algebra,
                            oggetti_ramo[0],
                        ),
                    )
                )
                pacchetto = esegui_vm(vm, programma_pacchetto)
                if (
                    pacchetto[:8] != b"TALP\x02\x00\x04\x00"
                    or len(pacchetto) != 1144
                ):
                    diagnostica = presenta_diagnostica(
                        pacchetto, sorgenti[3]
                    )
                    if diagnostica is not None:
                        print(diagnostica, file=sys.stderr)
                        return 1
                    raise RuntimeError(
                        "il produttore di pacchetto non ha prodotto il TALP v2 atteso"
                    )

                programma_collegatore = (
                    emettitore.emit_taleld_pacchetto_interfaccia_pubblica(
                        write=False,
                        verbose=False,
                        input_package=pacchetto,
                    )
                )
                macho = esegui_vm(vm, programma_collegatore)
                prodotti_modulari = (
                    interfacce[0],
                    interfacce[1],
                    interfacce[2],
                    oggetto_algebra,
                    oggetti_ramo[0],
                    oggetti_ramo[1],
                    oggetto_principale,
                    pacchetto,
                )
                percorsi_prodotti_scelti = percorsi_prodotti
                formato_ri = "3 TALI + 4 TALO + TALP v2"
                sorgente_diagnostica = sorgenti[3]
            elif len(sorgenti) == 3:
                if ri_uscita is not None:
                    raise RuntimeError(
                        "--conserva-ri non si applica alla catena TALI/TALO"
                    )
                interfacce: list[bytes] = []
                for indice, dimensioni in ((0, (62,)), (1, (60, 63))):
                    programma_tali = emettitore.emit_talec_interfaccia_pubblica(
                        write=False,
                        verbose=False,
                        input_source=testi[indice],
                        expected_modular_role=indice,
                    )
                    tali = esegui_vm(vm, programma_tali)
                    if not (
                        tali.startswith(b"TALI") and len(tali) in dimensioni
                    ):
                        diagnostica = presenta_diagnostica(tali, sorgenti[indice])
                        if diagnostica is not None:
                            print(diagnostica, file=sys.stderr)
                            return 1
                        raise RuntimeError(
                            "il produttore d'interfaccia non ha prodotto la TALI attesa"
                        )
                    interfacce.append(tali)

                programma_algebra = (
                    emettitore.emit_talec_oggetto_libreria_interfaccia(
                        write=False,
                        verbose=False,
                        input_source=testi[0],
                        expected_modular_role=0,
                    )
                )
                oggetto_algebra = esegui_vm(vm, programma_algebra)
                if not (
                    oggetto_algebra.startswith(b"TALO")
                    and len(oggetto_algebra) == 173
                ):
                    diagnostica = presenta_diagnostica(
                        oggetto_algebra, sorgenti[0]
                    )
                    if diagnostica is not None:
                        print(diagnostica, file=sys.stderr)
                        return 1
                    raise RuntimeError(
                        "il compilatore di algebra non ha prodotto il TALO atteso"
                    )

                programma_matematica = (
                    emettitore.emit_talec_oggetto_matematica_tre_interfaccia(
                        write=False,
                        verbose=False,
                        input_source=testi[1],
                        input_tali_algebra=interfacce[0],
                    )
                )
                oggetto_matematica = esegui_vm(vm, programma_matematica)
                if not (
                    oggetto_matematica.startswith(b"TALO")
                    and len(oggetto_matematica) in (168, 303)
                ):
                    diagnostica = presenta_diagnostica(
                        oggetto_matematica, sorgenti[1]
                    )
                    if diagnostica is not None:
                        print(diagnostica, file=sys.stderr)
                        return 1
                    raise RuntimeError(
                        "il compilatore di matematica non ha prodotto il TALO atteso"
                    )

                if len(interfacce[1]) == 63:
                    programma_principale = (
                        emettitore.emit_talec_oggetto_principale_transitivo_interfaccia(
                            write=False,
                            verbose=False,
                            input_source=testi[2],
                            input_tali_matematica=interfacce[1],
                        )
                    )
                    dimensione_principale = 259
                else:
                    programma_principale = (
                        emettitore.emit_talec_oggetto_principale_tre_interfaccia(
                            write=False,
                            verbose=False,
                            input_source=testi[2],
                            input_tali_algebra=interfacce[0],
                            input_tali_matematica=interfacce[1],
                        )
                    )
                    dimensione_principale = 316
                oggetto_principale = esegui_vm(vm, programma_principale)
                if not (
                    oggetto_principale.startswith(b"TALO")
                    and len(oggetto_principale) == dimensione_principale
                ):
                    diagnostica = presenta_diagnostica(
                        oggetto_principale, sorgenti[2]
                    )
                    if diagnostica is not None:
                        print(diagnostica, file=sys.stderr)
                        return 1
                    raise RuntimeError(
                        "il compilatore del principale non ha prodotto il TALO atteso"
                    )

                if len(oggetto_matematica) == 168:
                    programma_pacchetto = (
                        emettitore.emit_taleld_crea_pacchetto_interfaccia_pubblica(
                            write=False,
                            verbose=False,
                            input_objects=(
                                oggetto_principale,
                                oggetto_algebra,
                                oggetto_matematica,
                            ),
                        )
                    )
                    pacchetto = esegui_vm(vm, programma_pacchetto)
                    if (
                        pacchetto[:8] != b"TALP\x02\x00\x03\x00"
                        or len(pacchetto) != 677
                    ):
                        diagnostica = presenta_diagnostica(
                            pacchetto, sorgenti[2]
                        )
                        if diagnostica is not None:
                            print(diagnostica, file=sys.stderr)
                            return 1
                        raise RuntimeError(
                            "il produttore di pacchetto non ha prodotto il TALP v2 atteso"
                        )
                    programma_collegatore = (
                        emettitore.emit_taleld_pacchetto_interfaccia_pubblica(
                            write=False,
                            verbose=False,
                            input_package=pacchetto,
                        )
                    )
                    macho = esegui_vm(vm, programma_collegatore)
                    prodotti_modulari = (
                        interfacce[0],
                        interfacce[1],
                        oggetto_algebra,
                        oggetto_matematica,
                        oggetto_principale,
                        pacchetto,
                    )
                    percorsi_prodotti_scelti = percorsi_prodotti
                    formato_ri = "2 TALI + 3 TALO + TALP v2"
                else:
                    programma_collegatore = (
                        emettitore.emit_taleld_tre_interfaccia_pubblica(
                            write=False,
                            verbose=False,
                            input_algebra=oggetto_algebra,
                            input_matematica=oggetto_matematica,
                            input_principale=oggetto_principale,
                        )
                    )
                    macho = esegui_vm(vm, programma_collegatore)
                    prodotti_modulari = (
                        interfacce[0],
                        interfacce[1],
                        oggetto_algebra,
                        oggetto_matematica,
                        oggetto_principale,
                    )
                    percorsi_prodotti_scelti = percorsi_prodotti[:-1]
                    formato_ri = "2 TALI + 3 TALO"
                sorgente_diagnostica = sorgenti[2]
            elif len(sorgenti) == 2:
                primo_modulare = emettitore.emit_talec_moduli_rig1(
                    write=False,
                    verbose=False,
                    input_libreria=testi[0],
                    input_principale=testi[1],
                )
                candidato_modulare = esegui_vm(vm, primo_modulare)
                if candidato_modulare.startswith(b"RIG1"):
                    ri_conservata = candidato_modulare
                    programma_libreria = (
                        emettitore.emit_talec_modulo_libreria_sorgente(
                            write=False,
                            verbose=False,
                            input_source=testi[0],
                        )
                    )
                    oggetto_libreria = esegui_vm(vm, programma_libreria)
                    if not (
                        oggetto_libreria.startswith(b"TALO")
                        and len(oggetto_libreria) == 173
                    ):
                        raise RuntimeError(
                            "il compilatore del modulo libreria non ha prodotto il TALO atteso"
                        )
                    programma_principale = (
                        emettitore.emit_talec_modulo_principale_sorgente(
                            write=False,
                            verbose=False,
                            input_source=testi[1],
                        )
                    )
                    oggetto_principale = esegui_vm(vm, programma_principale)
                    if not (
                        oggetto_principale.startswith(b"TALO")
                        and len(oggetto_principale) == 261
                    ):
                        raise RuntimeError(
                            "il compilatore del modulo principale non ha prodotto il TALO atteso"
                        )
                    programma_pacchetto = (
                        emettitore.emit_taleld_crea_pacchetto_interfaccia_pubblica(
                            write=False,
                            verbose=False,
                            input_objects=(
                                oggetto_principale,
                                oggetto_libreria,
                            ),
                        )
                    )
                    pacchetto = esegui_vm(vm, programma_pacchetto)
                    if (
                        pacchetto[:8] != b"TALP\x02\x00\x02\x00"
                        or len(pacchetto) != 450
                    ):
                        diagnostica = presenta_diagnostica(
                            pacchetto, sorgenti[1]
                        )
                        if diagnostica is not None:
                            print(diagnostica, file=sys.stderr)
                            return 1
                        raise RuntimeError(
                            "il produttore di pacchetto non ha prodotto il TALP v2 atteso"
                        )
                    programma_collegatore = (
                        emettitore.emit_taleld_pacchetto_interfaccia_pubblica(
                            write=False,
                            verbose=False,
                            input_package=pacchetto,
                        )
                    )
                    macho = esegui_vm(vm, programma_collegatore)
                    prodotti_modulari = (
                        oggetto_libreria,
                        oggetto_principale,
                        pacchetto,
                    )
                    percorsi_prodotti_scelti = percorsi_prodotti[1:]
                    formato_ri = "2 TALO + TALP v2"
                else:
                    programma_tali = emettitore.emit_talec_interfaccia_pubblica(
                        write=False,
                        verbose=False,
                        input_source=testi[0],
                    )
                    candidata_tali = esegui_vm(vm, programma_tali)
                    libreria_interfaccia_valida = (
                        candidata_tali.startswith(b"TALI")
                        and len(candidata_tali) in (87, 108, 126)
                    )
                    if libreria_interfaccia_valida:
                        tali_per_principale = candidata_tali
                    else:
                        programma_tali_canone = (
                            emettitore.emit_talec_interfaccia_pubblica(
                                write=False, verbose=False
                            )
                        )
                        tali_per_principale = esegui_vm(
                            vm, programma_tali_canone
                        )
                    programma_principale = (
                        emettitore.emit_talec_oggetto_principale_interfaccia(
                            write=False,
                            verbose=False,
                            input_source=testi[1],
                            input_tali=tali_per_principale,
                        )
                    )
                    candidato_principale = esegui_vm(vm, programma_principale)
                    principale_modulare_valido = (
                        candidato_principale.startswith(b"TALO")
                        and len(candidato_principale) in (259, 260, 261, 264, 320)
                    )
                    appartiene_al_minimo = False
                    if candidato_modulare.startswith(b"TFD1") and not (
                        libreria_interfaccia_valida
                        and principale_modulare_valido
                    ):
                        programma_libreria_minima = (
                            emettitore.emit_talec_modulo_libreria_sorgente(
                                write=False,
                                verbose=False,
                                input_source=testi[0],
                            )
                        )
                        candidata_libreria_minima = esegui_vm(
                            vm, programma_libreria_minima
                        )
                        programma_principale_minimo = (
                            emettitore.emit_talec_modulo_principale_sorgente(
                                write=False,
                                verbose=False,
                                input_source=testi[1],
                            )
                        )
                        candidato_principale_minimo = esegui_vm(
                            vm, programma_principale_minimo
                        )
                        appartiene_al_minimo = (
                            not libreria_interfaccia_valida
                            and candidato_principale_minimo.startswith(b"TALO")
                        ) or (
                            candidata_libreria_minima.startswith(b"TALO")
                            and not principale_modulare_valido
                        )
                    if (
                        candidato_modulare.startswith(b"TFD1")
                        and appartiene_al_minimo
                    ):
                        if b"MODULO-LIBRERIA" in candidato_modulare:
                            sorgente_diagnostica = sorgenti[0]
                        else:
                            sorgente_diagnostica = sorgenti[1]
                        diagnostica = presenta_diagnostica(
                            candidato_modulare, sorgente_diagnostica
                        )
                        if diagnostica is not None:
                            print(diagnostica, file=sys.stderr)
                            return 1
                        raise RuntimeError(
                            "la coppia minima non ha prodotto una diagnostica nota"
                        )
                    if libreria_interfaccia_valida and principale_modulare_valido:
                        if ri_uscita is not None:
                            raise RuntimeError(
                                "--conserva-ri non si applica alla catena TALI/TALO"
                            )
                        programma_libreria = (
                            emettitore.emit_talec_oggetto_libreria_interfaccia(
                                write=False,
                                verbose=False,
                                input_source=testi[0],
                            )
                        )
                        oggetto_libreria = esegui_vm(vm, programma_libreria)
                        if not (
                            oggetto_libreria.startswith(b"TALO")
                            and len(oggetto_libreria) in (216, 258, 297)
                        ):
                            diagnostica = presenta_diagnostica(
                                oggetto_libreria, sorgenti[0]
                            )
                            if diagnostica is not None:
                                print(diagnostica, file=sys.stderr)
                                return 1
                            raise RuntimeError(
                                "il compilatore della libreria non ha prodotto il TALO atteso"
                            )
                        programma_collegatore = (
                            emettitore.emit_taleld_interfaccia_pubblica(
                                write=False,
                                verbose=False,
                                input_libreria=oggetto_libreria,
                                input_principale=candidato_principale,
                            )
                        )
                        macho = esegui_vm(vm, programma_collegatore)
                        prodotti_modulari = (
                            candidata_tali,
                            oggetto_libreria,
                            candidato_principale,
                        )
                        percorsi_prodotti_scelti = percorsi_prodotti[:-1]
                        formato_ri = "TALI + 2 TALO"
                    elif libreria_interfaccia_valida or principale_modulare_valido:
                        if not libreria_interfaccia_valida:
                            rifiuto = candidata_tali
                            sorgente_diagnostica = sorgenti[0]
                        else:
                            rifiuto = candidato_principale
                            sorgente_diagnostica = sorgenti[1]
                        diagnostica = presenta_diagnostica(
                            rifiuto, sorgente_diagnostica
                        )
                        if diagnostica is not None:
                            print(diagnostica, file=sys.stderr)
                            return 1
                        raise RuntimeError(
                            "la coppia multi-simbolo non ha prodotto una diagnostica nota"
                        )
                    else:
                        sorgente_diagnostica = (
                            sorgenti[0]
                            if b"MODULO-LIBRERIA" in candidato_modulare
                            else sorgenti[1]
                        )
                        diagnostica = presenta_diagnostica(
                            candidato_modulare, sorgente_diagnostica
                        )
                        if diagnostica is not None:
                            print(diagnostica, file=sys.stderr)
                            return 1
                        raise RuntimeError(
                            "la parte anteriore modulare non ha prodotto una diagnostica nota"
                        )
            else:
                sorgente = sorgenti[0]
                testo = testi[0]
                if len(testo) <= emettitore.MAX_SORGENTE_TALEC_SCALARE:
                    primo_scalare = emettitore.emit_talec_parte_anteriore_scalare(
                        write=False,
                        verbose=False,
                        input_source=testo,
                    )
                    candidato_scalare = esegui_vm(vm, primo_scalare)
                    candidato_scalare = abbassa_tale0(
                        vm, emettitore, candidato_scalare
                    )
                else:
                    candidato_scalare = b""
                if candidato_scalare.startswith(b"RIG1"):
                    ri = candidato_scalare
                    formato_ri = "RIG1"
                if ri is None:
                    primo_componibile = emettitore.emit_talec_parte_anteriore_componibile(
                        write=False,
                        verbose=False,
                        input_source=testo,
                    )
                    candidato_componibile = esegui_vm(vm, primo_componibile)
                    candidato_componibile = abbassa_tale0(
                        vm, emettitore, candidato_componibile
                    )
                    if candidato_componibile.startswith(b"RIG1"):
                        ri = candidato_componibile
                        formato_ri = "RIG1"
                    else:
                        primo_inoltro = emettitore.emit_talec_inoltro_due_risultati(
                            verbose=False,
                            input_source=testo,
                        )
                        candidato_inoltro = esegui_vm(vm, primo_inoltro)
                        candidato_inoltro = abbassa_tale0(
                            vm, emettitore, candidato_inoltro
                        )
                        if candidato_inoltro.startswith(b"RIG1"):
                            ri = candidato_inoltro
                            formato_ri = "RIG1"
                        else:
                            primo_ripiego = (
                                emettitore.emit_talec_ripiego_scalare_inoltro_due_risultati(
                                    verbose=False,
                                    input_source=testo,
                                )
                            )
                            candidato_ripiego = esegui_vm(vm, primo_ripiego)
                            candidato_ripiego = abbassa_tale0(
                                vm, emettitore, candidato_ripiego
                            )
                            if candidato_ripiego.startswith(b"RIG1"):
                                ri = candidato_ripiego
                                formato_ri = "RIG1"
                            else:
                                primo_parametriche = (
                                    emettitore.emit_talec_verifiche_parametriche_risultati_inoltrati(
                                        verbose=False,
                                        input_source=testo,
                                    )
                                )
                                candidato_parametriche = esegui_vm(
                                    vm, primo_parametriche
                                )
                                candidato_parametriche = abbassa_tale0(
                                    vm, emettitore, candidato_parametriche
                                )
                                if candidato_parametriche.startswith(b"RIG1"):
                                    ri = candidato_parametriche
                                    formato_ri = "RIG1"
                                else:
                                    primo_verifiche_fase = (
                                        emettitore.emit_talec_verifiche_fase_atteso_osservato_risultati_inoltrati(
                                            verbose=False,
                                            input_source=testo,
                                        )
                                    )
                                    candidato_verifiche_fase = esegui_vm(
                                        vm, primo_verifiche_fase
                                    )
                                    candidato_verifiche_fase = abbassa_tale0(
                                        vm, emettitore, candidato_verifiche_fase
                                    )
                                    if candidato_verifiche_fase.startswith(b"RIG1"):
                                        ri = candidato_verifiche_fase
                                        formato_ri = "RIG1"
                                    else:
                                        primo_storico = emettitore.emit_talec_parte_anteriore(
                                            write=False,
                                            verbose=False,
                                            input_source=testo,
                                        )
                                        candidato_storico = esegui_vm(vm, primo_storico)
                                        if candidato_storico.startswith(b"RIM1"):
                                            ri = candidato_storico
                                            formato_ri = "RIM1"
                                        else:
                                            diagnostici = [
                                                candidato_scalare,
                                                candidato_componibile,
                                                candidato_storico,
                                            ]
                                            # I riconoscitori chiusi aggiunti come
                                            # candidati non spostano una diagnostica
                                            # pubblica storica con il solo rifiuto
                                            # sintattico generico. Le diagnostiche
                                            # specifiche restano invece eleggibili.
                                            for candidato_specializzato in (
                                                candidato_inoltro,
                                                candidato_ripiego,
                                                candidato_parametriche,
                                                candidato_verifiche_fase,
                                            ):
                                                if chiave_diagnostica_frontend(
                                                    candidato_specializzato
                                                )[0] > 0:
                                                    diagnostici.append(
                                                        candidato_specializzato
                                                    )
                                            migliore = max(
                                                diagnostici,
                                                key=chiave_diagnostica_frontend,
                                            )
                                            diagnostica = presenta_diagnostica(
                                                migliore, sorgente
                                            )
                                            if diagnostica is not None:
                                                print(diagnostica, file=sys.stderr)
                                                return 1
                                            raise RuntimeError(
                                                "la parte anteriore non ha prodotto una RI né una diagnostica nota"
                                            )

            if macho is None:
                if ri is None:
                    raise RuntimeError("nessuna rappresentazione intermedia prodotta")
                if directory_prodotti is not None:
                    raise RuntimeError(
                        "--conserva-prodotti-modulari richiede la catena TALI multi-simbolo"
                    )
                if ri_uscita is not None:
                    scrivi_atomico(ri_uscita, ri)

                if formato_ri == "RIM1":
                    secondo = emettitore.emit_talec_ri_estesa_backend_e2e(
                        write=False, verbose=False, input_ri=ri
                    )
                    macho = esegui_vm(vm, secondo)
                else:
                    secondo = emettitore.emit_talec_rig1_backend(
                        write=False, verbose=False, input_rig1=ri
                    )
                    talo = esegui_vm(vm, secondo)
                    diagnostica = presenta_diagnostica(
                        talo, sorgente_diagnostica
                    )
                    if diagnostica is not None:
                        print(diagnostica, file=sys.stderr)
                        return 1
                    if not talo.startswith(b"TALO"):
                        raise RuntimeError(
                            "la parte posteriore RIG1 non ha prodotto TALO né una diagnostica nota"
                        )
                    terzo = emettitore.emit_taleld_rig1(
                        write=False, verbose=False, input_talo=talo
                    )
                    macho = esegui_vm(vm, terzo)
            if macho is None:
                raise RuntimeError("nessun Mach-O prodotto")
            diagnostica = presenta_diagnostica(macho, sorgente_diagnostica)
            if diagnostica is not None:
                print(diagnostica, file=sys.stderr)
                return 1
            if len(macho) != 20480 or macho[:4] != b"\xcf\xfa\xed\xfe":
                raise RuntimeError("la parte posteriore non ha prodotto il Mach-O atteso")

            firma = "pre-firma"
            firma_ad_hoc = not args.pre_firma
            if ri_uscita is not None and ri_conservata is not None:
                scrivi_atomico(ri_uscita, ri_conservata)
            if directory_prodotti is not None:
                if prodotti_modulari is None:
                    raise RuntimeError("prodotti modulari non disponibili")
                for percorso, dati in zip(
                    percorsi_prodotti_scelti, prodotti_modulari, strict=True
                ):
                    scrivi_atomico(percorso, dati)
            scrivi_macho(uscita, macho, firma=firma_ad_hoc)
            if firma_ad_hoc:
                firma = "firmato ad hoc"
        nomi_sorgente = " + ".join(path.name for path in sorgenti)
        if ri is None:
            dettaglio = formato_ri
        else:
            dettaglio = f"{formato_ri} {len(ri)} byte"
        print(
            f"OK  {nomi_sorgente} -> {dettaglio} -> "
            f"Mach-O {len(macho)} byte ({firma}): {uscita}"
        )
        return 0
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
# SPDX-License-Identifier: BSD-3-Clause
"""Esegue sulla macchina Seed gli stadi separati PNT-0428…PNT-0442."""

from __future__ import annotations

import importlib.util
import os
import shutil
import struct
import subprocess
import sys
import zlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VM_PRE = ROOT / "src/bootstrap/nucleo/seed-vm.macho.pre.bin"
VM_INPUT = Path("/tmp/tale-seed-vm.seedbc")
VM_OUTPUT = Path("/tmp/tale-seed-vm.out")
INTERPRETE = ROOT / "strumenti/seed-interprete.py"
EMETTITORE = ROOT / "strumenti/seed-emit-strutturato.py"
INTERFACCIA = ROOT / "strumenti/verifica-interfaccia-moduli-tale.py"
FIRME = ROOT / "strumenti/verifica-firme-interfaccia-tale.py"
FIRME_BINARIE = ROOT / "strumenti/verifica-firme-binarie-tale.py"
FILES = tuple(
    ROOT / "src/seed" / nome
    for nome in (
        "talec-funzioni.seed",
        "taleld-moduli.seed",
        "talec-moduli-sorgente.seed",
        "taleld-moduli-multipli.seed",
        "talec-moduli-multipli-sorgente.seed",
        "talec-interfaccia-moduli.seed",
        "talec-codegen-interfaccia.seed",
        "talec-importi-parametrici.seed",
        "talec-firme-interfaccia.seed",
        "talec-firme-binarie.seed",
        "talec-tre-moduli.seed",
        "talec-dipendenza-transitiva.seed",
        "talec-grafo-diamante.seed",
        "talec-grafo-cinque.seed",
        "taleld-ordine-oggetti.seed",
        "taleld-pacchetto-oggetti.seed",
        "taleld-pacchetto-parametrico.seed",
        "taleld-grafo-metadati.seed",
        "taleld-ordinamento-topologico.seed",
        "taleld-piano-parametrico.seed",
        "taleld-emissione-generale.seed",
        "taleld-pacchetto-topologico.seed",
        "talec-interfaccia-pubblica.seed",
    )
)


def argomenti_piano_parametrico(*oggetti: bytes) -> list[object]:
    argomenti: list[object] = [len(oggetti)]
    for oggetto in oggetti + (b"",) * (5 - len(oggetti)):
        argomenti.extend((list(oggetto), len(oggetto)))
    return argomenti


ARTEFATTI = (
    ("talec-interfaccia-pubblica.seedbc.bin", "TalecInterfacciaPubblica"),
    (
        "talec-oggetto-libreria-interfaccia.seedbc.bin",
        "TalecOggettoLibreriaInterfacciaPubblica",
    ),
    (
        "talec-oggetto-principale-interfaccia.seedbc.bin",
        "TalecOggettoPrincipaleInterfacciaPubblica",
    ),
    ("taleld-interfaccia-pubblica.seedbc.bin", "TaleldInterfacciaPubblica"),
    (
        "talec-oggetto-principale-tre-interfaccia.seedbc.bin",
        "TalecOggettoPrincipaleTreInterfacciaPubblica",
    ),
    (
        "talec-oggetto-matematica-tre-interfaccia.seedbc.bin",
        "TalecOggettoRamoPubblico",
    ),
    (
        "talec-oggetto-principale-transitivo-interfaccia.seedbc.bin",
        "TalecOggettoPrincipaleTransitivoInterfacciaPubblica",
    ),
    (
        "taleld-tre-interfaccia-pubblica.seedbc.bin",
        "TaleldTreInterfacciaPubblica",
    ),
    (
        "talec-oggetto-principale-diamante-interfaccia.seedbc.bin",
        "TalecOggettoPrincipaleDiamanteInterfacciaPubblica",
    ),
    (
        "taleld-diamante-interfaccia-pubblica.seedbc.bin",
        "TaleldDiamanteInterfacciaPubblica",
    ),
    (
        "taleld-crea-pacchetto-interfaccia-pubblica.seedbc.bin",
        "TaleldCreaPacchettoParametricoQuattroInterfacciaPubblica",
    ),
    (
        "taleld-pacchetto-interfaccia-pubblica.seedbc.bin",
        "TaleldDaPacchettoParametricoInterfacciaPubblica",
    ),
)
LIBRERIA = ROOT / "docs/normativa/vettori/moduli-multipli/libreria.tale"
PRINCIPALE = ROOT / "docs/normativa/vettori/moduli-multipli/principale.tale"
PRINCIPALE_INVERTITO = (
    ROOT / "docs/normativa/vettori/moduli-multipli/principale-importi-invertiti.tale"
)
PRINCIPALE_UN_IMPORTO = (
    ROOT / "docs/normativa/vettori/moduli-multipli/principale-un-importo.tale"
)
LIBRERIA_FIRME = (
    ROOT / "docs/normativa/vettori/moduli-multipli/libreria-firme.tale"
)
PRINCIPALE_COSTANTE = (
    ROOT / "docs/normativa/vettori/moduli-multipli/principale-costante.tale"
)
LIBRERIA_FIRME_BINARIE = (
    ROOT / "docs/normativa/vettori/moduli-multipli/libreria-firme-binarie.tale"
)
PRINCIPALE_SOMMA = (
    ROOT / "docs/normativa/vettori/moduli-multipli/principale-somma.tale"
)
LIBRERIA_ALGEBRA = (
    ROOT / "docs/normativa/vettori/moduli-multipli/libreria-algebra.tale"
)
LIBRERIA_MATEMATICA_SOMMA = (
    ROOT / "docs/normativa/vettori/moduli-multipli/libreria-matematica-somma.tale"
)
PRINCIPALE_TRE_MODULI = (
    ROOT / "docs/normativa/vettori/moduli-multipli/principale-tre-moduli.tale"
)
LIBRERIA_MATEMATICA_TRANSITIVA = (
    ROOT / "docs/normativa/vettori/moduli-multipli/libreria-matematica-transitiva.tale"
)
PRINCIPALE_TRANSITIVO = (
    ROOT / "docs/normativa/vettori/moduli-multipli/principale-transitivo.tale"
)
LIBRERIA_CALCOLO_DIAMANTE = (
    ROOT / "docs/normativa/vettori/moduli-multipli/libreria-calcolo-diamante.tale"
)
PRINCIPALE_DIAMANTE = (
    ROOT / "docs/normativa/vettori/moduli-multipli/principale-diamante.tale"
)
LIBRERIA_MINIMA = ROOT / "docs/normativa/vettori/moduli/libreria.tale"
PRINCIPALE_MINIMO = ROOT / "docs/normativa/vettori/moduli/principale.tale"


def carica(nome: str, path: Path):
    spec = importlib.util.spec_from_file_location(nome, path)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def esegui_blob(vm: Path, programma: bytes) -> bytes:
    VM_INPUT.write_bytes(programma)
    VM_OUTPUT.unlink(missing_ok=True)
    esito = subprocess.run([str(vm)], check=False, capture_output=True)
    if esito.returncode != 0 or not VM_OUTPUT.is_file():
        raise RuntimeError(
            f"macchina Seed fallita: {esito.returncode}"
        )
    return VM_OUTPUT.read_bytes()


def esegui(vm: Path, artefatto: Path) -> bytes:
    return esegui_blob(vm, artefatto.read_bytes())


def codice_tfd1(dati: bytes) -> str | None:
    if not dati.startswith(b"TFD1") or len(dati) < 18:
        return None
    dimensione = int.from_bytes(dati[4:6], "little")
    fine = 6 + dimensione
    if len(dati) != fine + 12:
        return None
    return dati[6:fine].decode("ascii")


def sezione_talo(blob: bytes, tipo: int) -> tuple[int, int]:
    for indice in range(int.from_bytes(blob[10:12], "little")):
        base = 32 + indice * 32
        if int.from_bytes(blob[base:base + 4], "little") == tipo:
            return (
                int.from_bytes(blob[base + 8:base + 16], "little"),
                int.from_bytes(blob[base + 16:base + 24], "little"),
            )
    raise AssertionError(f"sezione TALO {tipo} assente")


def aggiorna_crc_talo(mutato: bytearray) -> bytes:
    mutato[24:32] = bytes(8)
    mutato[24:28] = zlib.crc32(mutato).to_bytes(4, "little")
    return bytes(mutato)


def rendi_ciclo_topologico(blob: bytes) -> bytes:
    mutato = bytearray(blob)
    offset, dimensione = sezione_talo(blob, 2)
    importo = definizione = None
    for record in range(offset, offset + dimensione, 24):
        indice_sezione = int.from_bytes(blob[record + 4:record + 8], "little")
        legame = int.from_bytes(blob[record + 16:record + 20], "little")
        if indice_sezione == 0xFFFFFFFF and legame == 3:
            importo = record
        if indice_sezione != 0xFFFFFFFF and legame == 2:
            definizione = record
    assert importo is not None and definizione is not None
    mutato[importo:importo + 4] = blob[definizione:definizione + 4]
    return aggiorna_crc_talo(mutato)


def main() -> int:
    piattaforma = f"{os.uname().sysname}-{os.uname().machine}"
    if piattaforma not in ("Darwin-arm64", "Darwin-aarch64"):
        print(f"FAIL: richiede macOS arm64, ora {piattaforma}", file=sys.stderr)
        return 2
    si = carica("interfaccia_pubblica_vm_interprete", INTERPRETE)
    em = carica("interfaccia_pubblica_vm_emettitore", EMETTITORE)
    vi = carica("interfaccia_pubblica_vm_formato", INTERFACCIA)
    fi = carica("interfaccia_pubblica_vm_firme", FIRME)
    fb = carica("interfaccia_pubblica_vm_firme_binarie", FIRME_BINARIE)
    programma = si.load_seed(FILES[0])
    for path in FILES[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(programma.routines) & set(aggiunta.routines)
        if duplicati:
            print(f"FAIL: procedure duplicate {sorted(duplicati)}", file=sys.stderr)
            return 1
        programma.routines.update(aggiunta.routines)
    prodotto = si.Interpreter(programma)
    sorgente_libreria = LIBRERIA.read_bytes()
    sorgente_principale = PRINCIPALE.read_bytes()
    sorgente_principale_invertito = PRINCIPALE_INVERTITO.read_bytes()
    sorgente_principale_uno = PRINCIPALE_UN_IMPORTO.read_bytes()
    sorgente_libreria_firme = LIBRERIA_FIRME.read_bytes()
    sorgente_principale_costante = PRINCIPALE_COSTANTE.read_bytes()
    sorgente_libreria_binaria = LIBRERIA_FIRME_BINARIE.read_bytes()
    sorgente_principale_somma = PRINCIPALE_SOMMA.read_bytes()
    sorgente_algebra = LIBRERIA_ALGEBRA.read_bytes()
    sorgente_matematica_tre = LIBRERIA_MATEMATICA_SOMMA.read_bytes()
    sorgente_principale_tre = PRINCIPALE_TRE_MODULI.read_bytes()
    sorgente_matematica_transitiva = LIBRERIA_MATEMATICA_TRANSITIVA.read_bytes()
    sorgente_principale_transitivo = PRINCIPALE_TRANSITIVO.read_bytes()
    sorgente_calcolo_diamante = LIBRERIA_CALCOLO_DIAMANTE.read_bytes()
    sorgente_principale_diamante = PRINCIPALE_DIAMANTE.read_bytes()
    sorgente_libreria_minima = LIBRERIA_MINIMA.read_bytes()
    sorgente_principale_minimo = PRINCIPALE_MINIMO.read_bytes()
    oggetto_libreria_minima = bytes(
        prodotto.call(
            "TalecModuloLibreriaSorgente",
            [list(sorgente_libreria_minima), len(sorgente_libreria_minima)],
        )
    )
    oggetto_principale_minimo = bytes(
        prodotto.call(
            "TalecModuloPrincipaleSorgente",
            [list(sorgente_principale_minimo), len(sorgente_principale_minimo)],
        )
    )
    macho_minimo = bytes(prodotto.call("TaleldModuliCanone", []))
    tali = bytes(
        prodotto.call(
            "TalecInterfacciaPubblica",
            [list(sorgente_libreria), len(sorgente_libreria)],
        )
    )
    oggetto_libreria = bytes(
        prodotto.call(
            "TalecOggettoLibreriaInterfacciaPubblica",
            [list(sorgente_libreria), len(sorgente_libreria)],
        )
    )
    oggetto_principale = bytes(
        prodotto.call(
            "TalecOggettoPrincipaleInterfacciaPubblica",
            [
                list(sorgente_principale),
                len(sorgente_principale),
                list(tali),
                len(tali),
            ],
        )
    )
    programma_principale_invertito = em.emit_talec_oggetto_principale_interfaccia(
        write=False,
        verbose=False,
        input_source=sorgente_principale_invertito,
        input_tali=tali,
    )
    tali_invertita = vi.interfaccia(
        "matematica", ["raddoppia", "incrementa"]
    )
    programma_doppio_inverso = em.emit_talec_oggetto_principale_interfaccia(
        write=False,
        verbose=False,
        input_source=sorgente_principale_invertito,
        input_tali=tali_invertita,
    )
    programma_principale_uno = em.emit_talec_oggetto_principale_interfaccia(
        write=False,
        verbose=False,
        input_source=sorgente_principale_uno,
        input_tali=tali,
    )
    tali_incrementa = vi.interfaccia("matematica", ["incrementa"])
    programma_principale_uno_minimo = (
        em.emit_talec_oggetto_principale_interfaccia(
            write=False,
            verbose=False,
            input_source=sorgente_principale_uno,
            input_tali=tali_incrementa,
        )
    )
    macho = bytes(
        prodotto.call(
            "TaleldInterfacciaPubblica",
            [
                list(oggetto_libreria),
                len(oggetto_libreria),
                list(oggetto_principale),
                len(oggetto_principale),
            ],
        )
    )
    tali_firme = bytes(
        prodotto.call(
            "TalecInterfacciaPubblica",
            [list(sorgente_libreria_firme), len(sorgente_libreria_firme)],
        )
    )
    oggetto_libreria_firme = bytes(
        prodotto.call(
            "TalecOggettoLibreriaInterfacciaPubblica",
            [list(sorgente_libreria_firme), len(sorgente_libreria_firme)],
        )
    )
    oggetto_principale_costante = bytes(
        prodotto.call(
            "TalecOggettoPrincipaleInterfacciaPubblica",
            [
                list(sorgente_principale_costante),
                len(sorgente_principale_costante),
                list(tali_firme),
                len(tali_firme),
            ],
        )
    )
    macho_costante = bytes(
        prodotto.call(
            "TaleldInterfacciaPubblica",
            [
                list(oggetto_libreria_firme),
                len(oggetto_libreria_firme),
                list(oggetto_principale_costante),
                len(oggetto_principale_costante),
            ],
        )
    )
    tali_binarie = bytes(
        prodotto.call(
            "TalecInterfacciaPubblica",
            [list(sorgente_libreria_binaria), len(sorgente_libreria_binaria)],
        )
    )
    oggetto_libreria_binaria = bytes(
        prodotto.call(
            "TalecOggettoLibreriaInterfacciaPubblica",
            [list(sorgente_libreria_binaria), len(sorgente_libreria_binaria)],
        )
    )
    oggetto_principale_somma = bytes(
        prodotto.call(
            "TalecOggettoPrincipaleInterfacciaPubblica",
            [
                list(sorgente_principale_somma),
                len(sorgente_principale_somma),
                list(tali_binarie),
                len(tali_binarie),
            ],
        )
    )
    macho_somma = bytes(
        prodotto.call(
            "TaleldInterfacciaPubblica",
            [
                list(oggetto_libreria_binaria),
                len(oggetto_libreria_binaria),
                list(oggetto_principale_somma),
                len(oggetto_principale_somma),
            ],
        )
    )
    tali_algebra = bytes(
        prodotto.call(
            "TalecInterfacciaModularePubblica",
            [list(sorgente_algebra), len(sorgente_algebra), 0],
        )
    )
    tali_matematica_tre = bytes(
        prodotto.call(
            "TalecInterfacciaModularePubblica",
            [list(sorgente_matematica_tre), len(sorgente_matematica_tre), 1],
        )
    )
    oggetto_algebra = bytes(
        prodotto.call(
            "TalecOggettoLibreriaTrePubblico",
            [list(sorgente_algebra), len(sorgente_algebra), 0],
        )
    )
    oggetto_matematica_tre = bytes(
        prodotto.call(
            "TalecOggettoLibreriaTrePubblico",
            [list(sorgente_matematica_tre), len(sorgente_matematica_tre), 1],
        )
    )
    oggetto_principale_tre = bytes(
        prodotto.call(
            "TalecOggettoPrincipaleTreInterfacciaPubblica",
            [
                list(sorgente_principale_tre),
                len(sorgente_principale_tre),
                list(tali_algebra),
                len(tali_algebra),
                list(tali_matematica_tre),
                len(tali_matematica_tre),
            ],
        )
    )
    macho_tre = bytes(
        prodotto.call(
            "TaleldTreInterfacciaPubblica",
            [
                list(oggetto_algebra),
                len(oggetto_algebra),
                list(oggetto_matematica_tre),
                len(oggetto_matematica_tre),
                list(oggetto_principale_tre),
                len(oggetto_principale_tre),
            ],
        )
    )
    tali_matematica_transitiva = bytes(
        prodotto.call(
            "TalecInterfacciaModularePubblica",
            [
                list(sorgente_matematica_transitiva),
                len(sorgente_matematica_transitiva),
                1,
            ],
        )
    )
    oggetto_matematica_transitiva = bytes(
        prodotto.call(
            "TalecOggettoRamoPubblico",
            [
                list(sorgente_matematica_transitiva),
                len(sorgente_matematica_transitiva),
                list(tali_algebra),
                len(tali_algebra),
            ],
        )
    )
    oggetto_principale_transitivo = bytes(
        prodotto.call(
            "TalecOggettoPrincipaleTransitivoInterfacciaPubblica",
            [
                list(sorgente_principale_transitivo),
                len(sorgente_principale_transitivo),
                list(tali_matematica_transitiva),
                len(tali_matematica_transitiva),
            ],
        )
    )
    macho_transitivo = bytes(
        prodotto.call(
            "TaleldTreInterfacciaPubblica",
            [
                list(oggetto_algebra),
                len(oggetto_algebra),
                list(oggetto_matematica_transitiva),
                len(oggetto_matematica_transitiva),
                list(oggetto_principale_transitivo),
                len(oggetto_principale_transitivo),
            ],
        )
    )
    tali_calcolo_diamante = bytes(
        prodotto.call(
            "TalecInterfacciaModularePubblica",
            [list(sorgente_calcolo_diamante), len(sorgente_calcolo_diamante), 2],
        )
    )
    oggetto_calcolo_diamante = bytes(
        prodotto.call(
            "TalecOggettoRamoPubblico",
            [
                list(sorgente_calcolo_diamante),
                len(sorgente_calcolo_diamante),
                list(tali_algebra),
                len(tali_algebra),
            ],
        )
    )
    oggetto_principale_diamante = bytes(
        prodotto.call(
            "TalecOggettoPrincipaleDiamanteInterfacciaPubblica",
            [
                list(sorgente_principale_diamante),
                len(sorgente_principale_diamante),
                list(tali_matematica_transitiva),
                len(tali_matematica_transitiva),
                list(tali_calcolo_diamante),
                len(tali_calcolo_diamante),
            ],
        )
    )
    macho_diamante = bytes(
        prodotto.call(
            "TaleldDiamanteInterfacciaPubblica",
            [
                list(oggetto_algebra),
                len(oggetto_algebra),
                list(oggetto_matematica_transitiva),
                len(oggetto_matematica_transitiva),
                list(oggetto_calcolo_diamante),
                len(oggetto_calcolo_diamante),
                list(oggetto_principale_diamante),
                len(oggetto_principale_diamante),
            ],
        )
    )
    ordine_pacchetto = (
        oggetto_calcolo_diamante,
        oggetto_principale_diamante,
        oggetto_algebra,
        oggetto_matematica_transitiva,
    )
    argomenti_pacchetto: list[object] = []
    for oggetto in ordine_pacchetto:
        argomenti_pacchetto.extend((list(oggetto), len(oggetto)))
    piano_topologico = prodotto.call(
        "PianoTopologicoQuattro", argomenti_pacchetto
    )
    argomenti_parametrici = argomenti_piano_parametrico(*ordine_pacchetto)
    piano_parametrico = prodotto.call(
        "PianoTopologicoParametrico", argomenti_parametrici
    )
    pacchetto_diamante = bytes(
        prodotto.call(
            "TaleldCreaPacchettoParametricoQuattroInterfacciaPubblica",
            argomenti_pacchetto,
        )
    )
    macho_da_pacchetto = bytes(
        prodotto.call(
            "TaleldDaPacchettoParametricoInterfacciaPubblica",
            [list(pacchetto_diamante), len(pacchetto_diamante)],
        )
    )
    macho_da_piano_parametrico = bytes(
        prodotto.call("TaleldDaPianoParametrico", argomenti_parametrici)
    )
    if (
        piano_topologico != [1, 2, 3, 0, 1]
        or piano_parametrico != [1, 4, 2, 3, 0, 1]
        or pacchetto_diamante
        != bytes(prodotto.call("PacchettoParametricoQuattroCanone", []))
        or macho_da_piano_parametrico != macho_diamante
        or macho_da_pacchetto != macho_diamante
    ):
        print("FAIL: oracolo Seed TALP pubblico divergente", file=sys.stderr)
        return 1
    attesi = (
        tali,
        oggetto_libreria,
        oggetto_principale,
        macho,
        oggetto_principale_tre,
        oggetto_matematica_transitiva,
        oggetto_principale_transitivo,
        macho_tre,
        oggetto_principale_diamante,
        macho_diamante,
        pacchetto_diamante,
        macho_da_pacchetto,
    )

    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    vm = build / "seed-vm-run-interfaccia-pubblica"
    shutil.copy2(VM_PRE, vm)
    vm.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(vm)],
        check=True,
        capture_output=True,
    )
    for (nome, _), atteso in zip(ARTEFATTI, attesi, strict=True):
        try:
            ottenuto = esegui(vm, ROOT / "src/seed" / nome)
        except RuntimeError as errore:
            print(f"FAIL: VM({nome}): {errore}", file=sys.stderr)
            return 1
        if ottenuto != atteso:
            print(f"FAIL: VM({nome}) diversa dall'interprete Seed", file=sys.stderr)
            return 1

    programma_tali_firme = em.emit_talec_interfaccia_pubblica(
        write=False,
        verbose=False,
        input_source=sorgente_libreria_firme,
    )
    programma_libreria_firme = em.emit_talec_oggetto_libreria_interfaccia(
        write=False,
        verbose=False,
        input_source=sorgente_libreria_firme,
    )
    programma_principale_costante = em.emit_talec_oggetto_principale_interfaccia(
        write=False,
        verbose=False,
        input_source=sorgente_principale_costante,
        input_tali=tali_firme,
    )
    programma_collegatore_costante = em.emit_taleld_interfaccia_pubblica(
        write=False,
        verbose=False,
        input_libreria=oggetto_libreria_firme,
        input_principale=oggetto_principale_costante,
    )
    osservati_firme = tuple(
        esegui_blob(vm, blob)
        for blob in (
            programma_tali_firme,
            programma_libreria_firme,
            programma_principale_costante,
            programma_collegatore_costante,
        )
    )
    if osservati_firme != (
        tali_firme,
        oggetto_libreria_firme,
        oggetto_principale_costante,
        macho_costante,
    ) or tuple(map(len, osservati_firme[:3])) != (108, 258, 259):
        print("FAIL: VM non conserva la catena a firma nullaria", file=sys.stderr)
        return 1

    programma_tali_binarie = em.emit_talec_interfaccia_pubblica(
        write=False,
        verbose=False,
        input_source=sorgente_libreria_binaria,
    )
    programma_libreria_binaria = em.emit_talec_oggetto_libreria_interfaccia(
        write=False,
        verbose=False,
        input_source=sorgente_libreria_binaria,
    )
    programma_principale_somma = em.emit_talec_oggetto_principale_interfaccia(
        write=False,
        verbose=False,
        input_source=sorgente_principale_somma,
        input_tali=tali_binarie,
    )
    programma_collegatore_somma = em.emit_taleld_interfaccia_pubblica(
        write=False,
        verbose=False,
        input_libreria=oggetto_libreria_binaria,
        input_principale=oggetto_principale_somma,
    )
    osservati_binari = tuple(
        esegui_blob(vm, blob)
        for blob in (
            programma_tali_binarie,
            programma_libreria_binaria,
            programma_principale_somma,
            programma_collegatore_somma,
        )
    )
    if osservati_binari != (
        tali_binarie,
        oggetto_libreria_binaria,
        oggetto_principale_somma,
        macho_somma,
    ) or tuple(map(len, osservati_binari[:3])) != (126, 297, 264):
        print("FAIL: VM non conserva la catena a firma binaria", file=sys.stderr)
        return 1

    programmi_tre = (
        em.emit_talec_interfaccia_pubblica(
            write=False,
            verbose=False,
            input_source=sorgente_algebra,
            expected_modular_role=0,
        ),
        em.emit_talec_interfaccia_pubblica(
            write=False,
            verbose=False,
            input_source=sorgente_matematica_tre,
            expected_modular_role=1,
        ),
        em.emit_talec_oggetto_libreria_interfaccia(
            write=False,
            verbose=False,
            input_source=sorgente_algebra,
            expected_modular_role=0,
        ),
        em.emit_talec_oggetto_matematica_tre_interfaccia(
            write=False,
            verbose=False,
            input_source=sorgente_matematica_tre,
            input_tali_algebra=tali_algebra,
        ),
        em.emit_talec_oggetto_principale_tre_interfaccia(
            write=False,
            verbose=False,
            input_source=sorgente_principale_tre,
            input_tali_algebra=tali_algebra,
            input_tali_matematica=tali_matematica_tre,
        ),
        em.emit_taleld_tre_interfaccia_pubblica(
            write=False,
            verbose=False,
            input_algebra=oggetto_algebra,
            input_matematica=oggetto_matematica_tre,
            input_principale=oggetto_principale_tre,
        ),
    )
    osservati_tre = tuple(esegui_blob(vm, blob) for blob in programmi_tre)
    attesi_tre = (
        tali_algebra,
        tali_matematica_tre,
        oggetto_algebra,
        oggetto_matematica_tre,
        oggetto_principale_tre,
        macho_tre,
    )
    if osservati_tre != attesi_tre or tuple(map(len, osservati_tre[:5])) != (
        62,
        60,
        173,
        168,
        316,
    ):
        print("FAIL: VM non conserva la catena a tre unità", file=sys.stderr)
        return 1

    programmi_transitivi = (
        em.emit_talec_interfaccia_pubblica(
            write=False,
            verbose=False,
            input_source=sorgente_matematica_transitiva,
            expected_modular_role=1,
        ),
        em.emit_talec_oggetto_matematica_tre_interfaccia(
            write=False,
            verbose=False,
            input_source=sorgente_matematica_transitiva,
            input_tali_algebra=tali_algebra,
        ),
        em.emit_talec_oggetto_principale_transitivo_interfaccia(
            write=False,
            verbose=False,
            input_source=sorgente_principale_transitivo,
            input_tali_matematica=tali_matematica_transitiva,
        ),
        em.emit_taleld_tre_interfaccia_pubblica(
            write=False,
            verbose=False,
            input_algebra=oggetto_algebra,
            input_matematica=oggetto_matematica_transitiva,
            input_principale=oggetto_principale_transitivo,
        ),
    )
    osservati_transitivi = tuple(
        esegui_blob(vm, blob) for blob in programmi_transitivi
    )
    attesi_transitivi = (
        tali_matematica_transitiva,
        oggetto_matematica_transitiva,
        oggetto_principale_transitivo,
        macho_transitivo,
    )
    if osservati_transitivi != attesi_transitivi or tuple(
        map(len, osservati_transitivi[:3])
    ) != (63, 303, 259):
        print("FAIL: VM non conserva la dipendenza transitiva", file=sys.stderr)
        return 1

    programmi_diamante = (
        em.emit_talec_interfaccia_pubblica(
            write=False,
            verbose=False,
            input_source=sorgente_calcolo_diamante,
            expected_modular_role=2,
        ),
        em.emit_talec_oggetto_matematica_tre_interfaccia(
            write=False,
            verbose=False,
            input_source=sorgente_calcolo_diamante,
            input_tali_algebra=tali_algebra,
        ),
        em.emit_talec_oggetto_principale_diamante_interfaccia(
            write=False,
            verbose=False,
            input_source=sorgente_principale_diamante,
            input_tali_matematica=tali_matematica_transitiva,
            input_tali_calcolo=tali_calcolo_diamante,
        ),
    )
    osservati_diamante = tuple(
        esegui_blob(vm, blob) for blob in programmi_diamante
    )
    attesi_diamante = (
        tali_calcolo_diamante,
        oggetto_calcolo_diamante,
        oggetto_principale_diamante,
    )
    if osservati_diamante != attesi_diamante or tuple(
        map(len, osservati_diamante[:3])
    ) != (60, 327, 317):
        print("FAIL: VM non conserva il grafo a diamante", file=sys.stderr)
        return 1
    programmi_minimi = (
        em.emit_talec_modulo_libreria_sorgente(
            write=False,
            verbose=False,
            input_source=sorgente_libreria_minima,
        ),
        em.emit_talec_modulo_principale_sorgente(
            write=False,
            verbose=False,
            input_source=sorgente_principale_minimo,
        ),
    )
    if tuple(esegui_blob(vm, blob) for blob in programmi_minimi) != (
        oggetto_libreria_minima,
        oggetto_principale_minimo,
    ):
        print("FAIL: VM non produce i due TALO minimi separati", file=sys.stderr)
        return 1

    casi_parametrici = (
        (
            2,
            (oggetto_principale_minimo, oggetto_libreria_minima),
            "PacchettoParametricoDueCanone",
            macho_minimo,
            [1, 2, 1, 0],
        ),
        (
            3,
            (oggetto_principale_tre, oggetto_algebra, oggetto_matematica_tre),
            "PacchettoParametricoTreCanone",
            macho_tre,
            [1, 3, 1, 2, 0],
        ),
    )
    for (
        quanti,
        oggetti_parametrici,
        canone,
        atteso_macho,
        piano_atteso,
    ) in casi_parametrici:
        argomenti_piano = argomenti_piano_parametrico(*oggetti_parametrici)
        piano = prodotto.call("PianoTopologicoParametrico", argomenti_piano)
        macho_da_piano = bytes(
            prodotto.call("TaleldDaPianoParametrico", argomenti_piano)
        )
        programma = em.emit_taleld_crea_pacchetto_interfaccia_pubblica(
            write=False,
            verbose=False,
            input_objects=oggetti_parametrici,
        )
        pacchetto_parametrico = esegui_blob(vm, programma)
        piano_da_pacchetto = prodotto.call(
            "PianoPacchettoTopologico",
            [list(pacchetto_parametrico), len(pacchetto_parametrico)],
        )
        macho_da_pacchetto_topologico = bytes(
            prodotto.call(
                "TaleldPacchettoTopologico",
                [list(pacchetto_parametrico), len(pacchetto_parametrico)],
            )
        )
        programma_collegatore = em.emit_taleld_pacchetto_interfaccia_pubblica(
            write=False,
            verbose=False,
            input_package=pacchetto_parametrico,
        )
        if (
            pacchetto_parametrico[:8]
            != b"TALP\x02\x00" + bytes((quanti, 0))
            or pacchetto_parametrico != bytes(prodotto.call(canone, []))
            or piano != piano_atteso
            or piano_da_pacchetto != piano_atteso
            or macho_da_piano != atteso_macho
            or macho_da_pacchetto_topologico != atteso_macho
            or esegui_blob(vm, programma_collegatore) != atteso_macho
        ):
            print(f"FAIL: VM non converge su TALP v2 con N={quanti}", file=sys.stderr)
            return 1
        duplicati = (
            (oggetto_libreria_minima, oggetto_libreria_minima)
            if quanti == 2
            else (oggetto_algebra, oggetto_matematica_tre, oggetto_matematica_tre)
        )
        programma_duplicato = em.emit_taleld_crea_pacchetto_interfaccia_pubblica(
            write=False,
            verbose=False,
            input_objects=duplicati,
        )
        if codice_tfd1(esegui_blob(vm, programma_duplicato)) != (
            "TALE-E-TALELD-INTERFACCIA-OGGETTI-001"
        ):
            print(f"FAIL: VM accetta un duplicato TALP v2 con N={quanti}", file=sys.stderr)
            return 1
        programma_con_coda = em.emit_taleld_pacchetto_interfaccia_pubblica(
            write=False,
            verbose=False,
            input_package=pacchetto_parametrico + b"\x00",
        )
        if codice_tfd1(esegui_blob(vm, programma_con_coda)) != (
            "TALE-E-TALELD-INTERFACCIA-PACCHETTO-001"
        ):
            print(f"FAIL: VM accetta una coda TALP v2 con N={quanti}", file=sys.stderr)
            return 1

    programma_pacchetto = em.emit_taleld_crea_pacchetto_interfaccia_pubblica(
        write=False,
        verbose=False,
        input_objects=ordine_pacchetto,
    )
    pacchetto_vm = esegui_blob(vm, programma_pacchetto)
    if pacchetto_vm != pacchetto_diamante:
        print("FAIL: VM non produce il TALP v2 canonico", file=sys.stderr)
        return 1
    programma_da_pacchetto = em.emit_taleld_pacchetto_interfaccia_pubblica(
        write=False,
        verbose=False,
        input_package=pacchetto_vm,
    )
    if esegui_blob(vm, programma_da_pacchetto) != macho_diamante:
        print("FAIL: VM non collega il TALP v2 pubblico", file=sys.stderr)
        return 1

    pacchetto_cinque = bytes(
        prodotto.call("PacchettoTopologicoCinqueCanone", [])
    )
    programma_cinque = em.emit_taleld_pacchetto_interfaccia_pubblica(
        write=False,
        verbose=False,
        input_package=pacchetto_cinque,
    )
    if codice_tfd1(esegui_blob(vm, programma_cinque)) != (
        "TALE-E-TALELD-INTERFACCIA-PACCHETTO-001"
    ):
        print("FAIL: VM pubblica accetta TALP v2 N=5", file=sys.stderr)
        return 1

    programma_ramo_tali_errata = em.emit_talec_oggetto_matematica_tre_interfaccia(
        write=False,
        verbose=False,
        input_source=sorgente_calcolo_diamante,
        input_tali_algebra=tali_matematica_transitiva,
    )
    if codice_tfd1(esegui_blob(vm, programma_ramo_tali_errata)) != (
        "TALE-E-TALEC-INTERFACCIA-TALI-001"
    ):
        print("FAIL: VM accetta TALI derivata nel ramo calcolo", file=sys.stderr)
        return 1
    programma_diamante_tali_scambiate = (
        em.emit_talec_oggetto_principale_diamante_interfaccia(
            write=False,
            verbose=False,
            input_source=sorgente_principale_diamante,
            input_tali_matematica=tali_calcolo_diamante,
            input_tali_calcolo=tali_matematica_transitiva,
        )
    )
    if codice_tfd1(esegui_blob(vm, programma_diamante_tali_scambiate)) != (
        "TALE-E-TALEC-INTERFACCIA-TALI-001"
    ):
        print("FAIL: VM accetta TALI del diamante scambiate", file=sys.stderr)
        return 1
    oggetti_diamante = (
        oggetto_algebra,
        oggetto_matematica_transitiva,
        oggetto_calcolo_diamante,
        oggetto_principale_diamante,
    )
    permutazioni_diamante = tuple(
        oggetti_diamante[i:] + oggetti_diamante[:i] for i in range(4)
    ) + (tuple(reversed(oggetti_diamante)),)
    for indice, permutazione in enumerate(permutazioni_diamante, 1):
        programma = em.emit_taleld_crea_pacchetto_interfaccia_pubblica(
            write=False,
            verbose=False,
            input_objects=permutazione,
        )
        pacchetto_permutato = esegui_blob(vm, programma)
        programma_collegatore = em.emit_taleld_pacchetto_interfaccia_pubblica(
            write=False,
            verbose=False,
            input_package=pacchetto_permutato,
        )
        if (
            not pacchetto_permutato.startswith(b"TALP\x02\x00\x04\x00")
            or len(pacchetto_permutato) != 1144
            or esegui_blob(vm, programma_collegatore) != macho_diamante
        ):
            print(
                f"FAIL: VM non pacchetta/normalizza la permutazione TALO {indice}/5",
                file=sys.stderr,
            )
            return 1
    for nome, oggetti_ostili in (
        (
            "duplicato",
            (
                oggetto_algebra,
                oggetto_matematica_transitiva,
                oggetto_calcolo_diamante,
                oggetto_calcolo_diamante,
            ),
        ),
        (
            "alterato",
            (
                oggetto_algebra,
                oggetto_matematica_transitiva,
                oggetto_calcolo_diamante,
                oggetto_principale_diamante[:-1]
                + bytes((oggetto_principale_diamante[-1] ^ 1,)),
            ),
        ),
        (
            "troncato",
            (
                oggetto_algebra,
                oggetto_matematica_transitiva,
                oggetto_calcolo_diamante,
                oggetto_principale_diamante[:-1],
            ),
        ),
    ):
        programma = em.emit_taleld_crea_pacchetto_interfaccia_pubblica(
            write=False,
            verbose=False,
            input_objects=oggetti_ostili,
        )
        if codice_tfd1(esegui_blob(vm, programma)) != (
            "TALE-E-TALELD-INTERFACCIA-OGGETTI-001"
        ):
            print(f"FAIL: VM accetta TALO {nome}", file=sys.stderr)
            return 1

    pacchetti_ostili: list[tuple[str, bytes]] = []
    magia = bytearray(pacchetto_diamante); magia[3] = ord("X")
    pacchetti_ostili.append(("magia", bytes(magia)))
    versione = bytearray(pacchetto_diamante); versione[4] = 1
    pacchetti_ostili.append(("versione", bytes(versione)))
    conteggio = bytearray(pacchetto_diamante); conteggio[6] = 3
    pacchetti_ostili.append(("conteggio", bytes(conteggio)))
    riservato = bytearray(pacchetto_diamante); riservato[7] = 1
    pacchetti_ostili.append(("riservato", bytes(riservato)))
    zero = bytearray(pacchetto_diamante); zero[8:12] = b"\x00\x00\x00\x00"
    pacchetti_ostili.append(("lunghezza nulla", bytes(zero)))
    incoerente = bytearray(pacchetto_diamante)
    incoerente[8:12] = struct.pack("<I", len(ordine_pacchetto[0]) + 1)
    pacchetti_ostili.append(("lunghezza incoerente", bytes(incoerente)))
    pacchetti_ostili.append(("troncato", pacchetto_diamante[:-1]))
    pacchetti_ostili.append(("con coda", pacchetto_diamante + b"\x00"))
    corrotto = bytearray(pacchetto_diamante); corrotto[-1] ^= 1
    pacchetti_ostili.append(("payload corrotto", bytes(corrotto)))
    algebra_metadati_ostili = bytearray(oggetto_algebra)
    algebra_metadati_ostili[152] = 255
    algebra_metadati_ostili[24:32] = bytes(8)
    algebra_metadati_ostili[24:28] = zlib.crc32(
        algebra_metadati_ostili
    ).to_bytes(4, "little")
    ordine_metadati_ostili = (
        oggetto_calcolo_diamante,
        oggetto_principale_diamante,
        bytes(algebra_metadati_ostili),
        oggetto_matematica_transitiva,
    )
    pacchetti_ostili.append(
        (
            "metadati TALO fuori limite",
            b"TALP\x02\x00\x04\x00"
            + struct.pack(
                "<IIII", *tuple(map(len, ordine_metadati_ostili))
            )
            + b"".join(ordine_metadati_ostili),
        )
    )
    algebra_codice_mutato = bytearray(oggetto_algebra)
    algebra_codice_mutato[128] ^= 1
    algebra_codice_mutato[24:32] = bytes(8)
    algebra_codice_mutato[24:28] = zlib.crc32(algebra_codice_mutato).to_bytes(
        4, "little"
    )
    if prodotto.call(
        "RuoloGrafoDaMetadati",
        [list(algebra_codice_mutato), len(algebra_codice_mutato)],
    ) != 1:
        print("FAIL: il ruolo VM dipende dal codice TALO", file=sys.stderr)
        return 1
    ordine_codice_mutato = (
        oggetto_calcolo_diamante,
        oggetto_principale_diamante,
        bytes(algebra_codice_mutato),
        oggetto_matematica_transitiva,
    )
    argomenti_codice_mutato: list[object] = []
    for oggetto in ordine_codice_mutato:
        argomenti_codice_mutato.extend((list(oggetto), len(oggetto)))
    if prodotto.call(
        "PianoTopologicoQuattro", argomenti_codice_mutato
    )[0] != 1:
        print("FAIL: il piano VM dipende dal codice TALO", file=sys.stderr)
        return 1
    if prodotto.call(
        "PianoTopologicoParametrico",
        argomenti_piano_parametrico(*ordine_codice_mutato),
    )[0] != 1:
        print("FAIL: il piano parametrico VM dipende dal codice TALO", file=sys.stderr)
        return 1
    pacchetti_ostili.append(
        (
            "codice mutato con ruolo conservato",
            b"TALP\x02\x00\x04\x00"
            + struct.pack("<IIII", *tuple(map(len, ordine_codice_mutato)))
            + b"".join(ordine_codice_mutato),
        )
    )
    principale_ciclico = rendi_ciclo_topologico(oggetto_principale_diamante)
    ordine_ciclico = (
        oggetto_calcolo_diamante,
        principale_ciclico,
        oggetto_algebra,
        oggetto_matematica_transitiva,
    )
    argomenti_ciclici: list[object] = []
    for oggetto in ordine_ciclico:
        argomenti_ciclici.extend((list(oggetto), len(oggetto)))
    if prodotto.call("PianoTopologicoQuattro", argomenti_ciclici)[0] != 0:
        print("FAIL: il piano VM accetta un ciclo", file=sys.stderr)
        return 1
    if prodotto.call(
        "PianoTopologicoParametrico",
        argomenti_piano_parametrico(*ordine_ciclico),
    )[0] != 0:
        print("FAIL: il piano parametrico VM accetta un ciclo", file=sys.stderr)
        return 1
    pacchetti_ostili.append(
        (
            "auto-dipendenza ciclica",
            b"TALP\x02\x00\x04\x00"
            + struct.pack("<IIII", *tuple(map(len, ordine_ciclico)))
            + b"".join(ordine_ciclico),
        )
    )
    for nome, pacchetto_ostile in pacchetti_ostili:
        programma = em.emit_taleld_pacchetto_interfaccia_pubblica(
            write=False,
            verbose=False,
            input_package=pacchetto_ostile,
        )
        if codice_tfd1(esegui_blob(vm, programma)) != (
            "TALE-E-TALELD-INTERFACCIA-PACCHETTO-001"
        ):
            print(f"FAIL: VM accetta TALP {nome}", file=sys.stderr)
            return 1

    programma_tali_intermedia_errata = (
        em.emit_talec_oggetto_matematica_tre_interfaccia(
            write=False,
            verbose=False,
            input_source=sorgente_matematica_transitiva,
            input_tali_algebra=tali_matematica_transitiva,
        )
    )
    if codice_tfd1(esegui_blob(vm, programma_tali_intermedia_errata)) != (
        "TALE-E-TALEC-INTERFACCIA-TALI-001"
    ):
        print("FAIL: VM non diagnostica la TALI della libreria intermedia", file=sys.stderr)
        return 1
    programma_tali_principale_errata = (
        em.emit_talec_oggetto_principale_transitivo_interfaccia(
            write=False,
            verbose=False,
            input_source=sorgente_principale_transitivo,
            input_tali_matematica=tali_algebra,
        )
    )
    if codice_tfd1(esegui_blob(vm, programma_tali_principale_errata)) != (
        "TALE-E-TALEC-INTERFACCIA-TALI-001"
    ):
        print("FAIL: VM non diagnostica la TALI del principale transitivo", file=sys.stderr)
        return 1
    programma_famiglia_incrociata = em.emit_taleld_tre_interfaccia_pubblica(
        write=False,
        verbose=False,
        input_algebra=oggetto_algebra,
        input_matematica=oggetto_matematica_transitiva,
        input_principale=oggetto_principale_tre,
    )
    if codice_tfd1(esegui_blob(vm, programma_famiglia_incrociata)) != (
        "TALE-E-TALELD-INTERFACCIA-OGGETTI-001"
    ):
        print("FAIL: VM accetta famiglie a tre unità incrociate", file=sys.stderr)
        return 1

    programma_ruolo_scambiato = em.emit_talec_interfaccia_pubblica(
        write=False,
        verbose=False,
        input_source=sorgente_matematica_tre,
        expected_modular_role=0,
    )
    if codice_tfd1(esegui_blob(vm, programma_ruolo_scambiato)) != (
        "TALE-E-TALEC-INTERFACCIA-LIBRERIA-001"
    ):
        print("FAIL: VM non diagnostica il ruolo libreria scambiato", file=sys.stderr)
        return 1
    programma_tali_scambiate = em.emit_talec_oggetto_principale_tre_interfaccia(
        write=False,
        verbose=False,
        input_source=sorgente_principale_tre,
        input_tali_algebra=tali_matematica_tre,
        input_tali_matematica=tali_algebra,
    )
    if codice_tfd1(esegui_blob(vm, programma_tali_scambiate)) != (
        "TALE-E-TALEC-INTERFACCIA-TALI-001"
    ):
        print("FAIL: VM non diagnostica le TALI scambiate", file=sys.stderr)
        return 1
    programma_oggetti_scambiati = em.emit_taleld_tre_interfaccia_pubblica(
        write=False,
        verbose=False,
        input_algebra=oggetto_matematica_tre,
        input_matematica=oggetto_algebra,
        input_principale=oggetto_principale_tre,
    )
    if codice_tfd1(esegui_blob(vm, programma_oggetti_scambiati)) != (
        "TALE-E-TALELD-INTERFACCIA-OGGETTI-001"
    ):
        print("FAIL: VM non diagnostica i TALO scambiati", file=sys.stderr)
        return 1

    oggetto_principale_invertito = esegui_blob(vm, programma_principale_invertito)
    oggetto_doppio_inverso = esegui_blob(vm, programma_doppio_inverso)
    oggetto_principale_uno = esegui_blob(vm, programma_principale_uno)
    oggetto_principale_uno_minimo = esegui_blob(
        vm, programma_principale_uno_minimo
    )
    programma_collegatore_invertito = em.emit_taleld_interfaccia_pubblica(
        write=False,
        verbose=False,
        input_libreria=oggetto_libreria,
        input_principale=oggetto_principale_invertito,
    )
    macho_invertito = esegui_blob(vm, programma_collegatore_invertito)
    programma_collegatore_uno = em.emit_taleld_interfaccia_pubblica(
        write=False,
        verbose=False,
        input_libreria=oggetto_libreria,
        input_principale=oggetto_principale_uno,
    )
    macho_uno = esegui_blob(vm, programma_collegatore_uno)
    atteso_principale_invertito = bytes(
        prodotto.call(
            "TalecOggettoPrincipaleInterfacciaPubblica",
            [
                list(sorgente_principale_invertito),
                len(sorgente_principale_invertito),
                list(tali),
                len(tali),
            ],
        )
    )
    if (
        oggetto_principale_invertito != atteso_principale_invertito
        or oggetto_doppio_inverso != oggetto_principale_invertito
        or oggetto_principale_invertito == oggetto_principale
        or macho_invertito != macho
    ):
        print("FAIL: VM non risolve la permutazione degli importi per nome", file=sys.stderr)
        return 1
    atteso_principale_uno = bytes(
        prodotto.call(
            "TalecOggettoPrincipaleInterfacciaPubblica",
            [
                list(sorgente_principale_uno),
                len(sorgente_principale_uno),
                list(tali),
                len(tali),
            ],
        )
    )
    atteso_macho_uno = bytes(
        prodotto.call(
            "TaleldInterfacciaPubblica",
            [
                list(oggetto_libreria),
                len(oggetto_libreria),
                list(atteso_principale_uno),
                len(atteso_principale_uno),
            ],
        )
    )
    if (
        len(oggetto_principale_uno) != 261
        or oggetto_principale_uno != atteso_principale_uno
        or oggetto_principale_uno_minimo != oggetto_principale_uno
        or macho_uno != atteso_macho_uno
    ):
        print("FAIL: VM non conserva il piano a un importo", file=sys.stderr)
        return 1

    tali_ostile = bytearray(tali)
    tali_ostile[0] = 0
    programma_tali_ostile = em.emit_talec_oggetto_principale_interfaccia(
        write=False,
        verbose=False,
        input_source=sorgente_principale,
        input_tali=bytes(tali_ostile),
    )
    if codice_tfd1(esegui_blob(vm, programma_tali_ostile)) != (
        "TALE-E-TALEC-INTERFACCIA-TALI-001"
    ):
        print("FAIL: VM non diagnostica la TALI ostile", file=sys.stderr)
        return 1
    firma_errata = bytearray(tali_firme)
    firma_errata[72] = 1
    firma_errata[74] = 1
    firma_errata = bytearray(fi.con_crc_tali(firma_errata))
    programma_firma_errata = em.emit_talec_oggetto_principale_interfaccia(
        write=False,
        verbose=False,
        input_source=sorgente_principale_costante,
        input_tali=bytes(firma_errata),
    )
    if codice_tfd1(esegui_blob(vm, programma_firma_errata)) != (
        "TALE-E-TALEC-INTERFACCIA-TALI-001"
    ):
        print("FAIL: VM non diagnostica l'arità TALI errata", file=sys.stderr)
        return 1
    firma_binaria_errata = bytearray(tali_binarie)
    firma_binaria_errata[84] = 1
    firma_binaria_errata = bytearray(fb.con_crc(firma_binaria_errata))
    programma_firma_binaria_errata = em.emit_talec_oggetto_principale_interfaccia(
        write=False,
        verbose=False,
        input_source=sorgente_principale_somma,
        input_tali=bytes(firma_binaria_errata),
    )
    if codice_tfd1(esegui_blob(vm, programma_firma_binaria_errata)) != (
        "TALE-E-TALEC-INTERFACCIA-TALI-001"
    ):
        print("FAIL: VM non diagnostica l'arità binaria errata", file=sys.stderr)
        return 1
    talo_ostile = bytearray(oggetto_libreria)
    talo_ostile[0] = 0
    programma_talo_ostile = em.emit_taleld_interfaccia_pubblica(
        write=False,
        verbose=False,
        input_libreria=bytes(talo_ostile),
        input_principale=oggetto_principale,
    )
    if codice_tfd1(esegui_blob(vm, programma_talo_ostile)) != (
        "TALE-E-TALELD-INTERFACCIA-OGGETTI-001"
    ):
        print("FAIL: VM non diagnostica il TALO ostile", file=sys.stderr)
        return 1
    programma_coppia_incompatibile = em.emit_taleld_interfaccia_pubblica(
        write=False,
        verbose=False,
        input_libreria=oggetto_libreria_firme,
        input_principale=oggetto_principale_somma,
    )
    if codice_tfd1(esegui_blob(vm, programma_coppia_incompatibile)) != (
        "TALE-E-TALELD-INTERFACCIA-OGGETTI-001"
    ):
        print("FAIL: VM accetta TALO nullario/binario incompatibili", file=sys.stderr)
        return 1

    for suffisso, immagine in (
        ("minimo", macho_minimo),
        ("indipendente", macho_tre),
        ("transitivo", macho_transitivo),
        ("diamante", macho_diamante),
    ):
        exe = build / f"talec-interfaccia-pubblica-vm-42-{suffisso}"
        exe.write_bytes(immagine)
        exe.chmod(0o755)
        subprocess.run(
            ["codesign", "-s", "-", "--force", str(exe)],
            check=True,
            capture_output=True,
        )
        if subprocess.run([str(exe)], check=False).returncode != 42:
            print(f"FAIL: Mach-O {suffisso} non termina 42", file=sys.stderr)
            return 1
    print(f"OK  VM sorgente libreria -> TALI ({len(tali)} byte)")
    print(
        "OK  VM compilazioni separate -> TALO "
        f"{len(oggetto_libreria)}/{len(oggetto_principale)} byte"
    )
    print("OK  VM uno/due importi -> TALO 261/320 byte; TALI minima accettata")
    print("OK  VM firma nullaria -> TALI 108 -> TALO 258/259 senza argomento X0")
    print("OK  VM firma binaria -> TALI 126 -> TALO 297/264 con argomenti X0/X1")
    print("OK  VM due TALO minimi -> TALP v2 topologico N=2 -> emettitore generale -> Mach-O")
    print("OK  VM tre unità -> 2 TALI + 3 TALO -> TALP v2 topologico N=3 -> emettitore generale -> Mach-O")
    print("OK  VM dipendenza transitiva -> TALO intermedio rilocabile -> Mach-O")
    print(
        "OK  VM diamante -> TALP v2 topologico N=4 -> emettitore generale -> "
        "Mach-O; cicli rifiutati"
    )
    print("OK  VM importi [incrementa,raddoppia]/[raddoppia,incrementa] -> stesso Mach-O")
    print(f"OK  VM collegatore parametrico -> Mach-O ({len(macho_uno)} byte) -> 42")
    print("OK  VM rifiuta ruoli, TALI, arità e TALO ostili con TFD1")
    print("prova-talec-interfaccia-pubblica-vm OK (PNT-0428…PNT-0442 Bozze)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

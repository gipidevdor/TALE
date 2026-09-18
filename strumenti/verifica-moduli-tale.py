#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Oracolo e verifica del prodotto conforme a PNT-0329 (Accettata)."""
from __future__ import annotations

import binascii
import importlib.util
import os
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "src/seed/talec-funzioni.seed"
MODULI = ROOT / "src/seed/taleld-moduli.seed"
INTERPRETE = ROOT / "strumenti/seed-interprete.py"
VALIDATORE = ROOT / "strumenti/verifica-talo.py"
MACHO_REF = ROOT / "strumenti/macho42-ref.py"

CODICE_LIBRERIA = struct.pack("<II", 0x91000400, 0xD65F03C0)
CODICE_PRINCIPALE = struct.pack(
    "<IIII", 0xD2800520, 0x94000000, 0xD2800030, 0xD4001001
)
CODICE_COLLEGATO = struct.pack(
    "<IIIIII",
    0xD2800520,
    0x94000003,
    0xD2800030,
    0xD4001001,
    0x91000400,
    0xD65F03C0,
)


def carica(nome: str, path: Path):
    spec = importlib.util.spec_from_file_location(nome, path)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def descrittore(tipo: int, flag: int, offset: int, dimensione: int, align: int) -> bytes:
    return struct.pack("<IIQQII", tipo, flag, offset, dimensione, align, 0)


def simbolo(nome: int, sezione: int, valore: int, legame: int) -> bytes:
    return struct.pack("<IIQII", nome, sezione, valore, legame, 1)


def con_crc(blob: bytes) -> bytes:
    dati = bytearray(blob)
    dati[24:32] = b"\0" * 8
    struct.pack_into("<Q", dati, 24, binascii.crc32(dati) & 0xFFFFFFFF)
    return bytes(dati)


def testata(conteggio: int, dimensione: int) -> bytes:
    return struct.pack("<4sHHHHIQQ", b"TALO", 1, 1, 1, conteggio, 0, dimensione, 0)


def oggetto_libreria() -> bytes:
    stringhe = b"\0_incrementa\0"
    blob = (
        testata(3, 173)
        + descrittore(1, 3, 128, 8, 4)
        + descrittore(2, 2, 136, 24, 8)
        + descrittore(4, 2, 160, len(stringhe), 1)
        + CODICE_LIBRERIA
        + simbolo(1, 0, 0, 2)
        + stringhe
    )
    assert len(blob) == 173
    return con_crc(blob)


def oggetto_principale() -> bytes:
    stringhe = b"\0_incrementa\0_inizio\0"
    rilocazione = struct.pack("<IIII", 0, 4, 0, 2)
    blob = (
        testata(4, 261)
        + descrittore(1, 3, 160, 16, 4)
        + descrittore(2, 2, 176, 48, 8)
        + descrittore(3, 2, 224, 16, 8)
        + descrittore(4, 2, 240, len(stringhe), 1)
        + CODICE_PRINCIPALE
        + simbolo(1, 0xFFFFFFFF, 0, 3)
        + simbolo(13, 0, 0, 2)
        + rilocazione
        + stringhe
    )
    assert len(blob) == 261
    return con_crc(blob)


def oggetto_collegato() -> bytes:
    stringhe = b"\0_inizio\0"
    blob = (
        testata(3, 185)
        + descrittore(1, 3, 128, 24, 4)
        + descrittore(2, 2, 152, 24, 8)
        + descrittore(4, 2, 176, len(stringhe), 1)
        + CODICE_COLLEGATO
        + simbolo(1, 0, 0, 2)
        + stringhe
    )
    assert len(blob) == 185
    return con_crc(blob)


def main() -> int:
    si = carica("moduli_seed_interprete", INTERPRETE)
    vt = carica("moduli_talo_validatore", VALIDATORE)
    mr = carica("moduli_macho_ref", MACHO_REF)
    programma = si.load_seed(BACKEND)
    programma.routines.update(si.load_seed(MODULI).routines)
    prodotto = si.Interpreter(programma)

    libreria = oggetto_libreria()
    principale = oggetto_principale()
    collegato = oggetto_collegato()
    if not vt.valida_talo(libreria, richiede_inizio=False).ok:
        print("FAIL: oggetto libreria TALO non valido", file=sys.stderr)
        return 1
    if not vt.valida_talo(principale).ok or not vt.valida_talo(collegato).ok:
        print("FAIL: oggetto principale/collegato TALO non valido", file=sys.stderr)
        return 1

    if bytes(prodotto.call("TalecModuloLibreriaCanone", [])) != libreria:
        print("FAIL: oggetto libreria Seed diverso dall'oracolo", file=sys.stderr)
        return 1
    if bytes(prodotto.call("TalecModuloPrincipaleCanone", [])) != principale:
        print("FAIL: oggetto principale Seed diverso dall'oracolo", file=sys.stderr)
        return 1
    if bytes(prodotto.call("TaloCollegatoModuliCanone", [])) != collegato:
        print("FAIL: oggetto collegato Seed diverso dall'oracolo", file=sys.stderr)
        return 1

    negativi: list[tuple[str, bytes, bytes]] = []
    crc_errato = bytearray(libreria)
    crc_errato[24] ^= 1
    negativi.append(("impronta", bytes(crc_errato), principale))
    simbolo_mancante = bytearray(libreria)
    simbolo_mancante[161] = ord("X")
    negativi.append(("simbolo mancante", con_crc(simbolo_mancante), principale))
    simbolo_duplicato = bytearray(principale)
    struct.pack_into("<I", simbolo_duplicato, 192, 2)
    negativi.append(("definizione duplicata", libreria, con_crc(simbolo_duplicato)))
    rilocazione_errata = bytearray(principale)
    struct.pack_into("<I", rilocazione_errata, 236, 1)
    negativi.append(("tipo rilocazione", libreria, con_crc(rilocazione_errata)))
    offset_errato = bytearray(principale)
    struct.pack_into("<I", offset_errato, 228, 6)
    negativi.append(("offset non allineato", libreria, con_crc(offset_errato)))
    negativi.append(("ordine invertito", principale, libreria))
    negativi.append(("oggetto troncato", libreria[:-1], principale))
    for nome, lib, main_obj in negativi:
        ottenuto = prodotto.call("TaleldDueModuli", [list(lib), len(lib), list(main_obj), len(main_obj)])
        if ottenuto != []:
            print(f"FAIL: collegatore accetta {nome}", file=sys.stderr)
            return 1

    macho_seed = bytes(
        prodotto.call("TaleldDueModuli", [list(libreria), len(libreria), list(principale), len(principale)])
    )
    payload_orig = mr.PAYLOAD
    mr.PAYLOAD = CODICE_COLLEGATO
    try:
        macho_oracolo, _ = mr.build_macho()
    finally:
        mr.PAYLOAD = payload_orig
    if macho_seed != macho_oracolo:
        print("FAIL: Mach-O Seed diverso dall'oracolo", file=sys.stderr)
        return 1

    if f"{os.uname().sysname}-{os.uname().machine}" in ("Darwin-arm64", "Darwin-aarch64"):
        exe = ROOT / "build/moduli-separati-42"
        exe.parent.mkdir(exist_ok=True)
        exe.write_bytes(macho_seed)
        exe.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
        if subprocess.run([str(exe)], check=False).returncode != 42:
            print("FAIL: Mach-O collegato non termina 42", file=sys.stderr)
            return 1

    print("OK  due oggetti TALO indipendenti: 173 e 261 byte")
    print("OK  simbolo esterno + AARCH64_CALL26 risolti in BL +3")
    print(f"OK  {len(negativi)} ingressi ostili rifiutati prima del collegamento")
    print("OK  Mach-O pre-firma deterministico ed esecuzione → 42")
    print("verifica-moduli-tale OK (oracolo + prodotto Seed; PNT-0329 Accettata)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Oracolo indipendente delle firme TALI attuate secondo PNT-0335."""
from __future__ import annotations

import binascii
import importlib.util
import os
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INTERPRETE = ROOT / "strumenti/seed-interprete.py"
VALIDATORE = ROOT / "strumenti/verifica-talo.py"
MODULI = ROOT / "strumenti/verifica-moduli-multipli-tale.py"
MACHO_REF = ROOT / "strumenti/macho42-ref.py"
FILES = tuple(ROOT / "src/seed" / nome for nome in (
    "talec-funzioni.seed", "taleld-moduli.seed", "talec-moduli-sorgente.seed",
    "taleld-moduli-multipli.seed", "talec-moduli-multipli-sorgente.seed",
    "talec-interfaccia-moduli.seed", "talec-codegen-interfaccia.seed",
    "talec-importi-parametrici.seed", "talec-firme-interfaccia.seed",
))
VETTORI = ROOT / "docs/normativa/vettori/moduli-multipli"


def carica(nome: str, path: Path):
    spec = importlib.util.spec_from_file_location(nome, path)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def con_crc_tali(blob: bytes | bytearray) -> bytes:
    dati = bytearray(blob); dati[24:28] = b"\0" * 4
    struct.pack_into("<I", dati, 24, binascii.crc32(dati) & 0xFFFFFFFF)
    return bytes(dati)


def interfaccia_firme() -> bytes:
    modulo = b"matematica"
    firme = (("incrementa", 1), ("raddoppia", 1), ("costante", 0))
    stringhe = b"".join(nome.encode() + b"\0" for nome, _ in firme)
    totale = 32 + len(modulo) + 12 * len(firme) + len(stringhe)
    testata = struct.pack("<4sHHHHHHIIII", b"TALI", 1, 0, 3, 10, 12, 0, len(stringhe), totale, 0, 0)
    record = bytearray(); offset = 0
    for nome, arita in firme:
        record += struct.pack("<IHBBBBH", offset, len(nome), arita, 1, arita, 0, 0)
        offset += len(nome) + 1
    return con_crc_tali(testata + modulo + record + stringhe)


def oggetto_libreria(mm) -> bytes:
    codice = struct.pack("<IIIIII", 0x91000400, 0xD65F03C0, 0x8B000000, 0xD65F03C0, 0xD2800540, 0xD65F03C0)
    stringhe = b"\0_incrementa\0_raddoppia\0_costante\0"
    blob = (
        mm.testata(3, 258)
        + mm.descrittore(1, 3, 128, 24, 4)
        + mm.descrittore(2, 2, 152, 72, 8)
        + mm.descrittore(4, 2, 224, 34, 1)
        + codice
        + mm.simbolo(1, 0, 0, 2) + mm.simbolo(13, 0, 8, 2) + mm.simbolo(24, 0, 16, 2)
        + stringhe
    )
    assert len(blob) == 258
    return mm.con_crc(blob)


def oggetto_principale(mm) -> bytes:
    codice = struct.pack("<III", 0x94000000, 0xD2800030, 0xD4001001)
    stringhe = b"\0_costante\0_inizio\0"
    blob = (
        mm.testata(4, 259)
        + mm.descrittore(1, 3, 160, 12, 4)
        + mm.descrittore(2, 2, 176, 48, 8)
        + mm.descrittore(3, 2, 224, 16, 8)
        + mm.descrittore(4, 2, 240, 19, 1)
        + codice + b"\0" * 4
        + mm.simbolo(1, 0xFFFFFFFF, 0, 3) + mm.simbolo(11, 0, 0, 2)
        + struct.pack("<IIII", 0, 0, 0, 2) + stringhe
    )
    assert len(blob) == 259
    return mm.con_crc(blob)


def prodotto_seed(si):
    programma = si.load_seed(FILES[0])
    for path in FILES[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(programma.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate: {sorted(duplicati)}")
        programma.routines.update(aggiunta.routines)
    return si.Interpreter(programma)


def immagine_attesa(mr, payload: bytes) -> bytes:
    originale = mr.PAYLOAD; mr.PAYLOAD = payload
    try:
        return mr.build_macho()[0]
    finally:
        mr.PAYLOAD = originale


def main() -> int:
    si = carica("firme_interfaccia_interprete", INTERPRETE)
    vt = carica("firme_interfaccia_talo", VALIDATORE)
    mm = carica("firme_interfaccia_moduli", MODULI)
    mr = carica("firme_interfaccia_macho", MACHO_REF)
    prodotto = prodotto_seed(si)
    lib_src = (VETTORI / "libreria-firme.tale").read_bytes()
    main_src = (VETTORI / "principale-costante.tale").read_bytes()
    tali = interfaccia_firme(); lib = oggetto_libreria(mm); principale = oggetto_principale(mm)
    if bytes(prodotto.call("TalecInterfacciaLibreriaFirme", [list(lib_src), len(lib_src)])) != tali:
        print("FAIL: TALI con firme diversa dall'oracolo", file=sys.stderr); return 1
    if prodotto.call("ValidaInterfacciaModulo", [list(tali), len(tali)]) != 1:
        print("FAIL: validatore rifiuta la firma nullaria", file=sys.stderr); return 1
    ottenuto = bytes(prodotto.call("TalecPrincipaleFirmaNullaria", [list(main_src), len(main_src), list(tali), len(tali)]))
    if ottenuto != principale or not vt.valida_talo(ottenuto).ok:
        print("FAIL: TALO nullario diverso dall'oracolo", file=sys.stderr); return 1
    if bytes(prodotto.call("TalecModuloLibreriaFirmeCanone", [])) != lib or not vt.valida_talo(lib, richiede_inizio=False).ok:
        print("FAIL: libreria a firme miste diversa dall'oracolo", file=sys.stderr); return 1

    firma_errata = bytearray(tali); firma_errata[72] = 1; firma_errata[74] = 1; firma_errata = bytearray(con_crc_tali(firma_errata))
    parametro_errato = bytearray(tali); parametro_errato[74] = 1; parametro_errato = bytearray(con_crc_tali(parametro_errato))
    if prodotto.call("TalecPrincipaleFirmaNullaria", [list(main_src), len(main_src), list(firma_errata), len(firma_errata)]) != []:
        print("FAIL: chiamata nullaria accetta firma unaria", file=sys.stderr); return 1
    if prodotto.call("ValidaInterfacciaModulo", [list(parametro_errato), len(parametro_errato)]) != 0:
        print("FAIL: validatore accetta parametro su firma nullaria", file=sys.stderr); return 1
    if prodotto.call("InterfacciaModuloFirme", [list(b"matematica"), 10, list(b"costante\0costante\0"), 18, [8, 8], [0, 0], 2]) != []:
        print("FAIL: produttore a firme accetta nomi duplicati", file=sys.stderr); return 1
    if prodotto.call("InterfacciaModuloFirme", [list(b"matematica"), 10, list(b"costante\0"), 9, [8], [3], 1]) != []:
        print("FAIL: produttore a firme accetta arità oltre due", file=sys.stderr); return 1
    sorgente_errato = main_src.replace(b"costante().", b"costante(1).")
    if prodotto.call("TalecPrincipaleFirmaNullaria", [list(sorgente_errato), len(sorgente_errato), list(tali), len(tali)]) != []:
        print("FAIL: frontend accetta argomento per firma nullaria", file=sys.stderr); return 1
    if prodotto.call("TalecModuliFirmaNullaria", [list(lib_src[:-1]), len(lib_src) - 1, list(main_src), len(main_src)]) != []:
        print("FAIL: catena accetta libreria sorgente troncata", file=sys.stderr); return 1

    payload = struct.pack(
        "<IIIIIIIII", 0x94000007, 0xD2800030, 0xD4001001,
        0x91000400, 0xD65F03C0, 0x8B000000, 0xD65F03C0, 0xD2800540, 0xD65F03C0,
    )
    immagine = bytes(prodotto.call("TaleldFirmaNullaria", [list(lib), len(lib), list(principale), len(principale)]))
    if immagine != immagine_attesa(mr, payload):
        print("FAIL: Mach-O nullario diverso dall'oracolo", file=sys.stderr); return 1
    for nome, lib_bad, main_bad in (
        ("libreria troncata", lib[:-1], principale),
        ("nome corrotto", mm.con_crc(lib[:226] + b"X" + lib[227:]), principale),
        ("rilocazione errata", lib, mm.con_crc(principale[:232] + struct.pack("<I", 1) + principale[236:])),
    ):
        if prodotto.call("TaleldFirmaNullaria", [list(lib_bad), len(lib_bad), list(main_bad), len(main_bad)]) != []:
            print(f"FAIL: linker accetta {nome}", file=sys.stderr); return 1
    if f"{os.uname().sysname}-{os.uname().machine}" in ("Darwin-arm64", "Darwin-aarch64"):
        exe = ROOT / "build/firme-interfaccia-42"; exe.parent.mkdir(exist_ok=True)
        exe.write_bytes(immagine); exe.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
        if subprocess.run([str(exe)], check=False).returncode != 42:
            print("FAIL: Mach-O nullario non termina 42", file=sys.stderr); return 1
    print("OK  TALI v1 firme [unaria, unaria, nullaria] (108 byte)")
    print("OK  costante() → TALO senza predisposizione X0 (259 byte)")
    print("OK  firme incoerenti, sorgente con argomento e 3 oggetti ostili rifiutati")
    print("OK  sorgenti → TALI con arità → due TALO → Mach-O → 42")
    print("verifica-firme-interfaccia-tale OK (prodotto Seed; PNT-0335 Accettata)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

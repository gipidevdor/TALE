#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Oracolo indipendente dei tre moduli attuati secondo PNT-0337."""
from __future__ import annotations

import binascii
import importlib.util
import os
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = tuple(ROOT / "src/seed" / nome for nome in (
    "talec-funzioni.seed", "taleld-moduli.seed", "talec-moduli-sorgente.seed",
    "taleld-moduli-multipli.seed", "talec-moduli-multipli-sorgente.seed",
    "talec-interfaccia-moduli.seed", "talec-codegen-interfaccia.seed",
    "talec-importi-parametrici.seed", "talec-firme-interfaccia.seed",
    "talec-firme-binarie.seed", "talec-tre-moduli.seed",
))
VETTORI = ROOT / "docs/normativa/vettori/moduli-multipli"


def carica(nome: str, path: Path):
    spec = importlib.util.spec_from_file_location(nome, path)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec); sys.modules[nome] = modulo; spec.loader.exec_module(modulo)
    return modulo


def con_crc(blob: bytes | bytearray) -> bytes:
    dati = bytearray(blob); dati[24:28] = b"\0" * 4
    struct.pack_into("<I", dati, 24, binascii.crc32(dati) & 0xFFFFFFFF)
    return bytes(dati)


def tali(modulo: bytes, nome: bytes, arita: int) -> bytes:
    stringhe = nome + b"\0"; totale = 32 + len(modulo) + 12 + len(stringhe)
    testata = struct.pack("<4sHHHHHHIIII", b"TALI", 1, 0, 1, len(modulo), 12, 0, len(stringhe), totale, 0, 0)
    record = struct.pack("<IHBBBBH", 0, len(nome), arita, 1, 1, 0, 0)
    return con_crc(testata + modulo + record + stringhe)


def oggetti(mm):
    algebra = (
        mm.testata(3, 173) + mm.descrittore(1, 3, 128, 8, 4)
        + mm.descrittore(2, 2, 136, 24, 8) + mm.descrittore(4, 2, 160, 13, 1)
        + struct.pack("<II", 0x91000400, 0xD65F03C0) + mm.simbolo(1, 0, 0, 2)
        + b"\0_incrementa\0"
    )
    matematica = (
        mm.testata(3, 168) + mm.descrittore(1, 3, 128, 8, 4)
        + mm.descrittore(2, 2, 136, 24, 8) + mm.descrittore(4, 2, 160, 8, 1)
        + struct.pack("<II", 0x8B010000, 0xD65F03C0) + mm.simbolo(1, 0, 0, 2)
        + b"\0_somma\0"
    )
    principale = (
        mm.testata(4, 316) + mm.descrittore(1, 3, 160, 24, 4)
        + mm.descrittore(2, 2, 184, 72, 8) + mm.descrittore(3, 2, 256, 32, 8)
        + mm.descrittore(4, 2, 288, 28, 1)
        + struct.pack("<IIIIII", 0xD2800260, 0x94000000, 0xD28002C1, 0x94000000, 0xD2800030, 0xD4001001)
        + mm.simbolo(1, 0xFFFFFFFF, 0, 3) + mm.simbolo(13, 0xFFFFFFFF, 0, 3) + mm.simbolo(20, 0, 0, 2)
        + struct.pack("<IIIIIIII", 0, 4, 0, 2, 0, 12, 1, 2)
        + b"\0_incrementa\0_somma\0_inizio\0"
    )
    assert (len(algebra), len(matematica), len(principale)) == (173, 168, 316)
    return mm.con_crc(algebra), mm.con_crc(matematica), mm.con_crc(principale)


def prodotto(si):
    programma = si.load_seed(FILES[0])
    for path in FILES[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(programma.routines) & set(aggiunta.routines)
        if duplicati: raise RuntimeError(f"procedure duplicate: {sorted(duplicati)}")
        programma.routines.update(aggiunta.routines)
    return si.Interpreter(programma)


def immagine_attesa(mr, payload: bytes) -> bytes:
    originale = mr.PAYLOAD; mr.PAYLOAD = payload
    try: return mr.build_macho()[0]
    finally: mr.PAYLOAD = originale


def main() -> int:
    si = carica("tre_moduli_interprete", ROOT / "strumenti/seed-interprete.py")
    vt = carica("tre_moduli_talo", ROOT / "strumenti/verifica-talo.py")
    mm = carica("tre_moduli_oggetti", ROOT / "strumenti/verifica-moduli-multipli-tale.py")
    mr = carica("tre_moduli_macho", ROOT / "strumenti/macho42-ref.py")
    p = prodotto(si)
    sorgenti = tuple((VETTORI / nome).read_bytes() for nome in (
        "libreria-algebra.tale", "libreria-matematica-somma.tale", "principale-tre-moduli.tale"))
    ta = tali(b"algebra", b"incrementa", 1); tm = tali(b"matematica", b"somma", 2)
    algebra, matematica, principale = oggetti(mm)
    if bytes(p.call("TalecInterfacciaAlgebraTre", [list(sorgenti[0]), len(sorgenti[0])])) != ta:
        print("FAIL: TALI algebra diversa dall'oracolo", file=sys.stderr); return 1
    if bytes(p.call("TalecInterfacciaMatematicaTre", [list(sorgenti[1]), len(sorgenti[1])])) != tm:
        print("FAIL: TALI matematica diversa dall'oracolo", file=sys.stderr); return 1
    ottenuto = bytes(p.call("TalecPrincipaleTre", [list(sorgenti[2]), len(sorgenti[2]), list(ta), len(ta), list(tm), len(tm)]))
    if ottenuto != principale or not vt.valida_talo(ottenuto).ok:
        print("FAIL: principale a due interfacce diverso dall'oracolo", file=sys.stderr); return 1
    if bytes(p.call("TalecModuloAlgebraTreCanone", [])) != algebra or bytes(p.call("TalecModuloMatematicaTreCanone", [])) != matematica:
        print("FAIL: oggetti libreria diversi dall'oracolo", file=sys.stderr); return 1
    if not vt.valida_talo(algebra, richiede_inizio=False).ok or not vt.valida_talo(matematica, richiede_inizio=False).ok:
        print("FAIL: oggetto libreria non valido", file=sys.stderr); return 1

    firma_errata = bytearray(tm); firma_errata[48] = 1; firma_errata = con_crc(firma_errata)
    for nome, ia, im in (("interfacce scambiate", tm, ta), ("firma somma unaria", ta, firma_errata)):
        if p.call("TalecPrincipaleTre", [list(sorgenti[2]), len(sorgenti[2]), list(ia), len(ia), list(im), len(im)]) != []:
            print(f"FAIL: principale accetta {nome}", file=sys.stderr); return 1
    if p.call("TalecTreModuli", [list(sorgenti[0][:-1]), len(sorgenti[0])-1, list(sorgenti[1]), len(sorgenti[1]), list(sorgenti[2]), len(sorgenti[2])]) != []:
        print("FAIL: catena accetta sorgente troncato", file=sys.stderr); return 1

    payload = struct.pack("<IIIIIIIIII", 0xD2800260, 0x94000005, 0xD28002C1, 0x94000005, 0xD2800030, 0xD4001001, 0x91000400, 0xD65F03C0, 0x8B010000, 0xD65F03C0)
    immagine = bytes(p.call("TaleldTreModuli", [list(algebra), len(algebra), list(matematica), len(matematica), list(principale), len(principale)]))
    if immagine != immagine_attesa(mr, payload):
        print("FAIL: Mach-O a tre moduli diverso dall'oracolo", file=sys.stderr); return 1
    algebra_bad = mm.con_crc(algebra[:162] + b"X" + algebra[163:])
    if p.call("TaleldTreModuli", [list(algebra_bad), len(algebra_bad), list(matematica), len(matematica), list(principale), len(principale)]) != []:
        print("FAIL: linker accetta libreria corrotta", file=sys.stderr); return 1
    if f"{os.uname().sysname}-{os.uname().machine}" in ("Darwin-arm64", "Darwin-aarch64"):
        exe = ROOT / "build/tre-moduli-42"; exe.parent.mkdir(exist_ok=True); exe.write_bytes(immagine); exe.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
        if subprocess.run([str(exe)], check=False).returncode != 42:
            print("FAIL: Mach-O a tre moduli non termina 42", file=sys.stderr); return 1
    print("OK  due librerie sorgente → TALI autonome (62/60 byte)")
    print("OK  principale compone incrementa(19) e somma(..., 22)")
    print("OK  tre TALO validi, due CALL26 risolte in BL +5")
    print("OK  interfacce/firme/sorgenti/oggetti incoerenti rifiutati")
    print("verifica-tre-moduli-tale OK (prodotto Seed; PNT-0337 Accettata)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

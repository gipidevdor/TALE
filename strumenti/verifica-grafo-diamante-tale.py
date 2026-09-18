#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Oracolo indipendente del grafo a diamante attuato secondo PNT-0339."""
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
    "talec-dipendenza-transitiva.seed", "talec-grafo-diamante.seed",
))
VETTORI = ROOT / "docs/normativa/vettori/moduli-multipli"


def carica(nome: str, path: Path):
    spec = importlib.util.spec_from_file_location(nome, path)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def con_crc(blob: bytes | bytearray) -> bytes:
    dati = bytearray(blob)
    dati[24:28] = b"\0" * 4
    struct.pack_into("<I", dati, 24, binascii.crc32(dati) & 0xFFFFFFFF)
    return bytes(dati)


def tali(modulo: bytes, nome: bytes) -> bytes:
    stringhe = nome + b"\0"
    totale = 32 + len(modulo) + 12 + len(stringhe)
    testata = struct.pack("<4sHHHHHHIIII", b"TALI", 1, 0, 1, len(modulo), 12, 0, len(stringhe), totale, 0, 0)
    record = struct.pack("<IHBBBBH", 0, len(nome), 1, 1, 1, 0, 0)
    return con_crc(testata + modulo + record + stringhe)


def oggetti(mm):
    algebra = (
        mm.testata(3, 173) + mm.descrittore(1, 3, 128, 8, 4)
        + mm.descrittore(2, 2, 136, 24, 8) + mm.descrittore(4, 2, 160, 13, 1)
        + struct.pack("<II", 0x91000400, 0xD65F03C0)
        + mm.simbolo(1, 0, 0, 2) + b"\0_incrementa\0"
    )
    matematica = (
        mm.testata(4, 303) + mm.descrittore(1, 3, 160, 40, 4)
        + mm.descrittore(2, 2, 200, 48, 8) + mm.descrittore(3, 2, 248, 32, 8)
        + mm.descrittore(4, 2, 280, 23, 1)
        + struct.pack("<IIIIIIIIII", 0xA9BE7BFD, 0xA90153F3, 0x910003FD, 0xAA0003F3, 0xAA0103F4, 0x94000000, 0x94000000, 0xA94153F3, 0xA8C27BFD, 0xD65F03C0)
        + mm.simbolo(1, 0xFFFFFFFF, 0, 3) + mm.simbolo(13, 0, 0, 2)
        + struct.pack("<IIIIIIII", 0, 20, 0, 2, 0, 24, 0, 2)
        + b"\0_incrementa\0_duevolte\0"
    )
    calcolo = (
        mm.testata(4, 327) + mm.descrittore(1, 3, 160, 44, 4)
        + mm.descrittore(2, 2, 208, 48, 8) + mm.descrittore(3, 2, 256, 48, 8)
        + mm.descrittore(4, 2, 304, 23, 1)
        + struct.pack("<IIIIIIIIIII", 0xA9BE7BFD, 0xA90153F3, 0x910003FD, 0xAA0003F3, 0xAA0103F4, 0x94000000, 0x94000000, 0x94000000, 0xA94153F3, 0xA8C27BFD, 0xD65F03C0)
        + b"\0\0\0\0"
        + mm.simbolo(1, 0xFFFFFFFF, 0, 3) + mm.simbolo(13, 0, 0, 2)
        + struct.pack("<IIIIIIIIIIII", 0, 20, 0, 2, 0, 24, 0, 2, 0, 28, 0, 2)
        + b"\0_incrementa\0_trevolte\0"
    )
    principale = (
        mm.testata(4, 317) + mm.descrittore(1, 3, 160, 20, 4)
        + mm.descrittore(2, 2, 184, 72, 8) + mm.descrittore(3, 2, 256, 32, 8)
        + mm.descrittore(4, 2, 288, 29, 1)
        + struct.pack("<IIIII", 0xD28004A0, 0x94000000, 0x94000000, 0xD2800030, 0xD4001001)
        + b"\0\0\0\0"
        + mm.simbolo(1, 0xFFFFFFFF, 0, 3) + mm.simbolo(11, 0xFFFFFFFF, 0, 3)
        + mm.simbolo(21, 0, 0, 2) + struct.pack("<IIIIIIII", 0, 4, 0, 2, 0, 8, 1, 2)
        + b"\0_duevolte\0_trevolte\0_inizio\0"
    )
    assert tuple(map(len, (algebra, matematica, calcolo, principale))) == (173, 303, 327, 317)
    return tuple(mm.con_crc(x) for x in (algebra, matematica, calcolo, principale))


def prodotto(si):
    programma = si.load_seed(FILES[0])
    for path in FILES[1:]:
        aggiunta = si.load_seed(path)
        assert not (set(programma.routines) & set(aggiunta.routines))
        programma.routines.update(aggiunta.routines)
    return si.Interpreter(programma)


def immagine_attesa(mr, payload: bytes) -> bytes:
    originale = mr.PAYLOAD
    mr.PAYLOAD = payload
    try:
        return mr.build_macho()[0]
    finally:
        mr.PAYLOAD = originale


def main() -> int:
    si = carica("diamante_interprete", ROOT / "strumenti/seed-interprete.py")
    vt = carica("diamante_talo", ROOT / "strumenti/verifica-talo.py")
    mm = carica("diamante_oggetti", ROOT / "strumenti/verifica-moduli-multipli-tale.py")
    mr = carica("diamante_macho", ROOT / "strumenti/macho42-ref.py")
    interprete = prodotto(si)
    algebra_src = (VETTORI / "libreria-algebra.tale").read_bytes()
    matematica_src = (VETTORI / "libreria-matematica-transitiva.tale").read_bytes()
    calcolo_src = (VETTORI / "libreria-calcolo-diamante.tale").read_bytes()
    principale_src = (VETTORI / "principale-diamante.tale").read_bytes()
    ta = tali(b"algebra", b"incrementa")
    tm = tali(b"matematica", b"duevolte")
    tc = tali(b"calcolo", b"trevolte")
    algebra, matematica, calcolo, principale = oggetti(mm)

    got_tc = bytes(interprete.call("TalecInterfacciaCalcoloDiamante", [list(calcolo_src), len(calcolo_src)]))
    got_calc = bytes(interprete.call("TalecCalcoloDiamante", [list(calcolo_src), len(calcolo_src), list(ta), len(ta)]))
    got_main = bytes(interprete.call("TalecPrincipaleDiamante", [list(principale_src), len(principale_src), list(tm), len(tm), list(tc), len(tc)]))
    if (got_tc, got_calc, got_main) != (tc, calcolo, principale):
        print("FAIL: prodotti del diamante diversi dagli oracoli", file=sys.stderr)
        return 1
    if not all(vt.valida_talo(x, richiede_inizio=(x is principale)).ok for x in (algebra, matematica, calcolo, principale)):
        print("FAIL: oggetto del diamante non valido", file=sys.stderr)
        return 1

    if interprete.call("TalecCalcoloDiamante", [list(calcolo_src), len(calcolo_src), list(tm), len(tm)]) != []:
        print("FAIL: calcolo accetta TALI matematica", file=sys.stderr)
        return 1
    if interprete.call("TalecPrincipaleDiamante", [list(principale_src), len(principale_src), list(tc), len(tc), list(tm), len(tm)]) != []:
        print("FAIL: principale accetta interfacce scambiate", file=sys.stderr)
        return 1

    parole = (
        0xD28004A0, 0x94000004, 0x9400000D, 0xD2800030, 0xD4001001,
        0xA9BE7BFD, 0xA90153F3, 0x910003FD, 0xAA0003F3, 0xAA0103F4,
        0x94000010, 0x9400000F, 0xA94153F3, 0xA8C27BFD, 0xD65F03C0,
        0xA9BE7BFD, 0xA90153F3, 0x910003FD, 0xAA0003F3, 0xAA0103F4,
        0x94000006, 0x94000005, 0x94000004, 0xA94153F3, 0xA8C27BFD,
        0xD65F03C0, 0x91000400, 0xD65F03C0,
    )
    payload = struct.pack("<" + "I" * len(parole), *parole)
    args = [list(algebra), 173, list(matematica), 303, list(calcolo), 327, list(principale), 317]
    immagine = bytes(interprete.call("TaleldGrafoDiamante", args))
    if immagine != immagine_attesa(mr, payload):
        print("FAIL: Mach-O del diamante diverso dall'oracolo", file=sys.stderr)
        return 1
    calcolo_bad = mm.con_crc(calcolo[:272] + struct.pack("<I", 1) + calcolo[276:])
    args_bad = [list(algebra), 173, list(matematica), 303, list(calcolo_bad), 327, list(principale), 317]
    if interprete.call("TaleldGrafoDiamante", args_bad) != []:
        print("FAIL: linker accetta rilocazione condivisa alterata", file=sys.stderr)
        return 1
    if interprete.call("TalecGrafoDiamante", [list(algebra_src), 98, list(matematica_src), 140, list(calcolo_src[:-1]), 148, list(principale_src), 147]) != []:
        print("FAIL: catena accetta un ramo sorgente troncato", file=sys.stderr)
        return 1
    if f"{os.uname().sysname}-{os.uname().machine}" in ("Darwin-arm64", "Darwin-aarch64"):
        exe = ROOT / "build/grafo-diamante-42"
        exe.parent.mkdir(exist_ok=True)
        exe.write_bytes(immagine)
        exe.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
        if subprocess.run([str(exe)], check=False).returncode != 42:
            print("FAIL: Mach-O del diamante non termina 42", file=sys.stderr)
            return 1
    print("OK  matematica e calcolo consumano la stessa TALI algebra")
    print("OK  quattro TALO validi conservano sette CALL26 fino al linker")
    print("OK  linker risolve il diamante applicazione → {matematica,calcolo} → algebra")
    print("OK  interfacce scambiate, ramo troncato e rilocazione alterata rifiutati")
    print("verifica-grafo-diamante-tale OK (prodotto Seed; PNT-0339 Accettata)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

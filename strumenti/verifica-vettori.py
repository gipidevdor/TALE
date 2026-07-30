#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""verifica-vettori.py — coerenza golden (NON è taleas/taleld)."""
from __future__ import annotations

import binascii
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V = ROOT / "docs" / "normativa" / "vettori"
PAYLOAD = bytes.fromhex("400580D2300080D2011000D4")

ERR = 0


def ok(msg: str) -> None:
    print(f"OK  {msg}")


def fail(msg: str) -> None:
    global ERR
    print(f"FAIL {msg}", file=sys.stderr)
    ERR = 1


def main() -> int:
    print("== TALE: verifica vettori ==")

    codice = V / "exit42.codice.bin"
    if not codice.is_file():
        fail(f"manca {codice}")
    else:
        data = codice.read_bytes()
        if data == PAYLOAD:
            ok("exit42.codice.bin == payload PNT-0003")
        else:
            fail(f"exit42.codice.bin diverge: {data.hex()}")

    talo_path = V / "exit42.talo.bin"
    if not talo_path.is_file():
        fail(f"manca {talo_path}")
        return ERR

    blob = bytearray(talo_path.read_bytes())
    if len(blob) < 32:
        fail("TALO troppo corto")
        return ERR
    if blob[0:4] != b"TALO":
        fail("magia TALO assente")
    ver, arch, endian, nsect = struct.unpack_from("<HHHH", blob, 4)
    reserved0 = struct.unpack_from("<I", blob, 12)[0]
    size, imprint = struct.unpack_from("<QQ", blob, 16)
    if ver != 1 or arch != 1 or endian != 1:
        fail(f"header inatteso ver={ver} arch={arch} endian={endian}")
    else:
        ok(f"header TALO v1 AArch64 LE sezioni={nsect}")
    if reserved0 != 0:
        fail("riservato header ≠ 0")
    if size != len(blob):
        fail(f"dimensione_file {size} ≠ len {len(blob)}")
    else:
        ok(f"dimensione_file={size}")

    # CRC con impronta azzerata
    saved = bytes(blob[24:32])
    blob[24:32] = b"\x00" * 8
    crc = binascii.crc32(blob) & 0xFFFFFFFF
    blob[24:32] = saved
    if imprint != crc:
        fail(f"impronta 0x{imprint:08X} ≠ CRC 0x{crc:08X}")
    else:
        ok(f"impronta CRC32=0x{crc:08X}")

    # Sezioni
    descs = []
    off = 32
    for i in range(nsect):
        tipo, flag, soff, sdim, sal, sres = struct.unpack_from("<IIQQII", blob, off)
        off += 32
        descs.append((tipo, flag, soff, sdim, sal, sres))
        if sres != 0:
            fail(f"sezione[{i}] riservato ≠ 0")

    by_tipo = {t: (f, so, sd, sa) for t, f, so, sd, sa, _ in descs}
    if 1 not in by_tipo:
        fail("manca sezione CODICE")
    else:
        f, so, sd, sa = by_tipo[1]
        chunk = bytes(blob[so : so + sd])
        if chunk != PAYLOAD:
            fail(f"CODICE diverge: {chunk.hex()}")
        elif not (f & 1):
            fail("CODICE senza flag ESEGUIBILE")
        else:
            ok(f"CODICE @{so} len={sd}")

    if 2 in by_tipo and 4 in by_tipo:
        _, so, sd, _ = by_tipo[2]
        syms = bytes(blob[so : so + sd])
        if len(syms) < 24:
            fail("SIMBOLI troppo corti")
        else:
            inome, sez, val, legame, ts = struct.unpack_from("<IIQII", syms, 0)
            _, sso, ssd, _ = by_tipo[4]
            strings = bytes(blob[sso : sso + ssd])
            if inome >= len(strings) or strings[inome:].split(b"\x00", 1)[0] != b"_inizio":
                fail("simbolo _inizio assente/errato")
            elif legame != 2 or ts != 1 or sez != 0 or val != 0:
                fail(f"metadati simbolo inattesi: legame={legame} tipo={ts} sez={sez} val={val}")
            else:
                ok("simbolo globale _inizio → CODICE+0")
    else:
        fail("servono SIMBOLI e STRINGHE per _inizio")

    cat = V / "catalogo-a64-minimo.yml"
    if cat.is_file():
        text = cat.read_text(encoding="utf-8")
        if "400580D2300080D2011000D4" in text.replace(" ", ""):
            ok("catalogo cita payload exit42")
        elif "payload_le_hex" in text:
            ok("catalogo presente (payload_le_hex)")
        else:
            fail("catalogo senza riferimento payload")
    else:
        fail("manca catalogo-a64-minimo.yml")

    boot = ROOT / "src" / "bootstrap"
    if boot.is_dir():
        for name in ("exit42.a64.txt", "exit42.codice.hex", "exit42.talo.hex"):
            a, b = V / name, boot / name
            if not b.is_file():
                fail(f"manca copia bootstrap {b}")
            elif a.read_bytes() != b.read_bytes():
                fail(f"bootstrap/{name} diverge dal canone vettori/")
            else:
                ok(f"bootstrap/{name} == vettori/")
    else:
        ok("src/bootstrap assente (opzionale)")

    print()
    if ERR:
        print("verifica-vettori FALLITA.", file=sys.stderr)
        return 1
    print("verifica-vettori OK.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

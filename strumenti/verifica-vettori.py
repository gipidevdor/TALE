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

# Costanti Mach-O allineate a strumenti/macho42-ref.py (oracolo; NON taleld).
MH_MAGIC_64 = 0xFEEDFACF
LC_REQ_DYLD = 0x80000000
LC_SEGMENT_64 = 0x19
LC_MAIN = LC_REQ_DYLD | 0x28
TEXT_FILEOFF = 0x1000

ERR = 0


def ok(msg: str) -> None:
    print(f"OK  {msg}")


def fail(msg: str) -> None:
    global ERR
    print(f"FAIL {msg}", file=sys.stderr)
    ERR = 1


def _parse_hex_file(path: Path) -> bytes:
    """Decodifica un .hex documentale (commenti #, byte in hex spaziabili)."""
    out = bytearray()
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.split("#", 1)[0].strip()
        if not s:
            continue
        out.extend(bytes.fromhex(s.replace(" ", "")))
    return bytes(out)


def verifica_macho_pre() -> None:
    """Controlla exit42.macho.pre.*: magic, __text, LC_MAIN.entryoff."""
    pre_bin = V / "exit42.macho.pre.bin"
    pre_hex = V / "exit42.macho.pre.hex"
    if not pre_bin.is_file():
        fail(f"manca {pre_bin}")
        return
    data = pre_bin.read_bytes()
    if len(data) < TEXT_FILEOFF + len(PAYLOAD):
        fail(f"exit42.macho.pre.bin troppo corto: {len(data)}")
        return

    magic = struct.unpack_from("<I", data, 0)[0]
    if magic != MH_MAGIC_64:
        fail(f"Mach-O magic 0x{magic:08X} ≠ 0x{MH_MAGIC_64:08X}")
    else:
        ok(f"exit42.macho.pre.bin magic=0x{MH_MAGIC_64:08X}")

    text = data[TEXT_FILEOFF : TEXT_FILEOFF + len(PAYLOAD)]
    if text != PAYLOAD:
        fail(f"__text @{TEXT_FILEOFF:#x} diverge: {text.hex()}")
    else:
        ok(f"__text @{TEXT_FILEOFF:#x} == payload PNT-0003")

    ncmds, sizeofcmds = struct.unpack_from("<II", data, 16)
    off = 32
    end = 32 + sizeofcmds
    entryoff = None
    text_sect_off = None
    if end > len(data):
        fail(f"sizeofcmds={sizeofcmds} oltre file ({len(data)})")
        return
    for _ in range(ncmds):
        if off + 8 > end:
            fail("load commands troncati")
            return
        cmd, cmdsize = struct.unpack_from("<II", data, off)
        if cmdsize < 8 or off + cmdsize > end:
            fail(f"cmdsize invalido cmd=0x{cmd:x} size={cmdsize}")
            return
        if cmd == LC_MAIN and cmdsize >= 24:
            entryoff = struct.unpack_from("<Q", data, off + 8)[0]
        elif cmd == LC_SEGMENT_64 and cmdsize >= 72:
            segname = data[off + 8 : off + 24].split(b"\0", 1)[0]
            nsects = struct.unpack_from("<I", data, off + 64)[0]
            if segname == b"__TEXT":
                sect_off = off + 72
                for _s in range(nsects):
                    if sect_off + 80 > off + cmdsize:
                        fail("sezioni __TEXT troncate")
                        break
                    sectname = data[sect_off : sect_off + 16].split(b"\0", 1)[0]
                    soff = struct.unpack_from("<I", data, sect_off + 48)[0]
                    if sectname == b"__text":
                        text_sect_off = soff
                    sect_off += 80
        off += cmdsize

    if entryoff is None:
        fail("LC_MAIN assente in exit42.macho.pre.bin")
    elif entryoff != TEXT_FILEOFF:
        fail(f"LC_MAIN.entryoff={entryoff:#x} ≠ {TEXT_FILEOFF:#x}")
    else:
        ok(f"LC_MAIN.entryoff={entryoff:#x}")

    if text_sect_off is None:
        fail("sezione __TEXT,__text assente")
    elif text_sect_off != TEXT_FILEOFF:
        fail(f"__text.offset={text_sect_off:#x} ≠ {TEXT_FILEOFF:#x}")
    else:
        ok(f"sezione __text.offset={text_sect_off:#x}")

    if pre_hex.is_file():
        try:
            decoded = _parse_hex_file(pre_hex)
        except ValueError as exc:
            fail(f"exit42.macho.pre.hex non decodificabile: {exc}")
        else:
            if decoded != data:
                fail(
                    f"exit42.macho.pre.hex ≠ .bin "
                    f"(hex={len(decoded)} bin={len(data)})"
                )
            else:
                ok(f"exit42.macho.pre.hex == .bin ({len(data)} byte)")
    else:
        fail(f"manca {pre_hex}")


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

    verifica_macho_pre()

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

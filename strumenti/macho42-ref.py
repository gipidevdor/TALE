#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""
macho42-ref.py — oracolo di riferimento Mach-O (NON è taleld).

Emette un eseguibile MH_EXECUTE minimo per macOS Apple Silicon che esegue il
payload normativo PNT-0003 §5.5 (exit 42 via SYS_exit) e termina con stato 42.

Riferimenti:
  - PNT-0003 (AArch64 minimo, §5.5 programma campione)
  - PNT-0004 (Mach-O minimo, LC_MAIN, __PAGEZERO, firma ad hoc)

Questo script è solo un generatore/verificatore di prova (stdlib Python).
La produzione normativa dell'eseguibile appartiene a taleld.

Layout compatto noto-funzionante (ad-hoc codesign su arm64):
  - Header + load commands all'inizio del file, mappati dentro __TEXT
    (prassi macOS: fileoff __TEXT == 0).
  - __PAGEZERO vmsize = 4 GiB; __TEXT r-x di una pagina file (0x4000);
    __LINKEDIT subito dopo con area riservata per code signature.
  - __text a fileoff fisso 0x1000 (non attaccato ai load command: codesign
    espande sizeofcmds con LC_CODE_SIGNATURE e altrimenti sovrascrive il
    payload → SIGILL).
  - LC_CODE_SIGNATURE pre-allocato verso __LINKEDIT.
  - Punto d'ingresso: LC_MAIN.entryoff → primi 12 byte di __text.
  - LC_LOAD_DYLINKER (/usr/lib/dyld), LC_UUID fisso, LC_BUILD_VERSION,
    LC_SOURCE_VERSION, LC_DYLD_INFO_ONLY / SYMTAB / DYSYMTAB vuoti.
  - Allineamento segmenti a 16 KiB (page size Apple Silicon).
"""

from __future__ import annotations

import argparse
import os
import pathlib
import struct
import subprocess
import sys

# --- Payload normativo PNT-0003 §5.5 (little-endian) ---
# movz X0, #42 ; movz X16, #1 ; svc #0x80
PAYLOAD = bytes.fromhex("400580D2300080D2011000D4")

# --- Costanti Mach-O ---
MH_MAGIC_64 = 0xFEEDFACF
CPU_TYPE_ARM64 = 0x0100000C
CPU_SUBTYPE_ARM64_ALL = 0
MH_EXECUTE = 0x2
MH_NOUNDEFS = 0x1
MH_DYLDLINK = 0x4
MH_TWOLEVEL = 0x80
MH_PIE = 0x200000

LC_REQ_DYLD = 0x80000000
LC_SEGMENT_64 = 0x19
LC_SYMTAB = 0x2
LC_DYSYMTAB = 0xB
LC_LOAD_DYLINKER = 0xE
LC_UUID = 0x1B
LC_SOURCE_VERSION = 0x2A
LC_BUILD_VERSION = 0x32
LC_MAIN = LC_REQ_DYLD | 0x28
LC_DYLD_INFO_ONLY = LC_REQ_DYLD | 0x22
LC_CODE_SIGNATURE = 0x1D

PLATFORM_MACOS = 1
PAGE_SIZE = 0x4000  # 16 KiB — Apple Silicon
PAGEZERO_VMSIZE = 0x100000000
TEXT_VMADDR = PAGEZERO_VMSIZE

# Offset fisso di __text dentro la prima pagina __TEXT.
# Lascia ampio margine dopo i load command: codesign inserisce LC_CODE_SIGNATURE
# (16 byte) espandendo sizeofcmds; se il codice è attaccato all'header viene
# sovrascritto (sintomo tipico: SIGILL / udf al posto di MOVZ).
TEXT_FILEOFF = 0x1000

# Spazio extra in __LINKEDIT: codesign lo estende comunque; teniamo una
# pagina così il segmento esiste in forma stabile pre-firma.
LINKEDIT_MIN = 0x1000

# UUID fisso (deterministico) per ripetibilità pre-firma.
FIXED_UUID = bytes.fromhex("54414C45000000000000000000000042")  # "TALE"...42

DYLINKER = b"/usr/lib/dyld\0"


def _align(n: int, a: int) -> int:
    return (n + a - 1) & ~(a - 1)


def _pack_header(ncmds: int, sizeofcmds: int, flags: int) -> bytes:
    return struct.pack(
        "<IIIIIIII",
        MH_MAGIC_64,
        CPU_TYPE_ARM64,
        CPU_SUBTYPE_ARM64_ALL,
        MH_EXECUTE,
        ncmds,
        sizeofcmds,
        flags,
        0,  # reserved
    )


def _pack_section(
    sectname: bytes,
    segname: bytes,
    addr: int,
    size: int,
    offset: int,
    align: int,
    reloff: int,
    nreloc: int,
    flags: int,
) -> bytes:
    return struct.pack(
        "<16s16sQQIIIIIIII",
        sectname.ljust(16, b"\0")[:16],
        segname.ljust(16, b"\0")[:16],
        addr,
        size,
        offset,
        align,
        reloff,
        nreloc,
        flags,
        0,
        0,
        0,
    )


def _pack_segment(
    segname: bytes,
    vmaddr: int,
    vmsize: int,
    fileoff: int,
    filesize: int,
    maxprot: int,
    initprot: int,
    nsects: int,
    flags: int,
    sections: bytes = b"",
) -> bytes:
    cmdsize = 72 + len(sections)
    return (
        struct.pack(
            "<II16sQQQQIIII",
            LC_SEGMENT_64,
            cmdsize,
            segname.ljust(16, b"\0")[:16],
            vmaddr,
            vmsize,
            fileoff,
            filesize,
            maxprot,
            initprot,
            nsects,
            flags,
        )
        + sections
    )


def _pack_dylinker(path: bytes) -> bytes:
    # union lc_str at offset 12; path follows; cmdsize 8-byte aligned
    name_off = 12
    body = path
    cmdsize = _align(name_off + len(body), 8)
    pad = cmdsize - (name_off + len(body))
    return struct.pack("<III", LC_LOAD_DYLINKER, cmdsize, name_off) + body + (b"\0" * pad)


def _pack_uuid(u: bytes) -> bytes:
    assert len(u) == 16
    return struct.pack("<II", LC_UUID, 24) + u


def _pack_build_version(minos: int, sdk: int) -> bytes:
    # ntools = 0 → cmdsize 24
    return struct.pack(
        "<IIIIII",
        LC_BUILD_VERSION,
        24,
        PLATFORM_MACOS,
        minos,
        sdk,
        0,
    )


def _pack_source_version(version: int) -> bytes:
    return struct.pack("<IIQ", LC_SOURCE_VERSION, 16, version)


def _pack_main(entryoff: int, stacksize: int = 0) -> bytes:
    return struct.pack("<IIQQ", LC_MAIN, 24, entryoff, stacksize)


def _pack_dyld_info() -> bytes:
    # dyld_info_command: 12 × uint32 = 48 byte. Tutti off/size a 0.
    return struct.pack(
        "<12I",
        LC_DYLD_INFO_ONLY,
        48,
        0,
        0,  # rebase
        0,
        0,  # bind
        0,
        0,  # weak_bind
        0,
        0,  # lazy_bind
        0,
        0,  # export
    )


def _pack_symtab(symoff: int, nsyms: int, stroff: int, strsize: int) -> bytes:
    return struct.pack("<IIIIII", LC_SYMTAB, 24, symoff, nsyms, stroff, strsize)


def _pack_dysymtab() -> bytes:
    # 20 uint32 dopo cmd/cmdsize → cmdsize 80; tutti zero.
    zeros = (0,) * 18
    return struct.pack("<II" + "I" * 18, LC_DYSYMTAB, 80, *zeros)


def _pack_code_signature(dataoff: int, datasize: int) -> bytes:
    return struct.pack("<IIII", LC_CODE_SIGNATURE, 16, dataoff, datasize)


def _version(major: int, minor: int = 0, patch: int = 0) -> int:
    return (major << 16) | (minor << 8) | patch


def build_macho() -> tuple[bytes, dict]:
    """
    Costruisce il binario pre-firma.

    Layout noto-funzionante con `codesign -s - --force` su arm64:

      fileoff 0 .. PAGE_SIZE-1     segmento __TEXT (header + load cmds + __text)
        - mach_header_64 + load commands all'inizio (fileoff __TEXT == 0)
        - PAYLOAD a TEXT_FILEOFF=0x1000 (margine per LC_CODE_SIGNATURE)
      fileoff PAGE_SIZE ..         segmento __LINKEDIT (minimo; codesign estende)

    Non pre-inseriamo LC_CODE_SIGNATURE: codesign lo aggiunge e riempie il
    blob. Il margine a 0x1000 evita che l'inserimento del load command
    (16 byte) sovrascriva il payload.
    """
    flags = MH_NOUNDEFS | MH_DYLDLINK | MH_TWOLEVEL | MH_PIE

    sect_flags_pure_instructions = 0x80000000  # S_ATTR_PURE_INSTRUCTIONS
    sect_flags_some_instructions = 0x00000400  # S_ATTR_SOME_INSTRUCTIONS
    text_sect_flags = sect_flags_pure_instructions | sect_flags_some_instructions

    text_fileoff = TEXT_FILEOFF
    linkedit_fileoff = PAGE_SIZE

    strtab = b"\0"
    strtab_off = linkedit_fileoff
    strtab_size = _align(len(strtab), 8)
    linkedit_filesize = max(LINKEDIT_MIN, strtab_size)
    linkedit_vmsize = _align(linkedit_filesize, PAGE_SIZE)
    linkedit_content = strtab.ljust(linkedit_filesize, b"\0")

    text_addr = TEXT_VMADDR + text_fileoff
    sect = _pack_section(
        b"__text",
        b"__TEXT",
        text_addr,
        len(PAYLOAD),
        text_fileoff,
        2,  # 2^2 = 4
        0,
        0,
        text_sect_flags,
    )
    seg_pagezero = _pack_segment(
        b"__PAGEZERO",
        0,
        PAGEZERO_VMSIZE,
        0,
        0,
        0,
        0,
        0,
        0,
    )
    seg_text = _pack_segment(
        b"__TEXT",
        TEXT_VMADDR,
        PAGE_SIZE,
        0,
        PAGE_SIZE,
        5,  # r-x
        5,
        1,
        0,
        sect,
    )
    seg_linkedit = _pack_segment(
        b"__LINKEDIT",
        TEXT_VMADDR + PAGE_SIZE,
        linkedit_vmsize,
        linkedit_fileoff,
        linkedit_filesize,
        1,  # r--
        1,
        0,
        0,
    )

    cmds = b"".join(
        [
            seg_pagezero,
            seg_text,
            seg_linkedit,
            _pack_dyld_info(),
            _pack_symtab(strtab_off, 0, strtab_off, strtab_size),
            _pack_dysymtab(),
            _pack_dylinker(DYLINKER),
            _pack_uuid(FIXED_UUID),
            _pack_build_version(_version(13, 0, 0), _version(14, 0, 0)),
            _pack_source_version(0),
            _pack_main(text_fileoff, 0),
        ]
    )
    ncmds = 11
    sizeofcmds = len(cmds)
    header_size = 32
    if header_size + sizeofcmds > text_fileoff:
        raise RuntimeError(
            f"load commands ({header_size + sizeofcmds}) invadono __text "
            f"a {text_fileoff:#x}; aumenta TEXT_FILEOFF"
        )
    if text_fileoff + len(PAYLOAD) > PAGE_SIZE:
        raise RuntimeError("payload oltre la pagina __TEXT")

    header = _pack_header(ncmds, sizeofcmds, flags)

    text_page = bytearray(PAGE_SIZE)
    blob = header + cmds
    text_page[0 : len(blob)] = blob
    text_page[text_fileoff : text_fileoff + len(PAYLOAD)] = PAYLOAD

    binary = bytes(text_page) + linkedit_content

    meta = {
        "magic": MH_MAGIC_64,
        "ncmds": ncmds,
        "sizeofcmds": sizeofcmds,
        "text_fileoff": text_fileoff,
        "entryoff": text_fileoff,
        "filesize": len(binary),
        "payload_hex": PAYLOAD.hex(),
        "linkedit_fileoff": linkedit_fileoff,
        "linkedit_filesize": linkedit_filesize,
    }
    return binary, meta


def write_binary(path: pathlib.Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    # bit esecuzione (owner/group/other)
    mode = path.stat().st_mode
    path.chmod(mode | 0o111)


def codesign_adhoc(path: pathlib.Path) -> None:
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(path)],
        check=True,
        capture_output=True,
        text=True,
    )


def run_and_check(path: pathlib.Path) -> int:
    proc = subprocess.run([str(path)], check=False)
    return proc.returncode


def print_summary(path: pathlib.Path, meta: dict, signed: bool) -> None:
    print(f"scritto:     {path}")
    print(f"magic:       0x{meta['magic']:08X}")
    print(f"size:        {meta['filesize']} byte (pre-firma)")
    print(f"entryoff:    {meta['entryoff']} (0x{meta['entryoff']:x})")
    print(f"__text hex:  {meta['payload_hex']}")
    print(f"ncmds:       {meta['ncmds']}, sizeofcmds={meta['sizeofcmds']}")
    print(f"firmato:     {'sì (ad hoc)' if signed else 'no'}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Oracolo Mach-O exit-42 (riferimento; non taleld)."
    )
    parser.add_argument(
        "--out",
        type=pathlib.Path,
        default=None,
        help="Percorso di output (default: build/exit42-ref)",
    )
    parser.add_argument(
        "--run",
        action="store_true",
        help="codesign ad hoc, esegui, verifica exit status == 42",
    )
    parser.add_argument(
        "--no-sign",
        action="store_true",
        help="Non firmare (scrive solo il binario pre-firma)",
    )
    args = parser.parse_args(argv)

    if args.run and args.no_sign:
        print("errore: --run e --no-sign sono incompatibili", file=sys.stderr)
        return 1

    repo_root = pathlib.Path(__file__).resolve().parents[1]
    out = args.out if args.out is not None else repo_root / "build" / "exit42-ref"

    data, meta = build_macho()
    write_binary(out, data)

    # Firma ad hoc di default (necessaria su Apple Silicon); --no-sign la salta.
    # --run implica firma (già vietata insieme a --no-sign sopra).
    signed = False
    if not args.no_sign:
        try:
            codesign_adhoc(out)
            signed = True
            meta["filesize_on_disk"] = out.stat().st_size
        except subprocess.CalledProcessError as exc:
            print("codesign fallito:", file=sys.stderr)
            print(exc.stderr or exc.stdout or str(exc), file=sys.stderr)
            print_summary(out, meta, signed=False)
            return 1

    print_summary(out, meta, signed=signed)

    if args.run:
        rc = run_and_check(out)
        print(f"exit status: {rc}")
        if rc != 42:
            print(f"FALLITO: atteso 42, ottenuto {rc}", file=sys.stderr)
            return 1
        print("OK: exit status 42")
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Oracolo indipendente della firma binaria attuata secondo PNT-0336."""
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
    "talec-firme-binarie.seed",
))
VETTORI = ROOT / "docs/normativa/vettori/moduli-multipli"


def carica(nome: str, path: Path):
    spec = importlib.util.spec_from_file_location(nome, path)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def con_crc(blob: bytes | bytearray, offset: int = 24) -> bytes:
    dati = bytearray(blob)
    dati[offset:offset + 4] = b"\0" * 4
    struct.pack_into("<I", dati, offset, binascii.crc32(dati) & 0xFFFFFFFF)
    return bytes(dati)


def interfaccia() -> bytes:
    modulo = b"matematica"
    firme = ((b"incrementa", 1), (b"raddoppia", 1), (b"costante", 0), (b"somma", 2))
    stringhe = b"".join(nome + b"\0" for nome, _ in firme)
    totale = 32 + len(modulo) + 12 * len(firme) + len(stringhe)
    testata = struct.pack("<4sHHHHHHIIII", b"TALI", 1, 0, 4, 10, 12, 0, len(stringhe), totale, 0, 0)
    record = bytearray()
    offset = 0
    for nome, arita in firme:
        record += struct.pack("<IHBBBBH", offset, len(nome), arita, 1, int(arita > 0), 0, 0)
        offset += len(nome) + 1
    return con_crc(testata + modulo + record + stringhe)


def oggetti(mm):
    codice_lib = struct.pack("<IIIIIIII", 0x91000400, 0xD65F03C0, 0x8B000000, 0xD65F03C0, 0xD2800540, 0xD65F03C0, 0x8B010000, 0xD65F03C0)
    stringhe_lib = b"\0_incrementa\0_raddoppia\0_costante\0_somma\0"
    lib = (
        mm.testata(3, 297)
        + mm.descrittore(1, 3, 128, 32, 4)
        + mm.descrittore(2, 2, 160, 96, 8)
        + mm.descrittore(4, 2, 256, 41, 1)
        + codice_lib
        + mm.simbolo(1, 0, 0, 2) + mm.simbolo(13, 0, 8, 2)
        + mm.simbolo(24, 0, 16, 2) + mm.simbolo(34, 0, 24, 2)
        + stringhe_lib
    )
    codice_main = struct.pack("<IIIII", 0xD2800280, 0xD28002C1, 0x94000000, 0xD2800030, 0xD4001001)
    main = (
        mm.testata(4, 264)
        + mm.descrittore(1, 3, 160, 20, 4)
        + mm.descrittore(2, 2, 184, 48, 8)
        + mm.descrittore(3, 2, 232, 16, 8)
        + mm.descrittore(4, 2, 248, 16, 1)
        + codice_main + b"\0" * 4
        + mm.simbolo(1, 0xFFFFFFFF, 0, 3) + mm.simbolo(8, 0, 0, 2)
        + struct.pack("<IIII", 0, 8, 0, 2) + b"\0_somma\0_inizio\0"
    )
    assert len(lib) == 297 and len(main) == 264
    return mm.con_crc(lib), mm.con_crc(main)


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
    originale = mr.PAYLOAD
    mr.PAYLOAD = payload
    try:
        return mr.build_macho()[0]
    finally:
        mr.PAYLOAD = originale


def main() -> int:
    si = carica("firme_binarie_interprete", INTERPRETE)
    vt = carica("firme_binarie_talo", VALIDATORE)
    mm = carica("firme_binarie_moduli", MODULI)
    mr = carica("firme_binarie_macho", MACHO_REF)
    prodotto = prodotto_seed(si)
    lib_src = (VETTORI / "libreria-firme-binarie.tale").read_bytes()
    main_src = (VETTORI / "principale-somma.tale").read_bytes()
    tali = interfaccia()
    lib, principale = oggetti(mm)

    ottenuta = bytes(prodotto.call("TalecInterfacciaLibreriaFirmeBinarie", [list(lib_src), len(lib_src)]))
    if ottenuta != tali or prodotto.call("ValidaInterfacciaModulo", [list(tali), len(tali)]) != 1:
        print("FAIL: TALI binaria diversa dall'oracolo", file=sys.stderr); return 1
    oggetto = bytes(prodotto.call("TalecPrincipaleFirmaBinaria", [list(main_src), len(main_src), list(tali), len(tali)]))
    if oggetto != principale or not vt.valida_talo(oggetto).ok:
        print("FAIL: TALO principale binario diverso dall'oracolo", file=sys.stderr); return 1
    if bytes(prodotto.call("TalecModuloLibreriaFirmeBinarieCanone", [])) != lib or not vt.valida_talo(lib, richiede_inizio=False).ok:
        print("FAIL: TALO libreria binaria diverso dall'oracolo", file=sys.stderr); return 1

    arita_errata = bytearray(tali); arita_errata[84] = 1; arita_errata = con_crc(arita_errata)
    parametro_errato = bytearray(tali); parametro_errato[86] = 0; parametro_errato = con_crc(parametro_errato)
    oltre_limite = prodotto.call("InterfacciaModuloFirme", [list(b"matematica"), 10, list(b"somma\0"), 6, [5], [3], 1])
    if prodotto.call("TalecPrincipaleFirmaBinaria", [list(main_src), len(main_src), list(arita_errata), len(arita_errata)]) != []:
        print("FAIL: chiamata binaria accetta firma unaria", file=sys.stderr); return 1
    if prodotto.call("ValidaInterfacciaModulo", [list(parametro_errato), len(parametro_errato)]) != 0 or oltre_limite != []:
        print("FAIL: validatore accetta firma binaria incoerente", file=sys.stderr); return 1
    sorgente_errato = main_src.replace(b"somma(20, 22)", b"somma(20)")
    if prodotto.call("TalecPrincipaleFirmaBinaria", [list(sorgente_errato), len(sorgente_errato), list(tali), len(tali)]) != []:
        print("FAIL: frontend accetta un solo argomento", file=sys.stderr); return 1

    payload = struct.pack(
        "<IIIIIIIIIIIII", 0xD2800280, 0xD28002C1, 0x94000009, 0xD2800030, 0xD4001001,
        0x91000400, 0xD65F03C0, 0x8B000000, 0xD65F03C0, 0xD2800540, 0xD65F03C0, 0x8B010000, 0xD65F03C0,
    )
    immagine = bytes(prodotto.call("TaleldFirmaBinaria", [list(lib), len(lib), list(principale), len(principale)]))
    if immagine != immagine_attesa(mr, payload):
        print("FAIL: Mach-O binario diverso dall'oracolo", file=sys.stderr); return 1
    principale_corrotto = mm.con_crc(principale[:240] + struct.pack("<I", 4) + principale[244:])
    if prodotto.call("TaleldFirmaBinaria", [list(lib), len(lib), list(principale_corrotto), len(principale_corrotto)]) != []:
        print("FAIL: linker accetta rilocazione binaria incoerente", file=sys.stderr); return 1
    if f"{os.uname().sysname}-{os.uname().machine}" in ("Darwin-arm64", "Darwin-aarch64"):
        exe = ROOT / "build/firme-binarie-42"; exe.parent.mkdir(exist_ok=True)
        exe.write_bytes(immagine); exe.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
        if subprocess.run([str(exe)], check=False).returncode != 42:
            print("FAIL: Mach-O binario non termina 42", file=sys.stderr); return 1
    print("OK  TALI v1 firme [1, 1, 0, 2] (126 byte)")
    print("OK  somma(20, 22) dispone X0/X1 e produce due TALO validi")
    print("OK  arità/tipo/sorgente/rilocazione incoerenti rifiutati")
    print("OK  sorgenti → TALI → due TALO → Mach-O → 42")
    print("verifica-firme-binarie-tale OK (prodotto Seed; PNT-0336 Accettata)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

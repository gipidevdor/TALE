#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Oracolo indipendente della dipendenza transitiva PNT-0338."""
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
    "talec-dipendenza-transitiva.seed",
))
VETTORI = ROOT / "docs/normativa/vettori/moduli-multipli"


def carica(nome: str, path: Path):
    spec = importlib.util.spec_from_file_location(nome, path); assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec); sys.modules[nome] = modulo; spec.loader.exec_module(modulo); return modulo


def con_crc(blob: bytes | bytearray) -> bytes:
    dati = bytearray(blob); dati[24:28] = b"\0" * 4
    struct.pack_into("<I", dati, 24, binascii.crc32(dati) & 0xFFFFFFFF); return bytes(dati)


def tali(modulo: bytes, nome: bytes) -> bytes:
    stringhe = nome + b"\0"; totale = 32 + len(modulo) + 12 + len(stringhe)
    h = struct.pack("<4sHHHHHHIIII", b"TALI", 1, 0, 1, len(modulo), 12, 0, len(stringhe), totale, 0, 0)
    return con_crc(h + modulo + struct.pack("<IHBBBBH", 0, len(nome), 1, 1, 1, 0, 0) + stringhe)


def oggetti(mm):
    algebra = (
        mm.testata(3, 173) + mm.descrittore(1, 3, 128, 8, 4) + mm.descrittore(2, 2, 136, 24, 8)
        + mm.descrittore(4, 2, 160, 13, 1) + struct.pack("<II", 0x91000400, 0xD65F03C0)
        + mm.simbolo(1, 0, 0, 2) + b"\0_incrementa\0"
    )
    matematica = (
        mm.testata(4, 303) + mm.descrittore(1, 3, 160, 40, 4) + mm.descrittore(2, 2, 200, 48, 8)
        + mm.descrittore(3, 2, 248, 32, 8) + mm.descrittore(4, 2, 280, 23, 1)
        + struct.pack("<IIIIIIIIII", 0xA9BE7BFD, 0xA90153F3, 0x910003FD, 0xAA0003F3, 0xAA0103F4, 0x94000000, 0x94000000, 0xA94153F3, 0xA8C27BFD, 0xD65F03C0)
        + mm.simbolo(1, 0xFFFFFFFF, 0, 3) + mm.simbolo(13, 0, 0, 2)
        + struct.pack("<IIIIIIII", 0, 20, 0, 2, 0, 24, 0, 2) + b"\0_incrementa\0_duevolte\0"
    )
    principale = (
        mm.testata(4, 259) + mm.descrittore(1, 3, 160, 16, 4) + mm.descrittore(2, 2, 176, 48, 8)
        + mm.descrittore(3, 2, 224, 16, 8) + mm.descrittore(4, 2, 240, 19, 1)
        + struct.pack("<IIII", 0xD2800500, 0x94000000, 0xD2800030, 0xD4001001)
        + mm.simbolo(1, 0xFFFFFFFF, 0, 3) + mm.simbolo(11, 0, 0, 2)
        + struct.pack("<IIII", 0, 4, 0, 2) + b"\0_duevolte\0_inizio\0"
    )
    assert (len(algebra), len(matematica), len(principale)) == (173, 303, 259)
    return mm.con_crc(algebra), mm.con_crc(matematica), mm.con_crc(principale)


def prodotto(si):
    p = si.load_seed(FILES[0])
    for path in FILES[1:]:
        a = si.load_seed(path); assert not (set(p.routines) & set(a.routines)); p.routines.update(a.routines)
    return si.Interpreter(p)


def immagine_attesa(mr, payload: bytes) -> bytes:
    originale = mr.PAYLOAD; mr.PAYLOAD = payload
    try: return mr.build_macho()[0]
    finally: mr.PAYLOAD = originale


def main() -> int:
    si = carica("transitiva_interprete", ROOT / "strumenti/seed-interprete.py")
    vt = carica("transitiva_talo", ROOT / "strumenti/verifica-talo.py")
    mm = carica("transitiva_oggetti", ROOT / "strumenti/verifica-moduli-multipli-tale.py")
    mr = carica("transitiva_macho", ROOT / "strumenti/macho42-ref.py")
    p = prodotto(si)
    algebra_src = (VETTORI / "libreria-algebra.tale").read_bytes()
    matematica_src = (VETTORI / "libreria-matematica-transitiva.tale").read_bytes()
    principale_src = (VETTORI / "principale-transitivo.tale").read_bytes()
    ta = tali(b"algebra", b"incrementa"); tm = tali(b"matematica", b"duevolte")
    algebra, matematica, principale = oggetti(mm)
    if bytes(p.call("TalecInterfacciaMatematicaTransitiva", [list(matematica_src), len(matematica_src)])) != tm:
        print("FAIL: TALI matematica transitiva diversa", file=sys.stderr); return 1
    ottenuta_math = bytes(p.call("TalecMatematicaTransitiva", [list(matematica_src), len(matematica_src), list(ta), len(ta)]))
    ottenuto_main = bytes(p.call("TalecPrincipaleTransitivo", [list(principale_src), len(principale_src), list(tm), len(tm)]))
    if ottenuta_math != matematica or ottenuto_main != principale:
        print("FAIL: oggetti transitivi diversi dall'oracolo", file=sys.stderr); return 1
    if not all((vt.valida_talo(algebra, richiede_inizio=False).ok, vt.valida_talo(matematica, richiede_inizio=False).ok, vt.valida_talo(principale).ok)):
        print("FAIL: un TALO transitivo non è valido", file=sys.stderr); return 1

    if p.call("TalecMatematicaTransitiva", [list(matematica_src), len(matematica_src), list(tm), len(tm)]) != []:
        print("FAIL: matematica accetta l'interfaccia del modulo errato", file=sys.stderr); return 1
    firma_errata = bytearray(ta); firma_errata[45] = 0; firma_errata[47] = 0; firma_errata = con_crc(firma_errata)
    if p.call("TalecMatematicaTransitiva", [list(matematica_src), len(matematica_src), list(firma_errata), len(firma_errata)]) != []:
        print("FAIL: matematica accetta incrementa nullaria", file=sys.stderr); return 1

    payload = struct.pack("<IIIIIIIIIIIIIIII", 0xD2800500, 0x94000003, 0xD2800030, 0xD4001001, 0xA9BE7BFD, 0xA90153F3, 0x910003FD, 0xAA0003F3, 0xAA0103F4, 0x94000005, 0x94000004, 0xA94153F3, 0xA8C27BFD, 0xD65F03C0, 0x91000400, 0xD65F03C0)
    immagine = bytes(p.call("TaleldDipendenzaTransitiva", [list(algebra), 173, list(matematica), 303, list(principale), 259]))
    if immagine != immagine_attesa(mr, payload):
        print("FAIL: Mach-O transitivo diverso dall'oracolo", file=sys.stderr); return 1
    rilocazione_bad = mm.con_crc(matematica[:264] + struct.pack("<I", 1) + matematica[268:])
    if p.call("TaleldDipendenzaTransitiva", [list(algebra), 173, list(rilocazione_bad), 303, list(principale), 259]) != []:
        print("FAIL: linker accetta rilocazione libreria corrotta", file=sys.stderr); return 1
    if p.call("TalecDipendenzaTransitiva", [list(algebra_src), 98, list(matematica_src[:-1]), 139, list(principale_src), 115]) != []:
        print("FAIL: catena accetta libreria transitiva troncata", file=sys.stderr); return 1
    if f"{os.uname().sysname}-{os.uname().machine}" in ("Darwin-arm64", "Darwin-aarch64"):
        exe = ROOT / "build/dipendenza-transitiva-42"; exe.parent.mkdir(exist_ok=True); exe.write_bytes(immagine); exe.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
        if subprocess.run([str(exe)], check=False).returncode != 42:
            print("FAIL: Mach-O transitivo non termina 42", file=sys.stderr); return 1
    print("OK  matematica consuma TALI algebra ed espone TALI duevolte")
    print("OK  TALO libreria conserva due CALL26 esterne verso incrementa")
    print("OK  linker risolve principale → matematica → algebra")
    print("OK  interfacce, firme, rilocazioni e sorgenti ostili rifiutati")
    print("verifica-dipendenza-transitiva-tale OK (prodotto Seed; PNT-0338 Accettata)")
    return 0


if __name__ == "__main__": raise SystemExit(main())

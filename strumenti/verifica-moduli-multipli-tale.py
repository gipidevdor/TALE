#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Oracolo e verifica del prodotto conforme a PNT-0331 (Accettata)."""
from __future__ import annotations

import binascii
import importlib.util
import os
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    ROOT / "src/seed/talec-funzioni.seed",
    ROOT / "src/seed/taleld-moduli.seed",
    ROOT / "src/seed/talec-moduli-sorgente.seed",
    ROOT / "src/seed/taleld-moduli-multipli.seed",
    ROOT / "src/seed/talec-moduli-multipli-sorgente.seed",
)
INTERPRETE = ROOT / "strumenti/seed-interprete.py"
VALIDATORE = ROOT / "strumenti/verifica-talo.py"
MACHO_REF = ROOT / "strumenti/macho42-ref.py"
TOKENIZER = ROOT / "strumenti/verifica-moduli-sorgente-tale.py"
LIBRERIA = ROOT / "docs/normativa/vettori/moduli-multipli/libreria.tale"
PRINCIPALE = ROOT / "docs/normativa/vettori/moduli-multipli/principale.tale"
NEGATIVI = ROOT / "docs/normativa/vettori/moduli-multipli/negativi"

CODICE_LIBRERIA = struct.pack("<IIII", 0x91000400, 0xD65F03C0, 0x8B000000, 0xD65F03C0)
CODICE_PRINCIPALE = struct.pack("<IIIII", 0xD2800280, 0x94000000, 0x94000000, 0xD2800030, 0xD4001001)
CODICE_COLLEGATO = struct.pack(
    "<IIIIIIIII",
    0xD2800280, 0x94000004, 0x94000005, 0xD2800030, 0xD4001001,
    0x91000400, 0xD65F03C0, 0x8B000000, 0xD65F03C0,
)
LIB_ATTESI = "modulo matematica . esporta procedura incrementa ( x : Intero ) restituisce Intero . restituisce x più 1 . esporta procedura raddoppia ( x : Intero ) restituisce Intero . restituisce x più x .".split()
MAIN_ATTESI = "modulo applicazione . usa matematica . incrementa . usa matematica . raddoppia . procedura principale ( ) restituisce Intero . restituisce raddoppia ( incrementa ( 20 ) ) .".split()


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


def testata(conteggio: int, dimensione: int) -> bytes:
    return struct.pack("<4sHHHHIQQ", b"TALO", 1, 1, 1, conteggio, 0, dimensione, 0)


def con_crc(blob: bytes | bytearray) -> bytes:
    dati = bytearray(blob)
    dati[24:32] = b"\0" * 8
    struct.pack_into("<Q", dati, 24, binascii.crc32(dati) & 0xFFFFFFFF)
    return bytes(dati)


def oggetto_libreria() -> bytes:
    stringhe = b"\0_incrementa\0_raddoppia\0"
    blob = (
        testata(3, 216)
        + descrittore(1, 3, 128, 16, 4)
        + descrittore(2, 2, 144, 48, 8)
        + descrittore(4, 2, 192, 24, 1)
        + CODICE_LIBRERIA
        + simbolo(1, 0, 0, 2)
        + simbolo(13, 0, 8, 2)
        + stringhe
    )
    assert len(blob) == 216
    return con_crc(blob)


def oggetto_principale() -> bytes:
    stringhe = b"\0_incrementa\0_raddoppia\0_inizio\0"
    rilocazioni = struct.pack("<IIIIIIII", 0, 4, 0, 2, 0, 8, 1, 2)
    blob = (
        testata(4, 320)
        + descrittore(1, 3, 160, 20, 4)
        + descrittore(2, 2, 184, 72, 8)
        + descrittore(3, 2, 256, 32, 8)
        + descrittore(4, 2, 288, 32, 1)
        + CODICE_PRINCIPALE + b"\0" * 4
        + simbolo(1, 0xFFFFFFFF, 0, 3)
        + simbolo(13, 0xFFFFFFFF, 0, 3)
        + simbolo(24, 0, 0, 2)
        + rilocazioni + stringhe
    )
    assert len(blob) == 320
    return con_crc(blob)


def oggetto_collegato() -> bytes:
    stringhe = b"\0_inizio\0"
    blob = (
        testata(3, 201)
        + descrittore(1, 3, 128, 36, 4)
        + descrittore(2, 2, 168, 24, 8)
        + descrittore(4, 2, 192, 9, 1)
        + CODICE_COLLEGATO + b"\0" * 4
        + simbolo(1, 0, 0, 2) + stringhe
    )
    assert len(blob) == 201
    return con_crc(blob)


def prodotto_seed(si):
    programma = si.load_seed(FILES[0])
    for path in FILES[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(programma.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate: {sorted(duplicati)}")
        programma.routines.update(aggiunta.routines)
    return si.Interpreter(programma)


def main() -> int:
    si = carica("moduli_multipli_interprete", INTERPRETE)
    vt = carica("moduli_multipli_talo", VALIDATORE)
    mr = carica("moduli_multipli_macho", MACHO_REF)
    tok = carica("moduli_multipli_tokenizer", TOKENIZER)
    prodotto = prodotto_seed(si)
    lib_src = LIBRERIA.read_bytes()
    main_src = PRINCIPALE.read_bytes()
    if tok.tokenizza(lib_src) != LIB_ATTESI or tok.tokenizza(main_src) != MAIN_ATTESI:
        print("FAIL: vettori sorgente fuori grammatica oracolo", file=sys.stderr)
        return 1

    lib = oggetto_libreria()
    main_obj = oggetto_principale()
    linked = oggetto_collegato()
    ottenuta_lib = bytes(prodotto.call("TalecModuloLibreriaMultiplaSorgente", [list(lib_src), len(lib_src)]))
    ottenuto_main = bytes(prodotto.call("TalecModuloPrincipaleMultiploSorgente", [list(main_src), len(main_src)]))
    if ottenuta_lib != lib or ottenuto_main != main_obj:
        print("FAIL: oggetti multi-simbolo Seed diversi dall'oracolo", file=sys.stderr)
        return 1
    if not vt.valida_talo(lib, richiede_inizio=False).ok or not vt.valida_talo(main_obj).ok or not vt.valida_talo(linked).ok:
        print("FAIL: oggetto TALO multi-simbolo non valido", file=sys.stderr)
        return 1
    if bytes(prodotto.call("TaloCollegatoModuliMultipli", [list(CODICE_COLLEGATO)])) != linked:
        print("FAIL: oggetto collegato Seed diverso dall'oracolo", file=sys.stderr)
        return 1

    lib_negativi = {"seconda-esportazione-assente.tale", "esportazione-duplicata.tale", "esportazioni-invertite.tale"}
    sorgenti_rifiutati = 0
    for path in sorted(NEGATIVI.glob("*.tale")):
        blob = path.read_bytes()
        ingresso = "TalecModuloLibreriaMultiplaSorgente" if path.name in lib_negativi else "TalecModuloPrincipaleMultiploSorgente"
        if prodotto.call(ingresso, [list(blob), len(blob)]) != []:
            print(f"FAIL: frontend accetta {path.name}", file=sys.stderr)
            return 1
        sorgenti_rifiutati += 1

    oggetti_ostili: list[tuple[str, bytes, bytes]] = []
    duplicato = bytearray(lib)
    struct.pack_into("<I", duplicato, 168, 1)
    oggetti_ostili.append(("definizione duplicata", con_crc(duplicato), main_obj))
    scambiati = bytearray(lib)
    struct.pack_into("<I", scambiati, 144, 13)
    struct.pack_into("<I", scambiati, 168, 1)
    oggetti_ostili.append(("simboli scambiati", con_crc(scambiati), main_obj))
    indice_duplicato = bytearray(main_obj)
    struct.pack_into("<I", indice_duplicato, 280, 0)
    oggetti_ostili.append(("indice rilocazione duplicato", lib, con_crc(indice_duplicato)))
    offset_scambiato = bytearray(main_obj)
    struct.pack_into("<I", offset_scambiato, 260, 8)
    oggetti_ostili.append(("offset rilocazione errato", lib, con_crc(offset_scambiato)))
    mancante = bytearray(lib)
    mancante[194] = ord("X")
    oggetti_ostili.append(("definizione mancante", con_crc(mancante), main_obj))
    oggetti_ostili.append(("oggetto troncato", lib[:-1], main_obj))
    for nome, lib_bad, main_bad in oggetti_ostili:
        if prodotto.call("TaleldDueSimboli", [list(lib_bad), len(lib_bad), list(main_bad), len(main_bad)]) != []:
            print(f"FAIL: linker accetta {nome}", file=sys.stderr)
            return 1

    immagine = bytes(prodotto.call("TalecModuliMultipliSorgente", [list(lib_src), len(lib_src), list(main_src), len(main_src)]))
    payload_orig = mr.PAYLOAD
    mr.PAYLOAD = CODICE_COLLEGATO
    try:
        attesa, _ = mr.build_macho()
    finally:
        mr.PAYLOAD = payload_orig
    if immagine != attesa:
        print("FAIL: Mach-O multi-simbolo diverso dall'oracolo", file=sys.stderr)
        return 1
    if f"{os.uname().sysname}-{os.uname().machine}" in ("Darwin-arm64", "Darwin-aarch64"):
        exe = ROOT / "build/moduli-multipli-42"
        exe.parent.mkdir(exist_ok=True)
        exe.write_bytes(immagine)
        exe.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
        if subprocess.run([str(exe)], check=False).returncode != 42:
            print("FAIL: Mach-O multi-simbolo non termina 42", file=sys.stderr)
            return 1

    print("OK  2 esportazioni e 2 usi qualificati conservati in TALO")
    print("OK  CALL26[0] → BL +4; CALL26[1] → BL +5")
    print(f"OK  {sorgenti_rifiutati} sorgenti e {len(oggetti_ostili)} oggetti ostili rifiutati")
    print("OK  due sorgenti → due TALO → Mach-O pre-firma → 42")
    print("verifica-moduli-multipli-tale OK (prodotto Seed; PNT-0331 Accettata)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

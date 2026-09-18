#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Oracolo e verifica del prodotto conforme a PNT-0332 (Accettata)."""
from __future__ import annotations

import binascii
import importlib.util
import os
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = tuple(
    ROOT / "src/seed" / nome
    for nome in (
        "talec-funzioni.seed",
        "taleld-moduli.seed",
        "talec-moduli-sorgente.seed",
        "taleld-moduli-multipli.seed",
        "talec-moduli-multipli-sorgente.seed",
        "talec-interfaccia-moduli.seed",
    )
)
INTERPRETE = ROOT / "strumenti/seed-interprete.py"
MODULI = ROOT / "strumenti/verifica-moduli-multipli-tale.py"
MACHO_REF = ROOT / "strumenti/macho42-ref.py"
LIBRERIA = ROOT / "docs/normativa/vettori/moduli-multipli/libreria.tale"
PRINCIPALE = ROOT / "docs/normativa/vettori/moduli-multipli/principale.tale"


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


def interfaccia(modulo: str, nomi: list[str]) -> bytes:
    modulo_b = modulo.encode("ascii")
    stringhe = b"".join(nome.encode("ascii") + b"\0" for nome in nomi)
    totale = 32 + len(modulo_b) + 12 * len(nomi) + len(stringhe)
    testata = struct.pack(
        "<4sHHHHHHIIII",
        b"TALI", 1, 0, len(nomi), len(modulo_b), 12, 0,
        len(stringhe), totale, 0, 0,
    )
    record = bytearray()
    offset = 0
    for nome in nomi:
        record += struct.pack("<IHBBBBH", offset, len(nome), 1, 1, 1, 0, 0)
        offset += len(nome) + 1
    blob = testata + modulo_b + record + stringhe
    assert len(blob) == totale
    return con_crc(blob)


def valida_oracolo(blob: bytes) -> bool:
    if len(blob) < 32:
        return False
    magic, versione, flags, quanti, dim_modulo, dim_record, riservato, dim_stringhe, totale, crc, coda = struct.unpack_from(
        "<4sHHHHHHIIII", blob
    )
    if (magic, versione, flags, dim_record, riservato, coda) != (b"TALI", 1, 0, 12, 0, 0):
        return False
    if not 1 <= quanti <= 16 or not 1 <= dim_modulo <= 63 or dim_stringhe > 1024:
        return False
    if totale != len(blob) or totale != 32 + dim_modulo + 12 * quanti + dim_stringhe:
        return False
    zero = bytearray(blob)
    zero[24:28] = b"\0" * 4
    if crc != binascii.crc32(zero) & 0xFFFFFFFF:
        return False
    modulo = blob[32:32 + dim_modulo]
    if not modulo or any(c < 97 or c > 122 for c in modulo):
        return False
    base_record = 32 + dim_modulo
    base_stringhe = base_record + 12 * quanti
    atteso = 0
    visti: set[bytes] = set()
    for indice in range(quanti):
        offset, lunghezza, arita, risultato, parametro, rflags, rr = struct.unpack_from(
            "<IHBBBBH", blob, base_record + indice * 12
        )
        if offset != atteso or not 1 <= lunghezza <= 63:
            return False
        fine = offset + lunghezza
        if fine >= dim_stringhe or blob[base_stringhe + fine] != 0:
            return False
        nome = blob[base_stringhe + offset:base_stringhe + fine]
        if any(c < 97 or c > 122 for c in nome) or nome in visti:
            return False
        if (arita, risultato, parametro, rflags, rr) != (1, 1, 1, 0, 0):
            return False
        visti.add(nome)
        atteso = fine + 1
    return atteso == dim_stringhe


def prodotto_seed(si):
    programma = si.load_seed(FILES[0])
    for path in FILES[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(programma.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate: {sorted(duplicati)}")
        programma.routines.update(aggiunta.routines)
    return si.Interpreter(programma)


def muta(blob: bytes, offset: int, formato: str, valore: int, *, ricalcola: bool = True) -> bytes:
    dati = bytearray(blob)
    struct.pack_into(formato, dati, offset, valore)
    return con_crc(dati) if ricalcola else bytes(dati)


def main() -> int:
    si = carica("interfaccia_moduli_interprete", INTERPRETE)
    mm = carica("interfaccia_moduli_base", MODULI)
    mr = carica("interfaccia_moduli_macho", MACHO_REF)
    prodotto = prodotto_seed(si)
    sorgente_libreria = LIBRERIA.read_bytes()
    sorgente_principale = PRINCIPALE.read_bytes()

    attesa = interfaccia("matematica", ["incrementa", "raddoppia"])
    ottenuta = bytes(prodotto.call("TalecInterfacciaLibreria", [list(sorgente_libreria), len(sorgente_libreria)]))
    if len(attesa) != 87 or ottenuta != attesa or not valida_oracolo(ottenuta):
        print("FAIL: TALI canonica diversa dall'oracolo", file=sys.stderr)
        return 1
    if prodotto.call("ValidaInterfacciaModulo", [list(attesa), len(attesa)]) != 1:
        print("FAIL: il prodotto rifiuta TALI canonica", file=sys.stderr)
        return 1

    estesa = interfaccia("matematica", ["incrementa", "raddoppia", "identita"])
    principale = bytes(prodotto.call(
        "TalecModuloPrincipaleConInterfaccia",
        [list(sorgente_principale), len(sorgente_principale), list(estesa), len(estesa)],
    ))
    if principale != mm.oggetto_principale():
        print("FAIL: il consumatore non accetta il conteggio parametrico", file=sys.stderr)
        return 1

    duplicata = interfaccia("matematica", ["incrementa", "incrementa"])
    mancante = interfaccia("matematica", ["incrementa", "identita"])
    if prodotto.call(
        "InterfacciaModulo",
        [list(b"matematica"), 10, list(b"incrementa\0incrementa\0"), 22, [10, 10], 2],
    ) != []:
        print("FAIL: il produttore emette nomi duplicati", file=sys.stderr)
        return 1
    ostili = (
        ("troncata", attesa[:-1]),
        ("magic", muta(attesa, 0, "<I", 0)),
        ("versione", muta(attesa, 4, "<H", 2)),
        ("conteggio", muta(attesa, 8, "<H", 0)),
        ("record", muta(attesa, 12, "<H", 16)),
        ("totale", muta(attesa, 20, "<I", 86)),
        ("riservato", muta(attesa, 28, "<I", 1)),
        ("offset nome", muta(attesa, 42, "<I", 1)),
        ("firma", muta(attesa, 48, "<B", 3)),
        ("NUL assente", muta(attesa, 76, "<B", ord("x"))),
        ("duplicata", duplicata),
        ("CRC", muta(attesa, 24, "<I", 0, ricalcola=False)),
    )
    for nome, blob in ostili:
        if valida_oracolo(blob) or prodotto.call("ValidaInterfacciaModulo", [list(blob), len(blob)]) != 0:
            print(f"FAIL: interfaccia ostile accettata ({nome})", file=sys.stderr)
            return 1
    if prodotto.call(
        "TalecModuloPrincipaleConInterfaccia",
        [list(sorgente_principale), len(sorgente_principale), list(mancante), len(mancante)],
    ) != []:
        print("FAIL: compilazione accetta un simbolo importato assente", file=sys.stderr)
        return 1

    immagine = bytes(prodotto.call(
        "TalecModuliConInterfaccia",
        [list(sorgente_libreria), len(sorgente_libreria), list(sorgente_principale), len(sorgente_principale)],
    ))
    payload_orig = mr.PAYLOAD
    mr.PAYLOAD = mm.CODICE_COLLEGATO
    try:
        immagine_attesa, _ = mr.build_macho()
    finally:
        mr.PAYLOAD = payload_orig
    if immagine != immagine_attesa:
        print("FAIL: catena TALI produce un Mach-O inatteso", file=sys.stderr)
        return 1
    if f"{os.uname().sysname}-{os.uname().machine}" in ("Darwin-arm64", "Darwin-aarch64"):
        exe = ROOT / "build/interfaccia-moduli-42"
        exe.parent.mkdir(exist_ok=True)
        exe.write_bytes(immagine)
        exe.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
        if subprocess.run([str(exe)], check=False).returncode != 42:
            print("FAIL: Mach-O via TALI non termina 42", file=sys.stderr)
            return 1

    print("OK  sorgente libreria → TALI v1 canonica (87 byte)")
    print("OK  consumatore parametrico accetta 3 record e risolve 2 importazioni")
    print(f"OK  {len(ostili)} interfacce ostili, un duplicato prodotto e un simbolo assente rifiutati")
    print("OK  due sorgenti → TALI → due TALO → Mach-O pre-firma → 42")
    print("verifica-interfaccia-moduli-tale OK (prodotto Seed; PNT-0332 Accettata)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

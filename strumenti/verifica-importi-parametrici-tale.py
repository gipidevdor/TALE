#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Oracolo indipendente degli importi parametrici attuati secondo PNT-0334."""
from __future__ import annotations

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
INTERFACCIA = ROOT / "strumenti/verifica-interfaccia-moduli-tale.py"
MACHO_REF = ROOT / "strumenti/macho42-ref.py"
FILES = tuple(ROOT / "src/seed" / nome for nome in (
    "talec-funzioni.seed", "taleld-moduli.seed", "talec-moduli-sorgente.seed",
    "taleld-moduli-multipli.seed", "talec-moduli-multipli-sorgente.seed",
    "talec-interfaccia-moduli.seed", "talec-codegen-interfaccia.seed",
    "talec-importi-parametrici.seed",
))
VETTORI = ROOT / "docs/normativa/vettori/moduli-multipli"


def carica(nome: str, path: Path):
    spec = importlib.util.spec_from_file_location(nome, path)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def prodotto_seed(si):
    programma = si.load_seed(FILES[0])
    for path in FILES[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(programma.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate: {sorted(duplicati)}")
        programma.routines.update(aggiunta.routines)
    return si.Interpreter(programma)


def allinea8(n: int) -> int:
    return (n + 7) & ~7


def oggetto_principale(mm, nomi: tuple[str, ...]) -> bytes:
    quanti = len(nomi)
    assert quanti in (1, 2)
    letterale = 41 if nomi == ("incrementa",) else 21 if nomi == ("raddoppia",) else 20
    codice = struct.pack("<I", 0xD2800000 | (letterale << 5)) + b"\0\0\0\x94" * quanti + struct.pack("<II", 0xD2800030, 0xD4001001)
    stringhe = bytearray(b"\0")
    simboli = bytearray()
    offset_nomi: dict[str, int] = {}
    for nome in nomi:
        offset_nomi[nome] = len(stringhe)
        simboli += mm.simbolo(len(stringhe), 0xFFFFFFFF, 0, 3)
        stringhe += b"_" + nome.encode("ascii") + b"\0"
    simboli += mm.simbolo(len(stringhe), 0, 0, 2)
    stringhe += b"_inizio\0"
    chiamate = nomi if quanti == 1 else ("incrementa", "raddoppia")
    rilocazioni = b"".join(
        struct.pack("<IIII", 0, 4 + i * 4, nomi.index(nome), 2)
        for i, nome in enumerate(chiamate)
    )
    off_simboli = allinea8(160 + len(codice))
    off_riloc = off_simboli + len(simboli)
    off_stringhe = off_riloc + len(rilocazioni)
    totale = off_stringhe + len(stringhe)
    blob = (
        mm.testata(4, totale)
        + mm.descrittore(1, 3, 160, len(codice), 4)
        + mm.descrittore(2, 2, off_simboli, len(simboli), 8)
        + mm.descrittore(3, 2, off_riloc, len(rilocazioni), 8)
        + mm.descrittore(4, 2, off_stringhe, len(stringhe), 1)
        + codice + b"\0" * (off_simboli - 160 - len(codice))
        + simboli + rilocazioni + stringhe
    )
    assert len(blob) == totale
    return mm.con_crc(blob)


def sorgente_unico(nome: str, letterale: int) -> bytes:
    return (
        "modulo applicazione.\n"
        f"usa matematica.{nome}.\n"
        "procedura principale() restituisce Intero.\n"
        f"restituisce {nome}({letterale}).\n"
    ).encode("ascii")


def immagine_attesa(mr, payload: bytes) -> bytes:
    originale = mr.PAYLOAD
    mr.PAYLOAD = payload
    try:
        return mr.build_macho()[0]
    finally:
        mr.PAYLOAD = originale


def main() -> int:
    si = carica("importi_parametrici_interprete", INTERPRETE)
    vt = carica("importi_parametrici_talo", VALIDATORE)
    mm = carica("importi_parametrici_moduli", MODULI)
    vi = carica("importi_parametrici_tali", INTERFACCIA)
    mr = carica("importi_parametrici_macho", MACHO_REF)
    prodotto = prodotto_seed(si)
    casi = (
        (("incrementa",), sorgente_unico("incrementa", 41), vi.interfaccia("matematica", ["incrementa"])),
        (("raddoppia",), sorgente_unico("raddoppia", 21), vi.interfaccia("matematica", ["raddoppia"])),
        (("incrementa", "raddoppia"), (VETTORI / "principale.tale").read_bytes(), vi.interfaccia("matematica", ["raddoppia", "incrementa"])),
        (("raddoppia", "incrementa"), (VETTORI / "principale-importi-invertiti.tale").read_bytes(), vi.interfaccia("matematica", ["incrementa", "raddoppia"])),
    )
    ottenuti: list[bytes] = []
    for nomi, sorgente, tali in casi:
        atteso = oggetto_principale(mm, nomi)
        ottenuto = bytes(prodotto.call("TalecPrincipaleImportiParametrici", [list(sorgente), len(sorgente), list(tali), len(tali)]))
        if ottenuto != atteso or not vt.valida_talo(ottenuto).ok:
            print(f"FAIL: oggetto parametrico {nomi} diverso dall'oracolo", file=sys.stderr)
            return 1
        ottenuti.append(ottenuto)
    if tuple(map(len, ottenuti)) != (261, 260, 320, 320):
        print("FAIL: layout TALO non segue il numero/lunghezza degli importi", file=sys.stderr)
        return 1

    libreria = mm.oggetto_libreria()
    payload_uno = struct.pack("<IIIIIIII", 0xD2800520, 0x94000003, 0xD2800030, 0xD4001001, 0x91000400, 0xD65F03C0, 0x8B000000, 0xD65F03C0)
    immagine_uno = bytes(prodotto.call("TaleldImportiParametrici", [list(libreria), len(libreria), list(ottenuti[0]), len(ottenuti[0])]))
    if immagine_uno != immagine_attesa(mr, payload_uno):
        print("FAIL: collegamento a un importo diverso dall'oracolo", file=sys.stderr)
        return 1
    payload_raddoppia = struct.pack("<IIIIIIII", 0xD28002A0, 0x94000005, 0xD2800030, 0xD4001001, 0x91000400, 0xD65F03C0, 0x8B000000, 0xD65F03C0)
    payload_attesi = (payload_raddoppia, mm.CODICE_COLLEGATO, mm.CODICE_COLLEGATO)
    for oggetto, payload in zip(ottenuti[1:], payload_attesi, strict=True):
        collegato = bytes(prodotto.call("TaleldImportiParametrici", [list(libreria), len(libreria), list(oggetto), len(oggetto)]))
        if collegato != immagine_attesa(mr, payload):
            print("FAIL: collegamento parametrico diverso dall'oracolo", file=sys.stderr)
            return 1

    ostili = []
    riloc_errata = bytearray(ottenuti[0]); struct.pack_into("<I", riloc_errata, 224, 1)
    ostili.append(mm.con_crc(riloc_errata))
    nome_errato = bytearray(ottenuti[0]); nome_errato[242] = ord("x")
    ostili.append(mm.con_crc(nome_errato)); ostili.append(ottenuti[0][:-1])
    for oggetto in ostili:
        if prodotto.call("TaleldImportiParametrici", [list(libreria), len(libreria), list(oggetto), len(oggetto)]) != []:
            print("FAIL: collegatore accetta oggetto ostile", file=sys.stderr)
            return 1
    senza_importi = b"modulo applicazione.\nprocedura principale() restituisce Intero.\nrestituisce 42.\n"
    duplicato = casi[2][1].replace(b"usa matematica.raddoppia.", b"usa matematica.incrementa.")
    ignoto = sorgente_unico("sconosciuto", 41)
    for sorgente in (senza_importi, duplicato, ignoto):
        if prodotto.call("AnalizzaImportiParametrici", [list(sorgente), len(sorgente)])[0] != 0:
            print("FAIL: frontend accetta importi assenti, duplicati o ignoti", file=sys.stderr)
            return 1
    tali_sbagliata = vi.interfaccia("matematica", ["raddoppia"])
    if prodotto.call("TalecPrincipaleImportiParametrici", [list(casi[0][1]), len(casi[0][1]), list(tali_sbagliata), len(tali_sbagliata)]) != []:
        print("FAIL: frontend accetta TALI priva dell'importo richiesto", file=sys.stderr)
        return 1

    if f"{os.uname().sysname}-{os.uname().machine}" in ("Darwin-arm64", "Darwin-aarch64"):
        exe = ROOT / "build/importi-parametrici-42"
        exe.parent.mkdir(exist_ok=True); exe.write_bytes(immagine_uno); exe.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
        if subprocess.run([str(exe)], check=False).returncode != 42:
            print("FAIL: Mach-O a un importo non termina 42", file=sys.stderr); return 1
    print("OK  1/2 importi → layout TALO 261/260/320 byte")
    print("OK  ordine sorgente e ordine TALI indipendenti → simboli/rilocazioni per nome")
    print(f"OK  {len(ostili)} oggetti ostili e sorgenti/TALI incoerenti rifiutati")
    print("OK  sorgente a un importo → TALI minimo → TALO → Mach-O → 42")
    print("verifica-importi-parametrici-tale OK (prodotto Seed; PNT-0334 Accettata)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

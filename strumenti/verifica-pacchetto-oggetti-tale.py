#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Verifica il contenitore TALP v1 attuato secondo PNT-0341."""
from __future__ import annotations

import importlib.util
import struct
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
    "taleld-ordine-oggetti.seed", "taleld-pacchetto-oggetti.seed",
))


def carica(nome: str, path: Path):
    spec = importlib.util.spec_from_file_location(nome, path)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def prodotto(si):
    programma = si.load_seed(FILES[0])
    for path in FILES[1:]:
        aggiunta = si.load_seed(path)
        assert not (set(programma.routines) & set(aggiunta.routines))
        programma.routines.update(aggiunta.routines)
    return si.Interpreter(programma)


def pacchetto(oggetti) -> bytes:
    return b"TALP\x01\x00\x04\x00" + b"".join(
        struct.pack("<I", len(oggetto)) for oggetto in oggetti
    ) + b"".join(oggetti)


def collega(interprete, blob: bytes):
    return bytes(interprete.call("TaleldPacchettoOggetti", [list(blob), len(blob)]))


def main() -> int:
    si = carica("pacchetto_interprete", ROOT / "strumenti/seed-interprete.py")
    mm = carica("pacchetto_oggetti", ROOT / "strumenti/verifica-moduli-multipli-tale.py")
    gd = carica("pacchetto_diamante", ROOT / "strumenti/verifica-grafo-diamante-tale.py")
    interprete = prodotto(si)
    algebra, matematica, calcolo, principale = gd.oggetti(mm)
    canonici = (algebra, matematica, calcolo, principale)
    atteso = bytes(interprete.call("TaleldGrafoDiamante", [
        list(algebra), len(algebra), list(matematica), len(matematica),
        list(calcolo), len(calcolo), list(principale), len(principale),
    ]))
    for ordine in ((calcolo, principale, algebra, matematica), tuple(reversed(canonici))):
        if collega(interprete, pacchetto(ordine)) != atteso:
            print("FAIL: pacchetto valido non normalizzato", file=sys.stderr)
            return 1
    casi_invalidi = []
    valido = bytearray(pacchetto(canonici))
    magia = bytearray(valido); magia[3] = ord("X"); casi_invalidi.append(magia)
    versione = bytearray(valido); versione[4] = 2; casi_invalidi.append(versione)
    conteggio = bytearray(valido); conteggio[6] = 3; casi_invalidi.append(conteggio)
    riservato = bytearray(valido); riservato[7] = 1; casi_invalidi.append(riservato)
    zero = bytearray(valido); zero[8:12] = b"\x00\x00\x00\x00"; casi_invalidi.append(zero)
    troncato = bytearray(valido[:-1]); casi_invalidi.append(troncato)
    coda = bytearray(valido + b"\x00"); casi_invalidi.append(coda)
    lunghezza = bytearray(valido); lunghezza[8:12] = struct.pack("<I", len(algebra) + 1); casi_invalidi.append(lunghezza)
    corrotto = bytearray(valido); corrotto[-1] ^= 1; casi_invalidi.append(corrotto)
    duplicato = pacchetto((algebra, matematica, calcolo, calcolo)); casi_invalidi.append(duplicato)
    for indice, caso in enumerate(casi_invalidi, 1):
        if collega(interprete, bytes(caso)):
            print(f"FAIL: pacchetto invalido {indice} accettato", file=sys.stderr)
            return 1
    canone = bytes(interprete.call("PacchettoOggettiDiamanteCanone", []))
    if canone != pacchetto((calcolo, principale, algebra, matematica)):
        print("FAIL: serializzazione canonica TALP divergente", file=sys.stderr)
        return 1
    if bytes(interprete.call("TaleldPacchettoOggettiCanone", [])) != atteso:
        print("FAIL: ingresso canonico TALP divergente", file=sys.stderr)
        return 1
    print("OK  TALP v1 delimita quattro TALO e conserva l'indipendenza dall'ordine")
    print("OK  intestazioni, lunghezze, troncamenti, code, duplicati e corruzioni sono rifiutati")
    print("verifica-pacchetto-oggetti-tale OK (prodotto Seed; PNT-0341 Accettata)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

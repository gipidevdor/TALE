#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Verifica TALP v2 parametrico attuato secondo PNT-0342."""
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
    "taleld-pacchetto-parametrico.seed",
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
    return b"TALP\x02\x00" + bytes((len(oggetti), 0)) + b"".join(
        struct.pack("<I", len(oggetto)) for oggetto in oggetti
    ) + b"".join(oggetti)


def collega(interprete, blob: bytes) -> bytes:
    return bytes(interprete.call("TaleldPacchettoParametrico", [list(blob), len(blob)]))


def main() -> int:
    si = carica("parametrico_interprete", ROOT / "strumenti/seed-interprete.py")
    interprete = prodotto(si)
    due = (
        bytes(interprete.call("TalecModuloPrincipaleCanone", [])),
        bytes(interprete.call("TalecModuloLibreriaCanone", [])),
    )
    tre = (
        bytes(interprete.call("TalecModuloPrincipaleTreCanone", [])),
        bytes(interprete.call("TalecModuloAlgebraTreCanone", [])),
        bytes(interprete.call("TalecModuloMatematicaTreCanone", [])),
    )
    quattro = (
        bytes(interprete.call("TalecModuloCalcoloDiamanteCanone", [])),
        bytes(interprete.call("TalecModuloPrincipaleDiamanteCanone", [])),
        bytes(interprete.call("TalecModuloAlgebraTreCanone", [])),
        bytes(interprete.call("TalecModuloMatematicaTransitivaCanone", [])),
    )
    attesi = (
        bytes(interprete.call("TaleldModuliCanone", [])),
        bytes(interprete.call("TaleldTreModuli", [list(tre[1]), len(tre[1]), list(tre[2]), len(tre[2]), list(tre[0]), len(tre[0])])),
        bytes(interprete.call("TaleldGrafoDiamante", [list(quattro[2]), len(quattro[2]), list(quattro[3]), len(quattro[3]), list(quattro[0]), len(quattro[0]), list(quattro[1]), len(quattro[1])])),
    )
    for quanti, oggetti, atteso in zip((2, 3, 4), (due, tre, quattro), attesi, strict=True):
        ottenuto = collega(interprete, pacchetto(oggetti))
        if ottenuto != atteso:
            print(f"FAIL: profilo TALP v2 a {quanti} oggetti divergente", file=sys.stderr)
            return 1
    invalido_conteggio = bytearray(pacchetto(due)); invalido_conteggio[6] = 1
    eccessivo = bytearray(pacchetto(quattro)); eccessivo[6] = 5
    troncato = pacchetto(tre)[:-1]
    coda = pacchetto(due) + b"\x00"
    duplicato = pacchetto((tre[1], tre[2], tre[2]))
    incrociato = pacchetto((due[0], due[1], tre[2]))
    for indice, caso in enumerate((invalido_conteggio, eccessivo, troncato, coda, duplicato, incrociato), 1):
        if collega(interprete, bytes(caso)):
            print(f"FAIL: caso TALP v2 invalido {indice} accettato", file=sys.stderr)
            return 1
    print("OK  TALP v2 seleziona e normalizza i profili da due, tre e quattro TALO")
    print("OK  conteggi fuori profilo, delimitazioni errate, duplicati e insiemi incrociati sono rifiutati")
    print("verifica-pacchetto-parametrico-tale OK (prodotto Seed; PNT-0342 Accettata)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Verifica il formato candidato RIM1 e il traduttore di prodotto Seed."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INTERPRETE = ROOT / "strumenti/seed-interprete.py"
ANTERIORE = ROOT / "src/seed/talec-funzioni-frontend.seed"
POSTERIORE = ROOT / "src/seed/talec-funzioni.seed"
RIFERIMENTO = ROOT / "docs/normativa/vettori/ri-minima/controllo.rim1.hex"


def carica(nome: str, path: Path):
    spec = importlib.util.spec_from_file_location(nome, path)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def u16(dati: bytes, posizione: int) -> int:
    return int.from_bytes(dati[posizione : posizione + 2], "little")


def oracolo(forma: bytes, profilo: int) -> bytes:
    dim_provenienza = u16(forma, 6)
    inizio_record = 8 + dim_provenienza
    record = forma[inizio_record:]
    provenienza = forma[8:inizio_record]
    return (
        b"RIM1"
        + bytes((profilo, 0))
        + forma[4:6]
        + len(record).to_bytes(2, "little")
        + len(provenienza).to_bytes(2, "little")
        + record
        + provenienza
    )


def leggi_riferimento() -> bytes:
    parole = RIFERIMENTO.read_text(encoding="utf-8").split()
    return bytes(int(parola, 16) for parola in parole)


def main() -> int:
    si = carica("seed_ri_interprete", INTERPRETE)
    programma = si.load_seed(ANTERIORE)
    posteriore = si.load_seed(POSTERIORE)
    duplicati = set(programma.routines) & set(posteriore.routines)
    if duplicati:
        print(f"FAIL: procedure duplicate: {sorted(duplicati)}", file=sys.stderr)
        return 1
    programma.routines.update(posteriore.routines)
    interprete = si.Interpreter(programma)

    casi = (
        ("TalecFunzioniFrontendCanone", 0),
        ("TalecVariabiliFrontendCanone", 1),
        ("TalecSelezioneFrontendCanone", 2),
        ("TalecControlloFrontendCanone", 3),
    )
    forme: list[tuple[bytes, bytes]] = []
    for ingresso, profilo in casi:
        forma = bytes(interprete.call(ingresso, []))
        ri = bytes(interprete.call("TraduciTale0RiMinima", [list(forma), len(forma)]))
        attesa = oracolo(forma, profilo)
        if ri != attesa:
            print(f"FAIL: prodotto e oracolo divergono per profilo {profilo}", file=sys.stderr)
            return 1
        if interprete.call("ValidaRiMinima", [list(ri), len(ri)]) != 1:
            print(f"FAIL: RIM1 valida rifiutata per profilo {profilo}", file=sys.stderr)
            return 1
        ritorno = bytes(interprete.call("Tale0DaRiMinima", [list(ri), len(ri)]))
        if ritorno != forma:
            print(f"FAIL: andata e ritorno non conservano TALE-0 per profilo {profilo}", file=sys.stderr)
            return 1
        forme.append((forma, ri))

    forma, ri = forme[-1]
    if ri != leggi_riferimento():
        print("FAIL: RIM1 diversa dal riferimento canonico", file=sys.stderr)
        return 1
    talo_ri = bytes(interprete.call("TalecRiTalo", [list(ri), len(ri)]))
    talo_diretto = bytes(
        interprete.call("TalecFunzioniTaloTale0", [list(forma), len(forma)])
    )
    if not talo_ri or talo_ri != talo_diretto:
        print("FAIL: la parte posteriore RIM1 diverge dal percorso TALE-0", file=sys.stderr)
        return 1

    corrotti: list[bytes] = []
    for posizione, valore in ((0, 0), (4, 9), (5, 1), (8, 0), (12, 0)):
        mutato = bytearray(ri)
        mutato[posizione] = valore
        corrotti.append(bytes(mutato))
    corrotti.extend((ri[:-1], ri + b"\0"))
    for indice, mutato in enumerate(corrotti):
        if interprete.call("ValidaRiMinima", [list(mutato), len(mutato)]) != 0:
            print(f"FAIL: RIM1 ostile accettata, caso {indice}", file=sys.stderr)
            return 1

    ri_seconda = bytes(
        interprete.call("TraduciTale0RiMinima", [list(forma), len(forma)])
    )
    if ri_seconda != ri:
        print("FAIL: serializzazione RIM1 non deterministica", file=sys.stderr)
        return 1

    print("OK  RIM1 rappresenta procedure, locali, selezione e controllo")
    print("OK  prodotto Seed ≡ oracolo; andata/ritorno TALE-0 byte-identici")
    print("OK  parte posteriore RIM1 ≡ percorso diretto; sette corruzioni rifiutate")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

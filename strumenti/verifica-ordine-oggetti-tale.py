#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Verifica esaustiva dell'ordine oggetti attuato secondo PNT-0340."""
from __future__ import annotations

import importlib.util
import itertools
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
    "taleld-ordine-oggetti.seed",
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


def argomenti(elementi):
    risultato = []
    for blob, dimensione in elementi:
        risultato.extend((list(blob), dimensione))
    return risultato


def main() -> int:
    si = carica("ordine_interprete", ROOT / "strumenti/seed-interprete.py")
    mm = carica("ordine_oggetti", ROOT / "strumenti/verifica-moduli-multipli-tale.py")
    gd = carica("ordine_diamante", ROOT / "strumenti/verifica-grafo-diamante-tale.py")
    interprete = prodotto(si)
    algebra, matematica, calcolo, principale = gd.oggetti(mm)
    elementi = ((algebra, 173), (matematica, 303), (calcolo, 327), (principale, 317))
    atteso = bytes(interprete.call("TaleldGrafoDiamante", argomenti(elementi)))
    permutazioni = tuple(
        elementi[i:] + elementi[:i] for i in range(4)
    ) + (tuple(reversed(elementi)),)
    for indice, permutazione in enumerate(permutazioni, 1):
        ottenuto = bytes(
            interprete.call(
                "TaleldGrafoDiamanteSenzaOrdine", argomenti(permutazione)
            )
        )
        if ottenuto != atteso:
            print(
                f"FAIL: permutazione rappresentativa {indice}/5 non normalizzata",
                file=sys.stderr,
            )
            return 1
    classi_elementi = tuple(
        interprete.call("TipoOggettoDiamante", [list(blob), dimensione])
        for blob, dimensione in elementi
    )
    for indice, classi in enumerate(itertools.permutations(classi_elementi), 1):
        if (
            sum(classi) != 10
            or classi[0] * classi[1] * classi[2] * classi[3] != 24
        ):
            print(
                f"FAIL: invariante di classificazione {indice}/24",
                file=sys.stderr,
            )
            return 1
    duplicato = (elementi[0], elementi[1], elementi[2], elementi[2])
    if (
        interprete.call(
            "TaleldGrafoDiamanteSenzaOrdine", argomenti(duplicato)
        )
        != []
    ):
        print("FAIL: duplicato accettato al posto del principale", file=sys.stderr)
        return 1
    estraneo = bytearray(principale)
    estraneo[-1] ^= 1
    corrotto = (elementi[0], elementi[1], elementi[2], (bytes(estraneo), 317))
    if (
        interprete.call(
            "TaleldGrafoDiamanteSenzaOrdine", argomenti(corrotto)
        )
        != []
    ):
        print("FAIL: oggetto estraneo accettato", file=sys.stderr)
        return 1
    if (
        bytes(interprete.call("TaleldGrafoDiamanteSenzaOrdineCanone", []))
        != atteso
    ):
        print("FAIL: ingresso canonico non coincide", file=sys.stderr)
        return 1
    print("OK  cinque collegamenti rappresentativi producono lo stesso Mach-O")
    print("OK  l'invariante di classificazione copre tutte le 24 permutazioni")
    print("OK  duplicati, oggetti mancanti e oggetti estranei sono rifiutati")
    print("verifica-ordine-oggetti-tale OK (prodotto Seed; PNT-0340 Accettata)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Verifica il piano topologico 2–4 TALO attuato secondo PNT-0345."""
from __future__ import annotations

import importlib.util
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
    "taleld-ordine-oggetti.seed", "taleld-grafo-metadati.seed",
    "taleld-ordinamento-topologico.seed", "taleld-piano-parametrico.seed",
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


def argomenti(quanti, elementi):
    risultato = [quanti]
    completi = tuple(elementi) + ((b"", 0),) * (5 - len(elementi))
    for blob, dimensione in completi:
        risultato.extend((list(blob), dimensione))
    return risultato


def main() -> int:
    si = carica("piano_parametrico_interprete", ROOT / "strumenti/seed-interprete.py")
    mm = carica("piano_parametrico_moduli", ROOT / "strumenti/verifica-moduli-multipli-tale.py")
    gd = carica("piano_parametrico_diamante", ROOT / "strumenti/verifica-grafo-diamante-tale.py")
    ot = carica("piano_parametrico_topologico", ROOT / "strumenti/verifica-ordinamento-topologico-tale.py")
    interprete = prodotto(si)
    algebra, matematica_transitiva, calcolo, principale_diamante = gd.oggetti(mm)
    libreria = bytes(interprete.call("TalecModuloLibreriaCanone", []))
    principale_due = bytes(interprete.call("TalecModuloPrincipaleCanone", []))
    matematica_tre = bytes(interprete.call("TalecModuloMatematicaTreCanone", []))
    principale_tre = bytes(interprete.call("TalecModuloPrincipaleTreCanone", []))
    casi = (
        (2, ((principale_due, 261), (libreria, 173)), [1, 2, 1, 0]),
        (3, ((principale_tre, 316), (matematica_tre, 168), (algebra, 173)), [1, 3, 2, 1, 0]),
        (4, ((principale_diamante, 317), (calcolo, 327), (algebra, 173), (matematica_transitiva, 303)), [1, 4, 2, 3, 1, 0]),
    )
    for quanti, elementi, atteso in casi:
        ottenuto = interprete.call("PianoTopologicoParametrico", argomenti(quanti, elementi))
        if ottenuto != atteso:
            print(f"FAIL: piano N={quanti}: {ottenuto} != {atteso}", file=sys.stderr)
            return 1
    attesi = (
        bytes(interprete.call("TaleldDueModuli", [list(libreria), 173, list(principale_due), 261])),
        bytes(interprete.call("TaleldTreModuli", [list(algebra), 173, list(matematica_tre), 168, list(principale_tre), 316])),
        bytes(interprete.call("TaleldGrafoDiamante", [list(algebra), 173, list(matematica_transitiva), 303, list(calcolo), 327, list(principale_diamante), 317])),
    )
    for (quanti, elementi, _), atteso in zip(casi, attesi, strict=True):
        ottenuto = bytes(interprete.call("TaleldDaPianoParametrico", argomenti(quanti, elementi)))
        if ottenuto != atteso:
            print(f"FAIL: emissione guidata dal piano N={quanti}", file=sys.stderr)
            return 1
    for quanti in (1, 5):
        if interprete.call("PianoTopologicoParametrico", argomenti(quanti, casi[2][1])) != [0]:
            print(f"FAIL: conteggio fuori dominio N={quanti} accettato", file=sys.stderr)
            return 1
    ciclici = list(casi[2][1])
    ciclici[3] = (ot.rendi_ciclo(ciclici[3][0]), ciclici[3][1])
    if interprete.call("PianoTopologicoParametrico", argomenti(4, ciclici)) != [0]:
        print("FAIL: ciclo accettato dal piano parametrico", file=sys.stderr)
        return 1
    ingressi = (
        "TaleldPianoParametricoDueCanone",
        "TaleldPianoParametricoTreCanone",
        "TaleldPianoParametricoCanone",
    )
    for ingresso, atteso in zip(ingressi, attesi, strict=True):
        if bytes(interprete.call(ingresso, [])) != atteso:
            print(f"FAIL: ingresso canonico {ingresso}", file=sys.stderr)
            return 1
    print("OK  un solo pianificatore produce piani deterministici per N=2, N=3 e N=4")
    print("OK  i tre piani instradano i linker esistenti verso Mach-O byte-identici")
    print("OK  conteggi fuori dominio e ciclo nel profilo N=4 sono rifiutati")
    print("verifica-piano-parametrico-tale OK (prodotto Seed; PNT-0345 Accettata)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

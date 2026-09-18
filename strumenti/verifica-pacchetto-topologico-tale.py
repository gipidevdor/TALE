#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Verifica l'integrazione TALP v2/topologia attuata secondo PNT-0346/0349."""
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
    "talec-grafo-cinque.seed",
    "taleld-ordine-oggetti.seed", "taleld-pacchetto-oggetti.seed",
    "taleld-pacchetto-parametrico.seed", "taleld-grafo-metadati.seed",
    "taleld-ordinamento-topologico.seed", "taleld-piano-parametrico.seed",
    "taleld-emissione-generale.seed",
    "taleld-pacchetto-topologico.seed",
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


def oggetti_pacchetto(pacchetto: bytes) -> tuple[bytes, ...]:
    quanti = pacchetto[6]
    lunghezze = tuple(
        int.from_bytes(pacchetto[8 + 4 * i:12 + 4 * i], "little")
        for i in range(quanti)
    )
    posizione = 8 + 4 * quanti
    oggetti = []
    for lunghezza in lunghezze:
        oggetti.append(pacchetto[posizione:posizione + lunghezza])
        posizione += lunghezza
    assert posizione == len(pacchetto)
    return tuple(oggetti)


def pacchetto(oggetti: tuple[bytes, ...]) -> bytes:
    return (
        b"TALP" + bytes((2, 0, len(oggetti), 0))
        + b"".join(len(oggetto).to_bytes(4, "little") for oggetto in oggetti)
        + b"".join(oggetti)
    )


def chiama(interprete, nome: str, blob: bytes):
    return interprete.call(nome, [list(blob), len(blob)])


def main() -> int:
    si = carica("pacchetto_topologico_interprete", ROOT / "strumenti/seed-interprete.py")
    ot = carica("pacchetto_topologico_ordine", ROOT / "strumenti/verifica-ordinamento-topologico-tale.py")
    interprete = prodotto(si)
    costruttori = (
        "PacchettoParametricoDueCanone",
        "PacchettoParametricoTreCanone",
        "PacchettoParametricoQuattroCanone",
        "PacchettoTopologicoCinqueCanone",
    )
    piani = (
        [1, 2, 1, 0],
        [1, 3, 1, 2, 0],
        [1, 4, 2, 3, 0, 1],
        [1, 5, 4, 2, 3, 1, 0],
    )
    ingressi = (
        "TaleldPacchettoTopologicoDueCanone",
        "TaleldPacchettoTopologicoTreCanone",
        "TaleldPacchettoTopologicoCanone",
        "TaleldPacchettoTopologicoCinqueCanone",
    )
    precedenti = (
        "TaleldPacchettoParametricoDueCanone",
        "TaleldPacchettoParametricoTreCanone",
        "TaleldPacchettoParametricoCanone",
        "TaleldEmissioneGeneraleCinqueCanone",
    )
    pacchetti = tuple(bytes(interprete.call(nome, [])) for nome in costruttori)
    for blob, atteso in zip(pacchetti, piani, strict=True):
        ottenuto = chiama(interprete, "PianoPacchettoTopologico", blob)
        if ottenuto != atteso:
            print(f"FAIL: piano TALP N={blob[6]}: {ottenuto} != {atteso}", file=sys.stderr)
            return 1
    for ingresso, precedente in zip(ingressi, precedenti, strict=True):
        ottenuto = bytes(interprete.call(ingresso, []))
        atteso = bytes(interprete.call(precedente, []))
        if ottenuto != atteso:
            print(f"FAIL: emissione {ingresso} diversa dal linker precedente", file=sys.stderr)
            return 1

    rinominato = pacchetto(tuple(ot.rinomina(o) for o in oggetti_pacchetto(pacchetti[2])))
    piano_rinominato = chiama(interprete, "PianoPacchettoTopologico", rinominato)
    if piano_rinominato != [1, 4, 2, 0, 3, 1]:
        print(f"FAIL: piano rinominato: {piano_rinominato}", file=sys.stderr)
        return 1
    if chiama(interprete, "TaleldPacchettoTopologico", rinominato) != []:
        print("FAIL: validazione finale ha accettato oggetti rinominati", file=sys.stderr)
        return 1

    ciclici = list(oggetti_pacchetto(pacchetti[2]))
    ciclici[3] = ot.rendi_ciclo(ciclici[3])
    ciclico = pacchetto(tuple(ciclici))
    if chiama(interprete, "PianoPacchettoTopologico", ciclico) != [0]:
        print("FAIL: ciclo nel pacchetto non rifiutato dal pianificatore", file=sys.stderr)
        return 1
    if chiama(interprete, "TaleldPacchettoTopologico", ciclico) != []:
        print("FAIL: ciclo nel pacchetto non rifiutato dall'emettitore", file=sys.stderr)
        return 1

    base = pacchetti[2]
    base_cinque = pacchetti[3]
    malformati = (
        base[:-1],
        base + b"\0",
        base[:6] + bytes((1,)) + base[7:],
        base[:6] + bytes((6,)) + base[7:],
        base[:8] + bytes(4) + base[12:],
        base[:8] + bytes((255, 255, 255, 255)) + base[12:],
        base[:4] + bytes((3,)) + base[5:],
        base[:7] + bytes((1,)) + base[8:],
        base_cinque[:-1],
        base_cinque + b"\0",
        base_cinque[:24] + bytes(4) + base_cinque[28:],
        base_cinque[:24] + bytes((255, 255, 255, 255)) + base_cinque[28:],
    )
    for indice, malformato in enumerate(malformati, 1):
        if chiama(interprete, "PianoPacchettoTopologico", malformato) != []:
            print(f"FAIL: pacchetto strutturalmente malformato {indice} accettato", file=sys.stderr)
            return 1
    print("OK  TALP v2 produce piani topologici deterministici per N=2…5")
    print("OK  i simboli guidano il piano prima della validazione esatta dell'emettitore")
    print("OK  limiti, consumo esatto, conteggio e cicli sono rifiutati")
    print("verifica-pacchetto-topologico-tale OK (prodotto Seed; PNT-0346/0349 Accettate)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

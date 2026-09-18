#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Verifica l'emissione generale da grafo TALO attuata secondo PNT-0347/0348."""
from __future__ import annotations

import importlib.util
import os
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
    "talec-dipendenza-transitiva.seed", "talec-grafo-diamante.seed",
    "talec-grafo-cinque.seed",
    "taleld-ordine-oggetti.seed", "taleld-grafo-metadati.seed",
    "taleld-ordinamento-topologico.seed", "taleld-piano-parametrico.seed",
    "taleld-emissione-generale.seed",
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


def argomenti(quanti: int, elementi: tuple[bytes, ...]):
    risultato: list[object] = [quanti]
    for blob in elementi + (b"",) * (5 - len(elementi)):
        risultato.extend((list(blob), len(blob)))
    return risultato


def rinomina_senza_ingresso(ot, blob: bytes) -> bytes:
    mutato = bytearray(ot.rinomina(blob))
    posizione = bytes(mutato).find(b"_yefghi")
    if posizione >= 0:
        mutato[posizione:posizione + 7] = b"_inizio"
    return ot.aggiorna_crc(mutato)


def muta_u32(ot, blob: bytes, posizione: int, valore: int) -> bytes:
    mutato = bytearray(blob)
    mutato[posizione:posizione + 4] = valore.to_bytes(4, "little")
    return ot.aggiorna_crc(mutato)


def main() -> int:
    si = carica("emissione_generale_interprete", ROOT / "strumenti/seed-interprete.py")
    ot = carica("emissione_generale_topologico", ROOT / "strumenti/verifica-ordinamento-topologico-tale.py")
    interprete = prodotto(si)
    casi = (
        (
            2,
            (
                bytes(interprete.call("TalecModuloPrincipaleCanone", [])),
                bytes(interprete.call("TalecModuloLibreriaCanone", [])),
            ),
            [1, 2, 0, 1],
            "TaleldPianoParametricoDueCanone",
            "TaleldEmissioneGeneraleDueCanone",
        ),
        (
            3,
            (
                bytes(interprete.call("TalecModuloPrincipaleTreCanone", [])),
                bytes(interprete.call("TalecModuloMatematicaTreCanone", [])),
                bytes(interprete.call("TalecModuloAlgebraTreCanone", [])),
            ),
            [1, 3, 0, 2, 1],
            "TaleldPianoParametricoTreCanone",
            "TaleldEmissioneGeneraleTreCanone",
        ),
        (
            4,
            (
                bytes(interprete.call("TalecModuloPrincipaleDiamanteCanone", [])),
                bytes(interprete.call("TalecModuloCalcoloDiamanteCanone", [])),
                bytes(interprete.call("TalecModuloAlgebraTreCanone", [])),
                bytes(interprete.call("TalecModuloMatematicaTransitivaCanone", [])),
            ),
            [1, 4, 0, 3, 1, 2],
            "TaleldPianoParametricoCanone",
            "TaleldEmissioneGeneraleCanone",
        ),
        (
            5,
            (
                bytes(interprete.call("TalecModuloPrincipaleCinqueCanone", [])),
                bytes(interprete.call("TalecModuloCalcoloDiamanteCanone", [])),
                bytes(interprete.call("TalecModuloAlgebraTreCanone", [])),
                bytes(interprete.call("TalecModuloMatematicaTransitivaCanone", [])),
                bytes(interprete.call("TalecModuloIdentitaCinqueCanone", [])),
            ),
            [1, 5, 0, 3, 4, 1, 2],
            None,
            "TaleldEmissioneGeneraleCinqueCanone",
        ),
    )
    for quanti, elementi, layout, precedente, ingresso in casi:
        ottenuto = interprete.call("PianoLayoutGenerale", argomenti(quanti, elementi))
        if ottenuto != layout:
            print(f"FAIL: layout N={quanti}: {ottenuto} != {layout}", file=sys.stderr)
            return 1
        generico = bytes(interprete.call(ingresso, []))
        atteso = generico if precedente is None else bytes(interprete.call(precedente, []))
        if generico != atteso or len(generico) != 20480:
            print(f"FAIL: emissione generale N={quanti} diversa dal prodotto precedente", file=sys.stderr)
            return 1

    rinominati = tuple(rinomina_senza_ingresso(ot, blob) for blob in casi[2][1])
    layout = interprete.call("PianoLayoutGenerale", argomenti(4, rinominati))
    if layout != [1, 4, 0, 1, 3, 2]:
        print(f"FAIL: layout rinominato non deterministico: {layout}", file=sys.stderr)
        return 1
    prodotto_rinominato = bytes(interprete.call("TaleldEmissioneGenerale", argomenti(4, rinominati)))
    if len(prodotto_rinominato) != 20480 or prodotto_rinominato == bytes(interprete.call("TaleldEmissioneGeneraleCanone", [])):
        print("FAIL: grafo rinominato non emesso come nuovo layout", file=sys.stderr)
        return 1
    if f"{os.uname().sysname}-{os.uname().machine}" in ("Darwin-arm64", "Darwin-aarch64"):
        exe = ROOT / "build/emissione-generale-rinominata-42"
        exe.parent.mkdir(exist_ok=True)
        exe.write_bytes(prodotto_rinominato)
        exe.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
        if subprocess.run([str(exe)], check=False).returncode != 42:
            print("FAIL: grafo rinominato non termina 42", file=sys.stderr)
            return 1

    principale = casi[2][1][0]
    off_reloc, _ = ot.sezione(principale, 3)
    off_codice, _ = ot.sezione(principale, 1)
    negativi = (
        muta_u32(ot, principale, off_reloc, 1),
        muta_u32(ot, principale, off_reloc + 20, 4),
        muta_u32(ot, principale, off_codice + 4, 0),
        ot.rinomina(principale),
    )
    for indice, negativo in enumerate(negativi, 1):
        elementi = (negativo, *casi[2][1][1:])
        if interprete.call("TaleldEmissioneGenerale", argomenti(4, elementi)) != []:
            print(f"FAIL: ingresso generale negativo {indice} accettato", file=sys.stderr)
            return 1
    ciclici = list(casi[2][1])
    ciclici[3] = ot.rendi_ciclo(ciclici[3])
    if interprete.call("TaleldEmissioneGenerale", argomenti(4, tuple(ciclici))) != []:
        print("FAIL: ciclo accettato dall'emettitore generale", file=sys.stderr)
        return 1
    prodotto_cinque = bytes(interprete.call("TaleldEmissioneGeneraleCinqueCanone", []))
    if f"{os.uname().sysname}-{os.uname().machine}" in ("Darwin-arm64", "Darwin-aarch64"):
        exe = ROOT / "build/emissione-generale-cinque-42"
        exe.write_bytes(prodotto_cinque)
        exe.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
        if subprocess.run([str(exe)], check=False).returncode != 42:
            print("FAIL: grafo a cinque nodi non termina 42", file=sys.stderr)
            return 1
    print("OK  un solo emettitore calcola layout e CALL26 per N=2…5")
    print("OK  N=2…4 restano byte-identici; N=5 usa e collega realmente il quinto oggetto")
    print("OK  rilocazioni incoerenti, radice errata e ciclo sono rifiutati")
    print("verifica-emissione-generale-tale OK (prodotto Seed; PNT-0347/0348 Accettate)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

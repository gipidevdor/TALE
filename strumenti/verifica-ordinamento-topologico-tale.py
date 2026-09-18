#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Verifica il piano topologico TALO attuato secondo PNT-0344."""
from __future__ import annotations

import importlib.util
import sys
import zlib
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
    "taleld-ordinamento-topologico.seed",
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


def aggiorna_crc(mutato: bytearray) -> bytes:
    mutato[24:32] = bytes(8)
    mutato[24:28] = zlib.crc32(mutato).to_bytes(4, "little")
    return bytes(mutato)


def sezione(blob: bytes, tipo: int) -> tuple[int, int]:
    for indice in range(int.from_bytes(blob[10:12], "little")):
        base = 32 + indice * 32
        if int.from_bytes(blob[base:base + 4], "little") == tipo:
            return (
                int.from_bytes(blob[base + 8:base + 16], "little"),
                int.from_bytes(blob[base + 16:base + 24], "little"),
            )
    raise AssertionError(f"sezione TALO {tipo} assente")


def rendi_ciclo(blob: bytes) -> bytes:
    mutato = bytearray(blob)
    off, dim = sezione(blob, 2)
    importo = definizione = None
    for record in range(off, off + dim, 24):
        sezione_simbolo = int.from_bytes(blob[record + 4:record + 8], "little")
        legame = int.from_bytes(blob[record + 16:record + 20], "little")
        if sezione_simbolo == 0xFFFFFFFF and legame == 3:
            importo = record
        if sezione_simbolo != 0xFFFFFFFF and legame == 2:
            definizione = record
    assert importo is not None and definizione is not None
    mutato[importo:importo + 4] = blob[definizione:definizione + 4]
    return aggiorna_crc(mutato)


def rinomina(blob: bytes) -> bytes:
    mutato = bytearray(blob)
    sostituzioni = {
        b"_incrementa": b"_abcdefghij",
        b"_duevolte": b"_zbcdefgh",
        b"_trevolte": b"_acdefghi",
        b"_inizio": b"_yefghi",
    }
    for prima, dopo in sostituzioni.items():
        posizione = bytes(mutato).find(prima)
        if posizione >= 0:
            mutato[posizione:posizione + len(prima)] = dopo
    return aggiorna_crc(mutato)


def main() -> int:
    si = carica("topologico_interprete", ROOT / "strumenti/seed-interprete.py")
    mm = carica("topologico_moduli", ROOT / "strumenti/verifica-moduli-multipli-tale.py")
    gd = carica("topologico_diamante", ROOT / "strumenti/verifica-grafo-diamante-tale.py")
    interprete = prodotto(si)
    algebra, matematica, calcolo, principale = gd.oggetti(mm)
    elementi = ((algebra, 173), (matematica, 303), (calcolo, 327), (principale, 317))
    permutazioni = (
        elementi,
        tuple(reversed(elementi)),
        (elementi[3], elementi[2], elementi[0], elementi[1]),
        (elementi[1], elementi[3], elementi[2], elementi[0]),
        (elementi[2], elementi[0], elementi[3], elementi[1]),
    )
    for indice, permutazione in enumerate(permutazioni, 1):
        ordine = [permutazione.index(elemento) for elemento in elementi]
        atteso = [1, *ordine]
        ottenuto = interprete.call("PianoTopologicoQuattro", argomenti(permutazione))
        if ottenuto != atteso:
            print(f"FAIL: piano della permutazione {indice}/5: {ottenuto} != {atteso}", file=sys.stderr)
            return 1
    atteso_macho = bytes(interprete.call("TaleldGrafoDiamante", argomenti(elementi)))
    canonico = (elementi[3], elementi[2], elementi[0], elementi[1])
    if bytes(interprete.call("TaleldGrafoTopologico", argomenti(canonico))) != atteso_macho:
        print("FAIL: collegamento topologico diverso dal diamante canonico", file=sys.stderr)
        return 1
    rinominati = tuple((rinomina(blob), dimensione) for blob, dimensione in canonico)
    if interprete.call("PianoTopologicoQuattro", argomenti(rinominati)) != [1, 2, 1, 3, 0]:
        print("FAIL: il piano dipende dal catalogo storico dei nomi", file=sys.stderr)
        return 1
    if interprete.call("TaleldGrafoTopologico", argomenti(rinominati)) != []:
        print("FAIL: oggetti rinominati accettati dalla validazione finale chiusa", file=sys.stderr)
        return 1
    ciclico = list(canonico)
    ciclico[3] = (rendi_ciclo(ciclico[3][0]), ciclico[3][1])
    if interprete.call("PianoTopologicoQuattro", argomenti(ciclico))[0] != 0:
        print("FAIL: auto-dipendenza non rilevata come ciclo", file=sys.stderr)
        return 1
    irrisolto = bytearray(matematica)
    off_simboli, _ = sezione(matematica, 2)
    off_stringhe, _ = sezione(matematica, 4)
    indice_nome = int.from_bytes(matematica[off_simboli:off_simboli + 4], "little")
    irrisolto[off_stringhe + indice_nome + 1] ^= 1
    mancanti = (elementi[0], (aggiorna_crc(irrisolto), 303), elementi[2], elementi[3])
    if interprete.call("PianoTopologicoQuattro", argomenti(mancanti))[0] != 0:
        print("FAIL: importo irrisolto accettato", file=sys.stderr)
        return 1
    if bytes(interprete.call("TaleldGrafoTopologicoCanone", [])) != atteso_macho:
        print("FAIL: ingresso canonico non coincide", file=sys.stderr)
        return 1
    print("OK  cinque permutazioni producono il piano stabile algebra→matematica→calcolo→principale")
    print("OK  nomi sostitutivi coerenti invertono deterministicamente i due rami pronti")
    print("OK  auto-dipendenza ciclica e importo irrisolto sono rifiutati")
    print("verifica-ordinamento-topologico-tale OK (prodotto Seed; PNT-0344 Accettata)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

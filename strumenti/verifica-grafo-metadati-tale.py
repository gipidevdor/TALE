#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Verifica il grafo derivato dai metadati TALO attuato secondo PNT-0343."""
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


def con_crc(blob: bytes, indice: int, valore: int) -> bytes:
    mutato = bytearray(blob)
    mutato[indice] = valore
    mutato[24:32] = bytes(8)
    mutato[24:28] = zlib.crc32(mutato).to_bytes(4, "little")
    return bytes(mutato)


def main() -> int:
    si = carica("grafo_metadati_interprete", ROOT / "strumenti/seed-interprete.py")
    mm = carica("grafo_metadati_moduli", ROOT / "strumenti/verifica-moduli-multipli-tale.py")
    gd = carica("grafo_metadati_diamante", ROOT / "strumenti/verifica-grafo-diamante-tale.py")
    interprete = prodotto(si)
    algebra, matematica, calcolo, principale = gd.oggetti(mm)
    elementi = ((algebra, 173), (matematica, 303), (calcolo, 327), (principale, 317))
    for (blob, dimensione), ruolo in zip(elementi, (1, 2, 3, 4), strict=True):
        ottenuto = interprete.call("RuoloGrafoDaMetadati", [list(blob), dimensione])
        if ottenuto != ruolo:
            print(f"FAIL: ruolo {ruolo} non derivato dai metadati", file=sys.stderr)
            return 1
    atteso = bytes(interprete.call("TaleldGrafoDiamante", argomenti(elementi)))
    permutazioni = (elementi, tuple(reversed(elementi)))
    for indice, permutazione in enumerate(permutazioni, 1):
        ottenuto = bytes(interprete.call("TaleldGrafoDaMetadati", argomenti(permutazione)))
        if ottenuto != atteso:
            print(f"FAIL: permutazione integrale {indice}/2 non normalizzata", file=sys.stderr)
            return 1
    duplicato = (elementi[0], elementi[1], elementi[2], elementi[2])
    if interprete.call("TaleldGrafoDaMetadati", argomenti(duplicato)) != []:
        print("FAIL: insieme con ruolo duplicato accettato", file=sys.stderr)
        return 1
    codice_mutato = con_crc(algebra, 128, algebra[128] ^ 1)
    if interprete.call("RuoloGrafoDaMetadati", [list(codice_mutato), 173]) != 1:
        print("FAIL: il ruolo dipende impropriamente dal codice", file=sys.stderr)
        return 1
    alterati = ((codice_mutato, 173),) + elementi[1:]
    if interprete.call("TaleldGrafoDaMetadati", argomenti(alterati)) != []:
        print("FAIL: oggetto non autentico accettato dal collegamento finale", file=sys.stderr)
        return 1
    nome_fuori_limite = con_crc(algebra, 152, 255)
    if interprete.call("RuoloGrafoDaMetadati", [list(nome_fuori_limite), 173]) != 0:
        print("FAIL: indice di stringa fuori limite accettato", file=sys.stderr)
        return 1
    if bytes(interprete.call("TaleldGrafoDaMetadatiCanone", [])) != atteso:
        print("FAIL: ingresso canonico non coincide", file=sys.stderr)
        return 1
    print("OK  ruoli 1–4 derivati da SIMBOLI/STRINGHE e ordine canonico/inverso normalizzati")
    print("OK  duplicati e metadati fuori limite rifiutati")
    print("OK  codice mutato conserva il ruolo ma fallisce la validazione finale dell'oggetto")
    print("verifica-grafo-metadati-tale OK (prodotto Seed; PNT-0343 Accettata)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

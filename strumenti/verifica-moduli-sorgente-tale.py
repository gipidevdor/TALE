#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Oracolo e verifica prodotto del candidato PNT-0330 (Bozza)."""
from __future__ import annotations

import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "src/seed/talec-funzioni.seed"
LINKER = ROOT / "src/seed/taleld-moduli.seed"
FRONTEND = ROOT / "src/seed/talec-moduli-sorgente.seed"
INTERPRETE = ROOT / "strumenti/seed-interprete.py"
VALIDATORE = ROOT / "strumenti/verifica-talo.py"
ORACOLO_OGGETTI = ROOT / "strumenti/verifica-moduli-tale.py"
LIBRERIA = ROOT / "docs/normativa/vettori/moduli/libreria.tale"
PRINCIPALE = ROOT / "docs/normativa/vettori/moduli/principale.tale"
NEGATIVI = ROOT / "docs/normativa/vettori/moduli/negativi"

TOKEN = re.compile(r";[^\n]*(?:\n|$)|\s+|più|[A-Za-z]+|[().:]|[0-9]+", re.UNICODE)
LIB_ATTESI = [
    "modulo", "matematica", ".", "esporta", "procedura", "incrementa",
    "(", "x", ":", "Intero", ")", "restituisce", "Intero", ".",
    "restituisce", "x", "più", "1", ".",
]
MAIN_ATTESI = [
    "modulo", "applicazione", ".", "usa", "matematica", ".", "incrementa", ".",
    "procedura", "principale", "(", ")", "restituisce", "Intero", ".",
    "restituisce", "incrementa", "(", "41", ")", ".",
]


def carica(nome: str, path: Path):
    spec = importlib.util.spec_from_file_location(nome, path)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def tokenizza(blob: bytes) -> list[str] | None:
    try:
        testo = blob.decode("utf-8")
    except UnicodeDecodeError:
        return None
    risultato: list[str] = []
    p = 0
    for incontro in TOKEN.finditer(testo):
        if incontro.start() != p:
            return None
        token = incontro.group()
        p = incontro.end()
        if token.isspace() or token.startswith(";"):
            continue
        risultato.append(token)
    if p != len(testo):
        return None
    return risultato


def profilo(blob: bytes, attesi: list[str]) -> bool:
    return tokenizza(blob) == attesi


def unisci(si):
    programma = si.load_seed(BACKEND)
    for path in (LINKER, FRONTEND):
        aggiunta = si.load_seed(path)
        duplicati = set(programma.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate: {sorted(duplicati)}")
        programma.routines.update(aggiunta.routines)
    return si.Interpreter(programma)


def main() -> int:
    si = carica("moduli_sorgente_interprete", INTERPRETE)
    vt = carica("moduli_sorgente_talo", VALIDATORE)
    oggetti = carica("moduli_sorgente_oggetti", ORACOLO_OGGETTI)
    prodotto = unisci(si)

    libreria_src = LIBRERIA.read_bytes()
    principale_src = PRINCIPALE.read_bytes()
    if not profilo(libreria_src, LIB_ATTESI) or not profilo(principale_src, MAIN_ATTESI):
        print("FAIL: i vettori positivi non rispettano la grammatica dell'oracolo", file=sys.stderr)
        return 1

    libreria = bytes(prodotto.call("TalecModuloLibreriaSorgente", [list(libreria_src), len(libreria_src)]))
    principale = bytes(prodotto.call("TalecModuloPrincipaleSorgente", [list(principale_src), len(principale_src)]))
    if libreria != oggetti.oggetto_libreria() or principale != oggetti.oggetto_principale():
        print("FAIL: oggetti da sorgente diversi dal confine PNT-0329", file=sys.stderr)
        return 1
    if not vt.valida_talo(libreria, richiede_inizio=False).ok or not vt.valida_talo(principale).ok:
        print("FAIL: oggetti da sorgente non validi", file=sys.stderr)
        return 1

    variante_lib = b"; commento\nmodulo\tmatematica . esporta procedura incrementa ( x : Intero ) restituisce Intero . restituisce x pi\xc3\xb9 1 .\n"
    variante_main = b"modulo applicazione . ; dipendenza\nusa matematica . incrementa . procedura principale ( ) restituisce Intero . restituisce incrementa ( 41 ) .\n"
    if not profilo(variante_lib, LIB_ATTESI) or not profilo(variante_main, MAIN_ATTESI):
        print("FAIL: l'oracolo non accetta la variante di spazi/commenti", file=sys.stderr)
        return 1
    if bytes(prodotto.call("TalecModuloLibreriaSorgente", [list(variante_lib), len(variante_lib)])) != libreria:
        print("FAIL: frontend Seed non normalizza spazi/commenti libreria", file=sys.stderr)
        return 1
    if bytes(prodotto.call("TalecModuloPrincipaleSorgente", [list(variante_main), len(variante_main)])) != principale:
        print("FAIL: frontend Seed non normalizza spazi/commenti principale", file=sys.stderr)
        return 1

    lib_negativi = {
        "modulo-libreria-errato.tale", "esporta-assente.tale",
        "firma-esportata-errata.tale", "corpo-esportato-errato.tale",
    }
    conteggio = 0
    for path in sorted(NEGATIVI.glob("*.tale")):
        blob = path.read_bytes()
        ingresso = "TalecModuloLibreriaSorgente" if path.name in lib_negativi else "TalecModuloPrincipaleSorgente"
        attesi = LIB_ATTESI if path.name in lib_negativi else MAIN_ATTESI
        if profilo(blob, attesi):
            print(f"FAIL: oracolo accetta il negativo {path.name}", file=sys.stderr)
            return 1
        if prodotto.call(ingresso, [list(blob), len(blob)]) != []:
            print(f"FAIL: frontend Seed accetta il negativo {path.name}", file=sys.stderr)
            return 1
        conteggio += 1

    if prodotto.call("TalecModuliSorgente", [list(principale_src), len(principale_src), list(libreria_src), len(libreria_src)]) != []:
        print("FAIL: API accetta i ruoli sorgente invertiti", file=sys.stderr)
        return 1

    immagine = bytes(prodotto.call(
        "TalecModuliSorgente",
        [list(libreria_src), len(libreria_src), list(principale_src), len(principale_src)],
    ))
    attesa = bytes(prodotto.call("TaleldDueModuli", [list(libreria), len(libreria), list(principale), len(principale)]))
    if immagine != attesa or len(immagine) != 20480:
        print("FAIL: catena sorgente separata diversa dal linker PNT-0329", file=sys.stderr)
        return 1

    if f"{os.uname().sysname}-{os.uname().machine}" in ("Darwin-arm64", "Darwin-aarch64"):
        exe = ROOT / "build/moduli-sorgente-42"
        exe.parent.mkdir(exist_ok=True)
        exe.write_bytes(immagine)
        exe.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
        if subprocess.run([str(exe)], check=False).returncode != 42:
            print("FAIL: Mach-O da sorgenti separati non termina 42", file=sys.stderr)
            return 1

    print("OK  2 unità sorgente analizzate e compilate separatamente")
    print("OK  esportazione + uso qualificato → simbolo esterno + CALL26")
    print("OK  spazi e commenti normalizzati deterministicamente")
    print(f"OK  {conteggio} sorgenti negativi + ruoli invertiti rifiutati")
    print("OK  sorgenti → 2 TALO → Mach-O pre-firma → 42")
    print("verifica-moduli-sorgente-tale OK (prodotto Seed; PNT-0330 Bozza)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

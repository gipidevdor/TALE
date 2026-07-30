#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""
verifica-abbassa-host.py — ponte host: abbassa.seed via interprete (Onda E3 / traccia C).

Carica src/seed/abbassa.seed con seed-interprete.py, chiama Abbassa sui byte di
taleas.seed e confronta l’uscita byte-a-byte con taleas.seedbc.bin.
Opzionale: corpus negativo seed/ — rifiuto = uscita vuota ([]).

Classificazione (obbligatoria):
  - Host di sviluppo / regressione — NON è il lower prodotto (hex E2 resta
    make verifica-seed-lower-prodotto).
  - NON è taleas. NON è taleld. NON è abbassa su seed-vm.
  - NON abilita .github/TOOLCHAIN_READY.
  - Analogia: seed-interprete.py / PNT-0010 e seed-lower.py (PNT-0005 §5.5).

Emissione seedbc strutturata (call/ret): norma parallela PNT-0012 (Bozza,
PR #25) — fuori da questo smoke flattened.
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
INTERPRETE = ROOT / "strumenti" / "seed-interprete.py"
SEED_ABBASSA = ROOT / "src" / "seed" / "abbassa.seed"
SEED_TALEAS = ROOT / "src" / "seed" / "taleas.seed"
GOLDEN_TALEAS = ROOT / "src" / "seed" / "taleas.seedbc.bin"
NEGATIVI = ROOT / "docs" / "normativa" / "vettori" / "negativi" / "seed"
CATALOGO_NEG = NEGATIVI / "catalogo.yml"

# Vettori lessicali Passo 1 già coperti da abbassa.seed (rifiuto → []).
# Altri id del catalogo restano sull’oracolo D (seed-lower) finché il parser
# Seed non li rifiuta in modo affidabile.
NEGATIVI_HOST = (
    "SEED-N-routine",
    "SEED-N-freccia",
)


def _load_interprete() -> Any:
    spec = importlib.util.spec_from_file_location("seed_interprete", INTERPRETE)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"impossibile caricare {INTERPRETE}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["seed_interprete"] = mod
    spec.loader.exec_module(mod)
    return mod


def _parse_catalogo(path: Path) -> list[dict[str, str]]:
    text = path.read_text(encoding="utf-8")
    items: list[dict[str, str]] = []
    cur: dict[str, str] | None = None
    for line in text.splitlines():
        if line.startswith("  - id:"):
            if cur:
                items.append(cur)
            cur = {"id": line.split(":", 1)[1].strip()}
        elif cur is not None and line.startswith("    "):
            key, _, val = line.strip().partition(":")
            cur[key.strip()] = val.strip().strip('"').strip("'")
    if cur:
        items.append(cur)
    return items


def abbassa_bytes(si: Any, interp: Any, data: bytes) -> bytes:
    """Invoca Abbassa(ingresso, n) e restituisce i byte di uscita."""
    ingresso = list(data)
    n = len(ingresso)
    return si.elenco_to_bytes(interp.call("Abbassa", [ingresso, n]))


def verifica_positivo(si: Any, interp: Any, verbose: bool) -> int:
    ingresso = SEED_TALEAS.read_bytes()
    want = GOLDEN_TALEAS.read_bytes()
    got = abbassa_bytes(si, interp, ingresso)
    hg = si.sha256_bytes(got)
    hw = si.sha256_bytes(want)
    if verbose:
        print(
            f"Abbassa(taleas.seed) → {len(got)} byte  sha256={hg}"
        )
        print(
            f"golden taleas.seedbc.bin → {len(want)} byte  sha256={hw}"
        )
    if got != want:
        print(
            "FAIL: Abbassa(taleas.seed) ≠ taleas.seedbc.bin",
            file=sys.stderr,
        )
        for i, (a, b) in enumerate(zip(got, want)):
            if a != b:
                print(
                    f"  primo diff @ {i}: emesso 0x{a:02x} golden 0x{b:02x}",
                    file=sys.stderr,
                )
                break
        if len(got) != len(want):
            print(
                f"  lunghezze {len(got)} ≠ {len(want)}",
                file=sys.stderr,
            )
        return 1
    if verbose:
        print("OK  Abbassa(taleas.seed) ≡ taleas.seedbc.bin")
    return 0


def verifica_fixture(si: Any, interp: Any, verbose: bool) -> int:
    """Smoke senza passare i byte di taleas.seed (AbbassaFixture)."""
    want = GOLDEN_TALEAS.read_bytes()
    got = si.elenco_to_bytes(interp.call("AbbassaFixture", []))
    if got != want:
        print(
            "FAIL: AbbassaFixture() ≠ taleas.seedbc.bin",
            file=sys.stderr,
        )
        return 1
    if verbose:
        print("OK  AbbassaFixture() ≡ taleas.seedbc.bin")
    return 0


def verifica_negativi(si: Any, interp: Any, verbose: bool) -> int:
    """Rifiuti rilevanti: Abbassa restituisce [] (diagnosi testuali solo in SPEC)."""
    if not CATALOGO_NEG.is_file():
        print(f"FAIL: manca {CATALOGO_NEG}", file=sys.stderr)
        return 1
    by_id = {item.get("id", ""): item for item in _parse_catalogo(CATALOGO_NEG)}
    err = 0
    for fid in NEGATIVI_HOST:
        item = by_id.get(fid)
        if item is None:
            print(f"FAIL {fid}: assente dal catalogo", file=sys.stderr)
            err = 1
            continue
        fname = item.get("file", "")
        path = NEGATIVI / fname
        if not path.is_file():
            print(f"FAIL {fid}: manca {path}", file=sys.stderr)
            err = 1
            continue
        data = path.read_bytes()
        got = abbassa_bytes(si, interp, data)
        if got != b"":
            print(
                f"FAIL {fid}: atteso rifiuto [] , ottenuti {len(got)} byte",
                file=sys.stderr,
            )
            err = 1
        elif verbose:
            diagnosi = item.get("diagnosi", "?")
            print(f"OK  {fid}: rifiuto [] (atteso {diagnosi})")
    return err


def run_verifica(verbose: bool = True, con_negativi: bool = True) -> int:
    if verbose:
        print(
            "verifica-abbassa-host — ponte host E3 "
            "(NON prodotto; NON seed-vm; analogia PNT-0010)"
        )
        print(
            "  flattened via Abbassa; PNT-0012 strutturato = norma parallela"
        )
    for p in (INTERPRETE, SEED_ABBASSA, SEED_TALEAS, GOLDEN_TALEAS):
        if not p.is_file():
            print(f"FAIL: manca {p}", file=sys.stderr)
            return 2

    si = _load_interprete()
    prog = si.load_seed(SEED_ABBASSA)
    interp = si.Interpreter(prog)

    if verbose:
        print(f"sorgente : {SEED_ABBASSA.relative_to(ROOT)}")
        print(f"ingresso : {SEED_TALEAS.relative_to(ROOT)}")
        print(f"golden   : {GOLDEN_TALEAS.relative_to(ROOT)}")

    err = 0
    err |= verifica_fixture(si, interp, verbose)
    err |= verifica_positivo(si, interp, verbose)
    if con_negativi:
        err |= verifica_negativi(si, interp, verbose)

    if err == 0 and verbose:
        print(
            "verifica-abbassa-host OK "
            "(host ≠ prodotto; TOOLCHAIN_READY non attivato; "
            "hex E2 resta verifica-seed-lower-prodotto)"
        )
    return err


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=(
            "Ponte host: abbassa.seed → Abbassa(taleas) ≡ golden flattened "
            "(NON prodotto; analogia PNT-0010)"
        )
    )
    ap.add_argument(
        "--quiet",
        action="store_true",
        help="solo codice di uscita",
    )
    ap.add_argument(
        "--senza-negativi",
        action="store_true",
        help="salta corpus negativo seed/ (solo positivo + fixture)",
    )
    args = ap.parse_args(argv)
    try:
        return run_verifica(
            verbose=not args.quiet,
            con_negativi=not args.senza_negativi,
        )
    except RuntimeError as exc:
        print(f"FAIL abbassa-host: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:
        # SeedError (e altri) dall’interprete host: superficie chiara.
        print(f"FAIL Seed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

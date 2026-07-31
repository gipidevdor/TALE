#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""genera-abbassa-fixture-embed.py — aggiorna blocchi Emetti*Canone in abbassa.seed.

Target:
  --talec              → EmettiSeedbcTalecCanone da talec.seedbc.bin
  --taleld-strutturato → EmettiSeedbcTaleldStrutturatoCanone da
                         taleld-strutturato.seedbc.bin

Rigenerare dopo i rispettivi --write dell’emit strutturato.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ABBASSA = ROOT / "src" / "seed" / "abbassa.seed"
PER_LINE = 16

TARGETS = {
    "talec": {
        "golden": ROOT / "src" / "seed" / "talec.seedbc.bin",
        "begin": "# BEGIN-EMETTI-TALEC-CANONE",
        "end": "# END-EMETTI-TALEC-CANONE",
        "proc": "EmettiSeedbcTalecCanone",
        "note": "talec.seedbc.bin; TalecExit42",
    },
    "taleld-strutturato": {
        "golden": ROOT / "src" / "seed" / "taleld-strutturato.seedbc.bin",
        "begin": "# BEGIN-EMETTI-TALELD-STRUTTURATO-CANONE",
        "end": "# END-EMETTI-TALELD-STRUTTURATO-CANONE",
        "proc": "EmettiSeedbcTaleldStrutturatoCanone",
        "note": "taleld-strutturato.seedbc.bin; TaleldExit42",
    },
}


def format_elenco(cfg: dict, data: bytes) -> str:
    begin, end, proc, note = cfg["begin"], cfg["end"], cfg["proc"], cfg["note"]
    lines: list[str] = [
        begin,
        f"# Sorgente: {note} ({len(data)} byte). GENERATO.",
        f"procedura {proc}() restituisce Elenco[Byte].",
        "  restituisce [",
    ]
    for i in range(0, len(data), PER_LINE):
        chunk = data[i : i + PER_LINE]
        nums = ", ".join(str(b) for b in chunk)
        if i + PER_LINE < len(data):
            lines.append(f"  {nums},")
        else:
            lines.append(f"  {nums}")
    lines.append("].")
    lines.append(end)
    return "\n".join(lines) + "\n"


def patch(cfg: dict, *, check: bool) -> int:
    golden: Path = cfg["golden"]
    begin, end = cfg["begin"], cfg["end"]
    if not golden.is_file():
        print(f"FAIL: manca {golden}", file=sys.stderr)
        return 2
    if not ABBASSA.is_file():
        print(f"FAIL: manca {ABBASSA}", file=sys.stderr)
        return 2
    data = golden.read_bytes()
    block = format_elenco(cfg, data)
    text = ABBASSA.read_text(encoding="utf-8")
    if begin not in text or end not in text:
        print(f"FAIL: marker {begin}/{end} assenti in abbassa.seed", file=sys.stderr)
        return 2
    before, rest = text.split(begin, 1)
    _, after = rest.split(end, 1)
    if after.startswith("\n"):
        after = after[1:]
    new_text = before + block + after
    if check:
        if text != new_text:
            print(
                f"FAIL: abbassa.seed {cfg['proc']} ≠ {golden.name}",
                file=sys.stderr,
            )
            return 1
        print(f"OK  abbassa.seed {cfg['proc']} ≡ {golden.name} ({len(data)} byte)")
        return 0
    ABBASSA.write_text(new_text, encoding="utf-8")
    print(f"aggiornato {ABBASSA} ({cfg['proc']}, {len(data)} byte)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--talec",
        action="store_true",
        help="aggiorna EmettiSeedbcTalecCanone",
    )
    ap.add_argument(
        "--taleld-strutturato",
        action="store_true",
        help="aggiorna EmettiSeedbcTaleldStrutturatoCanone",
    )
    ap.add_argument(
        "--check",
        action="store_true",
        help="verifica senza scrivere",
    )
    # Compat: script precedente senza flag = --talec
    ap.add_argument(
        "--all",
        action="store_true",
        help="aggiorna entrambi i blocchi",
    )
    args = ap.parse_args()
    keys: list[str] = []
    if args.all:
        keys = list(TARGETS)
    else:
        if args.talec:
            keys.append("talec")
        if args.taleld_strutturato:
            keys.append("taleld-strutturato")
        if not keys:
            # retrocompatibilità genera-abbassa-talec-fixture.py
            keys = ["talec"]
    err = 0
    for k in keys:
        rc = patch(TARGETS[k], check=args.check)
        if rc != 0:
            err = rc
    return err


if __name__ == "__main__":
    sys.exit(main())

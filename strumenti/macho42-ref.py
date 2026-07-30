#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
# SPDX-License-Identifier: BSD-3-Clause
"""Oracolo di riferimento per il payload exit-42 (PNT-0003 §5.5).

Non è taleld né taleas: serve solo a verificare i vettori golden e, in
sviluppo, a confrontare encoding. La catena produttiva resta proprietaria.
"""

from __future__ import annotations

import argparse
import pathlib
import sys

# Word little-endian in memoria (PNT-0003 §5.5)
EXIT42_WORDS = (0xD2800540, 0xD2800030, 0xD4001001)


def payload_bytes() -> bytes:
    return b"".join(w.to_bytes(4, "little") for w in EXIT42_WORDS)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "-o",
        "--output",
        type=pathlib.Path,
        help="Scrive i 12 byte CODICE su file (default: stdout binario)",
    )
    parser.add_argument(
        "--check",
        type=pathlib.Path,
        help="Confronta un file .bin/.hex con il vettore normativo",
    )
    args = parser.parse_args()
    expected = payload_bytes()

    if args.check is not None:
        data = args.check.read_bytes()
        if data == expected:
            print("OK  payload coincide con PNT-0003 §5.5", file=sys.stderr)
            return 0
        print("FAIL payload diverso dal vettore normativo", file=sys.stderr)
        print(f"  atteso: {expected.hex()}", file=sys.stderr)
        print(f"  letto:  {data.hex()}", file=sys.stderr)
        return 1

    if args.output is not None:
        args.output.write_bytes(expected)
        print(f"scritti {len(expected)} byte in {args.output}", file=sys.stderr)
        return 0

    sys.stdout.buffer.write(expected)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Compat: delega a genera-abbassa-fixture-embed.py --talec."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EMBED = ROOT / "genera-abbassa-fixture-embed.py"


def main() -> int:
    args = [sys.executable, str(EMBED), "--talec", *sys.argv[1:]]
    return subprocess.call(args)


if __name__ == "__main__":
    sys.exit(main())

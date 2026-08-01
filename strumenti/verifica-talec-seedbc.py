#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""verifica-talec-seedbc.py — F2b-7…F2b-11: emit strutturato ≡ golden commitati.

Oracolo host (PNT-0010 analogia): --talec / --talec-talo / fixture abbassa-*
devono riprodurre i .seedbc.bin senza scrivere. NON è seed-vm.
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EMIT = ROOT / "strumenti" / "seed-emit-strutturato.py"
EMBED = ROOT / "strumenti" / "genera-abbassa-fixture-embed.py"


def _load(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"impossibile caricare {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[path.stem] = mod
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    print("verifica-talec-seedbc — emit strutturato ≡ golden (F2b-7…11; ≠ VM)")
    em = _load(EMIT)
    err = 0

    want_talec = (ROOT / "src/seed/talec.seedbc.bin").read_bytes()
    got_talec = em.emit_talec(write=False, verbose=False)
    if len(got_talec) > 0x10000:
        print(
            f"FAIL: emit --talec {len(got_talec)} B > FILE_CAP 65536",
            file=sys.stderr,
        )
        err = 1
    elif got_talec != want_talec:
        print("FAIL: emit --talec ≠ talec.seedbc.bin", file=sys.stderr)
        err = 1
    else:
        print(f"OK  emit --talec ≡ talec.seedbc.bin ({len(want_talec)} byte)")

    want_talo = (ROOT / "src/seed/talec-talo.seedbc.bin").read_bytes()
    got_talo = em.emit_talec_talo(write=False, verbose=False)
    if len(got_talo) > 0x10000:
        print(
            f"FAIL: emit --talec-talo {len(got_talo)} B > FILE_CAP 65536",
            file=sys.stderr,
        )
        err = 1
    elif got_talo != want_talo:
        print("FAIL: emit --talec-talo ≠ talec-talo.seedbc.bin", file=sys.stderr)
        err = 1
    else:
        print(f"OK  emit --talec-talo ≡ talec-talo.seedbc.bin ({len(want_talo)} byte)")

    for nome, emetti in (
        ("talec-funzioni-e2e", em.emit_talec_funzioni_e2e),
        ("talec-funzioni-frontend", em.emit_talec_funzioni_frontend),
        ("talec-funzioni", em.emit_talec_funzioni),
        ("talec-funzioni-macho", em.emit_talec_funzioni_macho),
    ):
        want = (ROOT / f"src/seed/{nome}.seedbc.bin").read_bytes()
        got = emetti(write=False, verbose=False)
        if got != want or len(got) > 0x10000:
            print(f"FAIL: emit --{nome} ≠ golden o oltre FILE_CAP", file=sys.stderr)
            err = 1
        else:
            print(f"OK  emit --{nome} ≡ {nome}.seedbc.bin ({len(want)} byte)")

    r = subprocess.run(
        [sys.executable, str(EMBED), "--all", "--check"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if r.returncode != 0:
        print(r.stderr or r.stdout, file=sys.stderr)
        err = 1
    else:
        for line in (r.stdout or "").strip().splitlines():
            print(line)

    want_ab = (ROOT / "src/seed/abbassa-talec.seedbc.bin").read_bytes()
    got_ab = em.emit_abbassa_talec(write=False, verbose=False)
    if len(got_ab) > 0x10000:
        print(
            f"FAIL: emit --abbassa-talec {len(got_ab)} B > FILE_CAP 65536",
            file=sys.stderr,
        )
        err = 1
    elif got_ab != want_ab:
        print("FAIL: emit --abbassa-talec ≠ abbassa-talec.seedbc.bin", file=sys.stderr)
        err = 1
    else:
        print(
            f"OK  emit --abbassa-talec ≡ abbassa-talec.seedbc.bin ({len(want_ab)} byte)"
        )

    want_ts = (ROOT / "src/seed/taleld-strutturato.seedbc.bin").read_bytes()
    got_ts = em.emit_taleld_strutturato(write=False, verbose=False)
    if got_ts != want_ts:
        print(
            "FAIL: emit --taleld-strutturato ≠ taleld-strutturato.seedbc.bin",
            file=sys.stderr,
        )
        err = 1
    else:
        print(
            f"OK  emit --taleld-strutturato ≡ taleld-strutturato.seedbc.bin "
            f"({len(want_ts)} byte)"
        )

    want_ats = (ROOT / "src/seed/abbassa-taleld-strutturato.seedbc.bin").read_bytes()
    got_ats = em.emit_abbassa_taleld_strutturato(write=False, verbose=False)
    if got_ats != want_ats:
        print(
            "FAIL: emit --abbassa-taleld-strutturato ≠ "
            "abbassa-taleld-strutturato.seedbc.bin",
            file=sys.stderr,
        )
        err = 1
    else:
        print(
            f"OK  emit --abbassa-taleld-strutturato ≡ "
            f"abbassa-taleld-strutturato.seedbc.bin ({len(want_ats)} byte)"
        )

    if err:
        print("verifica-talec-seedbc FALLITA.", file=sys.stderr)
        return 1
    print("verifica-talec-seedbc OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""
prova-exit42-run.py — firma ad hoc + esecuzione exit 42 (Binario G / post–Onda C).

Prende un Mach-O **pre-firma** (golden o prodotto dell’interprete Seed Onda C),
lo copia sotto build/, applica firma ad hoc (`codesign -s -`) su Darwin arm64,
esegue e verifica stato di uscita 42. Stampa evidenze (hash, codesign, exit).

Questo script è un **oracolo/stadio di prova host** (PNT-0004 §5.8, SPEC-collegatore
Passo 8). **Non** è `taleld`, **non** è certificazione del traguardo ufficiale e
**non** abilita `.github/TOOLCHAIN_READY`.

Differenza rispetto a `make exit42-ref` / `macho42-ref.py`:
  - `exit42-ref` *genera* il Mach-O dall’oracolo Python e poi firma/esegue;
  - `prova-exit42-run` parte da un artefatto pre-firma già prodotto (golden o Seed)
    e documenta solo lo stadio firma → run.

Piattaforma: solo macOS Darwin + arm64. Altrove: SKIP con codice 0 (CI Linux).
"""

from __future__ import annotations

import argparse
import hashlib
import platform
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
GOLDEN_PRE = REPO / "docs" / "normativa" / "vettori" / "exit42.macho.pre.bin"
DEFAULT_OUT = REPO / "build" / "exit42-run"
MH_MAGIC_64 = 0xFEEDFACF


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def piattaforma_ok() -> tuple[bool, str]:
    if sys.platform != "darwin":
        return False, f"sys.platform={sys.platform!r} (atteso darwin)"
    machine = platform.machine().lower()
    if machine not in ("arm64", "aarch64"):
        return False, f"machine={machine!r} (atteso arm64)"
    return True, f"darwin {machine}"


def verifica_magic_macho(data: bytes) -> None:
    if len(data) < 4:
        raise SystemExit("FAIL: file troppo corto per Mach-O")
    magic = int.from_bytes(data[:4], "little")
    if magic != MH_MAGIC_64:
        raise SystemExit(
            f"FAIL: magic 0x{magic:08X} ≠ MH_MAGIC_64 0x{MH_MAGIC_64:08X}"
        )


def codesign_adhoc(path: Path) -> None:
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(path)],
        check=True,
        capture_output=True,
        text=True,
    )


def codesign_display(path: Path) -> str:
    proc = subprocess.run(
        ["codesign", "-dv", "--verbose=2", str(path)],
        check=False,
        capture_output=True,
        text=True,
    )
    # codesign -dv scrive su stderr
    return (proc.stderr or proc.stdout or "").strip()


def run_exe(path: Path) -> int:
    return subprocess.run([str(path)], check=False).returncode


def produci_da_onda_c(dest: Path) -> Path:
    """Esegue l’oracolo Seed; usa il golden (bit-identico all’uscita Seed)."""
    interp = REPO / "strumenti" / "seed-interprete.py"
    if not interp.is_file():
        raise SystemExit("FAIL: manca strumenti/seed-interprete.py (Onda C / PNT-0010)")
    rc = subprocess.run(
        [sys.executable, str(interp)],
        cwd=str(REPO),
        check=False,
    ).returncode
    if rc != 0:
        raise SystemExit(f"FAIL: seed-interprete uscito con {rc}")
    if not GOLDEN_PRE.is_file():
        raise SystemExit(f"FAIL: manca golden {GOLDEN_PRE}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(GOLDEN_PRE, dest)
    return dest


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=(
            "Firma ad hoc + run Mach-O pre-firma exit42 (oracolo; non taleld)."
        )
    )
    ap.add_argument(
        "--macho",
        type=Path,
        default=None,
        help=f"Mach-O pre-firma (default: {GOLDEN_PRE.relative_to(REPO)})",
    )
    ap.add_argument(
        "--from-onda-c",
        action="store_true",
        help="prima esegue seed-interprete (vs golden), poi firma/run sul golden",
    )
    ap.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT,
        help="copia eseguibile sotto build/ (default: build/exit42-run)",
    )
    ap.add_argument(
        "--skip-sign",
        action="store_true",
        help="non firmare (solo per debug; tipicamente fallisce su arm64)",
    )
    ap.add_argument(
        "--evidenza",
        type=Path,
        default=None,
        help="scrive un report testo (default: <out>.evidenza.txt)",
    )
    args = ap.parse_args(argv)

    ok, motivo = piattaforma_ok()
    if not ok:
        print(f"SKIP prova-exit42-run: richiede macOS Darwin arm64 ({motivo})")
        print("CI: usare if: runner.os == 'macOS' && runner.arch == 'ARM64'")
        return 0

    if args.from_onda_c and args.macho is not None:
        print("errore: --from-onda-c e --macho sono incompatibili", file=sys.stderr)
        return 1

    out: Path = args.out
    if not out.is_absolute():
        out = REPO / out

    if args.from_onda_c:
        src = produci_da_onda_c(out.with_suffix(out.suffix + ".pre.bin"))
        print("OK  Onda C: Mach-O Seed ≡ golden pre-firma")
    else:
        src = args.macho if args.macho is not None else GOLDEN_PRE
        if not src.is_absolute():
            src = REPO / src
        if not src.is_file():
            raise SystemExit(f"FAIL: Mach-O pre-firma assente: {src}")

    data = src.read_bytes()
    verifica_magic_macho(data)
    h_pre = hashlib.sha256(data).hexdigest()

    out.parent.mkdir(parents=True, exist_ok=True)
    if src.resolve() != out.resolve():
        shutil.copy2(src, out)
    mode = out.stat().st_mode
    out.chmod(mode | 0o111)

    signed = False
    codesign_info = "(non firmato)"
    if not args.skip_sign:
        try:
            codesign_adhoc(out)
            signed = True
            codesign_info = codesign_display(out)
        except subprocess.CalledProcessError as exc:
            print("FAIL codesign:", file=sys.stderr)
            print(exc.stderr or exc.stdout or str(exc), file=sys.stderr)
            return 1
        except FileNotFoundError:
            print("FAIL: comando codesign non trovato", file=sys.stderr)
            return 1

    h_post = sha256_file(out)
    size_pre = len(data)
    size_post = out.stat().st_size

    rc = run_exe(out)
    lines = [
        "evidenza prova-exit42-run (Binario G)",
        "classificazione: oracolo/stadio host — NON taleld — NON TOOLCHAIN_READY",
        f"piattaforma:    {motivo}",
        f"ingresso:       {src}",
        f"eseguibile:     {out}",
        f"sha256 pre:     {h_pre}",
        f"size pre:       {size_pre} byte",
        f"firmato ad hoc: {'sì' if signed else 'no'}",
        f"sha256 post:    {h_post}",
        f"size post:      {size_post} byte",
        "codesign -dv:",
        codesign_info,
        f"exit status:    {rc}",
        f"atteso:         42",
        f"esito:          {'OK' if rc == 42 else 'FAIL'}",
    ]
    report = "\n".join(lines) + "\n"
    print(report, end="")

    evidenza = args.evidenza
    if evidenza is None:
        evidenza = Path(str(out) + ".evidenza.txt")
    if not evidenza.is_absolute():
        evidenza = REPO / evidenza
    evidenza.parent.mkdir(parents=True, exist_ok=True)
    evidenza.write_text(report, encoding="utf-8")
    print(f"evidenza scritta: {evidenza}")

    if rc != 42:
        print(f"FALLITO: atteso exit 42, ottenuto {rc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

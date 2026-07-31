#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""
seed-lower.py — oracolo lower Seed → seedbc v1 (Onda D4 / SPEC-seed-lower).

Abbassa i moduli ufficiali `.seed` al layout **flattened** exit42 e confronta
byte-a-byte i golden `src/seed/*.seedbc.bin`.

NON è taleas. NON è taleld. NON abilita TOOLCHAIN_READY.
È un oracolo di riproducibilità (PNT-0005 §5.5; analogia seed-interprete.py /
PNT-0010), non il lower prodotto (Onda E).
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import re
import struct
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
SEED_DIR = ROOT / "src" / "seed"
VETTORI = ROOT / "docs" / "normativa" / "vettori"
NEGATIVI = VETTORI / "negativi" / "seed"
CATALOGO_NEG = NEGATIVI / "catalogo.yml"
INTERPRETE = ROOT / "strumenti" / "seed-interprete.py"

GOLDEN_TALEAS = SEED_DIR / "taleas.seedbc.bin"
GOLDEN_TALELD = SEED_DIR / "taleld.seedbc.bin"
SEED_TALEAS = SEED_DIR / "taleas.seed"
SEED_TALELD = SEED_DIR / "taleld.seed"

# Opcode seedbc v1 (seedbc-opcode.yml).
OP_PUSH_U8 = 0x01
OP_PUSH_U64 = 0x02
OP_PACK32 = 0x11
OP_CONCAT = 0x13
OP_ELENCO_VUOTO = 0x14
OP_DA_BYTE = 0x15
OP_MINORE = 0x32
OP_SALTO = 0x34
OP_SALTO_SE_ZERO = 0x35
OP_PIU = 0x40
OP_CARICA = 0x50
OP_DEPOSITA = 0x51
OP_HALT = 0xFE

MAGIC = b"SBCv"


class LowerError(Exception):
    """Errore deterministico del lower (nessun seedbc di successo)."""

    def __init__(self, codice: str, messaggio: str) -> None:
        self.codice = codice
        super().__init__(f"{codice}: {messaggio}")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _load_interprete() -> Any:
    spec = importlib.util.spec_from_file_location("seed_interprete", INTERPRETE)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"impossibile caricare {INTERPRETE}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["seed_interprete"] = mod
    spec.loader.exec_module(mod)
    return mod


# --- Lexer / controlli lessicali (PNT-0008 corpus negativo) ----------------


_WORD = re.compile(
    r"[A-Za-zÀ-ÖØ-öø-ÿ_][A-Za-zÀ-ÖØ-öø-ÿ0-9_]*",
    re.UNICODE,
)


def preflight_lessico(src: str) -> None:
    """Rifiuti lessicali deterministici prima del parser ospite."""
    i = 0
    line = 1
    col = 1
    n = len(src)

    def adv(k: int = 1) -> None:
        nonlocal i, line, col
        for _ in range(k):
            if i < n and src[i] == "\n":
                line += 1
                col = 1
            else:
                col += 1
            i += 1

    while i < n:
        ch = src[i]
        if ch == "#":
            while i < n and src[i] != "\n":
                adv()
            continue
        if ch.isspace():
            adv()
            continue
        if src.startswith("->", i):
            raise LowerError(
                "TALE-E-SEED-LEX-0002",
                f"token '->' vietato @ {line}:{col}",
            )
        if ch in ".;,:()[]=":
            adv()
            continue
        if ch.isdigit():
            while i < n and src[i].isdigit():
                adv()
            continue
        m = _WORD.match(src, i)
        if m:
            word = m.group(0)
            if word == "routine":
                raise LowerError(
                    "TALE-E-SEED-LEX-0001",
                    f"sinonimo vietato 'routine' @ {line}:{col}",
                )
            adv(len(word))
            continue
        raise LowerError(
            "TALE-E-SEEDLOW-0001",
            f"carattere non ammesso {ch!r} @ {line}:{col}",
        )


def _tipi_elenco_ammessi(prog: Any) -> None:
    """PNT-0008: unica composta Elenco[Byte]."""

    def check_tipo(t: str, dove: str) -> None:
        if t.startswith("Elenco[") and t != "Elenco[Byte]":
            raise LowerError(
                "TALE-E-SEED-SYN-0001",
                f"{dove}: tipo {t} fuori da Elenco[Byte]",
            )

    for name, r in prog.routines.items():
        check_tipo(r.ret_type, f"procedura {name}")
        for pname, ptype in r.params:
            check_tipo(ptype, f"parametro {pname} in {name}")
        for stmt in r.body:
            typ = getattr(stmt, "typ", None)
            if typ is not None:
                check_tipo(typ, f"sia in {name}")


def parse_seed_modulo(path: Path, si: Any) -> Any:
    text = path.read_text(encoding="utf-8")
    try:
        preflight_lessico(text)
    except LowerError:
        raise
    try:
        prog = si.load_seed(path)
    except si.SeedError as exc:
        msg = str(exc)
        if "atteso id 'allora'" in msg or "atteso 'allora'" in msg:
            raise LowerError("TALE-E-SEED-SYN-0002", msg) from exc
        if "atteso '.'" in msg:
            raise LowerError("TALE-E-SEED-SYN-0003", msg) from exc
        if "atteso id 'restituisce'" in msg and "->" in msg:
            raise LowerError("TALE-E-SEED-LEX-0002", msg) from exc
        if "atteso procedura" in msg and "routine" in msg:
            raise LowerError("TALE-E-SEED-LEX-0001", msg) from exc
        raise LowerError("TALE-E-SEEDLOW-0001", msg) from exc
    _tipi_elenco_ammessi(prog)
    return prog


# --- Emissione seedbc v1 (layout flattened, SPEC-seed-lower §5) ------------


class Emitter:
    def __init__(self) -> None:
        self.code = bytearray()

    def raw(self, *bs: int) -> None:
        self.code.extend(bs)

    def u8(self, op: int) -> None:
        self.code.append(op & 0xFF)

    def push_u8(self, v: int) -> None:
        self.u8(OP_PUSH_U8)
        self.u8(v & 0xFF)

    def push_u64(self, v: int) -> None:
        self.u8(OP_PUSH_U64)
        self.code.extend(struct.pack("<Q", v & 0xFFFFFFFFFFFFFFFF))

    def imm16(self, op: int, slot: int) -> None:
        self.u8(op)
        self.code.extend(struct.pack("<H", slot & 0xFFFF))

    def pack32_concat(self, word: int) -> None:
        self.push_u64(word & 0xFFFFFFFF)
        self.u8(OP_PACK32)
        self.u8(OP_CONCAT)

    def emit_zeri(
        self,
        n: int,
        *,
        salva_lista: bool,
        carica_dopo: bool,
    ) -> None:
        """Ciclo Zeri flattened (SPEC §5.2 / golden C2).

        salto_se_zero rel32 = +31; salto indietro rel32 = −43.
        """
        if salva_lista:
            self.imm16(OP_DEPOSITA, 0)
        self.push_u64(0)
        self.imm16(OP_DEPOSITA, 1)
        self.push_u64(n)
        self.imm16(OP_DEPOSITA, 2)
        # loop_head
        self.imm16(OP_CARICA, 1)
        self.imm16(OP_CARICA, 2)
        self.u8(OP_MINORE)
        self.u8(OP_SALTO_SE_ZERO)
        self.code.extend(struct.pack("<i", 31))
        self.imm16(OP_CARICA, 0)
        self.push_u8(0)
        self.u8(OP_DA_BYTE)
        self.u8(OP_CONCAT)
        self.imm16(OP_DEPOSITA, 0)
        self.imm16(OP_CARICA, 1)
        self.push_u64(1)
        self.u8(OP_PIU)
        self.imm16(OP_DEPOSITA, 1)
        self.u8(OP_SALTO)
        self.code.extend(struct.pack("<i", -43))
        if carica_dopo:
            self.imm16(OP_CARICA, 0)


def build_header(dimensione_codice: int) -> bytes:
    dimensione_file = 32 + dimensione_codice
    return struct.pack(
        "<4sHHI III Q",
        MAGIC,
        1,  # versione_formato
        1,  # ordine_byte
        0,  # riservato0
        32,  # offset_codice
        dimensione_codice,
        0,  # ingresso
        dimensione_file,
    )


def emit_taleas_flattened(talo: bytes) -> bytes:
    """SPEC-seed-lower §5.1: elenco_vuoto + (push_u8/da_byte/concat)×177 + halt."""
    if len(talo) != 177:
        raise LowerError(
            "TALE-E-SEEDLOW-0004",
            f"uscita TaleasExit42 attesa 177 byte, trovati {len(talo)}",
        )
    em = Emitter()
    em.u8(OP_ELENCO_VUOTO)
    for b in talo:
        em.push_u8(b)
        em.u8(OP_DA_BYTE)
        em.u8(OP_CONCAT)
    em.u8(OP_HALT)
    code = bytes(em.code)
    return build_header(len(code)) + code


def emit_taleld_flattened(macho: bytes) -> bytes:
    """SPEC-seed-lower §5.2: Pack32 stream + cicli Zeri + halt (golden C2)."""
    if len(macho) != 20480:
        raise LowerError(
            "TALE-E-SEEDLOW-0004",
            f"uscita Taleld attesa 20480 byte, trovati {len(macho)}",
        )
    # Layout: 600 byte testata+LC, Zeri(3496), 12 byte codice, Zeri(12276), Zeri(4096).
    if 600 + 3496 + 12 + 12276 + 4096 != 20480:
        raise RuntimeError("costanti layout taleld incoerenti")
    prefix = macho[:600]
    payload = macho[600 + 3496 : 600 + 3496 + 12]
    if any(b != 0 for b in macho[600 : 600 + 3496]):
        raise LowerError("TALE-E-SEEDLOW-0004", "padding 3496 non zero")
    if any(b != 0 for b in macho[600 + 3496 + 12 : 600 + 3496 + 12 + 12276]):
        raise LowerError("TALE-E-SEEDLOW-0004", "padding 12276 non zero")
    if any(b != 0 for b in macho[600 + 3496 + 12 + 12276 :]):
        raise LowerError("TALE-E-SEEDLOW-0004", "linkedit 4096 non zero")

    em = Emitter()
    em.u8(OP_ELENCO_VUOTO)
    for i in range(0, 600, 4):
        (w,) = struct.unpack_from("<I", prefix, i)
        em.pack32_concat(w)
    em.emit_zeri(3496, salva_lista=True, carica_dopo=True)
    for i in range(0, 12, 4):
        (w,) = struct.unpack_from("<I", payload, i)
        em.pack32_concat(w)
    # Secondo Zeri: in uscita salta al terzo senza `carica 0` (lista resta in slot 0).
    em.emit_zeri(12276, salva_lista=True, carica_dopo=False)
    em.emit_zeri(4096, salva_lista=False, carica_dopo=True)
    em.u8(OP_HALT)
    code = bytes(em.code)
    return build_header(len(code)) + code


def lower_taleas(si: Any) -> bytes:
    prog = parse_seed_modulo(SEED_TALEAS, si)
    if "TaleasExit42" not in prog.routines:
        raise LowerError(
            "TALE-E-SEEDLOW-0002",
            "manca punto d'ingresso TaleasExit42",
        )
    interp = si.Interpreter(prog)
    talo = si.elenco_to_bytes(interp.call("TaleasExit42", []))
    return emit_taleas_flattened(talo)


def lower_taleld(si: Any) -> bytes:
    prog = parse_seed_modulo(SEED_TALELD, si)
    if "Taleld" not in prog.routines or "TaloCanone" not in prog.routines:
        raise LowerError(
            "TALE-E-SEEDLOW-0002",
            "mancano Taleld e/o TaloCanone",
        )
    interp = si.Interpreter(prog)
    canone = interp.call("TaloCanone", [])
    macho = si.elenco_to_bytes(interp.call("Taleld", [canone]))
    return emit_taleld_flattened(macho)


def lower_path(path: Path, si: Any) -> bytes:
    """Lower di un singolo .seed (solo profili ufficiali exit42)."""
    name = path.name
    if name == "taleas.seed":
        return lower_taleas(si)
    if name == "taleld.seed":
        return lower_taleld(si)
    # Per corpus negativo / path generici: solo parse+controlli (nessuna emissione).
    parse_seed_modulo(path, si)
    raise LowerError(
        "TALE-E-SEEDLOW-0002",
        f"modulo {name} senza profilo flattened ufficiale",
    )


# --- Catalogo negativo -----------------------------------------------------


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


def verifica_negativi(si: Any, verbose: bool) -> int:
    if not CATALOGO_NEG.is_file():
        print(f"FAIL: manca {CATALOGO_NEG}", file=sys.stderr)
        return 1
    err = 0
    for item in _parse_catalogo(CATALOGO_NEG):
        fid = item.get("id", "?")
        fname = item.get("file", "")
        want = item.get("diagnosi", "")
        path = NEGATIVI / fname
        if not path.is_file():
            print(f"FAIL {fid}: manca {path}", file=sys.stderr)
            err = 1
            continue
        try:
            lower_path(path, si)
            print(
                f"FAIL {fid}: atteso rifiuto {want}, lower riuscito",
                file=sys.stderr,
            )
            err = 1
        except LowerError as exc:
            if exc.codice != want:
                print(
                    f"FAIL {fid}: diagnosi {exc.codice} ≠ {want} ({exc})",
                    file=sys.stderr,
                )
                err = 1
            elif verbose:
                print(f"OK  {fid}: rifiuto {exc.codice}")
    return err


def cmp_golden(got: bytes, golden: Path, label: str, verbose: bool) -> int:
    want = golden.read_bytes()
    hg = sha256_bytes(got)
    hw = sha256_bytes(want)
    if verbose:
        print(f"{label}: emesso {len(got)} byte sha256={hg}")
        print(f"{label}: golden {len(want)} byte sha256={hw}")
    if got != want:
        print(
            f"FAIL {label}: TALE-E-SEEDLOW-0007 uscita ≠ {golden.name}",
            file=sys.stderr,
        )
        # Primo offset diverso per diagnosi locale.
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
        print(f"OK  {label}: byte-identico a {golden.name}")
    return 0


def run_verifica(verbose: bool = True) -> int:
    if verbose:
        print(
            "seed-lower — oracolo Onda D4 "
            "(NON taleas/taleld; SPEC-seed-lower; PNT-0005)"
        )
    for p in (
        INTERPRETE,
        SEED_TALEAS,
        SEED_TALELD,
        GOLDEN_TALEAS,
        GOLDEN_TALELD,
        CATALOGO_NEG,
    ):
        if not p.is_file():
            print(f"FAIL: manca {p}", file=sys.stderr)
            return 2

    si = _load_interprete()
    err = 0

    try:
        out_a = lower_taleas(si)
    except LowerError as exc:
        print(f"FAIL taleas: {exc}", file=sys.stderr)
        return 1
    err |= cmp_golden(out_a, GOLDEN_TALEAS, "taleas", verbose)

    try:
        out_l = lower_taleld(si)
    except LowerError as exc:
        print(f"FAIL taleld: {exc}", file=sys.stderr)
        return 1
    err |= cmp_golden(out_l, GOLDEN_TALELD, "taleld", verbose)

    err |= verifica_negativi(si, verbose)

    if err == 0 and verbose:
        print("verifica-seed-lower OK (TOOLCHAIN_READY non attivato)")
    return err


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=(
            "Oracolo lower Seed→seedbc flattened exit42 "
            "(NON taleas/taleld; non abilita TOOLCHAIN_READY)"
        )
    )
    ap.add_argument(
        "--quiet",
        action="store_true",
        help="solo codice di uscita",
    )
    ap.add_argument(
        "--emit",
        type=Path,
        metavar="SEED",
        help="emetti seedbc su stdout (solo taleas.seed / taleld.seed)",
    )
    ap.add_argument(
        "--check-negativi",
        action="store_true",
        help="solo corpus negativo seed/",
    )
    args = ap.parse_args(argv)
    verbose = not args.quiet

    try:
        if args.check_negativi:
            if verbose:
                print("seed-lower — corpus negativo (NON taleas/taleld)")
            si = _load_interprete()
            return verifica_negativi(si, verbose)
        if args.emit is not None:
            si = _load_interprete()
            data = lower_path(args.emit, si)
            sys.stdout.buffer.write(data)
            return 0
        return run_verifica(verbose=verbose)
    except LowerError as exc:
        print(f"FAIL Seed lower: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""verifica-seedbc.py — valida header/opcode seedbc (formato).

NON esegue la VM. NON è taleas/taleld. Solo verifica di contenitore e lessico.
Riferimenti: docs/normativa/vettori/seedbc-v1.md, seedbc-opcode.yml (PNT-0007).

Comportamento sui binari:
  cerca *.seedbc.bin sotto src/seed/ (attesi taleas.seedbc.bin, taleld.seedbc.bin).
  Se nessuno è presente: esce 0 con messaggio di skip (layout C2 ancora vuoto).
  Se presenti: valida magia, versione, endian, offset/dimensioni, opcode conosciuti.
"""
from __future__ import annotations

import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OPCODE_YML = ROOT / "docs" / "normativa" / "vettori" / "seedbc-opcode.yml"
SEED_DIR = ROOT / "src" / "seed"

MAGIA = b"SBCv"  # 53 42 43 76
HEADER_SIZE = 32
VERSIONE_FORMATO = 1
ORDINE_BYTE_LE = 1

CLASSE_OPERANDI: dict[str, int] = {
    "nessuno": 0,
    "imm8": 1,
    "imm16": 2,
    "imm32": 4,
    "imm64": 8,
    "rel32": 4,
}

ERR = 0


def ok(msg: str) -> None:
    print(f"OK  {msg}")


def fail(msg: str) -> None:
    global ERR
    print(f"FAIL {msg}", file=sys.stderr)
    ERR = 1


def carica_opcode(path: Path) -> dict[int, str]:
    """Estrae id → classe da seedbc-opcode.yml (sottoinsieme YAML minimo)."""
    text = path.read_text(encoding="utf-8")
    if not re.search(r"^versione_opcode:\s*1\s*$", text, re.MULTILINE):
        raise ValueError("versione_opcode ≠ 1")
    if not re.search(r"^formato:\s*seedbc-v1\s*$", text, re.MULTILINE):
        raise ValueError("formato ≠ seedbc-v1")

    table: dict[int, str] = {}
    # Blocchi `- id: 0x..` seguiti da `classe:` nello stesso item.
    item_re = re.compile(
        r"^  - id:\s*(0x[0-9A-Fa-f]+)\s*$"
        r"(?:.*?\n)*?"
        r"^    classe:\s*(\S+)\s*$",
        re.MULTILINE,
    )
    for m in item_re.finditer(text):
        oid = int(m.group(1), 16)
        classe = m.group(2)
        if classe not in CLASSE_OPERANDI:
            raise ValueError(f"classe sconosciuta per id {oid:#x}: {classe!r}")
        if oid in table:
            raise ValueError(f"id duplicato {oid:#x}")
        table[oid] = classe
    if not table:
        raise ValueError("nessun opcode in tabella")
    return table


def verifica_header(data: bytes, rel: str) -> tuple[int, int, int] | None:
    """Valida IntestazioneSeedbc. Restituisce (offset_codice, dim_codice, ingresso)."""
    if len(data) < HEADER_SIZE:
        fail(f"{rel}: TALE-E-SEEDBC-0004 file troppo corto ({len(data)} < {HEADER_SIZE})")
        return None

    magia = data[0:4]
    if magia != MAGIA:
        fail(f"{rel}: TALE-E-SEEDBC-0001 magia {magia!r} ≠ {MAGIA!r}")
        return None

    versione, ordine = struct.unpack_from("<HH", data, 4)
    if versione != VERSIONE_FORMATO:
        fail(
            f"{rel}: TALE-E-SEEDBC-0002 versione_formato={versione} "
            f"≠ {VERSIONE_FORMATO}"
        )
        return None
    riservato0 = struct.unpack_from("<I", data, 8)[0]
    if ordine != ORDINE_BYTE_LE or riservato0 != 0:
        fail(
            f"{rel}: TALE-E-SEEDBC-0003 ordine_byte={ordine} "
            f"riservato0={riservato0} (atteso LE=1, riservato0=0)"
        )
        return None

    offset_codice, dim_codice, ingresso = struct.unpack_from("<III", data, 12)
    dim_file = struct.unpack_from("<Q", data, 24)[0]

    if dim_file != len(data):
        fail(
            f"{rel}: TALE-E-SEEDBC-0004 dimensione_file={dim_file} "
            f"≠ lunghezza reale {len(data)}"
        )
        return None
    if offset_codice < HEADER_SIZE or offset_codice % 8 != 0:
        fail(
            f"{rel}: TALE-E-SEEDBC-0004 offset_codice={offset_codice} "
            f"(≥ {HEADER_SIZE}, multiplo di 8)"
        )
        return None
    if offset_codice + dim_codice > dim_file:
        fail(
            f"{rel}: TALE-E-SEEDBC-0004 offset_codice+dimensione_codice "
            f"({offset_codice}+{dim_codice}) > dimensione_file={dim_file}"
        )
        return None
    if dim_codice == 0:
        if ingresso != 0:
            fail(f"{rel}: TALE-E-SEEDBC-0005 ingresso={ingresso} con codice vuoto")
            return None
    elif ingresso >= dim_codice:
        fail(
            f"{rel}: TALE-E-SEEDBC-0005 ingresso={ingresso} "
            f"≥ dimensione_codice={dim_codice}"
        )
        return None

    pad = data[HEADER_SIZE:offset_codice]
    if any(b != 0 for b in pad):
        fail(f"{rel}: TALE-E-SEEDBC-0006 padding non nullo tra header e codice")
        return None

    ok(
        f"{rel}: header SBCv v{versione} LE "
        f"offset_codice={offset_codice} dim_codice={dim_codice} "
        f"ingresso={ingresso} dim_file={dim_file}"
    )
    return offset_codice, dim_codice, ingresso


def verifica_codice(
    data: bytes,
    rel: str,
    offset_codice: int,
    dim_codice: int,
    ingresso: int,
    opcode_table: dict[int, str],
) -> None:
    """Cammina la SezioneCodice: opcode noti e operando completi. Non esegue."""
    if dim_codice == 0:
        ok(f"{rel}: SezioneCodice vuota")
        return

    code = data[offset_codice : offset_codice + dim_codice]
    starts: list[int] = []
    i = 0
    n_insn = 0
    while i < len(code):
        starts.append(i)
        oid = code[i]
        i += 1
        classe = opcode_table.get(oid)
        if classe is None:
            fail(f"{rel}: opcode sconosciuto 0x{oid:02X} @ codice+{starts[-1]}")
            return
        op_len = CLASSE_OPERANDI[classe]
        if i + op_len > len(code):
            fail(
                f"{rel}: stream troncato per 0x{oid:02X}/{classe} "
                f"@ codice+{starts[-1]} (servono {op_len} byte operando)"
            )
            return
        i += op_len
        n_insn += 1

    if ingresso not in starts:
        fail(
            f"{rel}: TALE-E-SEEDBC-0005 ingresso={ingresso} "
            f"non allineato a inizio istruzione"
        )
        return

    ok(f"{rel}: {n_insn} istruzioni, opcode noti, ingresso allineato")


def verifica_binario(path: Path, opcode_table: dict[int, str]) -> None:
    rel = str(path.relative_to(ROOT))
    try:
        data = path.read_bytes()
    except OSError as exc:
        fail(f"{rel}: lettura fallita: {exc}")
        return
    hdr = verifica_header(data, rel)
    if hdr is None:
        return
    offset_codice, dim_codice, ingresso = hdr
    verifica_codice(data, rel, offset_codice, dim_codice, ingresso, opcode_table)


def raccogli_seedbc() -> list[Path]:
    if not SEED_DIR.is_dir():
        return []
    return sorted(SEED_DIR.rglob("*.seedbc.bin"))


def main() -> int:
    print("== TALE: verifica formato seedbc (seedbc-v1 / PNT-0007) ==", flush=True)
    print("(non esegue VM; non è taleas/taleld)", flush=True)

    if not OPCODE_YML.is_file():
        fail(f"manca {OPCODE_YML}")
        return 1

    try:
        opcode_table = carica_opcode(OPCODE_YML)
    except (OSError, ValueError) as exc:
        fail(f"seedbc-opcode.yml: {exc}")
        return 1

    ok(f"seedbc-opcode.yml: {len(opcode_table)} opcode (versione_opcode=1)")

    bins = raccogli_seedbc()
    if not bins:
        ok(
            "nessun *.seedbc.bin sotto src/seed/ "
            "(taleas/taleld ancora assenti — skip, exit 0)"
        )
        print()
        print("verifica-seedbc OK (skip binari).")
        return 0

    for path in bins:
        verifica_binario(path, opcode_table)

    print()
    if ERR:
        print("verifica-seedbc FALLITA.", file=sys.stderr)
        return 1
    print("verifica-seedbc OK.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

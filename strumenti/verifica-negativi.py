#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""verifica-negativi.py — corpus negativo deve essere rifiutato (NON taleas/taleld).

Legge docs/normativa/vettori/negativi/catalogo.yml:
  - A64: decode catalogo minimo → diagnosi TALE-E-A64-*;
  - TALO: riusa valida_talo (verifica-talo.py) → TALE-E-TALO-* (allineato a
    talo/manifesto.yml, PNT-0002 §7);
  - Mach-O pre-firma: magic / __text / entryoff / LC_MAIN / sizeofcmds vs golden.

Oracolo macho42-ref.py ≠ taleld (PNT-0005). Nessun TOOLCHAIN_READY richiesto.
"""
from __future__ import annotations

import importlib.util
import re
import struct
import sys
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent.parent
NEG = ROOT / "docs" / "normativa" / "vettori" / "negativi"
CAT_PATH = NEG / "catalogo.yml"
A64_CAT = ROOT / "docs" / "normativa" / "vettori" / "catalogo-a64-minimo.yml"
VERIFICA_TALO = ROOT / "strumenti" / "verifica-talo.py"

MH_MAGIC_64 = 0xFEEDFACF
LC_MAIN = 0x80000000 | 0x28
TEXT_FILEOFF = 0x1000
PAYLOAD = bytes.fromhex("400580D2300080D2011000D4")

ERR = 0


def ok(msg: str) -> None:
    print(f"OK  {msg}")


def fail(msg: str) -> None:
    global ERR
    print(f"FAIL {msg}", file=sys.stderr)
    ERR = 1


def _yaml_scalar(s: str):
    if not s:
        return ""
    if (s.startswith('"') and s.endswith('"')) or (s.startswith("'") and s.endswith("'")):
        return s[1:-1]
    if s.startswith("0x") or s.startswith("0X"):
        return int(s, 16)
    try:
        return int(s)
    except ValueError:
        return s


def _parse_simple_yaml_list(text: str, key: str) -> list[dict]:
    items: list[dict] = []
    m = re.search(rf"(?m)^{re.escape(key)}:\s*\n(.*?)(?=\n[a-zA-Z_]|\Z)", text, re.S)
    if not m:
        return items
    block = m.group(1)
    cur: dict | None = None
    for line in block.splitlines():
        if re.match(r"^  - ", line):
            if cur:
                items.append(cur)
            cur = {}
            rest = line[4:].strip()
            if rest and ":" in rest:
                k, _, v = rest.partition(":")
                cur[k.strip()] = _yaml_scalar(v.strip())
        elif cur is not None and re.match(r"^    \S", line):
            k, _, v = line.strip().partition(":")
            cur[k.strip()] = _yaml_scalar(v.strip())
    if cur:
        items.append(cur)
    return items


def _load_a64_forms() -> tuple[list[str], list[dict]]:
    text = A64_CAT.read_text(encoding="utf-8")
    ordine: list[str] = []
    m = re.search(r"(?m)^ordine_match:\s*\n((?:  - .+\n)+)", text)
    if m:
        for line in m.group(1).splitlines():
            mm = re.match(r"  - (\S+)", line)
            if mm:
                ordine.append(mm.group(1))
    forms = []
    for fm in re.finditer(
        r"(?m)^  - id: (\S+)\n(.*?)(?=\n  - id: |\nvettori_negativi_globali:|\nvettori_golden:|\Z)",
        text,
        re.S,
    ):
        body = fm.group(2)
        mask_m = re.search(r"mask:\s*(0x[0-9A-Fa-f]+)", body)
        value_m = re.search(r"value:\s*(0x[0-9A-Fa-f]+)", body)
        if not mask_m or not value_m:
            continue
        form = {
            "id": fm.group(1),
            "mask": int(mask_m.group(1), 16),
            "value": int(value_m.group(1), 16),
            "campi_valori": {},
            "decode_fields": [],
        }
        for cm in re.finditer(r"\{ nome: (\w+),[^}]*valori: \[([^\]]+)\]", body):
            form["campi_valori"][cm.group(1)] = {
                int(x.strip()) for x in cm.group(2).split(",") if x.strip()
            }
        for dm in re.finditer(r"^\s{6}(\w+):\s*\"([^\"]+)\"", body, re.M):
            form["decode_fields"].append((dm.group(1), dm.group(2)))
        forms.append(form)
    return ordine, forms


def _eval_extract(expr: str, word: int) -> int:
    return int(eval(expr.replace("word", str(word)), {"__builtins__": {}}, {}))  # noqa: S307


def decode_a64(word: int, ordine: list[str], forms: list[dict]) -> str | None:
    by_id = {f["id"]: f for f in forms}
    for fid in ordine:
        f = by_id.get(fid)
        if not f or (word & f["mask"]) != f["value"]:
            continue
        fields = {n: _eval_extract(e, word) for n, e in f["decode_fields"]}
        for nome, ammessi in f["campi_valori"].items():
            if nome in fields and fields[nome] not in ammessi:
                return "TALE-E-A64-0002"
        return None
    return "TALE-E-A64-0001"


def _load_valida_talo() -> Callable[..., Any]:
    """Carica valida_talo da verifica-talo.py (stesso oracolo Binario B)."""
    spec = importlib.util.spec_from_file_location("verifica_talo", VERIFICA_TALO)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"impossibile caricare {VERIFICA_TALO}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["verifica_talo"] = mod
    spec.loader.exec_module(mod)
    return mod.valida_talo


def talo_rifiuto(data: bytes, valida_talo: Callable[..., Any]) -> str | None:
    """None se strutturalmente accettabile; altrimenti codice diagnosi PNT-0002."""
    esito = valida_talo(data, richiede_inizio=True)
    if esito.ok:
        return None
    return esito.codice


def macho_pre_rifiuto(data: bytes) -> str | None:
    if len(data) < TEXT_FILEOFF + len(PAYLOAD):
        return "troppo-corto"
    if struct.unpack_from("<I", data, 0)[0] != MH_MAGIC_64:
        return "magic"
    if data[TEXT_FILEOFF : TEXT_FILEOFF + len(PAYLOAD)] != PAYLOAD:
        return "text"
    ncmds, sizeofcmds = struct.unpack_from("<II", data, 16)
    off, end = 32, 32 + sizeofcmds
    if end > len(data):
        return "sizeofcmds"
    entryoff = None
    for _ in range(ncmds):
        if off + 8 > end:
            return "cmds-troncati"
        cmd, cmdsize = struct.unpack_from("<II", data, off)
        if cmdsize < 8 or off + cmdsize > end:
            return "cmdsize"
        if cmd == LC_MAIN and cmdsize >= 24:
            entryoff = struct.unpack_from("<Q", data, off + 8)[0]
        off += cmdsize
    if entryoff is None:
        return "no-lc-main"
    if entryoff != TEXT_FILEOFF:
        return "entryoff"
    return None


def main() -> int:
    print("== TALE: verifica corpus negativo ==")
    print("Nota: oracolo macho42-ref ≠ taleld; questo script ≠ taleas/taleld.\n")

    if not CAT_PATH.is_file() or not A64_CAT.is_file():
        fail("manca catalogo negativo o catalogo-a64-minimo.yml")
        return 1

    if not VERIFICA_TALO.is_file():
        fail(f"manca {VERIFICA_TALO}")
        return 1
    valida_talo = _load_valida_talo()

    cat = CAT_PATH.read_text(encoding="utf-8")
    ordine, forms = _load_a64_forms()
    if not forms:
        fail("nessuna forma A64 caricata")
        return 1

    a64 = _parse_simple_yaml_list(cat, "a64")
    talo = _parse_simple_yaml_list(cat, "talo")
    macho = _parse_simple_yaml_list(cat, "macho_pre")
    # PNT-0002 §7: ≥ 10 TALO; catalogo allineato a talo/manifesto.yml (16).
    if len(a64) < 1 or len(talo) < 10 or len(macho) < 1:
        fail(f"catalogo incompleto a64={len(a64)} talo={len(talo)} macho={len(macho)}")
        return 1

    print("-- A64 rifiutati --")
    for e in a64:
        path = NEG / e["file"]
        if not path.is_file() or len(path.read_bytes()) != 4:
            fail(f"{e['id']}: file assente o non 4 byte")
            continue
        word = struct.unpack("<I", path.read_bytes())[0]
        if word != int(e["word_be"]):
            fail(f"{e['id']}: 0x{word:08X} ≠ 0x{int(e['word_be']):08X}")
            continue
        diag = decode_a64(word, ordine, forms)
        attesa = e.get("diagnosi", "TALE-E-A64-0001")
        if diag is None:
            fail(f"{e['id']}: accettata (atteso {attesa})")
        elif diag != attesa:
            fail(f"{e['id']}: {diag} ≠ {attesa}")
        else:
            ok(f"{e['id']} rifiutato ({diag})")

    print("-- TALO malformati --")
    for e in talo:
        path = NEG / e["file"]
        if not path.is_file():
            fail(f"manca {path}")
            continue
        diag = talo_rifiuto(path.read_bytes(), valida_talo)
        attesa = e.get("diagnosi", "")
        if diag is None:
            fail(f"{e['id']}: accettato (atteso {attesa})")
        elif attesa and diag != attesa:
            fail(f"{e['id']}: {diag} ≠ {attesa}")
        else:
            ok(f"{e['id']} rifiutato ({diag})")

    print("-- Mach-O pre-firma invalidi --")
    for e in macho:
        path = NEG / e["file"]
        if not path.is_file():
            fail(f"manca {path}")
            continue
        motivo = macho_pre_rifiuto(path.read_bytes())
        if motivo is None:
            fail(f"{e['id']}: passato controlli golden")
        else:
            ok(f"{e['id']} rifiutato ({motivo})")

    print("-- Sanity golden positivi --")
    g_talo = ROOT / "docs" / "normativa" / "vettori" / "exit42.talo.bin"
    g_macho = ROOT / "docs" / "normativa" / "vettori" / "exit42.macho.pre.bin"
    if talo_rifiuto(g_talo.read_bytes(), valida_talo) is not None:
        fail("golden TALO rifiutato (bug)")
    else:
        ok("golden TALO accettato")
    if macho_pre_rifiuto(g_macho.read_bytes()) is not None:
        fail("golden Mach-O pre rifiutato (bug)")
    else:
        ok("golden Mach-O pre accettato")
    for w in (0xD2800540, 0xD2800030, 0xD4001001):
        if decode_a64(w, ordine, forms) is not None:
            fail(f"golden word 0x{w:08X} rifiutata")
        else:
            ok(f"golden word 0x{w:08X} accettata")

    print()
    if ERR:
        print("verifica-negativi FALLITA.", file=sys.stderr)
        return 1
    print("verifica-negativi OK.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

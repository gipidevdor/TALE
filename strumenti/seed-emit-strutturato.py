#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""seed-emit-strutturato.py — oracolo host: .seed → seedbc v1 strutturato (PNT-0012).

Default: abbassa* (taleas/taleld). Include gli ingressi separati di ``talec``
e del backend funzioni candidato PNT-0318.
"""
from __future__ import annotations
import argparse, importlib.util, struct, sys
from pathlib import Path
from typing import Any
ROOT = Path(__file__).resolve().parent.parent
INTERPRETE = ROOT / "strumenti" / "seed-interprete.py"
SEED_ABBASSA = ROOT / "src" / "seed" / "abbassa.seed"
OUT_BIN = ROOT / "src" / "seed" / "abbassa.seedbc.bin"
OUT_HEX = ROOT / "src" / "seed" / "abbassa.seedbc.hex"
OUT_BIN_TALELD = ROOT / "src" / "seed" / "abbassa-taleld.seedbc.bin"
OUT_HEX_TALELD = ROOT / "src" / "seed" / "abbassa-taleld.seedbc.hex"
OP_PUSH_U8, OP_PUSH_U64 = 0x01, 0x02
OP_CONCAT, OP_ELENCO_VUOTO, OP_DA_BYTE, OP_INDICE = 0x13, 0x14, 0x15, 0x16
OP_CALL, OP_RET = 0x20, 0x21
OP_UGUALE, OP_DIVERSO, OP_MINORE, OP_MAGGIORE = 0x30, 0x31, 0x32, 0x33
OP_SALTO, OP_SALTO_SE_ZERO = 0x34, 0x35
OP_PIU, OP_MENO, OP_PER, OP_DIVISO = 0x40, 0x41, 0x42, 0x43
OP_CARICA, OP_DEPOSITA, OP_HALT = 0x50, 0x51, 0xFE
BINOPS_NAT = {"più": OP_PIU, "meno": OP_MENO, "per": OP_PER, "diviso": OP_DIVISO,
              "uguale": OP_UGUALE, "diverso": OP_DIVERSO, "minore": OP_MINORE, "maggiore": OP_MAGGIORE}

def _load_interprete() -> Any:
    spec = importlib.util.spec_from_file_location("seed_interprete", INTERPRETE)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["seed_interprete"] = mod
    spec.loader.exec_module(mod)
    return mod

def _is_elenco_type(typ: str) -> bool:
    return typ.startswith("Elenco[")

class StructuredEmitter:
    def __init__(self, si: Any, prog: Any) -> None:
        self.si, self.prog = si, prog
        self.code = bytearray()
        self.entries: dict[str, int] = {}
        self._call_patches: list[tuple[int, str]] = []
        self.ret_types = {n: r.ret_type for n, r in prog.routines.items()}
    def pos(self) -> int: return len(self.code)
    def raw(self, *bs: int) -> None: self.code.extend(b & 0xFF for b in bs)
    def push_nat(self, v: int) -> None:
        v &= 0xFFFFFFFFFFFFFFFF
        if v <= 0xFF: self.raw(OP_PUSH_U8, v)
        else:
            self.raw(OP_PUSH_U64); self.code.extend(struct.pack("<Q", v))
    def carica(self, slot: int) -> None:
        self.raw(OP_CARICA); self.code.extend(struct.pack("<H", slot & 0xFFFF))
    def deposita(self, slot: int) -> None:
        self.raw(OP_DEPOSITA); self.code.extend(struct.pack("<H", slot & 0xFFFF))
    def call_named(self, name: str) -> None:
        off = self.pos(); self.raw(OP_CALL); self.code.extend(b"\x00\x00\x00\x00")
        self._call_patches.append((off, name))
    def salto_placeholder(self, op: int) -> int:
        off = self.pos(); self.raw(op); self.code.extend(b"\x00\x00\x00\x00"); return off
    def patch_rel(self, op_off: int, dest: int) -> None:
        struct.pack_into("<i", self.code, op_off + 1, dest - (op_off + 5))
    def patch_calls(self) -> None:
        for op_off, name in self._call_patches:
            if name not in self.entries: raise RuntimeError(f"call assente: {name}")
            self.patch_rel(op_off, self.entries[name])
    def collect_slots(self, routine: Any) -> dict[str, int]:
        slots = {n: i for i, (n, _) in enumerate(routine.params)}
        next_slot = len(routine.params)
        def walk(node: Any) -> None:
            nonlocal next_slot
            if isinstance(node, self.si.Sia):
                if node.name not in slots:
                    slots[node.name] = next_slot; next_slot += 1
                walk(node.expr); return
            if isinstance(node, self.si.Restituisce): walk(node.expr); return
            if isinstance(node, self.si.Se):
                walk(node.cond); walk(node.then); walk(node.altrimenti); return
            if isinstance(node, self.si.Mentre):
                walk(node.cond)
                for s in node.body: walk(s)
                return
            if isinstance(node, self.si.Call):
                for a in node.args: walk(a); return
            if isinstance(node, self.si.ListLit):
                for e in node.elems: walk(e); return
            if isinstance(node, self.si.Index):
                walk(node.base); walk(node.index); return
            if isinstance(node, self.si.BinOp):
                walk(node.left); walk(node.right); return
        for st in routine.body: walk(st)
        if next_slot > 64: raise RuntimeError(f"troppi slot in {routine.name}")
        return slots
    def param_types(self, routine: Any) -> dict[str, str]:
        return {n: t for n, t in routine.params}
    def expr_type(self, expr: Any, types: dict[str, str]) -> str:
        if isinstance(expr, self.si.LitNum): return "Naturale64"
        if isinstance(expr, self.si.Name): return types.get(expr.name, "Naturale64")
        if isinstance(expr, self.si.ListLit): return "Elenco[Byte]"
        if isinstance(expr, self.si.Index): return "Naturale64"
        if isinstance(expr, self.si.Call): return self.ret_types.get(expr.name, "Naturale64")
        if isinstance(expr, self.si.BinOp) and expr.op == "più":
            if _is_elenco_type(self.expr_type(expr.left, types)) or _is_elenco_type(self.expr_type(expr.right, types)):
                return "Elenco[Byte]"
        return "Naturale64"
    def emit_expr(self, expr: Any, slots: dict[str, int], types: dict[str, str]) -> None:
        if isinstance(expr, self.si.LitNum): self.push_nat(expr.value); return
        if isinstance(expr, self.si.Name): self.carica(slots[expr.name]); return
        if isinstance(expr, self.si.ListLit):
            self.raw(OP_ELENCO_VUOTO)
            for e in expr.elems:
                self.emit_expr(e, slots, types); self.raw(OP_DA_BYTE); self.raw(OP_CONCAT)
            return
        if isinstance(expr, self.si.Index):
            self.emit_expr(expr.base, slots, types); self.emit_expr(expr.index, slots, types); self.raw(OP_INDICE); return
        if isinstance(expr, self.si.Call):
            for a in expr.args: self.emit_expr(a, slots, types)
            self.call_named(expr.name); return
        if isinstance(expr, self.si.BinOp):
            if expr.op == "più" and (_is_elenco_type(self.expr_type(expr.left, types)) or _is_elenco_type(self.expr_type(expr.right, types))):
                self.emit_expr(expr.left, slots, types); self.emit_expr(expr.right, slots, types); self.raw(OP_CONCAT); return
            op = BINOPS_NAT.get(expr.op)
            if op is None: raise RuntimeError(f"op: {expr.op}")
            self.emit_expr(expr.left, slots, types); self.emit_expr(expr.right, slots, types); self.raw(op); return
        raise RuntimeError(type(expr).__name__)
    def emit_stmt(self, st: Any, slots: dict[str, int], types: dict[str, str]) -> None:
        if isinstance(st, self.si.Sia):
            self.emit_expr(st.expr, slots, types); self.deposita(slots[st.name]); types[st.name] = st.typ; return
        if isinstance(st, self.si.Restituisce):
            self.emit_expr(st.expr, slots, types); self.raw(OP_RET); return
        if isinstance(st, self.si.Se):
            self.emit_expr(st.cond, slots, types)
            jz = self.salto_placeholder(OP_SALTO_SE_ZERO)
            self.emit_stmt(st.then, slots, types)
            jmp_end = self.salto_placeholder(OP_SALTO)
            else_pos = self.pos(); self.patch_rel(jz, else_pos)
            self.emit_stmt(st.altrimenti, slots, types)
            self.patch_rel(jmp_end, self.pos()); return
        if isinstance(st, self.si.Mentre):
            head = self.pos()
            self.emit_expr(st.cond, slots, types)
            jz = self.salto_placeholder(OP_SALTO_SE_ZERO)
            for s in st.body: self.emit_stmt(s, slots, types)
            back = self.salto_placeholder(OP_SALTO); self.patch_rel(back, head)
            self.patch_rel(jz, self.pos()); return
        raise RuntimeError(type(st).__name__)
    def collect_calls(self, routine: Any) -> list[str]:
        found: list[str] = []

        def walk(node: Any) -> None:
            if isinstance(node, self.si.Sia):
                walk(node.expr)
                return
            if isinstance(node, self.si.Restituisce):
                walk(node.expr)
                return
            if isinstance(node, self.si.Se):
                walk(node.cond)
                walk(node.then)
                walk(node.altrimenti)
                return
            if isinstance(node, self.si.Mentre):
                walk(node.cond)
                for s in node.body:
                    walk(s)
                return
            if isinstance(node, self.si.Call):
                found.append(node.name)
                for a in node.args:
                    walk(a)
                return
            if isinstance(node, self.si.ListLit):
                for e in node.elems:
                    walk(e)
                return
            if isinstance(node, self.si.Index):
                walk(node.base)
                walk(node.index)
                return
            if isinstance(node, self.si.BinOp):
                walk(node.left)
                walk(node.right)
                return

        for st in routine.body:
            walk(st)
        return found

    def reachable_routines(self, ingresso: str) -> list[str]:
        """Chiusura delle procedure raggiungibili da ingresso (F2b-8)."""
        if ingresso not in self.prog.routines:
            raise RuntimeError(f"ingresso assente: {ingresso}")
        ordered: list[str] = []
        seen: set[str] = set()
        stack = [ingresso]
        while stack:
            name = stack.pop()
            if name in seen:
                continue
            if name not in self.prog.routines:
                raise RuntimeError(f"call assente: {name}")
            seen.add(name)
            ordered.append(name)
            for callees in self.collect_calls(self.prog.routines[name]):
                if callees not in seen:
                    stack.append(callees)
        return ordered

    def emit_routine(self, name: str) -> None:
        routine = self.prog.routines[name]
        self.entries[name] = self.pos()
        slots = self.collect_slots(routine); types = self.param_types(routine)
        for i in range(len(routine.params) - 1, -1, -1): self.deposita(i)
        for st in routine.body: self.emit_stmt(st, slots, types)
    def build_entry(self, ingresso: str) -> bytes:
        self.code = bytearray()
        self.entries = {}
        self._call_patches = []
        self.entries["_ingresso"] = 0
        self.call_named(ingresso)
        self.raw(OP_HALT)
        for name in self.reachable_routines(ingresso):
            self.emit_routine(name)
        self.patch_calls()
        dim = len(self.code)
        header = struct.pack("<4sHHI III Q", b"SBCv", 1, 1, 0, 32, dim, 0, 32 + dim)
        return header + bytes(self.code)

    def build_abbassa(self, ingresso: str = "AbbassaFixture") -> bytes:
        return self.build_entry(ingresso)

def bytes_to_hex_tipografico(data: bytes, width: int = 16) -> str:
    return "\n".join(" ".join(f"{b:02x}" for b in data[i:i+width]) for i in range(0, len(data), width)) + "\n"

def emit_abbassa(*, write: bool, verbose: bool) -> bytes:
    si = _load_interprete()
    prog = si.load_seed(SEED_ABBASSA)
    for need in ("AbbassaFixture", "AbbassaFixtureTaleld", "AbbassaFixtureTalec"):
        if need not in prog.routines:
            raise RuntimeError(f"manca {need}")
    em = StructuredEmitter(si, prog)
    blob = em.build_abbassa("AbbassaFixture")
    em_t = StructuredEmitter(si, prog)
    blob_t = em_t.build_abbassa("AbbassaFixtureTaleld")
    if verbose:
        print(
            f"abbassa.seedbc strutturato: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso=AbbassaFixture"
        )
        print(
            f"abbassa-taleld.seedbc strutturato: {len(blob_t)} byte; "
            f"procs={len(em_t.entries)} ingresso=AbbassaFixtureTaleld"
        )
    if len(blob) > 0x10000 or len(blob_t) > 0x10000:
        raise RuntimeError("oltre FILE_CAP")
    if write:
        OUT_BIN.write_bytes(blob)
        OUT_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
        OUT_BIN_TALELD.write_bytes(blob_t)
        OUT_HEX_TALELD.write_text(
            bytes_to_hex_tipografico(blob_t), encoding="utf-8"
        )
        if verbose:
            print(f"scritto {OUT_BIN}")
            print(f"scritto {OUT_HEX}")
            print(f"scritto {OUT_BIN_TALELD}")
            print(f"scritto {OUT_HEX_TALELD}")
    return blob

SEED_TALEC = ROOT / "src" / "seed" / "talec.seed"
OUT_TALEC_BIN = ROOT / "src" / "seed" / "talec.seedbc.bin"
OUT_TALEC_HEX = ROOT / "src" / "seed" / "talec.seedbc.hex"
OUT_TALEC_TALO_BIN = ROOT / "src" / "seed" / "talec-talo.seedbc.bin"
OUT_TALEC_TALO_HEX = ROOT / "src" / "seed" / "talec-talo.seedbc.hex"
SEED_ABBASSA_TALEC = ROOT / "src" / "seed" / "abbassa.seed"
OUT_ABBASSA_TALEC_BIN = ROOT / "src" / "seed" / "abbassa-talec.seedbc.bin"
OUT_ABBASSA_TALEC_HEX = ROOT / "src" / "seed" / "abbassa-talec.seedbc.hex"
SEED_TALELD = ROOT / "src" / "seed" / "taleld.seed"
OUT_TALELD_STRUTT_BIN = ROOT / "src" / "seed" / "taleld-strutturato.seedbc.bin"
OUT_TALELD_STRUTT_HEX = ROOT / "src" / "seed" / "taleld-strutturato.seedbc.hex"
OUT_ABBASSA_TALELD_STRUTT_BIN = ROOT / "src" / "seed" / "abbassa-taleld-strutturato.seedbc.bin"
OUT_ABBASSA_TALELD_STRUTT_HEX = ROOT / "src" / "seed" / "abbassa-taleld-strutturato.seedbc.hex"
SEED_TALEC_FUNZIONI = ROOT / "src" / "seed" / "talec-funzioni.seed"
SEED_TALEC_FUNZIONI_FRONTEND = ROOT / "src" / "seed" / "talec-funzioni-frontend.seed"
OUT_TALEC_FUNZIONI_BIN = ROOT / "src" / "seed" / "talec-funzioni.seedbc.bin"
OUT_TALEC_FUNZIONI_HEX = ROOT / "src" / "seed" / "talec-funzioni.seedbc.hex"
OUT_TALEC_FUNZIONI_MACHO_BIN = ROOT / "src" / "seed" / "talec-funzioni-macho.seedbc.bin"
OUT_TALEC_FUNZIONI_MACHO_HEX = ROOT / "src" / "seed" / "talec-funzioni-macho.seedbc.hex"
OUT_TALEC_FUNZIONI_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-funzioni-frontend.seedbc.bin"
OUT_TALEC_FUNZIONI_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-funzioni-frontend.seedbc.hex"
OUT_TALEC_FUNZIONI_E2E_BIN = ROOT / "src" / "seed" / "talec-funzioni-e2e.seedbc.bin"
OUT_TALEC_FUNZIONI_E2E_HEX = ROOT / "src" / "seed" / "talec-funzioni-e2e.seedbc.hex"


def emit_talec_funzioni_frontend(*, write: bool, verbose: bool) -> bytes:
    """PNT-0318 Bozza: sorgente TALE → TALE-0 nel prodotto Seed."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecFunzioniFrontendCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(
            f"talec-funzioni-frontend.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-funzioni-frontend oltre FILE_CAP")
    if write:
        OUT_TALEC_FUNZIONI_FRONTEND_BIN.write_bytes(blob)
        OUT_TALEC_FUNZIONI_FRONTEND_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec_funzioni_e2e(*, write: bool, verbose: bool) -> bytes:
    """PNT-0318 Bozza: sorgente → TALE-0 → TALO → Mach-O, tutto Seed."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli funzioni: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecFunzioniE2ECanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(
            f"talec-funzioni-e2e.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-funzioni-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_FUNZIONI_E2E_BIN.write_bytes(blob)
        OUT_TALEC_FUNZIONI_E2E_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec_funzioni(*, write: bool, verbose: bool) -> bytes:
    """PNT-0318 Bozza: backend Seed → TALO con BL/RET e tre simboli."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI)
    ingresso = "TalecFunzioniTaloExit42"
    if ingresso not in prog.routines:
        raise RuntimeError(f"manca {ingresso} in talec-funzioni.seed")
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(
            f"talec-funzioni.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-funzioni oltre FILE_CAP")
    if write:
        OUT_TALEC_FUNZIONI_BIN.write_bytes(blob)
        OUT_TALEC_FUNZIONI_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
        if verbose:
            print(f"scritto {OUT_TALEC_FUNZIONI_BIN}")
            print(f"scritto {OUT_TALEC_FUNZIONI_HEX}")
    return blob


def emit_talec_funzioni_macho(*, write: bool, verbose: bool) -> bytes:
    """PNT-0318 Bozza: compilazione e collegamento Seed → Mach-O."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI)
    ingresso = "TalecFunzioniMachOExit42"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(
            f"talec-funzioni-macho.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-funzioni-macho oltre FILE_CAP")
    if write:
        OUT_TALEC_FUNZIONI_MACHO_BIN.write_bytes(blob)
        OUT_TALEC_FUNZIONI_MACHO_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec(*, write: bool, verbose: bool) -> bytes:
    """F2b-1: seedbc strutturato ingresso TalecExit42 (≠ golden C2 taleas/taleld)."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC)
    if "TalecExit42" not in prog.routines:
        raise RuntimeError("manca TalecExit42 in talec.seed")
    em = StructuredEmitter(si, prog)
    blob = em.build_entry("TalecExit42")
    if verbose:
        print(
            f"talec.seedbc strutturato: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso=TalecExit42"
        )
    over = len(blob) > 0x10000
    if over and verbose:
        print(
            f"NOTA: talec {len(blob)} byte > FILE_CAP 65536 "
            "(host TalecExit42; skip write VM; PNT-0064 §5.8)"
        )
    if over and write:
        if verbose:
            print("skip write talec.seedbc (FILE_CAP)")
        return blob
    if write:
        OUT_TALEC_BIN.write_bytes(blob)
        OUT_TALEC_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
        if verbose:
            print(f"scritto {OUT_TALEC_BIN}")
            print(f"scritto {OUT_TALEC_HEX}")
    return blob


def emit_talec_talo(*, write: bool, verbose: bool) -> bytes:
    """F2b-6: seedbc strutturato ingresso TalecTaloExit42 → TALO canone."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC)
    if "TalecTaloExit42" not in prog.routines:
        raise RuntimeError("manca TalecTaloExit42 in talec.seed")
    em = StructuredEmitter(si, prog)
    blob = em.build_entry("TalecTaloExit42")
    if verbose:
        print(
            f"talec-talo.seedbc strutturato: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso=TalecTaloExit42"
        )
    over = len(blob) > 0x10000
    if over and verbose:
        print(
            f"NOTA: talec-talo {len(blob)} byte > FILE_CAP 65536 "
            "(host TalecTaloExit42; skip write VM; PNT-0063 §5.8)"
        )
    if over and write:
        if verbose:
            print("skip write talec-talo.seedbc (FILE_CAP)")
        return blob
    if write:
        OUT_TALEC_TALO_BIN.write_bytes(blob)
        OUT_TALEC_TALO_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
        if verbose:
            print(f"scritto {OUT_TALEC_TALO_BIN}")
            print(f"scritto {OUT_TALEC_TALO_HEX}")
    return blob


def emit_abbassa_talec(*, write: bool, verbose: bool) -> bytes:
    """F2b-8: seedbc da abbassa.seed ingresso AbbassaFixtureTalec → ≡ talec.seedbc."""
    si = _load_interprete()
    prog = si.load_seed(SEED_ABBASSA_TALEC)
    if "AbbassaFixtureTalec" not in prog.routines:
        raise RuntimeError("manca AbbassaFixtureTalec in abbassa.seed")
    em = StructuredEmitter(si, prog)
    blob = em.build_entry("AbbassaFixtureTalec")
    if verbose:
        print(
            f"abbassa-talec.seedbc strutturato: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso=AbbassaFixtureTalec"
        )
    over = len(blob) > 0x10000
    if over and verbose:
        print(
            f"NOTA: abbassa-talec {len(blob)} byte > FILE_CAP 65536 "
            "(host AbbassaFixtureTalec; skip write VM)"
        )
    if over and write:
        if verbose:
            print("skip write abbassa-talec.seedbc (FILE_CAP)")
        return blob
    if write:
        OUT_ABBASSA_TALEC_BIN.write_bytes(blob)
        OUT_ABBASSA_TALEC_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
        if verbose:
            print(f"scritto {OUT_ABBASSA_TALEC_BIN}")
            print(f"scritto {OUT_ABBASSA_TALEC_HEX}")
    return blob


def emit_taleld_strutturato(*, write: bool, verbose: bool) -> bytes:
    """F2b-9: seedbc strutturato TaleldExit42 → Mach-O canone (≠ C2 flattened)."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALELD)
    if "TaleldExit42" not in prog.routines:
        raise RuntimeError("manca TaleldExit42 in taleld.seed")
    em = StructuredEmitter(si, prog)
    blob = em.build_entry("TaleldExit42")
    if verbose:
        print(
            f"taleld-strutturato.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso=TaleldExit42"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("oltre FILE_CAP")
    if write:
        OUT_TALELD_STRUTT_BIN.write_bytes(blob)
        OUT_TALELD_STRUTT_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
        if verbose:
            print(f"scritto {OUT_TALELD_STRUTT_BIN}")
            print(f"scritto {OUT_TALELD_STRUTT_HEX}")
    return blob


def emit_abbassa_taleld_strutturato(*, write: bool, verbose: bool) -> bytes:
    """F2b-11: AbbassaFixtureTaleldStrutturato → ≡ taleld-strutturato.seedbc."""
    si = _load_interprete()
    prog = si.load_seed(SEED_ABBASSA)
    if "AbbassaFixtureTaleldStrutturato" not in prog.routines:
        raise RuntimeError("manca AbbassaFixtureTaleldStrutturato in abbassa.seed")
    em = StructuredEmitter(si, prog)
    blob = em.build_entry("AbbassaFixtureTaleldStrutturato")
    if verbose:
        print(
            f"abbassa-taleld-strutturato.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso=AbbassaFixtureTaleldStrutturato"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("oltre FILE_CAP")
    if write:
        OUT_ABBASSA_TALELD_STRUTT_BIN.write_bytes(blob)
        OUT_ABBASSA_TALELD_STRUTT_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
        if verbose:
            print(f"scritto {OUT_ABBASSA_TALELD_STRUTT_BIN}")
            print(f"scritto {OUT_ABBASSA_TALELD_STRUTT_HEX}")
    return blob


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("-v", "--verbose", action="store_true")
    ap.add_argument(
        "--talec-funzioni-e2e",
        action="store_true",
        help="emetti catena funzioni completa da sorgente a Mach-O",
    )
    ap.add_argument(
        "--talec-funzioni-frontend",
        action="store_true",
        help="emetti frontend funzioni Seed fino a TALE-0",
    )
    ap.add_argument(
        "--talec-funzioni",
        action="store_true",
        help="emetti backend funzioni PNT-0318 (TalecFunzioniTaloExit42)",
    )
    ap.add_argument(
        "--talec-funzioni-macho",
        action="store_true",
        help="emetti catena funzioni Seed fino a Mach-O",
    )
    ap.add_argument(
        "--talec",
        action="store_true",
        help="emetti talec.seedbc (TalecExit42); default = abbassa*",
    )
    ap.add_argument(
        "--talec-talo",
        action="store_true",
        help="emetti talec-talo.seedbc (TalecTaloExit42)",
    )
    ap.add_argument(
        "--abbassa-talec",
        action="store_true",
        help="emetti abbassa-talec.seedbc (AbbassaFixtureTalec)",
    )
    ap.add_argument(
        "--taleld-strutturato",
        action="store_true",
        help="emetti taleld-strutturato.seedbc (TaleldExit42; ≠ C2 flattened)",
    )
    ap.add_argument(
        "--abbassa-taleld-strutturato",
        action="store_true",
        help="emetti abbassa-taleld-strutturato.seedbc (fixture → ≡ taleld-strutturato)",
    )
    args = ap.parse_args()
    try:
        flags = sum(
            bool(x)
            for x in (
                args.talec,
                args.talec_talo,
                args.abbassa_talec,
                args.taleld_strutturato,
                args.abbassa_taleld_strutturato,
                args.talec_funzioni_e2e,
                args.talec_funzioni_frontend,
                args.talec_funzioni,
                args.talec_funzioni_macho,
            )
        )
        if flags > 1:
            print(
                "FAIL: un solo flag tra --talec / --talec-talo / "
                "--abbassa-talec / --taleld-strutturato / "
                "--abbassa-taleld-strutturato / --talec-funzioni-frontend / "
                "--talec-funzioni / --talec-funzioni-macho / --talec-funzioni-e2e",
                file=sys.stderr,
            )
            return 2
        if args.talec_funzioni_e2e:
            emit_talec_funzioni_e2e(
                write=args.write, verbose=args.verbose or args.write
            )
        elif args.talec_funzioni_frontend:
            emit_talec_funzioni_frontend(
                write=args.write, verbose=args.verbose or args.write
            )
        elif args.talec_funzioni_macho:
            emit_talec_funzioni_macho(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_funzioni:
            emit_talec_funzioni(write=args.write, verbose=args.verbose or args.write)
        elif args.talec:
            emit_talec(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_talo:
            emit_talec_talo(write=args.write, verbose=args.verbose or args.write)
        elif args.abbassa_talec:
            emit_abbassa_talec(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_strutturato:
            emit_taleld_strutturato(
                write=args.write, verbose=args.verbose or args.write
            )
        elif args.abbassa_taleld_strutturato:
            emit_abbassa_taleld_strutturato(
                write=args.write, verbose=args.verbose or args.write
            )
        else:
            emit_abbassa(write=args.write, verbose=args.verbose or args.write)
    except Exception as exc:
        print(f"FAIL seed-emit-strutturato: {exc}", file=sys.stderr); return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())

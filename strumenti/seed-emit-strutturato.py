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
    def __init__(self, si: Any, prog: Any, *, compatta_codice: bool = False) -> None:
        self.si, self.prog = si, prog
        self.compatta_codice = compatta_codice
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
    def termina(self, st: Any) -> bool:
        if isinstance(st, self.si.Restituisce):
            return True
        return (
            isinstance(st, self.si.Se)
            and self.termina(st.then)
            and self.termina(st.altrimenti)
        )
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
            if (
                self.compatta_codice
                and isinstance(st.expr, self.si.Name)
                and st.expr.name == st.name
            ):
                types[st.name] = st.typ
                return
            self.emit_expr(st.expr, slots, types); self.deposita(slots[st.name]); types[st.name] = st.typ; return
        if isinstance(st, self.si.Restituisce):
            self.emit_expr(st.expr, slots, types); self.raw(OP_RET); return
        if isinstance(st, self.si.Se):
            self.emit_expr(st.cond, slots, types)
            jz = self.salto_placeholder(OP_SALTO_SE_ZERO)
            self.emit_stmt(st.then, slots, types)
            if self.compatta_codice and self.termina(st.then):
                self.patch_rel(jz, self.pos())
                self.emit_stmt(st.altrimenti, slots, types)
                return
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

    def build_entry_with_bytes(self, ingresso: str, payload: bytes) -> bytes:
        """Materializza un ingresso byte esterno nel solo involucro seedbc."""
        self.code = bytearray()
        self.entries = {}
        self._call_patches = []
        self.entries["_ingresso"] = 0
        self.raw(OP_ELENCO_VUOTO)
        for byte in payload:
            self.push_nat(byte)
            self.raw(OP_DA_BYTE, OP_CONCAT)
        self.push_nat(len(payload))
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
SEED_TALELD_MODULI = ROOT / "src" / "seed" / "taleld-moduli.seed"
SEED_TALEC_MODULI_SORGENTE = ROOT / "src" / "seed" / "talec-moduli-sorgente.seed"
SEED_TALELD_MODULI_MULTIPLI = ROOT / "src" / "seed" / "taleld-moduli-multipli.seed"
SEED_TALEC_MODULI_MULTIPLI_SORGENTE = ROOT / "src" / "seed" / "talec-moduli-multipli-sorgente.seed"
SEED_TALEC_INTERFACCIA_MODULI = ROOT / "src" / "seed" / "talec-interfaccia-moduli.seed"
SEED_TALEC_CODEGEN_INTERFACCIA = ROOT / "src" / "seed" / "talec-codegen-interfaccia.seed"
SEED_TALEC_IMPORTI_PARAMETRICI = ROOT / "src" / "seed" / "talec-importi-parametrici.seed"
SEED_TALEC_FIRME_INTERFACCIA = ROOT / "src" / "seed" / "talec-firme-interfaccia.seed"
SEED_TALEC_FIRME_BINARIE = ROOT / "src" / "seed" / "talec-firme-binarie.seed"
SEED_TALEC_TRE_MODULI = ROOT / "src" / "seed" / "talec-tre-moduli.seed"
SEED_TALEC_DIPENDENZA_TRANSITIVA = ROOT / "src" / "seed" / "talec-dipendenza-transitiva.seed"
SEED_TALEC_GRAFO_DIAMANTE = ROOT / "src" / "seed" / "talec-grafo-diamante.seed"
SEED_TALEC_GRAFO_CINQUE = ROOT / "src" / "seed" / "talec-grafo-cinque.seed"
SEED_TALELD_ORDINE_OGGETTI = ROOT / "src" / "seed" / "taleld-ordine-oggetti.seed"
SEED_TALELD_PACCHETTO_OGGETTI = ROOT / "src" / "seed" / "taleld-pacchetto-oggetti.seed"
SEED_TALELD_PACCHETTO_PARAMETRICO = ROOT / "src" / "seed" / "taleld-pacchetto-parametrico.seed"
SEED_TALELD_GRAFO_METADATI = ROOT / "src" / "seed" / "taleld-grafo-metadati.seed"
SEED_TALELD_ORDINAMENTO_TOPOLOGICO = ROOT / "src" / "seed" / "taleld-ordinamento-topologico.seed"
SEED_TALELD_PIANO_PARAMETRICO = ROOT / "src" / "seed" / "taleld-piano-parametrico.seed"
SEED_TALELD_PACCHETTO_TOPOLOGICO = ROOT / "src" / "seed" / "taleld-pacchetto-topologico.seed"
SEED_TALELD_EMISSIONE_GENERALE = ROOT / "src" / "seed" / "taleld-emissione-generale.seed"
OUT_TALEC_FUNZIONI_BIN = ROOT / "src" / "seed" / "talec-funzioni.seedbc.bin"
OUT_TALEC_FUNZIONI_HEX = ROOT / "src" / "seed" / "talec-funzioni.seedbc.hex"
OUT_TALEC_FUNZIONI_MACHO_BIN = ROOT / "src" / "seed" / "talec-funzioni-macho.seedbc.bin"
OUT_TALEC_FUNZIONI_MACHO_HEX = ROOT / "src" / "seed" / "talec-funzioni-macho.seedbc.hex"
OUT_TALEC_FUNZIONI_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-funzioni-frontend.seedbc.bin"
OUT_TALEC_FUNZIONI_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-funzioni-frontend.seedbc.hex"
OUT_TALEC_TALE0_SEMANTICA_BIN = ROOT / "src" / "seed" / "talec-tale0-semantica.seedbc.bin"
OUT_TALEC_TALE0_SEMANTICA_HEX = ROOT / "src" / "seed" / "talec-tale0-semantica.seedbc.hex"
OUT_TALEC_RIG1_BIN = ROOT / "src" / "seed" / "talec-rig1.seedbc.bin"
OUT_TALEC_RIG1_HEX = ROOT / "src" / "seed" / "talec-rig1.seedbc.hex"
OUT_TALEC_RIG1_VALIDATORE_BIN = ROOT / "src" / "seed" / "talec-rig1-validatore.seedbc.bin"
OUT_TALEC_RIG1_VALIDATORE_HEX = ROOT / "src" / "seed" / "talec-rig1-validatore.seedbc.hex"
OUT_TALEC_RIG1_BACKEND_BIN = ROOT / "src" / "seed" / "talec-rig1-backend.seedbc.bin"
OUT_TALEC_RIG1_BACKEND_HEX = ROOT / "src" / "seed" / "talec-rig1-backend.seedbc.hex"
OUT_TALELD_RIG1_BIN = ROOT / "src" / "seed" / "taleld-rig1.seedbc.bin"
OUT_TALELD_RIG1_HEX = ROOT / "src" / "seed" / "taleld-rig1.seedbc.hex"
OUT_TALEC_FUNZIONI_E2E_BIN = ROOT / "src" / "seed" / "talec-funzioni-e2e.seedbc.bin"
OUT_TALEC_FUNZIONI_E2E_HEX = ROOT / "src" / "seed" / "talec-funzioni-e2e.seedbc.hex"
OUT_TALEC_VARIABILI_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-variabili-frontend.seedbc.bin"
OUT_TALEC_VARIABILI_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-variabili-frontend.seedbc.hex"
OUT_TALEC_VARIABILI_E2E_BIN = ROOT / "src" / "seed" / "talec-variabili-e2e.seedbc.bin"
OUT_TALEC_VARIABILI_E2E_HEX = ROOT / "src" / "seed" / "talec-variabili-e2e.seedbc.hex"
OUT_TALEC_SELEZIONE_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-selezione-frontend.seedbc.bin"
OUT_TALEC_SELEZIONE_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-selezione-frontend.seedbc.hex"
OUT_TALEC_SELEZIONE_E2E_BIN = ROOT / "src" / "seed" / "talec-selezione-e2e.seedbc.bin"
OUT_TALEC_SELEZIONE_E2E_HEX = ROOT / "src" / "seed" / "talec-selezione-e2e.seedbc.hex"
OUT_TALEC_CONTROLLO_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-controllo-frontend.seedbc.bin"
OUT_TALEC_CONTROLLO_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-controllo-frontend.seedbc.hex"
OUT_TALEC_CONTROLLO_E2E_BIN = ROOT / "src" / "seed" / "talec-controllo-e2e.seedbc.bin"
OUT_TALEC_CONTROLLO_E2E_HEX = ROOT / "src" / "seed" / "talec-controllo-e2e.seedbc.hex"
OUT_TALEC_RI_MINIMA_BIN = ROOT / "src" / "seed" / "talec-ri-minima.seedbc.bin"
OUT_TALEC_RI_MINIMA_HEX = ROOT / "src" / "seed" / "talec-ri-minima.seedbc.hex"
OUT_TALEC_RI_MINIMA_E2E_BIN = ROOT / "src" / "seed" / "talec-ri-minima-e2e.seedbc.bin"
OUT_TALEC_RI_MINIMA_E2E_HEX = ROOT / "src" / "seed" / "talec-ri-minima-e2e.seedbc.hex"
OUT_TALEC_RI_MINIMA_BACKEND_E2E_BIN = ROOT / "src" / "seed" / "talec-ri-minima-backend-e2e.seedbc.bin"
OUT_TALEC_RI_MINIMA_BACKEND_E2E_HEX = ROOT / "src" / "seed" / "talec-ri-minima-backend-e2e.seedbc.hex"
RIFERIMENTO_TALEC_RI_MINIMA = ROOT / "docs" / "normativa" / "vettori" / "ri-minima" / "controllo.rim1.hex"
OUT_TALEC_ITERAZIONE_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-iterazione-frontend.seedbc.bin"
OUT_TALEC_ITERAZIONE_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-iterazione-frontend.seedbc.hex"
OUT_TALEC_ITERAZIONE_E2E_BIN = ROOT / "src" / "seed" / "talec-iterazione-e2e.seedbc.bin"
OUT_TALEC_ITERAZIONE_E2E_HEX = ROOT / "src" / "seed" / "talec-iterazione-e2e.seedbc.hex"
OUT_TALEC_DATI_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-dati-frontend.seedbc.bin"
OUT_TALEC_DATI_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-dati-frontend.seedbc.hex"
OUT_TALEC_DATI_E2E_BIN = ROOT / "src" / "seed" / "talec-dati-e2e.seedbc.bin"
OUT_TALEC_DATI_E2E_HEX = ROOT / "src" / "seed" / "talec-dati-e2e.seedbc.hex"
OUT_TALEC_AGGREGATI_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-aggregati-frontend.seedbc.bin"
OUT_TALEC_AGGREGATI_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-aggregati-frontend.seedbc.hex"
OUT_TALEC_AGGREGATI_E2E_BIN = ROOT / "src" / "seed" / "talec-aggregati-e2e.seedbc.bin"
OUT_TALEC_AGGREGATI_E2E_HEX = ROOT / "src" / "seed" / "talec-aggregati-e2e.seedbc.hex"
OUT_TALEC_PASSAGGIO_AGGREGATI_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-passaggio-aggregati-frontend.seedbc.bin"
OUT_TALEC_PASSAGGIO_AGGREGATI_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-passaggio-aggregati-frontend.seedbc.hex"
OUT_TALEC_PASSAGGIO_AGGREGATI_E2E_BIN = ROOT / "src" / "seed" / "talec-passaggio-aggregati-e2e.seedbc.bin"
OUT_TALEC_PASSAGGIO_AGGREGATI_E2E_HEX = ROOT / "src" / "seed" / "talec-passaggio-aggregati-e2e.seedbc.hex"
OUT_TALEC_MEMORIA_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-memoria-frontend.seedbc.bin"
OUT_TALEC_MEMORIA_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-memoria-frontend.seedbc.hex"
OUT_TALEC_MEMORIA_E2E_BIN = ROOT / "src" / "seed" / "talec-memoria-e2e.seedbc.bin"
OUT_TALEC_MEMORIA_E2E_HEX = ROOT / "src" / "seed" / "talec-memoria-e2e.seedbc.hex"
OUT_TALEC_PRESTITI_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-prestiti-frontend.seedbc.bin"
OUT_TALEC_PRESTITI_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-prestiti-frontend.seedbc.hex"
OUT_TALEC_PRESTITI_E2E_BIN = ROOT / "src" / "seed" / "talec-prestiti-e2e.seedbc.bin"
OUT_TALEC_PRESTITI_E2E_HEX = ROOT / "src" / "seed" / "talec-prestiti-e2e.seedbc.hex"
OUT_TALEC_DOPPIO_PRESTITO_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-doppio-prestito-frontend.seedbc.bin"
OUT_TALEC_DOPPIO_PRESTITO_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-doppio-prestito-frontend.seedbc.hex"
OUT_TALEC_DOPPIO_PRESTITO_E2E_BIN = ROOT / "src" / "seed" / "talec-doppio-prestito-e2e.seedbc.bin"
OUT_TALEC_DOPPIO_PRESTITO_E2E_HEX = ROOT / "src" / "seed" / "talec-doppio-prestito-e2e.seedbc.hex"
OUT_TALEC_MODULO_LIBRERIA_BIN = ROOT / "src" / "seed" / "talec-modulo-libreria.seedbc.bin"
OUT_TALEC_MODULO_LIBRERIA_HEX = ROOT / "src" / "seed" / "talec-modulo-libreria.seedbc.hex"
OUT_TALEC_MODULO_PRINCIPALE_BIN = ROOT / "src" / "seed" / "talec-modulo-principale.seedbc.bin"
OUT_TALEC_MODULO_PRINCIPALE_HEX = ROOT / "src" / "seed" / "talec-modulo-principale.seedbc.hex"
OUT_TALELD_MODULI_BIN = ROOT / "src" / "seed" / "taleld-moduli.seedbc.bin"
OUT_TALELD_MODULI_HEX = ROOT / "src" / "seed" / "taleld-moduli.seedbc.hex"
OUT_TALEC_MODULO_LIBRERIA_SORGENTE_BIN = ROOT / "src" / "seed" / "talec-modulo-libreria-sorgente.seedbc.bin"
OUT_TALEC_MODULO_LIBRERIA_SORGENTE_HEX = ROOT / "src" / "seed" / "talec-modulo-libreria-sorgente.seedbc.hex"
OUT_TALEC_MODULO_PRINCIPALE_SORGENTE_BIN = ROOT / "src" / "seed" / "talec-modulo-principale-sorgente.seedbc.bin"
OUT_TALEC_MODULO_PRINCIPALE_SORGENTE_HEX = ROOT / "src" / "seed" / "talec-modulo-principale-sorgente.seedbc.hex"
OUT_TALEC_MODULI_SORGENTE_E2E_BIN = ROOT / "src" / "seed" / "talec-moduli-sorgente-e2e.seedbc.bin"
OUT_TALEC_MODULI_SORGENTE_E2E_HEX = ROOT / "src" / "seed" / "talec-moduli-sorgente-e2e.seedbc.hex"
OUT_TALEC_MODULO_LIBRERIA_MULTIPLA_BIN = ROOT / "src" / "seed" / "talec-modulo-libreria-multipla.seedbc.bin"
OUT_TALEC_MODULO_LIBRERIA_MULTIPLA_HEX = ROOT / "src" / "seed" / "talec-modulo-libreria-multipla.seedbc.hex"
OUT_TALEC_MODULO_PRINCIPALE_MULTIPLO_BIN = ROOT / "src" / "seed" / "talec-modulo-principale-multiplo.seedbc.bin"
OUT_TALEC_MODULO_PRINCIPALE_MULTIPLO_HEX = ROOT / "src" / "seed" / "talec-modulo-principale-multiplo.seedbc.hex"
OUT_TALEC_MODULI_MULTIPLI_E2E_BIN = ROOT / "src" / "seed" / "talec-moduli-multipli-e2e.seedbc.bin"
OUT_TALEC_MODULI_MULTIPLI_E2E_HEX = ROOT / "src" / "seed" / "talec-moduli-multipli-e2e.seedbc.hex"
OUT_TALEC_INTERFACCIA_MATEMATICA_BIN = ROOT / "src" / "seed" / "talec-interfaccia-matematica.seedbc.bin"
OUT_TALEC_INTERFACCIA_MATEMATICA_HEX = ROOT / "src" / "seed" / "talec-interfaccia-matematica.seedbc.hex"
OUT_TALEC_PRINCIPALE_DA_INTERFACCIA_BIN = ROOT / "src" / "seed" / "talec-principale-da-interfaccia.seedbc.bin"
OUT_TALEC_PRINCIPALE_DA_INTERFACCIA_HEX = ROOT / "src" / "seed" / "talec-principale-da-interfaccia.seedbc.hex"
OUT_TALEC_MODULI_INTERFACCIA_E2E_BIN = ROOT / "src" / "seed" / "talec-moduli-interfaccia-e2e.seedbc.bin"
OUT_TALEC_MODULI_INTERFACCIA_E2E_HEX = ROOT / "src" / "seed" / "talec-moduli-interfaccia-e2e.seedbc.hex"
OUT_TALEC_PRINCIPALE_IMPORTI_INVERTITI_BIN = ROOT / "src" / "seed" / "talec-principale-importi-invertiti.seedbc.bin"
OUT_TALEC_PRINCIPALE_IMPORTI_INVERTITI_HEX = ROOT / "src" / "seed" / "talec-principale-importi-invertiti.seedbc.hex"
OUT_TALEC_MODULI_CODEGEN_INTERFACCIA_BIN = ROOT / "src" / "seed" / "talec-moduli-codegen-interfaccia.seedbc.bin"
OUT_TALEC_MODULI_CODEGEN_INTERFACCIA_HEX = ROOT / "src" / "seed" / "talec-moduli-codegen-interfaccia.seedbc.hex"
OUT_TALEC_PRINCIPALE_UN_IMPORTO_BIN = ROOT / "src" / "seed" / "talec-principale-un-importo.seedbc.bin"
OUT_TALEC_PRINCIPALE_UN_IMPORTO_HEX = ROOT / "src" / "seed" / "talec-principale-un-importo.seedbc.hex"
OUT_TALEC_MODULI_IMPORTI_PARAMETRICI_BIN = ROOT / "src" / "seed" / "talec-moduli-importi-parametrici.seedbc.bin"
OUT_TALEC_MODULI_IMPORTI_PARAMETRICI_HEX = ROOT / "src" / "seed" / "talec-moduli-importi-parametrici.seedbc.hex"
OUT_TALEC_INTERFACCIA_FIRME_BIN = ROOT / "src" / "seed" / "talec-interfaccia-firme.seedbc.bin"
OUT_TALEC_INTERFACCIA_FIRME_HEX = ROOT / "src" / "seed" / "talec-interfaccia-firme.seedbc.hex"
OUT_TALEC_PRINCIPALE_FIRMA_NULLARIA_BIN = ROOT / "src" / "seed" / "talec-principale-firma-nullaria.seedbc.bin"
OUT_TALEC_PRINCIPALE_FIRMA_NULLARIA_HEX = ROOT / "src" / "seed" / "talec-principale-firma-nullaria.seedbc.hex"
OUT_TALEC_MODULI_FIRMA_NULLARIA_BIN = ROOT / "src" / "seed" / "talec-moduli-firma-nullaria.seedbc.bin"
OUT_TALEC_MODULI_FIRMA_NULLARIA_HEX = ROOT / "src" / "seed" / "talec-moduli-firma-nullaria.seedbc.hex"
OUT_TALEC_INTERFACCIA_FIRME_BINARIE_BIN = ROOT / "src" / "seed" / "talec-interfaccia-firme-binarie.seedbc.bin"
OUT_TALEC_INTERFACCIA_FIRME_BINARIE_HEX = ROOT / "src" / "seed" / "talec-interfaccia-firme-binarie.seedbc.hex"
OUT_TALEC_PRINCIPALE_FIRMA_BINARIA_BIN = ROOT / "src" / "seed" / "talec-principale-firma-binaria.seedbc.bin"
OUT_TALEC_PRINCIPALE_FIRMA_BINARIA_HEX = ROOT / "src" / "seed" / "talec-principale-firma-binaria.seedbc.hex"
OUT_TALEC_MODULI_FIRMA_BINARIA_BIN = ROOT / "src" / "seed" / "talec-moduli-firma-binaria.seedbc.bin"
OUT_TALEC_MODULI_FIRMA_BINARIA_HEX = ROOT / "src" / "seed" / "talec-moduli-firma-binaria.seedbc.hex"
OUT_TALEC_INTERFACCIA_ALGEBRA_TRE_BIN = ROOT / "src" / "seed" / "talec-interfaccia-algebra-tre.seedbc.bin"
OUT_TALEC_INTERFACCIA_ALGEBRA_TRE_HEX = ROOT / "src" / "seed" / "talec-interfaccia-algebra-tre.seedbc.hex"
OUT_TALEC_INTERFACCIA_MATEMATICA_TRE_BIN = ROOT / "src" / "seed" / "talec-interfaccia-matematica-tre.seedbc.bin"
OUT_TALEC_INTERFACCIA_MATEMATICA_TRE_HEX = ROOT / "src" / "seed" / "talec-interfaccia-matematica-tre.seedbc.hex"
OUT_TALEC_PRINCIPALE_TRE_BIN = ROOT / "src" / "seed" / "talec-principale-tre.seedbc.bin"
OUT_TALEC_PRINCIPALE_TRE_HEX = ROOT / "src" / "seed" / "talec-principale-tre.seedbc.hex"
OUT_TALEC_TRE_MODULI_BIN = ROOT / "src" / "seed" / "talec-tre-moduli.seedbc.bin"
OUT_TALEC_TRE_MODULI_HEX = ROOT / "src" / "seed" / "talec-tre-moduli.seedbc.hex"
OUT_TALEC_INTERFACCIA_MATEMATICA_TRANSITIVA_BIN = ROOT / "src" / "seed" / "talec-interfaccia-matematica-transitiva.seedbc.bin"
OUT_TALEC_INTERFACCIA_MATEMATICA_TRANSITIVA_HEX = ROOT / "src" / "seed" / "talec-interfaccia-matematica-transitiva.seedbc.hex"
OUT_TALEC_MATEMATICA_TRANSITIVA_BIN = ROOT / "src" / "seed" / "talec-matematica-transitiva.seedbc.bin"
OUT_TALEC_MATEMATICA_TRANSITIVA_HEX = ROOT / "src" / "seed" / "talec-matematica-transitiva.seedbc.hex"
OUT_TALEC_PRINCIPALE_TRANSITIVO_BIN = ROOT / "src" / "seed" / "talec-principale-transitivo.seedbc.bin"
OUT_TALEC_PRINCIPALE_TRANSITIVO_HEX = ROOT / "src" / "seed" / "talec-principale-transitivo.seedbc.hex"
OUT_TALEC_DIPENDENZA_TRANSITIVA_BIN = ROOT / "src" / "seed" / "talec-dipendenza-transitiva.seedbc.bin"
OUT_TALEC_DIPENDENZA_TRANSITIVA_HEX = ROOT / "src" / "seed" / "talec-dipendenza-transitiva.seedbc.hex"
OUT_TALEC_INTERFACCIA_CALCOLO_DIAMANTE_BIN = ROOT / "src" / "seed" / "talec-interfaccia-calcolo-diamante.seedbc.bin"
OUT_TALEC_INTERFACCIA_CALCOLO_DIAMANTE_HEX = ROOT / "src" / "seed" / "talec-interfaccia-calcolo-diamante.seedbc.hex"
OUT_TALEC_CALCOLO_DIAMANTE_BIN = ROOT / "src" / "seed" / "talec-calcolo-diamante.seedbc.bin"
OUT_TALEC_CALCOLO_DIAMANTE_HEX = ROOT / "src" / "seed" / "talec-calcolo-diamante.seedbc.hex"
OUT_TALEC_PRINCIPALE_DIAMANTE_BIN = ROOT / "src" / "seed" / "talec-principale-diamante.seedbc.bin"
OUT_TALEC_PRINCIPALE_DIAMANTE_HEX = ROOT / "src" / "seed" / "talec-principale-diamante.seedbc.hex"
OUT_TALEC_GRAFO_DIAMANTE_BIN = ROOT / "src" / "seed" / "talec-grafo-diamante.seedbc.bin"
OUT_TALEC_GRAFO_DIAMANTE_HEX = ROOT / "src" / "seed" / "talec-grafo-diamante.seedbc.hex"
OUT_TALELD_ORDINE_OGGETTI_BIN = ROOT / "src" / "seed" / "taleld-ordine-oggetti.seedbc.bin"
OUT_TALELD_ORDINE_OGGETTI_HEX = ROOT / "src" / "seed" / "taleld-ordine-oggetti.seedbc.hex"
OUT_TALELD_PACCHETTO_OGGETTI_BIN = ROOT / "src" / "seed" / "taleld-pacchetto-oggetti.seedbc.bin"
OUT_TALELD_PACCHETTO_OGGETTI_HEX = ROOT / "src" / "seed" / "taleld-pacchetto-oggetti.seedbc.hex"
OUT_TALELD_PACCHETTO_PARAMETRICO_BIN = ROOT / "src" / "seed" / "taleld-pacchetto-parametrico.seedbc.bin"
OUT_TALELD_PACCHETTO_PARAMETRICO_HEX = ROOT / "src" / "seed" / "taleld-pacchetto-parametrico.seedbc.hex"
OUT_TALELD_PACCHETTO_PARAMETRICO_DUE_BIN = ROOT / "src" / "seed" / "taleld-pacchetto-parametrico-due.seedbc.bin"
OUT_TALELD_PACCHETTO_PARAMETRICO_DUE_HEX = ROOT / "src" / "seed" / "taleld-pacchetto-parametrico-due.seedbc.hex"
OUT_TALELD_PACCHETTO_PARAMETRICO_TRE_BIN = ROOT / "src" / "seed" / "taleld-pacchetto-parametrico-tre.seedbc.bin"
OUT_TALELD_PACCHETTO_PARAMETRICO_TRE_HEX = ROOT / "src" / "seed" / "taleld-pacchetto-parametrico-tre.seedbc.hex"
OUT_TALELD_GRAFO_METADATI_BIN = ROOT / "src" / "seed" / "taleld-grafo-metadati.seedbc.bin"
OUT_TALELD_GRAFO_METADATI_HEX = ROOT / "src" / "seed" / "taleld-grafo-metadati.seedbc.hex"
OUT_TALELD_ORDINAMENTO_TOPOLOGICO_BIN = ROOT / "src" / "seed" / "taleld-ordinamento-topologico.seedbc.bin"
OUT_TALELD_ORDINAMENTO_TOPOLOGICO_HEX = ROOT / "src" / "seed" / "taleld-ordinamento-topologico.seedbc.hex"
OUT_TALELD_PIANO_PARAMETRICO_BIN = ROOT / "src" / "seed" / "taleld-piano-parametrico.seedbc.bin"
OUT_TALELD_PIANO_PARAMETRICO_HEX = ROOT / "src" / "seed" / "taleld-piano-parametrico.seedbc.hex"
OUT_TALELD_PIANO_PARAMETRICO_DUE_BIN = ROOT / "src" / "seed" / "taleld-piano-parametrico-due.seedbc.bin"
OUT_TALELD_PIANO_PARAMETRICO_DUE_HEX = ROOT / "src" / "seed" / "taleld-piano-parametrico-due.seedbc.hex"
OUT_TALELD_PIANO_PARAMETRICO_TRE_BIN = ROOT / "src" / "seed" / "taleld-piano-parametrico-tre.seedbc.bin"
OUT_TALELD_PIANO_PARAMETRICO_TRE_HEX = ROOT / "src" / "seed" / "taleld-piano-parametrico-tre.seedbc.hex"
OUT_TALELD_PACCHETTO_TOPOLOGICO_BIN = ROOT / "src" / "seed" / "taleld-pacchetto-topologico.seedbc.bin"
OUT_TALELD_PACCHETTO_TOPOLOGICO_HEX = ROOT / "src" / "seed" / "taleld-pacchetto-topologico.seedbc.hex"
OUT_TALELD_PACCHETTO_TOPOLOGICO_DUE_BIN = ROOT / "src" / "seed" / "taleld-pacchetto-topologico-due.seedbc.bin"
OUT_TALELD_PACCHETTO_TOPOLOGICO_DUE_HEX = ROOT / "src" / "seed" / "taleld-pacchetto-topologico-due.seedbc.hex"
OUT_TALELD_PACCHETTO_TOPOLOGICO_TRE_BIN = ROOT / "src" / "seed" / "taleld-pacchetto-topologico-tre.seedbc.bin"
OUT_TALELD_PACCHETTO_TOPOLOGICO_TRE_HEX = ROOT / "src" / "seed" / "taleld-pacchetto-topologico-tre.seedbc.hex"
OUT_TALELD_PACCHETTO_TOPOLOGICO_CINQUE_BIN = ROOT / "src" / "seed" / "taleld-pacchetto-topologico-cinque.seedbc.bin"
OUT_TALELD_PACCHETTO_TOPOLOGICO_CINQUE_HEX = ROOT / "src" / "seed" / "taleld-pacchetto-topologico-cinque.seedbc.hex"
OUT_TALELD_EMISSIONE_GENERALE_BIN = ROOT / "src" / "seed" / "taleld-emissione-generale.seedbc.bin"
OUT_TALELD_EMISSIONE_GENERALE_HEX = ROOT / "src" / "seed" / "taleld-emissione-generale.seedbc.hex"
OUT_TALELD_EMISSIONE_GENERALE_DUE_BIN = ROOT / "src" / "seed" / "taleld-emissione-generale-due.seedbc.bin"
OUT_TALELD_EMISSIONE_GENERALE_DUE_HEX = ROOT / "src" / "seed" / "taleld-emissione-generale-due.seedbc.hex"
OUT_TALELD_EMISSIONE_GENERALE_TRE_BIN = ROOT / "src" / "seed" / "taleld-emissione-generale-tre.seedbc.bin"
OUT_TALELD_EMISSIONE_GENERALE_TRE_HEX = ROOT / "src" / "seed" / "taleld-emissione-generale-tre.seedbc.hex"
OUT_TALELD_EMISSIONE_GENERALE_CINQUE_BIN = ROOT / "src" / "seed" / "taleld-emissione-generale-cinque.seedbc.bin"
OUT_TALELD_EMISSIONE_GENERALE_CINQUE_HEX = ROOT / "src" / "seed" / "taleld-emissione-generale-cinque.seedbc.hex"


def emit_talec_funzioni_frontend(
    *,
    write: bool,
    verbose: bool,
    ingresso: str = "TalecFunzioniFrontendCanone",
    input_sorgente: bytes | None = None,
) -> bytes:
    """PNT-0318…0411 Bozze: sorgente TALE → TALE-0 nel prodotto Seed."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    em = StructuredEmitter(si, prog)
    blob = (
        em.build_entry(ingresso)
        if input_sorgente is None
        else em.build_entry_with_bytes(ingresso, input_sorgente)
    )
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


def emit_talec_tale0_semantica(
    *,
    write: bool,
    verbose: bool,
    input_storica: bytes | None = None,
) -> bytes:
    """PNT-0365/0372…0411 Bozze: forme storiche o sorgente → T0Z1 nel prodotto Seed."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = (
        "TalecTale0SemanticaCanone"
        if input_storica is None
        else "TalecTale0SemanticaDaT0"
    )
    em = StructuredEmitter(si, prog)
    blob = (
        em.build_entry(ingresso)
        if input_storica is None
        else em.build_entry_with_bytes(ingresso, input_storica)
    )
    if verbose:
        print(
            f"talec-tale0-semantica.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-tale0-semantica oltre FILE_CAP")
    if write:
        OUT_TALEC_TALE0_SEMANTICA_BIN.write_bytes(blob)
        OUT_TALEC_TALE0_SEMANTICA_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec_rig1(
    *,
    write: bool,
    verbose: bool,
    ingresso: str = "TalecRIG1Canone",
    input_t0z: bytes | None = None,
) -> bytes:
    """PNT-0366/0372…0411 Bozze: T0Z1 → RIG1 nel prodotto TALE-Seed."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    em = StructuredEmitter(si, prog)
    if input_t0z is not None and ingresso == "TalecRIG1Canone":
        ingresso = "TalecRIG1DaT0Z"
    blob = (
        em.build_entry(ingresso)
        if input_t0z is None
        else em.build_entry_with_bytes(ingresso, input_t0z)
    )
    if verbose:
        print(
            f"talec-rig1.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-rig1 oltre FILE_CAP")
    if write:
        OUT_TALEC_RIG1_BIN.write_bytes(blob)
        OUT_TALEC_RIG1_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec_rig1_validatore(*, write: bool, verbose: bool) -> bytes:
    """PNT-0366 Bozza: validatore strutturale e semantico RIG1 in TALE-Seed."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecValidaRIG1Canone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(
            f"talec-rig1-validatore.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-rig1-validatore oltre FILE_CAP")
    if write:
        OUT_TALEC_RIG1_VALIDATORE_BIN.write_bytes(blob)
        OUT_TALEC_RIG1_VALIDATORE_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec_rig1_backend(
    *, write: bool, verbose: bool, input_rig1: bytes | None = None
) -> bytes:
    """PNT-0364/0366 Bozze: RIG1 esterna validata → AArch64/TALO."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli RIG1: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    payload = input_rig1
    if payload is None:
        payload = bytes(si.Interpreter(prog).call("TalecRIG1Canone", []))
    ingresso = "TalecRIG1BackendDiagnostico"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry_with_bytes(ingresso, payload)
    if verbose:
        print(
            f"talec-rig1-backend.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso} rig1={len(payload)}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-rig1-backend oltre FILE_CAP")
    if write:
        OUT_TALEC_RIG1_BACKEND_BIN.write_bytes(blob)
        OUT_TALEC_RIG1_BACKEND_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_taleld_rig1(
    *, write: bool, verbose: bool, input_talo: bytes | None = None
) -> bytes:
    """PNT-0004 e PNT-0364/0366: TALO RIG1 esterno → Mach-O pre-firma."""
    si = _load_interprete()
    linker = si.load_seed(SEED_TALEC_FUNZIONI)
    payload = input_talo
    if payload is None:
        frontend = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
        duplicati = set(frontend.routines) & set(linker.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nei moduli RIG1: {sorted(duplicati)}")
        frontend.routines.update(linker.routines)
        interprete = si.Interpreter(frontend)
        rig1 = interprete.call("TalecRIG1Canone", [])
        payload = bytes(interprete.call("TalecRIG1Backend", [rig1, len(rig1)]))
    ingresso = "TaleldRIG1TaloDiagnostico"
    em = StructuredEmitter(si, linker)
    blob = em.build_entry_with_bytes(ingresso, payload)
    if verbose:
        print(
            f"taleld-rig1.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso} talo={len(payload)}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("taleld-rig1 oltre FILE_CAP")
    if write:
        OUT_TALELD_RIG1_BIN.write_bytes(blob)
        OUT_TALELD_RIG1_HEX.write_text(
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
    em = StructuredEmitter(si, prog, compatta_codice=True)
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


def emit_talec_variabili_frontend(*, write: bool, verbose: bool) -> bytes:
    """PNT-0319 Bozza: sorgente con legami locali → TALE-0 T0V1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecVariabiliFrontendCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(
            f"talec-variabili-frontend.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-variabili-frontend oltre FILE_CAP")
    if write:
        OUT_TALEC_VARIABILI_FRONTEND_BIN.write_bytes(blob)
        OUT_TALEC_VARIABILI_FRONTEND_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec_variabili_e2e(*, write: bool, verbose: bool) -> bytes:
    """PNT-0319 Bozza: sorgente con locali → T0V1 → TALO → Mach-O."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli variabili: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecVariabiliE2ECanone"
    em = StructuredEmitter(si, prog, compatta_codice=True)
    blob = em.build_entry(ingresso)
    if verbose:
        print(
            f"talec-variabili-e2e.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-variabili-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_VARIABILI_E2E_BIN.write_bytes(blob)
        OUT_TALEC_VARIABILI_E2E_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec_selezione_frontend(*, write: bool, verbose: bool) -> bytes:
    """PNT-0320 Bozza: sorgente con selezione → TALE-0 T0S1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecSelezioneFrontendCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-selezione-frontend.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-selezione-frontend oltre FILE_CAP")
    if write:
        OUT_TALEC_SELEZIONE_FRONTEND_BIN.write_bytes(blob)
        OUT_TALEC_SELEZIONE_FRONTEND_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_selezione_e2e(*, write: bool, verbose: bool) -> bytes:
    """PNT-0320 Bozza: sorgente → T0S1 → TALO → Mach-O."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli selezione: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecSelezioneE2ECanone"
    em = StructuredEmitter(si, prog, compatta_codice=True)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-selezione-e2e.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-selezione-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_SELEZIONE_E2E_BIN.write_bytes(blob)
        OUT_TALEC_SELEZIONE_E2E_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_controllo_frontend(*, write: bool, verbose: bool) -> bytes:
    """PNT-0321 Bozza: sorgente con ambiti e controllo → TALE-0 T0C1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecControlloFrontendCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-controllo-frontend.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-controllo-frontend oltre FILE_CAP")
    if write:
        OUT_TALEC_CONTROLLO_FRONTEND_BIN.write_bytes(blob)
        OUT_TALEC_CONTROLLO_FRONTEND_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_controllo_e2e(*, write: bool, verbose: bool) -> bytes:
    """PNT-0321 Bozza: sorgente → T0C1 → TALO → Mach-O."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli controllo: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecControlloE2ECanone"
    em = StructuredEmitter(si, prog, compatta_codice=True)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-controllo-e2e.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-controllo-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_CONTROLLO_E2E_BIN.write_bytes(blob)
        OUT_TALEC_CONTROLLO_E2E_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def _emit_talec_ri_minima(
    ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool
) -> bytes:
    """PNT-0350 Bozza: TALE-0 → RIM1 e percorso completo tramite RIM1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli RI: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    # Il prodotto composto resta entro FILE_CAP eliminando soltanto salti dopo
    # ritorni terminali e autoassegnazioni semanticamente neutre.
    em = StructuredEmitter(si, prog, compatta_codice=True)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_ri_minima(*, write: bool, verbose: bool) -> bytes:
    return _emit_talec_ri_minima(
        "TalecRiMinimaCanone",
        "talec-ri-minima",
        OUT_TALEC_RI_MINIMA_BIN,
        OUT_TALEC_RI_MINIMA_HEX,
        write=write,
        verbose=verbose,
    )


def emit_talec_ri_minima_e2e(*, write: bool, verbose: bool) -> bytes:
    return _emit_talec_ri_minima(
        "TalecRiMinimaE2ECanone",
        "talec-ri-minima-e2e",
        OUT_TALEC_RI_MINIMA_E2E_BIN,
        OUT_TALEC_RI_MINIMA_E2E_HEX,
        write=write,
        verbose=verbose,
    )


def _leggi_riferimento_ri_minima() -> bytes:
    return bytes.fromhex(RIFERIMENTO_TALEC_RI_MINIMA.read_text(encoding="utf-8"))


def emit_talec_ri_minima_backend_e2e(
    *, write: bool, verbose: bool, input_ri: bytes | None = None
) -> bytes:
    """Secondo stadio: involucro di byte RIM1 esterni → Mach-O."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI)
    ingresso = "TalecRiMinimaBackendE2E"
    em = StructuredEmitter(si, prog)
    payload = _leggi_riferimento_ri_minima() if input_ri is None else input_ri
    if len(payload) > 4096:
        raise RuntimeError("ingresso RIM1 oltre 4096 byte")
    blob = em.build_entry_with_bytes(ingresso, payload)
    if verbose:
        print(
            f"talec-ri-minima-backend-e2e.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-ri-minima-backend-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_RI_MINIMA_BACKEND_E2E_BIN.write_bytes(blob)
        OUT_TALEC_RI_MINIMA_BACKEND_E2E_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec_iterazione_frontend(*, write: bool, verbose: bool) -> bytes:
    """PNT-0322 Bozza: sorgente con riduzione finita → TALE-0 T0I1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecIterazioneFrontendCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-iterazione-frontend.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-iterazione-frontend oltre FILE_CAP")
    if write:
        OUT_TALEC_ITERAZIONE_FRONTEND_BIN.write_bytes(blob)
        OUT_TALEC_ITERAZIONE_FRONTEND_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_iterazione_e2e(*, write: bool, verbose: bool) -> bytes:
    """PNT-0322 Bozza: sorgente → T0I1 → TALO → Mach-O."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli iterazione: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecIterazioneE2ECanone"
    em = StructuredEmitter(si, prog, compatta_codice=True)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-iterazione-e2e.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-iterazione-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_ITERAZIONE_E2E_BIN.write_bytes(blob)
        OUT_TALEC_ITERAZIONE_E2E_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_dati_frontend(*, write: bool, verbose: bool) -> bytes:
    """PNT-0323 Bozza: coppia indicizzabile totalizzata → TALE-0 T0D1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecDatiFrontendCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-dati-frontend.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-dati-frontend oltre FILE_CAP")
    if write:
        OUT_TALEC_DATI_FRONTEND_BIN.write_bytes(blob)
        OUT_TALEC_DATI_FRONTEND_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_dati_e2e(*, write: bool, verbose: bool) -> bytes:
    """PNT-0323 Bozza: sorgente → T0D1 → TALO → Mach-O."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli dati: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecDatiE2ECanone"
    em = StructuredEmitter(si, prog, compatta_codice=True)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-dati-e2e.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-dati-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_DATI_E2E_BIN.write_bytes(blob)
        OUT_TALEC_DATI_E2E_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_aggregati_frontend(*, write: bool, verbose: bool) -> bytes:
    """PNT-0324 Bozza: vettore immutabile nominabile -> TALE-0 T0A1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecAggregatiFrontendCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-aggregati-frontend.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-aggregati-frontend oltre FILE_CAP")
    if write:
        OUT_TALEC_AGGREGATI_FRONTEND_BIN.write_bytes(blob)
        OUT_TALEC_AGGREGATI_FRONTEND_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_aggregati_e2e(*, write: bool, verbose: bool) -> bytes:
    """PNT-0324 Bozza: sorgente -> T0A1 -> TALO -> Mach-O."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli aggregati: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecAggregatiE2ECanone"
    em = StructuredEmitter(si, prog, compatta_codice=True)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-aggregati-e2e.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-aggregati-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_AGGREGATI_E2E_BIN.write_bytes(blob)
        OUT_TALEC_AGGREGATI_E2E_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_passaggio_aggregati_frontend(*, write: bool, verbose: bool) -> bytes:
    """PNT-0325 Bozza: parametro Vettore per valore -> TALE-0 T0P1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecPassaggioAggregatiFrontendCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-passaggio-aggregati-frontend.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-passaggio-aggregati-frontend oltre FILE_CAP")
    if write:
        OUT_TALEC_PASSAGGIO_AGGREGATI_FRONTEND_BIN.write_bytes(blob)
        OUT_TALEC_PASSAGGIO_AGGREGATI_FRONTEND_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_passaggio_aggregati_e2e(*, write: bool, verbose: bool) -> bytes:
    """PNT-0325 Bozza: sorgente -> T0P1 -> TALO -> Mach-O."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli passaggio aggregati: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecPassaggioAggregatiE2ECanone"
    em = StructuredEmitter(si, prog, compatta_codice=True)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-passaggio-aggregati-e2e.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-passaggio-aggregati-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_PASSAGGIO_AGGREGATI_E2E_BIN.write_bytes(blob)
        OUT_TALEC_PASSAGGIO_AGGREGATI_E2E_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_memoria_frontend(*, write: bool, verbose: bool) -> bytes:
    """PNT-0326 Bozza: vettore posseduto -> TALE-0 T0M1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecMemoriaFrontendCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-memoria-frontend.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-memoria-frontend oltre FILE_CAP")
    if write:
        OUT_TALEC_MEMORIA_FRONTEND_BIN.write_bytes(blob)
        OUT_TALEC_MEMORIA_FRONTEND_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_memoria_e2e(*, write: bool, verbose: bool) -> bytes:
    """PNT-0326 Bozza: sorgente -> T0M1 -> TALO -> Mach-O."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli memoria: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecMemoriaE2ECanone"
    em = StructuredEmitter(si, prog, compatta_codice=True)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-memoria-e2e.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-memoria-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_MEMORIA_E2E_BIN.write_bytes(blob)
        OUT_TALEC_MEMORIA_E2E_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_prestiti_frontend(*, write: bool, verbose: bool) -> bytes:
    """PNT-0327 Bozza: prestito immutabile -> TALE-0 T0R1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecPrestitiFrontendCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-prestiti-frontend.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-prestiti-frontend oltre FILE_CAP")
    if write:
        OUT_TALEC_PRESTITI_FRONTEND_BIN.write_bytes(blob)
        OUT_TALEC_PRESTITI_FRONTEND_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_prestiti_e2e(*, write: bool, verbose: bool) -> bytes:
    """PNT-0327 Bozza: sorgente -> T0R1 -> TALO -> Mach-O."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli prestiti: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecPrestitiE2ECanone"
    em = StructuredEmitter(si, prog, compatta_codice=True)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-prestiti-e2e.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-prestiti-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_PRESTITI_E2E_BIN.write_bytes(blob)
        OUT_TALEC_PRESTITI_E2E_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_doppio_prestito_frontend(*, write: bool, verbose: bool) -> bytes:
    """PNT-0328 Bozza: due prestiti immutabili -> TALE-0 T0B1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecDoppioPrestitoFrontendCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-doppio-prestito-frontend.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-doppio-prestito-frontend oltre FILE_CAP")
    if write:
        OUT_TALEC_DOPPIO_PRESTITO_FRONTEND_BIN.write_bytes(blob)
        OUT_TALEC_DOPPIO_PRESTITO_FRONTEND_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_doppio_prestito_e2e(*, write: bool, verbose: bool) -> bytes:
    """PNT-0328 Bozza: sorgente -> T0B1 -> TALO -> Mach-O."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli doppio prestito: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecDoppioPrestitoE2ECanone"
    # Il prodotto composto condivide ormai più trasformazioni della parte
    # anteriore: applica la stessa compattazione semantica già usata dal
    # percorso RI, senza modificare il limite osservabile FILE_CAP.
    em = StructuredEmitter(si, prog, compatta_codice=True)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-doppio-prestito-e2e.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-doppio-prestito-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_DOPPIO_PRESTITO_E2E_BIN.write_bytes(blob)
        OUT_TALEC_DOPPIO_PRESTITO_E2E_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def _emit_moduli(ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool) -> bytes:
    """PNT-0329 Bozza: abbassa un ingresso del prodotto a due oggetti."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI)
    moduli = si.load_seed(SEED_TALELD_MODULI)
    duplicati = set(prog.routines) & set(moduli.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli separati: {sorted(duplicati)}")
    prog.routines.update(moduli.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_modulo_libreria(*, write: bool, verbose: bool) -> bytes:
    return _emit_moduli("TalecModuloLibreriaCanone", "talec-modulo-libreria", OUT_TALEC_MODULO_LIBRERIA_BIN, OUT_TALEC_MODULO_LIBRERIA_HEX, write=write, verbose=verbose)


def emit_talec_modulo_principale(*, write: bool, verbose: bool) -> bytes:
    return _emit_moduli("TalecModuloPrincipaleCanone", "talec-modulo-principale", OUT_TALEC_MODULO_PRINCIPALE_BIN, OUT_TALEC_MODULO_PRINCIPALE_HEX, write=write, verbose=verbose)


def emit_taleld_moduli(*, write: bool, verbose: bool) -> bytes:
    return _emit_moduli("TaleldModuliCanone", "taleld-moduli", OUT_TALELD_MODULI_BIN, OUT_TALELD_MODULI_HEX, write=write, verbose=verbose)


def _emit_moduli_sorgente(ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool) -> bytes:
    """PNT-0330 Bozza: abbassa il frontend sorgente multi-unità."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI)
    for path in (SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE):
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nei moduli sorgente: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_modulo_libreria_sorgente(*, write: bool, verbose: bool) -> bytes:
    return _emit_moduli_sorgente("TalecModuloLibreriaSorgenteCanone", "talec-modulo-libreria-sorgente", OUT_TALEC_MODULO_LIBRERIA_SORGENTE_BIN, OUT_TALEC_MODULO_LIBRERIA_SORGENTE_HEX, write=write, verbose=verbose)


def emit_talec_modulo_principale_sorgente(*, write: bool, verbose: bool) -> bytes:
    return _emit_moduli_sorgente("TalecModuloPrincipaleSorgenteCanone", "talec-modulo-principale-sorgente", OUT_TALEC_MODULO_PRINCIPALE_SORGENTE_BIN, OUT_TALEC_MODULO_PRINCIPALE_SORGENTE_HEX, write=write, verbose=verbose)


def emit_talec_moduli_sorgente_e2e(*, write: bool, verbose: bool) -> bytes:
    return _emit_moduli_sorgente("TalecModuliSorgenteCanone", "talec-moduli-sorgente-e2e", OUT_TALEC_MODULI_SORGENTE_E2E_BIN, OUT_TALEC_MODULI_SORGENTE_E2E_HEX, write=write, verbose=verbose)


def _emit_moduli_multipli(ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool) -> bytes:
    """PNT-0331 Bozza: due esportazioni e due rilocazioni sorgente."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI,
        SEED_TALELD_MODULI,
        SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI,
        SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nei moduli multipli: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_modulo_libreria_multipla(*, write: bool, verbose: bool) -> bytes:
    return _emit_moduli_multipli("TalecModuloLibreriaMultiplaSorgenteCanone", "talec-modulo-libreria-multipla", OUT_TALEC_MODULO_LIBRERIA_MULTIPLA_BIN, OUT_TALEC_MODULO_LIBRERIA_MULTIPLA_HEX, write=write, verbose=verbose)


def emit_talec_modulo_principale_multiplo(*, write: bool, verbose: bool) -> bytes:
    return _emit_moduli_multipli("TalecModuloPrincipaleMultiploSorgenteCanone", "talec-modulo-principale-multiplo", OUT_TALEC_MODULO_PRINCIPALE_MULTIPLO_BIN, OUT_TALEC_MODULO_PRINCIPALE_MULTIPLO_HEX, write=write, verbose=verbose)


def emit_talec_moduli_multipli_e2e(*, write: bool, verbose: bool) -> bytes:
    return _emit_moduli_multipli("TalecModuliMultipliSorgenteCanone", "talec-moduli-multipli-e2e", OUT_TALEC_MODULI_MULTIPLI_E2E_BIN, OUT_TALEC_MODULI_MULTIPLI_E2E_HEX, write=write, verbose=verbose)


def _emit_interfaccia_moduli(ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool) -> bytes:
    """PNT-0332 Bozza: produce o consuma l'interfaccia binaria TALI."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI,
        SEED_TALELD_MODULI,
        SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI,
        SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI,
        SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nell'interfaccia moduli: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_interfaccia_matematica(*, write: bool, verbose: bool) -> bytes:
    return _emit_interfaccia_moduli("TalecInterfacciaLibreriaCanone", "talec-interfaccia-matematica", OUT_TALEC_INTERFACCIA_MATEMATICA_BIN, OUT_TALEC_INTERFACCIA_MATEMATICA_HEX, write=write, verbose=verbose)


def emit_talec_principale_da_interfaccia(*, write: bool, verbose: bool) -> bytes:
    return _emit_interfaccia_moduli("TalecPrincipaleDaInterfacciaCanone", "talec-principale-da-interfaccia", OUT_TALEC_PRINCIPALE_DA_INTERFACCIA_BIN, OUT_TALEC_PRINCIPALE_DA_INTERFACCIA_HEX, write=write, verbose=verbose)


def emit_talec_moduli_interfaccia_e2e(*, write: bool, verbose: bool) -> bytes:
    return _emit_interfaccia_moduli("TalecModuliConInterfacciaCanone", "talec-moduli-interfaccia-e2e", OUT_TALEC_MODULI_INTERFACCIA_E2E_BIN, OUT_TALEC_MODULI_INTERFACCIA_E2E_HEX, write=write, verbose=verbose)


def emit_talec_principale_importi_invertiti(*, write: bool, verbose: bool) -> bytes:
    return _emit_interfaccia_moduli("TalecPrincipaleImportiInvertitiCanone", "talec-principale-importi-invertiti", OUT_TALEC_PRINCIPALE_IMPORTI_INVERTITI_BIN, OUT_TALEC_PRINCIPALE_IMPORTI_INVERTITI_HEX, write=write, verbose=verbose)


def emit_talec_moduli_codegen_interfaccia(*, write: bool, verbose: bool) -> bytes:
    return _emit_interfaccia_moduli("TalecModuliCodegenInterfacciaCanone", "talec-moduli-codegen-interfaccia", OUT_TALEC_MODULI_CODEGEN_INTERFACCIA_BIN, OUT_TALEC_MODULI_CODEGEN_INTERFACCIA_HEX, write=write, verbose=verbose)


def emit_talec_principale_un_importo(*, write: bool, verbose: bool) -> bytes:
    return _emit_interfaccia_moduli("TalecPrincipaleUnImportoCanone", "talec-principale-un-importo", OUT_TALEC_PRINCIPALE_UN_IMPORTO_BIN, OUT_TALEC_PRINCIPALE_UN_IMPORTO_HEX, write=write, verbose=verbose)


def emit_talec_moduli_importi_parametrici(*, write: bool, verbose: bool) -> bytes:
    return _emit_interfaccia_moduli("TalecModuliImportiParametriciCanone", "talec-moduli-importi-parametrici", OUT_TALEC_MODULI_IMPORTI_PARAMETRICI_BIN, OUT_TALEC_MODULI_IMPORTI_PARAMETRICI_HEX, write=write, verbose=verbose)


def _emit_firme_interfaccia(ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool) -> bytes:
    """PNT-0335 Bozza: firme TALI unarie/nullarie osservabili."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nelle firme TALI: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_interfaccia_firme(*, write: bool, verbose: bool) -> bytes:
    return _emit_firme_interfaccia("TalecInterfacciaFirmeCanone", "talec-interfaccia-firme", OUT_TALEC_INTERFACCIA_FIRME_BIN, OUT_TALEC_INTERFACCIA_FIRME_HEX, write=write, verbose=verbose)


def emit_talec_principale_firma_nullaria(*, write: bool, verbose: bool) -> bytes:
    return _emit_firme_interfaccia("TalecPrincipaleFirmaNullariaCanone", "talec-principale-firma-nullaria", OUT_TALEC_PRINCIPALE_FIRMA_NULLARIA_BIN, OUT_TALEC_PRINCIPALE_FIRMA_NULLARIA_HEX, write=write, verbose=verbose)


def emit_talec_moduli_firma_nullaria(*, write: bool, verbose: bool) -> bytes:
    return _emit_firme_interfaccia("TalecModuliFirmaNullariaCanone", "talec-moduli-firma-nullaria", OUT_TALEC_MODULI_FIRMA_NULLARIA_BIN, OUT_TALEC_MODULI_FIRMA_NULLARIA_HEX, write=write, verbose=verbose)


def _emit_firme_binarie(ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool) -> bytes:
    """PNT-0336 Bozza: firma binaria omogenea e argomenti X0/X1."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nelle firme binarie: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_interfaccia_firme_binarie(*, write: bool, verbose: bool) -> bytes:
    return _emit_firme_binarie("TalecInterfacciaFirmeBinarieCanone", "talec-interfaccia-firme-binarie", OUT_TALEC_INTERFACCIA_FIRME_BINARIE_BIN, OUT_TALEC_INTERFACCIA_FIRME_BINARIE_HEX, write=write, verbose=verbose)


def emit_talec_principale_firma_binaria(*, write: bool, verbose: bool) -> bytes:
    return _emit_firme_binarie("TalecPrincipaleFirmaBinariaCanone", "talec-principale-firma-binaria", OUT_TALEC_PRINCIPALE_FIRMA_BINARIA_BIN, OUT_TALEC_PRINCIPALE_FIRMA_BINARIA_HEX, write=write, verbose=verbose)


def emit_talec_moduli_firma_binaria(*, write: bool, verbose: bool) -> bytes:
    return _emit_firme_binarie("TalecModuliFirmaBinariaCanone", "talec-moduli-firma-binaria", OUT_TALEC_MODULI_FIRMA_BINARIA_BIN, OUT_TALEC_MODULI_FIRMA_BINARIA_HEX, write=write, verbose=verbose)


def _emit_tre_moduli(ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool) -> bytes:
    """PNT-0337 Bozza: due TALI, tre oggetti e due librerie indipendenti."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE, SEED_TALEC_TRE_MODULI,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nei tre moduli: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_interfaccia_algebra_tre(*, write: bool, verbose: bool) -> bytes:
    return _emit_tre_moduli("TalecInterfacciaAlgebraTreCanone", "talec-interfaccia-algebra-tre", OUT_TALEC_INTERFACCIA_ALGEBRA_TRE_BIN, OUT_TALEC_INTERFACCIA_ALGEBRA_TRE_HEX, write=write, verbose=verbose)


def emit_talec_interfaccia_matematica_tre(*, write: bool, verbose: bool) -> bytes:
    return _emit_tre_moduli("TalecInterfacciaMatematicaTreCanone", "talec-interfaccia-matematica-tre", OUT_TALEC_INTERFACCIA_MATEMATICA_TRE_BIN, OUT_TALEC_INTERFACCIA_MATEMATICA_TRE_HEX, write=write, verbose=verbose)


def emit_talec_principale_tre(*, write: bool, verbose: bool) -> bytes:
    return _emit_tre_moduli("TalecPrincipaleTreCanone", "talec-principale-tre", OUT_TALEC_PRINCIPALE_TRE_BIN, OUT_TALEC_PRINCIPALE_TRE_HEX, write=write, verbose=verbose)


def emit_talec_tre_moduli(*, write: bool, verbose: bool) -> bytes:
    return _emit_tre_moduli("TalecTreModuliCanone", "talec-tre-moduli", OUT_TALEC_TRE_MODULI_BIN, OUT_TALEC_TRE_MODULI_HEX, write=write, verbose=verbose)


def _emit_dipendenza_transitiva(ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool) -> bytes:
    """PNT-0338 Bozza: una libreria importa e chiama un'altra libreria."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE, SEED_TALEC_TRE_MODULI,
        SEED_TALEC_DIPENDENZA_TRANSITIVA,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nella dipendenza transitiva: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_interfaccia_matematica_transitiva(*, write: bool, verbose: bool) -> bytes:
    return _emit_dipendenza_transitiva("TalecInterfacciaMatematicaTransitivaCanone", "talec-interfaccia-matematica-transitiva", OUT_TALEC_INTERFACCIA_MATEMATICA_TRANSITIVA_BIN, OUT_TALEC_INTERFACCIA_MATEMATICA_TRANSITIVA_HEX, write=write, verbose=verbose)


def emit_talec_matematica_transitiva(*, write: bool, verbose: bool) -> bytes:
    return _emit_dipendenza_transitiva("TalecMatematicaTransitivaCanone", "talec-matematica-transitiva", OUT_TALEC_MATEMATICA_TRANSITIVA_BIN, OUT_TALEC_MATEMATICA_TRANSITIVA_HEX, write=write, verbose=verbose)


def emit_talec_principale_transitivo(*, write: bool, verbose: bool) -> bytes:
    return _emit_dipendenza_transitiva("TalecPrincipaleTransitivoCanone", "talec-principale-transitivo", OUT_TALEC_PRINCIPALE_TRANSITIVO_BIN, OUT_TALEC_PRINCIPALE_TRANSITIVO_HEX, write=write, verbose=verbose)


def emit_talec_dipendenza_transitiva(*, write: bool, verbose: bool) -> bytes:
    return _emit_dipendenza_transitiva("TalecDipendenzaTransitivaCanone", "talec-dipendenza-transitiva", OUT_TALEC_DIPENDENZA_TRANSITIVA_BIN, OUT_TALEC_DIPENDENZA_TRANSITIVA_HEX, write=write, verbose=verbose)


def _emit_grafo_diamante(ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool) -> bytes:
    """PNT-0339 Bozza: due librerie condividono la stessa dipendenza."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE, SEED_TALEC_TRE_MODULI,
        SEED_TALEC_DIPENDENZA_TRANSITIVA, SEED_TALEC_GRAFO_DIAMANTE,
        SEED_TALEC_GRAFO_CINQUE,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nel grafo a diamante: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_interfaccia_calcolo_diamante(*, write: bool, verbose: bool) -> bytes:
    return _emit_grafo_diamante("TalecInterfacciaCalcoloDiamanteCanone", "talec-interfaccia-calcolo-diamante", OUT_TALEC_INTERFACCIA_CALCOLO_DIAMANTE_BIN, OUT_TALEC_INTERFACCIA_CALCOLO_DIAMANTE_HEX, write=write, verbose=verbose)


def emit_talec_calcolo_diamante(*, write: bool, verbose: bool) -> bytes:
    return _emit_grafo_diamante("TalecCalcoloDiamanteCanone", "talec-calcolo-diamante", OUT_TALEC_CALCOLO_DIAMANTE_BIN, OUT_TALEC_CALCOLO_DIAMANTE_HEX, write=write, verbose=verbose)


def emit_talec_principale_diamante(*, write: bool, verbose: bool) -> bytes:
    return _emit_grafo_diamante("TalecPrincipaleDiamanteCanone", "talec-principale-diamante", OUT_TALEC_PRINCIPALE_DIAMANTE_BIN, OUT_TALEC_PRINCIPALE_DIAMANTE_HEX, write=write, verbose=verbose)


def emit_talec_grafo_diamante(*, write: bool, verbose: bool) -> bytes:
    return _emit_grafo_diamante("TalecGrafoDiamanteCanone", "talec-grafo-diamante", OUT_TALEC_GRAFO_DIAMANTE_BIN, OUT_TALEC_GRAFO_DIAMANTE_HEX, write=write, verbose=verbose)


def emit_taleld_ordine_oggetti(*, write: bool, verbose: bool) -> bytes:
    """PNT-0340 Bozza: normalizzazione dell'ordine dei quattro TALO."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE, SEED_TALEC_TRE_MODULI,
        SEED_TALEC_DIPENDENZA_TRANSITIVA, SEED_TALEC_GRAFO_DIAMANTE,
        SEED_TALELD_ORDINE_OGGETTI,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nell'ordine oggetti: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry("TaleldGrafoDiamanteSenzaOrdineCanone")
    if verbose:
        print(f"taleld-ordine-oggetti.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso=TaleldGrafoDiamanteSenzaOrdineCanone")
    if len(blob) > 0x10000:
        raise RuntimeError("taleld-ordine-oggetti oltre FILE_CAP")
    if write:
        OUT_TALELD_ORDINE_OGGETTI_BIN.write_bytes(blob)
        OUT_TALELD_ORDINE_OGGETTI_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_taleld_pacchetto_oggetti(*, write: bool, verbose: bool) -> bytes:
    """PNT-0341 Bozza: pacchetto TALP v1 dei quattro TALO."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE, SEED_TALEC_TRE_MODULI,
        SEED_TALEC_DIPENDENZA_TRANSITIVA, SEED_TALEC_GRAFO_DIAMANTE,
        SEED_TALELD_ORDINE_OGGETTI, SEED_TALELD_PACCHETTO_OGGETTI,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nel pacchetto oggetti: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry("TaleldPacchettoOggettiCanone")
    if verbose:
        print(f"taleld-pacchetto-oggetti.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso=TaleldPacchettoOggettiCanone")
    if len(blob) > 0x10000:
        raise RuntimeError("taleld-pacchetto-oggetti oltre FILE_CAP")
    if write:
        OUT_TALELD_PACCHETTO_OGGETTI_BIN.write_bytes(blob)
        OUT_TALELD_PACCHETTO_OGGETTI_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def _emit_taleld_pacchetto_parametrico(
    ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool
) -> bytes:
    """Abbassa un ingresso TALP v2 del candidato PNT-0342."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE, SEED_TALEC_TRE_MODULI,
        SEED_TALEC_DIPENDENZA_TRANSITIVA, SEED_TALEC_GRAFO_DIAMANTE,
        SEED_TALELD_ORDINE_OGGETTI, SEED_TALELD_PACCHETTO_OGGETTI,
        SEED_TALELD_PACCHETTO_PARAMETRICO,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nel pacchetto parametrico: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_taleld_pacchetto_parametrico_due(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_pacchetto_parametrico("TaleldPacchettoParametricoDueCanone", "taleld-pacchetto-parametrico-due", OUT_TALELD_PACCHETTO_PARAMETRICO_DUE_BIN, OUT_TALELD_PACCHETTO_PARAMETRICO_DUE_HEX, write=write, verbose=verbose)


def emit_taleld_pacchetto_parametrico_tre(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_pacchetto_parametrico("TaleldPacchettoParametricoTreCanone", "taleld-pacchetto-parametrico-tre", OUT_TALELD_PACCHETTO_PARAMETRICO_TRE_BIN, OUT_TALELD_PACCHETTO_PARAMETRICO_TRE_HEX, write=write, verbose=verbose)


def emit_taleld_pacchetto_parametrico(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_pacchetto_parametrico("TaleldPacchettoParametricoCanone", "taleld-pacchetto-parametrico", OUT_TALELD_PACCHETTO_PARAMETRICO_BIN, OUT_TALELD_PACCHETTO_PARAMETRICO_HEX, write=write, verbose=verbose)


def emit_taleld_grafo_metadati(*, write: bool, verbose: bool) -> bytes:
    """PNT-0343 Bozza: deriva il diamante dalle sezioni SIMBOLI/STRINGHE."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE, SEED_TALEC_TRE_MODULI,
        SEED_TALEC_DIPENDENZA_TRANSITIVA, SEED_TALEC_GRAFO_DIAMANTE,
        SEED_TALELD_ORDINE_OGGETTI, SEED_TALELD_GRAFO_METADATI,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nel grafo da metadati: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    ingresso = "TaleldGrafoDaMetadatiCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"taleld-grafo-metadati.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("taleld-grafo-metadati oltre FILE_CAP")
    if write:
        OUT_TALELD_GRAFO_METADATI_BIN.write_bytes(blob)
        OUT_TALELD_GRAFO_METADATI_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_taleld_ordinamento_topologico(*, write: bool, verbose: bool) -> bytes:
    """PNT-0344 Bozza: piano topologico deterministico da simboli TALO."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE, SEED_TALEC_TRE_MODULI,
        SEED_TALEC_DIPENDENZA_TRANSITIVA, SEED_TALEC_GRAFO_DIAMANTE,
        SEED_TALELD_ORDINE_OGGETTI, SEED_TALELD_GRAFO_METADATI,
        SEED_TALELD_ORDINAMENTO_TOPOLOGICO,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nell'ordinamento topologico: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    ingresso = "TaleldGrafoTopologicoCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"taleld-ordinamento-topologico.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("taleld-ordinamento-topologico oltre FILE_CAP")
    if write:
        OUT_TALELD_ORDINAMENTO_TOPOLOGICO_BIN.write_bytes(blob)
        OUT_TALELD_ORDINAMENTO_TOPOLOGICO_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def _emit_taleld_piano_parametrico(
    ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool
) -> bytes:
    """Abbassa un ingresso del piano parametrico candidato PNT-0345."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE, SEED_TALEC_TRE_MODULI,
        SEED_TALEC_DIPENDENZA_TRANSITIVA, SEED_TALEC_GRAFO_DIAMANTE,
        SEED_TALELD_ORDINE_OGGETTI, SEED_TALELD_GRAFO_METADATI,
        SEED_TALELD_ORDINAMENTO_TOPOLOGICO, SEED_TALELD_PIANO_PARAMETRICO,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nel piano parametrico: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_taleld_piano_parametrico_due(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_piano_parametrico("TaleldPianoParametricoDueCanone", "taleld-piano-parametrico-due", OUT_TALELD_PIANO_PARAMETRICO_DUE_BIN, OUT_TALELD_PIANO_PARAMETRICO_DUE_HEX, write=write, verbose=verbose)


def emit_taleld_piano_parametrico_tre(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_piano_parametrico("TaleldPianoParametricoTreCanone", "taleld-piano-parametrico-tre", OUT_TALELD_PIANO_PARAMETRICO_TRE_BIN, OUT_TALELD_PIANO_PARAMETRICO_TRE_HEX, write=write, verbose=verbose)


def emit_taleld_piano_parametrico(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_piano_parametrico("TaleldPianoParametricoCanone", "taleld-piano-parametrico", OUT_TALELD_PIANO_PARAMETRICO_BIN, OUT_TALELD_PIANO_PARAMETRICO_HEX, write=write, verbose=verbose)


def _emit_taleld_pacchetto_topologico(
    ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool
) -> bytes:
    """Abbassa un ingresso TALP v2 topologico candidato PNT-0346."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE, SEED_TALEC_TRE_MODULI,
        SEED_TALEC_DIPENDENZA_TRANSITIVA, SEED_TALEC_GRAFO_DIAMANTE,
        SEED_TALEC_GRAFO_CINQUE,
        SEED_TALELD_ORDINE_OGGETTI, SEED_TALELD_PACCHETTO_OGGETTI,
        SEED_TALELD_PACCHETTO_PARAMETRICO, SEED_TALELD_GRAFO_METADATI,
        SEED_TALELD_ORDINAMENTO_TOPOLOGICO, SEED_TALELD_PIANO_PARAMETRICO,
        SEED_TALELD_EMISSIONE_GENERALE, SEED_TALELD_PACCHETTO_TOPOLOGICO,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nel pacchetto topologico: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_taleld_pacchetto_topologico_due(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_pacchetto_topologico("TaleldPacchettoTopologicoDueCanone", "taleld-pacchetto-topologico-due", OUT_TALELD_PACCHETTO_TOPOLOGICO_DUE_BIN, OUT_TALELD_PACCHETTO_TOPOLOGICO_DUE_HEX, write=write, verbose=verbose)


def emit_taleld_pacchetto_topologico_tre(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_pacchetto_topologico("TaleldPacchettoTopologicoTreCanone", "taleld-pacchetto-topologico-tre", OUT_TALELD_PACCHETTO_TOPOLOGICO_TRE_BIN, OUT_TALELD_PACCHETTO_TOPOLOGICO_TRE_HEX, write=write, verbose=verbose)


def emit_taleld_pacchetto_topologico(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_pacchetto_topologico("TaleldPacchettoTopologicoCanone", "taleld-pacchetto-topologico", OUT_TALELD_PACCHETTO_TOPOLOGICO_BIN, OUT_TALELD_PACCHETTO_TOPOLOGICO_HEX, write=write, verbose=verbose)


def emit_taleld_pacchetto_topologico_cinque(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_pacchetto_topologico("TaleldPacchettoTopologicoCinqueCanone", "taleld-pacchetto-topologico-cinque", OUT_TALELD_PACCHETTO_TOPOLOGICO_CINQUE_BIN, OUT_TALELD_PACCHETTO_TOPOLOGICO_CINQUE_HEX, write=write, verbose=verbose)


def _emit_taleld_emissione_generale(
    ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool
) -> bytes:
    """Abbassa un ingresso dell'emettitore generale candidato PNT-0347."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE, SEED_TALEC_TRE_MODULI,
        SEED_TALEC_DIPENDENZA_TRANSITIVA, SEED_TALEC_GRAFO_DIAMANTE,
        SEED_TALEC_GRAFO_CINQUE,
        SEED_TALELD_ORDINE_OGGETTI, SEED_TALELD_GRAFO_METADATI,
        SEED_TALELD_ORDINAMENTO_TOPOLOGICO, SEED_TALELD_PIANO_PARAMETRICO,
        SEED_TALELD_EMISSIONE_GENERALE,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nell'emissione generale: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_taleld_emissione_generale_due(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_emissione_generale("TaleldEmissioneGeneraleDueCanone", "taleld-emissione-generale-due", OUT_TALELD_EMISSIONE_GENERALE_DUE_BIN, OUT_TALELD_EMISSIONE_GENERALE_DUE_HEX, write=write, verbose=verbose)


def emit_taleld_emissione_generale_tre(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_emissione_generale("TaleldEmissioneGeneraleTreCanone", "taleld-emissione-generale-tre", OUT_TALELD_EMISSIONE_GENERALE_TRE_BIN, OUT_TALELD_EMISSIONE_GENERALE_TRE_HEX, write=write, verbose=verbose)


def emit_taleld_emissione_generale(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_emissione_generale("TaleldEmissioneGeneraleCanone", "taleld-emissione-generale", OUT_TALELD_EMISSIONE_GENERALE_BIN, OUT_TALELD_EMISSIONE_GENERALE_HEX, write=write, verbose=verbose)


def emit_taleld_emissione_generale_cinque(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_emissione_generale("TaleldEmissioneGeneraleCinqueCanone", "taleld-emissione-generale-cinque", OUT_TALELD_EMISSIONE_GENERALE_CINQUE_BIN, OUT_TALELD_EMISSIONE_GENERALE_CINQUE_HEX, write=write, verbose=verbose)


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
        "--talec-variabili-e2e",
        action="store_true",
        help="emetti catena variabili completa da sorgente a Mach-O",
    )
    ap.add_argument(
        "--talec-variabili-frontend",
        action="store_true",
        help="emetti frontend variabili Seed fino a TALE-0 T0V1",
    )
    ap.add_argument("--talec-selezione-e2e", action="store_true", help="emetti catena selezione completa")
    ap.add_argument("--talec-selezione-frontend", action="store_true", help="emetti frontend selezione T0S1")
    ap.add_argument("--talec-controllo-e2e", action="store_true", help="emetti catena controllo completa")
    ap.add_argument("--talec-controllo-frontend", action="store_true", help="emetti frontend controllo T0C1")
    ap.add_argument("--talec-ri-minima", action="store_true", help="emetti traduttore TALE-0 → RIM1 PNT-0350")
    ap.add_argument("--talec-ri-minima-e2e", action="store_true", help="emetti catena sorgente → RIM1 → Mach-O PNT-0350")
    ap.add_argument("--talec-ri-minima-backend-e2e", action="store_true", help="emetti lo stadio separato RIM1 → Mach-O")
    ap.add_argument("--ri-input", type=Path, help="file RIM1 esterno per la parte posteriore separata")
    ap.add_argument("--talec-iterazione-e2e", action="store_true", help="emetti catena iterazione completa")
    ap.add_argument("--talec-iterazione-frontend", action="store_true", help="emetti frontend iterazione T0I1")
    ap.add_argument("--talec-dati-e2e", action="store_true", help="emetti catena dati completa")
    ap.add_argument("--talec-dati-frontend", action="store_true", help="emetti frontend dati T0D1")
    ap.add_argument("--talec-aggregati-e2e", action="store_true", help="emetti catena aggregati completa")
    ap.add_argument("--talec-aggregati-frontend", action="store_true", help="emetti frontend aggregati T0A1")
    ap.add_argument("--talec-passaggio-aggregati-e2e", action="store_true", help="emetti catena passaggio aggregati completa")
    ap.add_argument("--talec-passaggio-aggregati-frontend", action="store_true", help="emetti frontend passaggio aggregati T0P1")
    ap.add_argument("--talec-memoria-e2e", action="store_true", help="emetti catena memoria posseduta completa")
    ap.add_argument("--talec-memoria-frontend", action="store_true", help="emetti frontend memoria posseduta T0M1")
    ap.add_argument("--talec-prestiti-e2e", action="store_true", help="emetti catena prestito immutabile completa")
    ap.add_argument("--talec-prestiti-frontend", action="store_true", help="emetti frontend prestito immutabile T0R1")
    ap.add_argument("--talec-doppio-prestito-e2e", action="store_true", help="emetti catena con due prestiti immutabili completa")
    ap.add_argument("--talec-doppio-prestito-frontend", action="store_true", help="emetti frontend doppio prestito T0B1")
    ap.add_argument("--talec-modulo-libreria", action="store_true", help="emetti l'oggetto libreria TALO PNT-0329")
    ap.add_argument("--talec-modulo-principale", action="store_true", help="emetti l'oggetto principale TALO PNT-0329")
    ap.add_argument("--taleld-moduli", action="store_true", help="emetti il collegatore Seed dei due oggetti PNT-0329")
    ap.add_argument("--talec-modulo-libreria-sorgente", action="store_true", help="compila il sorgente libreria PNT-0330")
    ap.add_argument("--talec-modulo-principale-sorgente", action="store_true", help="compila il sorgente principale PNT-0330")
    ap.add_argument("--talec-moduli-sorgente-e2e", action="store_true", help="compila e collega i due sorgenti PNT-0330")
    ap.add_argument("--talec-modulo-libreria-multipla", action="store_true", help="compila la libreria a due simboli PNT-0331")
    ap.add_argument("--talec-modulo-principale-multiplo", action="store_true", help="compila il principale a due usi PNT-0331")
    ap.add_argument("--talec-moduli-multipli-e2e", action="store_true", help="compila e collega il profilo PNT-0331")
    ap.add_argument("--talec-interfaccia-matematica", action="store_true", help="emetti l'interfaccia TALI PNT-0332")
    ap.add_argument("--talec-principale-da-interfaccia", action="store_true", help="compila il principale consumando TALI PNT-0332")
    ap.add_argument("--talec-moduli-interfaccia-e2e", action="store_true", help="compila e collega passando per TALI PNT-0332")
    ap.add_argument("--talec-principale-importi-invertiti", action="store_true", help="emetti il TALO con ordine importi PNT-0333")
    ap.add_argument("--talec-moduli-codegen-interfaccia", action="store_true", help="emetti la catena name-driven PNT-0333")
    ap.add_argument("--talec-principale-un-importo", action="store_true", help="emetti il TALO parametrico a un importo PNT-0334")
    ap.add_argument("--talec-moduli-importi-parametrici", action="store_true", help="emetti la catena parametrica PNT-0334")
    ap.add_argument("--talec-interfaccia-firme", action="store_true", help="emetti TALI a firme miste PNT-0335")
    ap.add_argument("--talec-principale-firma-nullaria", action="store_true", help="emetti TALO con chiamata nullaria PNT-0335")
    ap.add_argument("--talec-moduli-firma-nullaria", action="store_true", help="emetti catena a firma nullaria PNT-0335")
    ap.add_argument("--talec-interfaccia-firme-binarie", action="store_true", help="emetti TALI con firma binaria PNT-0336")
    ap.add_argument("--talec-principale-firma-binaria", action="store_true", help="emetti TALO con chiamata binaria PNT-0336")
    ap.add_argument("--talec-moduli-firma-binaria", action="store_true", help="emetti catena a firma binaria PNT-0336")
    ap.add_argument("--talec-interfaccia-algebra-tre", action="store_true", help="emetti TALI algebra PNT-0337")
    ap.add_argument("--talec-interfaccia-matematica-tre", action="store_true", help="emetti TALI matematica PNT-0337")
    ap.add_argument("--talec-principale-tre", action="store_true", help="emetti principale a due interfacce PNT-0337")
    ap.add_argument("--talec-tre-moduli", action="store_true", help="emetti catena a tre moduli PNT-0337")
    ap.add_argument("--talec-interfaccia-matematica-transitiva", action="store_true", help="emetti TALI matematica PNT-0338")
    ap.add_argument("--talec-matematica-transitiva", action="store_true", help="emetti libreria con importo PNT-0338")
    ap.add_argument("--talec-principale-transitivo", action="store_true", help="emetti principale transitivo PNT-0338")
    ap.add_argument("--talec-dipendenza-transitiva", action="store_true", help="emetti catena transitiva PNT-0338")
    ap.add_argument("--talec-interfaccia-calcolo-diamante", action="store_true", help="emetti TALI calcolo PNT-0339")
    ap.add_argument("--talec-calcolo-diamante", action="store_true", help="emetti ramo calcolo PNT-0339")
    ap.add_argument("--talec-principale-diamante", action="store_true", help="emetti principale del diamante PNT-0339")
    ap.add_argument("--talec-grafo-diamante", action="store_true", help="emetti catena a diamante PNT-0339")
    ap.add_argument("--taleld-ordine-oggetti", action="store_true", help="emetti linker indipendente dall'ordine PNT-0340")
    ap.add_argument("--taleld-pacchetto-oggetti", action="store_true", help="emetti linker da pacchetto TALP PNT-0341")
    ap.add_argument("--taleld-pacchetto-parametrico", action="store_true", help="emetti linker TALP parametrico PNT-0342")
    ap.add_argument("--taleld-pacchetto-parametrico-due", action="store_true", help="emetti profilo TALP v2 a due TALO")
    ap.add_argument("--taleld-pacchetto-parametrico-tre", action="store_true", help="emetti profilo TALP v2 a tre TALO")
    ap.add_argument("--taleld-grafo-metadati", action="store_true", help="emetti linker guidato dai metadati PNT-0343")
    ap.add_argument("--taleld-ordinamento-topologico", action="store_true", help="emetti linker con piano topologico PNT-0344")
    ap.add_argument("--taleld-piano-parametrico", action="store_true", help="emetti piano topologico N=4 PNT-0345")
    ap.add_argument("--taleld-piano-parametrico-due", action="store_true", help="emetti piano topologico N=2 PNT-0345")
    ap.add_argument("--taleld-piano-parametrico-tre", action="store_true", help="emetti piano topologico N=3 PNT-0345")
    ap.add_argument("--taleld-pacchetto-topologico", action="store_true", help="emetti TALP topologico N=4 PNT-0346")
    ap.add_argument("--taleld-pacchetto-topologico-due", action="store_true", help="emetti TALP topologico N=2 PNT-0346")
    ap.add_argument("--taleld-pacchetto-topologico-tre", action="store_true", help="emetti TALP topologico N=3 PNT-0346")
    ap.add_argument("--taleld-pacchetto-topologico-cinque", action="store_true", help="emetti TALP topologico N=5 PNT-0349")
    ap.add_argument("--taleld-emissione-generale", action="store_true", help="emetti linker generale N=4 PNT-0347")
    ap.add_argument("--taleld-emissione-generale-due", action="store_true", help="emetti linker generale N=2 PNT-0347")
    ap.add_argument("--taleld-emissione-generale-tre", action="store_true", help="emetti linker generale N=3 PNT-0347")
    ap.add_argument("--taleld-emissione-generale-cinque", action="store_true", help="emetti linker generale N=5 PNT-0348")
    ap.add_argument(
        "--talec-funzioni-frontend",
        action="store_true",
        help="emetti frontend funzioni Seed fino a TALE-0",
    )
    ap.add_argument(
        "--talec-tale0-semantica",
        action="store_true",
        help="emetti trasformatore Seed da forme storiche o sorgente diretto → T0Z1 PNT-0365/0367/0372…0411",
    )
    ap.add_argument(
        "--talec-rig1",
        action="store_true",
        help="emetti abbassatore Seed T0Z1 → RIG1 PNT-0366",
    )
    ap.add_argument(
        "--talec-rig1-validatore",
        action="store_true",
        help="emetti validatore strutturale e semantico Seed RIG1 PNT-0366",
    )
    ap.add_argument(
        "--talec-rig1-backend",
        action="store_true",
        help="emetti parte posteriore Seed RIG1 → AArch64/TALO PNT-0364/0366",
    )
    ap.add_argument(
        "--rig1-input",
        type=Path,
        help="file RIG1 esterno per la parte posteriore RIG1",
    )
    ap.add_argument(
        "--taleld-rig1",
        action="store_true",
        help="emetti collegatore Seed separato TALO RIG1 → Mach-O",
    )
    ap.add_argument(
        "--talo-input",
        type=Path,
        help="file TALO esterno per il collegatore RIG1",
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
                args.talec_tale0_semantica,
                args.talec_rig1,
                args.talec_rig1_validatore,
                args.talec_rig1_backend,
                args.taleld_rig1,
                args.talec_funzioni,
                args.talec_funzioni_macho,
                args.talec_variabili_e2e,
                args.talec_variabili_frontend,
                args.talec_selezione_e2e,
                args.talec_selezione_frontend,
                args.talec_controllo_e2e,
                args.talec_controllo_frontend,
                args.talec_ri_minima,
                args.talec_ri_minima_e2e,
                args.talec_ri_minima_backend_e2e,
                args.talec_iterazione_e2e,
                args.talec_iterazione_frontend,
                args.talec_dati_e2e,
                args.talec_dati_frontend,
                args.talec_aggregati_e2e,
                args.talec_aggregati_frontend,
                args.talec_passaggio_aggregati_e2e,
                args.talec_passaggio_aggregati_frontend,
                args.talec_memoria_e2e,
                args.talec_memoria_frontend,
                args.talec_prestiti_e2e,
                args.talec_prestiti_frontend,
                args.talec_doppio_prestito_e2e,
                args.talec_doppio_prestito_frontend,
                args.talec_modulo_libreria,
                args.talec_modulo_principale,
                args.taleld_moduli,
                args.talec_modulo_libreria_sorgente,
                args.talec_modulo_principale_sorgente,
                args.talec_moduli_sorgente_e2e,
                args.talec_modulo_libreria_multipla,
                args.talec_modulo_principale_multiplo,
                args.talec_moduli_multipli_e2e,
                args.talec_interfaccia_matematica,
                args.talec_principale_da_interfaccia,
                args.talec_moduli_interfaccia_e2e,
                args.talec_principale_importi_invertiti,
                args.talec_moduli_codegen_interfaccia,
                args.talec_principale_un_importo,
                args.talec_moduli_importi_parametrici,
                args.talec_interfaccia_firme,
                args.talec_principale_firma_nullaria,
                args.talec_moduli_firma_nullaria,
                args.talec_interfaccia_firme_binarie,
                args.talec_principale_firma_binaria,
                args.talec_moduli_firma_binaria,
                args.talec_interfaccia_algebra_tre,
                args.talec_interfaccia_matematica_tre,
                args.talec_principale_tre,
                args.talec_tre_moduli,
                args.talec_interfaccia_matematica_transitiva,
                args.talec_matematica_transitiva,
                args.talec_principale_transitivo,
                args.talec_dipendenza_transitiva,
                args.talec_interfaccia_calcolo_diamante,
                args.talec_calcolo_diamante,
                args.talec_principale_diamante,
                args.talec_grafo_diamante,
                args.taleld_ordine_oggetti,
                args.taleld_pacchetto_oggetti,
                args.taleld_pacchetto_parametrico,
                args.taleld_pacchetto_parametrico_due,
                args.taleld_pacchetto_parametrico_tre,
                args.taleld_grafo_metadati,
                args.taleld_ordinamento_topologico,
                args.taleld_piano_parametrico,
                args.taleld_piano_parametrico_due,
                args.taleld_piano_parametrico_tre,
                args.taleld_pacchetto_topologico,
                args.taleld_pacchetto_topologico_due,
                args.taleld_pacchetto_topologico_tre,
                args.taleld_pacchetto_topologico_cinque,
                args.taleld_emissione_generale,
                args.taleld_emissione_generale_due,
                args.taleld_emissione_generale_tre,
                args.taleld_emissione_generale_cinque,
            )
        )
        if flags > 1:
            print(
                "FAIL: un solo flag tra --talec / --talec-talo / "
                "--abbassa-talec / --taleld-strutturato / "
                "--abbassa-taleld-strutturato / --talec-funzioni-frontend / "
                "--talec-funzioni / --talec-funzioni-macho / --talec-funzioni-e2e / "
                "--talec-variabili-frontend / --talec-variabili-e2e / "
                "--talec-selezione-frontend / --talec-selezione-e2e / "
                "--talec-controllo-frontend / --talec-controllo-e2e / "
                "--talec-iterazione-frontend / --talec-iterazione-e2e / "
                "--talec-dati-frontend / --talec-dati-e2e / "
                "--talec-aggregati-frontend / --talec-aggregati-e2e / "
                "--talec-passaggio-aggregati-frontend / --talec-passaggio-aggregati-e2e / "
                "--talec-memoria-frontend / --talec-memoria-e2e / "
                "--talec-prestiti-frontend / --talec-prestiti-e2e / "
                "--talec-doppio-prestito-frontend / --talec-doppio-prestito-e2e / "
                "--talec-modulo-libreria / --talec-modulo-principale / --taleld-moduli / "
                "--talec-modulo-libreria-sorgente / --talec-modulo-principale-sorgente / "
                "--talec-moduli-sorgente-e2e / --talec-modulo-libreria-multipla / "
                "--talec-modulo-principale-multiplo / --talec-moduli-multipli-e2e"
                " / --talec-interfaccia-matematica / --talec-principale-da-interfaccia / "
                "--talec-moduli-interfaccia-e2e / --talec-principale-importi-invertiti / "
                "--talec-moduli-codegen-interfaccia / --talec-principale-un-importo / "
                "--talec-moduli-importi-parametrici / --talec-interfaccia-firme / "
                "--talec-principale-firma-nullaria / --talec-moduli-firma-nullaria / "
                "--talec-interfaccia-firme-binarie / --talec-principale-firma-binaria / "
                "--talec-moduli-firma-binaria / --talec-interfaccia-algebra-tre / "
                "--talec-interfaccia-matematica-tre / --talec-principale-tre / --talec-tre-moduli / "
                "--talec-interfaccia-matematica-transitiva / --talec-matematica-transitiva / "
                "--talec-principale-transitivo / --talec-dipendenza-transitiva",
                "--talec-interfaccia-calcolo-diamante / --talec-calcolo-diamante / "
                "--talec-principale-diamante / --talec-grafo-diamante",
                "--taleld-ordine-oggetti",
                "--taleld-pacchetto-oggetti",
                "--taleld-pacchetto-parametrico",
                "--taleld-pacchetto-parametrico-due / --taleld-pacchetto-parametrico-tre",
                "--taleld-grafo-metadati",
                "--taleld-ordinamento-topologico",
                "--taleld-piano-parametrico",
                "--taleld-piano-parametrico-due / --taleld-piano-parametrico-tre",
                "--taleld-pacchetto-topologico",
                "--taleld-pacchetto-topologico-due / --taleld-pacchetto-topologico-tre",
                "--taleld-emissione-generale",
                "--taleld-emissione-generale-due / --taleld-emissione-generale-tre",
                "--taleld-emissione-generale-cinque",
                file=sys.stderr,
            )
            return 2
        if args.ri_input is not None and not args.talec_ri_minima_backend_e2e:
            print("FAIL: --ri-input richiede --talec-ri-minima-backend-e2e", file=sys.stderr)
            return 2
        if args.rig1_input is not None and not args.talec_rig1_backend:
            print("FAIL: --rig1-input richiede --talec-rig1-backend", file=sys.stderr)
            return 2
        if args.talo_input is not None and not args.taleld_rig1:
            print("FAIL: --talo-input richiede --taleld-rig1", file=sys.stderr)
            return 2
        if args.talec_ri_minima_backend_e2e:
            input_ri = args.ri_input.read_bytes() if args.ri_input is not None else None
            emit_talec_ri_minima_backend_e2e(
                write=args.write,
                verbose=args.verbose or args.write,
                input_ri=input_ri,
            )
        elif args.talec_ri_minima_e2e:
            emit_talec_ri_minima_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_ri_minima:
            emit_talec_ri_minima(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_pacchetto_topologico_cinque:
            emit_taleld_pacchetto_topologico_cinque(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_emissione_generale_cinque:
            emit_taleld_emissione_generale_cinque(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_emissione_generale_due:
            emit_taleld_emissione_generale_due(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_emissione_generale_tre:
            emit_taleld_emissione_generale_tre(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_emissione_generale:
            emit_taleld_emissione_generale(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_pacchetto_topologico_due:
            emit_taleld_pacchetto_topologico_due(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_pacchetto_topologico_tre:
            emit_taleld_pacchetto_topologico_tre(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_pacchetto_topologico:
            emit_taleld_pacchetto_topologico(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_piano_parametrico_due:
            emit_taleld_piano_parametrico_due(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_piano_parametrico_tre:
            emit_taleld_piano_parametrico_tre(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_piano_parametrico:
            emit_taleld_piano_parametrico(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_ordinamento_topologico:
            emit_taleld_ordinamento_topologico(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_grafo_metadati:
            emit_taleld_grafo_metadati(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_pacchetto_parametrico_due:
            emit_taleld_pacchetto_parametrico_due(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_pacchetto_parametrico_tre:
            emit_taleld_pacchetto_parametrico_tre(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_pacchetto_parametrico:
            emit_taleld_pacchetto_parametrico(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_pacchetto_oggetti:
            emit_taleld_pacchetto_oggetti(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_ordine_oggetti:
            emit_taleld_ordine_oggetti(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_grafo_diamante:
            emit_talec_grafo_diamante(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_principale_diamante:
            emit_talec_principale_diamante(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_calcolo_diamante:
            emit_talec_calcolo_diamante(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_interfaccia_calcolo_diamante:
            emit_talec_interfaccia_calcolo_diamante(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_dipendenza_transitiva:
            emit_talec_dipendenza_transitiva(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_principale_transitivo:
            emit_talec_principale_transitivo(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_matematica_transitiva:
            emit_talec_matematica_transitiva(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_interfaccia_matematica_transitiva:
            emit_talec_interfaccia_matematica_transitiva(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_tre_moduli:
            emit_talec_tre_moduli(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_principale_tre:
            emit_talec_principale_tre(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_interfaccia_matematica_tre:
            emit_talec_interfaccia_matematica_tre(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_interfaccia_algebra_tre:
            emit_talec_interfaccia_algebra_tre(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_moduli_firma_binaria:
            emit_talec_moduli_firma_binaria(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_principale_firma_binaria:
            emit_talec_principale_firma_binaria(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_interfaccia_firme_binarie:
            emit_talec_interfaccia_firme_binarie(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_moduli_firma_nullaria:
            emit_talec_moduli_firma_nullaria(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_principale_firma_nullaria:
            emit_talec_principale_firma_nullaria(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_interfaccia_firme:
            emit_talec_interfaccia_firme(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_moduli_importi_parametrici:
            emit_talec_moduli_importi_parametrici(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_principale_un_importo:
            emit_talec_principale_un_importo(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_moduli_codegen_interfaccia:
            emit_talec_moduli_codegen_interfaccia(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_principale_importi_invertiti:
            emit_talec_principale_importi_invertiti(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_moduli_interfaccia_e2e:
            emit_talec_moduli_interfaccia_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_principale_da_interfaccia:
            emit_talec_principale_da_interfaccia(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_interfaccia_matematica:
            emit_talec_interfaccia_matematica(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_moduli_multipli_e2e:
            emit_talec_moduli_multipli_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_modulo_principale_multiplo:
            emit_talec_modulo_principale_multiplo(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_modulo_libreria_multipla:
            emit_talec_modulo_libreria_multipla(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_moduli_sorgente_e2e:
            emit_talec_moduli_sorgente_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_modulo_principale_sorgente:
            emit_talec_modulo_principale_sorgente(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_modulo_libreria_sorgente:
            emit_talec_modulo_libreria_sorgente(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_moduli:
            emit_taleld_moduli(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_modulo_principale:
            emit_talec_modulo_principale(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_modulo_libreria:
            emit_talec_modulo_libreria(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_doppio_prestito_e2e:
            emit_talec_doppio_prestito_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_doppio_prestito_frontend:
            emit_talec_doppio_prestito_frontend(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_prestiti_e2e:
            emit_talec_prestiti_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_prestiti_frontend:
            emit_talec_prestiti_frontend(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_memoria_e2e:
            emit_talec_memoria_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_memoria_frontend:
            emit_talec_memoria_frontend(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_passaggio_aggregati_e2e:
            emit_talec_passaggio_aggregati_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_passaggio_aggregati_frontend:
            emit_talec_passaggio_aggregati_frontend(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_aggregati_e2e:
            emit_talec_aggregati_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_aggregati_frontend:
            emit_talec_aggregati_frontend(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_dati_e2e:
            emit_talec_dati_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_dati_frontend:
            emit_talec_dati_frontend(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_iterazione_e2e:
            emit_talec_iterazione_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_iterazione_frontend:
            emit_talec_iterazione_frontend(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_controllo_e2e:
            emit_talec_controllo_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_controllo_frontend:
            emit_talec_controllo_frontend(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_selezione_e2e:
            emit_talec_selezione_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_selezione_frontend:
            emit_talec_selezione_frontend(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_variabili_e2e:
            emit_talec_variabili_e2e(
                write=args.write, verbose=args.verbose or args.write
            )
        elif args.talec_variabili_frontend:
            emit_talec_variabili_frontend(
                write=args.write, verbose=args.verbose or args.write
            )
        elif args.talec_funzioni_e2e:
            emit_talec_funzioni_e2e(
                write=args.write, verbose=args.verbose or args.write
            )
        elif args.talec_funzioni_frontend:
            emit_talec_funzioni_frontend(
                write=args.write, verbose=args.verbose or args.write
            )
        elif args.talec_tale0_semantica:
            emit_talec_tale0_semantica(
                write=args.write, verbose=args.verbose or args.write
            )
        elif args.talec_rig1:
            emit_talec_rig1(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_rig1_validatore:
            emit_talec_rig1_validatore(
                write=args.write, verbose=args.verbose or args.write
            )
        elif args.talec_rig1_backend:
            payload = args.rig1_input.read_bytes() if args.rig1_input else None
            emit_talec_rig1_backend(
                write=args.write,
                verbose=args.verbose or args.write,
                input_rig1=payload,
            )
        elif args.taleld_rig1:
            payload = args.talo_input.read_bytes() if args.talo_input else None
            emit_taleld_rig1(
                write=args.write,
                verbose=args.verbose or args.write,
                input_talo=payload,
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

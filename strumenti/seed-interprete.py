#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""
seed-interprete.py — interprete TALE-Seed v1 minimo (Onda C / PNT-0010).

Esegue il sottoinsieme Seed usato da taleas.seed / taleld.seed (profilo exit42)
e confronta i byte con i golden autoritativi.

NON è taleas. NON è taleld. NON abilita TOOLCHAIN_READY.
È un oracolo/bootstrap verificabile, analogo a macho42-ref.py (PNT-0005 §5.5).
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

# Catene F3 lunghe (N≳54) eccedono il tetto di default (~1000) del
# chiamante ricorsivo Seed→Seed sull'oracolo host; alza in modo deterministico.
_SEED_RECURSION = 10000
if sys.getrecursionlimit() < _SEED_RECURSION:
    sys.setrecursionlimit(_SEED_RECURSION)

ROOT = Path(__file__).resolve().parent.parent
SEED_DIR = ROOT / "src" / "seed"
VETTORI = ROOT / "docs" / "normativa" / "vettori"

OPS_MUL = {"per", "diviso"}
OPS_ADD = {"più", "meno"}
OPS_CMP = {"uguale", "diverso", "minore", "maggiore"}
KEYWORDS = {
    "procedura",
    "sia",
    "se",
    "allora",
    "altrimenti",
    "mentre",
    "ripeti",
    "restituisce",
    "Naturale8",
    "Naturale16",
    "Naturale32",
    "Naturale64",
    "Byte",
    "Elenco",
}


class SeedError(Exception):
    pass


class ReturnValue(Exception):
    def __init__(self, value: Any) -> None:
        self.value = value


# --- Lexer -----------------------------------------------------------------


@dataclass
class Tok:
    kind: str
    value: str
    line: int
    col: int


def tokenize(src: str) -> list[Tok]:
    tokens: list[Tok] = []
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
            tokens.append(Tok("op", "->", line, col))
            adv(2)
            continue
        if ch in ".;,:()[]=":
            tokens.append(Tok("sym", ch, line, col))
            adv()
            continue
        if ch.isdigit():
            start_l, start_c = line, col
            j = i
            while j < n and src[j].isdigit():
                j += 1
            tokens.append(Tok("num", src[i:j], start_l, start_c))
            adv(j - i)
            continue
        if ch.isalpha() or ch in "ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞßàáâãäåæçèéêëìíîïðñòóôõöøùúûüýþÿ_":
            start_l, start_c = line, col
            j = i
            while j < n and (
                src[j].isalnum()
                or src[j] in "ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞßàáâãäåæçèéêëìíîïðñòóôõöøùúûüýþÿ_"
            ):
                j += 1
            word = src[i:j]
            tokens.append(Tok("id", word, start_l, start_c))
            adv(j - i)
            continue
        raise SeedError(f"carattere non ammesso {ch!r} @ {line}:{col}")
    tokens.append(Tok("eof", "", line, col))
    return tokens


# --- Parser AST ------------------------------------------------------------


@dataclass
class Program:
    routines: dict[str, "Routine"] = field(default_factory=dict)


@dataclass
class Routine:
    name: str
    params: list[tuple[str, str]]
    ret_type: str
    body: list[Any]


@dataclass
class Sia:
    name: str
    typ: str
    expr: Any


@dataclass
class Restituisce:
    expr: Any


@dataclass
class Se:
    cond: Any
    then: Any
    altrimenti: Any


@dataclass
class Mentre:
    cond: Any
    body: list[Any]


@dataclass
class LitNum:
    value: int


@dataclass
class Name:
    name: str


@dataclass
class Call:
    name: str
    args: list[Any]


@dataclass
class ListLit:
    elems: list[Any]


@dataclass
class Index:
    base: Any
    index: Any


@dataclass
class BinOp:
    op: str
    left: Any
    right: Any


class Parser:
    def __init__(self, tokens: list[Tok]) -> None:
        self.toks = tokens
        self.i = 0

    def cur(self) -> Tok:
        return self.toks[self.i]

    def peek_id(self, *names: str) -> bool:
        t = self.cur()
        return t.kind == "id" and t.value in names

    def peek_sym(self, *syms: str) -> bool:
        t = self.cur()
        return t.kind == "sym" and t.value in syms

    def eat_id(self, name: str | None = None) -> str:
        t = self.cur()
        if t.kind != "id" or (name is not None and t.value != name):
            raise SeedError(f"atteso id {name!r}, trovato {t.value!r} @ {t.line}:{t.col}")
        self.i += 1
        return t.value

    def eat_sym(self, sym: str) -> None:
        t = self.cur()
        if t.kind != "sym" or t.value != sym:
            raise SeedError(f"atteso {sym!r}, trovato {t.value!r} @ {t.line}:{t.col}")
        self.i += 1

    def eat_op(self, op: str) -> None:
        t = self.cur()
        if t.kind != "op" or t.value != op:
            raise SeedError(f"atteso {op!r}, trovato {t.value!r} @ {t.line}:{t.col}")
        self.i += 1

    def parse_program(self) -> Program:
        prog = Program()
        while not self.peek_eof():
            if self.peek_id("procedura"):
                r = self.parse_routine()
                prog.routines[r.name] = r
            else:
                t = self.cur()
                raise SeedError(f"atteso procedura, trovato {t.value!r} @ {t.line}:{t.col}")
        return prog

    def peek_eof(self) -> bool:
        return self.cur().kind == "eof"

    def parse_type(self) -> str:
        if self.peek_id("Elenco"):
            self.eat_id("Elenco")
            self.eat_sym("[")
            inner = self.eat_id()
            self.eat_sym("]")
            return f"Elenco[{inner}]"
        return self.eat_id()

    def parse_routine(self) -> Routine:
        self.eat_id("procedura")
        name = self.eat_id()
        self.eat_sym("(")
        params: list[tuple[str, str]] = []
        if not self.peek_sym(")"):
            while True:
                pname = self.eat_id()
                self.eat_sym(":")
                ptype = self.parse_type()
                params.append((pname, ptype))
                if self.peek_sym(","):
                    self.eat_sym(",")
                    continue
                break
        self.eat_sym(")")
        self.eat_id("restituisce")
        ret = self.parse_type()
        self.eat_sym(".")
        body = self.parse_stmt_list_until_routine()
        return Routine(name, params, ret, body)

    def parse_stmt_list_until_routine(self) -> list[Any]:
        stmts: list[Any] = []
        while not self.peek_eof() and not self.peek_id("procedura"):
            stmts.append(self.parse_statement())
        return stmts

    def parse_statement(self) -> Any:
        if self.peek_id("sia"):
            return self.parse_sia()
        if self.peek_id("restituisce"):
            return self.parse_restituisce()
        if self.peek_id("se"):
            return self.parse_se()
        if self.peek_id("mentre"):
            return self.parse_mentre()
        t = self.cur()
        raise SeedError(f"istruzione sconosciuta {t.value!r} @ {t.line}:{t.col}")

    def parse_sia(self) -> Sia:
        self.eat_id("sia")
        name = self.eat_id()
        self.eat_sym(":")
        typ = self.parse_type()
        self.eat_sym("=")
        expr = self.parse_expr()
        self.eat_sym(".")
        return Sia(name, typ, expr)

    def parse_restituisce(self) -> Restituisce:
        self.eat_id("restituisce")
        expr = self.parse_expr()
        self.eat_sym(".")
        return Restituisce(expr)

    def parse_se(self) -> Se:
        self.eat_id("se")
        cond = self.parse_expr()
        self.eat_sym(";")
        self.eat_id("allora")
        then = self.parse_branch()
        self.eat_sym(";")
        self.eat_id("altrimenti")
        altrimenti = self.parse_branch()
        # Periodo extra che chiude il se dopo ramo sia (convenzione exit42).
        if self.peek_sym("."):
            self.eat_sym(".")
        return Se(cond, then, altrimenti)

    def parse_branch(self) -> Any:
        if self.peek_id("sia"):
            return self.parse_sia()
        if self.peek_id("restituisce"):
            return self.parse_restituisce()
        t = self.cur()
        raise SeedError(f"ramo se non valido {t.value!r} @ {t.line}:{t.col}")

    def parse_mentre(self) -> Mentre:
        self.eat_id("mentre")
        cond = self.parse_expr()
        self.eat_sym(";")
        self.eat_id("ripeti")
        body: list[Any] = []
        while True:
            if self.peek_sym("."):
                self.eat_sym(".")
                break
            if self.peek_eof() or self.peek_id("procedura"):
                raise SeedError("mentre senza chiusura '.'")
            body.append(self.parse_statement())
        return Mentre(cond, body)

    def parse_expr(self) -> Any:
        return self.parse_cmp()

    def parse_cmp(self) -> Any:
        left = self.parse_add()
        while self.cur().kind == "id" and self.cur().value in OPS_CMP:
            op = self.eat_id()
            right = self.parse_add()
            left = BinOp(op, left, right)
        return left

    def parse_add(self) -> Any:
        left = self.parse_mul()
        while self.cur().kind == "id" and self.cur().value in OPS_ADD:
            op = self.eat_id()
            right = self.parse_mul()
            left = BinOp(op, left, right)
        return left

    def parse_mul(self) -> Any:
        left = self.parse_postfix()
        while self.cur().kind == "id" and self.cur().value in OPS_MUL:
            op = self.eat_id()
            right = self.parse_postfix()
            left = BinOp(op, left, right)
        return left

    def parse_postfix(self) -> Any:
        node = self.parse_primary()
        while self.peek_sym("["):
            self.eat_sym("[")
            idx = self.parse_expr()
            self.eat_sym("]")
            node = Index(node, idx)
        return node

    def parse_primary(self) -> Any:
        t = self.cur()
        if t.kind == "num":
            self.i += 1
            return LitNum(int(t.value))
        if self.peek_sym("["):
            return self.parse_list()
        if self.peek_sym("("):
            self.eat_sym("(")
            e = self.parse_expr()
            self.eat_sym(")")
            return e
        if t.kind == "id":
            name = self.eat_id()
            if self.peek_sym("("):
                self.eat_sym("(")
                args: list[Any] = []
                if not self.peek_sym(")"):
                    while True:
                        args.append(self.parse_expr())
                        if self.peek_sym(","):
                            self.eat_sym(",")
                            continue
                        break
                self.eat_sym(")")
                return Call(name, args)
            return Name(name)
        raise SeedError(f"espressione non valida {t.value!r} @ {t.line}:{t.col}")

    def parse_list(self) -> ListLit:
        self.eat_sym("[")
        elems: list[Any] = []
        if not self.peek_sym("]"):
            while True:
                elems.append(self.parse_expr())
                if self.peek_sym(","):
                    self.eat_sym(",")
                    # trailing comma ammissibile prima di ]
                    if self.peek_sym("]"):
                        break
                    continue
                break
        self.eat_sym("]")
        return ListLit(elems)


# --- Interpreter -----------------------------------------------------------


def _as_int(v: Any) -> int:
    if isinstance(v, int):
        return v
    raise SeedError(f"atteso intero, ottenuto {type(v).__name__}")


def _as_list(v: Any) -> list[int]:
    if isinstance(v, list):
        return v
    raise SeedError(f"atteso Elenco[Byte], ottenuto {type(v).__name__}")


class Interpreter:
    def __init__(self, program: Program) -> None:
        self.program = program

    def call(self, name: str, args: list[Any] | None = None) -> Any:
        if name not in self.program.routines:
            raise SeedError(f"procedura sconosciuta: {name}")
        routine = self.program.routines[name]
        args = args or []
        if len(args) != len(routine.params):
            raise SeedError(
                f"{name}: attesi {len(routine.params)} argomenti, ricevuti {len(args)}"
            )
        env: dict[str, Any] = {}
        for (pname, _), val in zip(routine.params, args):
            env[pname] = val
        try:
            self.exec_block(routine.body, env)
        except ReturnValue as rv:
            return rv.value
        raise SeedError(f"{name}: terminata senza restituisce")

    def exec_block(self, stmts: list[Any], env: dict[str, Any]) -> None:
        for st in stmts:
            self.exec_stmt(st, env)

    def exec_stmt(self, st: Any, env: dict[str, Any]) -> None:
        if isinstance(st, Sia):
            env[st.name] = self.eval_expr(st.expr, env)
            return
        if isinstance(st, Restituisce):
            raise ReturnValue(self.eval_expr(st.expr, env))
        if isinstance(st, Se):
            cond = _as_int(self.eval_expr(st.cond, env))
            branch = st.then if cond != 0 else st.altrimenti
            self.exec_stmt(branch, env)
            return
        if isinstance(st, Mentre):
            while _as_int(self.eval_expr(st.cond, env)) != 0:
                self.exec_block(st.body, env)
            return
        raise SeedError(f"istruzione non eseguibile: {type(st).__name__}")

    def eval_expr(self, expr: Any, env: dict[str, Any]) -> Any:
        if isinstance(expr, LitNum):
            return expr.value
        if isinstance(expr, Name):
            if expr.name not in env:
                raise SeedError(f"nome non definito: {expr.name}")
            return env[expr.name]
        if isinstance(expr, ListLit):
            out: list[int] = []
            for e in expr.elems:
                v = self.eval_expr(e, env)
                if isinstance(v, list):
                    raise SeedError("lista annidata non ammessa in Seed v1 exit42")
                out.append(int(v) & 0xFF)
            return out
        if isinstance(expr, Call):
            args = [self.eval_expr(a, env) for a in expr.args]
            return self.call(expr.name, args)
        if isinstance(expr, Index):
            base = _as_list(self.eval_expr(expr.base, env))
            idx = _as_int(self.eval_expr(expr.index, env))
            if idx < 0 or idx >= len(base):
                raise SeedError(f"indice fuori range: {idx} (len={len(base)})")
            return base[idx]
        if isinstance(expr, BinOp):
            left = self.eval_expr(expr.left, env)
            right = self.eval_expr(expr.right, env)
            return self.eval_binop(expr.op, left, right)
        raise SeedError(f"espressione non valutabile: {type(expr).__name__}")

    def eval_binop(self, op: str, left: Any, right: Any) -> Any:
        if op == "più" and isinstance(left, list) and isinstance(right, list):
            return left + right
        if op in OPS_ADD | OPS_MUL | OPS_CMP:
            a = _as_int(left) if not isinstance(left, list) else None
            b = _as_int(right) if not isinstance(right, list) else None
            if a is None or b is None:
                raise SeedError(f"operatore {op} non applicabile a {type(left).__name__}")
            if op == "più":
                return a + b
            if op == "meno":
                return a - b
            if op == "per":
                return a * b
            if op == "diviso":
                if b == 0:
                    raise SeedError("divisione per zero")
                return a // b
            if op == "uguale":
                return 1 if a == b else 0
            if op == "diverso":
                return 1 if a != b else 0
            if op == "minore":
                return 1 if a < b else 0
            if op == "maggiore":
                return 1 if a > b else 0
        raise SeedError(f"operatore sconosciuto: {op}")


def load_seed(path: Path) -> Program:
    text = path.read_text(encoding="utf-8")
    tokens = tokenize(text)
    return Parser(tokens).parse_program()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def elenco_to_bytes(v: Any) -> bytes:
    lst = _as_list(v)
    return bytes(int(x) & 0xFF for x in lst)


def run_exit42(verbose: bool = True) -> int:
    taleas_path = SEED_DIR / "taleas.seed"
    taleld_path = SEED_DIR / "taleld.seed"
    golden_talo = VETTORI / "exit42.talo.bin"
    golden_macho = VETTORI / "exit42.macho.pre.bin"

    if verbose:
        print("seed-interprete — oracolo Onda C (NON taleas/taleld; PNT-0010)")

    prog_taleas = load_seed(taleas_path)
    interp_a = Interpreter(prog_taleas)
    talo_val = interp_a.call("TaleasExit42", [])
    talo = elenco_to_bytes(talo_val)
    want_talo = golden_talo.read_bytes()
    h_talo = sha256_bytes(talo)
    h_want_talo = sha256_bytes(want_talo)

    if verbose:
        print(f"TaleasExit42 → {len(talo)} byte  sha256={h_talo}")
        print(f"golden TALO   → {len(want_talo)} byte  sha256={h_want_talo}")

    err = 0
    if talo != want_talo:
        print("FAIL TALO Seed ≠ golden exit42.talo.bin", file=sys.stderr)
        err = 1
    elif verbose:
        print("OK  TALO bit-identico al golden")

    prog_taleld = load_seed(taleld_path)
    interp_l = Interpreter(prog_taleld)
    # Preferisci il TALO appena prodotto; se fallito, prova sul canone file.
    ingresso = list(talo) if talo == want_talo else list(want_talo)
    macho_val = interp_l.call("Taleld", [ingresso])
    macho = elenco_to_bytes(macho_val)
    want_macho = golden_macho.read_bytes()
    h_macho = sha256_bytes(macho)
    h_want_macho = sha256_bytes(want_macho)

    if verbose:
        print(f"Taleld(...)   → {len(macho)} byte  sha256={h_macho}")
        print(f"golden Mach-O → {len(want_macho)} byte  sha256={h_want_macho}")

    if macho != want_macho:
        print("FAIL Mach-O Seed ≠ golden exit42.macho.pre.bin", file=sys.stderr)
        err = 1
    elif verbose:
        print("OK  Mach-O pre-firma bit-identico al golden")

    if err == 0 and verbose:
        print("verifica-onda-c OK (TOOLCHAIN_READY non attivato)")
    return err


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Interprete Seed minimo exit42 (oracolo; non taleas/taleld)"
    )
    ap.add_argument(
        "--quiet",
        action="store_true",
        help="solo codice di uscita",
    )
    ap.add_argument(
        "--call",
        metavar="ROUTINE",
        help="esegui una procedura senza argomenti e stampa lunghezza/hash (debug)",
    )
    ap.add_argument(
        "--seed",
        type=Path,
        help="file .seed per --call",
    )
    args = ap.parse_args(argv)

    try:
        if args.call:
            path = args.seed or (SEED_DIR / "taleas.seed")
            prog = load_seed(path)
            interp = Interpreter(prog)
            val = interp.call(args.call, [])
            data = elenco_to_bytes(val)
            if not args.quiet:
                print(f"{args.call} → {len(data)} byte sha256={sha256_bytes(data)}")
            return 0
        return run_exit42(verbose=not args.quiet)
    except SeedError as exc:
        print(f"FAIL Seed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

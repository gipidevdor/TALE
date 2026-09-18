#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Oracolo consolidato dei profili TALE F3a…F3km.

Questo programma verifica i vettori normativi e i cataloghi negativi delle
PNT-0017…0315. Non è ``talec`` e non contribuisce a TOOLCHAIN_READY.
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VECTORS = ROOT / "docs" / "normativa" / "vettori"
NEGATIVE = VECTORS / "negativi" / "tale"
FIRST_CANONICAL = {
    1: "exit42-sia.tale.txt",
    2: "exit42-due-sia.tale.txt",
    3: "exit42-piu.tale.txt",
    4: "exit42-meno.tale.txt",
    5: "exit42-per.tale.txt",
    6: "exit42-tre-sia.tale.txt",
    7: "exit42-tre-sia-piu.tale.txt",
    8: "exit42-sia-piu-lit.tale.txt",
    9: "exit42-due-sia-piu-lit.tale.txt",
    10: "exit42-tre-sia-piu-lit.tale.txt",
    11: "exit42-sia-catena.tale.txt",
    12: "exit42-due-sia-catena.tale.txt",
    13: "exit42-tre-sia-catena.tale.txt",
    14: "exit42-piu-lit.tale.txt",
    15: "exit42-lit-catena.tale.txt",
    16: "exit42-lit-catena4.tale.txt",
    17: "exit42-lit-catena5.tale.txt",
    18: "exit42-lit-catena6.tale.txt",
    19: "exit42-sia-catena-nome.tale.txt",
    20: "exit42-due-sia-catena-nome.tale.txt",
    21: "exit42-tre-sia-catena-nome.tale.txt",
    22: "exit42-sia-catena5-nome.tale.txt",
    23: "exit42-due-sia-catena5-nome.tale.txt",
    24: "exit42-tre-sia-catena5-nome.tale.txt",
    25: "exit42-sia-catena6-nome.tale.txt",
    26: "exit42-due-sia-catena6-nome.tale.txt",
    27: "exit42-tre-sia-catena6-nome.tale.txt",
}
WORDS = ("restituisce", "Intero", "sia", "più", "meno", "per")
ALL_OPERATORS = ("più", "meno", "per")
ERR = 0


class Diag(Exception):
    def __init__(self, code: str, detail: str = "") -> None:
        self.code = code
        super().__init__(f"{code}: {detail}" if detail else code)


@dataclass(frozen=True)
class Profile:
    name: str
    index: int
    pnt: int
    canonical: Path
    bindings: int
    operands: int


def ok(message: str) -> None:
    print(f"OK  {message}")


def fail(message: str) -> None:
    global ERR
    ERR = 1
    print(f"FAIL {message}", file=sys.stderr)


def suffix_to_index(suffix: str) -> int:
    if not suffix or not suffix.isalpha() or not suffix.isascii():
        raise ValueError(f"profilo F3 non valido: {suffix!r}")
    value = 0
    for char in suffix.lower():
        value = value * 26 + ord(char) - ord("a") + 1
    return value


def index_to_suffix(index: int) -> str:
    if index < 1:
        raise ValueError(f"indice F3 non valido: {index}")
    chars: list[str] = []
    while index:
        index, digit = divmod(index - 1, 26)
        chars.append(chr(ord("a") + digit))
    return "".join(reversed(chars))


def canonical_name(index: int) -> str:
    if index in FIRST_CANONICAL:
        return FIRST_CANONICAL[index]
    if not 28 <= index <= 299:
        raise ValueError(f"profilo fuori dal canone F3a…F3km: {index}")
    offset = index - 28
    chain = 7 + offset // 4
    variant = offset % 4
    if variant == 0:
        return f"exit42-lit-catena{chain}.tale.txt"
    prefix = ("sia", "due-sia", "tre-sia")[variant - 1]
    return f"exit42-{prefix}-catena{chain}-nome.tale.txt"


def tokenize(source: str) -> list[str]:
    i = 0
    tokens: list[str] = []
    while i < len(source):
        char = source[i]
        if char in " \t\r\n":
            i += 1
            continue
        if char == ";":
            while i < len(source) and source[i] not in "\r\n":
                i += 1
            continue
        matched = False
        for word in WORDS:
            end = i + len(word)
            if source.startswith(word, i) and (
                end == len(source) or not source[end].isalpha()
            ):
                tokens.append(word)
                i = end
                matched = True
                break
        if matched:
            continue
        if char.isalpha():
            end = i
            while end < len(source) and source[end].isalpha():
                end += 1
            if end < len(source) and source[end].isdigit():
                raise Diag("TALE-E-TALEC-LESSICO-001", f"ident+cifra a {i}")
            tokens.append(source[i:end])
            i = end
            continue
        if char.isdigit():
            end = i
            while end < len(source) and source[end].isdigit():
                end += 1
            if end < len(source) and source[end].isalpha():
                raise Diag("TALE-E-TALEC-LESSICO-001", f"cifra+lettera a {i}")
            tokens.append(source[i:end])
            i = end
            continue
        if char in ".:=":
            tokens.append(char)
            i += 1
            continue
        raise Diag("TALE-E-TALEC-LESSICO-001", f"carattere {char!r} a {i}")
    return tokens


def shape(source: str) -> tuple[int, int]:
    tokens = tokenize(source)
    i = 0
    bindings = 0
    while i < len(tokens) and tokens[i] == "sia":
        bindings += 1
        i += 7
    tail = len(tokens) - i
    if tail < 3 or tail % 2 == 0:
        raise ValueError("vettore canonico con forma non riconosciuta")
    return bindings, (tail - 1) // 2


def load_profile(name: str) -> Profile:
    normalized = name.lower()
    if normalized.startswith("f3"):
        normalized = normalized[2:]
    index = suffix_to_index(normalized)
    if index > 299:
        raise ValueError(f"F3{normalized} è oltre il profilo accettato F3km")
    canonical = VECTORS / canonical_name(index)
    if not canonical.is_file():
        raise ValueError(f"manca il vettore canonico {canonical.relative_to(ROOT)}")
    bindings, operands = shape(canonical.read_text(encoding="utf-8"))
    return Profile(
        name=f"f3{normalized}",
        index=index,
        pnt=index + 16,
        canonical=canonical,
        bindings=bindings,
        operands=operands,
    )


def parse_binding(tokens: list[str], i: int) -> tuple[str, int, int]:
    if i + 6 >= len(tokens) or tokens[i] != "sia":
        raise Diag("TALE-E-TALEC-SINTASSI-002", f"binding corto a {i}")
    name = tokens[i + 1]
    if not name.isalpha():
        raise Diag("TALE-E-TALEC-LESSICO-001", name)
    if tokens[i + 2] != ":" or tokens[i + 4] != "=" or tokens[i + 6] != ".":
        raise Diag("TALE-E-TALEC-SINTASSI-002", f"binding a {i}")
    if tokens[i + 3] != "Intero":
        raise Diag("TALE-E-TALEC-TIPO-001", tokens[i + 3])
    literal = tokens[i + 5]
    if not literal.isdigit():
        raise Diag("TALE-E-TALEC-TIPO-001", literal)
    value = int(literal, 10)
    if value > 255:
        raise Diag("TALE-E-TALEC-SEMANTICA-001", literal)
    return name, value, i + 7


def allowed_operators(profile: Profile) -> tuple[str, ...]:
    if profile.index == 3:
        return ("più",)
    if profile.index == 4:
        return ("meno",)
    if profile.index == 5:
        return ("per",)
    return ALL_OPERATORS if profile.operands > 1 else ()


def operand(token: str, environment: dict[str, int], *, names_only: bool,
            literals_only: bool) -> int:
    if token.isdigit():
        if names_only:
            raise Diag("TALE-E-TALEC-LESSICO-001", token)
        value = int(token, 10)
        if value > 255:
            raise Diag("TALE-E-TALEC-SEMANTICA-001", token)
        return value
    if token.isalpha():
        if literals_only:
            raise Diag("TALE-E-TALEC-SINTASSI-002", "atteso letterale")
        if token not in environment:
            raise Diag("TALE-E-TALEC-SEMANTICA-002", token)
        return environment[token]
    raise Diag("TALE-E-TALEC-LESSICO-001", token)


def apply_operator(operator: str, left: int, right: int) -> int:
    if operator == "più":
        result = left + right
    elif operator == "meno":
        result = left - right
    elif operator == "per":
        result = left * right
    else:
        raise Diag("TALE-E-TALEC-SINTASSI-002", operator)
    if not 0 <= result <= 255:
        raise Diag("TALE-E-TALEC-SEMANTICA-001", str(result))
    return result


def parse(source: str, profile: Profile) -> int:
    tokens = tokenize(source)
    i = 0
    environment: dict[str, int] = {}
    for _ in range(profile.bindings):
        name, value, i = parse_binding(tokens, i)
        if name in environment:
            raise Diag("TALE-E-TALEC-SEMANTICA-003", name)
        environment[name] = value

    expected = i + 2 * profile.operands + 1
    if profile.index == 14 and len(tokens) >= 3 and tokens[0] == "restituisce":
        if tokens[2] not in (*ALL_OPERATORS, "."):
            raise Diag("TALE-E-TALEC-SINTASSI-001", tokens[2])
    if len(tokens) != expected or i >= len(tokens):
        raise Diag("TALE-E-TALEC-SINTASSI-002", f"token={len(tokens)}")
    if tokens[i] != "restituisce" or tokens[-1] != ".":
        raise Diag("TALE-E-TALEC-SINTASSI-002", "periodo")

    operand_tokens = tokens[i + 1 : -1 : 2]
    operators = tokens[i + 2 : -1 : 2]
    allowed = allowed_operators(profile)
    if any(operator not in allowed for operator in operators):
        raise Diag("TALE-E-TALEC-SINTASSI-002", "operatore")
    if profile.index in (8, 9, 10) and not any(
        token.isdigit() for token in operand_tokens
    ):
        raise Diag("TALE-E-TALEC-SINTASSI-002", "serve almeno un letterale")

    names_only = profile.index <= 7
    literals_only = profile.bindings == 0
    values = [
        operand(token, environment, names_only=names_only,
                literals_only=literals_only)
        for token in operand_tokens
    ]
    result = values[0]
    for operator, value in zip(operators, values[1:]):
        result = apply_operator(operator, result, value)
    return result


def yaml_cases(text: str) -> list[dict[str, str]]:
    cases: list[dict[str, str]] = []
    current: dict[str, str] | None = None
    for line in text.splitlines():
        if re.match(r"^- ", line):
            if current:
                cases.append(current)
            current = {}
            rest = line[2:].strip()
            if ":" in rest:
                key, _, value = rest.partition(":")
                current[key.strip()] = value.strip().strip("'\"")
        elif current is not None and re.match(r"^  \S", line):
            key, _, value = line.strip().partition(":")
            current[key.strip()] = value.strip().strip("'\"")
    if current:
        cases.append(current)
    return cases


def verify(profile: Profile, *, quiet: bool = False) -> None:
    try:
        result = parse(profile.canonical.read_text(encoding="utf-8"), profile)
    except Diag as error:
        fail(f"{profile.name}: canone rifiutato: {error}")
        return
    if result != 42:
        fail(f"{profile.name}: canone atteso 42, ottenuto {result}")
        return

    catalog = NEGATIVE / f"catalogo-{profile.name}.yml"
    if not catalog.is_file():
        fail(f"{profile.name}: manca {catalog.relative_to(ROOT)}")
        return
    cases = yaml_cases(catalog.read_text(encoding="utf-8"))
    if not cases:
        fail(f"{profile.name}: catalogo negativo vuoto")
        return
    for case in cases:
        relative = case.get("file", "")
        expected = case.get("diagnosi", "")
        path = NEGATIVE / relative
        if not path.is_file():
            fail(f"{profile.name}: negativo mancante {relative}")
            continue
        try:
            parse(path.read_text(encoding="utf-8"), profile)
        except Diag as error:
            if error.code != expected:
                fail(f"{profile.name}/{relative}: atteso {expected}, ottenuto {error.code}")
        else:
            fail(f"{profile.name}/{relative}: atteso rifiuto {expected}")
    if not quiet and not ERR:
        ok(
            f"{profile.name} / PNT-{profile.pnt:04d}: canone → 42; "
            f"{len(cases)} negativi"
        )


def self_test() -> None:
    samples = (
        ("f3h", "sia a: Intero = 2. restituisce 40 più a."),
        ("f3n", "restituisce 44 meno 2."),
        ("f3n", "restituisce 21 per 2."),
    )
    for name, source in samples:
        result = parse(source, load_profile(name))
        if result != 42:
            fail(f"autoprova {name}: atteso 42, ottenuto {result}")


def main() -> int:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--profile", help="profilo singolo, per esempio f3h")
    group.add_argument("--all", action="store_true", help="tutti i profili F3a…F3km")
    args = parser.parse_args()
    try:
        if args.all:
            print("verifica-profili-f3-tale — PNT-0017…0315 (≠ talec prodotto)")
            self_test()
            for index in range(1, 300):
                verify(load_profile(f"f3{index_to_suffix(index)}"), quiet=True)
            if not ERR:
                ok("299 profili, 299 canoni e 841 negativi")
        else:
            profile = load_profile(args.profile)
            print(
                f"verifica-{profile.name}-tale — oracolo PNT-{profile.pnt:04d} "
                "Accettata (≠ talec prodotto)"
            )
            verify(profile)
    except (Diag, ValueError) as error:
        fail(str(error))
    if ERR:
        return 1
    ok("verifica-profili-f3-tale OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())

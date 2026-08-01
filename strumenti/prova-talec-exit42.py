#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Prova host consolidata di ``talec.seed`` e della catena exit42.

Esegue gli strumenti Seed tramite l’interprete-oracolo PNT-0010. Il prodotto
VM è verificato separatamente da ``make verifica-onda-f-vm``.
"""
from __future__ import annotations

import binascii
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "strumenti"
VECTORS = ROOT / "docs" / "normativa" / "vettori"
INTERPRETER = TOOLS / "seed-interprete.py"
F3_ORACLE = TOOLS / "verifica-profili-f3-tale.py"
TALEC = ROOT / "src" / "seed" / "talec.seed"
TALEAS = ROOT / "src" / "seed" / "taleas.seed"
TALELD = ROOT / "src" / "seed" / "taleld.seed"
TALE = VECTORS / "exit42.tale.txt"
A64 = VECTORS / "exit42.a64.txt"
CODE = VECTORS / "exit42.codice.bin"
GOLDEN_TALO = VECTORS / "exit42.talo.bin"
GOLDEN_MACHO = VECTORS / "exit42.macho.pre.bin"
GOLDEN_TALO_SHA256 = (
    "90a11121487720d9aa2add25812567a759079c56182f836500a2d3beb4bf0ea0"
)


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"impossibile caricare {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def main() -> int:
    required = (
        INTERPRETER, F3_ORACLE, TALEC, TALEAS, TALELD, TALE, A64, CODE,
        GOLDEN_TALO, GOLDEN_MACHO,
    )
    missing = [path for path in required if not path.is_file()]
    if missing:
        for path in missing:
            print(f"FAIL: manca {path}", file=sys.stderr)
        return 2

    si = load_module("seed_interprete", INTERPRETER)
    f3 = load_module("profili_f3", F3_ORACLE)
    want_a64 = A64.read_bytes()
    want_code = CODE.read_bytes()
    want_talo = GOLDEN_TALO.read_bytes()
    want_macho = GOLDEN_MACHO.read_bytes()
    if si.sha256_bytes(want_talo) != GOLDEN_TALO_SHA256:
        print("FAIL: SHA-256 del golden TALO inatteso", file=sys.stderr)
        return 1

    print("prova-talec-exit42 — prodotto Seed tramite oracolo host")
    errors: list[str] = []

    def fail(message: str) -> None:
        errors.append(message)
        print(f"FAIL: {message}", file=sys.stderr)

    def ok(message: str) -> None:
        print(f"OK  {message}")

    def check_equal(got, expected, message: str) -> None:
        if got != expected:
            fail(message)

    def call_bytes(interpreter, routine: str, raw: bytes) -> bytes:
        return si.elenco_to_bytes(
            interpreter.call(routine, [list(raw), len(raw)])
        )

    compiler = si.Interpreter(si.load_seed(TALEC))
    canonical = TALE.read_bytes()

    check_equal(call_bytes(compiler, "Talec", canonical), want_a64,
                "Talec(exit42) ≠ A64 canonico")
    check_equal(si.elenco_to_bytes(compiler.call("TalecExit42", [])), want_a64,
                "TalecExit42 ≠ A64 canonico")
    for label, source in (
        ("periodo minimo", b"restituisce 42."),
        ("spazi", b"  restituisce   42.  \n"),
        ("commento", b"; nota\nrestituisce 42.\n"),
    ):
        check_equal(call_bytes(compiler, "Talec", source), want_a64,
                    f"Talec non accetta {label}")
    for label, source in (
        ("sinonimo ritorna", b"ritorna 42."),
        ("fuori intervallo", b"restituisce 256."),
        ("due periodi", b"restituisce 42. restituisce 0."),
    ):
        check_equal(call_bytes(compiler, "Talec", source), b"",
                    f"Talec doveva rifiutare {label}")

    check_equal(call_bytes(compiler, "TalecCodice", b"restituisce 42."),
                want_code, "TalecCodice(42) ≠ codice canonico")
    for value in (0, 255):
        source = f"restituisce {value}.".encode()
        if len(call_bytes(compiler, "TalecCodice", source)) != 12:
            fail(f"TalecCodice({value}) non produce 12 byte")
    check_equal(call_bytes(compiler, "Talec", b"restituisce 0."), b"",
                "Talec testuale deve restare specifico per uscita 42")
    if compiler.call("VerificaAnalisiF2", []) != 1:
        fail("VerificaAnalisiF2")
    else:
        ok("F2: lessico, scarti, limiti, codice e diagnostica di base")

    diagnostic_cases = (
        (b"ritorna 42.", b"TALE-E-TALEC-LESSICO-001"),
        (b"restituisce 256.", b"TALE-E-TALEC-SEMANTICA-001"),
        (b"restituisce 42", b"TALE-E-TALEC-SINTASSI-001"),
        (b"sia a: Byte = 42. restituisce a.", b"TALE-E-TALEC-TIPO-001"),
        (b"sia a: Intero = 1. restituisce z.", b"TALE-E-TALEC-SEMANTICA-002"),
        (
            b"sia a: Intero = 1. sia a: Intero = 2. restituisce a.",
            b"TALE-E-TALEC-SEMANTICA-003",
        ),
        (b"restituisce a.", b"TALE-E-TALEC-TIPO-001"),
        (b"restituisce 200 pi\xc3\xb9 200.", b"TALE-E-TALEC-SEMANTICA-001"),
        (b"restituisce 1 meno 2.", b"TALE-E-TALEC-SEMANTICA-001"),
        (
            b"sia a: Intero = 21. restituisce a pi\xc3\xb9 a.",
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    )
    for source, expected in diagnostic_cases:
        check_equal(call_bytes(compiler, "DiagnosticaTale", source), expected,
                    f"diagnostica inattesa per {source!r}")
    check_equal(
        call_bytes(compiler, "DiagnosticaTale", b"restituisce 42."), b"",
        "DiagnosticaTale deve essere vuota su ingresso valido",
    )

    too_many = ("restituisce " + " pi\u00f9 ".join(["0"] * 74 + ["42"]) + ".").encode()
    check_equal(
        call_bytes(compiler, "DiagnosticaTale", too_many),
        b"TALE-E-TALEC-SINTASSI-002",
        "la catena a 75 operandi deve essere rifiutata",
    )
    oversized = b";" + b"x" * 65_536
    check_equal(
        call_bytes(compiler, "DiagnosticaTale", oversized),
        b"TALE-E-TALEC-SINTASSI-002",
        "un ingresso oltre 65.536 byte deve essere rifiutato",
    )
    if not errors:
        ok("diagnostiche 1001…1007 e limiti 64 KiB/74 operandi")

    profiles_checked = 0
    for index in range(1, 300):
        profile = f3.load_profile(f"f3{f3.index_to_suffix(index)}")
        source = profile.canonical.read_bytes()
        check_equal(call_bytes(compiler, "Talec", source), want_a64,
                    f"{profile.name}: Talec ≠ A64 canonico")
        check_equal(call_bytes(compiler, "TalecCodice", source), want_code,
                    f"{profile.name}: TalecCodice ≠ codice canonico")
        profiles_checked += 1
    if not errors:
        ok(f"F3a…F3km: {profiles_checked} canoni → A64 e codice uscita 42")

    first = f3.load_profile("f3a").canonical.read_bytes()
    last = f3.load_profile("f3km").canonical.read_bytes()
    check_equal(call_bytes(compiler, "TalecTalo", first), want_talo,
                "TalecTalo(F3a) ≠ TALO canonico")
    check_equal(call_bytes(compiler, "TalecTalo", last), want_talo,
                "TalecTalo(F3km) ≠ TALO canonico")

    talo42 = call_bytes(compiler, "TalecTalo", b"restituisce 42.")
    check_equal(talo42, want_talo, "TalecTalo(42) ≠ TALO canonico")
    talo0 = call_bytes(compiler, "TalecTalo", b"restituisce 0.")
    if len(talo0) != 177 or talo0 == want_talo:
        fail("TalecTalo(0) non è un TALO distinto di 177 byte")
    else:
        zeroed = bytearray(talo0)
        imprint = int.from_bytes(talo0[24:28], "little")
        zeroed[24:32] = b"\0" * 8
        if imprint != (binascii.crc32(bytes(zeroed)) & 0xFFFFFFFF):
            fail("TalecTalo(0): CRC non valida")
    check_equal(
        si.elenco_to_bytes(compiler.call("TalecTaloExit42", [])), want_talo,
        "TalecTaloExit42 ≠ TALO canonico",
    )

    assembler = si.Interpreter(si.load_seed(TALEAS))
    talo = si.elenco_to_bytes(assembler.call("Taleas", [list(want_a64)]))
    check_equal(talo, want_talo, "Taleas(Talec) ≠ TALO canonico")

    linker = si.Interpreter(si.load_seed(TALELD))
    macho = si.elenco_to_bytes(linker.call("Taleld", [list(talo)]))
    check_equal(macho, want_macho, "Taleld(Taleas(Talec)) ≠ Mach-O canonico")
    check_equal(si.elenco_to_bytes(linker.call("Taleld", [list(talo42)])),
                want_macho, "Taleld(TalecTalo(42)) ≠ Mach-O canonico")

    macho0 = si.elenco_to_bytes(linker.call("Taleld", [list(talo0)]))
    code0 = bytes([0, 0, 128, 210, 48, 0, 128, 210, 1, 16, 0, 212])
    if len(macho0) != 20_480 or macho0[4096:4108] != code0:
        fail("Taleld(TalecTalo(0)): immagine o CODICE non validi")
    elif macho0[:4096] != want_macho[:4096] or macho0[4108:] != want_macho[4108:]:
        fail("Taleld(TalecTalo(0)): layout differisce oltre CODICE")
    elif not errors:
        ok("catena A64 → TALO → Mach-O pre-firma, inclusa uscita 0")

    if errors:
        print(f"prova-talec-exit42 FALLITA ({len(errors)} errori).", file=sys.stderr)
        return 1
    print("prova-talec-exit42 OK (F2/F3km e catena .tale → Mach-O pre-firma)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

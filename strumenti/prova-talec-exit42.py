#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""
prova-talec-exit42.py — Onda F2b (PNT-0013 / PNT-0016).

Esercita talec.seed via interprete Seed oracolo (PNT-0010):
  exit42.tale.txt → Talec → ≡ exit42.a64.txt
  → Taleas → ≡ exit42.talo.bin
  → Taleld → ≡ exit42.macho.pre.bin (se disponibile)

Classificazione:
  - Oracolo host / Seed interprete — dimostra l'algoritmo in talec.seed.
  - NON è ancora talec prodotto su seed-vm (niente seedbc C2 / bump).
  - PNT-0005: non sostituisce strumenti ufficiali finché non in TALE/VM.
"""

from __future__ import annotations

import binascii
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INTERPRETE = ROOT / "strumenti" / "seed-interprete.py"
TALEC = ROOT / "src" / "seed" / "talec.seed"
TALEAS = ROOT / "src" / "seed" / "taleas.seed"
TALELD = ROOT / "src" / "seed" / "taleld.seed"
TALE = ROOT / "docs" / "normativa" / "vettori" / "exit42.tale.txt"
A64 = ROOT / "docs" / "normativa" / "vettori" / "exit42.a64.txt"
GOLDEN_TALO = ROOT / "docs" / "normativa" / "vettori" / "exit42.talo.bin"
GOLDEN_MACHO = ROOT / "docs" / "normativa" / "vettori" / "exit42.macho.pre.bin"

GOLDEN_TALO_SHA256 = (
    "90a11121487720d9aa2add25812567a759079c56182f836500a2d3beb4bf0ea0"
)


def _load_interprete():
    spec = importlib.util.spec_from_file_location("seed_interprete", INTERPRETE)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"impossibile caricare {INTERPRETE}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["seed_interprete"] = mod
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    for p in (INTERPRETE, TALEC, TALEAS, TALELD, TALE, A64, GOLDEN_TALO, GOLDEN_MACHO):
        if not p.is_file():
            print(f"FAIL: manca {p}", file=sys.stderr)
            return 2

    si = _load_interprete()
    want_a64 = A64.read_bytes()
    want_talo = GOLDEN_TALO.read_bytes()
    want_macho = GOLDEN_MACHO.read_bytes()

    print("prova-talec-exit42 — F2b Seed (algoritmo talec.seed; ≠ prodotto VM)")
    print(f"ingresso .tale : {TALE.relative_to(ROOT)} ({len(TALE.read_bytes())} byte)")
    print(f"sorgente      : {TALEC.relative_to(ROOT)}")

    if si.sha256_bytes(want_talo) != GOLDEN_TALO_SHA256:
        print(f"FAIL: SHA golden TALO inatteso", file=sys.stderr)
        return 1

    err = 0

    # --- Talec ---
    prog_c = si.load_seed(TALEC)
    ic = si.Interpreter(prog_c)
    tale_bytes = list(TALE.read_bytes())
    a64_out = si.elenco_to_bytes(ic.call("Talec", [tale_bytes, len(tale_bytes)]))
    a64_exit = si.elenco_to_bytes(ic.call("TalecExit42", []))
    utile = list(b"restituisce 42.")
    a64_utile = si.elenco_to_bytes(ic.call("Talec", [utile, len(utile)]))
    rifiuto = list(b"ritorna 42.")
    rifiuto_out = si.elenco_to_bytes(ic.call("Talec", [rifiuto, len(rifiuto)]))

    print(f"Talec(canone) → {len(a64_out)} byte")
    print(f"TalecExit42   → {len(a64_exit)} byte")
    print(f"Talec(utile)  → {len(a64_utile)} byte")

    if a64_out != want_a64:
        print("FAIL: Talec(exit42.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42.tale.txt) ≡ exit42.a64.txt")

    if a64_exit != want_a64:
        print("FAIL: TalecExit42() ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecExit42() ≡ exit42.a64.txt")

    if a64_utile != want_a64:
        print("FAIL: Talec(restituisce 42.) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(periodo utile) ≡ exit42.a64.txt")

    if rifiuto_out != b"":
        print("FAIL: Talec(ritorna 42.) doveva rifiutare", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec rifiuta sinonimo ritorna")

    # F2b-2: LL(1) — scarto / commenti / rifiuti
    varianti = [
        (b"  restituisce   42.  \n", "whitespace"),
        (b"; nota\nrestituisce 42.\n", "commento"),
    ]
    for raw, label in varianti:
        out = si.elenco_to_bytes(ic.call("Talec", [list(raw), len(raw)]))
        if out != want_a64:
            print(f"FAIL: Talec({label}) ≠ exit42.a64.txt", file=sys.stderr)
            err = 1
        else:
            print(f"OK  Talec({label}) ≡ exit42.a64.txt")

    for raw, label in (
        (b"restituisce 256.", "fuori-intervallo"),
        (b"restituisce 42.\nrestituisce 0.", "due-periodi"),
    ):
        out = si.elenco_to_bytes(ic.call("Talec", [list(raw), len(raw)]))
        if out != b"":
            print(f"FAIL: Talec({label}) doveva rifiutare emissione A64", file=sys.stderr)
            err = 1
        else:
            print(f"OK  Talec rifiuta A64 per {label}")

    # F2b-3: TalecCodice per N∈0…255 (payload A64; testo A64 solo per 42)
    want_codice = Path(
        ROOT / "docs" / "normativa" / "vettori" / "exit42.codice.bin"
    ).read_bytes()
    c42 = si.elenco_to_bytes(
        ic.call("TalecCodice", [list(b"restituisce 42."), 15])
    )
    if c42 != want_codice:
        print("FAIL: TalecCodice(42) ≠ exit42.codice.bin", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(42) ≡ exit42.codice.bin")

    c0 = si.elenco_to_bytes(ic.call("TalecCodice", [list(b"restituisce 0."), 14]))
    if len(c0) != 12:
        print(f"FAIL: TalecCodice(0) len={len(c0)}", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(0) → 12 byte")

    c255 = si.elenco_to_bytes(
        ic.call("TalecCodice", [list(b"restituisce 255."), 16])
    )
    if len(c255) != 12:
        print(f"FAIL: TalecCodice(255) len={len(c255)}", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(255) → 12 byte")

    # Talec (testo A64) resta solo per 42
    if si.elenco_to_bytes(ic.call("Talec", [list(b"restituisce 0."), 14])) != b"":
        print("FAIL: Talec(0) doveva rifiutare testo A64", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec (A64 testo) solo per 42")

    analisi = ic.call("VerificaAnalisiF2", [])
    if analisi != 1:
        print("FAIL: VerificaAnalisiF2", file=sys.stderr)
        err = 1
    else:
        print("OK  VerificaAnalisiF2")

    # Diagnostiche PNT-0016 §5.7 (codici numerici + testo ASCII)
    diag_cases = [
        (b"ritorna 42.", b"TALE-E-TALEC-LESSICO-001"),
        (b"restituisce 256.", b"TALE-E-TALEC-SEMANTICA-001"),
        (b"restituisce 42", b"TALE-E-TALEC-SINTASSI-001"),
    ]
    for raw, want in diag_cases:
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(
                f"FAIL: DiagnosticaTale({raw!r}) → {got!r} ≠ {want!r}",
                file=sys.stderr,
            )
            err = 1
        else:
            print(f"OK  DiagnosticaTale → {want.decode()}")
    ok_diag = si.elenco_to_bytes(
        ic.call("DiagnosticaTale", [list(b"restituisce 42."), 15])
    )
    if ok_diag != b"":
        print("FAIL: DiagnosticaTale(OK) doveva essere vuota", file=sys.stderr)
        err = 1
    else:
        print("OK  DiagnosticaTale(OK) → []")

    # F3a (PNT-0017 Accettata): testo A64 solo N=42; CODICE/TALO per N∈0…255
    sia_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia.tale.txt"
    sia_bytes = list(sia_path.read_bytes())
    a64_sia = si.elenco_to_bytes(ic.call("Talec", [sia_bytes, len(sia_bytes)]))
    if a64_sia != want_a64:
        print("FAIL: Talec(exit42-sia.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia.tale.txt) ≡ exit42.a64.txt")
    codice_sia = si.elenco_to_bytes(
        ic.call("TalecCodice", [sia_bytes, len(sia_bytes)])
    )
    if codice_sia != bytes([64, 5, 128, 210, 48, 0, 128, 210, 1, 16, 0, 212]):
        print("FAIL: TalecCodice(exit42-sia) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia) ≡ canone 12 byte")
    talo_sia = si.elenco_to_bytes(ic.call("TalecTalo", [sia_bytes, len(sia_bytes)]))
    if talo_sia != want_talo:
        print("FAIL: TalecTalo(exit42-sia) ≠ exit42.talo.bin", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecTalo(exit42-sia) ≡ exit42.talo.bin")
    sia7 = list(b"sia n: Intero = 7.\nrestituisce n.")
    codice7 = si.elenco_to_bytes(ic.call("TalecCodice", [sia7, len(sia7)]))
    want7 = si.elenco_to_bytes(ic.call("CodiceUscita", [7]))
    if codice7 != want7 or len(codice7) != 12:
        print("FAIL: TalecCodice(F3a N=7) ≠ CodiceUscita(7)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3a N=7) ≡ CodiceUscita(7)")
    for raw, want in (
        (b"sia uscita: Intero = 42.\nrestituisce altro.\n", b"TALE-E-TALEC-SEMANTICA-002"),
        (b"sia uscita: Byte = 42.\nrestituisce uscita.\n", b"TALE-E-TALEC-TIPO-001"),
        (b"sia uscita: Intero = 42.\n", b"TALE-E-TALEC-SINTASSI-002"),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3a {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3a → {want.decode()}")

    # F3b (PNT-0018 Accettata)
    due_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia.tale.txt"
    due_bytes = list(due_path.read_bytes())
    a64_due = si.elenco_to_bytes(ic.call("Talec", [due_bytes, len(due_bytes)]))
    if a64_due != want_a64:
        print("FAIL: Talec(exit42-due-sia) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia) ≡ exit42.a64.txt")
    codice_due = si.elenco_to_bytes(
        ic.call("TalecCodice", [due_bytes, len(due_bytes)])
    )
    if codice_due != bytes([64, 5, 128, 210, 48, 0, 128, 210, 1, 16, 0, 212]):
        print("FAIL: TalecCodice(exit42-due-sia) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia) ≡ canone 12 byte")
    sia_ab = list(b"sia a: Intero = 7.\nsia b: Intero = 9.\nrestituisce a.")
    codice_ab = si.elenco_to_bytes(ic.call("TalecCodice", [sia_ab, len(sia_ab)]))
    want_a = si.elenco_to_bytes(ic.call("CodiceUscita", [7]))
    if codice_ab != want_a:
        print("FAIL: TalecCodice(F3b restituisce a=7)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3b restituisce a=7)")
    for raw, want in (
        (b"sia a: Intero = 1.\nsia b: Intero = 2.\nrestituisce c.\n", b"TALE-E-TALEC-SEMANTICA-002"),
        (b"sia x: Intero = 1.\nsia x: Intero = 2.\nrestituisce x.\n", b"TALE-E-TALEC-SEMANTICA-003"),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3b {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3b → {want.decode()}")

    # F3c (PNT-0019 Accettata)
    piu_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-piu.tale.txt"
    piu_bytes = list(piu_path.read_bytes())
    a64_piu = si.elenco_to_bytes(ic.call("Talec", [piu_bytes, len(piu_bytes)]))
    if a64_piu != want_a64:
        print("FAIL: Talec(exit42-piu) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-piu) ≡ exit42.a64.txt")
    codice_piu = si.elenco_to_bytes(
        ic.call("TalecCodice", [piu_bytes, len(piu_bytes)])
    )
    if codice_piu != bytes([64, 5, 128, 210, 48, 0, 128, 210, 1, 16, 0, 212]):
        print("FAIL: TalecCodice(exit42-piu) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-piu) ≡ canone 12 byte")
    sia_ba = list(b"sia a: Intero = 7.\nsia b: Intero = 9.\nrestituisce b pi\xc3\xb9 a.")
    codice_ba = si.elenco_to_bytes(ic.call("TalecCodice", [sia_ba, len(sia_ba)]))
    want16 = si.elenco_to_bytes(ic.call("CodiceUscita", [16]))
    if codice_ba != want16:
        print("FAIL: TalecCodice(F3c b+a=16)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3c b+a=16)")
    for raw, want in (
        (b"sia a: Intero = 1.\nsia b: Intero = 2.\nrestituisce a pi\xc3\xb9 c.\n", b"TALE-E-TALEC-SEMANTICA-002"),
        (b"sia a: Intero = 200.\nsia b: Intero = 200.\nrestituisce a pi\xc3\xb9 b.\n", b"TALE-E-TALEC-SEMANTICA-001"),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3c {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3c → {want.decode()}")

    # F3d (PNT-0020 Accettata)
    meno_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-meno.tale.txt"
    meno_bytes = list(meno_path.read_bytes())
    a64_meno = si.elenco_to_bytes(ic.call("Talec", [meno_bytes, len(meno_bytes)]))
    if a64_meno != want_a64:
        print("FAIL: Talec(exit42-meno) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-meno) ≡ exit42.a64.txt")
    codice_meno = si.elenco_to_bytes(
        ic.call("TalecCodice", [meno_bytes, len(meno_bytes)])
    )
    if codice_meno != bytes([64, 5, 128, 210, 48, 0, 128, 210, 1, 16, 0, 212]):
        print("FAIL: TalecCodice(exit42-meno) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-meno) ≡ canone 12 byte")
    sia_ab = list(b"sia a: Intero = 20.\nsia b: Intero = 4.\nrestituisce a meno b.")
    codice_ab = si.elenco_to_bytes(ic.call("TalecCodice", [sia_ab, len(sia_ab)]))
    want16m = si.elenco_to_bytes(ic.call("CodiceUscita", [16]))
    if codice_ab != want16m:
        print("FAIL: TalecCodice(F3d a-b=16)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3d a-b=16)")
    for raw, want in (
        (b"sia a: Intero = 44.\nsia b: Intero = 2.\nrestituisce a meno c.\n", b"TALE-E-TALEC-SEMANTICA-002"),
        (b"sia a: Intero = 2.\nsia b: Intero = 44.\nrestituisce a meno b.\n", b"TALE-E-TALEC-SEMANTICA-001"),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3d {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3d → {want.decode()}")

    # F3e (PNT-0021 Accettata)
    per_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-per.tale.txt"
    per_bytes = list(per_path.read_bytes())
    a64_per = si.elenco_to_bytes(ic.call("Talec", [per_bytes, len(per_bytes)]))
    if a64_per != want_a64:
        print("FAIL: Talec(exit42-per) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-per) ≡ exit42.a64.txt")
    codice_per = si.elenco_to_bytes(
        ic.call("TalecCodice", [per_bytes, len(per_bytes)])
    )
    if codice_per != bytes([64, 5, 128, 210, 48, 0, 128, 210, 1, 16, 0, 212]):
        print("FAIL: TalecCodice(exit42-per) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-per) ≡ canone 12 byte")
    sia_ba = list(b"sia a: Intero = 4.\nsia b: Intero = 4.\nrestituisce b per a.")
    codice_ba = si.elenco_to_bytes(ic.call("TalecCodice", [sia_ba, len(sia_ba)]))
    want16p = si.elenco_to_bytes(ic.call("CodiceUscita", [16]))
    if codice_ba != want16p:
        print("FAIL: TalecCodice(F3e b*a=16)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3e b*a=16)")
    for raw, want in (
        (b"sia a: Intero = 21.\nsia b: Intero = 2.\nrestituisce a per c.\n", b"TALE-E-TALEC-SEMANTICA-002"),
        (b"sia a: Intero = 20.\nsia b: Intero = 20.\nrestituisce a per b.\n", b"TALE-E-TALEC-SEMANTICA-001"),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3e {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3e → {want.decode()}")

    # F3f (PNT-0022 Accettata)
    tre_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia.tale.txt"
    tre_bytes = list(tre_path.read_bytes())
    a64_tre = si.elenco_to_bytes(ic.call("Talec", [tre_bytes, len(tre_bytes)]))
    if a64_tre != want_a64:
        print("FAIL: Talec(exit42-tre-sia) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia) ≡ exit42.a64.txt")
    codice_tre = si.elenco_to_bytes(
        ic.call("TalecCodice", [tre_bytes, len(tre_bytes)])
    )
    if codice_tre != bytes([64, 5, 128, 210, 48, 0, 128, 210, 1, 16, 0, 212]):
        print("FAIL: TalecCodice(exit42-tre-sia) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia) ≡ canone 12 byte")
    sia_abc = list(
        b"sia a: Intero = 1.\nsia b: Intero = 2.\nsia c: Intero = 7.\nrestituisce c."
    )
    codice_abc = si.elenco_to_bytes(ic.call("TalecCodice", [sia_abc, len(sia_abc)]))
    want7 = si.elenco_to_bytes(ic.call("CodiceUscita", [7]))
    if codice_abc != want7:
        print("FAIL: TalecCodice(F3f restituisce c=7)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3f restituisce c=7)")
    for raw, want in (
        (b"sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 42.\nrestituisce d.\n", b"TALE-E-TALEC-SEMANTICA-002"),
        (b"sia a: Intero = 0.\nsia b: Intero = 1.\nsia a: Intero = 42.\nrestituisce a.\n", b"TALE-E-TALEC-SEMANTICA-003"),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3f {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3f → {want.decode()}")

    # F3g (PNT-0023 Accettata)
    tre_piu_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-piu.tale.txt"
    tre_piu_bytes = list(tre_piu_path.read_bytes())
    a64_tre_piu = si.elenco_to_bytes(ic.call("Talec", [tre_piu_bytes, len(tre_piu_bytes)]))
    if a64_tre_piu != want_a64:
        print("FAIL: Talec(exit42-tre-sia-piu) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-piu) ≡ exit42.a64.txt")
    codice_tre_piu = si.elenco_to_bytes(
        ic.call("TalecCodice", [tre_piu_bytes, len(tre_piu_bytes)])
    )
    if codice_tre_piu != bytes([64, 5, 128, 210, 48, 0, 128, 210, 1, 16, 0, 212]):
        print("FAIL: TalecCodice(exit42-tre-sia-piu) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-piu) ≡ canone 12 byte")
    want42c = si.elenco_to_bytes(ic.call("CodiceUscita", [42]))
    sia_g_meno = list(
        b"sia a: Intero = 44.\nsia b: Intero = 2.\nsia c: Intero = 0.\nrestituisce a meno b."
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_g_meno, len(sia_g_meno)])) != want42c:
        print("FAIL: TalecCodice(F3g a meno b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3g a meno b=42)")
    sia_g_per = list(
        b"sia a: Intero = 21.\nsia b: Intero = 2.\nsia c: Intero = 0.\nrestituisce a per b."
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_g_per, len(sia_g_per)])) != want42c:
        print("FAIL: TalecCodice(F3g a per b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3g a per b=42)")
    for raw, want in (
        (
            b"sia a: Intero = 40.\nsia b: Intero = 2.\nsia c: Intero = 0.\nrestituisce a pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 200.\nsia b: Intero = 100.\nsia c: Intero = 0.\nrestituisce a pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3g {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3g → {want.decode()}")

    # F3h (PNT-0024 Accettata)
    f3h_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-piu-lit.tale.txt"
    f3h_bytes = list(f3h_path.read_bytes())
    a64_f3h = si.elenco_to_bytes(ic.call("Talec", [f3h_bytes, len(f3h_bytes)]))
    if a64_f3h != want_a64:
        print("FAIL: Talec(exit42-sia-piu-lit) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-piu-lit) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3h_bytes, len(f3h_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-piu-lit) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-piu-lit) ≡ canone 12 byte")
    sia_h_lit = list("sia a: Intero = 2.\nrestituisce 40 più a.".encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_h_lit, len(sia_h_lit)])) != want42c:
        print("FAIL: TalecCodice(F3h 40 più a=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3h 40 più a=42)")
    for raw, want in (
        (
            b"sia a: Intero = 40.\nrestituisce 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 200.\nrestituisce a pi\xc3\xb9 200.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            b"sia a: Intero = 21.\nrestituisce a pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3h {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3h → {want.decode()}")

    # F3i (PNT-0025 Accettata)
    f3i_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-piu-lit.tale.txt"
    f3i_bytes = list(f3i_path.read_bytes())
    a64_f3i = si.elenco_to_bytes(ic.call("Talec", [f3i_bytes, len(f3i_bytes)]))
    if a64_f3i != want_a64:
        print("FAIL: Talec(exit42-due-sia-piu-lit) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-piu-lit) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3i_bytes, len(f3i_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-piu-lit) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-piu-lit) ≡ canone 12 byte")
    sia_i_lit = list(
        "sia a: Intero = 2.\nsia b: Intero = 0.\nrestituisce 40 più a.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_i_lit, len(sia_i_lit)])) != want42c:
        print("FAIL: TalecCodice(F3i 40 più a=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3i 40 più a=42)")
    for raw, want in (
        (
            b"sia a: Intero = 40.\nsia b: Intero = 0.\nrestituisce 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 200.\nsia b: Intero = 0.\nrestituisce a pi\xc3\xb9 200.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3i {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3i → {want.decode()}")

    # F3j (PNT-0026 Accettata)
    f3j_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-piu-lit.tale.txt"
    f3j_bytes = list(f3j_path.read_bytes())
    a64_f3j = si.elenco_to_bytes(ic.call("Talec", [f3j_bytes, len(f3j_bytes)]))
    if a64_f3j != want_a64:
        print("FAIL: Talec(exit42-tre-sia-piu-lit) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-piu-lit) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3j_bytes, len(f3j_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-piu-lit) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-piu-lit) ≡ canone 12 byte")
    sia_j_lit = list(
        "sia a: Intero = 2.\nsia b: Intero = 0.\nsia c: Intero = 0.\n"
        "restituisce 40 più a.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_j_lit, len(sia_j_lit)])) != want42c:
        print("FAIL: TalecCodice(F3j 40 più a=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3j 40 più a=42)")
    for raw, want in (
        (
            b"sia a: Intero = 40.\nsia b: Intero = 0.\nsia c: Intero = 0.\n"
            b"restituisce 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 200.\nsia b: Intero = 0.\nsia c: Intero = 0.\n"
            b"restituisce a pi\xc3\xb9 200.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3j {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3j → {want.decode()}")

    # F3k (PNT-0027 Accettata)
    f3k_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena.tale.txt"
    f3k_bytes = list(f3k_path.read_bytes())
    a64_f3k = si.elenco_to_bytes(ic.call("Talec", [f3k_bytes, len(f3k_bytes)]))
    if a64_f3k != want_a64:
        print("FAIL: Talec(exit42-sia-catena) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3k_bytes, len(f3k_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena) ≡ canone 12 byte")
    sia_k_misto = list("sia a: Intero = 20.\nrestituisce a più 1 per 2.".encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_k_misto, len(sia_k_misto)])) != want42c:
        print("FAIL: TalecCodice(F3k a più 1 per 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3k a più 1 per 2=42)")
    for raw, want in (
        (
            b"sia a: Intero = 40.\nrestituisce a pi\xc3\xb9 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 200.\nrestituisce a pi\xc3\xb9 200 pi\xc3\xb9 0.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3k {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3k → {want.decode()}")

    # F3l (PNT-0028 Accettata)
    f3l_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena.tale.txt"
    f3l_bytes = list(f3l_path.read_bytes())
    a64_f3l = si.elenco_to_bytes(ic.call("Talec", [f3l_bytes, len(f3l_bytes)]))
    if a64_f3l != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3l_bytes, len(f3l_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena) ≡ canone 12 byte")
    sia_l_b = list(
        "sia a: Intero = 0.\nsia b: Intero = 40.\nrestituisce b più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_l_b, len(sia_l_b)])) != want42c:
        print("FAIL: TalecCodice(F3l b più 1 più 1=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3l b più 1 più 1=42)")
    for raw, want in (
        (
            b"sia a: Intero = 40.\nsia b: Intero = 0.\n"
            b"restituisce a pi\xc3\xb9 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 200.\nsia b: Intero = 0.\n"
            b"restituisce a pi\xc3\xb9 200 pi\xc3\xb9 0.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3l {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3l → {want.decode()}")

    # F3m (PNT-0029 Accettata)
    f3m_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena.tale.txt"
    f3m_bytes = list(f3m_path.read_bytes())
    a64_f3m = si.elenco_to_bytes(ic.call("Talec", [f3m_bytes, len(f3m_bytes)]))
    if a64_f3m != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3m_bytes, len(f3m_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena) ≡ canone 12 byte")
    sia_m_c = list(
        "sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 40.\n"
        "restituisce c più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_m_c, len(sia_m_c)])) != want42c:
        print("FAIL: TalecCodice(F3m c più 1 più 1=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3m c più 1 più 1=42)")
    for raw, want in (
        (
            b"sia a: Intero = 40.\nsia b: Intero = 0.\nsia c: Intero = 0.\n"
            b"restituisce a pi\xc3\xb9 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 200.\nsia b: Intero = 0.\nsia c: Intero = 0.\n"
            b"restituisce a pi\xc3\xb9 200 pi\xc3\xb9 0.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3m {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3m → {want.decode()}")

    # F3n (PNT-0030 Accettata)
    f3n_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-piu-lit.tale.txt"
    f3n_bytes = list(f3n_path.read_bytes())
    a64_f3n = si.elenco_to_bytes(ic.call("Talec", [f3n_bytes, len(f3n_bytes)]))
    if a64_f3n != want_a64:
        print("FAIL: Talec(exit42-piu-lit) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-piu-lit) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3n_bytes, len(f3n_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-piu-lit) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-piu-lit) ≡ canone 12 byte")
    sia_n_meno = list("restituisce 44 meno 2.".encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_n_meno, len(sia_n_meno)])) != want42c:
        print("FAIL: TalecCodice(F3n 44 meno 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3n 44 meno 2=42)")
    for raw, want in (
        (
            b"restituisce 200 pi\xc3\xb9 200.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            b"restituisce 40 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3n {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3n → {want.decode()}")

    # F3o (PNT-0031 Accettata)
    f3o_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena.tale.txt"
    f3o_bytes = list(f3o_path.read_bytes())
    a64_f3o = si.elenco_to_bytes(ic.call("Talec", [f3o_bytes, len(f3o_bytes)]))
    if a64_f3o != want_a64:
        print("FAIL: Talec(exit42-lit-catena) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3o_bytes, len(f3o_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena) ≡ canone 12 byte")
    sia_o_misto = list("restituisce 20 più 1 per 2.".encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_o_misto, len(sia_o_misto)])) != want42c:
        print("FAIL: TalecCodice(F3o 20 più 1 per 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3o 20 più 1 per 2=42)")
    for raw, want in (
        (
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            b"restituisce 40 pi\xc3\xb9 1 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3o {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3o → {want.decode()}")

    # F3p (PNT-0032 Accettata)
    f3p_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena4.tale.txt"
    f3p_bytes = list(f3p_path.read_bytes())
    a64_f3p = si.elenco_to_bytes(ic.call("Talec", [f3p_bytes, len(f3p_bytes)]))
    if a64_f3p != want_a64:
        print("FAIL: Talec(exit42-lit-catena4) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena4) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3p_bytes, len(f3p_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena4) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena4) ≡ canone 12 byte")
    sia_p_bind = list(
        "sia a: Intero = 39.\nrestituisce a più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_p_bind, len(sia_p_bind)])) != want42c:
        print("FAIL: TalecCodice(F3p a più 1 più 1 più 1=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3p a più 1 più 1 più 1=42)")
    for raw, want in (
        (
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            b"restituisce 39 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3p {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3p → {want.decode()}")

    # F3q (PNT-0033 Accettata)
    f3q_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena5.tale.txt"
    f3q_bytes = list(f3q_path.read_bytes())
    a64_f3q = si.elenco_to_bytes(ic.call("Talec", [f3q_bytes, len(f3q_bytes)]))
    if a64_f3q != want_a64:
        print("FAIL: Talec(exit42-lit-catena5) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena5) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3q_bytes, len(f3q_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena5) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena5) ≡ canone 12 byte")
    sia_q_bind = list(
        "sia a: Intero = 38.\nrestituisce a più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_q_bind, len(sia_q_bind)])) != want42c:
        print("FAIL: TalecCodice(F3q a più 1×4=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3q a più 1×4=42)")
    for raw, want in (
        (
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            b"restituisce 38 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3q {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3q → {want.decode()}")

    # F3r (PNT-0034 Accettata)
    f3r_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena6.tale.txt"
    f3r_bytes = list(f3r_path.read_bytes())
    a64_f3r = si.elenco_to_bytes(ic.call("Talec", [f3r_bytes, len(f3r_bytes)]))
    if a64_f3r != want_a64:
        print("FAIL: Talec(exit42-lit-catena6) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena6) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3r_bytes, len(f3r_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena6) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena6) ≡ canone 12 byte")
    sia_r_bind = list(
        "sia a: Intero = 37.\nrestituisce a più 1 più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_r_bind, len(sia_r_bind)])) != want42c:
        print("FAIL: TalecCodice(F3r a più 1×5=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3r a più 1×5=42)")
    for raw, want in (
        (
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            b"restituisce 37 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3r {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3r → {want.decode()}")

    # F3s (PNT-0035 Accettata)
    f3s_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena-nome.tale.txt"
    f3s_bytes = list(f3s_path.read_bytes())
    a64_f3s = si.elenco_to_bytes(ic.call("Talec", [f3s_bytes, len(f3s_bytes)]))
    if a64_f3s != want_a64:
        print("FAIL: Talec(exit42-sia-catena-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3s_bytes, len(f3s_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena-nome) ≡ canone 12 byte")
    sia_s_lit4 = list(
        "sia a: Intero = 0.\nrestituisce 39 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_s_lit4, len(sia_s_lit4)])) != want42c:
        print("FAIL: TalecCodice(F3s lit quarto=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3s lit quarto=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\nrestituisce 39 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\nrestituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3s {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3s → {want.decode()}")

    # F3t (PNT-0036 Accettata)
    f3t_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena-nome.tale.txt"
    f3t_bytes = list(f3t_path.read_bytes())
    a64_f3t = si.elenco_to_bytes(ic.call("Talec", [f3t_bytes, len(f3t_bytes)]))
    if a64_f3t != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3t_bytes, len(f3t_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena-nome) ≡ canone 12 byte")
    sia_t_nome_b = list(
        "sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 39 più 1 più 1 più b.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_t_nome_b, len(sia_t_nome_b)])) != want42c:
        print("FAIL: TalecCodice(F3t nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3t nome b=42)")
    sia_t_lit4 = list(
        "sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 39 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_t_lit4, len(sia_t_lit4)])) != want42c:
        print("FAIL: TalecCodice(F3t lit quarto=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3t lit quarto=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 39 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3t {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3t → {want.decode()}")

    # F3u (PNT-0037 Accettata)
    f3u_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena-nome.tale.txt"
    f3u_bytes = list(f3u_path.read_bytes())
    a64_f3u = si.elenco_to_bytes(ic.call("Talec", [f3u_bytes, len(f3u_bytes)]))
    if a64_f3u != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3u_bytes, len(f3u_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena-nome) ≡ canone 12 byte")
    sia_u_nome_c = list(
        "sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 39 più 1 più 1 più c.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_u_nome_c, len(sia_u_nome_c)])) != want42c:
        print("FAIL: TalecCodice(F3u nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3u nome c=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 39 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3u {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3u → {want.decode()}")

    # F3v (PNT-0038 Accettata)
    f3v_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena5-nome.tale.txt"
    f3v_bytes = list(f3v_path.read_bytes())
    a64_f3v = si.elenco_to_bytes(ic.call("Talec", [f3v_bytes, len(f3v_bytes)]))
    if a64_f3v != want_a64:
        print("FAIL: Talec(exit42-sia-catena5-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena5-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3v_bytes, len(f3v_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena5-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena5-nome) ≡ canone 12 byte")
    sia_v_lit5 = list(
        "sia a: Intero = 0.\nrestituisce 38 più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_v_lit5, len(sia_v_lit5)])) != want42c:
        print("FAIL: TalecCodice(F3v lit quinto=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3v lit quinto=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\nrestituisce 38 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\nrestituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3v {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3v → {want.decode()}")

    # F3w (PNT-0039 Accettata)
    f3w_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena5-nome.tale.txt"
    f3w_bytes = list(f3w_path.read_bytes())
    a64_f3w = si.elenco_to_bytes(ic.call("Talec", [f3w_bytes, len(f3w_bytes)]))
    if a64_f3w != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena5-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena5-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3w_bytes, len(f3w_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena5-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena5-nome) ≡ canone 12 byte")
    sia_w_nome_b = list(
        "sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 38 più 1 più 1 più 1 più b.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_w_nome_b, len(sia_w_nome_b)])) != want42c:
        print("FAIL: TalecCodice(F3w nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3w nome b=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 38 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3w {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3w → {want.decode()}")

    # F3x (PNT-0040 Accettata)
    f3x_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena5-nome.tale.txt"
    f3x_bytes = list(f3x_path.read_bytes())
    a64_f3x = si.elenco_to_bytes(ic.call("Talec", [f3x_bytes, len(f3x_bytes)]))
    if a64_f3x != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena5-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena5-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3x_bytes, len(f3x_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena5-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena5-nome) ≡ canone 12 byte")
    sia_x_nome_c = list(
        "sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 38 più 1 più 1 più 1 più c.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_x_nome_c, len(sia_x_nome_c)])) != want42c:
        print("FAIL: TalecCodice(F3x nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3x nome c=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 38 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3x {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3x → {want.decode()}")

    # F3y (PNT-0041 Accettata)
    f3y_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena6-nome.tale.txt"
    f3y_bytes = list(f3y_path.read_bytes())
    a64_f3y = si.elenco_to_bytes(ic.call("Talec", [f3y_bytes, len(f3y_bytes)]))
    if a64_f3y != want_a64:
        print("FAIL: Talec(exit42-sia-catena6-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena6-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3y_bytes, len(f3y_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena6-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena6-nome) ≡ canone 12 byte")
    sia_y_lit6 = list(
        "sia a: Intero = 0.\nrestituisce 37 più 1 più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_y_lit6, len(sia_y_lit6)])) != want42c:
        print("FAIL: TalecCodice(F3y lit sesto=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3y lit sesto=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\nrestituisce 37 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\nrestituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3y {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3y → {want.decode()}")

    # F3z (PNT-0042 Accettata)
    f3z_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena6-nome.tale.txt"
    f3z_bytes = list(f3z_path.read_bytes())
    a64_f3z = si.elenco_to_bytes(ic.call("Talec", [f3z_bytes, len(f3z_bytes)]))
    if a64_f3z != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena6-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena6-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3z_bytes, len(f3z_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena6-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena6-nome) ≡ canone 12 byte")
    sia_z_nome_b = list(
        "sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 37 più 1 più 1 più 1 più 1 più b.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_z_nome_b, len(sia_z_nome_b)])) != want42c:
        print("FAIL: TalecCodice(F3z nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3z nome b=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 37 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3z {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3z → {want.decode()}")

    # F3aa (PNT-0043 Accettata)
    f3aa_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena6-nome.tale.txt"
    f3aa_bytes = list(f3aa_path.read_bytes())
    a64_f3aa = si.elenco_to_bytes(ic.call("Talec", [f3aa_bytes, len(f3aa_bytes)]))
    if a64_f3aa != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena6-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena6-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3aa_bytes, len(f3aa_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena6-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena6-nome) ≡ canone 12 byte")
    sia_aa_nome_c = list(
        "sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\n"
        "restituisce 37 più 1 più 1 più 1 più 1 più c.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_aa_nome_c, len(sia_aa_nome_c)])) != want42c:
        print("FAIL: TalecCodice(F3aa nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3aa nome c=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\n"
            b"restituisce 37 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3aa {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3aa → {want.decode()}")

    # F3ab (PNT-0044 Accettata)
    f3ab_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena7.tale.txt"
    f3ab_bytes = list(f3ab_path.read_bytes())
    a64_f3ab = si.elenco_to_bytes(ic.call("Talec", [f3ab_bytes, len(f3ab_bytes)]))
    if a64_f3ab != want_a64:
        print("FAIL: Talec(exit42-lit-catena7) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena7) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ab_bytes, len(f3ab_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena7) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena7) ≡ canone 12 byte")
    sia_ab_bind = list(
        "sia a: Intero = 36.\nrestituisce a più 1 più 1 più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ab_bind, len(sia_ab_bind)])) != want42c:
        print("FAIL: TalecCodice(F3ab a più 1×6=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ab a più 1×6=42)")
    for raw, want in (
        (
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            b"restituisce 36 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ab {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ab → {want.decode()}")

    # F3ac (PNT-0045 Accettata)
    f3ac_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena7-nome.tale.txt"
    f3ac_bytes = list(f3ac_path.read_bytes())
    a64_f3ac = si.elenco_to_bytes(ic.call("Talec", [f3ac_bytes, len(f3ac_bytes)]))
    if a64_f3ac != want_a64:
        print("FAIL: Talec(exit42-sia-catena7-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena7-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ac_bytes, len(f3ac_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena7-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena7-nome) ≡ canone 12 byte")
    sia_ac_lit7 = list(
        "sia a: Intero = 0.\nrestituisce 36 più 1 più 1 più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ac_lit7, len(sia_ac_lit7)])) != want42c:
        print("FAIL: TalecCodice(F3ac lit settimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ac lit settimo=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\nrestituisce 36 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\nrestituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ac {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ac → {want.decode()}")

    # F3ad (PNT-0046 Accettata)
    f3ad_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena7-nome.tale.txt"
    f3ad_bytes = list(f3ad_path.read_bytes())
    a64_f3ad = si.elenco_to_bytes(ic.call("Talec", [f3ad_bytes, len(f3ad_bytes)]))
    if a64_f3ad != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena7-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena7-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ad_bytes, len(f3ad_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena7-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena7-nome) ≡ canone 12 byte")
    sia_ad_nome_b = list(
        "sia a: Intero = 0.\nsia b: Intero = 1.\n"
        "restituisce 36 più 1 più 1 più 1 più 1 più 1 più b.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ad_nome_b, len(sia_ad_nome_b)])) != want42c:
        print("FAIL: TalecCodice(F3ad nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ad nome b=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\nsia b: Intero = 0.\n"
            b"restituisce 36 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\nsia b: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ad {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ad → {want.decode()}")

    # F3ae (PNT-0047 Accettata)
    f3ae_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena7-nome.tale.txt"
    f3ae_bytes = list(f3ae_path.read_bytes())
    a64_f3ae = si.elenco_to_bytes(ic.call("Talec", [f3ae_bytes, len(f3ae_bytes)]))
    if a64_f3ae != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena7-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena7-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ae_bytes, len(f3ae_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena7-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena7-nome) ≡ canone 12 byte")
    sia_ae_nome_c = list(
        "sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\n"
        "restituisce 36 più 1 più 1 più 1 più 1 più 1 più c.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ae_nome_c, len(sia_ae_nome_c)])) != want42c:
        print("FAIL: TalecCodice(F3ae nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ae nome c=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\n"
            b"restituisce 36 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ae {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ae → {want.decode()}")

    # F3af (PNT-0048 Accettata)
    f3af_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena8.tale.txt"
    f3af_bytes = list(f3af_path.read_bytes())
    a64_f3af = si.elenco_to_bytes(ic.call("Talec", [f3af_bytes, len(f3af_bytes)]))
    if a64_f3af != want_a64:
        print("FAIL: Talec(exit42-lit-catena8) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena8) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3af_bytes, len(f3af_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena8) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena8) ≡ canone 12 byte")
    sia_af_bind = list(
        "sia a: Intero = 35.\nrestituisce a più 1 più 1 più 1 più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_af_bind, len(sia_af_bind)])) != want42c:
        print("FAIL: TalecCodice(F3af a più 1×7=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3af a più 1×7=42)")
    for raw, want in (
        (
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            b"restituisce 35 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3af {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3af → {want.decode()}")

    # F3ag (PNT-0049 Accettata)
    f3ag_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena8-nome.tale.txt"
    f3ag_bytes = list(f3ag_path.read_bytes())
    a64_f3ag = si.elenco_to_bytes(ic.call("Talec", [f3ag_bytes, len(f3ag_bytes)]))
    if a64_f3ag != want_a64:
        print("FAIL: Talec(exit42-sia-catena8-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena8-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ag_bytes, len(f3ag_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena8-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena8-nome) ≡ canone 12 byte")
    sia_ag_lit8 = list(
        "sia a: Intero = 0.\nrestituisce 35 più 1 più 1 più 1 più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ag_lit8, len(sia_ag_lit8)])) != want42c:
        print("FAIL: TalecCodice(F3ag lit ottavo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ag lit ottavo=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\nrestituisce 35 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\nrestituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ag {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ag → {want.decode()}")

    # F3ah (PNT-0050 Accettata)
    f3ah_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena8-nome.tale.txt"
    f3ah_bytes = list(f3ah_path.read_bytes())
    a64_f3ah = si.elenco_to_bytes(ic.call("Talec", [f3ah_bytes, len(f3ah_bytes)]))
    if a64_f3ah != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena8-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena8-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ah_bytes, len(f3ah_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena8-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena8-nome) ≡ canone 12 byte")
    sia_ah_nome_b = list(
        "sia a: Intero = 0.\nsia b: Intero = 1.\n"
        "restituisce 35 più 1 più 1 più 1 più 1 più 1 più 1 più b.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ah_nome_b, len(sia_ah_nome_b)])) != want42c:
        print("FAIL: TalecCodice(F3ah nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ah nome b=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\nsia b: Intero = 0.\n"
            b"restituisce 35 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\nsia b: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ah {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ah → {want.decode()}")

    # F3ai (PNT-0051 Accettata)
    f3ai_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena8-nome.tale.txt"
    f3ai_bytes = list(f3ai_path.read_bytes())
    a64_f3ai = si.elenco_to_bytes(ic.call("Talec", [f3ai_bytes, len(f3ai_bytes)]))
    if a64_f3ai != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena8-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena8-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ai_bytes, len(f3ai_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena8-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena8-nome) ≡ canone 12 byte")
    sia_ai_nome_c = list(
        "sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\n"
        "restituisce 35 più 1 più 1 più 1 più 1 più 1 più 1 più c.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ai_nome_c, len(sia_ai_nome_c)])) != want42c:
        print("FAIL: TalecCodice(F3ai nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ai nome c=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\n"
            b"restituisce 35 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ai {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ai → {want.decode()}")

    # F3aj (PNT-0052 Accettata)
    f3aj_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena9.tale.txt"
    f3aj_bytes = list(f3aj_path.read_bytes())
    a64_f3aj = si.elenco_to_bytes(ic.call("Talec", [f3aj_bytes, len(f3aj_bytes)]))
    if a64_f3aj != want_a64:
        print("FAIL: Talec(exit42-lit-catena9) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena9) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3aj_bytes, len(f3aj_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena9) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena9) ≡ canone 12 byte")
    sia_aj_bind = list(
        "sia a: Intero = 34.\n"
        "restituisce a più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_aj_bind, len(sia_aj_bind)])) != want42c:
        print("FAIL: TalecCodice(F3aj a più 1×8=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3aj a più 1×8=42)")
    for raw, want in (
        (
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            b"restituisce 34 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3aj {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3aj → {want.decode()}")

    # F3ak (PNT-0053 Accettata)
    f3ak_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena9-nome.tale.txt"
    f3ak_bytes = list(f3ak_path.read_bytes())
    a64_f3ak = si.elenco_to_bytes(ic.call("Talec", [f3ak_bytes, len(f3ak_bytes)]))
    if a64_f3ak != want_a64:
        print("FAIL: Talec(exit42-sia-catena9-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena9-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ak_bytes, len(f3ak_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena9-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena9-nome) ≡ canone 12 byte")
    sia_ak_lit9 = list(
        "sia a: Intero = 0.\n"
        "restituisce 34 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ak_lit9, len(sia_ak_lit9)])) != want42c:
        print("FAIL: TalecCodice(F3ak lit nono=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ak lit nono=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"restituisce 34 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ak {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ak → {want.decode()}")

    # F3al (PNT-0054 Accettata)
    f3al_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena9-nome.tale.txt"
    f3al_bytes = list(f3al_path.read_bytes())
    a64_f3al = si.elenco_to_bytes(ic.call("Talec", [f3al_bytes, len(f3al_bytes)]))
    if a64_f3al != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena9-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena9-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3al_bytes, len(f3al_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena9-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena9-nome) ≡ canone 12 byte")
    sia_al_nome_b = list(
        "sia a: Intero = 0.\nsia b: Intero = 1.\n"
        "restituisce 34 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più b.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_al_nome_b, len(sia_al_nome_b)])) != want42c:
        print("FAIL: TalecCodice(F3al nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3al nome b=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\nsia b: Intero = 0.\n"
            b"restituisce 34 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\nsia b: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3al {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3al → {want.decode()}")

    # F3am (PNT-0055 Accettata)
    f3am_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena9-nome.tale.txt"
    f3am_bytes = list(f3am_path.read_bytes())
    a64_f3am = si.elenco_to_bytes(ic.call("Talec", [f3am_bytes, len(f3am_bytes)]))
    if a64_f3am != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena9-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena9-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3am_bytes, len(f3am_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena9-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena9-nome) ≡ canone 12 byte")
    sia_am_nome_c = list(
        "sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\n"
        "restituisce 34 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più c.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_am_nome_c, len(sia_am_nome_c)])) != want42c:
        print("FAIL: TalecCodice(F3am nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3am nome c=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\n"
            b"restituisce 34 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3am {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3am → {want.decode()}")

    # F3an (PNT-0056 Accettata)
    f3an_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena10.tale.txt"
    f3an_bytes = list(f3an_path.read_bytes())
    a64_f3an = si.elenco_to_bytes(ic.call("Talec", [f3an_bytes, len(f3an_bytes)]))
    if a64_f3an != want_a64:
        print("FAIL: Talec(exit42-lit-catena10) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena10) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3an_bytes, len(f3an_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena10) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena10) ≡ canone 12 byte")
    sia_an_bind = list(
        "sia a: Intero = 33.\n"
        "restituisce a più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_an_bind, len(sia_an_bind)])) != want42c:
        print("FAIL: TalecCodice(F3an a più 1×9=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3an a più 1×9=42)")
    for raw, want in (
        (
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            b"restituisce 33 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3an {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3an → {want.decode()}")

    # F3ao (PNT-0057 Accettata)
    f3ao_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena10-nome.tale.txt"
    f3ao_bytes = list(f3ao_path.read_bytes())
    a64_f3ao = si.elenco_to_bytes(ic.call("Talec", [f3ao_bytes, len(f3ao_bytes)]))
    if a64_f3ao != want_a64:
        print("FAIL: Talec(exit42-sia-catena10-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena10-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ao_bytes, len(f3ao_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena10-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena10-nome) ≡ canone 12 byte")
    sia_ao_lit = list(
        "sia a: Intero = 0.\n"
        "restituisce 33 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ao_lit, len(sia_ao_lit)])) != want42c:
        print("FAIL: TalecCodice(F3ao lit decimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ao lit decimo=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"restituisce 33 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ao {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ao → {want.decode()}")

    # F3ap (PNT-0058 Accettata)
    f3ap_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena10-nome.tale.txt"
    f3ap_bytes = list(f3ap_path.read_bytes())
    a64_f3ap = si.elenco_to_bytes(ic.call("Talec", [f3ap_bytes, len(f3ap_bytes)]))
    if a64_f3ap != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena10-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena10-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ap_bytes, len(f3ap_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena10-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena10-nome) ≡ canone 12 byte")
    sia_ap_b = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 1.\n"
        "restituisce 33 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più b.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ap_b, len(sia_ap_b)])) != want42c:
        print("FAIL: TalecCodice(F3ap nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ap nome b=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 33 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ap {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ap → {want.decode()}")

    # F3aq (PNT-0059 Accettata)
    f3aq_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena10-nome.tale.txt"
    f3aq_bytes = list(f3aq_path.read_bytes())
    a64_f3aq = si.elenco_to_bytes(ic.call("Talec", [f3aq_bytes, len(f3aq_bytes)]))
    if a64_f3aq != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena10-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena10-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3aq_bytes, len(f3aq_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena10-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena10-nome) ≡ canone 12 byte")
    sia_aq_c = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 0.\n"
        "sia c: Intero = 1.\n"
        "restituisce 33 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più c.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_aq_c, len(sia_aq_c)])) != want42c:
        print("FAIL: TalecCodice(F3aq nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3aq nome c=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 33 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3aq {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3aq → {want.decode()}")

    # F3ar (PNT-0060 Accettata)
    f3ar_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena11.tale.txt"
    f3ar_bytes = list(f3ar_path.read_bytes())
    a64_f3ar = si.elenco_to_bytes(ic.call("Talec", [f3ar_bytes, len(f3ar_bytes)]))
    if a64_f3ar != want_a64:
        print("FAIL: Talec(exit42-lit-catena11) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena11) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ar_bytes, len(f3ar_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena11) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena11) ≡ canone 12 byte")
    sia_ar_bind = list(
        "sia a: Intero = 32.\n"
        "restituisce a più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ar_bind, len(sia_ar_bind)])) != want42c:
        print("FAIL: TalecCodice(F3ar a più 1×10=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ar a più 1×10=42)")
    for raw, want in (
        (
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            b"restituisce 32 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ar {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ar → {want.decode()}")

    # F3as (PNT-0061 Accettata)
    f3as_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena11-nome.tale.txt"
    f3as_bytes = list(f3as_path.read_bytes())
    a64_f3as = si.elenco_to_bytes(ic.call("Talec", [f3as_bytes, len(f3as_bytes)]))
    if a64_f3as != want_a64:
        print("FAIL: Talec(exit42-sia-catena11-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena11-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3as_bytes, len(f3as_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena11-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena11-nome) ≡ canone 12 byte")
    sia_as_lit = list(
        "sia a: Intero = 0.\n"
        "restituisce 32 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_as_lit, len(sia_as_lit)])) != want42c:
        print("FAIL: TalecCodice(F3as lit undicesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3as lit undicesimo=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"restituisce 32 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3as {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3as → {want.decode()}")

    # F3at (PNT-0062 Accettata)
    f3at_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena11-nome.tale.txt"
    f3at_bytes = list(f3at_path.read_bytes())
    a64_f3at = si.elenco_to_bytes(ic.call("Talec", [f3at_bytes, len(f3at_bytes)]))
    if a64_f3at != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena11-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena11-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3at_bytes, len(f3at_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena11-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena11-nome) ≡ canone 12 byte")
    sia_at_b = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 1.\n"
        "restituisce 32 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più b.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_at_b, len(sia_at_b)])) != want42c:
        print("FAIL: TalecCodice(F3at nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3at nome b=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 32 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3at {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3at → {want.decode()}")

    # F3au (PNT-0063 Accettata)
    f3au_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena11-nome.tale.txt"
    f3au_bytes = list(f3au_path.read_bytes())
    a64_f3au = si.elenco_to_bytes(ic.call("Talec", [f3au_bytes, len(f3au_bytes)]))
    if a64_f3au != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena11-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena11-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3au_bytes, len(f3au_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena11-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena11-nome) ≡ canone 12 byte")
    sia_au_c = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 0.\n"
        "sia c: Intero = 1.\n"
        "restituisce 32 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più c.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_au_c, len(sia_au_c)])) != want42c:
        print("FAIL: TalecCodice(F3au nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3au nome c=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 32 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3au {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3au → {want.decode()}")

    # F3av (PNT-0064 Accettata)
    f3av_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena12.tale.txt"
    f3av_bytes = list(f3av_path.read_bytes())
    a64_f3av = si.elenco_to_bytes(ic.call("Talec", [f3av_bytes, len(f3av_bytes)]))
    if a64_f3av != want_a64:
        print("FAIL: Talec(exit42-lit-catena12) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena12) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3av_bytes, len(f3av_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena12) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena12) ≡ canone 12 byte")
    sia_av = list(
        "restituisce 30 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 2.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_av, len(sia_av)])) != want42c:
        print("FAIL: TalecCodice(F3av a più 1×10 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3av a più 1×10 + 2=42)")
    for raw, want in (
        (
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            b"restituisce 32 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3av {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3av → {want.decode()}")

    # F3aw (PNT-0065 Accettata)
    f3aw_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena12-nome.tale.txt"
    f3aw_bytes = list(f3aw_path.read_bytes())
    a64_f3aw = si.elenco_to_bytes(ic.call("Talec", [f3aw_bytes, len(f3aw_bytes)]))
    if a64_f3aw != want_a64:
        print("FAIL: Talec(exit42-sia-catena12-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena12-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3aw_bytes, len(f3aw_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena12-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena12-nome) ≡ canone 12 byte")
    sia_aw_lit = list(
        "sia a: Intero = 0.\n"
        "restituisce 31 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_aw_lit, len(sia_aw_lit)])) != want42c:
        print("FAIL: TalecCodice(F3aw lit dodicesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3aw lit dodicesimo=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"restituisce 31 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3aw {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3aw → {want.decode()}")

    # F3ax (PNT-0066 Accettata)
    f3ax_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena12-nome.tale.txt"
    f3ax_bytes = list(f3ax_path.read_bytes())
    a64_f3ax = si.elenco_to_bytes(ic.call("Talec", [f3ax_bytes, len(f3ax_bytes)]))
    if a64_f3ax != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena12-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena12-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ax_bytes, len(f3ax_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena12-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena12-nome) ≡ canone 12 byte")
    sia_ax_b = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 1.\n"
        "restituisce 31 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più b.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ax_b, len(sia_ax_b)])) != want42c:
        print("FAIL: TalecCodice(F3ax nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ax nome b=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 31 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ax {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ax → {want.decode()}")

    # F3ay (PNT-0067 Accettata)
    f3ay_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena12-nome.tale.txt"
    f3ay_bytes = list(f3ay_path.read_bytes())
    a64_f3ay = si.elenco_to_bytes(ic.call("Talec", [f3ay_bytes, len(f3ay_bytes)]))
    if a64_f3ay != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena12-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena12-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ay_bytes, len(f3ay_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena12-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena12-nome) ≡ canone 12 byte")
    sia_ay_c = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 0.\n"
        "sia c: Intero = 1.\n"
        "restituisce 31 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più c.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ay_c, len(sia_ay_c)])) != want42c:
        print("FAIL: TalecCodice(F3ay nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ay nome c=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 31 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ay {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ay → {want.decode()}")

    # F3az (PNT-0068 Accettata)
    f3az_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena13.tale.txt"
    f3az_bytes = list(f3az_path.read_bytes())
    a64_f3az = si.elenco_to_bytes(ic.call("Talec", [f3az_bytes, len(f3az_bytes)]))
    if a64_f3az != want_a64:
        print("FAIL: Talec(exit42-lit-catena13) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena13) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3az_bytes, len(f3az_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena13) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena13) ≡ canone 12 byte")
    sia_az = list(
        "restituisce 29 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 2.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_az, len(sia_az)])) != want42c:
        print("FAIL: TalecCodice(F3az a più 1×11 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3az a più 1×11 + 2=42)")
    for raw, want in (
        (
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            b"restituisce 32 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3az {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3az → {want.decode()}")

    # F3ba (PNT-0069 Accettata)
    f3ba_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena13-nome.tale.txt"
    f3ba_bytes = list(f3ba_path.read_bytes())
    a64_f3ba = si.elenco_to_bytes(ic.call("Talec", [f3ba_bytes, len(f3ba_bytes)]))
    if a64_f3ba != want_a64:
        print("FAIL: Talec(exit42-sia-catena13-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena13-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ba_bytes, len(f3ba_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena13-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena13-nome) ≡ canone 12 byte")
    sia_ba_lit = list(
        "sia a: Intero = 0.\n"
        "restituisce 30 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ba_lit, len(sia_ba_lit)])) != want42c:
        print("FAIL: TalecCodice(F3ba lit tredicesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ba lit tredicesimo=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"restituisce 30 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ba {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ba → {want.decode()}")

    # F3bb (PNT-0070 Accettata)
    f3bb_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena13-nome.tale.txt"
    f3bb_bytes = list(f3bb_path.read_bytes())
    a64_f3bb = si.elenco_to_bytes(ic.call("Talec", [f3bb_bytes, len(f3bb_bytes)]))
    if a64_f3bb != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena13-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena13-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3bb_bytes, len(f3bb_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena13-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena13-nome) ≡ canone 12 byte")
    sia_bb_b = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 1.\n"
        "restituisce 30 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più b.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_bb_b, len(sia_bb_b)])) != want42c:
        print("FAIL: TalecCodice(F3bb nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3bb nome b=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 30 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3bb {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3bb → {want.decode()}")

    # F3bc (PNT-0071 Accettata)
    f3bc_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena13-nome.tale.txt"
    f3bc_bytes = list(f3bc_path.read_bytes())
    a64_f3bc = si.elenco_to_bytes(ic.call("Talec", [f3bc_bytes, len(f3bc_bytes)]))
    if a64_f3bc != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena13-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena13-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3bc_bytes, len(f3bc_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena13-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena13-nome) ≡ canone 12 byte")
    sia_bc_c = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 0.\n"
        "sia c: Intero = 1.\n"
        "restituisce 30 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più c.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_bc_c, len(sia_bc_c)])) != want42c:
        print("FAIL: TalecCodice(F3bc nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3bc nome c=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 30 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3bc {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3bc → {want.decode()}")

    # F3bd (PNT-0072 Accettata)
    f3bd_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena14.tale.txt"
    f3bd_bytes = list(f3bd_path.read_bytes())
    a64_f3bd = si.elenco_to_bytes(ic.call("Talec", [f3bd_bytes, len(f3bd_bytes)]))
    if a64_f3bd != want_a64:
        print("FAIL: Talec(exit42-lit-catena14) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena14) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3bd_bytes, len(f3bd_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena14) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena14) ≡ canone 12 byte")
    sia_bd = list(
        "restituisce 28 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 2.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_bd, len(sia_bd)])) != want42c:
        print("FAIL: TalecCodice(F3bd a più 1×12 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3bd a più 1×12 + 2=42)")
    for raw, want in (
        (
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            b"restituisce 29 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3bd {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3bd → {want.decode()}")

    # F3be (PNT-0073 Accettata)
    f3be_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena14-nome.tale.txt"
    f3be_bytes = list(f3be_path.read_bytes())
    a64_f3be = si.elenco_to_bytes(ic.call("Talec", [f3be_bytes, len(f3be_bytes)]))
    if a64_f3be != want_a64:
        print("FAIL: Talec(exit42-sia-catena14-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena14-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3be_bytes, len(f3be_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena14-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena14-nome) ≡ canone 12 byte")
    sia_be_lit = list(
        "sia a: Intero = 0.\n"
        "restituisce 29 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_be_lit, len(sia_be_lit)])) != want42c:
        print("FAIL: TalecCodice(F3be lit quattordicesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3be lit quattordicesimo=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"restituisce 29 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3be {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3be → {want.decode()}")

    # F3bf (PNT-0074 Accettata)
    f3bf_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena14-nome.tale.txt"
    f3bf_bytes = list(f3bf_path.read_bytes())
    a64_f3bf = si.elenco_to_bytes(ic.call("Talec", [f3bf_bytes, len(f3bf_bytes)]))
    if a64_f3bf != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena14-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena14-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3bf_bytes, len(f3bf_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena14-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena14-nome) ≡ canone 12 byte")
    sia_bf_b = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 1.\n"
        "restituisce 29 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più b.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_bf_b, len(sia_bf_b)])) != want42c:
        print("FAIL: TalecCodice(F3bf nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3bf nome b=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 29 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3bf {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3bf → {want.decode()}")

    # F3bg (PNT-0075 Accettata)
    f3bg_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena14-nome.tale.txt"
    f3bg_bytes = list(f3bg_path.read_bytes())
    a64_f3bg = si.elenco_to_bytes(ic.call("Talec", [f3bg_bytes, len(f3bg_bytes)]))
    if a64_f3bg != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena14-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena14-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3bg_bytes, len(f3bg_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena14-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena14-nome) ≡ canone 12 byte")
    sia_bg_c = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 0.\n"
        "sia c: Intero = 1.\n"
        "restituisce 29 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più c.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_bg_c, len(sia_bg_c)])) != want42c:
        print("FAIL: TalecCodice(F3bg nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3bg nome c=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 29 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3bg {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3bg → {want.decode()}")

    # F3bh (PNT-0076 Accettata)
    f3bh_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena15.tale.txt"
    f3bh_bytes = list(f3bh_path.read_bytes())
    a64_f3bh = si.elenco_to_bytes(ic.call("Talec", [f3bh_bytes, len(f3bh_bytes)]))
    if a64_f3bh != want_a64:
        print("FAIL: Talec(exit42-lit-catena15) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena15) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3bh_bytes, len(f3bh_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena15) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena15) ≡ canone 12 byte")
    sia_bh = list(
        "restituisce 27 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 2.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_bh, len(sia_bh)])) != want42c:
        print("FAIL: TalecCodice(F3bh a più 1×13 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3bh a più 1×13 + 2=42)")
    for raw, want in (
        (
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            b"restituisce 28 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3bh {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3bh → {want.decode()}")

    # F3bi (PNT-0077 Accettata)
    f3bi_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena15-nome.tale.txt"
    f3bi_bytes = list(f3bi_path.read_bytes())
    a64_f3bi = si.elenco_to_bytes(ic.call("Talec", [f3bi_bytes, len(f3bi_bytes)]))
    if a64_f3bi != want_a64:
        print("FAIL: Talec(exit42-sia-catena15-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena15-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3bi_bytes, len(f3bi_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena15-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena15-nome) ≡ canone 12 byte")
    sia_bi = list(
        "sia a: Intero = 0.\n"
        "restituisce 28 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_bi, len(sia_bi)])) != want42c:
        print("FAIL: TalecCodice(F3bi lit quindicesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3bi lit quindicesimo=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"restituisce 28 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3bi {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3bi → {want.decode()}")

    # F3bj (PNT-0078 Accettata)
    f3bj_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena15-nome.tale.txt"
    f3bj_bytes = list(f3bj_path.read_bytes())
    a64_f3bj = si.elenco_to_bytes(ic.call("Talec", [f3bj_bytes, len(f3bj_bytes)]))
    if a64_f3bj != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena15-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena15-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3bj_bytes, len(f3bj_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena15-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena15-nome) ≡ canone 12 byte")
    sia_bj = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 1.\n"
        "restituisce 28 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più b.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_bj, len(sia_bj)])) != want42c:
        print("FAIL: TalecCodice(F3bj nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3bj nome b=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 28 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3bj {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3bj → {want.decode()}")

    # F3bk (PNT-0079 Accettata)
    f3bk_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena15-nome.tale.txt"
    f3bk_bytes = list(f3bk_path.read_bytes())
    a64_f3bk = si.elenco_to_bytes(ic.call("Talec", [f3bk_bytes, len(f3bk_bytes)]))
    if a64_f3bk != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena15-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena15-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3bk_bytes, len(f3bk_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena15-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena15-nome) ≡ canone 12 byte")
    sia_bk = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 0.\n"
        "sia c: Intero = 1.\n"
        "restituisce 28 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più c.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_bk, len(sia_bk)])) != want42c:
        print("FAIL: TalecCodice(F3bk nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3bk nome c=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 28 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3bk {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3bk → {want.decode()}")

    # F3bl (PNT-0080 Accettata)
    f3bl_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena16.tale.txt"
    f3bl_bytes = list(f3bl_path.read_bytes())
    a64_f3bl = si.elenco_to_bytes(ic.call("Talec", [f3bl_bytes, len(f3bl_bytes)]))
    if a64_f3bl != want_a64:
        print("FAIL: Talec(exit42-lit-catena16) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena16) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3bl_bytes, len(f3bl_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena16) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena16) ≡ canone 12 byte")
    sia_bl = list(
        "restituisce 26 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 2.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_bl, len(sia_bl)])) != want42c:
        print("FAIL: TalecCodice(F3bl a più 1×14 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3bl a più 1×14 + 2=42)")
    for raw, want in (
        (
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            b"restituisce 27 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3bl {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3bl → {want.decode()}")

    # F3bm (PNT-0081 Accettata)
    f3bm_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena16-nome.tale.txt"
    f3bm_bytes = list(f3bm_path.read_bytes())
    a64_f3bm = si.elenco_to_bytes(ic.call("Talec", [f3bm_bytes, len(f3bm_bytes)]))
    if a64_f3bm != want_a64:
        print("FAIL: Talec(exit42-sia-catena16-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena16-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3bm_bytes, len(f3bm_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena16-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena16-nome) ≡ canone 12 byte")
    sia_bm = list(
        "sia a: Intero = 0.\n"
        "restituisce 27 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_bm, len(sia_bm)])) != want42c:
        print("FAIL: TalecCodice(F3bm lit sedicesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3bm lit sedicesimo=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"restituisce 27 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3bm {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3bm → {want.decode()}")

    # F3bn (PNT-0082 Accettata)
    f3bn_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena16-nome.tale.txt"
    f3bn_bytes = list(f3bn_path.read_bytes())
    a64_f3bn = si.elenco_to_bytes(ic.call("Talec", [f3bn_bytes, len(f3bn_bytes)]))
    if a64_f3bn != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena16-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena16-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3bn_bytes, len(f3bn_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena16-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena16-nome) ≡ canone 12 byte")
    sia_bn = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 1.\n"
        "restituisce 27 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più b.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_bn, len(sia_bn)])) != want42c:
        print("FAIL: TalecCodice(F3bn nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3bn nome b=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 27 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3bn {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3bn → {want.decode()}")

    # F3bo (PNT-0083 Accettata)
    f3bo_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena16-nome.tale.txt"
    f3bo_bytes = list(f3bo_path.read_bytes())
    a64_f3bo = si.elenco_to_bytes(ic.call("Talec", [f3bo_bytes, len(f3bo_bytes)]))
    if a64_f3bo != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena16-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena16-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3bo_bytes, len(f3bo_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena16-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena16-nome) ≡ canone 12 byte")
    sia_bo = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 0.\n"
        "sia c: Intero = 1.\n"
        "restituisce 27 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più c.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_bo, len(sia_bo)])) != want42c:
        print("FAIL: TalecCodice(F3bo nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3bo nome c=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 27 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3bo {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3bo → {want.decode()}")

    # F3bp (PNT-0084 Accettata)
    f3bp_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena17.tale.txt"
    f3bp_bytes = list(f3bp_path.read_bytes())
    a64_f3bp = si.elenco_to_bytes(ic.call("Talec", [f3bp_bytes, len(f3bp_bytes)]))
    if a64_f3bp != want_a64:
        print("FAIL: Talec(exit42-lit-catena17) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena17) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3bp_bytes, len(f3bp_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena17) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena17) ≡ canone 12 byte")
    sia_bp = list(
        "restituisce 25 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 2.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_bp, len(sia_bp)])) != want42c:
        print("FAIL: TalecCodice(F3bp a più 1×15 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3bp a più 1×15 + 2=42)")
    for raw, want in (
        (
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            b"restituisce 26 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3bp {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3bp → {want.decode()}")

    # F3bq (PNT-0085 Accettata)
    f3bq_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena17-nome.tale.txt"
    f3bq_bytes = list(f3bq_path.read_bytes())
    a64_f3bq = si.elenco_to_bytes(ic.call("Talec", [f3bq_bytes, len(f3bq_bytes)]))
    if a64_f3bq != want_a64:
        print("FAIL: Talec(exit42-sia-catena17-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena17-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3bq_bytes, len(f3bq_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena17-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena17-nome) ≡ canone 12 byte")
    sia_bq = list(
        "sia a: Intero = 0.\n"
        "restituisce 26 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_bq, len(sia_bq)])) != want42c:
        print("FAIL: TalecCodice(F3bq lit diciassettesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3bq lit diciassettesimo=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"restituisce 26 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3bq {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3bq → {want.decode()}")

    # F3br (PNT-0086 Accettata)
    f3br_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena17-nome.tale.txt"
    f3br_bytes = list(f3br_path.read_bytes())
    a64_f3br = si.elenco_to_bytes(ic.call("Talec", [f3br_bytes, len(f3br_bytes)]))
    if a64_f3br != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena17-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena17-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3br_bytes, len(f3br_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena17-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena17-nome) ≡ canone 12 byte")
    sia_br = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 1.\n"
        "restituisce 26 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più b.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_br, len(sia_br)])) != want42c:
        print("FAIL: TalecCodice(F3br nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3br nome b=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 26 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3br {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3br → {want.decode()}")

    # F3bs (PNT-0087 Accettata)
    f3bs_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena17-nome.tale.txt"
    f3bs_bytes = list(f3bs_path.read_bytes())
    a64_f3bs = si.elenco_to_bytes(ic.call("Talec", [f3bs_bytes, len(f3bs_bytes)]))
    if a64_f3bs != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena17-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena17-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3bs_bytes, len(f3bs_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena17-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena17-nome) ≡ canone 12 byte")
    sia_bs = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 0.\n"
        "sia c: Intero = 1.\n"
        "restituisce 26 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più c.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_bs, len(sia_bs)])) != want42c:
        print("FAIL: TalecCodice(F3bs nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3bs nome c=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 26 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3bs {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3bs → {want.decode()}")

    # F3bt (PNT-0088 Accettata)
    f3bt_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena18.tale.txt"
    f3bt_bytes = list(f3bt_path.read_bytes())
    a64_f3bt = si.elenco_to_bytes(ic.call("Talec", [f3bt_bytes, len(f3bt_bytes)]))
    if a64_f3bt != want_a64:
        print("FAIL: Talec(exit42-lit-catena18) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena18) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3bt_bytes, len(f3bt_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena18) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena18) ≡ canone 12 byte")
    sia_bt = list(
        "restituisce 24 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 2.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_bt, len(sia_bt)])) != want42c:
        print("FAIL: TalecCodice(F3bt a più 1×16 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3bt a più 1×16 + 2=42)")
    for raw, want in (
        (
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            b"restituisce 25 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3bt {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3bt → {want.decode()}")

    # F3bu (PNT-0089 Accettata)
    f3bu_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena18-nome.tale.txt"
    f3bu_bytes = list(f3bu_path.read_bytes())
    a64_f3bu = si.elenco_to_bytes(ic.call("Talec", [f3bu_bytes, len(f3bu_bytes)]))
    if a64_f3bu != want_a64:
        print("FAIL: Talec(exit42-sia-catena18-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena18-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3bu_bytes, len(f3bu_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena18-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena18-nome) ≡ canone 12 byte")
    sia_bu = list(
        "sia a: Intero = 0.\n"
        "restituisce 25 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_bu, len(sia_bu)])) != want42c:
        print("FAIL: TalecCodice(F3bu lit diciottesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3bu lit diciottesimo=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"restituisce 25 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3bu {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3bu → {want.decode()}")

    # F3bv (PNT-0090 Accettata)
    f3bv_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena18-nome.tale.txt"
    f3bv_bytes = list(f3bv_path.read_bytes())
    a64_f3bv = si.elenco_to_bytes(ic.call("Talec", [f3bv_bytes, len(f3bv_bytes)]))
    if a64_f3bv != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena18-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena18-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3bv_bytes, len(f3bv_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena18-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena18-nome) ≡ canone 12 byte")
    sia_bv = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 1.\n"
        "restituisce 25 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più b.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_bv, len(sia_bv)])) != want42c:
        print("FAIL: TalecCodice(F3bv nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3bv nome b=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 25 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3bv {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3bv → {want.decode()}")

    # F3bw (PNT-0091 Accettata)
    f3bw_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena18-nome.tale.txt"
    f3bw_bytes = list(f3bw_path.read_bytes())
    a64_f3bw = si.elenco_to_bytes(ic.call("Talec", [f3bw_bytes, len(f3bw_bytes)]))
    if a64_f3bw != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena18-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena18-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3bw_bytes, len(f3bw_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena18-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena18-nome) ≡ canone 12 byte")
    sia_bw = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 0.\n"
        "sia c: Intero = 1.\n"
        "restituisce 25 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più c.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_bw, len(sia_bw)])) != want42c:
        print("FAIL: TalecCodice(F3bw nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3bw nome c=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 25 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3bw {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3bw → {want.decode()}")

    # F3bx (PNT-0092 Accettata)
    f3bx_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena19.tale.txt"
    f3bx_bytes = list(f3bx_path.read_bytes())
    a64_f3bx = si.elenco_to_bytes(ic.call("Talec", [f3bx_bytes, len(f3bx_bytes)]))
    if a64_f3bx != want_a64:
        print("FAIL: Talec(exit42-lit-catena19) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena19) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3bx_bytes, len(f3bx_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena19) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena19) ≡ canone 12 byte")
    sia_bx = list(
        "restituisce 23 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 2.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_bx, len(sia_bx)])) != want42c:
        print("FAIL: TalecCodice(F3bx a più 1×17 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3bx a più 1×17 + 2=42)")
    for raw, want in (
        (
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            b"restituisce 24 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3bx {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3bx → {want.decode()}")

    # F3by (PNT-0093 Accettata)
    f3by_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena19-nome.tale.txt"
    f3by_bytes = list(f3by_path.read_bytes())
    a64_f3by = si.elenco_to_bytes(ic.call("Talec", [f3by_bytes, len(f3by_bytes)]))
    if a64_f3by != want_a64:
        print("FAIL: Talec(exit42-sia-catena19-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena19-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3by_bytes, len(f3by_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena19-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena19-nome) ≡ canone 12 byte")
    sia_by = list(
        "sia a: Intero = 0.\n"
        "restituisce 24 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_by, len(sia_by)])) != want42c:
        print("FAIL: TalecCodice(F3by lit diciannovesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3by lit diciannovesimo=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"restituisce 24 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3by {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3by → {want.decode()}")

    # F3bz (PNT-0094 Accettata)
    f3bz_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena19-nome.tale.txt"
    f3bz_bytes = list(f3bz_path.read_bytes())
    a64_f3bz = si.elenco_to_bytes(ic.call("Talec", [f3bz_bytes, len(f3bz_bytes)]))
    if a64_f3bz != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena19-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena19-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3bz_bytes, len(f3bz_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena19-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena19-nome) ≡ canone 12 byte")
    sia_bz = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 1.\n"
        "restituisce 24 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più b.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_bz, len(sia_bz)])) != want42c:
        print("FAIL: TalecCodice(F3bz nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3bz nome b=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 24 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3bz {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3bz → {want.decode()}")

    # F3ca (PNT-0095 Accettata)
    f3ca_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena19-nome.tale.txt"
    f3ca_bytes = list(f3ca_path.read_bytes())
    a64_f3ca = si.elenco_to_bytes(ic.call("Talec", [f3ca_bytes, len(f3ca_bytes)]))
    if a64_f3ca != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena19-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena19-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ca_bytes, len(f3ca_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena19-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena19-nome) ≡ canone 12 byte")
    sia_ca = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 0.\n"
        "sia c: Intero = 1.\n"
        "restituisce 24 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più c.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ca, len(sia_ca)])) != want42c:
        print("FAIL: TalecCodice(F3ca nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ca nome c=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 24 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ca {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ca → {want.decode()}")

    # F3cb (PNT-0096 Accettata)
    f3cb_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena20.tale.txt"
    f3cb_bytes = list(f3cb_path.read_bytes())
    a64_f3cb = si.elenco_to_bytes(ic.call("Talec", [f3cb_bytes, len(f3cb_bytes)]))
    if a64_f3cb != want_a64:
        print("FAIL: Talec(exit42-lit-catena20) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena20) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3cb_bytes, len(f3cb_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena20) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena20) ≡ canone 12 byte")
    sia_cb = list(
        "restituisce 22 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 2.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_cb, len(sia_cb)])) != want42c:
        print("FAIL: TalecCodice(F3cb a più 1×18 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3cb a più 1×18 + 2=42)")
    for raw, want in (
        (
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            b"restituisce 23 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3cb {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3cb → {want.decode()}")


    # F3cc (PNT-0097 Accettata)
    f3cc_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena20-nome.tale.txt"
    f3cc_bytes = list(f3cc_path.read_bytes())
    a64_f3cc = si.elenco_to_bytes(ic.call("Talec", [f3cc_bytes, len(f3cc_bytes)]))
    if a64_f3cc != want_a64:
        print("FAIL: Talec(exit42-sia-catena20-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena20-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3cc_bytes, len(f3cc_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena20-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena20-nome) ≡ canone 12 byte")
    sia_cc = list(
        "sia a: Intero = 0.\n"
        "restituisce 23 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_cc, len(sia_cc)])) != want42c:
        print("FAIL: TalecCodice(F3cc lit ventesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3cc lit ventesimo=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"restituisce 23 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3cc {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3cc → {want.decode()}")


    # F3cd (PNT-0098 Accettata)
    f3cd_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena20-nome.tale.txt"
    f3cd_bytes = list(f3cd_path.read_bytes())
    a64_f3cd = si.elenco_to_bytes(ic.call("Talec", [f3cd_bytes, len(f3cd_bytes)]))
    if a64_f3cd != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena20-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena20-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3cd_bytes, len(f3cd_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena20-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena20-nome) ≡ canone 12 byte")
    sia_cd = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 1.\n"
        "restituisce 23 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più b.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_cd, len(sia_cd)])) != want42c:
        print("FAIL: TalecCodice(F3cd nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3cd nome b=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 23 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3cd {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3cd → {want.decode()}")


    # F3ce (PNT-0099 Accettata)
    f3ce_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena20-nome.tale.txt"
    f3ce_bytes = list(f3ce_path.read_bytes())
    a64_f3ce = si.elenco_to_bytes(ic.call("Talec", [f3ce_bytes, len(f3ce_bytes)]))
    if a64_f3ce != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena20-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena20-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ce_bytes, len(f3ce_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena20-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena20-nome) ≡ canone 12 byte")
    sia_ce = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 0.\n"
        "sia c: Intero = 1.\n"
        "restituisce 23 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più c.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ce, len(sia_ce)])) != want42c:
        print("FAIL: TalecCodice(F3ce nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ce nome c=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 23 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ce {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ce → {want.decode()}")


    # F3cf (PNT-0100 Accettata)
    f3cf_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena21.tale.txt"
    f3cf_bytes = list(f3cf_path.read_bytes())
    a64_f3cf = si.elenco_to_bytes(ic.call("Talec", [f3cf_bytes, len(f3cf_bytes)]))
    if a64_f3cf != want_a64:
        print("FAIL: Talec(exit42-lit-catena21) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena21) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3cf_bytes, len(f3cf_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena21) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena21) ≡ canone 12 byte")
    sia_cf = list(
        "restituisce 21 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 2.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_cf, len(sia_cf)])) != want42c:
        print("FAIL: TalecCodice(F3cf a più 1×19 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3cf a più 1×19 + 2=42)")
    for raw, want in (
        (
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            b"restituisce 22 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3cf {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3cf → {want.decode()}")


    # F3cg (PNT-0101 Accettata)
    f3cg_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena21-nome.tale.txt"
    f3cg_bytes = list(f3cg_path.read_bytes())
    a64_f3cg = si.elenco_to_bytes(ic.call("Talec", [f3cg_bytes, len(f3cg_bytes)]))
    if a64_f3cg != want_a64:
        print("FAIL: Talec(exit42-sia-catena21-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena21-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3cg_bytes, len(f3cg_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena21-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena21-nome) ≡ canone 12 byte")
    sia_cg = list(
        "sia a: Intero = 0.\n"
        "restituisce 22 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_cg, len(sia_cg)])) != want42c:
        print("FAIL: TalecCodice(F3cg lit ventunesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3cg lit ventunesimo=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"restituisce 22 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3cg {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3cg → {want.decode()}")


    # F3ch (PNT-0102 Accettata)
    f3ch_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena21-nome.tale.txt"
    f3ch_bytes = list(f3ch_path.read_bytes())
    a64_f3ch = si.elenco_to_bytes(ic.call("Talec", [f3ch_bytes, len(f3ch_bytes)]))
    if a64_f3ch != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena21-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena21-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ch_bytes, len(f3ch_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena21-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena21-nome) ≡ canone 12 byte")
    sia_ch = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 1.\n"
        "restituisce 22 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più b.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ch, len(sia_ch)])) != want42c:
        print("FAIL: TalecCodice(F3ch nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ch nome b=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 22 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ch {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ch → {want.decode()}")


    # F3ci (PNT-0103 Accettata)
    f3ci_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena21-nome.tale.txt"
    f3ci_bytes = list(f3ci_path.read_bytes())
    a64_f3ci = si.elenco_to_bytes(ic.call("Talec", [f3ci_bytes, len(f3ci_bytes)]))
    if a64_f3ci != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena21-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena21-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ci_bytes, len(f3ci_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena21-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena21-nome) ≡ canone 12 byte")
    sia_ci = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 0.\n"
        "sia c: Intero = 1.\n"
        "restituisce 22 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più c.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ci, len(sia_ci)])) != want42c:
        print("FAIL: TalecCodice(F3ci nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ci nome c=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 22 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ci {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ci → {want.decode()}")


    # F3cj (PNT-0104 Accettata)
    f3cj_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena22.tale.txt"
    f3cj_bytes = list(f3cj_path.read_bytes())
    a64_f3cj = si.elenco_to_bytes(ic.call("Talec", [f3cj_bytes, len(f3cj_bytes)]))
    if a64_f3cj != want_a64:
        print("FAIL: Talec(exit42-lit-catena22) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena22) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3cj_bytes, len(f3cj_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena22) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena22) ≡ canone 12 byte")
    sia_cj = list(
        "restituisce 20 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 2.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_cj, len(sia_cj)])) != want42c:
        print("FAIL: TalecCodice(F3cj a più 1×20 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3cj a più 1×20 + 2=42)")
    for raw, want in (
        (
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            b"restituisce 21 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3cj {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3cj → {want.decode()}")


    # F3ck (PNT-0105 Accettata)
    f3ck_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena22-nome.tale.txt"
    f3ck_bytes = list(f3ck_path.read_bytes())
    a64_f3ck = si.elenco_to_bytes(ic.call("Talec", [f3ck_bytes, len(f3ck_bytes)]))
    if a64_f3ck != want_a64:
        print("FAIL: Talec(exit42-sia-catena22-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena22-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ck_bytes, len(f3ck_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena22-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena22-nome) ≡ canone 12 byte")
    sia_ck = list(
        "sia a: Intero = 0.\n"
        "restituisce 21 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ck, len(sia_ck)])) != want42c:
        print("FAIL: TalecCodice(F3ck lit ventiduesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ck lit ventiduesimo=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"restituisce 21 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ck {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ck → {want.decode()}")


    # F3cl (PNT-0106 Accettata)
    f3cl_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena22-nome.tale.txt"
    f3cl_bytes = list(f3cl_path.read_bytes())
    a64_f3cl = si.elenco_to_bytes(ic.call("Talec", [f3cl_bytes, len(f3cl_bytes)]))
    if a64_f3cl != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena22-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena22-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3cl_bytes, len(f3cl_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena22-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena22-nome) ≡ canone 12 byte")
    sia_cl = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 1.\n"
        "restituisce 21 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più b.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_cl, len(sia_cl)])) != want42c:
        print("FAIL: TalecCodice(F3cl nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3cl nome b=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 21 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3cl {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3cl → {want.decode()}")


    # F3cm (PNT-0107 Accettata)
    f3cm_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena22-nome.tale.txt"
    f3cm_bytes = list(f3cm_path.read_bytes())
    a64_f3cm = si.elenco_to_bytes(ic.call("Talec", [f3cm_bytes, len(f3cm_bytes)]))
    if a64_f3cm != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena22-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena22-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3cm_bytes, len(f3cm_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena22-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena22-nome) ≡ canone 12 byte")
    sia_cm = list(
        "sia a: Intero = 0.\n"
        "sia b: Intero = 0.\n"
        "sia c: Intero = 1.\n"
        "restituisce 21 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più c.".encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_cm, len(sia_cm)])) != want42c:
        print("FAIL: TalecCodice(F3cm nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3cm nome c=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 21 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3cm {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3cm → {want.decode()}")


    # F3cn (PNT-0108 Accettata)
    f3cn_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena23.tale.txt"
    f3cn_bytes = list(f3cn_path.read_bytes())
    a64_f3cn = si.elenco_to_bytes(ic.call("Talec", [f3cn_bytes, len(f3cn_bytes)]))
    if a64_f3cn != want_a64:
        print("FAIL: Talec(exit42-lit-catena23) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena23) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3cn_bytes, len(f3cn_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena23) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena23) ≡ canone 12 byte")
    sia_cn = list(
        ("restituisce 19" + " più 1" * 21 + " più 2.").encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_cn, len(sia_cn)])) != want42c:
        print("FAIL: TalecCodice(F3cn a più 1×21 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3cn a più 1×21 + 2=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 21 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 20" + " più 1" * 21 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3cn {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3cn → {want.decode()}")

    # F3co (PNT-0109 Accettata)
    f3co_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena23-nome.tale.txt"
    f3co_bytes = list(f3co_path.read_bytes())
    a64_f3co = si.elenco_to_bytes(ic.call("Talec", [f3co_bytes, len(f3co_bytes)]))
    if a64_f3co != want_a64:
        print("FAIL: Talec(exit42-sia-catena23-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena23-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3co_bytes, len(f3co_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena23-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena23-nome) ≡ canone 12 byte")
    sia_co = list(
        ("sia a: Intero = 0.\nrestituisce 21 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1.").encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_co, len(sia_co)])) != want42c:
        print("FAIL: TalecCodice(F3co lit ventiduesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3co lit ventiduesimo=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"restituisce 20 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3co {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3co → {want.decode()}")

    # F3cp (PNT-0110 Accettata)
    f3cp_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena23-nome.tale.txt"
    f3cp_bytes = list(f3cp_path.read_bytes())
    a64_f3cp = si.elenco_to_bytes(ic.call("Talec", [f3cp_bytes, len(f3cp_bytes)]))
    if a64_f3cp != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena23-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena23-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3cp_bytes, len(f3cp_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena23-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena23-nome) ≡ canone 12 byte")
    sia_cp = list(
        ("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 20 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più b.").encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_cp, len(sia_cp)])) != want42c:
        print("FAIL: TalecCodice(F3cp nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3cp nome b=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 20 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3cp {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3cp → {want.decode()}")

    # F3cq (PNT-0111 Accettata)
    f3cq_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena23-nome.tale.txt"
    f3cq_bytes = list(f3cq_path.read_bytes())
    a64_f3cq = si.elenco_to_bytes(ic.call("Talec", [f3cq_bytes, len(f3cq_bytes)]))
    if a64_f3cq != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena23-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena23-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3cq_bytes, len(f3cq_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena23-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena23-nome) ≡ canone 12 byte")
    sia_cq = list(
        ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 20 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più c.").encode()
    )
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_cq, len(sia_cq)])) != want42c:
        print("FAIL: TalecCodice(F3cq nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3cq nome c=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 20 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3cq {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3cq → {want.decode()}")



    # F3cr (PNT-0112 Accettata)
    f3cr_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena24.tale.txt"
    f3cr_bytes = list(f3cr_path.read_bytes())
    a64_f3cr = si.elenco_to_bytes(ic.call("Talec", [f3cr_bytes, len(f3cr_bytes)]))
    if a64_f3cr != want_a64:
        print("FAIL: Talec(exit42-lit-catena24) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena24) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3cr_bytes, len(f3cr_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena24) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena24) ≡ canone 12 byte")
    sia_cr = list(("restituisce 18" + " più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1" + " più 2.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_cr, len(sia_cr)])) != want42c:
        print("FAIL: TalecCodice(F3cr a più 1×22 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3cr a più 1×22 + 2=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 22 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 19" + " più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1" + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3cr {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3cr → {want.decode()}")

    # F3cs (PNT-0113 Accettata)
    f3cs_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena24-nome.tale.txt"
    f3cs_bytes = list(f3cs_path.read_bytes())
    a64_f3cs = si.elenco_to_bytes(ic.call("Talec", [f3cs_bytes, len(f3cs_bytes)]))
    if a64_f3cs != want_a64:
        print("FAIL: Talec(exit42-sia-catena24-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena24-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3cs_bytes, len(f3cs_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena24-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena24-nome) ≡ canone 12 byte")
    sia_cs = list(("sia a: Intero = 0.\nrestituisce 20" + " più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1" + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_cs, len(sia_cs)])) != want42c:
        print("FAIL: TalecCodice(F3cs lit ventitreesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3cs lit ventitreesimo=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"restituisce 19 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3cs {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3cs → {want.decode()}")

    # F3ct (PNT-0114 Accettata)
    f3ct_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena24-nome.tale.txt"
    f3ct_bytes = list(f3ct_path.read_bytes())
    a64_f3ct = si.elenco_to_bytes(ic.call("Talec", [f3ct_bytes, len(f3ct_bytes)]))
    if a64_f3ct != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena24-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena24-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ct_bytes, len(f3ct_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena24-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena24-nome) ≡ canone 12 byte")
    sia_ct = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 19" + " più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1" + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ct, len(sia_ct)])) != want42c:
        print("FAIL: TalecCodice(F3ct nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ct nome b=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 19 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ct {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ct → {want.decode()}")

    # F3cu (PNT-0115 Accettata)
    f3cu_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena24-nome.tale.txt"
    f3cu_bytes = list(f3cu_path.read_bytes())
    a64_f3cu = si.elenco_to_bytes(ic.call("Talec", [f3cu_bytes, len(f3cu_bytes)]))
    if a64_f3cu != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena24-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena24-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3cu_bytes, len(f3cu_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena24-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena24-nome) ≡ canone 12 byte")
    sia_cu = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 19" + " più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1" + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_cu, len(sia_cu)])) != want42c:
        print("FAIL: TalecCodice(F3cu nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3cu nome c=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 19 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3cu {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3cu → {want.decode()}")



    # F3cv (PNT-0116 Accettata)
    f3cv_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena25.tale.txt"
    f3cv_bytes = list(f3cv_path.read_bytes())
    a64_f3cv = si.elenco_to_bytes(ic.call("Talec", [f3cv_bytes, len(f3cv_bytes)]))
    if a64_f3cv != want_a64:
        print("FAIL: Talec(exit42-lit-catena25) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena25) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3cv_bytes, len(f3cv_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena25) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena25) ≡ canone 12 byte")
    sia_cv = list(("restituisce 17" + " più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1" + " più 2.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_cv, len(sia_cv)])) != want42c:
        print("FAIL: TalecCodice(F3cv a più 1×23 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3cv a più 1×23 + 2=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 23 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 18" + " più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1" + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3cv {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3cv → {want.decode()}")

    # F3cw (PNT-0117 Accettata)
    f3cw_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena25-nome.tale.txt"
    f3cw_bytes = list(f3cw_path.read_bytes())
    a64_f3cw = si.elenco_to_bytes(ic.call("Talec", [f3cw_bytes, len(f3cw_bytes)]))
    if a64_f3cw != want_a64:
        print("FAIL: Talec(exit42-sia-catena25-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena25-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3cw_bytes, len(f3cw_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena25-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena25-nome) ≡ canone 12 byte")
    sia_cw = list(("sia a: Intero = 0.\nrestituisce 19" + " più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1" + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_cw, len(sia_cw)])) != want42c:
        print("FAIL: TalecCodice(F3cw lit ventiquattresimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3cw lit ventiquattresimo=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"restituisce 18 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3cw {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3cw → {want.decode()}")

    # F3cx (PNT-0118 Accettata)
    f3cx_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena25-nome.tale.txt"
    f3cx_bytes = list(f3cx_path.read_bytes())
    a64_f3cx = si.elenco_to_bytes(ic.call("Talec", [f3cx_bytes, len(f3cx_bytes)]))
    if a64_f3cx != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena25-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena25-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3cx_bytes, len(f3cx_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena25-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena25-nome) ≡ canone 12 byte")
    sia_cx = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 18" + " più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1" + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_cx, len(sia_cx)])) != want42c:
        print("FAIL: TalecCodice(F3cx nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3cx nome b=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 18 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3cx {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3cx → {want.decode()}")

    # F3cy (PNT-0119 Accettata)
    f3cy_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena25-nome.tale.txt"
    f3cy_bytes = list(f3cy_path.read_bytes())
    a64_f3cy = si.elenco_to_bytes(ic.call("Talec", [f3cy_bytes, len(f3cy_bytes)]))
    if a64_f3cy != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena25-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena25-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3cy_bytes, len(f3cy_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena25-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena25-nome) ≡ canone 12 byte")
    sia_cy = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 18" + " più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1" + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_cy, len(sia_cy)])) != want42c:
        print("FAIL: TalecCodice(F3cy nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3cy nome c=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 18 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3cy {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3cy → {want.decode()}")



    # F3cz (PNT-0120 Accettata)
    f3cz_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena26.tale.txt"
    f3cz_bytes = list(f3cz_path.read_bytes())
    a64_f3cz = si.elenco_to_bytes(ic.call("Talec", [f3cz_bytes, len(f3cz_bytes)]))
    if a64_f3cz != want_a64:
        print("FAIL: Talec(exit42-lit-catena26) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena26) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3cz_bytes, len(f3cz_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena26) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena26) ≡ canone 12 byte")
    sia_cz = list(("restituisce 16" + " più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1" + " più 2.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_cz, len(sia_cz)])) != want42c:
        print("FAIL: TalecCodice(F3cz a più 1×24 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3cz a più 1×24 + 2=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 24 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 17" + " più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1" + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3cz {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3cz → {want.decode()}")

    # F3da (PNT-0121 Accettata)
    f3da_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena26-nome.tale.txt"
    f3da_bytes = list(f3da_path.read_bytes())
    a64_f3da = si.elenco_to_bytes(ic.call("Talec", [f3da_bytes, len(f3da_bytes)]))
    if a64_f3da != want_a64:
        print("FAIL: Talec(exit42-sia-catena26-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena26-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3da_bytes, len(f3da_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena26-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena26-nome) ≡ canone 12 byte")
    sia_da = list(("sia a: Intero = 0.\nrestituisce 18" + " più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1" + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_da, len(sia_da)])) != want42c:
        print("FAIL: TalecCodice(F3da lit venticinquesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3da lit venticinquesimo=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"restituisce 17 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 b.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3da {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3da → {want.decode()}")

    # F3db (PNT-0122 Accettata)
    f3db_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena26-nome.tale.txt"
    f3db_bytes = list(f3db_path.read_bytes())
    a64_f3db = si.elenco_to_bytes(ic.call("Talec", [f3db_bytes, len(f3db_bytes)]))
    if a64_f3db != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena26-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena26-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3db_bytes, len(f3db_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena26-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena26-nome) ≡ canone 12 byte")
    sia_db = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 17" + " più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1" + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_db, len(sia_db)])) != want42c:
        print("FAIL: TalecCodice(F3db nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3db nome b=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 17 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 c.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3db {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3db → {want.decode()}")

    # F3dc (PNT-0123 Accettata)
    f3dc_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena26-nome.tale.txt"
    f3dc_bytes = list(f3dc_path.read_bytes())
    a64_f3dc = si.elenco_to_bytes(ic.call("Talec", [f3dc_bytes, len(f3dc_bytes)]))
    if a64_f3dc != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena26-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena26-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3dc_bytes, len(f3dc_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena26-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena26-nome) ≡ canone 12 byte")
    sia_dc = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 17" + " più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1" + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_dc, len(sia_dc)])) != want42c:
        print("FAIL: TalecCodice(F3dc nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3dc nome c=42)")
    for raw, want in (
        (
            b"sia a: Intero = 1.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 17 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 1 pi\xc3\xb9 d.\n",
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            b"sia a: Intero = 0.\n"
            b"sia b: Intero = 0.\n"
            b"sia c: Intero = 0.\n"
            b"restituisce 200 pi\xc3\xb9 200 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 0 pi\xc3\xb9 a.\n",
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3dc {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3dc → {want.decode()}")



    # F3dd (PNT-0124 Accettata)
    f3dd_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena27.tale.txt"
    f3dd_bytes = list(f3dd_path.read_bytes())
    a64_f3dd = si.elenco_to_bytes(ic.call("Talec", [f3dd_bytes, len(f3dd_bytes)]))
    if a64_f3dd != want_a64:
        print("FAIL: Talec(exit42-lit-catena27) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena27) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3dd_bytes, len(f3dd_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena27) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena27) ≡ canone 12 byte")
    sia_dd = list(("restituisce 15" + " più 1" * 25 + " più 2.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_dd, len(sia_dd)])) != want42c:
        print("FAIL: TalecCodice(F3dd a più 1×25 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3dd a più 1×25 + 2=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 25 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 16" + " più 1" * 25 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3dd {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3dd → {want.decode()}")


    # F3de (PNT-0125 Accettata)
    f3de_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena27-nome.tale.txt"
    f3de_bytes = list(f3de_path.read_bytes())
    a64_f3de = si.elenco_to_bytes(ic.call("Talec", [f3de_bytes, len(f3de_bytes)]))
    if a64_f3de != want_a64:
        print("FAIL: Talec(exit42-sia-catena27-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena27-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3de_bytes, len(f3de_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena27-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena27-nome) ≡ canone 12 byte")
    sia_de = list(("sia a: Intero = 0.\nrestituisce 17" + " più 1" * 25 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_de, len(sia_de)])) != want42c:
        print("FAIL: TalecCodice(F3de lit ventiseiesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3de lit ventiseiesimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 16" + " più 1" * 25 + " più b.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 24 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3de {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3de → {want.decode()}")


    # F3df (PNT-0126 Accettata)
    f3df_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena27-nome.tale.txt"
    f3df_bytes = list(f3df_path.read_bytes())
    a64_f3df = si.elenco_to_bytes(ic.call("Talec", [f3df_bytes, len(f3df_bytes)]))
    if a64_f3df != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena27-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena27-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3df_bytes, len(f3df_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena27-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena27-nome) ≡ canone 12 byte")
    sia_df = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 16" + " più 1" * 25 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_df, len(sia_df)])) != want42c:
        print("FAIL: TalecCodice(F3df nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3df nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 16" + " più 1" * 25 + " più c.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 24 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3df {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3df → {want.decode()}")


    # F3dg (PNT-0127 Accettata)
    f3dg_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena27-nome.tale.txt"
    f3dg_bytes = list(f3dg_path.read_bytes())
    a64_f3dg = si.elenco_to_bytes(ic.call("Talec", [f3dg_bytes, len(f3dg_bytes)]))
    if a64_f3dg != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena27-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena27-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3dg_bytes, len(f3dg_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena27-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena27-nome) ≡ canone 12 byte")
    sia_dg = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 16" + " più 1" * 25 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_dg, len(sia_dg)])) != want42c:
        print("FAIL: TalecCodice(F3dg nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3dg nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 16" + " più 1" * 25 + " più d.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 24 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3dg {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3dg → {want.decode()}")


    # F3dh (PNT-0128 Accettata)
    f3dh_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena28.tale.txt"
    f3dh_bytes = list(f3dh_path.read_bytes())
    a64_f3dh = si.elenco_to_bytes(ic.call("Talec", [f3dh_bytes, len(f3dh_bytes)]))
    if a64_f3dh != want_a64:
        print("FAIL: Talec(exit42-lit-catena28) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena28) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3dh_bytes, len(f3dh_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena28) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena28) ≡ canone 12 byte")
    sia_dh = list(("restituisce 14" + " più 1" * 26 + " più 2.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_dh, len(sia_dh)])) != want42c:
        print("FAIL: TalecCodice(F3dh a più 1×26 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3dh a più 1×26 + 2=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 26 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 15" + " più 1" * 26 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3dh {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3dh → {want.decode()}")


    # F3di (PNT-0129 Accettata)
    f3di_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena28-nome.tale.txt"
    f3di_bytes = list(f3di_path.read_bytes())
    a64_f3di = si.elenco_to_bytes(ic.call("Talec", [f3di_bytes, len(f3di_bytes)]))
    if a64_f3di != want_a64:
        print("FAIL: Talec(exit42-sia-catena28-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena28-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3di_bytes, len(f3di_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena28-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena28-nome) ≡ canone 12 byte")
    sia_di = list(("sia a: Intero = 0.\nrestituisce 16" + " più 1" * 26 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_di, len(sia_di)])) != want42c:
        print("FAIL: TalecCodice(F3di lit ventisettesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3di lit ventisettesimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 15" + " più 1" * 26 + " più b.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 25 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3di {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3di → {want.decode()}")


    # F3dj (PNT-0130 Accettata)
    f3dj_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena28-nome.tale.txt"
    f3dj_bytes = list(f3dj_path.read_bytes())
    a64_f3dj = si.elenco_to_bytes(ic.call("Talec", [f3dj_bytes, len(f3dj_bytes)]))
    if a64_f3dj != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena28-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena28-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3dj_bytes, len(f3dj_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena28-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena28-nome) ≡ canone 12 byte")
    sia_dj = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 15" + " più 1" * 26 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_dj, len(sia_dj)])) != want42c:
        print("FAIL: TalecCodice(F3dj nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3dj nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 15" + " più 1" * 26 + " più c.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 25 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3dj {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3dj → {want.decode()}")


    # F3dk (PNT-0131 Accettata)
    f3dk_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena28-nome.tale.txt"
    f3dk_bytes = list(f3dk_path.read_bytes())
    a64_f3dk = si.elenco_to_bytes(ic.call("Talec", [f3dk_bytes, len(f3dk_bytes)]))
    if a64_f3dk != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena28-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena28-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3dk_bytes, len(f3dk_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena28-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena28-nome) ≡ canone 12 byte")
    sia_dk = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 15" + " più 1" * 26 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_dk, len(sia_dk)])) != want42c:
        print("FAIL: TalecCodice(F3dk nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3dk nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 15" + " più 1" * 26 + " più d.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 25 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3dk {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3dk → {want.decode()}")


    # F3dl (PNT-0132 Accettata)
    f3dl_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena29.tale.txt"
    f3dl_bytes = list(f3dl_path.read_bytes())
    a64_f3dl = si.elenco_to_bytes(ic.call("Talec", [f3dl_bytes, len(f3dl_bytes)]))
    if a64_f3dl != want_a64:
        print("FAIL: Talec(exit42-lit-catena29) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena29) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3dl_bytes, len(f3dl_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena29) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena29) ≡ canone 12 byte")
    sia_dl = list(("restituisce 13" + " più 1" * 27 + " più 2.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_dl, len(sia_dl)])) != want42c:
        print("FAIL: TalecCodice(F3dl a più 1×27 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3dl a più 1×27 + 2=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 27 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 14" + " più 1" * 27 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3dl {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3dl → {want.decode()}")


    # F3dm (PNT-0133 Accettata)
    f3dm_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena29-nome.tale.txt"
    f3dm_bytes = list(f3dm_path.read_bytes())
    a64_f3dm = si.elenco_to_bytes(ic.call("Talec", [f3dm_bytes, len(f3dm_bytes)]))
    if a64_f3dm != want_a64:
        print("FAIL: Talec(exit42-sia-catena29-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena29-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3dm_bytes, len(f3dm_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena29-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena29-nome) ≡ canone 12 byte")
    sia_dm = list(("sia a: Intero = 0.\nrestituisce 15" + " più 1" * 27 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_dm, len(sia_dm)])) != want42c:
        print("FAIL: TalecCodice(F3dm lit ventottesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3dm lit ventottesimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 14" + " più 1" * 27 + " più b.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 26 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3dm {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3dm → {want.decode()}")


    # F3dn (PNT-0134 Accettata)
    f3dn_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena29-nome.tale.txt"
    f3dn_bytes = list(f3dn_path.read_bytes())
    a64_f3dn = si.elenco_to_bytes(ic.call("Talec", [f3dn_bytes, len(f3dn_bytes)]))
    if a64_f3dn != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena29-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena29-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3dn_bytes, len(f3dn_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena29-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena29-nome) ≡ canone 12 byte")
    sia_dn = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 14" + " più 1" * 27 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_dn, len(sia_dn)])) != want42c:
        print("FAIL: TalecCodice(F3dn nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3dn nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 14" + " più 1" * 27 + " più c.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 26 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3dn {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3dn → {want.decode()}")


    # F3do (PNT-0135 Accettata)
    f3do_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena29-nome.tale.txt"
    f3do_bytes = list(f3do_path.read_bytes())
    a64_f3do = si.elenco_to_bytes(ic.call("Talec", [f3do_bytes, len(f3do_bytes)]))
    if a64_f3do != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena29-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena29-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3do_bytes, len(f3do_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena29-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena29-nome) ≡ canone 12 byte")
    sia_do = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 14" + " più 1" * 27 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_do, len(sia_do)])) != want42c:
        print("FAIL: TalecCodice(F3do nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3do nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 14" + " più 1" * 27 + " più d.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 26 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3do {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3do → {want.decode()}")


    # F3dp (PNT-0136 Accettata)
    f3dp_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena30.tale.txt"
    f3dp_bytes = list(f3dp_path.read_bytes())
    a64_f3dp = si.elenco_to_bytes(ic.call("Talec", [f3dp_bytes, len(f3dp_bytes)]))
    if a64_f3dp != want_a64:
        print("FAIL: Talec(exit42-lit-catena30) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena30) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3dp_bytes, len(f3dp_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena30) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena30) ≡ canone 12 byte")
    sia_dp = list(("restituisce 12" + " più 1" * 28 + " più 2.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_dp, len(sia_dp)])) != want42c:
        print("FAIL: TalecCodice(F3dp a più 1×28 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3dp a più 1×28 + 2=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 28 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 13" + " più 1" * 28 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3dp {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3dp → {want.decode()}")


    # F3dq (PNT-0137 Accettata)
    f3dq_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena30-nome.tale.txt"
    f3dq_bytes = list(f3dq_path.read_bytes())
    a64_f3dq = si.elenco_to_bytes(ic.call("Talec", [f3dq_bytes, len(f3dq_bytes)]))
    if a64_f3dq != want_a64:
        print("FAIL: Talec(exit42-sia-catena30-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena30-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3dq_bytes, len(f3dq_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena30-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena30-nome) ≡ canone 12 byte")
    sia_dq = list(("sia a: Intero = 0.\nrestituisce 14" + " più 1" * 28 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_dq, len(sia_dq)])) != want42c:
        print("FAIL: TalecCodice(F3dq lit ventinovesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3dq lit ventinovesimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 13" + " più 1" * 28 + " più b.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 27 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3dq {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3dq → {want.decode()}")


    # F3dr (PNT-0138 Accettata)
    f3dr_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena30-nome.tale.txt"
    f3dr_bytes = list(f3dr_path.read_bytes())
    a64_f3dr = si.elenco_to_bytes(ic.call("Talec", [f3dr_bytes, len(f3dr_bytes)]))
    if a64_f3dr != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena30-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena30-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3dr_bytes, len(f3dr_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena30-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena30-nome) ≡ canone 12 byte")
    sia_dr = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 13" + " più 1" * 28 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_dr, len(sia_dr)])) != want42c:
        print("FAIL: TalecCodice(F3dr nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3dr nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 13" + " più 1" * 28 + " più c.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 27 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3dr {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3dr → {want.decode()}")


    # F3ds (PNT-0139 Accettata)
    f3ds_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena30-nome.tale.txt"
    f3ds_bytes = list(f3ds_path.read_bytes())
    a64_f3ds = si.elenco_to_bytes(ic.call("Talec", [f3ds_bytes, len(f3ds_bytes)]))
    if a64_f3ds != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena30-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena30-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ds_bytes, len(f3ds_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena30-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena30-nome) ≡ canone 12 byte")
    sia_ds = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 13" + " più 1" * 28 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ds, len(sia_ds)])) != want42c:
        print("FAIL: TalecCodice(F3ds nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ds nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 13" + " più 1" * 28 + " più d.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 27 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ds {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ds → {want.decode()}")


    # F3dt (PNT-0140 Accettata)
    f3dt_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena31.tale.txt"
    f3dt_bytes = list(f3dt_path.read_bytes())
    a64_f3dt = si.elenco_to_bytes(ic.call("Talec", [f3dt_bytes, len(f3dt_bytes)]))
    if a64_f3dt != want_a64:
        print("FAIL: Talec(exit42-lit-catena31) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena31) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3dt_bytes, len(f3dt_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena31) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena31) ≡ canone 12 byte")
    sia_dt = list(("restituisce 11" + " più 1" * 29 + " più 2.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_dt, len(sia_dt)])) != want42c:
        print("FAIL: TalecCodice(F3dt a più 1×29 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3dt a più 1×29 + 2=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 29 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 12" + " più 1" * 29 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3dt {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3dt → {want.decode()}")


    # F3du (PNT-0141 Accettata)
    f3du_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena31-nome.tale.txt"
    f3du_bytes = list(f3du_path.read_bytes())
    a64_f3du = si.elenco_to_bytes(ic.call("Talec", [f3du_bytes, len(f3du_bytes)]))
    if a64_f3du != want_a64:
        print("FAIL: Talec(exit42-sia-catena31-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena31-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3du_bytes, len(f3du_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena31-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena31-nome) ≡ canone 12 byte")
    sia_du = list(("sia a: Intero = 0.\nrestituisce 13" + " più 1" * 29 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_du, len(sia_du)])) != want42c:
        print("FAIL: TalecCodice(F3du lit trentesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3du lit trentesimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 12" + " più 1" * 29 + " più b.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 28 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3du {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3du → {want.decode()}")


    # F3dv (PNT-0142 Accettata)
    f3dv_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena31-nome.tale.txt"
    f3dv_bytes = list(f3dv_path.read_bytes())
    a64_f3dv = si.elenco_to_bytes(ic.call("Talec", [f3dv_bytes, len(f3dv_bytes)]))
    if a64_f3dv != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena31-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena31-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3dv_bytes, len(f3dv_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena31-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena31-nome) ≡ canone 12 byte")
    sia_dv = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 12" + " più 1" * 29 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_dv, len(sia_dv)])) != want42c:
        print("FAIL: TalecCodice(F3dv nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3dv nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 12" + " più 1" * 29 + " più c.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 28 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3dv {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3dv → {want.decode()}")


    # F3dw (PNT-0143 Accettata)
    f3dw_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena31-nome.tale.txt"
    f3dw_bytes = list(f3dw_path.read_bytes())
    a64_f3dw = si.elenco_to_bytes(ic.call("Talec", [f3dw_bytes, len(f3dw_bytes)]))
    if a64_f3dw != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena31-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena31-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3dw_bytes, len(f3dw_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena31-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena31-nome) ≡ canone 12 byte")
    sia_dw = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 12" + " più 1" * 29 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_dw, len(sia_dw)])) != want42c:
        print("FAIL: TalecCodice(F3dw nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3dw nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 12" + " più 1" * 29 + " più d.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 28 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3dw {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3dw → {want.decode()}")


    # F3dx (PNT-0144 Accettata)
    f3dx_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena32.tale.txt"
    f3dx_bytes = list(f3dx_path.read_bytes())
    a64_f3dx = si.elenco_to_bytes(ic.call("Talec", [f3dx_bytes, len(f3dx_bytes)]))
    if a64_f3dx != want_a64:
        print("FAIL: Talec(exit42-lit-catena32) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena32) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3dx_bytes, len(f3dx_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena32) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena32) ≡ canone 12 byte")
    sia_dx = list(("restituisce 10" + " più 1" * 30 + " più 2.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_dx, len(sia_dx)])) != want42c:
        print("FAIL: TalecCodice(F3dx a più 1×30 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3dx a più 1×30 + 2=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 30 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 11" + " più 1" * 30 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3dx {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3dx → {want.decode()}")


    # F3dy (PNT-0145 Accettata)
    f3dy_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena32-nome.tale.txt"
    f3dy_bytes = list(f3dy_path.read_bytes())
    a64_f3dy = si.elenco_to_bytes(ic.call("Talec", [f3dy_bytes, len(f3dy_bytes)]))
    if a64_f3dy != want_a64:
        print("FAIL: Talec(exit42-sia-catena32-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena32-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3dy_bytes, len(f3dy_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena32-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena32-nome) ≡ canone 12 byte")
    sia_dy = list(("sia a: Intero = 0.\nrestituisce 12" + " più 1" * 30 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_dy, len(sia_dy)])) != want42c:
        print("FAIL: TalecCodice(F3dy lit trentunesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3dy lit trentunesimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 11" + " più 1" * 30 + " più b.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 29 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3dy {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3dy → {want.decode()}")


    # F3dz (PNT-0146 Accettata)
    f3dz_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena32-nome.tale.txt"
    f3dz_bytes = list(f3dz_path.read_bytes())
    a64_f3dz = si.elenco_to_bytes(ic.call("Talec", [f3dz_bytes, len(f3dz_bytes)]))
    if a64_f3dz != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena32-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena32-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3dz_bytes, len(f3dz_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena32-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena32-nome) ≡ canone 12 byte")
    sia_dz = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 11" + " più 1" * 30 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_dz, len(sia_dz)])) != want42c:
        print("FAIL: TalecCodice(F3dz nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3dz nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 11" + " più 1" * 30 + " più c.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 29 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3dz {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3dz → {want.decode()}")


    # F3ea (PNT-0147 Accettata)
    f3ea_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena32-nome.tale.txt"
    f3ea_bytes = list(f3ea_path.read_bytes())
    a64_f3ea = si.elenco_to_bytes(ic.call("Talec", [f3ea_bytes, len(f3ea_bytes)]))
    if a64_f3ea != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena32-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena32-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ea_bytes, len(f3ea_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena32-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena32-nome) ≡ canone 12 byte")
    sia_ea = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 11" + " più 1" * 30 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ea, len(sia_ea)])) != want42c:
        print("FAIL: TalecCodice(F3ea nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ea nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 11" + " più 1" * 30 + " più d.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 29 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ea {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ea → {want.decode()}")


    # F3eb (PNT-0148 Accettata)
    f3eb_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena33.tale.txt"
    f3eb_bytes = list(f3eb_path.read_bytes())
    a64_f3eb = si.elenco_to_bytes(ic.call("Talec", [f3eb_bytes, len(f3eb_bytes)]))
    if a64_f3eb != want_a64:
        print("FAIL: Talec(exit42-lit-catena33) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena33) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3eb_bytes, len(f3eb_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena33) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena33) ≡ canone 12 byte")
    sia_eb = list(("restituisce 9" + " più 1" * 31 + " più 2.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_eb, len(sia_eb)])) != want42c:
        print("FAIL: TalecCodice(F3eb a più 1×31 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3eb a più 1×31 + 2=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 31 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 10" + " più 1" * 31 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3eb {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3eb → {want.decode()}")


    # F3ec (PNT-0149 Accettata)
    f3ec_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena33-nome.tale.txt"
    f3ec_bytes = list(f3ec_path.read_bytes())
    a64_f3ec = si.elenco_to_bytes(ic.call("Talec", [f3ec_bytes, len(f3ec_bytes)]))
    if a64_f3ec != want_a64:
        print("FAIL: Talec(exit42-sia-catena33-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena33-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ec_bytes, len(f3ec_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena33-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena33-nome) ≡ canone 12 byte")
    sia_ec = list(("sia a: Intero = 0.\nrestituisce 11" + " più 1" * 31 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ec, len(sia_ec)])) != want42c:
        print("FAIL: TalecCodice(F3ec lit trentaduesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ec lit trentaduesimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 10" + " più 1" * 31 + " più b.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 30 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ec {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ec → {want.decode()}")


    # F3ed (PNT-0150 Accettata)
    f3ed_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena33-nome.tale.txt"
    f3ed_bytes = list(f3ed_path.read_bytes())
    a64_f3ed = si.elenco_to_bytes(ic.call("Talec", [f3ed_bytes, len(f3ed_bytes)]))
    if a64_f3ed != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena33-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena33-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ed_bytes, len(f3ed_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena33-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena33-nome) ≡ canone 12 byte")
    sia_ed = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 10" + " più 1" * 31 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ed, len(sia_ed)])) != want42c:
        print("FAIL: TalecCodice(F3ed nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ed nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 10" + " più 1" * 31 + " più c.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 30 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ed {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ed → {want.decode()}")


    # F3ee (PNT-0151 Accettata)
    f3ee_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena33-nome.tale.txt"
    f3ee_bytes = list(f3ee_path.read_bytes())
    a64_f3ee = si.elenco_to_bytes(ic.call("Talec", [f3ee_bytes, len(f3ee_bytes)]))
    if a64_f3ee != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena33-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena33-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ee_bytes, len(f3ee_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena33-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena33-nome) ≡ canone 12 byte")
    sia_ee = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 10" + " più 1" * 31 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ee, len(sia_ee)])) != want42c:
        print("FAIL: TalecCodice(F3ee nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ee nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 10" + " più 1" * 31 + " più d.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 30 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ee {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ee → {want.decode()}")


    # F3ef (PNT-0152 Accettata)
    f3ef_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena34.tale.txt"
    f3ef_bytes = list(f3ef_path.read_bytes())
    a64_f3ef = si.elenco_to_bytes(ic.call("Talec", [f3ef_bytes, len(f3ef_bytes)]))
    if a64_f3ef != want_a64:
        print("FAIL: Talec(exit42-lit-catena34) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena34) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ef_bytes, len(f3ef_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena34) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena34) ≡ canone 12 byte")
    sia_ef = list(("restituisce 8" + " più 1" * 32 + " più 2.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ef, len(sia_ef)])) != want42c:
        print("FAIL: TalecCodice(F3ef a più 1×32 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ef a più 1×32 + 2=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 32 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 9" + " più 1" * 32 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ef {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ef → {want.decode()}")


    # F3eg (PNT-0153 Accettata)
    f3eg_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena34-nome.tale.txt"
    f3eg_bytes = list(f3eg_path.read_bytes())
    a64_f3eg = si.elenco_to_bytes(ic.call("Talec", [f3eg_bytes, len(f3eg_bytes)]))
    if a64_f3eg != want_a64:
        print("FAIL: Talec(exit42-sia-catena34-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena34-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3eg_bytes, len(f3eg_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena34-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena34-nome) ≡ canone 12 byte")
    sia_eg = list(("sia a: Intero = 0.\nrestituisce 10" + " più 1" * 32 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_eg, len(sia_eg)])) != want42c:
        print("FAIL: TalecCodice(F3eg lit trentatreesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3eg lit trentatreesimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 9" + " più 1" * 32 + " più b.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 31 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3eg {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3eg → {want.decode()}")


    # F3eh (PNT-0154 Accettata)
    f3eh_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena34-nome.tale.txt"
    f3eh_bytes = list(f3eh_path.read_bytes())
    a64_f3eh = si.elenco_to_bytes(ic.call("Talec", [f3eh_bytes, len(f3eh_bytes)]))
    if a64_f3eh != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena34-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena34-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3eh_bytes, len(f3eh_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena34-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena34-nome) ≡ canone 12 byte")
    sia_eh = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 9" + " più 1" * 32 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_eh, len(sia_eh)])) != want42c:
        print("FAIL: TalecCodice(F3eh nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3eh nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 9" + " più 1" * 32 + " più c.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 31 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3eh {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3eh → {want.decode()}")


    # F3ei (PNT-0155 Accettata)
    f3ei_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena34-nome.tale.txt"
    f3ei_bytes = list(f3ei_path.read_bytes())
    a64_f3ei = si.elenco_to_bytes(ic.call("Talec", [f3ei_bytes, len(f3ei_bytes)]))
    if a64_f3ei != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena34-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena34-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ei_bytes, len(f3ei_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena34-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena34-nome) ≡ canone 12 byte")
    sia_ei = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 9" + " più 1" * 32 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ei, len(sia_ei)])) != want42c:
        print("FAIL: TalecCodice(F3ei nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ei nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 9" + " più 1" * 32 + " più d.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 31 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ei {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ei → {want.decode()}")


    # F3ej (PNT-0156 Accettata)
    f3ej_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena35.tale.txt"
    f3ej_bytes = list(f3ej_path.read_bytes())
    a64_f3ej = si.elenco_to_bytes(ic.call("Talec", [f3ej_bytes, len(f3ej_bytes)]))
    if a64_f3ej != want_a64:
        print("FAIL: Talec(exit42-lit-catena35) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena35) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ej_bytes, len(f3ej_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena35) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena35) ≡ canone 12 byte")
    sia_ej = list(("restituisce 7" + " più 1" * 33 + " più 2.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ej, len(sia_ej)])) != want42c:
        print("FAIL: TalecCodice(F3ej a più 1×33 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ej a più 1×33 + 2=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 33 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 8" + " più 1" * 33 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ej {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ej → {want.decode()}")


    # F3ek (PNT-0157 Accettata)
    f3ek_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena35-nome.tale.txt"
    f3ek_bytes = list(f3ek_path.read_bytes())
    a64_f3ek = si.elenco_to_bytes(ic.call("Talec", [f3ek_bytes, len(f3ek_bytes)]))
    if a64_f3ek != want_a64:
        print("FAIL: Talec(exit42-sia-catena35-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena35-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ek_bytes, len(f3ek_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena35-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena35-nome) ≡ canone 12 byte")
    sia_ek = list(("sia a: Intero = 0.\nrestituisce 10" + " più 1" * 32 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ek, len(sia_ek)])) != want42c:
        print("FAIL: TalecCodice(F3ek lit trentaquattresimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ek lit trentaquattresimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 8" + " più 1" * 33 + " più b.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 32 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ek {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ek → {want.decode()}")


    # F3el (PNT-0158 Accettata)
    f3el_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena35-nome.tale.txt"
    f3el_bytes = list(f3el_path.read_bytes())
    a64_f3el = si.elenco_to_bytes(ic.call("Talec", [f3el_bytes, len(f3el_bytes)]))
    if a64_f3el != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena35-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena35-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3el_bytes, len(f3el_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena35-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena35-nome) ≡ canone 12 byte")
    sia_el = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 8" + " più 1" * 33 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_el, len(sia_el)])) != want42c:
        print("FAIL: TalecCodice(F3el nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3el nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 8" + " più 1" * 33 + " più c.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 32 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3el {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3el → {want.decode()}")


    # F3em (PNT-0159 Accettata)
    f3em_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena35-nome.tale.txt"
    f3em_bytes = list(f3em_path.read_bytes())
    a64_f3em = si.elenco_to_bytes(ic.call("Talec", [f3em_bytes, len(f3em_bytes)]))
    if a64_f3em != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena35-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena35-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3em_bytes, len(f3em_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena35-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena35-nome) ≡ canone 12 byte")
    sia_em = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 8" + " più 1" * 33 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_em, len(sia_em)])) != want42c:
        print("FAIL: TalecCodice(F3em nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3em nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 8" + " più 1" * 33 + " più d.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 32 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3em {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3em → {want.decode()}")


    # F3en (PNT-0160 Accettata)
    f3en_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena36.tale.txt"
    f3en_bytes = list(f3en_path.read_bytes())
    a64_f3en = si.elenco_to_bytes(ic.call("Talec", [f3en_bytes, len(f3en_bytes)]))
    if a64_f3en != want_a64:
        print("FAIL: Talec(exit42-lit-catena36) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena36) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3en_bytes, len(f3en_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena36) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena36) ≡ canone 12 byte")
    sia_en = list(("restituisce 6" + " più 1" * 34 + " più 2.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_en, len(sia_en)])) != want42c:
        print("FAIL: TalecCodice(F3en a più 1×34 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3en a più 1×34 + 2=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 34 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 7" + " più 1" * 34 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3en {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3en → {want.decode()}")


    # F3eo (PNT-0161 Accettata)
    f3eo_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena36-nome.tale.txt"
    f3eo_bytes = list(f3eo_path.read_bytes())
    a64_f3eo = si.elenco_to_bytes(ic.call("Talec", [f3eo_bytes, len(f3eo_bytes)]))
    if a64_f3eo != want_a64:
        print("FAIL: Talec(exit42-sia-catena36-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena36-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3eo_bytes, len(f3eo_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena36-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena36-nome) ≡ canone 12 byte")
    sia_eo = list(("sia a: Intero = 0.\nrestituisce 10" + " più 1" * 32 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_eo, len(sia_eo)])) != want42c:
        print("FAIL: TalecCodice(F3eo lit trentaquattresimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3eo lit trentaquattresimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 7" + " più 1" * 34 + " più b.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 33 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3eo {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3eo → {want.decode()}")


    # F3ep (PNT-0162 Accettata)
    f3ep_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena36-nome.tale.txt"
    f3ep_bytes = list(f3ep_path.read_bytes())
    a64_f3ep = si.elenco_to_bytes(ic.call("Talec", [f3ep_bytes, len(f3ep_bytes)]))
    if a64_f3ep != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena36-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena36-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ep_bytes, len(f3ep_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena36-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena36-nome) ≡ canone 12 byte")
    sia_ep = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 7" + " più 1" * 34 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ep, len(sia_ep)])) != want42c:
        print("FAIL: TalecCodice(F3ep nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ep nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 7" + " più 1" * 34 + " più c.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 33 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ep {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ep → {want.decode()}")


    # F3eq (PNT-0163 Accettata)
    f3eq_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena36-nome.tale.txt"
    f3eq_bytes = list(f3eq_path.read_bytes())
    a64_f3eq = si.elenco_to_bytes(ic.call("Talec", [f3eq_bytes, len(f3eq_bytes)]))
    if a64_f3eq != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena36-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena36-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3eq_bytes, len(f3eq_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena36-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena36-nome) ≡ canone 12 byte")
    sia_eq = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 7" + " più 1" * 34 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_eq, len(sia_eq)])) != want42c:
        print("FAIL: TalecCodice(F3eq nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3eq nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 7" + " più 1" * 34 + " più d.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 33 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3eq {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3eq → {want.decode()}")


    # F3er (PNT-0164 Accettata)
    f3er_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena37.tale.txt"
    f3er_bytes = list(f3er_path.read_bytes())
    a64_f3er = si.elenco_to_bytes(ic.call("Talec", [f3er_bytes, len(f3er_bytes)]))
    if a64_f3er != want_a64:
        print("FAIL: Talec(exit42-lit-catena37) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena37) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3er_bytes, len(f3er_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena37) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena37) ≡ canone 12 byte")
    sia_er = list(("restituisce 5" + " più 1" * 35 + " più 2.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_er, len(sia_er)])) != want42c:
        print("FAIL: TalecCodice(F3er a più 1×35 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3er a più 1×35 + 2=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 35 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 6" + " più 1" * 35 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3er {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3er → {want.decode()}")


    # F3es (PNT-0165 Accettata)
    f3es_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena37-nome.tale.txt"
    f3es_bytes = list(f3es_path.read_bytes())
    a64_f3es = si.elenco_to_bytes(ic.call("Talec", [f3es_bytes, len(f3es_bytes)]))
    if a64_f3es != want_a64:
        print("FAIL: Talec(exit42-sia-catena37-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena37-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3es_bytes, len(f3es_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena37-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena37-nome) ≡ canone 12 byte")
    sia_es = list(("sia a: Intero = 0.\nrestituisce 10" + " più 1" * 32 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_es, len(sia_es)])) != want42c:
        print("FAIL: TalecCodice(F3es lit trentaquattresimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3es lit trentaquattresimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 6" + " più 1" * 35 + " più b.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 34 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3es {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3es → {want.decode()}")


    # F3et (PNT-0166 Accettata)
    f3et_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena37-nome.tale.txt"
    f3et_bytes = list(f3et_path.read_bytes())
    a64_f3et = si.elenco_to_bytes(ic.call("Talec", [f3et_bytes, len(f3et_bytes)]))
    if a64_f3et != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena37-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena37-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3et_bytes, len(f3et_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena37-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena37-nome) ≡ canone 12 byte")
    sia_et = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 6" + " più 1" * 35 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_et, len(sia_et)])) != want42c:
        print("FAIL: TalecCodice(F3et nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3et nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 6" + " più 1" * 35 + " più c.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 34 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3et {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3et → {want.decode()}")


    # F3eu (PNT-0167 Accettata)
    f3eu_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena37-nome.tale.txt"
    f3eu_bytes = list(f3eu_path.read_bytes())
    a64_f3eu = si.elenco_to_bytes(ic.call("Talec", [f3eu_bytes, len(f3eu_bytes)]))
    if a64_f3eu != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena37-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena37-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3eu_bytes, len(f3eu_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena37-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena37-nome) ≡ canone 12 byte")
    sia_eu = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 6" + " più 1" * 35 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_eu, len(sia_eu)])) != want42c:
        print("FAIL: TalecCodice(F3eu nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3eu nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 6" + " più 1" * 35 + " più d.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 34 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3eu {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3eu → {want.decode()}")


    # F3ev (PNT-0168 Accettata)
    f3ev_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena38.tale.txt"
    f3ev_bytes = list(f3ev_path.read_bytes())
    a64_f3ev = si.elenco_to_bytes(ic.call("Talec", [f3ev_bytes, len(f3ev_bytes)]))
    if a64_f3ev != want_a64:
        print("FAIL: Talec(exit42-lit-catena38) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena38) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ev_bytes, len(f3ev_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena38) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena38) ≡ canone 12 byte")
    sia_ev = list(("restituisce 4" + " più 1" * 36 + " più 2.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ev, len(sia_ev)])) != want42c:
        print("FAIL: TalecCodice(F3ev a più 1×36 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ev a più 1×36 + 2=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 36 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 5" + " più 1" * 36 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ev {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ev → {want.decode()}")


    # F3ew (PNT-0169 Accettata)
    f3ew_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena38-nome.tale.txt"
    f3ew_bytes = list(f3ew_path.read_bytes())
    a64_f3ew = si.elenco_to_bytes(ic.call("Talec", [f3ew_bytes, len(f3ew_bytes)]))
    if a64_f3ew != want_a64:
        print("FAIL: Talec(exit42-sia-catena38-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena38-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ew_bytes, len(f3ew_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena38-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena38-nome) ≡ canone 12 byte")
    sia_ew = list(("sia a: Intero = 0.\nrestituisce 10" + " più 1" * 32 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ew, len(sia_ew)])) != want42c:
        print("FAIL: TalecCodice(F3ew lit trentaquattresimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ew lit trentaquattresimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 5" + " più 1" * 36 + " più b.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 35 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ew {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ew → {want.decode()}")


    # F3ex (PNT-0170 Accettata)
    f3ex_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena38-nome.tale.txt"
    f3ex_bytes = list(f3ex_path.read_bytes())
    a64_f3ex = si.elenco_to_bytes(ic.call("Talec", [f3ex_bytes, len(f3ex_bytes)]))
    if a64_f3ex != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena38-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena38-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ex_bytes, len(f3ex_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena38-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena38-nome) ≡ canone 12 byte")
    sia_ex = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 5" + " più 1" * 36 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ex, len(sia_ex)])) != want42c:
        print("FAIL: TalecCodice(F3ex nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ex nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 5" + " più 1" * 36 + " più c.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 35 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ex {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ex → {want.decode()}")


    # F3ey (PNT-0171 Accettata)
    f3ey_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena38-nome.tale.txt"
    f3ey_bytes = list(f3ey_path.read_bytes())
    a64_f3ey = si.elenco_to_bytes(ic.call("Talec", [f3ey_bytes, len(f3ey_bytes)]))
    if a64_f3ey != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena38-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena38-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ey_bytes, len(f3ey_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena38-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena38-nome) ≡ canone 12 byte")
    sia_ey = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 5" + " più 1" * 36 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ey, len(sia_ey)])) != want42c:
        print("FAIL: TalecCodice(F3ey nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ey nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 5" + " più 1" * 36 + " più d.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 35 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ey {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ey → {want.decode()}")


    # F3ez (PNT-0172 Accettata)
    f3ez_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena39.tale.txt"
    f3ez_bytes = list(f3ez_path.read_bytes())
    a64_f3ez = si.elenco_to_bytes(ic.call("Talec", [f3ez_bytes, len(f3ez_bytes)]))
    if a64_f3ez != want_a64:
        print("FAIL: Talec(exit42-lit-catena39) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena39) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ez_bytes, len(f3ez_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena39) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena39) ≡ canone 12 byte")
    sia_ez = list(("restituisce 3" + " più 1" * 37 + " più 2.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ez, len(sia_ez)])) != want42c:
        print("FAIL: TalecCodice(F3ez a più 1×37 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ez a più 1×37 + 2=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 37 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 4" + " più 1" * 37 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ez {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ez → {want.decode()}")

    # F3fa (PNT-0173 Accettata)
    f3fa_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena39-nome.tale.txt"
    f3fa_bytes = list(f3fa_path.read_bytes())
    a64_f3fa = si.elenco_to_bytes(ic.call("Talec", [f3fa_bytes, len(f3fa_bytes)]))
    if a64_f3fa != want_a64:
        print("FAIL: Talec(exit42-sia-catena39-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena39-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3fa_bytes, len(f3fa_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena39-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena39-nome) ≡ canone 12 byte")
    sia_fa = list(("sia a: Intero = 0.\nrestituisce 10" + " più 1" * 32 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_fa, len(sia_fa)])) != want42c:
        print("FAIL: TalecCodice(F3fa lit trentaquattresimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3fa lit trentaquattresimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 4" + " più 1" * 37 + " più b.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 36 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3fa {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3fa → {want.decode()}")

    # F3fb (PNT-0174 Accettata)
    f3fb_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena39-nome.tale.txt"
    f3fb_bytes = list(f3fb_path.read_bytes())
    a64_f3fb = si.elenco_to_bytes(ic.call("Talec", [f3fb_bytes, len(f3fb_bytes)]))
    if a64_f3fb != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena39-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena39-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3fb_bytes, len(f3fb_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena39-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena39-nome) ≡ canone 12 byte")
    sia_fb = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 4" + " più 1" * 37 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_fb, len(sia_fb)])) != want42c:
        print("FAIL: TalecCodice(F3fb nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3fb nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 4" + " più 1" * 37 + " più c.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 36 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3fb {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3fb → {want.decode()}")

    # F3fc (PNT-0175 Accettata)
    f3fc_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena39-nome.tale.txt"
    f3fc_bytes = list(f3fc_path.read_bytes())
    a64_f3fc = si.elenco_to_bytes(ic.call("Talec", [f3fc_bytes, len(f3fc_bytes)]))
    if a64_f3fc != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena39-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena39-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3fc_bytes, len(f3fc_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena39-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena39-nome) ≡ canone 12 byte")
    sia_fc = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 4" + " più 1" * 37 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_fc, len(sia_fc)])) != want42c:
        print("FAIL: TalecCodice(F3fc nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3fc nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 4" + " più 1" * 37 + " più d.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 36 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3fc {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3fc → {want.decode()}")

    # F3fd (PNT-0176 Accettata)
    f3fd_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena40.tale.txt"
    f3fd_bytes = list(f3fd_path.read_bytes())
    a64_f3fd = si.elenco_to_bytes(ic.call("Talec", [f3fd_bytes, len(f3fd_bytes)]))
    if a64_f3fd != want_a64:
        print("FAIL: Talec(exit42-lit-catena40) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena40) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3fd_bytes, len(f3fd_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena40) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena40) ≡ canone 12 byte")
    sia_fd = list(("restituisce 2" + " più 1" * 38 + " più 2.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_fd, len(sia_fd)])) != want42c:
        print("FAIL: TalecCodice(F3fd a più 1×38 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3fd a più 1×38 + 2=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 38 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 3" + " più 1" * 38 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3fd {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3fd → {want.decode()}")

    # F3fe (PNT-0177 Accettata)
    f3fe_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena40-nome.tale.txt"
    f3fe_bytes = list(f3fe_path.read_bytes())
    a64_f3fe = si.elenco_to_bytes(ic.call("Talec", [f3fe_bytes, len(f3fe_bytes)]))
    if a64_f3fe != want_a64:
        print("FAIL: Talec(exit42-sia-catena40-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena40-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3fe_bytes, len(f3fe_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena40-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena40-nome) ≡ canone 12 byte")
    sia_fe = list(("sia a: Intero = 0.\nrestituisce 10" + " più 1" * 32 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_fe, len(sia_fe)])) != want42c:
        print("FAIL: TalecCodice(F3fe lit trentaquattresimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3fe lit trentaquattresimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 3" + " più 1" * 38 + " più b.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 37 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3fe {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3fe → {want.decode()}")

    # F3ff (PNT-0178 Accettata)
    f3ff_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena40-nome.tale.txt"
    f3ff_bytes = list(f3ff_path.read_bytes())
    a64_f3ff = si.elenco_to_bytes(ic.call("Talec", [f3ff_bytes, len(f3ff_bytes)]))
    if a64_f3ff != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena40-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena40-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ff_bytes, len(f3ff_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena40-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena40-nome) ≡ canone 12 byte")
    sia_ff = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 3" + " più 1" * 38 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ff, len(sia_ff)])) != want42c:
        print("FAIL: TalecCodice(F3ff nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ff nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 3" + " più 1" * 38 + " più c.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 37 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ff {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ff → {want.decode()}")

    # F3fg (PNT-0179 Accettata)
    f3fg_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena40-nome.tale.txt"
    f3fg_bytes = list(f3fg_path.read_bytes())
    a64_f3fg = si.elenco_to_bytes(ic.call("Talec", [f3fg_bytes, len(f3fg_bytes)]))
    if a64_f3fg != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena40-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena40-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3fg_bytes, len(f3fg_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena40-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena40-nome) ≡ canone 12 byte")
    sia_fg = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 3" + " più 1" * 38 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_fg, len(sia_fg)])) != want42c:
        print("FAIL: TalecCodice(F3fg nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3fg nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 3" + " più 1" * 38 + " più d.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 37 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3fg {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3fg → {want.decode()}")

    # F3fh (PNT-0180 Accettata)
    f3fh_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena41.tale.txt"
    f3fh_bytes = list(f3fh_path.read_bytes())
    a64_f3fh = si.elenco_to_bytes(ic.call("Talec", [f3fh_bytes, len(f3fh_bytes)]))
    if a64_f3fh != want_a64:
        print("FAIL: Talec(exit42-lit-catena41) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena41) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3fh_bytes, len(f3fh_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena41) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena41) ≡ canone 12 byte")
    sia_fh = list(("restituisce 1" + " più 1" * 39 + " più 2.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_fh, len(sia_fh)])) != want42c:
        print("FAIL: TalecCodice(F3fh a più 1×39 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3fh a più 1×39 + 2=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 39 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 2" + " più 1" * 39 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3fh {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3fh → {want.decode()}")

    # F3fi (PNT-0181 Accettata)
    f3fi_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena41-nome.tale.txt"
    f3fi_bytes = list(f3fi_path.read_bytes())
    a64_f3fi = si.elenco_to_bytes(ic.call("Talec", [f3fi_bytes, len(f3fi_bytes)]))
    if a64_f3fi != want_a64:
        print("FAIL: Talec(exit42-sia-catena41-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena41-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3fi_bytes, len(f3fi_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena41-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena41-nome) ≡ canone 12 byte")
    sia_fi = list(("sia a: Intero = 0.\nrestituisce 10" + " più 1" * 32 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_fi, len(sia_fi)])) != want42c:
        print("FAIL: TalecCodice(F3fi lit trentaquattresimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3fi lit trentaquattresimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 2" + " più 1" * 39 + " più b.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 38 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3fi {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3fi → {want.decode()}")

    # F3fj (PNT-0182 Accettata)
    f3fj_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena41-nome.tale.txt"
    f3fj_bytes = list(f3fj_path.read_bytes())
    a64_f3fj = si.elenco_to_bytes(ic.call("Talec", [f3fj_bytes, len(f3fj_bytes)]))
    if a64_f3fj != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena41-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena41-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3fj_bytes, len(f3fj_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena41-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena41-nome) ≡ canone 12 byte")
    sia_fj = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 2" + " più 1" * 39 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_fj, len(sia_fj)])) != want42c:
        print("FAIL: TalecCodice(F3fj nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3fj nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 2" + " più 1" * 39 + " più c.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 38 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3fj {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3fj → {want.decode()}")

    # F3fk (PNT-0183 Accettata)
    f3fk_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena41-nome.tale.txt"
    f3fk_bytes = list(f3fk_path.read_bytes())
    a64_f3fk = si.elenco_to_bytes(ic.call("Talec", [f3fk_bytes, len(f3fk_bytes)]))
    if a64_f3fk != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena41-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena41-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3fk_bytes, len(f3fk_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena41-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena41-nome) ≡ canone 12 byte")
    sia_fk = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 2" + " più 1" * 39 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_fk, len(sia_fk)])) != want42c:
        print("FAIL: TalecCodice(F3fk nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3fk nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 2" + " più 1" * 39 + " più d.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 38 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3fk {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3fk → {want.decode()}")

    # F3fl (PNT-0184 Accettata)
    f3fl_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena42.tale.txt"
    f3fl_bytes = list(f3fl_path.read_bytes())
    a64_f3fl = si.elenco_to_bytes(ic.call("Talec", [f3fl_bytes, len(f3fl_bytes)]))
    if a64_f3fl != want_a64:
        print("FAIL: Talec(exit42-lit-catena42) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena42) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3fl_bytes, len(f3fl_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena42) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena42) ≡ canone 12 byte")
    sia_fl = list(("restituisce 0" + " più 1" * 40 + " più 2.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_fl, len(sia_fl)])) != want42c:
        print("FAIL: TalecCodice(F3fl a più 1×40 + 2=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3fl a più 1×40 + 2=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 40 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 1" + " più 1" * 40 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3fl {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3fl → {want.decode()}")

    # F3fm (PNT-0185 Accettata)
    f3fm_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena42-nome.tale.txt"
    f3fm_bytes = list(f3fm_path.read_bytes())
    a64_f3fm = si.elenco_to_bytes(ic.call("Talec", [f3fm_bytes, len(f3fm_bytes)]))
    if a64_f3fm != want_a64:
        print("FAIL: Talec(exit42-sia-catena42-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena42-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3fm_bytes, len(f3fm_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena42-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena42-nome) ≡ canone 12 byte")
    sia_fm = list(("sia a: Intero = 0.\nrestituisce 10" + " più 1" * 32 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_fm, len(sia_fm)])) != want42c:
        print("FAIL: TalecCodice(F3fm lit trentaquattresimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3fm lit trentaquattresimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 1" + " più 1" * 40 + " più b.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 39 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3fm {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3fm → {want.decode()}")

    # F3fn (PNT-0186 Accettata)
    f3fn_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena42-nome.tale.txt"
    f3fn_bytes = list(f3fn_path.read_bytes())
    a64_f3fn = si.elenco_to_bytes(ic.call("Talec", [f3fn_bytes, len(f3fn_bytes)]))
    if a64_f3fn != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena42-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena42-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3fn_bytes, len(f3fn_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena42-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena42-nome) ≡ canone 12 byte")
    sia_fn = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 1" + " più 1" * 40 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_fn, len(sia_fn)])) != want42c:
        print("FAIL: TalecCodice(F3fn nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3fn nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 1" + " più 1" * 40 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 39 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3fn {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3fn → {want.decode()}")

    # F3fo (PNT-0187 Accettata)
    f3fo_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena42-nome.tale.txt"
    f3fo_bytes = list(f3fo_path.read_bytes())
    a64_f3fo = si.elenco_to_bytes(ic.call("Talec", [f3fo_bytes, len(f3fo_bytes)]))
    if a64_f3fo != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena42-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena42-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3fo_bytes, len(f3fo_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena42-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena42-nome) ≡ canone 12 byte")
    sia_fo = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 1" + " più 1" * 40 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_fo, len(sia_fo)])) != want42c:
        print("FAIL: TalecCodice(F3fo nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3fo nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 1" + " più 1" * 40 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 39 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3fo {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3fo → {want.decode()}")

    # F3fp (PNT-0188 Accettata)
    f3fp_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena43.tale.txt"
    f3fp_bytes = list(f3fp_path.read_bytes())
    a64_f3fp = si.elenco_to_bytes(ic.call("Talec", [f3fp_bytes, len(f3fp_bytes)]))
    if a64_f3fp != want_a64:
        print("FAIL: Talec(exit42-lit-catena43) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena43) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3fp_bytes, len(f3fp_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena43) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena43) ≡ canone 12 byte")
    sia_fp = list(("restituisce 0" + " più 1" * 41 + " più 1.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_fp, len(sia_fp)])) != want42c:
        print("FAIL: TalecCodice(F3fp 0 più 1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3fp 0 più 1×42=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 41 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 0" + " più 1" * 41 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3fp {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3fp → {want.decode()}")

    # F3fq (PNT-0189 Accettata)
    f3fq_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena43-nome.tale.txt"
    f3fq_bytes = list(f3fq_path.read_bytes())
    a64_f3fq = si.elenco_to_bytes(ic.call("Talec", [f3fq_bytes, len(f3fq_bytes)]))
    if a64_f3fq != want_a64:
        print("FAIL: Talec(exit42-sia-catena43-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena43-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3fq_bytes, len(f3fq_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena43-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena43-nome) ≡ canone 12 byte")
    sia_fq = list(("sia a: Intero = 0.\nrestituisce 10" + " più 1" * 32 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_fq, len(sia_fq)])) != want42c:
        print("FAIL: TalecCodice(F3fq lit trentaquattresimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3fq lit trentaquattresimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0" + " più 1" * 41 + " più b.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 40 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3fq {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3fq → {want.decode()}")

    # F3fr (PNT-0190 Accettata)
    f3fr_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena43-nome.tale.txt"
    f3fr_bytes = list(f3fr_path.read_bytes())
    a64_f3fr = si.elenco_to_bytes(ic.call("Talec", [f3fr_bytes, len(f3fr_bytes)]))
    if a64_f3fr != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena43-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena43-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3fr_bytes, len(f3fr_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena43-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena43-nome) ≡ canone 12 byte")
    sia_fr = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_fr, len(sia_fr)])) != want42c:
        print("FAIL: TalecCodice(F3fr nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3fr nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 40 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3fr {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3fr → {want.decode()}")

    # F3fs (PNT-0191 Accettata)
    f3fs_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena43-nome.tale.txt"
    f3fs_bytes = list(f3fs_path.read_bytes())
    a64_f3fs = si.elenco_to_bytes(ic.call("Talec", [f3fs_bytes, len(f3fs_bytes)]))
    if a64_f3fs != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena43-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena43-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3fs_bytes, len(f3fs_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena43-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena43-nome) ≡ canone 12 byte")
    sia_fs = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_fs, len(sia_fs)])) != want42c:
        print("FAIL: TalecCodice(F3fs nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3fs nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 40 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3fs {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3fs → {want.decode()}")

    # F3ft (PNT-0192 Accettata)
    f3ft_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena44.tale.txt"
    f3ft_bytes = list(f3ft_path.read_bytes())
    a64_f3ft = si.elenco_to_bytes(ic.call("Talec", [f3ft_bytes, len(f3ft_bytes)]))
    if a64_f3ft != want_a64:
        print("FAIL: Talec(exit42-lit-catena44) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena44) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ft_bytes, len(f3ft_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena44) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena44) ≡ canone 12 byte")
    sia_ft = list(("restituisce 0 più 0" + " più 1" * 42 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ft, len(sia_ft)])) != want42c:
        print("FAIL: TalecCodice(F3ft 0+0+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ft 0+0+1×42=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 42 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 0 più 0" + " più 1" * 41 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ft {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ft → {want.decode()}")

    # F3fu (PNT-0193 Accettata)
    f3fu_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena44-nome.tale.txt"
    f3fu_bytes = list(f3fu_path.read_bytes())
    a64_f3fu = si.elenco_to_bytes(ic.call("Talec", [f3fu_bytes, len(f3fu_bytes)]))
    if a64_f3fu != want_a64:
        print("FAIL: Talec(exit42-sia-catena44-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena44-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3fu_bytes, len(f3fu_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena44-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena44-nome) ≡ canone 12 byte")
    sia_fu = list(("sia a: Intero = 0.\nrestituisce 10" + " più 1" * 32 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_fu, len(sia_fu)])) != want42c:
        print("FAIL: TalecCodice(F3fu lit trentaquattresimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3fu lit trentaquattresimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0" + " più 1" * 41 + " più b.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 41 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3fu {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3fu → {want.decode()}")

    # F3fv (PNT-0194 Accettata)
    f3fv_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena44-nome.tale.txt"
    f3fv_bytes = list(f3fv_path.read_bytes())
    a64_f3fv = si.elenco_to_bytes(ic.call("Talec", [f3fv_bytes, len(f3fv_bytes)]))
    if a64_f3fv != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena44-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena44-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3fv_bytes, len(f3fv_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena44-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena44-nome) ≡ canone 12 byte")
    sia_fv = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 0 più 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_fv, len(sia_fv)])) != want42c:
        print("FAIL: TalecCodice(F3fv nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3fv nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 41 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3fv {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3fv → {want.decode()}")

    # F3fw (PNT-0195 Accettata)
    f3fw_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena44-nome.tale.txt"
    f3fw_bytes = list(f3fw_path.read_bytes())
    a64_f3fw = si.elenco_to_bytes(ic.call("Talec", [f3fw_bytes, len(f3fw_bytes)]))
    if a64_f3fw != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena44-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena44-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3fw_bytes, len(f3fw_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena44-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena44-nome) ≡ canone 12 byte")
    sia_fw = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 0 più 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_fw, len(sia_fw)])) != want42c:
        print("FAIL: TalecCodice(F3fw nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3fw nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 41 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3fw {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3fw → {want.decode()}")

    # F3fx (PNT-0196 Accettata)
    f3fx_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena45.tale.txt"
    f3fx_bytes = list(f3fx_path.read_bytes())
    a64_f3fx = si.elenco_to_bytes(ic.call("Talec", [f3fx_bytes, len(f3fx_bytes)]))
    if a64_f3fx != want_a64:
        print("FAIL: Talec(exit42-lit-catena45) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena45) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3fx_bytes, len(f3fx_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena45) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena45) ≡ canone 12 byte")
    sia_fx = list(("restituisce 0 più 0 più 0" + " più 1" * 42 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_fx, len(sia_fx)])) != want42c:
        print("FAIL: TalecCodice(F3fx 0×3+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3fx 0×3+1×42=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 43 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 0 più 0 più 0" + " più 1" * 41 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3fx {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3fx → {want.decode()}")

    # F3fy (PNT-0197 Accettata)
    f3fy_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena45-nome.tale.txt"
    f3fy_bytes = list(f3fy_path.read_bytes())
    a64_f3fy = si.elenco_to_bytes(ic.call("Talec", [f3fy_bytes, len(f3fy_bytes)]))
    if a64_f3fy != want_a64:
        print("FAIL: Talec(exit42-sia-catena45-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena45-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3fy_bytes, len(f3fy_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena45-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena45-nome) ≡ canone 12 byte")
    sia_fy = list(("sia a: Intero = 0.\nrestituisce 10" + " più 1" * 32 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_fy, len(sia_fy)])) != want42c:
        print("FAIL: TalecCodice(F3fy lit trentaquattresimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3fy lit trentaquattresimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0" + " più 1" * 41 + " più b.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 42 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3fy {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3fy → {want.decode()}")

    # F3fz (PNT-0198 Accettata)
    f3fz_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena45-nome.tale.txt"
    f3fz_bytes = list(f3fz_path.read_bytes())
    a64_f3fz = si.elenco_to_bytes(ic.call("Talec", [f3fz_bytes, len(f3fz_bytes)]))
    if a64_f3fz != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena45-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena45-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3fz_bytes, len(f3fz_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena45-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena45-nome) ≡ canone 12 byte")
    sia_fz = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 0 più 0 più 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_fz, len(sia_fz)])) != want42c:
        print("FAIL: TalecCodice(F3fz nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3fz nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 42 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3fz {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3fz → {want.decode()}")

    # F3ga (PNT-0199 Accettata)
    f3ga_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena45-nome.tale.txt"
    f3ga_bytes = list(f3ga_path.read_bytes())
    a64_f3ga = si.elenco_to_bytes(ic.call("Talec", [f3ga_bytes, len(f3ga_bytes)]))
    if a64_f3ga != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena45-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena45-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ga_bytes, len(f3ga_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena45-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena45-nome) ≡ canone 12 byte")
    sia_ga = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 0 più 0 più 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ga, len(sia_ga)])) != want42c:
        print("FAIL: TalecCodice(F3ga nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ga nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 42 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ga {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ga → {want.decode()}")

    # F3gb (PNT-0200 Accettata)
    f3gb_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena46.tale.txt"
    f3gb_bytes = list(f3gb_path.read_bytes())
    a64_f3gb = si.elenco_to_bytes(ic.call("Talec", [f3gb_bytes, len(f3gb_bytes)]))
    if a64_f3gb != want_a64:
        print("FAIL: Talec(exit42-lit-catena46) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena46) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3gb_bytes, len(f3gb_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena46) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena46) ≡ canone 12 byte")
    sia_gb = list(("restituisce 0 più 0 più 0 più 0" + " più 1" * 42 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_gb, len(sia_gb)])) != want42c:
        print("FAIL: TalecCodice(F3gb 0×4+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3gb 0×4+1×42=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 44 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3gb {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3gb → {want.decode()}")

    # F3gc (PNT-0201 Accettata)
    f3gc_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena46-nome.tale.txt"
    f3gc_bytes = list(f3gc_path.read_bytes())
    a64_f3gc = si.elenco_to_bytes(ic.call("Talec", [f3gc_bytes, len(f3gc_bytes)]))
    if a64_f3gc != want_a64:
        print("FAIL: Talec(exit42-sia-catena46-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena46-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3gc_bytes, len(f3gc_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena46-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena46-nome) ≡ canone 12 byte")
    sia_gc = list(("sia a: Intero = 0.\nrestituisce 10" + " più 1" * 32 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_gc, len(sia_gc)])) != want42c:
        print("FAIL: TalecCodice(F3gc lit trentaquattresimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3gc lit trentaquattresimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 43 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3gc {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3gc → {want.decode()}")

    # F3gd (PNT-0202 Accettata)
    f3gd_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena46-nome.tale.txt"
    f3gd_bytes = list(f3gd_path.read_bytes())
    a64_f3gd = si.elenco_to_bytes(ic.call("Talec", [f3gd_bytes, len(f3gd_bytes)]))
    if a64_f3gd != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena46-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena46-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3gd_bytes, len(f3gd_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena46-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena46-nome) ≡ canone 12 byte")
    sia_gd = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_gd, len(sia_gd)])) != want42c:
        print("FAIL: TalecCodice(F3gd nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3gd nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 43 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3gd {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3gd → {want.decode()}")

    # F3ge (PNT-0203 Accettata)
    f3ge_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena46-nome.tale.txt"
    f3ge_bytes = list(f3ge_path.read_bytes())
    a64_f3ge = si.elenco_to_bytes(ic.call("Talec", [f3ge_bytes, len(f3ge_bytes)]))
    if a64_f3ge != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena46-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena46-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ge_bytes, len(f3ge_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena46-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena46-nome) ≡ canone 12 byte")
    sia_ge = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 0 più 0 più 0 più 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ge, len(sia_ge)])) != want42c:
        print("FAIL: TalecCodice(F3ge nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ge nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 43 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ge {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ge → {want.decode()}")

    # F3gf (PNT-0204 Accettata)
    f3gf_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena47.tale.txt"
    f3gf_bytes = list(f3gf_path.read_bytes())
    a64_f3gf = si.elenco_to_bytes(ic.call("Talec", [f3gf_bytes, len(f3gf_bytes)]))
    if a64_f3gf != want_a64:
        print("FAIL: Talec(exit42-lit-catena47) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena47) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3gf_bytes, len(f3gf_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena47) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena47) ≡ canone 12 byte")
    sia_gf = list(("restituisce 0 più 0 più 0 più 0 più 0" + " più 1" * 42 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_gf, len(sia_gf)])) != want42c:
        print("FAIL: TalecCodice(F3gf 0×5+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3gf 0×5+1×42=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 45 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3gf {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3gf → {want.decode()}")

    # F3gg (PNT-0205 Accettata)
    f3gg_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena47-nome.tale.txt"
    f3gg_bytes = list(f3gg_path.read_bytes())
    a64_f3gg = si.elenco_to_bytes(ic.call("Talec", [f3gg_bytes, len(f3gg_bytes)]))
    if a64_f3gg != want_a64:
        print("FAIL: Talec(exit42-sia-catena47-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena47-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3gg_bytes, len(f3gg_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena47-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena47-nome) ≡ canone 12 byte")
    sia_gg = list(("sia a: Intero = 0.\nrestituisce 10" + " più 1" * 32 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_gg, len(sia_gg)])) != want42c:
        print("FAIL: TalecCodice(F3gg lit trentaquattresimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3gg lit trentaquattresimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 44 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3gg {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3gg → {want.decode()}")

    # F3gh (PNT-0206 Accettata)
    f3gh_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena47-nome.tale.txt"
    f3gh_bytes = list(f3gh_path.read_bytes())
    a64_f3gh = si.elenco_to_bytes(ic.call("Talec", [f3gh_bytes, len(f3gh_bytes)]))
    if a64_f3gh != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena47-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena47-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3gh_bytes, len(f3gh_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena47-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena47-nome) ≡ canone 12 byte")
    sia_gh = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_gh, len(sia_gh)])) != want42c:
        print("FAIL: TalecCodice(F3gh nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3gh nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 44 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3gh {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3gh → {want.decode()}")

    # F3gi (PNT-0207 Accettata)
    f3gi_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena47-nome.tale.txt"
    f3gi_bytes = list(f3gi_path.read_bytes())
    a64_f3gi = si.elenco_to_bytes(ic.call("Talec", [f3gi_bytes, len(f3gi_bytes)]))
    if a64_f3gi != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena47-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena47-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3gi_bytes, len(f3gi_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena47-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena47-nome) ≡ canone 12 byte")
    sia_gi = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_gi, len(sia_gi)])) != want42c:
        print("FAIL: TalecCodice(F3gi nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3gi nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 44 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3gi {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3gi → {want.decode()}")

    # F3gj (PNT-0208 Accettata)
    f3gj_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena48.tale.txt"
    f3gj_bytes = list(f3gj_path.read_bytes())
    a64_f3gj = si.elenco_to_bytes(ic.call("Talec", [f3gj_bytes, len(f3gj_bytes)]))
    if a64_f3gj != want_a64:
        print("FAIL: Talec(exit42-lit-catena48) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena48) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3gj_bytes, len(f3gj_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena48) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena48) ≡ canone 12 byte")
    sia_gj = list(("restituisce 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 42 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_gj, len(sia_gj)])) != want42c:
        print("FAIL: TalecCodice(F3gj 0×6+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3gj 0×6+1×42=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 46 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3gj {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3gj → {want.decode()}")

    # F3gk (PNT-0209 Accettata)
    f3gk_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena48-nome.tale.txt"
    f3gk_bytes = list(f3gk_path.read_bytes())
    a64_f3gk = si.elenco_to_bytes(ic.call("Talec", [f3gk_bytes, len(f3gk_bytes)]))
    if a64_f3gk != want_a64:
        print("FAIL: Talec(exit42-sia-catena48-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena48-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3gk_bytes, len(f3gk_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena48-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena48-nome) ≡ canone 12 byte")
    sia_gk = list(("sia a: Intero = 0.\nrestituisce 10" + " più 1" * 32 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_gk, len(sia_gk)])) != want42c:
        print("FAIL: TalecCodice(F3gk lit trentaquattresimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3gk lit trentaquattresimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 45 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3gk {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3gk → {want.decode()}")

    # F3gl (PNT-0210 Accettata)
    f3gl_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena48-nome.tale.txt"
    f3gl_bytes = list(f3gl_path.read_bytes())
    a64_f3gl = si.elenco_to_bytes(ic.call("Talec", [f3gl_bytes, len(f3gl_bytes)]))
    if a64_f3gl != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena48-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena48-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3gl_bytes, len(f3gl_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena48-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena48-nome) ≡ canone 12 byte")
    sia_gl = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_gl, len(sia_gl)])) != want42c:
        print("FAIL: TalecCodice(F3gl nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3gl nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 45 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3gl {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3gl → {want.decode()}")

    # F3gm (PNT-0211 Accettata)
    f3gm_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena48-nome.tale.txt"
    f3gm_bytes = list(f3gm_path.read_bytes())
    a64_f3gm = si.elenco_to_bytes(ic.call("Talec", [f3gm_bytes, len(f3gm_bytes)]))
    if a64_f3gm != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena48-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena48-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3gm_bytes, len(f3gm_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena48-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena48-nome) ≡ canone 12 byte")
    sia_gm = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_gm, len(sia_gm)])) != want42c:
        print("FAIL: TalecCodice(F3gm nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3gm nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 45 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3gm {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3gm → {want.decode()}")

    # F3gn (PNT-0212 Accettata)
    f3gn_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena49.tale.txt"
    f3gn_bytes = list(f3gn_path.read_bytes())
    a64_f3gn = si.elenco_to_bytes(ic.call("Talec", [f3gn_bytes, len(f3gn_bytes)]))
    if a64_f3gn != want_a64:
        print("FAIL: Talec(exit42-lit-catena49) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena49) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3gn_bytes, len(f3gn_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena49) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena49) ≡ canone 12 byte")
    sia_gn = list(("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 42 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_gn, len(sia_gn)])) != want42c:
        print("FAIL: TalecCodice(F3gn 0×7+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3gn 0×7+1×42=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 47 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3gn {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3gn → {want.decode()}")

    # F3go (PNT-0213 Accettata)
    f3go_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena49-nome.tale.txt"
    f3go_bytes = list(f3go_path.read_bytes())
    a64_f3go = si.elenco_to_bytes(ic.call("Talec", [f3go_bytes, len(f3go_bytes)]))
    if a64_f3go != want_a64:
        print("FAIL: Talec(exit42-sia-catena49-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena49-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3go_bytes, len(f3go_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena49-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena49-nome) ≡ canone 12 byte")
    sia_go = list(("sia a: Intero = 0.\nrestituisce 10" + " più 1" * 32 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_go, len(sia_go)])) != want42c:
        print("FAIL: TalecCodice(F3go lit trentaquattresimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3go lit trentaquattresimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 46 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3go {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3go → {want.decode()}")

    # F3gp (PNT-0214 Accettata)
    f3gp_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena49-nome.tale.txt"
    f3gp_bytes = list(f3gp_path.read_bytes())
    a64_f3gp = si.elenco_to_bytes(ic.call("Talec", [f3gp_bytes, len(f3gp_bytes)]))
    if a64_f3gp != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena49-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena49-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3gp_bytes, len(f3gp_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena49-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena49-nome) ≡ canone 12 byte")
    sia_gp = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_gp, len(sia_gp)])) != want42c:
        print("FAIL: TalecCodice(F3gp nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3gp nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 46 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3gp {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3gp → {want.decode()}")

    # F3gq (PNT-0215 Accettata)
    f3gq_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena49-nome.tale.txt"
    f3gq_bytes = list(f3gq_path.read_bytes())
    a64_f3gq = si.elenco_to_bytes(ic.call("Talec", [f3gq_bytes, len(f3gq_bytes)]))
    if a64_f3gq != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena49-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena49-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3gq_bytes, len(f3gq_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena49-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena49-nome) ≡ canone 12 byte")
    sia_gq = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_gq, len(sia_gq)])) != want42c:
        print("FAIL: TalecCodice(F3gq nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3gq nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 46 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3gq {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3gq → {want.decode()}")

    # F3gr (PNT-0216 Accettata)
    f3gr_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena50.tale.txt"
    f3gr_bytes = list(f3gr_path.read_bytes())
    a64_f3gr = si.elenco_to_bytes(ic.call("Talec", [f3gr_bytes, len(f3gr_bytes)]))
    if a64_f3gr != want_a64:
        print("FAIL: Talec(exit42-lit-catena50) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena50) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3gr_bytes, len(f3gr_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena50) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena50) ≡ canone 12 byte")
    sia_gr = list(("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 42 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_gr, len(sia_gr)])) != want42c:
        print("FAIL: TalecCodice(F3gr 0×8+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3gr 0×8+1×42=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 48 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3gr {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3gr → {want.decode()}")

    # F3gs (PNT-0217 Accettata)
    f3gs_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena50-nome.tale.txt"
    f3gs_bytes = list(f3gs_path.read_bytes())
    a64_f3gs = si.elenco_to_bytes(ic.call("Talec", [f3gs_bytes, len(f3gs_bytes)]))
    if a64_f3gs != want_a64:
        print("FAIL: Talec(exit42-sia-catena50-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena50-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3gs_bytes, len(f3gs_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena50-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena50-nome) ≡ canone 12 byte")
    sia_gs = list(("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_gs, len(sia_gs)])) != want42c:
        print("FAIL: TalecCodice(F3gs lit cinquantesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3gs lit cinquantesimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 47 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3gs {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3gs → {want.decode()}")

    # F3gt (PNT-0218 Accettata)
    f3gt_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena50-nome.tale.txt"
    f3gt_bytes = list(f3gt_path.read_bytes())
    a64_f3gt = si.elenco_to_bytes(ic.call("Talec", [f3gt_bytes, len(f3gt_bytes)]))
    if a64_f3gt != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena50-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena50-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3gt_bytes, len(f3gt_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena50-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena50-nome) ≡ canone 12 byte")
    sia_gt = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_gt, len(sia_gt)])) != want42c:
        print("FAIL: TalecCodice(F3gt nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3gt nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 47 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3gt {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3gt → {want.decode()}")

    # F3gu (PNT-0219 Accettata)
    f3gu_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena50-nome.tale.txt"
    f3gu_bytes = list(f3gu_path.read_bytes())
    a64_f3gu = si.elenco_to_bytes(ic.call("Talec", [f3gu_bytes, len(f3gu_bytes)]))
    if a64_f3gu != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena50-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena50-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3gu_bytes, len(f3gu_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena50-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena50-nome) ≡ canone 12 byte")
    sia_gu = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_gu, len(sia_gu)])) != want42c:
        print("FAIL: TalecCodice(F3gu nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3gu nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 47 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3gu {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3gu → {want.decode()}")

    # F3gv (PNT-0220 Accettata)
    f3gv_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena51.tale.txt"
    f3gv_bytes = list(f3gv_path.read_bytes())
    a64_f3gv = si.elenco_to_bytes(ic.call("Talec", [f3gv_bytes, len(f3gv_bytes)]))
    if a64_f3gv != want_a64:
        print("FAIL: Talec(exit42-lit-catena51) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena51) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3gv_bytes, len(f3gv_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena51) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena51) ≡ canone 12 byte")
    sia_gv = list(("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 42 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_gv, len(sia_gv)])) != want42c:
        print("FAIL: TalecCodice(F3gv 0×9+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3gv 0×9+1×42=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 49 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3gv {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3gv → {want.decode()}")

    # F3gw (PNT-0221 Accettata)
    f3gw_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena51-nome.tale.txt"
    f3gw_bytes = list(f3gw_path.read_bytes())
    a64_f3gw = si.elenco_to_bytes(ic.call("Talec", [f3gw_bytes, len(f3gw_bytes)]))
    if a64_f3gw != want_a64:
        print("FAIL: Talec(exit42-sia-catena51-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena51-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3gw_bytes, len(f3gw_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena51-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena51-nome) ≡ canone 12 byte")
    sia_gw = list(("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_gw, len(sia_gw)])) != want42c:
        print("FAIL: TalecCodice(F3gw lit cinquantunesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3gw lit cinquantunesimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 48 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3gw {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3gw → {want.decode()}")

    # F3gx (PNT-0222 Accettata)
    f3gx_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena51-nome.tale.txt"
    f3gx_bytes = list(f3gx_path.read_bytes())
    a64_f3gx = si.elenco_to_bytes(ic.call("Talec", [f3gx_bytes, len(f3gx_bytes)]))
    if a64_f3gx != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena51-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena51-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3gx_bytes, len(f3gx_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena51-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena51-nome) ≡ canone 12 byte")
    sia_gx = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_gx, len(sia_gx)])) != want42c:
        print("FAIL: TalecCodice(F3gx nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3gx nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 48 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3gx {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3gx → {want.decode()}")

    # F3gy (PNT-0223 Accettata)
    f3gy_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena51-nome.tale.txt"
    f3gy_bytes = list(f3gy_path.read_bytes())
    a64_f3gy = si.elenco_to_bytes(ic.call("Talec", [f3gy_bytes, len(f3gy_bytes)]))
    if a64_f3gy != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena51-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena51-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3gy_bytes, len(f3gy_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena51-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena51-nome) ≡ canone 12 byte")
    sia_gy = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_gy, len(sia_gy)])) != want42c:
        print("FAIL: TalecCodice(F3gy nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3gy nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 48 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3gy {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3gy → {want.decode()}")

    # F3gz (PNT-0224 Accettata)
    f3gz_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena52.tale.txt"
    f3gz_bytes = list(f3gz_path.read_bytes())
    a64_f3gz = si.elenco_to_bytes(ic.call("Talec", [f3gz_bytes, len(f3gz_bytes)]))
    if a64_f3gz != want_a64:
        print("FAIL: Talec(exit42-lit-catena52) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena52) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3gz_bytes, len(f3gz_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena52) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena52) ≡ canone 12 byte")
    sia_gz = list(("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 42 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_gz, len(sia_gz)])) != want42c:
        print("FAIL: TalecCodice(F3gz 0×10+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3gz 0×10+1×42=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 50 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3gz {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3gz → {want.decode()}")

    # F3ha (PNT-0225 Accettata)
    f3ha_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena52-nome.tale.txt"
    f3ha_bytes = list(f3ha_path.read_bytes())
    a64_f3ha = si.elenco_to_bytes(ic.call("Talec", [f3ha_bytes, len(f3ha_bytes)]))
    if a64_f3ha != want_a64:
        print("FAIL: Talec(exit42-sia-catena52-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena52-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ha_bytes, len(f3ha_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena52-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena52-nome) ≡ canone 12 byte")
    sia_ha = list(("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ha, len(sia_ha)])) != want42c:
        print("FAIL: TalecCodice(F3ha lit cinquantaduesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ha lit cinquantaduesimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 49 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ha {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ha → {want.decode()}")

    # F3hb (PNT-0226 Accettata)
    f3hb_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena52-nome.tale.txt"
    f3hb_bytes = list(f3hb_path.read_bytes())
    a64_f3hb = si.elenco_to_bytes(ic.call("Talec", [f3hb_bytes, len(f3hb_bytes)]))
    if a64_f3hb != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena52-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena52-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3hb_bytes, len(f3hb_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena52-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena52-nome) ≡ canone 12 byte")
    sia_hb = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_hb, len(sia_hb)])) != want42c:
        print("FAIL: TalecCodice(F3hb nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3hb nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 49 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3hb {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3hb → {want.decode()}")

    # F3hc (PNT-0227 Accettata)
    f3hc_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena52-nome.tale.txt"
    f3hc_bytes = list(f3hc_path.read_bytes())
    a64_f3hc = si.elenco_to_bytes(ic.call("Talec", [f3hc_bytes, len(f3hc_bytes)]))
    if a64_f3hc != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena52-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena52-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3hc_bytes, len(f3hc_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena52-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena52-nome) ≡ canone 12 byte")
    sia_hc = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_hc, len(sia_hc)])) != want42c:
        print("FAIL: TalecCodice(F3hc nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3hc nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 49 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3hc {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3hc → {want.decode()}")

    # F3hd (PNT-0228 Accettata)
    f3hd_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena53.tale.txt"
    f3hd_bytes = list(f3hd_path.read_bytes())
    a64_f3hd = si.elenco_to_bytes(ic.call("Talec", [f3hd_bytes, len(f3hd_bytes)]))
    if a64_f3hd != want_a64:
        print("FAIL: Talec(exit42-lit-catena53) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena53) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3hd_bytes, len(f3hd_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena53) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena53) ≡ canone 12 byte")
    sia_hd = list(("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 42 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_hd, len(sia_hd)])) != want42c:
        print("FAIL: TalecCodice(F3hd 0×11+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3hd 0×11+1×42=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 51 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3hd {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3hd → {want.decode()}")

    # F3he (PNT-0229 Accettata)
    f3he_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena53-nome.tale.txt"
    f3he_bytes = list(f3he_path.read_bytes())
    a64_f3he = si.elenco_to_bytes(ic.call("Talec", [f3he_bytes, len(f3he_bytes)]))
    if a64_f3he != want_a64:
        print("FAIL: Talec(exit42-sia-catena53-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena53-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3he_bytes, len(f3he_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena53-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena53-nome) ≡ canone 12 byte")
    sia_he = list(("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_he, len(sia_he)])) != want42c:
        print("FAIL: TalecCodice(F3he lit cinquantatresimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3he lit cinquantatresimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 50 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3he {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3he → {want.decode()}")

    # F3hf (PNT-0230 Accettata)
    f3hf_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena53-nome.tale.txt"
    f3hf_bytes = list(f3hf_path.read_bytes())
    a64_f3hf = si.elenco_to_bytes(ic.call("Talec", [f3hf_bytes, len(f3hf_bytes)]))
    if a64_f3hf != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena53-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena53-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3hf_bytes, len(f3hf_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena53-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena53-nome) ≡ canone 12 byte")
    sia_hf = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_hf, len(sia_hf)])) != want42c:
        print("FAIL: TalecCodice(F3hf nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3hf nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 50 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3hf {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3hf → {want.decode()}")

    # F3hg (PNT-0231 Accettata)
    f3hg_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena53-nome.tale.txt"
    f3hg_bytes = list(f3hg_path.read_bytes())
    a64_f3hg = si.elenco_to_bytes(ic.call("Talec", [f3hg_bytes, len(f3hg_bytes)]))
    if a64_f3hg != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena53-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena53-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3hg_bytes, len(f3hg_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena53-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena53-nome) ≡ canone 12 byte")
    sia_hg = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_hg, len(sia_hg)])) != want42c:
        print("FAIL: TalecCodice(F3hg nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3hg nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 50 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3hg {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3hg → {want.decode()}")

    # F3hh (PNT-0232 Accettata)
    f3hh_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena54.tale.txt"
    f3hh_bytes = list(f3hh_path.read_bytes())
    a64_f3hh = si.elenco_to_bytes(ic.call("Talec", [f3hh_bytes, len(f3hh_bytes)]))
    if a64_f3hh != want_a64:
        print("FAIL: Talec(exit42-lit-catena54) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena54) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3hh_bytes, len(f3hh_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena54) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena54) ≡ canone 12 byte")
    sia_hh = list(("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 42 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_hh, len(sia_hh)])) != want42c:
        print("FAIL: TalecCodice(F3hh 0×12+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3hh 0×12+1×42=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 52 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3hh {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3hh → {want.decode()}")

    # F3hi (PNT-0233 Accettata)
    f3hi_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena54-nome.tale.txt"
    f3hi_bytes = list(f3hi_path.read_bytes())
    a64_f3hi = si.elenco_to_bytes(ic.call("Talec", [f3hi_bytes, len(f3hi_bytes)]))
    if a64_f3hi != want_a64:
        print("FAIL: Talec(exit42-sia-catena54-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena54-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3hi_bytes, len(f3hi_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena54-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena54-nome) ≡ canone 12 byte")
    sia_hi = list(("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_hi, len(sia_hi)])) != want42c:
        print("FAIL: TalecCodice(F3hi lit cinquantaquattresimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3hi lit cinquantaquattresimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 51 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3hi {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3hi → {want.decode()}")

    # F3hj (PNT-0234 Accettata)
    f3hj_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena54-nome.tale.txt"
    f3hj_bytes = list(f3hj_path.read_bytes())
    a64_f3hj = si.elenco_to_bytes(ic.call("Talec", [f3hj_bytes, len(f3hj_bytes)]))
    if a64_f3hj != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena54-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena54-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3hj_bytes, len(f3hj_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena54-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena54-nome) ≡ canone 12 byte")
    sia_hj = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_hj, len(sia_hj)])) != want42c:
        print("FAIL: TalecCodice(F3hj nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3hj nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 51 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3hj {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3hj → {want.decode()}")

    # F3hk (PNT-0235 Accettata)
    f3hk_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena54-nome.tale.txt"
    f3hk_bytes = list(f3hk_path.read_bytes())
    a64_f3hk = si.elenco_to_bytes(ic.call("Talec", [f3hk_bytes, len(f3hk_bytes)]))
    if a64_f3hk != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena54-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena54-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3hk_bytes, len(f3hk_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena54-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena54-nome) ≡ canone 12 byte")
    sia_hk = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_hk, len(sia_hk)])) != want42c:
        print("FAIL: TalecCodice(F3hk nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3hk nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 51 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3hk {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3hk → {want.decode()}")

    # F3hl (PNT-0236 Accettata)
    f3hl_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena55.tale.txt"
    f3hl_bytes = list(f3hl_path.read_bytes())
    a64_f3hl = si.elenco_to_bytes(ic.call("Talec", [f3hl_bytes, len(f3hl_bytes)]))
    if a64_f3hl != want_a64:
        print("FAIL: Talec(exit42-lit-catena55) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena55) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3hl_bytes, len(f3hl_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena55) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena55) ≡ canone 12 byte")
    sia_hl = list(("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 42 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_hl, len(sia_hl)])) != want42c:
        print("FAIL: TalecCodice(F3hl 0×13+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3hl 0×13+1×42=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 53 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3hl {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3hl → {want.decode()}")

    # F3hm (PNT-0237 Accettata)
    f3hm_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena55-nome.tale.txt"
    f3hm_bytes = list(f3hm_path.read_bytes())
    a64_f3hm = si.elenco_to_bytes(ic.call("Talec", [f3hm_bytes, len(f3hm_bytes)]))
    if a64_f3hm != want_a64:
        print("FAIL: Talec(exit42-sia-catena55-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena55-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3hm_bytes, len(f3hm_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena55-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena55-nome) ≡ canone 12 byte")
    sia_hm = list(("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_hm, len(sia_hm)])) != want42c:
        print("FAIL: TalecCodice(F3hm lit cinquantacinquesimo=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3hm lit cinquantacinquesimo=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 52 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3hm {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3hm → {want.decode()}")

    # F3hn (PNT-0238 Accettata)
    f3hn_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena55-nome.tale.txt"
    f3hn_bytes = list(f3hn_path.read_bytes())
    a64_f3hn = si.elenco_to_bytes(ic.call("Talec", [f3hn_bytes, len(f3hn_bytes)]))
    if a64_f3hn != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena55-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena55-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3hn_bytes, len(f3hn_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena55-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena55-nome) ≡ canone 12 byte")
    sia_hn = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_hn, len(sia_hn)])) != want42c:
        print("FAIL: TalecCodice(F3hn nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3hn nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 52 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3hn {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3hn → {want.decode()}")

    # F3ho (PNT-0239 Accettata)
    f3ho_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena55-nome.tale.txt"
    f3ho_bytes = list(f3ho_path.read_bytes())
    a64_f3ho = si.elenco_to_bytes(ic.call("Talec", [f3ho_bytes, len(f3ho_bytes)]))
    if a64_f3ho != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena55-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena55-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ho_bytes, len(f3ho_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena55-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena55-nome) ≡ canone 12 byte")
    sia_ho = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ho, len(sia_ho)])) != want42c:
        print("FAIL: TalecCodice(F3ho nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ho nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 52 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ho {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ho → {want.decode()}")

    # F3hp (PNT-0240 Accettata)
    f3hp_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena56.tale.txt"
    f3hp_bytes = list(f3hp_path.read_bytes())
    a64_f3hp = si.elenco_to_bytes(ic.call("Talec", [f3hp_bytes, len(f3hp_bytes)]))
    if a64_f3hp != want_a64:
        print("FAIL: Talec(exit42-lit-catena56) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena56) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3hp_bytes, len(f3hp_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena56) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena56) ≡ canone 12 byte")
    sia_hp = list(("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 42 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_hp, len(sia_hp)])) != want42c:
        print("FAIL: TalecCodice(F3hp 0×14+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3hp 0×14+1×42=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 54 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3hp {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3hp → {want.decode()}")

    # F3hq (PNT-0241 Accettata)
    f3hq_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena56-nome.tale.txt"
    f3hq_bytes = list(f3hq_path.read_bytes())
    a64_f3hq = si.elenco_to_bytes(ic.call("Talec", [f3hq_bytes, len(f3hq_bytes)]))
    if a64_f3hq != want_a64:
        print("FAIL: Talec(exit42-sia-catena56-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena56-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3hq_bytes, len(f3hq_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena56-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena56-nome) ≡ canone 12 byte")
    sia_hq = list(("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_hq, len(sia_hq)])) != want42c:
        print("FAIL: TalecCodice(F3hq nome a=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3hq nome a=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 53 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3hq {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3hq → {want.decode()}")

    # F3hr (PNT-0242 Accettata)
    f3hr_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena56-nome.tale.txt"
    f3hr_bytes = list(f3hr_path.read_bytes())
    a64_f3hr = si.elenco_to_bytes(ic.call("Talec", [f3hr_bytes, len(f3hr_bytes)]))
    if a64_f3hr != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena56-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena56-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3hr_bytes, len(f3hr_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena56-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena56-nome) ≡ canone 12 byte")
    sia_hr = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_hr, len(sia_hr)])) != want42c:
        print("FAIL: TalecCodice(F3hr nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3hr nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 53 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3hr {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3hr → {want.decode()}")

    # F3hs (PNT-0243 Accettata)
    f3hs_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena56-nome.tale.txt"
    f3hs_bytes = list(f3hs_path.read_bytes())
    a64_f3hs = si.elenco_to_bytes(ic.call("Talec", [f3hs_bytes, len(f3hs_bytes)]))
    if a64_f3hs != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena56-nome) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena56-nome) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3hs_bytes, len(f3hs_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena56-nome) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena56-nome) ≡ canone 12 byte")
    sia_hs = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_hs, len(sia_hs)])) != want42c:
        print("FAIL: TalecCodice(F3hs nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3hs nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 53 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3hs {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3hs → {want.decode()}")

    # F3ht (PNT-0244 Accettata)
    f3ht_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena57.tale.txt"
    f3ht_bytes = list(f3ht_path.read_bytes())
    a64_f3ht = si.elenco_to_bytes(ic.call("Talec", [f3ht_bytes, len(f3ht_bytes)]))
    if a64_f3ht != want_a64:
        print("FAIL: Talec(exit42-lit-catena57) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena57) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ht_bytes, len(f3ht_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena57) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena57) ≡ canone 12 byte")
    sia_ht = list(("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 42 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ht, len(sia_ht)])) != want42c:
        print("FAIL: TalecCodice(F3ht 0×15+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ht 0×15+1×42=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 55 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ht {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ht → {want.decode()}")

    # F3hu (PNT-0245 Accettata)
    f3hu_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena57-nome.tale.txt"
    f3hu_bytes = list(f3hu_path.read_bytes())
    a64_f3hu = si.elenco_to_bytes(ic.call("Talec", [f3hu_bytes, len(f3hu_bytes)]))
    if a64_f3hu != want_a64:
        print("FAIL: Talec(exit42-sia-catena57-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena57-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3hu_bytes, len(f3hu_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena57-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena57-nome.tale.txt) ≡ canone 12 byte")
    sia_f3hu = list(("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3hu, len(sia_f3hu)])) != want42c:
        print("FAIL: TalecCodice(F3hu nome a=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3hu nome a=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 54 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3hu {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3hu → {want.decode()}")

    # F3hv (PNT-0246 Accettata)
    f3hv_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena57-nome.tale.txt"
    f3hv_bytes = list(f3hv_path.read_bytes())
    a64_f3hv = si.elenco_to_bytes(ic.call("Talec", [f3hv_bytes, len(f3hv_bytes)]))
    if a64_f3hv != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena57-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena57-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3hv_bytes, len(f3hv_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena57-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena57-nome.tale.txt) ≡ canone 12 byte")
    sia_f3hv = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3hv, len(sia_f3hv)])) != want42c:
        print("FAIL: TalecCodice(F3hv nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3hv nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 54 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3hv {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3hv → {want.decode()}")

    # F3hw (PNT-0247 Accettata)
    f3hw_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena57-nome.tale.txt"
    f3hw_bytes = list(f3hw_path.read_bytes())
    a64_f3hw = si.elenco_to_bytes(ic.call("Talec", [f3hw_bytes, len(f3hw_bytes)]))
    if a64_f3hw != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena57-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena57-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3hw_bytes, len(f3hw_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena57-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena57-nome.tale.txt) ≡ canone 12 byte")
    sia_f3hw = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3hw, len(sia_f3hw)])) != want42c:
        print("FAIL: TalecCodice(F3hw nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3hw nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 54 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3hw {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3hw → {want.decode()}")

    # F3hx (PNT-0248 Accettata)
    f3hx_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena58.tale.txt"
    f3hx_bytes = list(f3hx_path.read_bytes())
    a64_f3hx = si.elenco_to_bytes(ic.call("Talec", [f3hx_bytes, len(f3hx_bytes)]))
    if a64_f3hx != want_a64:
        print("FAIL: Talec(exit42-lit-catena58) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena58) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3hx_bytes, len(f3hx_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena58) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena58) ≡ canone 12 byte")
    sia_hx = list(("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 42 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_hx, len(sia_hx)])) != want42c:
        print("FAIL: TalecCodice(F3hx 0×16+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3hx 0×16+1×42=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 56 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3hx {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3hx → {want.decode()}")
    # F3hy (PNT-0249 Accettata)
    f3hy_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena58-nome.tale.txt"
    f3hy_bytes = list(f3hy_path.read_bytes())
    a64_f3hy = si.elenco_to_bytes(ic.call("Talec", [f3hy_bytes, len(f3hy_bytes)]))
    if a64_f3hy != want_a64:
        print("FAIL: Talec(exit42-sia-catena58-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena58-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3hy_bytes, len(f3hy_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena58-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena58-nome.tale.txt) ≡ canone 12 byte")
    sia_f3hy = list(("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3hy, len(sia_f3hy)])) != want42c:
        print("FAIL: TalecCodice(F3hy nome a=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3hy nome a=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 55 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3hy {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3hy → {want.decode()}")

    # F3hz (PNT-0250 Accettata)
    f3hz_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena58-nome.tale.txt"
    f3hz_bytes = list(f3hz_path.read_bytes())
    a64_f3hz = si.elenco_to_bytes(ic.call("Talec", [f3hz_bytes, len(f3hz_bytes)]))
    if a64_f3hz != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena58-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena58-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3hz_bytes, len(f3hz_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena58-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena58-nome.tale.txt) ≡ canone 12 byte")
    sia_f3hz = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3hz, len(sia_f3hz)])) != want42c:
        print("FAIL: TalecCodice(F3hz nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3hz nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 55 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3hz {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3hz → {want.decode()}")

    # F3ia (PNT-0251 Accettata)
    f3ia_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena58-nome.tale.txt"
    f3ia_bytes = list(f3ia_path.read_bytes())
    a64_f3ia = si.elenco_to_bytes(ic.call("Talec", [f3ia_bytes, len(f3ia_bytes)]))
    if a64_f3ia != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena58-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena58-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ia_bytes, len(f3ia_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena58-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena58-nome.tale.txt) ≡ canone 12 byte")
    sia_f3ia = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3ia, len(sia_f3ia)])) != want42c:
        print("FAIL: TalecCodice(F3ia nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ia nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 55 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ia {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ia → {want.decode()}")

    # F3ib (PNT-0252 Accettata)
    f3ib_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena59.tale.txt"
    f3ib_bytes = list(f3ib_path.read_bytes())
    a64_f3ib = si.elenco_to_bytes(ic.call("Talec", [f3ib_bytes, len(f3ib_bytes)]))
    if a64_f3ib != want_a64:
        print("FAIL: Talec(exit42-lit-catena59) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena59) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ib_bytes, len(f3ib_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena59) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena59) ≡ canone 12 byte")
    sia_ib = list(("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 42 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ib, len(sia_ib)])) != want42c:
        print("FAIL: TalecCodice(F3ib 0×17+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ib 0×17+1×42=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 57 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ib {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ib → {want.decode()}")
    # F3ic (PNT-0253 Accettata)
    f3ic_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena59-nome.tale.txt"
    f3ic_bytes = list(f3ic_path.read_bytes())
    a64_f3ic = si.elenco_to_bytes(ic.call("Talec", [f3ic_bytes, len(f3ic_bytes)]))
    if a64_f3ic != want_a64:
        print("FAIL: Talec(exit42-sia-catena59-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena59-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ic_bytes, len(f3ic_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena59-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena59-nome.tale.txt) ≡ canone 12 byte")
    sia_f3ic = list(("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3ic, len(sia_f3ic)])) != want42c:
        print("FAIL: TalecCodice(F3ic nome a=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ic nome a=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 56 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ic {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ic → {want.decode()}")

    # F3id (PNT-0254 Accettata)
    f3id_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena59-nome.tale.txt"
    f3id_bytes = list(f3id_path.read_bytes())
    a64_f3id = si.elenco_to_bytes(ic.call("Talec", [f3id_bytes, len(f3id_bytes)]))
    if a64_f3id != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena59-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena59-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3id_bytes, len(f3id_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena59-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena59-nome.tale.txt) ≡ canone 12 byte")
    sia_f3id = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3id, len(sia_f3id)])) != want42c:
        print("FAIL: TalecCodice(F3id nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3id nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 56 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3id {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3id → {want.decode()}")

    # F3ie (PNT-0255 Accettata)
    f3ie_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena59-nome.tale.txt"
    f3ie_bytes = list(f3ie_path.read_bytes())
    a64_f3ie = si.elenco_to_bytes(ic.call("Talec", [f3ie_bytes, len(f3ie_bytes)]))
    if a64_f3ie != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena59-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena59-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ie_bytes, len(f3ie_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena59-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena59-nome.tale.txt) ≡ canone 12 byte")
    sia_f3ie = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3ie, len(sia_f3ie)])) != want42c:
        print("FAIL: TalecCodice(F3ie nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ie nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 56 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ie {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ie → {want.decode()}")

    # F3if (PNT-0256 Accettata)
    f3if_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena60.tale.txt"
    f3if_bytes = list(f3if_path.read_bytes())
    a64_f3if = si.elenco_to_bytes(ic.call("Talec", [f3if_bytes, len(f3if_bytes)]))
    if a64_f3if != want_a64:
        print("FAIL: Talec(exit42-lit-catena60) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena60) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3if_bytes, len(f3if_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena60) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena60) ≡ canone 12 byte")
    sia_if = list(("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 42 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_if, len(sia_if)])) != want42c:
        print("FAIL: TalecCodice(F3if 0×18+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3if 0×18+1×42=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 58 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3if {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3if → {want.decode()}")
    # F3ig (PNT-0257 Accettata)
    f3ig_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena60-nome.tale.txt"
    f3ig_bytes = list(f3ig_path.read_bytes())
    a64_f3ig = si.elenco_to_bytes(ic.call("Talec", [f3ig_bytes, len(f3ig_bytes)]))
    if a64_f3ig != want_a64:
        print("FAIL: Talec(exit42-sia-catena60-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena60-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ig_bytes, len(f3ig_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena60-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena60-nome.tale.txt) ≡ canone 12 byte")
    sia_f3ig = list(("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3ig, len(sia_f3ig)])) != want42c:
        print("FAIL: TalecCodice(F3ig nome a=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ig nome a=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 57 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ig {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ig → {want.decode()}")

    # F3ih (PNT-0258 Accettata)
    f3ih_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena60-nome.tale.txt"
    f3ih_bytes = list(f3ih_path.read_bytes())
    a64_f3ih = si.elenco_to_bytes(ic.call("Talec", [f3ih_bytes, len(f3ih_bytes)]))
    if a64_f3ih != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena60-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena60-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ih_bytes, len(f3ih_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena60-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena60-nome.tale.txt) ≡ canone 12 byte")
    sia_f3ih = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3ih, len(sia_f3ih)])) != want42c:
        print("FAIL: TalecCodice(F3ih nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ih nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 57 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ih {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ih → {want.decode()}")

    # F3ii (PNT-0259 Accettata)
    f3ii_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena60-nome.tale.txt"
    f3ii_bytes = list(f3ii_path.read_bytes())
    a64_f3ii = si.elenco_to_bytes(ic.call("Talec", [f3ii_bytes, len(f3ii_bytes)]))
    if a64_f3ii != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena60-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena60-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ii_bytes, len(f3ii_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena60-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena60-nome.tale.txt) ≡ canone 12 byte")
    sia_f3ii = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3ii, len(sia_f3ii)])) != want42c:
        print("FAIL: TalecCodice(F3ii nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ii nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 57 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ii {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ii → {want.decode()}")

    # F3ij (PNT-0260 Accettata)
    f3ij_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena61.tale.txt"
    f3ij_bytes = list(f3ij_path.read_bytes())
    a64_f3ij = si.elenco_to_bytes(ic.call("Talec", [f3ij_bytes, len(f3ij_bytes)]))
    if a64_f3ij != want_a64:
        print("FAIL: Talec(exit42-lit-catena61) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena61) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ij_bytes, len(f3ij_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena61) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena61) ≡ canone 12 byte")
    sia_ij = list(("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 42 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ij, len(sia_ij)])) != want42c:
        print("FAIL: TalecCodice(F3ij 0×19+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ij 0×19+1×42=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 59 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ij {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ij → {want.decode()}")
    # F3ik (PNT-0261 Accettata)
    f3ik_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena61-nome.tale.txt"
    f3ik_bytes = list(f3ik_path.read_bytes())
    a64_f3ik = si.elenco_to_bytes(ic.call("Talec", [f3ik_bytes, len(f3ik_bytes)]))
    if a64_f3ik != want_a64:
        print("FAIL: Talec(exit42-sia-catena61-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena61-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ik_bytes, len(f3ik_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena61-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena61-nome.tale.txt) ≡ canone 12 byte")
    sia_f3ik = list(("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3ik, len(sia_f3ik)])) != want42c:
        print("FAIL: TalecCodice(F3ik nome a=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ik nome a=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 58 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ik {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ik → {want.decode()}")

    # F3il (PNT-0262 Accettata)
    f3il_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena61-nome.tale.txt"
    f3il_bytes = list(f3il_path.read_bytes())
    a64_f3il = si.elenco_to_bytes(ic.call("Talec", [f3il_bytes, len(f3il_bytes)]))
    if a64_f3il != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena61-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena61-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3il_bytes, len(f3il_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena61-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena61-nome.tale.txt) ≡ canone 12 byte")
    sia_f3il = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3il, len(sia_f3il)])) != want42c:
        print("FAIL: TalecCodice(F3il nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3il nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 58 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3il {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3il → {want.decode()}")

    # F3im (PNT-0263 Accettata)
    f3im_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena61-nome.tale.txt"
    f3im_bytes = list(f3im_path.read_bytes())
    a64_f3im = si.elenco_to_bytes(ic.call("Talec", [f3im_bytes, len(f3im_bytes)]))
    if a64_f3im != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena61-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena61-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3im_bytes, len(f3im_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena61-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena61-nome.tale.txt) ≡ canone 12 byte")
    sia_f3im = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3im, len(sia_f3im)])) != want42c:
        print("FAIL: TalecCodice(F3im nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3im nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 58 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3im {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3im → {want.decode()}")

    # F3in (PNT-0264 Accettata)
    f3in_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena62.tale.txt"
    f3in_bytes = list(f3in_path.read_bytes())
    a64_f3in = si.elenco_to_bytes(ic.call("Talec", [f3in_bytes, len(f3in_bytes)]))
    if a64_f3in != want_a64:
        print("FAIL: Talec(exit42-lit-catena62) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena62) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3in_bytes, len(f3in_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena62) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena62) ≡ canone 12 byte")
    sia_in = list(("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 42 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_in, len(sia_in)])) != want42c:
        print("FAIL: TalecCodice(F3in 0×20+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3in 0×20+1×42=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 60 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3in {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3in → {want.decode()}")
    # F3io (PNT-0265 Accettata)
    f3io_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena62-nome.tale.txt"
    f3io_bytes = list(f3io_path.read_bytes())
    a64_f3io = si.elenco_to_bytes(ic.call("Talec", [f3io_bytes, len(f3io_bytes)]))
    if a64_f3io != want_a64:
        print("FAIL: Talec(exit42-sia-catena62-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena62-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3io_bytes, len(f3io_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena62-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena62-nome.tale.txt) ≡ canone 12 byte")
    sia_f3io = list(("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3io, len(sia_f3io)])) != want42c:
        print("FAIL: TalecCodice(F3io nome a=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3io nome a=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 59 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3io {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3io → {want.decode()}")

    # F3ip (PNT-0266 Accettata)
    f3ip_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena62-nome.tale.txt"
    f3ip_bytes = list(f3ip_path.read_bytes())
    a64_f3ip = si.elenco_to_bytes(ic.call("Talec", [f3ip_bytes, len(f3ip_bytes)]))
    if a64_f3ip != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena62-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena62-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ip_bytes, len(f3ip_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena62-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena62-nome.tale.txt) ≡ canone 12 byte")
    sia_f3ip = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3ip, len(sia_f3ip)])) != want42c:
        print("FAIL: TalecCodice(F3ip nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ip nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 59 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ip {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ip → {want.decode()}")

    # F3iq (PNT-0267 Accettata)
    f3iq_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena62-nome.tale.txt"
    f3iq_bytes = list(f3iq_path.read_bytes())
    a64_f3iq = si.elenco_to_bytes(ic.call("Talec", [f3iq_bytes, len(f3iq_bytes)]))
    if a64_f3iq != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena62-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena62-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3iq_bytes, len(f3iq_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena62-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena62-nome.tale.txt) ≡ canone 12 byte")
    sia_f3iq = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3iq, len(sia_f3iq)])) != want42c:
        print("FAIL: TalecCodice(F3iq nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3iq nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 59 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3iq {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3iq → {want.decode()}")

    # F3ir (PNT-0268 Accettata)
    f3ir_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena63.tale.txt"
    f3ir_bytes = list(f3ir_path.read_bytes())
    a64_f3ir = si.elenco_to_bytes(ic.call("Talec", [f3ir_bytes, len(f3ir_bytes)]))
    if a64_f3ir != want_a64:
        print("FAIL: Talec(exit42-lit-catena63) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena63) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ir_bytes, len(f3ir_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena63) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena63) ≡ canone 12 byte")
    sia_ir = list(("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 42 + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_ir, len(sia_ir)])) != want42c:
        print("FAIL: TalecCodice(F3ir 0×21+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ir 0×21+1×42=42)")
    for raw, want in (
        (
            ("restituisce 200 più 200" + " più 0" * 61 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
        (
            ("restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ir {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ir → {want.decode()}")
    # F3is (PNT-0269 Accettata)
    f3is_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena63-nome.tale.txt"
    f3is_bytes = list(f3is_path.read_bytes())
    a64_f3is = si.elenco_to_bytes(ic.call("Talec", [f3is_bytes, len(f3is_bytes)]))
    if a64_f3is != want_a64:
        print("FAIL: Talec(exit42-sia-catena63-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena63-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3is_bytes, len(f3is_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena63-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena63-nome.tale.txt) ≡ canone 12 byte")
    sia_f3is = list(("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3is, len(sia_f3is)])) != want42c:
        print("FAIL: TalecCodice(F3is nome a=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3is nome a=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 60 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3is {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3is → {want.decode()}")

    # F3it (PNT-0270 Accettata)
    f3it_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena63-nome.tale.txt"
    f3it_bytes = list(f3it_path.read_bytes())
    a64_f3it = si.elenco_to_bytes(ic.call("Talec", [f3it_bytes, len(f3it_bytes)]))
    if a64_f3it != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena63-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena63-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3it_bytes, len(f3it_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena63-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena63-nome.tale.txt) ≡ canone 12 byte")
    sia_f3it = list(("sia a: Intero = 0.\nsia b: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3it, len(sia_f3it)])) != want42c:
        print("FAIL: TalecCodice(F3it nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3it nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 60 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3it {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3it → {want.decode()}")

    # F3iu (PNT-0271 Accettata)
    f3iu_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena63-nome.tale.txt"
    f3iu_bytes = list(f3iu_path.read_bytes())
    a64_f3iu = si.elenco_to_bytes(ic.call("Talec", [f3iu_bytes, len(f3iu_bytes)]))
    if a64_f3iu != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena63-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena63-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3iu_bytes, len(f3iu_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena63-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena63-nome.tale.txt) ≡ canone 12 byte")
    sia_f3iu = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3iu, len(sia_f3iu)])) != want42c:
        print("FAIL: TalecCodice(F3iu nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3iu nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 60 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3iu {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3iu → {want.decode()}")

    # F3iv (PNT-0272 Accettata)
    f3iv_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena64.tale.txt"
    f3iv_bytes = list(f3iv_path.read_bytes())
    a64_f3iv = si.elenco_to_bytes(ic.call("Talec", [f3iv_bytes, len(f3iv_bytes)]))
    if a64_f3iv != want_a64:
        print("FAIL: Talec(exit42-lit-catena64) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena64) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3iv_bytes, len(f3iv_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena64) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena64) ≡ canone 12 byte")
    lit64 = list(("restituisce " + " più ".join(["0"] * 22 + ["1"] * 42) + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [lit64, len(lit64)])) != want42c:
        print("FAIL: TalecCodice(F3iv 0×22+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3iv 0×22+1×42=42)")
    for raw, want in (
        (
            ("restituisce " + " più ".join(["0"] * 22 + ["1"] * 41 + ["a"]) + ".\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
        (
            ("restituisce 200 più 200" + " più 0" * 62 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3iv {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3iv → {want.decode()}")

    # F3iw (PNT-0273 Accettata)
    f3iw_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena64-nome.tale.txt"
    f3iw_bytes = list(f3iw_path.read_bytes())
    a64_f3iw = si.elenco_to_bytes(ic.call("Talec", [f3iw_bytes, len(f3iw_bytes)]))
    if a64_f3iw != want_a64:
        print("FAIL: Talec(exit42-sia-catena64-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena64-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3iw_bytes, len(f3iw_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena64-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena64-nome.tale.txt) ≡ canone 12 byte")
    sia_f3iw = list(("sia a: Intero = 1.\n" + "restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3iw, len(sia_f3iw)])) != want42c:
        print("FAIL: TalecCodice(F3iw nome a=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3iw nome a=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\n" + "restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 61 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3iw {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3iw → {want.decode()}")

    # F3ix (PNT-0274 Accettata)
    f3ix_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena64-nome.tale.txt"
    f3ix_bytes = list(f3ix_path.read_bytes())
    a64_f3ix = si.elenco_to_bytes(ic.call("Talec", [f3ix_bytes, len(f3ix_bytes)]))
    if a64_f3ix != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena64-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena64-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ix_bytes, len(f3ix_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena64-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena64-nome.tale.txt) ≡ canone 12 byte")
    sia_f3ix = list(("sia a: Intero = 0.\nsia b: Intero = 1.\n" + "restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3ix, len(sia_f3ix)])) != want42c:
        print("FAIL: TalecCodice(F3ix nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ix nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\n" + "restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 61 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ix {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ix → {want.decode()}")

    # F3iy (PNT-0275 Accettata)
    f3iy_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena64-nome.tale.txt"
    f3iy_bytes = list(f3iy_path.read_bytes())
    a64_f3iy = si.elenco_to_bytes(ic.call("Talec", [f3iy_bytes, len(f3iy_bytes)]))
    if a64_f3iy != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena64-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena64-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3iy_bytes, len(f3iy_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena64-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena64-nome.tale.txt) ≡ canone 12 byte")
    sia_f3iy = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\n" + "restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3iy, len(sia_f3iy)])) != want42c:
        print("FAIL: TalecCodice(F3iy nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3iy nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\n" + "restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 61 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3iy {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3iy → {want.decode()}")

    # F3iz (PNT-0276 Accettata)
    f3iz_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena65.tale.txt"
    f3iz_bytes = list(f3iz_path.read_bytes())
    a64_f3iz = si.elenco_to_bytes(ic.call("Talec", [f3iz_bytes, len(f3iz_bytes)]))
    if a64_f3iz != want_a64:
        print("FAIL: Talec(exit42-lit-catena65) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena65) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3iz_bytes, len(f3iz_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena65) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena65) ≡ canone 12 byte")
    lit65 = list(("restituisce " + " più ".join(["0"] * 23 + ["1"] * 42) + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [lit65, len(lit65)])) != want42c:
        print("FAIL: TalecCodice(F3iz 0×23+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3iz 0×23+1×42=42)")
    for raw, want in (
        (
            ("restituisce " + " più ".join(["0"] * 23 + ["1"] * 41 + ["a"]) + ".\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
        (
            ("restituisce 200 più 200" + " più 0" * 63 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3iz {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3iz → {want.decode()}")

    # F3ja (PNT-0277 Accettata)
    f3ja_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena65-nome.tale.txt"
    f3ja_bytes = list(f3ja_path.read_bytes())
    a64_f3ja = si.elenco_to_bytes(ic.call("Talec", [f3ja_bytes, len(f3ja_bytes)]))
    if a64_f3ja != want_a64:
        print("FAIL: Talec(exit42-sia-catena65-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena65-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ja_bytes, len(f3ja_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena65-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena65-nome.tale.txt) ≡ canone 12 byte")
    sia_f3ja = list(("sia a: Intero = 1.\n" + "restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3ja, len(sia_f3ja)])) != want42c:
        print("FAIL: TalecCodice(F3ja nome a=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ja nome a=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\n" + "restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 62 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ja {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ja → {want.decode()}")

    # F3jb (PNT-0278 Accettata)
    f3jb_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena65-nome.tale.txt"
    f3jb_bytes = list(f3jb_path.read_bytes())
    a64_f3jb = si.elenco_to_bytes(ic.call("Talec", [f3jb_bytes, len(f3jb_bytes)]))
    if a64_f3jb != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena65-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena65-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3jb_bytes, len(f3jb_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena65-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena65-nome.tale.txt) ≡ canone 12 byte")
    sia_f3jb = list(("sia a: Intero = 0.\nsia b: Intero = 1.\n" + "restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3jb, len(sia_f3jb)])) != want42c:
        print("FAIL: TalecCodice(F3jb nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3jb nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\n" + "restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 62 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3jb {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3jb → {want.decode()}")

    # F3jc (PNT-0279 Accettata)
    f3jc_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena65-nome.tale.txt"
    f3jc_bytes = list(f3jc_path.read_bytes())
    a64_f3jc = si.elenco_to_bytes(ic.call("Talec", [f3jc_bytes, len(f3jc_bytes)]))
    if a64_f3jc != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena65-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena65-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3jc_bytes, len(f3jc_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena65-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena65-nome.tale.txt) ≡ canone 12 byte")
    sia_f3jc = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\n" + "restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3jc, len(sia_f3jc)])) != want42c:
        print("FAIL: TalecCodice(F3jc nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3jc nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\n" + "restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 62 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3jc {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3jc → {want.decode()}")

    # F3jd (PNT-0280 Accettata)
    f3jd_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena66.tale.txt"
    f3jd_bytes = list(f3jd_path.read_bytes())
    a64_f3jd = si.elenco_to_bytes(ic.call("Talec", [f3jd_bytes, len(f3jd_bytes)]))
    if a64_f3jd != want_a64:
        print("FAIL: Talec(exit42-lit-catena66) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena66) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3jd_bytes, len(f3jd_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena66) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena66) ≡ canone 12 byte")
    lit66 = list(("restituisce " + " più ".join(["0"] * 24 + ["1"] * 42) + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [lit66, len(lit66)])) != want42c:
        print("FAIL: TalecCodice(F3jd 0×24+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3jd 0×24+1×42=42)")
    for raw, want in (
        (
            ("restituisce " + " più ".join(["0"] * 24 + ["1"] * 41 + ["a"]) + ".\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
        (
            ("restituisce 200 più 200" + " più 0" * 64 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3jd {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3jd → {want.decode()}")

    # F3je (PNT-0281 Accettata)
    f3je_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena66-nome.tale.txt"
    f3je_bytes = list(f3je_path.read_bytes())
    a64_f3je = si.elenco_to_bytes(ic.call("Talec", [f3je_bytes, len(f3je_bytes)]))
    if a64_f3je != want_a64:
        print("FAIL: Talec(exit42-sia-catena66-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena66-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3je_bytes, len(f3je_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena66-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena66-nome.tale.txt) ≡ canone 12 byte")
    sia_f3je = list(("sia a: Intero = 1.\n" + "restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3je, len(sia_f3je)])) != want42c:
        print("FAIL: TalecCodice(F3je nome a=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3je nome a=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\n" + "restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 63 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3je {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3je → {want.decode()}")

    # F3jf (PNT-0282 Accettata)
    f3jf_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena66-nome.tale.txt"
    f3jf_bytes = list(f3jf_path.read_bytes())
    a64_f3jf = si.elenco_to_bytes(ic.call("Talec", [f3jf_bytes, len(f3jf_bytes)]))
    if a64_f3jf != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena66-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena66-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3jf_bytes, len(f3jf_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena66-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena66-nome.tale.txt) ≡ canone 12 byte")
    sia_f3jf = list(("sia a: Intero = 0.\nsia b: Intero = 1.\n" + "restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3jf, len(sia_f3jf)])) != want42c:
        print("FAIL: TalecCodice(F3jf nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3jf nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\n" + "restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 63 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3jf {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3jf → {want.decode()}")

    # F3jg (PNT-0283 Accettata)
    f3jg_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena66-nome.tale.txt"
    f3jg_bytes = list(f3jg_path.read_bytes())
    a64_f3jg = si.elenco_to_bytes(ic.call("Talec", [f3jg_bytes, len(f3jg_bytes)]))
    if a64_f3jg != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena66-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena66-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3jg_bytes, len(f3jg_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena66-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena66-nome.tale.txt) ≡ canone 12 byte")
    sia_f3jg = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\n" + "restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3jg, len(sia_f3jg)])) != want42c:
        print("FAIL: TalecCodice(F3jg nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3jg nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\n" + "restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 63 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3jg {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3jg → {want.decode()}")

    # F3jh (PNT-0284 Accettata)
    f3jh_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena67.tale.txt"
    f3jh_bytes = list(f3jh_path.read_bytes())
    a64_f3jh = si.elenco_to_bytes(ic.call("Talec", [f3jh_bytes, len(f3jh_bytes)]))
    if a64_f3jh != want_a64:
        print("FAIL: Talec(exit42-lit-catena67) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena67) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3jh_bytes, len(f3jh_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena67) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena67) ≡ canone 12 byte")
    lit67 = list(("restituisce " + " più ".join(["0"] * 25 + ["1"] * 42) + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [lit67, len(lit67)])) != want42c:
        print("FAIL: TalecCodice(F3jh 0×25+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3jh 0×25+1×42=42)")
    for raw, want in (
        (
            ("restituisce " + " più ".join(["0"] * 25 + ["1"] * 41 + ["a"]) + ".\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
        (
            ("restituisce 200 più 200" + " più 0" * 65 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3jh {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3jh → {want.decode()}")

    # F3ji (PNT-0285 Accettata)
    f3ji_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena67-nome.tale.txt"
    f3ji_bytes = list(f3ji_path.read_bytes())
    a64_f3ji = si.elenco_to_bytes(ic.call("Talec", [f3ji_bytes, len(f3ji_bytes)]))
    if a64_f3ji != want_a64:
        print("FAIL: Talec(exit42-sia-catena67-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena67-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ji_bytes, len(f3ji_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena67-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena67-nome.tale.txt) ≡ canone 12 byte")
    sia_f3ji = list(("sia a: Intero = 1.\n" + "restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3ji, len(sia_f3ji)])) != want42c:
        print("FAIL: TalecCodice(F3ji nome a=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ji nome a=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\n" + "restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 64 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ji {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ji → {want.decode()}")

    # F3jj (PNT-0286 Accettata)
    f3jj_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena67-nome.tale.txt"
    f3jj_bytes = list(f3jj_path.read_bytes())
    a64_f3jj = si.elenco_to_bytes(ic.call("Talec", [f3jj_bytes, len(f3jj_bytes)]))
    if a64_f3jj != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena67-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena67-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3jj_bytes, len(f3jj_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena67-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena67-nome.tale.txt) ≡ canone 12 byte")
    sia_f3jj = list(("sia a: Intero = 0.\nsia b: Intero = 1.\n" + "restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più b.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3jj, len(sia_f3jj)])) != want42c:
        print("FAIL: TalecCodice(F3jj nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3jj nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\n" + "restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 64 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3jj {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3jj → {want.decode()}")

    # F3jk (PNT-0287 Accettata)
    f3jk_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena67-nome.tale.txt"
    f3jk_bytes = list(f3jk_path.read_bytes())
    a64_f3jk = si.elenco_to_bytes(ic.call("Talec", [f3jk_bytes, len(f3jk_bytes)]))
    if a64_f3jk != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena67-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena67-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3jk_bytes, len(f3jk_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena67-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena67-nome.tale.txt) ≡ canone 12 byte")
    sia_f3jk = list(("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 1.\n" + "restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più c.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [sia_f3jk, len(sia_f3jk)])) != want42c:
        print("FAIL: TalecCodice(F3jk nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3jk nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\n" + "restituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0" + " più 1" * 41 + " più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 0.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200" + " più 0" * 64 + " più a.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3jk {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3jk → {want.decode()}")

    # F3jl (PNT-0288 Accettata)
    f3jl_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena68.tale.txt"
    f3jl_bytes = list(f3jl_path.read_bytes())
    a64_f3jl = si.elenco_to_bytes(ic.call("Talec", [f3jl_bytes, len(f3jl_bytes)]))
    if a64_f3jl != want_a64:
        print("FAIL: Talec(exit42-lit-catena68) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena68) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3jl_bytes, len(f3jl_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena68) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena68) ≡ canone 12 byte")
    lit68 = list(("restituisce " + " più ".join(["0"] * 26 + ["1"] * 42) + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [lit68, len(lit68)])) != want42c:
        print("FAIL: TalecCodice(F3jl 0×26+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3jl 0×26+1×42=42)")
    for raw, want in (
        (
            ("restituisce " + " più ".join(["0"] * 26 + ["1"] * 41 + ["a"]) + ".\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
        (
            ("restituisce 200 più 200" + " più 0" * 66 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3jl {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3jl → {want.decode()}")

    # F3jm (PNT-0289 Accettata)
    f3jm_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena68-nome.tale.txt"
    f3jm_bytes = list(f3jm_path.read_bytes())
    a64_f3jm = si.elenco_to_bytes(ic.call("Talec", [f3jm_bytes, len(f3jm_bytes)]))
    if a64_f3jm != want_a64:
        print("FAIL: Talec(exit42-sia-catena68-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena68-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3jm_bytes, len(f3jm_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena68-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena68-nome.tale.txt) ≡ canone 12 byte")
    nome_f3jm = list(("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [nome_f3jm, len(nome_f3jm)])) != want42c:
        print("FAIL: TalecCodice(F3jm nome a=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3jm nome a=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 1.\nrestituisce 200 più 200 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3jm {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3jm → {want.decode()}")

    # F3jn (PNT-0290 Accettata)
    f3jn_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena68-nome.tale.txt"
    f3jn_bytes = list(f3jn_path.read_bytes())
    a64_f3jn = si.elenco_to_bytes(ic.call("Talec", [f3jn_bytes, len(f3jn_bytes)]))
    if a64_f3jn != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena68-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena68-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3jn_bytes, len(f3jn_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena68-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena68-nome.tale.txt) ≡ canone 12 byte")
    nome_f3jn = list(("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [nome_f3jn, len(nome_f3jn)])) != want42c:
        print("FAIL: TalecCodice(F3jn nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3jn nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 200 più 200 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3jn {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3jn → {want.decode()}")

    # F3jo (PNT-0291 Accettata)
    f3jo_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena68-nome.tale.txt"
    f3jo_bytes = list(f3jo_path.read_bytes())
    a64_f3jo = si.elenco_to_bytes(ic.call("Talec", [f3jo_bytes, len(f3jo_bytes)]))
    if a64_f3jo != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena68-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena68-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3jo_bytes, len(f3jo_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena68-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena68-nome.tale.txt) ≡ canone 12 byte")
    nome_f3jo = list(("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [nome_f3jo, len(nome_f3jo)])) != want42c:
        print("FAIL: TalecCodice(F3jo nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3jo nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3jo {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3jo → {want.decode()}")

    # F3jp (PNT-0292 Accettata)
    f3jp_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena69.tale.txt"
    f3jp_bytes = list(f3jp_path.read_bytes())
    a64_f3jp = si.elenco_to_bytes(ic.call("Talec", [f3jp_bytes, len(f3jp_bytes)]))
    if a64_f3jp != want_a64:
        print("FAIL: Talec(exit42-lit-catena69) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena69) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3jp_bytes, len(f3jp_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena69) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena69) ≡ canone 12 byte")
    lit69 = list(("restituisce " + " più ".join(["0"] * 27 + ["1"] * 42) + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [lit69, len(lit69)])) != want42c:
        print("FAIL: TalecCodice(F3jp 0×27+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3jp 0×27+1×42=42)")
    for raw, want in (
        (
            ("restituisce " + " più ".join(["0"] * 27 + ["1"] * 41 + ["a"]) + ".\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
        (
            ("restituisce 200 più 200" + " più 0" * 67 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3jp {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3jp → {want.decode()}")

    # F3jq (PNT-0293 Accettata)
    f3jq_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena69-nome.tale.txt"
    f3jq_bytes = list(f3jq_path.read_bytes())
    a64_f3jq = si.elenco_to_bytes(ic.call("Talec", [f3jq_bytes, len(f3jq_bytes)]))
    if a64_f3jq != want_a64:
        print("FAIL: Talec(exit42-sia-catena69-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena69-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3jq_bytes, len(f3jq_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena69-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena69-nome.tale.txt) ≡ canone 12 byte")
    nome_f3jq = list(("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [nome_f3jq, len(nome_f3jq)])) != want42c:
        print("FAIL: TalecCodice(F3jq nome a=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3jq nome a=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 1.\nrestituisce 200 più 200 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3jq {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3jq → {want.decode()}")

    # F3jr (PNT-0294 Accettata)
    f3jr_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena69-nome.tale.txt"
    f3jr_bytes = list(f3jr_path.read_bytes())
    a64_f3jr = si.elenco_to_bytes(ic.call("Talec", [f3jr_bytes, len(f3jr_bytes)]))
    if a64_f3jr != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena69-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena69-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3jr_bytes, len(f3jr_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena69-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena69-nome.tale.txt) ≡ canone 12 byte")
    nome_f3jr = list(("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [nome_f3jr, len(nome_f3jr)])) != want42c:
        print("FAIL: TalecCodice(F3jr nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3jr nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 200 più 200 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3jr {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3jr → {want.decode()}")

    # F3js (PNT-0295 Accettata)
    f3js_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena69-nome.tale.txt"
    f3js_bytes = list(f3js_path.read_bytes())
    a64_f3js = si.elenco_to_bytes(ic.call("Talec", [f3js_bytes, len(f3js_bytes)]))
    if a64_f3js != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena69-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena69-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3js_bytes, len(f3js_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena69-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena69-nome.tale.txt) ≡ canone 12 byte")
    nome_f3js = list(("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [nome_f3js, len(nome_f3js)])) != want42c:
        print("FAIL: TalecCodice(F3js nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3js nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3js {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3js → {want.decode()}")

    # F3jt (PNT-0296 Accettata)
    f3jt_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena70.tale.txt"
    f3jt_bytes = list(f3jt_path.read_bytes())
    a64_f3jt = si.elenco_to_bytes(ic.call("Talec", [f3jt_bytes, len(f3jt_bytes)]))
    if a64_f3jt != want_a64:
        print("FAIL: Talec(exit42-lit-catena70) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena70) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3jt_bytes, len(f3jt_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena70) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena70) ≡ canone 12 byte")
    lit70 = list(("restituisce " + " più ".join(["0"] * 28 + ["1"] * 42) + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [lit70, len(lit70)])) != want42c:
        print("FAIL: TalecCodice(F3jt 0×28+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3jt 0×28+1×42=42)")
    for raw, want in (
        (
            ("restituisce " + " più ".join(["0"] * 28 + ["1"] * 41 + ["a"]) + ".\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
        (
            ("restituisce 200 più 200" + " più 0" * 68 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3jt {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3jt → {want.decode()}")

    # F3ju (PNT-0297 Accettata)
    f3ju_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena70-nome.tale.txt"
    f3ju_bytes = list(f3ju_path.read_bytes())
    a64_f3ju = si.elenco_to_bytes(ic.call("Talec", [f3ju_bytes, len(f3ju_bytes)]))
    if a64_f3ju != want_a64:
        print("FAIL: Talec(exit42-sia-catena70-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena70-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ju_bytes, len(f3ju_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena70-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena70-nome.tale.txt) ≡ canone 12 byte")
    nome_f3ju = list(("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [nome_f3ju, len(nome_f3ju)])) != want42c:
        print("FAIL: TalecCodice(F3ju nome a=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ju nome a=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 1.\nrestituisce 200 più 200 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ju {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ju → {want.decode()}")

    # F3jv (PNT-0298 Accettata)
    f3jv_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena70-nome.tale.txt"
    f3jv_bytes = list(f3jv_path.read_bytes())
    a64_f3jv = si.elenco_to_bytes(ic.call("Talec", [f3jv_bytes, len(f3jv_bytes)]))
    if a64_f3jv != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena70-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena70-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3jv_bytes, len(f3jv_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena70-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena70-nome.tale.txt) ≡ canone 12 byte")
    nome_f3jv = list(("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [nome_f3jv, len(nome_f3jv)])) != want42c:
        print("FAIL: TalecCodice(F3jv nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3jv nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 200 più 200 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3jv {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3jv → {want.decode()}")

    # F3jw (PNT-0299 Accettata)
    f3jw_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena70-nome.tale.txt"
    f3jw_bytes = list(f3jw_path.read_bytes())
    a64_f3jw = si.elenco_to_bytes(ic.call("Talec", [f3jw_bytes, len(f3jw_bytes)]))
    if a64_f3jw != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena70-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena70-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3jw_bytes, len(f3jw_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena70-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena70-nome.tale.txt) ≡ canone 12 byte")
    nome_f3jw = list(("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [nome_f3jw, len(nome_f3jw)])) != want42c:
        print("FAIL: TalecCodice(F3jw nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3jw nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3jw {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3jw → {want.decode()}")

    # F3jx (PNT-0300 Accettata)
    f3jx_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena71.tale.txt"
    f3jx_bytes = list(f3jx_path.read_bytes())
    a64_f3jx = si.elenco_to_bytes(ic.call("Talec", [f3jx_bytes, len(f3jx_bytes)]))
    if a64_f3jx != want_a64:
        print("FAIL: Talec(exit42-lit-catena71) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena71) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3jx_bytes, len(f3jx_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena71) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena71) ≡ canone 12 byte")
    lit71 = list(("restituisce " + " più ".join(["0"] * 29 + ["1"] * 42) + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [lit71, len(lit71)])) != want42c:
        print("FAIL: TalecCodice(F3jx 0×29+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3jx 0×29+1×42=42)")
    for raw, want in (
        (
            ("restituisce " + " più ".join(["0"] * 29 + ["1"] * 41 + ["a"]) + ".\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
        (
            ("restituisce 200 più 200" + " più 0" * 69 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3jx {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3jx → {want.decode()}")

    # F3jy (PNT-0301 Accettata)
    f3jy_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena71-nome.tale.txt"
    f3jy_bytes = list(f3jy_path.read_bytes())
    a64_f3jy = si.elenco_to_bytes(ic.call("Talec", [f3jy_bytes, len(f3jy_bytes)]))
    if a64_f3jy != want_a64:
        print("FAIL: Talec(exit42-sia-catena71-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena71-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3jy_bytes, len(f3jy_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena71-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena71-nome.tale.txt) ≡ canone 12 byte")
    nome_f3jy = list(("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [nome_f3jy, len(nome_f3jy)])) != want42c:
        print("FAIL: TalecCodice(F3jy nome a=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3jy nome a=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 1.\nrestituisce 200 più 200 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3jy {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3jy → {want.decode()}")

    # F3jz (PNT-0302 Accettata)
    f3jz_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena71-nome.tale.txt"
    f3jz_bytes = list(f3jz_path.read_bytes())
    a64_f3jz = si.elenco_to_bytes(ic.call("Talec", [f3jz_bytes, len(f3jz_bytes)]))
    if a64_f3jz != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena71-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena71-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3jz_bytes, len(f3jz_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena71-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena71-nome.tale.txt) ≡ canone 12 byte")
    nome_f3jz = list(("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [nome_f3jz, len(nome_f3jz)])) != want42c:
        print("FAIL: TalecCodice(F3jz nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3jz nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 200 più 200 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3jz {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3jz → {want.decode()}")

    # F3ka (PNT-0303 Accettata)
    f3ka_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena71-nome.tale.txt"
    f3ka_bytes = list(f3ka_path.read_bytes())
    a64_f3ka = si.elenco_to_bytes(ic.call("Talec", [f3ka_bytes, len(f3ka_bytes)]))
    if a64_f3ka != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena71-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena71-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ka_bytes, len(f3ka_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena71-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena71-nome.tale.txt) ≡ canone 12 byte")
    nome_f3ka = list(("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [nome_f3ka, len(nome_f3ka)])) != want42c:
        print("FAIL: TalecCodice(F3ka nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ka nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ka {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ka → {want.decode()}")

    # F3kb (PNT-0304 Accettata)
    f3kb_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena72.tale.txt"
    f3kb_bytes = list(f3kb_path.read_bytes())
    a64_f3kb = si.elenco_to_bytes(ic.call("Talec", [f3kb_bytes, len(f3kb_bytes)]))
    if a64_f3kb != want_a64:
        print("FAIL: Talec(exit42-lit-catena72) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena72) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3kb_bytes, len(f3kb_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena72) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena72) ≡ canone 12 byte")
    lit72 = list(("restituisce " + " più ".join(["0"] * 30 + ["1"] * 42) + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [lit72, len(lit72)])) != want42c:
        print("FAIL: TalecCodice(F3kb 0×30+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3kb 0×30+1×42=42)")
    for raw, want in (
        (
            ("restituisce " + " più ".join(["0"] * 30 + ["1"] * 41 + ["a"]) + ".\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
        (
            ("restituisce 200 più 200" + " più 0" * 70 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3kb {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3kb → {want.decode()}")

    # F3kc (PNT-0305 Accettata)
    f3kc_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena72-nome.tale.txt"
    f3kc_bytes = list(f3kc_path.read_bytes())
    a64_f3kc = si.elenco_to_bytes(ic.call("Talec", [f3kc_bytes, len(f3kc_bytes)]))
    if a64_f3kc != want_a64:
        print("FAIL: Talec(exit42-sia-catena72-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena72-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3kc_bytes, len(f3kc_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena72-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena72-nome.tale.txt) ≡ canone 12 byte")
    nome_f3kc = list(("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [nome_f3kc, len(nome_f3kc)])) != want42c:
        print("FAIL: TalecCodice(F3kc nome a=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3kc nome a=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 1.\nrestituisce 200 più 200 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3kc {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3kc → {want.decode()}")

    # F3kd (PNT-0306 Accettata)
    f3kd_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena72-nome.tale.txt"
    f3kd_bytes = list(f3kd_path.read_bytes())
    a64_f3kd = si.elenco_to_bytes(ic.call("Talec", [f3kd_bytes, len(f3kd_bytes)]))
    if a64_f3kd != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena72-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena72-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3kd_bytes, len(f3kd_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena72-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena72-nome.tale.txt) ≡ canone 12 byte")
    nome_f3kd = list(("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [nome_f3kd, len(nome_f3kd)])) != want42c:
        print("FAIL: TalecCodice(F3kd nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3kd nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 200 più 200 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3kd {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3kd → {want.decode()}")

    # F3ke (PNT-0307 Accettata)
    f3ke_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena72-nome.tale.txt"
    f3ke_bytes = list(f3ke_path.read_bytes())
    a64_f3ke = si.elenco_to_bytes(ic.call("Talec", [f3ke_bytes, len(f3ke_bytes)]))
    if a64_f3ke != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena72-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena72-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ke_bytes, len(f3ke_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena72-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena72-nome.tale.txt) ≡ canone 12 byte")
    nome_f3ke = list(("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [nome_f3ke, len(nome_f3ke)])) != want42c:
        print("FAIL: TalecCodice(F3ke nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ke nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ke {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ke → {want.decode()}")

    # F3kf (PNT-0308 Accettata)
    f3kf_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena73.tale.txt"
    f3kf_bytes = list(f3kf_path.read_bytes())
    a64_f3kf = si.elenco_to_bytes(ic.call("Talec", [f3kf_bytes, len(f3kf_bytes)]))
    if a64_f3kf != want_a64:
        print("FAIL: Talec(exit42-lit-catena73) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena73) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3kf_bytes, len(f3kf_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena73) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena73) ≡ canone 12 byte")
    lit73 = list(("restituisce " + " più ".join(["0"] * 31 + ["1"] * 42) + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [lit73, len(lit73)])) != want42c:
        print("FAIL: TalecCodice(F3kf 0×31+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3kf 0×31+1×42=42)")
    for raw, want in (
        (
            ("restituisce " + " più ".join(["0"] * 31 + ["1"] * 41 + ["a"]) + ".\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
        (
            ("restituisce 200 più 200" + " più 0" * 71 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3kf {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3kf → {want.decode()}")

    # F3kg (PNT-0309 Accettata)
    f3kg_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena73-nome.tale.txt"
    f3kg_bytes = list(f3kg_path.read_bytes())
    a64_f3kg = si.elenco_to_bytes(ic.call("Talec", [f3kg_bytes, len(f3kg_bytes)]))
    if a64_f3kg != want_a64:
        print("FAIL: Talec(exit42-sia-catena73-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena73-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3kg_bytes, len(f3kg_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena73-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena73-nome.tale.txt) ≡ canone 12 byte")
    nome_f3kg = list(("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [nome_f3kg, len(nome_f3kg)])) != want42c:
        print("FAIL: TalecCodice(F3kg nome a=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3kg nome a=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 1.\nrestituisce 200 più 200 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3kg {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3kg → {want.decode()}")

    # F3kh (PNT-0310 Accettata)
    f3kh_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena73-nome.tale.txt"
    f3kh_bytes = list(f3kh_path.read_bytes())
    a64_f3kh = si.elenco_to_bytes(ic.call("Talec", [f3kh_bytes, len(f3kh_bytes)]))
    if a64_f3kh != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena73-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena73-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3kh_bytes, len(f3kh_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena73-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena73-nome.tale.txt) ≡ canone 12 byte")
    nome_f3kh = list(("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [nome_f3kh, len(nome_f3kh)])) != want42c:
        print("FAIL: TalecCodice(F3kh nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3kh nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 200 più 200 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3kh {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3kh → {want.decode()}")

    # F3ki (PNT-0311 Accettata)
    f3ki_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena73-nome.tale.txt"
    f3ki_bytes = list(f3ki_path.read_bytes())
    a64_f3ki = si.elenco_to_bytes(ic.call("Talec", [f3ki_bytes, len(f3ki_bytes)]))
    if a64_f3ki != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena73-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena73-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3ki_bytes, len(f3ki_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena73-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena73-nome.tale.txt) ≡ canone 12 byte")
    nome_f3ki = list(("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [nome_f3ki, len(nome_f3ki)])) != want42c:
        print("FAIL: TalecCodice(F3ki nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3ki nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3ki {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3ki → {want.decode()}")

    # F3kj (PNT-0312 Accettata)
    f3kj_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-lit-catena74.tale.txt"
    f3kj_bytes = list(f3kj_path.read_bytes())
    a64_f3kj = si.elenco_to_bytes(ic.call("Talec", [f3kj_bytes, len(f3kj_bytes)]))
    if a64_f3kj != want_a64:
        print("FAIL: Talec(exit42-lit-catena74) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-lit-catena74) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3kj_bytes, len(f3kj_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-lit-catena74) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-lit-catena74) ≡ canone 12 byte")
    lit74 = list(("restituisce " + " più ".join(["0"] * 32 + ["1"] * 42) + ".").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [lit74, len(lit74)])) != want42c:
        print("FAIL: TalecCodice(F3kj 0×32+1×42=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3kj 0×32+1×42=42)")
    for raw, want in (
        (
            ("restituisce " + " più ".join(["0"] * 32 + ["1"] * 41 + ["a"]) + ".\n").encode(),
            b"TALE-E-TALEC-SINTASSI-002",
        ),
        (
            ("restituisce 200 più 200" + " più 0" * 72 + ".\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3kj {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3kj → {want.decode()}")

    # F3kk (PNT-0313 Accettata)
    f3kk_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-sia-catena74-nome.tale.txt"
    f3kk_bytes = list(f3kk_path.read_bytes())
    a64_f3kk = si.elenco_to_bytes(ic.call("Talec", [f3kk_bytes, len(f3kk_bytes)]))
    if a64_f3kk != want_a64:
        print("FAIL: Talec(exit42-sia-catena74-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-sia-catena74-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3kk_bytes, len(f3kk_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-sia-catena74-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-sia-catena74-nome.tale.txt) ≡ canone 12 byte")
    nome_f3kk = list(("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [nome_f3kk, len(nome_f3kk)])) != want42c:
        print("FAIL: TalecCodice(F3kk nome a=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3kk nome a=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 1.\nrestituisce 200 più 200 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3kk {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3kk → {want.decode()}")

    # F3kl (PNT-0314 Accettata)
    f3kl_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-due-sia-catena74-nome.tale.txt"
    f3kl_bytes = list(f3kl_path.read_bytes())
    a64_f3kl = si.elenco_to_bytes(ic.call("Talec", [f3kl_bytes, len(f3kl_bytes)]))
    if a64_f3kl != want_a64:
        print("FAIL: Talec(exit42-due-sia-catena74-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-due-sia-catena74-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3kl_bytes, len(f3kl_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-due-sia-catena74-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-due-sia-catena74-nome.tale.txt) ≡ canone 12 byte")
    nome_f3kl = list(("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [nome_f3kl, len(nome_f3kl)])) != want42c:
        print("FAIL: TalecCodice(F3kl nome b=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3kl nome b=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nrestituisce 200 più 200 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3kl {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3kl → {want.decode()}")

    # F3km (PNT-0315 Accettata)
    f3km_path = ROOT / "docs" / "normativa" / "vettori" / "exit42-tre-sia-catena74-nome.tale.txt"
    f3km_bytes = list(f3km_path.read_bytes())
    a64_f3km = si.elenco_to_bytes(ic.call("Talec", [f3km_bytes, len(f3km_bytes)]))
    if a64_f3km != want_a64:
        print("FAIL: Talec(exit42-tre-sia-catena74-nome.tale.txt) ≠ exit42.a64.txt", file=sys.stderr)
        err = 1
    else:
        print("OK  Talec(exit42-tre-sia-catena74-nome.tale.txt) ≡ exit42.a64.txt")
    if si.elenco_to_bytes(ic.call("TalecCodice", [f3km_bytes, len(f3km_bytes)])) != want42c:
        print("FAIL: TalecCodice(exit42-tre-sia-catena74-nome.tale.txt) ≠ canone 12 byte", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(exit42-tre-sia-catena74-nome.tale.txt) ≡ canone 12 byte")
    nome_f3km = list(("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più a.").encode())
    if si.elenco_to_bytes(ic.call("TalecCodice", [nome_f3km, len(nome_f3km)])) != want42c:
        print("FAIL: TalecCodice(F3km nome c=42)", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecCodice(F3km nome c=42)")
    for raw, want in (
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più 1 più z.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-002",
        ),
        (
            ("sia a: Intero = 1.\nsia b: Intero = 0.\nsia c: Intero = 0.\nrestituisce 200 più 200 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0 più 0.\n").encode(),
            b"TALE-E-TALEC-SEMANTICA-001",
        ),
    ):
        got = si.elenco_to_bytes(ic.call("DiagnosticaTale", [list(raw), len(raw)]))
        if got != want:
            print(f"FAIL: DiagnosticaTale F3km {raw!r} → {got!r}", file=sys.stderr)
            err = 1
        else:
            print(f"OK  DiagnosticaTale F3km → {want.decode()}")

    # F2b-4: TalecTalo + CRC-32
    talo42 = si.elenco_to_bytes(
        ic.call("TalecTalo", [list(b"restituisce 42."), 15])
    )
    if talo42 != want_talo:
        print("FAIL: TalecTalo(42) ≠ exit42.talo.bin", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecTalo(42) ≡ exit42.talo.bin")

    talo0 = si.elenco_to_bytes(ic.call("TalecTalo", [list(b"restituisce 0."), 14]))
    if len(talo0) != 177 or talo0 == want_talo:
        print("FAIL: TalecTalo(0) atteso TALO 177 ≠ canone 42", file=sys.stderr)
        err = 1
    else:
        az = bytearray(talo0)
        imprint = int.from_bytes(talo0[24:28], "little")
        az[24:32] = b"\0" * 8
        if imprint != (binascii.crc32(bytes(az)) & 0xFFFFFFFF):
            print("FAIL: TalecTalo(0) impronta CRC", file=sys.stderr)
            err = 1
        else:
            print("OK  TalecTalo(0) TALO 177 con CRC valida")

    # --- Catena Taleas (testo A64) ---
    prog_a = si.load_seed(TALEAS)
    ia = si.Interpreter(prog_a)
    talo = si.elenco_to_bytes(ia.call("Taleas", [list(a64_out)]))
    if talo != want_talo:
        print("FAIL: Taleas(Talec(…)) ≠ exit42.talo.bin", file=sys.stderr)
        err = 1
    else:
        print("OK  Taleas(Talec(…)) ≡ exit42.talo.bin")

    # --- Catena Taleld ---
    prog_l = si.load_seed(TALELD)
    il = si.Interpreter(prog_l)
    macho = si.elenco_to_bytes(il.call("Taleld", [list(talo)]))
    if macho != want_macho:
        print("FAIL: Taleld(Taleas(Talec(…))) ≠ exit42.macho.pre.bin", file=sys.stderr)
        err = 1
    else:
        print("OK  Taleld(Taleas(Talec(…))) ≡ exit42.macho.pre.bin")

    macho_t = si.elenco_to_bytes(il.call("Taleld", [list(talo42)]))
    if macho_t != want_macho:
        print("FAIL: Taleld(TalecTalo(42)) ≠ macho pre", file=sys.stderr)
        err = 1
    else:
        print("OK  Taleld(TalecTalo(42)) ≡ exit42.macho.pre.bin")

    talo_exit = si.elenco_to_bytes(ic.call("TalecTaloExit42", []))
    if talo_exit != want_talo:
        print("FAIL: TalecTaloExit42() ≠ exit42.talo.bin", file=sys.stderr)
        err = 1
    else:
        print("OK  TalecTaloExit42() ≡ exit42.talo.bin")

    # F2b-5: Taleld su TALO N≠42 (host .seed; seedbc C2 invariato)
    macho0 = si.elenco_to_bytes(il.call("Taleld", [list(talo0)]))
    if len(macho0) != 20480:
        print("FAIL: Taleld(TalecTalo(0)) lunghezza", file=sys.stderr)
        err = 1
    elif macho0 == want_macho:
        print("FAIL: Taleld(TalecTalo(0)) non deve ≡ canone 42", file=sys.stderr)
        err = 1
    elif macho0[4096:4108] != bytes([0, 0, 128, 210, 48, 0, 128, 210, 1, 16, 0, 212]):
        print("FAIL: Taleld(TalecTalo(0)) CODICE a 4096", file=sys.stderr)
        err = 1
    elif macho0[:4096] != want_macho[:4096] or macho0[4108:] != want_macho[4108:]:
        print("FAIL: Taleld(TalecTalo(0)) layout ≠ canone salvo CODICE", file=sys.stderr)
        err = 1
    else:
        print("OK  Taleld(TalecTalo(0)) Mach-O 20480 (CODICE N=0)")

    if err:
        print("prova-talec-exit42 FALLITA.", file=sys.stderr)
        return 1
    print("prova-talec-exit42 OK (catena .tale → A64 → TALO → Mach-O pre)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

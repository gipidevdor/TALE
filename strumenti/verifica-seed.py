#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""verifica-seed.py — coerenza lessico .seed vs PNT-0006 §5.2.1.

NON esegue Seed. NON è taleas/taleld. Solo verifica lessicale.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LESSICO_PATH = ROOT / "docs" / "normativa" / "vettori" / "lessico-seed-v1.yml"
SEED_DIRS = (ROOT / "src" / "seed",)

ERR = 0

# Token parola: lettere Unicode (inclusi accenti, es. più) + cifre/_ dopo il primo.
_WORD = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ_][A-Za-zÀ-ÖØ-öø-ÿ0-9_]*", re.UNICODE)
_NUMBER = re.compile(r"\d+")
# Commento di supporto documentale (come nei .hex); non è sintassi Seed eseguita.
_COMMENT = re.compile(r"#.*?$", re.MULTILINE)


def ok(msg: str) -> None:
    print(f"OK  {msg}")


def fail(msg: str) -> None:
    global ERR
    print(f"FAIL {msg}", file=sys.stderr)
    ERR = 1


def _parse_yaml_string_list(text: str, key: str) -> list[str]:
    """Estrae una lista YAML di stringhe sotto `key:` (sottoinsieme minimo)."""
    lines = text.splitlines()
    out: list[str] = []
    i = 0
    header = re.compile(rf"^{re.escape(key)}:\s*$")
    item = re.compile(r'^  - (?:"([^"]*)"|\'([^\']*)\'|(\S+))\s*$')
    while i < len(lines):
        if header.match(lines[i]):
            i += 1
            while i < len(lines):
                m = item.match(lines[i])
                if not m:
                    break
                out.append(next(g for g in m.groups() if g is not None))
                i += 1
            return out
        i += 1
    raise KeyError(key)


def carica_lessico(path: Path) -> dict[str, object]:
    text = path.read_text(encoding="utf-8")
    strutturali = _parse_yaml_string_list(text, "strutturali")
    tipi = _parse_yaml_string_list(text, "tipi")
    operatori = _parse_yaml_string_list(text, "operatori_testuali")
    punteggiatura = _parse_yaml_string_list(text, "punteggiatura")
    segni_forma = _parse_yaml_string_list(text, "segni_forma")
    sinonimi = _parse_yaml_string_list(text, "sinonimi_vietati")
    parole = set(strutturali) | set(tipi) | set(operatori)
    segni = set(punteggiatura) | set(segni_forma)
    return {
        "parole": parole,
        "segni": segni,
        "sinonimi": set(sinonimi),
        "conteggi": {
            "strutturali": len(strutturali),
            "tipi": len(tipi),
            "operatori_testuali": len(operatori),
            "punteggiatura": len(punteggiatura),
            "segni_forma": len(segni_forma),
        },
    }


def _strip_comments(src: str) -> str:
    return _COMMENT.sub("", src)


def tokenizza(src: str) -> list[tuple[str, str]]:
    """Restituisce lista (kind, value) con kind in parola|numero|segno."""
    s = _strip_comments(src)
    tokens: list[tuple[str, str]] = []
    i = 0
    n = len(s)
    # Segni multi-carattere prima (solo "->" in Seed v1 forme minime).
    while i < n:
        ch = s[i]
        if ch.isspace():
            i += 1
            continue
        if s.startswith("->", i):
            tokens.append(("segno", "->"))
            i += 2
            continue
        m = _WORD.match(s, i)
        if m:
            tokens.append(("parola", m.group(0)))
            i = m.end()
            continue
        m = _NUMBER.match(s, i)
        if m:
            tokens.append(("numero", m.group(0)))
            i = m.end()
            continue
        # Segno a un carattere
        tokens.append(("segno", ch))
        i += 1
    return tokens


def verifica_sorgente(path: Path, lessico: dict[str, object]) -> None:
    parole: set[str] = lessico["parole"]  # type: ignore[assignment]
    segni: set[str] = lessico["segni"]  # type: ignore[assignment]
    sinonimi: set[str] = lessico["sinonimi"]  # type: ignore[assignment]

    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        fail(f"{path}: lettura fallita: {exc}")
        return

    rel = path.relative_to(ROOT)
    tokens = tokenizza(text)
    if not tokens:
        fail(f"{rel}: file vuoto (nessun token)")
        return

    errori_locali = 0
    for kind, val in tokens:
        if kind == "numero":
            continue
        if kind == "segno":
            if val not in segni:
                fail(f"{rel}: segno fuori lessico/forme: {val!r}")
                errori_locali += 1
            continue
        # parola
        if val in sinonimi:
            fail(f"{rel}: sinonimo vietato (PNT-0006): {val!r}")
            errori_locali += 1
            continue
        if val in parole:
            continue
        # Identificatore libero: non è parola del lessico.
        # Vietato se sembra keyword inglese già in sinonimi; altrimenti OK.
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", val):
            # Accents solo per keyword note (es. più); altri identificatori
            # accentati non previsti in Seed v1.
            fail(f"{rel}: identificatore non ammesso: {val!r}")
            errori_locali += 1
            continue
        # identificatore ASCII OK
        continue

    if errori_locali == 0:
        ok(f"{rel}: {len(tokens)} token, lessico §5.2.1 rispettato")


def raccogli_seed() -> list[Path]:
    files: list[Path] = []
    for d in SEED_DIRS:
        if not d.is_dir():
            continue
        files.extend(sorted(d.rglob("*.seed")))
    return files


def main() -> int:
    print("== TALE: verifica lessico Seed (PNT-0006 §5.2.1) ==", flush=True)
    print("(non esegue Seed; non è taleas)", flush=True)

    if not LESSICO_PATH.is_file():
        fail(f"manca {LESSICO_PATH}")
        return 1

    try:
        lessico = carica_lessico(LESSICO_PATH)
    except KeyError as exc:
        fail(f"lessico YAML incompleto: chiave {exc}")
        return 1
    except OSError as exc:
        fail(f"lettura lessico: {exc}")
        return 1

    c = lessico["conteggi"]  # type: ignore[assignment]
    ok(
        f"lessico-seed-v1.yml "
        f"strutturali={c['strutturali']} tipi={c['tipi']} "
        f"op={c['operatori_testuali']} punt={c['punteggiatura']} "
        f"forma={c['segni_forma']}"
    )

    expected_parole = 8 + 6 + 8  # strutturali + tipi + operatori
    if len(lessico["parole"]) != expected_parole:  # type: ignore[arg-type]
        fail(
            f"conteggio parole lessico {len(lessico['parole'])} "  # type: ignore[arg-type]
            f"≠ {expected_parole} (tabella §5.2.1)"
        )
    else:
        ok(f"parole chiuse = {expected_parole} (tabella §5.2.1)")

    if "più" not in lessico["parole"]:  # type: ignore[operator]
        fail("manca operatore «più» (UTF-8) nel lessico caricato")
    else:
        ok("operatore «più» presente")

    seeds = raccogli_seed()
    if not seeds:
        ok("nessun *.seed sotto src/seed/ (layout ancora vuoto — OK)")
    else:
        for path in seeds:
            verifica_sorgente(path, lessico)

    print()
    if ERR:
        print("verifica-seed FALLITA.", file=sys.stderr)
        return 1
    print("verifica-seed OK.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

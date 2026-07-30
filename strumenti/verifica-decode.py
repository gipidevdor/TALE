#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""verifica-decode.py — encode↔decode AArch64 minimo (NON è taleas).

Oracolo host allineato a PNT-0003 e docs/normativa/vettori/catalogo-a64-minimo.yml.
Verifica round-trip sui vettori del catalogo e sulle 3 istruzioni exit42.
"""
from __future__ import annotations

import re
import struct
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
V = ROOT / "docs" / "normativa" / "vettori"
CATALOGO = V / "catalogo-a64-minimo.yml"
PAYLOAD_LE = bytes.fromhex("400580D2300080D2011000D4")
EXIT42_WORDS_BE = (0xD2800540, 0xD2800030, 0xD4001001)

ERR = 0

# Diagnosi PNT-0003 §5.8
E_NON_RIC = "TALE-E-A64-0001"
E_CAMPO = "TALE-E-A64-0002"
E_IMM = "TALE-E-A64-0003"
E_ROUND = "TALE-E-A64-0004"


@dataclass(frozen=True)
class Campo:
    nome: str
    lsb: int
    larghezza: int
    valori: frozenset[int] | None  # None → 0 .. 2^larghezza-1


@dataclass(frozen=True)
class Forma:
    id: str
    mask: int
    value: int
    campi: tuple[Campo, ...]


# Catalogo minimo PNT-0003 §5.4 / catalogo-a64-minimo.yml (ordine_match).
ORDINE_MATCH: tuple[str, ...] = ("RET_Xn", "SVC", "MOVZ_64", "MOVK_64")

FORME: dict[str, Forma] = {
    "MOVZ_64": Forma(
        "MOVZ_64",
        0xFF800000,
        0xD2800000,
        (
            Campo("hw", 21, 2, frozenset({0, 1, 2, 3})),
            Campo("imm16", 5, 16, None),
            Campo("Rd", 0, 5, None),
        ),
    ),
    "MOVK_64": Forma(
        "MOVK_64",
        0xFF800000,
        0xF2800000,
        (
            Campo("hw", 21, 2, frozenset({0, 1, 2, 3})),
            Campo("imm16", 5, 16, None),
            Campo("Rd", 0, 5, None),
        ),
    ),
    "SVC": Forma(
        "SVC",
        0xFFE0001F,
        0xD4000001,
        (Campo("imm16", 5, 16, None),),
    ),
    "RET_Xn": Forma(
        "RET_Xn",
        0xFFFFFC1F,
        0xD65F0000,
        (Campo("Xn", 5, 5, frozenset(range(31))),),  # 0..30
    ),
}


def ok(msg: str) -> None:
    print(f"OK  {msg}")


def fail(msg: str) -> None:
    global ERR
    print(f"FAIL {msg}", file=sys.stderr)
    ERR = 1


def _max_campo(c: Campo) -> int:
    return (1 << c.larghezza) - 1


def _campo_ok(c: Campo, v: int) -> bool:
    if v < 0 or v > _max_campo(c):
        return False
    if c.valori is not None and v not in c.valori:
        return False
    return True


def encode(form_id: str, campi: dict[str, int]) -> tuple[int | None, str | None]:
    """Restituisce (word, None) oppure (None, diagnosi)."""
    forma = FORME[form_id]
    word = forma.value
    for c in forma.campi:
        if c.nome not in campi:
            return None, E_CAMPO
        v = campi[c.nome]
        if not _campo_ok(c, v):
            # Immediati fuori range → 0003; altri vincoli → 0002 (PNT-0003 / catalogo).
            if c.nome == "imm16" and (v < 0 or v > 0xFFFF):
                return None, E_IMM
            return None, E_CAMPO if c.valori is not None else E_IMM
        word |= (v & _max_campo(c)) << c.lsb
    return word & 0xFFFFFFFF, None


def decode_word(word: int) -> tuple[str | None, dict[str, int] | None, str | None]:
    """Restituisce (form_id, campi, None) oppure (None, None, diagnosi)."""
    w = word & 0xFFFFFFFF
    for fid in ORDINE_MATCH:
        forma = FORME[fid]
        if (w & forma.mask) != forma.value:
            continue
        campi: dict[str, int] = {}
        for c in forma.campi:
            v = (w >> c.lsb) & _max_campo(c)
            if not _campo_ok(c, v):
                return None, None, E_CAMPO
            campi[c.nome] = v
        return fid, campi, None
    return None, None, E_NON_RIC


def word_le_bytes(word: int) -> bytes:
    return struct.pack("<I", word & 0xFFFFFFFF)


def parse_int(val: str) -> int:
    s = val.strip()
    if s.startswith(("0x", "0X")):
        return int(s, 16)
    return int(s, 10)


def _extract_flow_map(raw: str) -> dict[str, int]:
    """Parse `{ hw: 0, imm16: 42, Rd: 0 }` o campi_richiesti analoghi."""
    inner = raw.strip()
    if inner.startswith("{") and inner.endswith("}"):
        inner = inner[1:-1]
    out: dict[str, int] = {}
    for part in inner.split(","):
        part = part.strip()
        if not part:
            continue
        k, v = part.split(":", 1)
        out[k.strip()] = parse_int(v.strip())
    return out


def carica_vettori_da_catalogo(text: str) -> dict[str, Any]:
    """Estrae vettori positivi/negativi dal YAML dichiarativo (sottoinsieme)."""
    positivi: list[dict[str, Any]] = []
    negativi: list[dict[str, Any]] = []
    globali: list[dict[str, Any]] = []

    # Blocchi forma: da "- id: FORM" fino al prossimo "- id:" allo stesso livello forme
    # o a vettori_negativi_globali / vettori_golden.
    forme_ids = re.findall(r"^  - id: ([A-Za-z0-9_]+)\s*$", text, re.M)
    if set(forme_ids) != set(FORME):
        raise ValueError(f"forme catalogo {forme_ids} ≠ FORME {list(FORME)}")

    # Per ogni forma, cattura sezione fino alla prossima forma o sezione top-level.
    for i, fid in enumerate(forme_ids):
        start = text.index(f"  - id: {fid}")
        if i + 1 < len(forme_ids):
            end = text.index(f"  - id: {forme_ids[i + 1]}")
        else:
            m_end = re.search(
                r"^vettori_negativi_globali:|^vettori_golden:", text[start:], re.M
            )
            end = start + m_end.start() if m_end else len(text)
        block = text[start:end]

        for m in re.finditer(
            r"^\s+- id: ([A-Za-z0-9_-]+)\n"
            r"\s+campi: \{([^}]*)\}\n"
            r"\s+word: (0x[0-9A-Fa-f]+)",
            block,
            re.M,
        ):
            positivi.append(
                {
                    "id": m.group(1),
                    "forma": fid,
                    "campi": _extract_flow_map(m.group(2)),
                    "word": parse_int(m.group(3)),
                }
            )

        for m in re.finditer(
            r"^\s+- id: ([A-Za-z0-9_-]+)\n"
            r"\s+tipo: (\w+)\n"
            r"(.*?)(?=^\s+- id: |^\s*$|\Z)",
            block,
            re.M | re.S,
        ):
            vid, tipo, body = m.group(1), m.group(2), m.group(3)
            if not vid.startswith(fid.split("_")[0][:3]) and "-" not in vid:
                continue
            # Solo vettori_negativi (id con -N)
            if "-N" not in vid and not re.search(r"-N\d+", vid):
                continue
            diag_m = re.search(r"diagnosi:\s*(TALE-E-A64-\d+)", body)
            if not diag_m:
                continue
            entry: dict[str, Any] = {
                "id": vid,
                "forma": fid,
                "tipo": tipo,
                "diagnosi": diag_m.group(1),
            }
            wm = re.search(r"word:\s*(0x[0-9A-Fa-f]+)", body)
            if wm:
                entry["word"] = parse_int(wm.group(1))
            cm = re.search(r"campi_richiesti:\s*\{([^}]*)\}", body)
            if cm:
                entry["campi_richiesti"] = _extract_flow_map(cm.group(1))
            negativi.append(entry)

    for m in re.finditer(
        r"^\s+- id: (GLOB-[A-Za-z0-9_-]+)\n\s+word: (0x[0-9A-Fa-f]+)",
        text,
        re.M,
    ):
        globali.append({"id": m.group(1), "word": parse_int(m.group(2))})

    pay_m = re.search(r'payload_le_hex:\s*"([0-9A-Fa-f]+)"', text)
    words_m = re.search(
        r"words_be_hex:\s*\[([^\]]+)\]", text
    )
    if not pay_m or not words_m:
        raise ValueError("manca vettori_golden.exit42 nel catalogo")
    words_be = [parse_int(x.strip()) for x in words_m.group(1).split(",")]

    return {
        "positivi": positivi,
        "negativi": negativi,
        "globali": globali,
        "payload_le_hex": pay_m.group(1).lower(),
        "words_be": words_be,
    }


def verifica_positivi(positivi: list[dict[str, Any]]) -> None:
    for v in positivi:
        vid, fid = v["id"], v["forma"]
        campi, want = v["campi"], v["word"] & 0xFFFFFFFF

        got, err = encode(fid, campi)
        if err or got != want:
            got_s = f"0x{got:08X}" if got is not None else "None"
            fail(f"{vid}: encode → {got_s} (atteso 0x{want:08X}) err={err}")
            continue

        dfid, dcampi, derr = decode_word(want)
        if derr or dfid != fid or dcampi != campi:
            fail(f"{vid}: decode → {dfid} {dcampi} err={derr} "
                 f"(atteso {fid} {campi})")
            continue

        # Round-trip PNT-0003 §7
        w2, e2 = encode(dfid, dcampi)  # type: ignore[arg-type]
        if e2 or w2 != want:
            fail(f"{vid}: {E_ROUND} encode(decode(w)) ≠ w")
            continue
        c2, e3 = encode(fid, campi)
        dfid2, dcampi2, derr2 = decode_word(c2)  # type: ignore[arg-type]
        if derr2 or dcampi2 != campi:
            fail(f"{vid}: {E_ROUND} decode(encode(c)) ≠ c")
            continue

        ok(f"round-trip {vid} ({fid}) 0x{want:08X}")


def verifica_negativi(negativi: list[dict[str, Any]], globali: list[dict[str, Any]]) -> None:
    for v in negativi:
        vid = v["id"]
        diag = v["diagnosi"]
        tipo = v["tipo"]
        if tipo in ("non_riconosciuta", "campo_fuori_vincolo") and "word" in v:
            _fid, _c, err = decode_word(v["word"])
            if err != diag:
                fail(f"{vid}: decode diagnosi {err} ≠ {diag}")
            else:
                ok(f"negativo {vid} → {diag}")
        elif tipo == "encode_imm" and "campi_richiesti" in v:
            _w, err = encode(v["forma"], v["campi_richiesti"])
            if err != diag:
                fail(f"{vid}: encode diagnosi {err} ≠ {diag}")
            else:
                ok(f"negativo {vid} → {diag}")
        else:
            fail(f"{vid}: tipo/campi non gestiti ({tipo})")

    for v in globali:
        _fid, _c, err = decode_word(v["word"])
        if err != E_NON_RIC:
            fail(f"{v['id']}: atteso {E_NON_RIC}, got {err}")
        else:
            ok(f"negativo {v['id']} → {E_NON_RIC}")


def verifica_ambiguita() -> None:
    """Nessuna word del sottoinsieme soddisfa due forme (PNT-0003 §7.5)."""
    # Campione: tutte le word dei vettori positivi + payload.
    samples = list(EXIT42_WORDS_BE)
    for fid, forma in FORME.items():
        # word = value (campi a zero) se valida
        w, err = encode(fid, {c.nome: 0 for c in forma.campi})
        if not err and w is not None:
            samples.append(w)
    for w in samples:
        hits = [
            fid
            for fid, forma in FORME.items()
            if (w & forma.mask) == forma.value
        ]
        if len(hits) != 1:
            fail(f"ambiguità mask su 0x{w:08X}: {hits}")
            return
    ok("nessuna ambiguità mask/value sul campione")


def verifica_exit42(cat: dict[str, Any]) -> None:
    words = []
    seq = [
        ("MOVZ_64", {"hw": 0, "imm16": 42, "Rd": 0}),
        ("MOVZ_64", {"hw": 0, "imm16": 1, "Rd": 16}),
        ("SVC", {"imm16": 0x80}),
    ]
    for fid, campi in seq:
        w, err = encode(fid, campi)
        if err or w is None:
            fail(f"exit42 encode {fid} {campi}: {err}")
            return
        dfid, dcampi, derr = decode_word(w)
        if derr or dfid != fid or dcampi != campi:
            fail(f"exit42 decode {fid}: {derr} {dfid} {dcampi}")
            return
        words.append(w)

    if tuple(words) != EXIT42_WORDS_BE:
        fail(f"exit42 words {list(map(hex, words))} ≠ golden BE")
        return
    if cat["words_be"] != list(EXIT42_WORDS_BE):
        fail(f"catalogo words_be_hex diverge: {cat['words_be']}")
        return

    payload = b"".join(word_le_bytes(w) for w in words)
    if payload != PAYLOAD_LE:
        fail(f"exit42 payload LE diverge: {payload.hex()}")
        return
    if cat["payload_le_hex"] != PAYLOAD_LE.hex():
        fail("catalogo payload_le_hex diverge")
        return

    codice = V / "exit42.codice.bin"
    if not codice.is_file():
        fail(f"manca {codice}")
    elif codice.read_bytes() != payload:
        fail("exit42.codice.bin ≠ encode(exit42)")
    else:
        ok("exit42.codice.bin == encode LE (12 byte)")

    a64 = V / "exit42.a64.txt"
    if a64.is_file():
        txt = a64.read_text(encoding="utf-8")
        for needle in ("movz X0, #42", "movz X16, #1", "svc #0x80"):
            if needle not in txt:
                fail(f"exit42.a64.txt senza «{needle}»")
                break
        else:
            ok("exit42.a64.txt cita le 3 istruzioni")
    else:
        fail(f"manca {a64}")

    ok("exit42: 3 istruzioni encode↔decode ↔ payload PNT-0003")


def main() -> int:
    print("== TALE: verifica decode/round-trip A64 ==")

    if set(ORDINE_MATCH) != set(FORME):
        fail("ORDINE_MATCH ≠ FORME")
        return 1

    if not CATALOGO.is_file():
        fail(f"manca {CATALOGO}")
        return 1

    text = CATALOGO.read_text(encoding="utf-8")
    try:
        cat = carica_vettori_da_catalogo(text)
    except (ValueError, KeyError) as exc:
        fail(f"catalogo non parsabile: {exc}")
        return 1

    if len(cat["positivi"]) < 10:
        fail(f"troppi pochi vettori positivi: {len(cat['positivi'])}")
    else:
        ok(f"catalogo: {len(cat['positivi'])} positivi, "
           f"{len(cat['negativi'])} negativi, {len(cat['globali'])} globali")

    verifica_positivi(cat["positivi"])
    verifica_negativi(cat["negativi"], cat["globali"])
    verifica_ambiguita()
    verifica_exit42(cat)

    # Coerenza maschere dichiarate nel YAML
    for fid, forma in FORME.items():
        if f"mask: 0x{forma.mask:08X}" not in text and f"mask: 0x{forma.mask:X}" not in text:
            # accetta anche minuscolo
            if f"mask: 0x{forma.mask:08x}" not in text.lower():
                fail(f"catalogo senza mask di {fid}")
                continue
        if f"value: 0x{forma.value:08X}" not in text and f"value: 0x{forma.value:X}" not in text:
            if f"value: 0x{forma.value:08x}" not in text.lower():
                fail(f"catalogo senza value di {fid}")
                continue
        ok(f"catalogo mask/value {fid}")

    print()
    if ERR:
        print("verifica-decode FALLITA.", file=sys.stderr)
        return 1
    print("verifica-decode OK.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

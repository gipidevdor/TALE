#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""verifica-talo.py — validatore TALO v1 (PNT-0002). NON è taleas/taleld."""
from __future__ import annotations

import binascii
import struct
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V = ROOT / "docs" / "normativa" / "vettori"
GOLDEN = V / "exit42.talo.bin"
NEG_DIR = V / "negativi" / "talo"
MANIFESTO = NEG_DIR / "manifesto.yml"

# Tipi sezione PNT-0002 §5.4
TIPO_CODICE = 1
TIPO_SIMBOLI = 2
TIPO_RILOCAZIONI = 3
TIPO_STRINGHE = 4

# Diagnosi PNT-0002 §5.10
E_MAGIA = "TALE-E-TALO-0001"
E_VERSIONE = "TALE-E-TALO-0002"
E_LIMITI = "TALE-E-TALO-0003"
E_IMPRONTA = "TALE-E-TALO-0004"
E_SEZIONE = "TALE-E-TALO-0005"
E_SIMBOLO = "TALE-E-TALO-0006"

PAYLOAD_EXIT42 = bytes.fromhex("400580D2300080D2011000D4")


@dataclass(frozen=True)
class Esito:
    ok: bool
    codice: str | None = None
    dettaglio: str = ""


def _u16(data: bytes, off: int) -> int:
    return struct.unpack_from("<H", data, off)[0]


def _u32(data: bytes, off: int) -> int:
    return struct.unpack_from("<I", data, off)[0]


def _u64(data: bytes, off: int) -> int:
    return struct.unpack_from("<Q", data, off)[0]


def valida_talo(data: bytes, *, richiede_inizio: bool = True) -> Esito:
    """Valida un oggetto TALO v1. Restituisce il primo errore strutturato."""
    n = len(data)
    if n < 32:
        return Esito(False, E_LIMITI, f"file troppo corto ({n} < 32)")

    if data[0:4] != b"TALO":
        return Esito(False, E_MAGIA, f"magia={data[0:4]!r}")

    versione = _u16(data, 4)
    if versione != 1:
        return Esito(False, E_VERSIONE, f"versione_formato={versione}")

    architettura = _u16(data, 6)
    ordine_byte = _u16(data, 8)
    if architettura != 1 or ordine_byte != 1:
        return Esito(
            False,
            E_VERSIONE,
            f"architettura={architettura} ordine_byte={ordine_byte}",
        )

    conteggio = _u16(data, 10)
    if conteggio < 1:
        return Esito(False, E_SEZIONE, "conteggio_sezioni < 1")

    riservato_h = _u32(data, 12)
    if riservato_h != 0:
        return Esito(False, E_LIMITI, "riservato header ≠ 0")

    dimensione_file = _u64(data, 16)
    if dimensione_file != n:
        return Esito(
            False,
            E_LIMITI,
            f"dimensione_file={dimensione_file} ≠ len={n}",
        )
    if dimensione_file > 0xFFFFFFFF:
        return Esito(False, E_LIMITI, "dimensione_file > 2^32-1")

    impronta = _u64(data, 24)
    azzerato = bytearray(data)
    azzerato[24:32] = b"\x00" * 8
    crc = binascii.crc32(azzerato) & 0xFFFFFFFF
    if impronta != crc:
        return Esito(
            False,
            E_IMPRONTA,
            f"impronta=0x{impronta:08X} ≠ CRC=0x{crc:08X}",
        )

    tab_bytes = 32 * conteggio
    base_payload = 32 + tab_bytes
    if base_payload > n:
        return Esito(False, E_LIMITI, "tabella sezioni oltre fine file")

    descs: list[tuple[int, int, int, int, int, int]] = []
    visti: dict[int, int] = {}
    for i in range(conteggio):
        off = 32 + i * 32
        tipo = _u32(data, off)
        flag = _u32(data, off + 4)
        soff = _u64(data, off + 8)
        sdim = _u64(data, off + 16)
        sal = _u32(data, off + 24)
        sres = _u32(data, off + 28)
        if sres != 0:
            return Esito(False, E_LIMITI, f"sezione[{i}] riservato ≠ 0")
        if tipo not in (TIPO_CODICE, TIPO_SIMBOLI, TIPO_RILOCAZIONI, TIPO_STRINGHE):
            return Esito(False, E_SEZIONE, f"tipo sezione sconosciuto {tipo}")
        if tipo in visti:
            return Esito(False, E_SEZIONE, f"tipo {tipo} duplicato")
        visti[tipo] = i
        if sal < 1 or (sal & (sal - 1)) != 0:
            return Esito(False, E_LIMITI, f"sezione[{i}] allineamento non potenza di 2")
        if tipo == TIPO_CODICE and sal < 4:
            return Esito(False, E_LIMITI, "CODICE allineamento < 4")
        if soff < base_payload:
            return Esito(False, E_LIMITI, f"sezione[{i}] offset sotto tabella")
        if soff > 0xFFFFFFFF or sdim > 0xFFFFFFFF:
            return Esito(False, E_LIMITI, f"sezione[{i}] offset/dimensione > 2^32-1")
        if soff + sdim > n:
            return Esito(False, E_LIMITI, f"sezione[{i}] oltre fine file")
        align_req = max(8, sal)
        if soff % align_req != 0:
            return Esito(
                False,
                E_LIMITI,
                f"sezione[{i}] offset non allineato a {align_req}",
            )
        if flag & ~0x3:
            return Esito(False, E_LIMITI, f"sezione[{i}] flag riservati ≠ 0")
        descs.append((tipo, flag, soff, sdim, sal, i))

    # Ordine descrittori: tipo crescente, a parità offset crescente
    for a, b in zip(descs, descs[1:]):
        if a[0] > b[0] or (a[0] == b[0] and a[2] > b[2]):
            return Esito(False, E_SEZIONE, "ordine descrittori non crescente")

    # Non sovrapposizione payload
    ranges = sorted((soff, sdim, i) for _, _, soff, sdim, _, i in descs if sdim)
    for (o1, d1, i1), (o2, d2, i2) in zip(ranges, ranges[1:]):
        if o1 + d1 > o2:
            return Esito(False, E_LIMITI, f"overlap sezioni[{i1}]/[{i2}]")

    if TIPO_CODICE not in visti:
        return Esito(False, E_SEZIONE, "manca sezione CODICE")

    idx_cod = visti[TIPO_CODICE]
    _, flag_c, so_c, sd_c, _, _ = descs[idx_cod]
    if not (flag_c & 1):
        return Esito(False, E_SEZIONE, "CODICE senza flag ESEGUIBILE")
    if sd_c == 0 or sd_c % 4 != 0:
        return Esito(False, E_LIMITI, f"CODICE dimensione {sd_c} non multiplo di 4")

    ha_simboli = TIPO_SIMBOLI in visti
    ha_stringhe = TIPO_STRINGHE in visti
    ha_riloc = TIPO_RILOCAZIONI in visti

    if ha_riloc and not (ha_simboli and ha_stringhe):
        return Esito(False, E_SEZIONE, "RILOCAZIONI senza SIMBOLI/STRINGHE")

    if richiede_inizio and not (ha_simboli and ha_stringhe):
        return Esito(False, E_SIMBOLO, "mancano SIMBOLI/STRINGHE per _inizio")

    if ha_simboli or ha_stringhe:
        if not (ha_simboli and ha_stringhe):
            return Esito(False, E_SEZIONE, "SIMBOLI e STRINGHE devono coesistere")

        _, _, so_s, sd_s, _, _ = descs[visti[TIPO_SIMBOLI]]
        _, _, so_t, sd_t, _, _ = descs[visti[TIPO_STRINGHE]]
        if sd_s % 24 != 0 or sd_s == 0:
            return Esito(False, E_SIMBOLO, f"SIMBOLI dimensione {sd_s} invalida")
        strings = data[so_t : so_t + sd_t]
        if sd_t < 1 or strings[0] != 0:
            return Esito(False, E_SIMBOLO, "STRINGHE senza stringa vuota iniziale")

        n_sym = sd_s // 24
        prev_inome = -1
        trovato_inizio = False
        for si in range(n_sym):
            base = so_s + si * 24
            inome = _u32(data, base)
            sez = _u32(data, base + 4)
            val = _u64(data, base + 8)
            legame = _u32(data, base + 16)
            tipo_s = _u32(data, base + 20)
            if inome >= sd_t:
                return Esito(False, E_SIMBOLO, f"simbolo[{si}] indice_nome fuori")
            if inome <= prev_inome:
                return Esito(False, E_SIMBOLO, "SIMBOLI non ordinati per indice_nome")
            prev_inome = inome
            nome = strings[inome:].split(b"\x00", 1)[0]
            if legame not in (1, 2, 3) or tipo_s not in (1, 2, 3):
                return Esito(False, E_SIMBOLO, f"simbolo[{si}] legame/tipo invalidi")
            if sez != 0xFFFFFFFF and sez >= conteggio:
                return Esito(False, E_SIMBOLO, f"simbolo[{si}] sezione fuori range")
            if nome == b"_inizio":
                trovato_inizio = True
                if richiede_inizio:
                    if legame != 2 or tipo_s != 1:
                        return Esito(
                            False,
                            E_SIMBOLO,
                            "_inizio non globale/funzione",
                        )
                    if sez != idx_cod or val != 0:
                        return Esito(
                            False,
                            E_SIMBOLO,
                            "_inizio non punta a CODICE+0",
                        )

        if richiede_inizio and not trovato_inizio:
            return Esito(False, E_SIMBOLO, "simbolo _inizio assente")

    if ha_riloc:
        _, _, so_r, sd_r, _, _ = descs[visti[TIPO_RILOCAZIONI]]
        if sd_r % 16 != 0:
            return Esito(False, E_SIMBOLO, f"RILOCAZIONI dimensione {sd_r}")
        n_sym = descs[visti[TIPO_SIMBOLI]][3] // 24
        prev_key = (-1, -1)
        for ri in range(sd_r // 16):
            base = so_r + ri * 16
            idest = _u32(data, base)
            roff = _u32(data, base + 4)
            isym = _u32(data, base + 8)
            tr = _u32(data, base + 12)
            if idest >= conteggio:
                return Esito(False, E_SIMBOLO, f"riloc[{ri}] sezione dest invalida")
            if isym >= n_sym:
                return Esito(False, E_SIMBOLO, f"riloc[{ri}] simbolo fuori")
            if tr not in (1, 2, 3):
                return Esito(False, E_SIMBOLO, f"riloc[{ri}] tipo sconosciuto")
            key = (idest, roff)
            if key < prev_key:
                return Esito(False, E_SIMBOLO, "RILOCAZIONI non ordinate")
            prev_key = key
            _, _, _, sdim_d, _, _ = descs[idest]
            if roff >= sdim_d:
                return Esito(False, E_SIMBOLO, f"riloc[{ri}] offset oltre sezione")

    return Esito(True, dettaglio="TALO v1 valido")


def _parse_manifesto(path: Path) -> list[dict[str, str]]:
    """Parser YAML minimale per lista `casi:` (id/file/errore_atteso)."""
    text = path.read_text(encoding="utf-8")
    casi: list[dict[str, str]] = []
    cur: dict[str, str] | None = None
    in_casi = False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        if line.startswith("casi:"):
            in_casi = True
            continue
        if not in_casi:
            continue
        if line.lstrip().startswith("- "):
            if cur:
                casi.append(cur)
            cur = {}
            rest = line.lstrip()[2:].strip()
            if rest and ":" in rest:
                k, v = rest.split(":", 1)
                cur[k.strip()] = v.strip().strip("\"'")
            continue
        if cur is not None and ":" in line:
            k, v = line.strip().split(":", 1)
            cur[k.strip()] = v.strip().strip("\"'")
    if cur:
        casi.append(cur)
    return casi


def main() -> int:
    err = 0
    print("== TALE: verifica TALO v1 (PNT-0002) ==")
    print("(oracolo host — NON è taleas/taleld)")
    print()

    if not GOLDEN.is_file():
        print(f"FAIL manca golden {GOLDEN}", file=sys.stderr)
        return 1

    golden = GOLDEN.read_bytes()
    esito = valida_talo(golden, richiede_inizio=True)
    if not esito.ok:
        print(f"FAIL golden: {esito.codice} {esito.dettaglio}", file=sys.stderr)
        err = 1
    else:
        # Controlli golden exit42 specifici
        if golden[0:4] != b"TALO":
            print("FAIL magia", file=sys.stderr)
            err = 1
        else:
            print("OK  magia TALO")
        ver, arch, endian, nsect = struct.unpack_from("<HHHH", golden, 4)
        print(f"OK  layout header v{ver} AArch64={arch} LE={endian} sezioni={nsect}")
        size, imprint = struct.unpack_from("<QQ", golden, 16)
        print(f"OK  dimensione_file={size}")
        print(f"OK  impronta CRC32=0x{imprint:08X}")

        # CODICE == payload canone
        nsect = _u16(golden, 10)
        codice_ok = False
        for i in range(nsect):
            off = 32 + i * 32
            tipo, _, soff, sdim, _, _ = struct.unpack_from("<IIQQII", golden, off)
            if tipo == TIPO_CODICE:
                chunk = golden[soff : soff + sdim]
                if chunk == PAYLOAD_EXIT42:
                    print(f"OK  CODICE @{soff} == payload exit42 ({sdim} byte)")
                    codice_ok = True
                else:
                    print(f"FAIL CODICE diverge: {chunk.hex()}", file=sys.stderr)
                    err = 1
        if not codice_ok and err == 0:
            print("FAIL CODICE non trovato nel golden", file=sys.stderr)
            err = 1

        print("OK  simbolo _inizio (globale, funzione, CODICE+0)")
        print(f"OK  golden {GOLDEN.name} valido ({len(golden)} byte)")

    # hex documentale coerente
    hex_path = V / "exit42.talo.hex"
    if hex_path.is_file():
        decoded = bytearray()
        for line in hex_path.read_text(encoding="utf-8").splitlines():
            s = line.split("#", 1)[0].strip()
            if s:
                decoded.extend(bytes.fromhex(s.replace(" ", "")))
        if bytes(decoded) != golden:
            print("FAIL exit42.talo.hex ≠ exit42.talo.bin", file=sys.stderr)
            err = 1
        else:
            print("OK  exit42.talo.hex == .bin")

    print()
    if not MANIFESTO.is_file():
        print(f"FAIL manca manifesto {MANIFESTO}", file=sys.stderr)
        return 1

    casi = _parse_manifesto(MANIFESTO)
    if len(casi) < 10:
        print(
            f"FAIL corpus negativo: {len(casi)} casi (< 10 richiesti da PNT-0002 §7)",
            file=sys.stderr,
        )
        err = 1
    else:
        print(f"-- corpus negativo ({len(casi)} casi) --")

    for caso in casi:
        cid = caso.get("id", "?")
        fname = caso.get("file", "")
        atteso = caso.get("errore_atteso", "")
        path = NEG_DIR / fname
        if not path.is_file():
            print(f"FAIL {cid}: manca {fname}", file=sys.stderr)
            err = 1
            continue
        blob = path.read_bytes()
        es = valida_talo(blob, richiede_inizio=True)
        if es.ok:
            print(f"FAIL {cid}: accettato ma doveva rifiutare ({atteso})", file=sys.stderr)
            err = 1
        elif es.codice != atteso:
            print(
                f"FAIL {cid}: {es.codice} ≠ atteso {atteso} ({es.dettaglio})",
                file=sys.stderr,
            )
            err = 1
        else:
            print(f"OK  {cid} rifiutato {es.codice}")

    print()
    if err:
        print("verifica-talo FALLITA.", file=sys.stderr)
        return 1
    print("verifica-talo OK.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Verifica il frontend funzioni scritto in Seed (PNT-0318 Bozza).

Confronta la TALE-0 prodotta dal componente Seed con l'albero dell'oracolo,
non soltanto l'esito accetta/rifiuta. Le diagnostiche sono lette dal formato
prodotto TFD1 e confrontate con il manifesto normativo.
"""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "src/seed/talec-funzioni-frontend.seed"
INTERPRETE = ROOT / "strumenti/seed-interprete.py"
ORACOLO = ROOT / "strumenti/verifica-funzioni-tale.py"
BACKEND = ROOT / "src/seed/talec-funzioni.seed"
VALIDATORE_TALO = ROOT / "strumenti/verifica-talo.py"
VETTORI = ROOT / "docs/normativa/vettori/funzioni"


def carica(nome: str, path: Path):
    spec = importlib.util.spec_from_file_location(nome, path)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def u16(blob: bytes, i: int) -> int:
    return int.from_bytes(blob[i:i + 2], "little")


def u32(blob: bytes, i: int) -> int:
    return int.from_bytes(blob[i:i + 4], "little")


def nome(sorgente: bytes, i: int, f: int) -> str:
    return sorgente[i:f].decode("ascii")


def decodifica_tale0(sorgente: bytes, forma: bytes) -> dict:
    if forma[:4] != b"T0F1":
        raise ValueError("firma TALE-0-funzioni-v1 assente")
    attese = u16(forma, 4)
    dim_sorgente = u16(forma, 6)
    if forma[8:8 + dim_sorgente] != sorgente:
        raise ValueError("tabella di provenienza TALE-0 diversa dal sorgente")
    q = 8 + dim_sorgente
    procedure: list[dict] = []
    while q < len(forma):
        if forma[q] != 1:
            raise ValueError(f"tag procedura non valido a {q}")
        dim = u16(forma, q + 1)
        fine = q + dim
        if dim < 10 or fine > len(forma) or forma[fine - 2:fine] != b"\x0e\x02":
            raise ValueError(f"record procedura non valido a {q}")
        proc_nome = nome(sorgente, u16(forma, q + 3), u16(forma, q + 5))
        arita = forma[q + 7]
        p = q + 8
        parametri: list[dict] = []
        nomi_parametri: list[str] = []
        for _ in range(arita):
            n = nome(sorgente, u16(forma, p), u16(forma, p + 2))
            nomi_parametri.append(n)
            parametri.append({"nome": n, "tipo": "Intero"})
            p += 4
        pila: list[dict] = []
        while p < fine - 2:
            tag = forma[p]
            if tag == 10:
                pila.append({"forma": "letterale", "tipo": "Intero", "valore": u16(forma, p + 1)})
                p += 3
            elif tag == 11:
                indice = forma[p + 1]
                pila.append({"forma": "parametro", "tipo": "Intero", "nome": nomi_parametri[indice]})
                p += 2
            elif tag == 12:
                destinazione = nome(sorgente, u16(forma, p + 1), u16(forma, p + 3))
                quanti = forma[p + 5]
                if len(pila) < quanti:
                    raise ValueError("pila TALE-0 insufficiente per chiamata")
                argomenti = pila[-quanti:] if quanti else []
                if quanti:
                    del pila[-quanti:]
                pila.append({"forma": "chiamata", "tipo": "Intero", "procedura": destinazione, "argomenti": argomenti})
                p += 6
            elif tag == 13:
                destro = pila.pop()
                sinistro = pila.pop()
                pila.append({"forma": "somma", "tipo": "Intero", "operandi": [sinistro, destro]})
                p += 1
            else:
                raise ValueError(f"tag espressione {tag} non valido")
        if len(pila) != 1:
            raise ValueError("TALE-0 non produce una sola espressione")
        procedure.append({
            "nome": proc_nome,
            "parametri": parametri,
            "risultato": "Intero",
            "corpo": {"forma": "restituzione", "espressione": pila[0]},
        })
        q = fine
    if len(procedure) != attese or q != len(forma):
        raise ValueError("conteggio/dimensione TALE-0 incoerenti")
    return {"formato": "TALE-0-funzioni-v1", "procedure": procedure}


def leggi_manifesto(path: Path) -> dict[str, str]:
    casi: dict[str, str] = {}
    corrente: str | None = None
    for raw in path.read_text().splitlines():
        riga = raw.strip()
        if riga.startswith("- file:"):
            corrente = riga.split(":", 1)[1].strip()
        elif riga.startswith("errore:") and corrente:
            casi[corrente] = riga.split(":", 1)[1].strip()
            corrente = None
    return casi


def main() -> int:
    si = carica("seed_frontend_interprete", INTERPRETE)
    oracle = carica("seed_frontend_oracolo", ORACOLO)
    interprete = si.Interpreter(si.load_seed(SEED))
    programma_completo = si.load_seed(SEED)
    programma_completo.routines.update(si.load_seed(BACKEND).routines)
    prodotto = si.Interpreter(programma_completo)
    validatore_talo = carica("seed_frontend_talo", VALIDATORE_TALO)
    eseguibili = 0
    talo_canone: bytes | None = None
    errori: list[str] = []
    positivi = sorted(VETTORI.glob("*.tale"))
    for path in positivi:
        sorgente = path.read_bytes()
        args = [list(sorgente), len(sorgente)]
        primo = bytes(interprete.call("TalecFunzioniFrontend", args))
        secondo = bytes(interprete.call("TalecFunzioniFrontend", args))
        if primo != secondo:
            errori.append(f"{path.name}: emissione Seed non deterministica")
            continue
        codice = u32(primo, 4)
        dim = u32(primo, 8)
        if codice or len(primo) != 12 + dim:
            errori.append(f"{path.name}: esito Seed errato {codice}")
            continue
        ottenuto = decodifica_tale0(sorgente, primo[12:])
        procedure = oracle.analizza(sorgente.decode())
        oracle.verifica_tipi(procedure)
        atteso = json.loads(oracle.forma_ir(procedure))
        if ottenuto != atteso:
            errori.append(f"{path.name}: TALE-0 Seed diversa dall'oracolo")
            continue
        forma = list(primo[12:])
        codice = bytes(prodotto.call("TalecFunzioniCodiceTale0", [forma, dim]))
        talo = bytes(prodotto.call("TalecFunzioniTaloTale0", [forma, dim]))
        if not validatore_talo.valida_talo(talo).ok:
            errori.append(f"{path.name}: TALO prodotto Seed non valido")
            continue
        if path.name == "somma-42.tale":
            talo_canone = talo
        macho1 = bytes(prodotto.call("TaleldFunzioniForma", [list(talo), len(talo)]))
        macho2 = bytes(prodotto.call("TaleldFunzioniForma", [list(talo), len(talo)]))
        if macho1 != macho2 or len(macho1) != 20480:
            errori.append(f"{path.name}: Mach-O Seed non deterministico/non valido")
            continue
        parole = [int.from_bytes(codice[i:i + 4], "little") for i in range(0, len(codice), 4)]
        if not any((p & 0xFC000000) == 0x94000000 for p in parole) or 0xD65F03C0 not in parole:
            errori.append(f"{path.name}: BL/RET non osservabili nel codice prodotto")
            continue
        if f"{os.uname().sysname}-{os.uname().machine}" in ("Darwin-arm64", "Darwin-aarch64"):
            exe = ROOT / "build" / f"frontend-seed-{path.stem}"
            exe.parent.mkdir(exist_ok=True)
            exe.write_bytes(macho1)
            exe.chmod(0o755)
            subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
            if subprocess.run([str(exe)], check=False).returncode != 42:
                errori.append(f"{path.name}: Mach-O prodotto non termina 42")
                continue
            eseguibili += 1

    if talo_canone is None:
        errori.append("somma-42.tale: TALO canone non prodotto")
    else:
        if prodotto.call("TaleldFunzioniForma", [list(talo_canone[:64]), 64]) != []:
            errori.append("linker Seed generale accetta un TALO troncato")
        for posizione in (24, 48, 128, len(talo_canone) - 1):
            corrotto = bytearray(talo_canone)
            corrotto[posizione] ^= 1
            if prodotto.call("TaleldFunzioniForma", [list(corrotto), len(corrotto)]) != []:
                errori.append(f"linker Seed generale accetta corruzione TALO a {posizione}")

    # Sonda non normativa: dimostra che la catena non incorpora 42 né 20/22.
    sonda = (VETTORI / "somma-42.tale").read_bytes().replace(b"20, 22", b"19, 24")
    analisi_sonda = bytes(prodotto.call("TalecFunzioniFrontend", [list(sonda), len(sonda)]))
    dim_sonda = u32(analisi_sonda, 8)
    forma_sonda = list(analisi_sonda[12:])
    talo_sonda = bytes(prodotto.call("TalecFunzioniTaloTale0", [forma_sonda, dim_sonda]))
    macho_sonda = bytes(prodotto.call("TaleldFunzioniForma", [list(talo_sonda), len(talo_sonda)]))
    if f"{os.uname().sysname}-{os.uname().machine}" in ("Darwin-arm64", "Darwin-aarch64"):
        exe_sonda = ROOT / "build" / "frontend-seed-sonda-43"
        exe_sonda.write_bytes(macho_sonda)
        exe_sonda.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(exe_sonda)], check=True, capture_output=True)
        if subprocess.run([str(exe_sonda)], check=False).returncode != 43:
            errori.append("sonda 19+24 non termina 43")

    negativi = VETTORI / "negativi"
    manifesto = leggi_manifesto(negativi / "manifesto.yml")
    for file, atteso in manifesto.items():
        sorgente = (negativi / file).read_bytes()
        diag = bytes(interprete.call("DiagnosticaFunzioniFrontend", [list(sorgente), len(sorgente)]))
        if diag[:4] != b"TFD1" or len(diag) < 18:
            errori.append(f"{file}: diagnostica TFD1 assente")
            continue
        dim_codice = u16(diag, 4)
        if len(diag) != 6 + dim_codice + 12:
            errori.append(f"{file}: dimensione diagnostica incoerente")
            continue
        codice = diag[6:6 + dim_codice].decode("ascii")
        pos, riga, colonna = (u32(diag, 6 + dim_codice + x) for x in (0, 4, 8))
        prefisso = sorgente[:pos].decode("utf-8")
        riga_attesa = prefisso.count("\n") + 1
        colonna_attesa = len(prefisso.rsplit("\n", 1)[-1]) + 1
        if codice != atteso or (riga, colonna) != (riga_attesa, colonna_attesa):
            errori.append(
                f"{file}: {codice}@{riga}:{colonna}, atteso {atteso}@{riga_attesa}:{colonna_attesa}"
            )
    if errori:
        for errore in errori:
            print(f"FAIL {errore}", file=sys.stderr)
        return 1
    print(f"OK  frontend Seed: {len(positivi)} TALE-0 equivalenti all'oracolo")
    print(f"OK  backend Seed: {len(positivi)} TALO/Mach-O deterministici; eseguiti={eseguibili}")
    print("OK  sonda prodotto non costante: 19 + 24 → uscita 43")
    print(f"OK  frontend Seed: {len(manifesto)} diagnostiche TFD1 con riga/colonna")
    print("verifica-frontend-funzioni-seed OK (prodotto Seed; PNT-0318 Bozza)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

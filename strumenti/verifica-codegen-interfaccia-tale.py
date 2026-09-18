#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Oracolo del codegen e linker name-driven attuato secondo PNT-0333 (Accettata)."""
from __future__ import annotations

import importlib.util
import os
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = tuple(
    ROOT / "src/seed" / nome
    for nome in (
        "talec-funzioni.seed",
        "taleld-moduli.seed",
        "talec-moduli-sorgente.seed",
        "taleld-moduli-multipli.seed",
        "talec-moduli-multipli-sorgente.seed",
        "talec-interfaccia-moduli.seed",
        "talec-codegen-interfaccia.seed",
    )
)
INTERPRETE = ROOT / "strumenti/seed-interprete.py"
VALIDATORE = ROOT / "strumenti/verifica-talo.py"
MODULI = ROOT / "strumenti/verifica-moduli-multipli-tale.py"
INTERFACCIA = ROOT / "strumenti/verifica-interfaccia-moduli-tale.py"
MACHO_REF = ROOT / "strumenti/macho42-ref.py"
LIBRERIA = ROOT / "docs/normativa/vettori/moduli-multipli/libreria.tale"
PRINCIPALE = ROOT / "docs/normativa/vettori/moduli-multipli/principale.tale"
PRINCIPALE_INVERTITO = ROOT / "docs/normativa/vettori/moduli-multipli/principale-importi-invertiti.tale"


def carica(nome: str, path: Path):
    spec = importlib.util.spec_from_file_location(nome, path)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def prodotto_seed(si):
    programma = si.load_seed(FILES[0])
    for path in FILES[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(programma.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate: {sorted(duplicati)}")
        programma.routines.update(aggiunta.routines)
    return si.Interpreter(programma)


def oggetto_principale(mm, nomi: tuple[str, str], rilocazioni: tuple[int, int]) -> bytes:
    stringhe = b"\0" + b"".join(b"_" + n.encode("ascii") + b"\0" for n in nomi) + b"_inizio\0"
    assert len(stringhe) == 32
    offset1 = len(nomi[0]) + 3
    offset_inizio = sum(map(len, nomi)) + 5
    simboli = (
        mm.simbolo(1, 0xFFFFFFFF, 0, 3)
        + mm.simbolo(offset1, 0xFFFFFFFF, 0, 3)
        + mm.simbolo(offset_inizio, 0, 0, 2)
    )
    reloc = struct.pack("<IIIIIIII", 0, 4, rilocazioni[0], 2, 0, 8, rilocazioni[1], 2)
    blob = (
        mm.testata(4, 320)
        + mm.descrittore(1, 3, 160, 20, 4)
        + mm.descrittore(2, 2, 184, 72, 8)
        + mm.descrittore(3, 2, 256, 32, 8)
        + mm.descrittore(4, 2, 288, 32, 1)
        + mm.CODICE_PRINCIPALE + b"\0" * 4 + simboli + reloc + stringhe
    )
    assert len(blob) == 320
    return mm.con_crc(blob)


def main() -> int:
    si = carica("codegen_interfaccia_interprete", INTERPRETE)
    vt = carica("codegen_interfaccia_talo", VALIDATORE)
    mm = carica("codegen_interfaccia_moduli", MODULI)
    vi = carica("codegen_interfaccia_formato", INTERFACCIA)
    mr = carica("codegen_interfaccia_macho", MACHO_REF)
    prodotto = prodotto_seed(si)

    lib_src = LIBRERIA.read_bytes()
    main_src = PRINCIPALE.read_bytes()
    reverse_src = PRINCIPALE_INVERTITO.read_bytes()
    tali = vi.interfaccia("matematica", ["incrementa", "raddoppia"])
    tali_invertita = vi.interfaccia("matematica", ["raddoppia", "incrementa"])
    canonico = oggetto_principale(mm, ("incrementa", "raddoppia"), (0, 1))
    invertito = oggetto_principale(mm, ("raddoppia", "incrementa"), (1, 0))

    ottenuto_canonico = bytes(prodotto.call(
        "TalecModuloPrincipaleGuidato", [list(main_src), len(main_src), list(tali_invertita), len(tali_invertita)]
    ))
    ottenuto_invertito = bytes(prodotto.call(
        "TalecModuloPrincipaleGuidato", [list(reverse_src), len(reverse_src), list(tali), len(tali)]
    ))
    ottenuto_doppio_inverso = bytes(prodotto.call(
        "TalecModuloPrincipaleGuidato", [list(reverse_src), len(reverse_src), list(tali_invertita), len(tali_invertita)]
    ))
    if ottenuto_canonico != canonico or ottenuto_invertito != invertito or ottenuto_doppio_inverso != invertito:
        print("FAIL: codegen guidato diverso dall'oracolo", file=sys.stderr)
        return 1
    if canonico == invertito or invertito[288:320] != b"\0_raddoppia\0_incrementa\0_inizio\0":
        print("FAIL: l'ordine sorgente non è osservabile nella tabella simboli", file=sys.stderr)
        return 1
    if struct.unpack_from("<I", invertito, 264)[0] != 1 or struct.unpack_from("<I", invertito, 280)[0] != 0:
        print("FAIL: rilocazioni non seguono i nomi delle chiamate", file=sys.stderr)
        return 1
    if not vt.valida_talo(invertito).ok:
        print("FAIL: TALO a importi invertiti non valido", file=sys.stderr)
        return 1

    libreria = mm.oggetto_libreria()
    collegato_canonico = bytes(prodotto.call("TaleldGuidatoInterfaccia", [list(libreria), len(libreria), list(canonico), len(canonico)]))
    collegato_invertito = bytes(prodotto.call("TaleldGuidatoInterfaccia", [list(libreria), len(libreria), list(invertito), len(invertito)]))
    if len(collegato_canonico) != 20480 or collegato_invertito != collegato_canonico:
        print("FAIL: linker dipende dalla posizione dei simboli", file=sys.stderr)
        return 1

    ostili: list[tuple[str, bytes]] = []
    riloc_errata = bytearray(invertito)
    struct.pack_into("<I", riloc_errata, 264, 0)
    ostili.append(("rilocazione interna per posizione", mm.con_crc(riloc_errata)))
    nome_corrotto = bytearray(invertito)
    nome_corrotto[290] = ord("x")
    ostili.append(("nome esterno ignoto", mm.con_crc(nome_corrotto)))
    ostili.append(("oggetto troncato", invertito[:-1]))
    for nome, oggetto in ostili:
        if prodotto.call("TaleldGuidatoInterfaccia", [list(libreria), len(libreria), list(oggetto), len(oggetto)]) != []:
            print(f"FAIL: linker accetta {nome}", file=sys.stderr)
            return 1

    duplicato_src = reverse_src.replace(b"usa matematica.incrementa.", b"usa matematica.raddoppia. ")
    if len(duplicato_src) != len(reverse_src) or prodotto.call(
        "TalecModuloPrincipaleGuidato", [list(duplicato_src), len(duplicato_src), list(tali), len(tali)]
    ) != []:
        print("FAIL: frontend accetta importo duplicato", file=sys.stderr)
        return 1

    immagine = bytes(prodotto.call(
        "TalecModuliCodegenInterfaccia", [list(lib_src), len(lib_src), list(reverse_src), len(reverse_src)]
    ))
    payload_orig = mr.PAYLOAD
    mr.PAYLOAD = mm.CODICE_COLLEGATO
    try:
        attesa, _ = mr.build_macho()
    finally:
        mr.PAYLOAD = payload_orig
    if immagine != attesa:
        print("FAIL: immagine finale diversa dall'oracolo", file=sys.stderr)
        return 1
    if f"{os.uname().sysname}-{os.uname().machine}" in ("Darwin-arm64", "Darwin-aarch64"):
        exe = ROOT / "build/codegen-interfaccia-42"
        exe.parent.mkdir(exist_ok=True)
        exe.write_bytes(immagine)
        exe.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
        if subprocess.run([str(exe)], check=False).returncode != 42:
            print("FAIL: Mach-O name-driven non termina 42", file=sys.stderr)
            return 1

    print("OK  ordine importi canonico/invertito → due tabelle simboli distinte")
    print("OK  TALI canonica/invertita → risoluzione per nome equivalente")
    print("OK  rilocazioni [0,1]/[1,0] → stesso payload BL +4, BL +5")
    print(f"OK  {len(ostili)} oggetti ostili e un importo duplicato rifiutati")
    print("OK  sorgenti → TALI → TALO name-driven → Mach-O → 42")
    print("verifica-codegen-interfaccia-tale OK (prodotto Seed; PNT-0333 Accettata)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

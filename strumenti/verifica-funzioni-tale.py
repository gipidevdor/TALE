#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Oracolo del profilo proposto PNT-0318 (non è ``talec``/``taleld``).

Rende verificabili analisi, TALE-0 serializzata, semantica e codifica AArch64.
Il percorso prodotto Seed è verificato separatamente: questo file non può
essere usato come sostituto silenzioso degli strumenti ufficiali.
"""
from __future__ import annotations

import argparse
import binascii
import importlib.util
import json
import struct
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import NoReturn

ROOT = Path(__file__).resolve().parents[1]
VETTORI = ROOT / "docs" / "normativa" / "vettori" / "funzioni"
NEGATIVI = VETTORI / "negativi"
MACHO_REF = ROOT / "strumenti" / "macho42-ref.py"
TALO_REF = ROOT / "strumenti" / "verifica-talo.py"


@dataclass(frozen=True)
class Token:
    genere: str
    testo: str
    riga: int
    colonna: int


class Diagnosi(Exception):
    def __init__(self, codice: str, token: Token, dettaglio: str) -> None:
        super().__init__(f"{codice}:{token.riga}:{token.colonna}: {dettaglio}")
        self.codice = codice
        self.token = token
        self.dettaglio = dettaglio


@dataclass(frozen=True)
class Letterale:
    valore: int
    token: Token


@dataclass(frozen=True)
class Nome:
    nome: str
    token: Token


@dataclass(frozen=True)
class Somma:
    sinistro: "Espressione"
    destro: "Espressione"
    token: Token


@dataclass(frozen=True)
class Chiamata:
    nome: str
    argomenti: tuple["Espressione", ...]
    token: Token


Espressione = Letterale | Nome | Somma | Chiamata


@dataclass(frozen=True)
class Parametro:
    nome: str
    tipo: str
    token: Token


@dataclass(frozen=True)
class Procedura:
    nome: str
    parametri: tuple[Parametro, ...]
    tipo_risultato: str
    corpo: Espressione | None
    token: Token


def lessico(testo: str) -> list[Token]:
    out: list[Token] = []
    i = 0
    riga = colonna = 1
    while i < len(testo):
        c = testo[i]
        if c == ";":
            while i < len(testo) and testo[i] != "\n":
                i += 1
                colonna += 1
            continue
        if c.isspace():
            if c == "\n":
                riga += 1
                colonna = 1
            else:
                colonna += 1
            i += 1
            continue
        if c in "().,:":
            out.append(Token(c, c, riga, colonna))
            i += 1
            colonna += 1
            continue
        if c.isascii() and c.isdigit():
            j = i
            while j < len(testo) and testo[j].isascii() and testo[j].isdigit():
                j += 1
            out.append(Token("numero", testo[i:j], riga, colonna))
            colonna += j - i
            i = j
            continue
        if testo.startswith("più", i):
            out.append(Token("parola", "più", riga, colonna))
            i += 3
            colonna += 3
            continue
        if c.isascii() and c.isalpha():
            j = i
            while j < len(testo) and testo[j].isascii() and testo[j].isalpha():
                j += 1
            out.append(Token("parola", testo[i:j], riga, colonna))
            colonna += j - i
            i = j
            continue
        tok = Token("illegale", c, riga, colonna)
        raise Diagnosi("TALE-E-TALEC-LESSICO-FUNZIONE-001", tok, "carattere non ammesso")
    out.append(Token("fine", "", riga, colonna))
    return out


class Parser:
    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.i = 0

    @property
    def corrente(self) -> Token:
        return self.tokens[self.i]

    def errore(self, dettaglio: str) -> NoReturn:
        raise Diagnosi("TALE-E-TALEC-SINTASSI-FUNZIONE-001", self.corrente, dettaglio)

    def parola(self, attesa: str | None = None) -> Token:
        tok = self.corrente
        if tok.genere != "parola" or (attesa is not None and tok.testo != attesa):
            self.errore(f"atteso {attesa or 'identificatore'}")
        self.i += 1
        return tok

    def simbolo(self, atteso: str) -> Token:
        tok = self.corrente
        if tok.genere != atteso:
            self.errore(f"atteso {atteso}")
        self.i += 1
        return tok

    def programma(self) -> tuple[Procedura, ...]:
        procedure: list[Procedura] = []
        while self.corrente.genere != "fine":
            procedure.append(self.procedura())
        return tuple(procedure)

    def procedura(self) -> Procedura:
        self.parola("procedura")
        nome = self.parola()
        self.simbolo("(")
        parametri: list[Parametro] = []
        if self.corrente.genere != ")":
            while True:
                pnome = self.parola()
                self.simbolo(":")
                ptipo = self.parola()
                parametri.append(Parametro(pnome.testo, ptipo.testo, pnome))
                if self.corrente.genere != ",":
                    break
                self.i += 1
        self.simbolo(")")
        self.parola("restituisce")
        tipo = self.parola()
        self.simbolo(".")
        corpo: Espressione | None = None
        if self.corrente.genere == "parola" and self.corrente.testo == "restituisce":
            self.i += 1
            corpo = self.espressione()
            self.simbolo(".")
        return Procedura(nome.testo, tuple(parametri), tipo.testo, corpo, nome)

    def espressione(self) -> Espressione:
        expr = self.primaria()
        while self.corrente.genere == "parola" and self.corrente.testo == "più":
            op = self.corrente
            self.i += 1
            expr = Somma(expr, self.primaria(), op)
        return expr

    def primaria(self) -> Espressione:
        tok = self.corrente
        if tok.genere == "numero":
            self.i += 1
            valore = int(tok.testo)
            if valore > 65535:
                raise Diagnosi("TALE-E-TALEC-SEMANTICA-FUNZIONE-001", tok, "letterale fuori 0…65535")
            return Letterale(valore, tok)
        if tok.genere != "parola":
            self.errore("attesa espressione")
        self.i += 1
        if self.corrente.genere != "(":
            return Nome(tok.testo, tok)
        self.i += 1
        args: list[Espressione] = []
        if self.corrente.genere != ")":
            while True:
                args.append(self.espressione())
                if self.corrente.genere != ",":
                    break
                self.i += 1
        self.simbolo(")")
        return Chiamata(tok.testo, tuple(args), tok)


def analizza(testo: str) -> tuple[Procedura, ...]:
    return Parser(lessico(testo)).programma()


def verifica_tipi(procedure: tuple[Procedura, ...]) -> dict[str, Procedura]:
    tabella: dict[str, Procedura] = {}
    for proc in procedure:
        if proc.nome in tabella:
            if proc.nome == "principale":
                raise Diagnosi("TALE-E-TALEC-INGRESSO-003", proc.token, "procedura principale duplicata")
            raise Diagnosi("TALE-E-TALEC-NOME-002", proc.token, "procedura duplicata")
        if proc.nome == "principale" and (proc.parametri or proc.tipo_risultato != "Intero"):
            raise Diagnosi("TALE-E-TALEC-INGRESSO-002", proc.token, "firma di principale non valida")
        visti: set[str] = set()
        for par in proc.parametri:
            if par.nome in visti:
                raise Diagnosi("TALE-E-TALEC-NOME-003", par.token, "parametro duplicato")
            visti.add(par.nome)
            if par.tipo != "Intero":
                raise Diagnosi("TALE-E-TALEC-TIPO-ARGOMENTI-002", par.token, "tipo del parametro non Intero")
        if proc.tipo_risultato != "Intero":
            raise Diagnosi("TALE-E-TALEC-TIPO-RISULTATO-001", proc.token, "tipo restituito non Intero")
        if proc.corpo is None:
            raise Diagnosi("TALE-E-TALEC-FLUSSO-001", proc.token, "percorso senza restituzione")
        tabella[proc.nome] = proc
    principali = [p for p in procedure if p.nome == "principale"]
    if not principali:
        tok = procedure[0].token if procedure else Token("fine", "", 1, 1)
        raise Diagnosi("TALE-E-TALEC-INGRESSO-001", tok, "procedura principale assente")
    def tipo_expr(expr: Espressione, proc: Procedura) -> str:
        if isinstance(expr, Letterale):
            return "Intero"
        if isinstance(expr, Nome):
            if expr.nome not in {p.nome for p in proc.parametri}:
                raise Diagnosi("TALE-E-TALEC-NOME-004", expr.token, "nome non dichiarato")
            return "Intero"
        if isinstance(expr, Somma):
            tipo_expr(expr.sinistro, proc)
            tipo_expr(expr.destro, proc)
            return "Intero"
        chiamata = expr
        if chiamata.nome not in tabella:
            raise Diagnosi("TALE-E-TALEC-NOME-001", chiamata.token, "procedura non dichiarata")
        firma = tabella[chiamata.nome]
        if len(chiamata.argomenti) != len(firma.parametri):
            raise Diagnosi("TALE-E-TALEC-TIPO-ARGOMENTI-001", chiamata.token, "numero di argomenti errato")
        for arg in chiamata.argomenti:
            tipo_expr(arg, proc)
        return "Intero"

    for proc in procedure:
        assert proc.corpo is not None
        tipo_expr(proc.corpo, proc)

    def chiamate(expr: Espressione) -> set[str]:
        if isinstance(expr, (Letterale, Nome)):
            return set()
        if isinstance(expr, Somma):
            return chiamate(expr.sinistro) | chiamate(expr.destro)
        return {expr.nome} | set().union(*(chiamate(a) for a in expr.argomenti))

    attive: set[str] = set()
    concluse: set[str] = set()

    def visita(nome: str) -> None:
        if nome in attive:
            raise Diagnosi("TALE-E-TALEC-SEMANTICA-FUNZIONE-002", tabella[nome].token, "ricorsione fuori profilo")
        if nome in concluse:
            return
        attive.add(nome)
        corpo = tabella[nome].corpo
        assert corpo is not None
        for destinazione in chiamate(corpo):
            visita(destinazione)
        attive.remove(nome)
        concluse.add(nome)

    for nome in tabella:
        visita(nome)
    return tabella


def forma_ir(procedure: tuple[Procedura, ...]) -> bytes:
    def expr(e: Espressione) -> dict:
        if isinstance(e, Letterale):
            return {"forma": "letterale", "tipo": "Intero", "valore": e.valore}
        if isinstance(e, Nome):
            return {"forma": "parametro", "tipo": "Intero", "nome": e.nome}
        if isinstance(e, Somma):
            return {"forma": "somma", "tipo": "Intero", "operandi": [expr(e.sinistro), expr(e.destro)]}
        return {"forma": "chiamata", "tipo": "Intero", "procedura": e.nome, "argomenti": [expr(a) for a in e.argomenti]}

    doc = {"formato": "TALE-0-funzioni-v1", "procedure": []}
    for p in procedure:
        assert p.corpo is not None
        doc["procedure"].append({
            "nome": p.nome,
            "parametri": [{"nome": x.nome, "tipo": x.tipo} for x in p.parametri],
            "risultato": p.tipo_risultato,
            "corpo": {"forma": "restituzione", "espressione": expr(p.corpo)},
        })
    return (json.dumps(doc, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def valuta(tabella: dict[str, Procedura], nome: str, args: tuple[int, ...]) -> int:
    proc = tabella[nome]
    ambiente = dict(zip((p.nome for p in proc.parametri), args, strict=True))

    def ev(e: Espressione) -> int:
        if isinstance(e, Letterale): return e.valore
        if isinstance(e, Nome): return ambiente[e.nome]
        if isinstance(e, Somma): return ev(e.sinistro) + ev(e.destro)
        return valuta(tabella, e.nome, tuple(ev(a) for a in e.argomenti))

    assert proc.corpo is not None
    return ev(proc.corpo)


def _w(n: int) -> bytes:
    return struct.pack("<I", n)


class A64:
    def __init__(self, procedure: tuple[Procedura, ...]) -> None:
        self.procedure = procedure
        self.codice = bytearray()
        self.etichette: dict[str, int] = {}
        self.chiamate: list[tuple[int, str]] = []

    def emetti(self, parola: int) -> None:
        self.codice += _w(parola)

    def bl(self, nome: str) -> None:
        self.chiamate.append((len(self.codice), nome))
        self.emetti(0x94000000)

    def espressione(self, e: Espressione, parametri: tuple[Parametro, ...]) -> None:
        if isinstance(e, Letterale):
            self.emetti(0xD2800000 | (e.valore << 5))
        elif isinstance(e, Nome):
            indice = [p.nome for p in parametri].index(e.nome)
            self.emetti(0xAA1303E0 if indice == 0 else 0xAA1403E0)
        elif isinstance(e, Somma):
            self.espressione(e.sinistro, parametri)
            self.emetti(0xF81F0FE0)  # str x0,[sp,#-16]!
            self.espressione(e.destro, parametri)
            self.emetti(0xF84107E1)  # ldr x1,[sp],#16
            self.emetti(0x8B000020)  # add x0,x1,x0
        else:
            if len(e.argomenti) > 2:
                raise Diagnosi("TALE-E-TALEC-ABI-001", e.token, "il profilo AArch64 iniziale ammette al massimo due argomenti")
            if e.argomenti:
                self.espressione(e.argomenti[0], parametri)
                self.emetti(0xF81F0FE0)
            if len(e.argomenti) == 2:
                self.espressione(e.argomenti[1], parametri)
                self.emetti(0xAA0003E1)
            if e.argomenti:
                self.emetti(0xF84107E0)
            self.bl(e.nome)

    def costruisci(self) -> tuple[bytes, dict[str, int]]:
        self.etichette["_inizio"] = 0
        self.bl("principale")
        self.emetti(0xD2800030)  # movz x16,#1
        self.emetti(0xD4001001)  # svc #0x80
        for proc in self.procedure:
            self.etichette[proc.nome] = len(self.codice)
            self.emetti(0xA9BE7BFD)  # stp x29,x30,[sp,#-32]!
            self.emetti(0xA90153F3)  # stp x19,x20,[sp,#16]
            self.emetti(0x910003FD)  # mov x29,sp
            self.emetti(0xAA0003F3)  # mov x19,x0
            self.emetti(0xAA0103F4)  # mov x20,x1
            assert proc.corpo is not None
            self.espressione(proc.corpo, proc.parametri)
            self.emetti(0xA94153F3)  # ldp x19,x20,[sp,#16]
            self.emetti(0xA8C27BFD)  # ldp x29,x30,[sp],#32
            self.emetti(0xD65F03C0)  # ret
        for pos, nome in self.chiamate:
            delta = self.etichette[nome] - pos
            if delta % 4 or not -(1 << 27) <= delta < (1 << 27):
                raise RuntimeError("BL fuori intervallo")
            imm26 = (delta // 4) & 0x03FFFFFF
            self.codice[pos:pos + 4] = _w(0x94000000 | imm26)
        return bytes(self.codice), dict(self.etichette)


def crea_talo(codice: bytes, simboli: dict[str, int]) -> bytes:
    nomi = ["_inizio"] + sorted(n for n in simboli if n != "_inizio")
    stringhe = bytearray(b"\0")
    indici: dict[str, int] = {}
    for nome in nomi:
        indici[nome] = len(stringhe)
        stringhe += nome.encode() + b"\0"
    records = bytearray()
    for nome in nomi:
        records += struct.pack("<IIQII", indici[nome], 0, simboli[nome], 2, 1)
    off_codice = 128
    off_simboli = (off_codice + len(codice) + 7) & ~7
    off_stringhe = (off_simboli + len(records) + 7) & ~7
    dimensione = off_stringhe + len(stringhe)
    header = struct.pack("<4sHHHHIQ", b"TALO", 1, 1, 1, 3, 0, dimensione) + b"\0" * 8
    descrittori = b"".join((
        struct.pack("<IIQQII", 1, 3, off_codice, len(codice), 4, 0),
        struct.pack("<IIQQII", 2, 2, off_simboli, len(records), 8, 0),
        struct.pack("<IIQQII", 4, 2, off_stringhe, len(stringhe), 1, 0),
    ))
    blob = bytearray(header + descrittori)
    blob += b"\0" * (off_codice - len(blob)) + codice
    blob += b"\0" * (off_simboli - len(blob)) + records
    blob += b"\0" * (off_stringhe - len(blob)) + stringhe
    azzerato = bytearray(blob)
    azzerato[24:32] = b"\0" * 8
    blob[24:32] = struct.pack("<Q", binascii.crc32(azzerato) & 0xFFFFFFFF)
    return bytes(blob)


def carica_modulo(nome: str, path: Path):
    spec = importlib.util.spec_from_file_location(nome, path)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def crea_macho(codice: bytes) -> bytes:
    ref = carica_modulo("macho_funzioni_ref", MACHO_REF)
    ref.PAYLOAD = codice
    return ref.build_macho()[0]


def leggi_manifesto() -> list[tuple[Path, str]]:
    casi: list[tuple[Path, str]] = []
    file_corrente: str | None = None
    for raw in (NEGATIVI / "manifesto.yml").read_text().splitlines():
        line = raw.strip()
        if line.startswith("- file:"):
            file_corrente = line.split(":", 1)[1].strip()
        elif line.startswith("errore:") and file_corrente:
            casi.append((NEGATIVI / file_corrente, line.split(":", 1)[1].strip()))
            file_corrente = None
    return casi


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="store_true", help="firma ed esegue il Mach-O su Apple Silicon")
    args = ap.parse_args()
    positivi = sorted(p for p in VETTORI.glob("*.tale"))
    errori: list[str] = []
    for path in positivi:
        try:
            procedure = analizza(path.read_text())
            tabella = verifica_tipi(procedure)
            valore = valuta(tabella, "principale", ())
            ir1 = forma_ir(procedure)
            ir2 = forma_ir(procedure)
            if valore != 42 or ir1 != ir2:
                errori.append(f"{path.name}: valore/RI inattesi")
            codice, simboli = A64(procedure).costruisci()
            talo = crea_talo(codice, simboli)
            if talo[:4] != b"TALO" or len(codice) % 4:
                errori.append(f"{path.name}: AArch64/TALO non validi")
        except Exception as exc:  # resoconto compatto dell'intero corpus
            errori.append(f"{path.name}: {exc}")
    for path, atteso in leggi_manifesto():
        try:
            procedure = analizza(path.read_text())
            tabella = verifica_tipi(procedure)
            valore = valuta(tabella, "principale", ())
            if not 0 <= valore <= 255:
                principale = tabella["principale"]
                raise Diagnosi("TALE-E-TALEC-SEMANTICA-FUNZIONE-001", principale.token, "risultato di principale fuori 0…255")
            errori.append(f"{path.name}: accettato, atteso {atteso}")
        except Diagnosi as exc:
            if exc.codice != atteso:
                errori.append(f"{path.name}: {exc.codice}, atteso {atteso}")
    canonico = analizza((VETTORI / "somma-42.tale").read_text())
    verifica_tipi(canonico)
    codice, simboli = A64(canonico).costruisci()
    talo = crea_talo(codice, simboli)
    validatore_talo = carica_modulo("talo_funzioni_ref", TALO_REF)
    esito_talo = validatore_talo.valida_talo(talo)
    if not esito_talo.ok:
        errori.append(f"TALO: {esito_talo.codice} {esito_talo.dettaglio}")
    parole = [int.from_bytes(codice[i:i + 4], "little") for i in range(0, len(codice), 4)]
    if not any((p & 0xFC000000) == 0x94000000 for p in parole) or 0xD65F03C0 not in parole:
        errori.append("AArch64: BL/RET non osservabili")
    macho = crea_macho(codice)
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    (build / "funzioni-42.tale0.json").write_bytes(forma_ir(canonico))
    (build / "funzioni-42.codice.bin").write_bytes(codice)
    (build / "funzioni-42.talo").write_bytes(talo)
    exe = build / "funzioni-42.macho.pre"
    exe.write_bytes(macho)
    exe.chmod(0o755)
    if args.run:
        subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True)
        rc = subprocess.run([str(exe)], check=False).returncode
        if rc != 42:
            errori.append(f"Mach-O: uscita {rc}, attesa 42")
        else:
            print("OK  Mach-O AArch64 firmato: uscita 42")
    if errori:
        for errore in errori:
            print(f"FAIL {errore}", file=sys.stderr)
        return 1
    print(f"OK  {len(positivi)} positivi, {len(leggi_manifesto())} negativi")
    print(f"OK  TALE-0 deterministica, AArch64 {len(codice)} byte, TALO {len(talo)} byte")
    print("verifica-funzioni-tale OK (oracolo; non talec/taleld)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""seed-emit-strutturato.py — oracolo host: .seed → seedbc v1 strutturato (PNT-0012).

Default: abbassa* (taleas/taleld). Include gli ingressi separati di ``talec``
e del backend funzioni canonico PNT-0318.
"""
from __future__ import annotations
import argparse, importlib.util, struct, sys
from pathlib import Path
from typing import Any
ROOT = Path(__file__).resolve().parent.parent
INTERPRETE = ROOT / "strumenti" / "seed-interprete.py"
SEED_ABBASSA = ROOT / "src" / "seed" / "abbassa.seed"
OUT_BIN = ROOT / "src" / "seed" / "abbassa.seedbc.bin"
OUT_HEX = ROOT / "src" / "seed" / "abbassa.seedbc.hex"
OUT_BIN_TALELD = ROOT / "src" / "seed" / "abbassa-taleld.seedbc.bin"
OUT_HEX_TALELD = ROOT / "src" / "seed" / "abbassa-taleld.seedbc.hex"
OP_PUSH_U8, OP_PUSH_U64 = 0x01, 0x02
OP_CONCAT, OP_ELENCO_VUOTO, OP_DA_BYTE, OP_INDICE = 0x13, 0x14, 0x15, 0x16
OP_CALL, OP_RET = 0x20, 0x21
OP_UGUALE, OP_DIVERSO, OP_MINORE, OP_MAGGIORE = 0x30, 0x31, 0x32, 0x33
OP_SALTO, OP_SALTO_SE_ZERO = 0x34, 0x35
OP_PIU, OP_MENO, OP_PER, OP_DIVISO = 0x40, 0x41, 0x42, 0x43
OP_CARICA, OP_DEPOSITA, OP_HALT = 0x50, 0x51, 0xFE
BINOPS_NAT = {"più": OP_PIU, "meno": OP_MENO, "per": OP_PER, "diviso": OP_DIVISO,
              "uguale": OP_UGUALE, "diverso": OP_DIVERSO, "minore": OP_MINORE, "maggiore": OP_MAGGIORE}

def _load_interprete() -> Any:
    spec = importlib.util.spec_from_file_location("seed_interprete", INTERPRETE)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["seed_interprete"] = mod
    spec.loader.exec_module(mod)
    return mod

def _is_elenco_type(typ: str) -> bool:
    return typ.startswith("Elenco[")

class StructuredEmitter:
    def __init__(
        self,
        si: Any,
        prog: Any,
        *,
        compatta_codice: bool = False,
        compatta_rami_vuoti: bool = False,
        compatta_assegnazioni_inerti: bool = False,
        compatta_assegnazioni_comuni: bool = False,
        compatta_risultati_vuoti: bool = False,
        compatta_letterali_byte: bool = False,
        compatta_letterali_comuni: bool = False,
        compatta_liste_comuni: bool = False,
        compatta_alias_chiamata: bool = False,
        compatta_condizioni_zero: bool = False,
        compatta_chiamate_terminali: bool = False,
        compatta_blocchi_letterali: bool = False,
        compatta_immediati: bool = False,
    ) -> None:
        self.si, self.prog = si, prog
        self.compatta_codice = compatta_codice
        self.compatta_rami_vuoti = compatta_rami_vuoti
        self.compatta_assegnazioni_inerti = compatta_assegnazioni_inerti
        self.compatta_assegnazioni_comuni = compatta_assegnazioni_comuni
        self.compatta_risultati_vuoti = compatta_risultati_vuoti
        self.compatta_letterali_byte = compatta_letterali_byte
        self.compatta_letterali_comuni = compatta_letterali_comuni
        self.compatta_liste_comuni = compatta_liste_comuni
        self.compatta_alias_chiamata = compatta_alias_chiamata
        self.compatta_condizioni_zero = compatta_condizioni_zero
        self.compatta_chiamate_terminali = compatta_chiamate_terminali
        self.compatta_blocchi_letterali = compatta_blocchi_letterali
        self.compatta_immediati = compatta_immediati
        self._assegnazioni_inerti: set[int] = set()
        self._slot_letterali: dict[int, int] = {}
        self._nomi_letterali_globali: dict[int, str] = {}
        self._nomi_liste_globali: dict[tuple[int, ...], str] = {}
        self._nomi_booleani: set[str] = set()
        self._emette_lista_globale = False
        self._usa_ripetizione_byte = False
        self.code = bytearray()
        self.entries: dict[str, int] = {}
        self._call_patches: list[tuple[int, str]] = []
        self.ret_types = {n: r.ret_type for n, r in prog.routines.items()}
    def pos(self) -> int: return len(self.code)
    def raw(self, *bs: int) -> None: self.code.extend(b & 0xFF for b in bs)
    def push_nat(self, v: int) -> None:
        v &= 0xFFFFFFFFFFFFFFFF
        if v <= 0xFF:
            self.raw(OP_PUSH_U8, v)
        elif self.compatta_immediati and v <= 0xFE01:
            # Gli immediati fino a 255×255 sono più corti come prodotto e
            # resto di due byte (5/8 byte invece dei 9 di PUSH_U64).
            quoziente, resto = divmod(v, 0xFF)
            self.raw(OP_PUSH_U8, quoziente, OP_PUSH_U8, 0xFF, OP_PER)
            if resto:
                self.raw(OP_PUSH_U8, resto, OP_PIU)
        else:
            self.raw(OP_PUSH_U64); self.code.extend(struct.pack("<Q", v))
    def carica(self, slot: int) -> None:
        self.raw(OP_CARICA); self.code.extend(struct.pack("<H", slot & 0xFFFF))
    def deposita(self, slot: int) -> None:
        self.raw(OP_DEPOSITA); self.code.extend(struct.pack("<H", slot & 0xFFFF))
    def call_named(self, name: str) -> None:
        off = self.pos(); self.raw(OP_CALL); self.code.extend(b"\x00\x00\x00\x00")
        self._call_patches.append((off, name))
    def salto_named(self, name: str) -> None:
        """Trasferisce il controllo a una procedura senza creare un frame."""
        off = self.pos(); self.raw(OP_SALTO); self.code.extend(b"\x00\x00\x00\x00")
        self._call_patches.append((off, name))
    def salto_placeholder(self, op: int) -> int:
        off = self.pos(); self.raw(op); self.code.extend(b"\x00\x00\x00\x00"); return off
    def termina(self, st: Any) -> bool:
        if isinstance(st, self.si.Restituisce):
            return True
        return (
            isinstance(st, self.si.Se)
            and self.termina(st.then)
            and self.termina(st.altrimenti)
        )
    def autoassegnazione(self, st: Any) -> bool:
        return (
            isinstance(st, self.si.Sia)
            and isinstance(st.expr, self.si.Name)
            and st.expr.name == st.name
        )
    def condizione_totale_semplice(self, expr: Any) -> bool:
        if isinstance(expr, (self.si.LitNum, self.si.Name)):
            return True
        return (
            isinstance(expr, self.si.BinOp)
            and expr.op in {"uguale", "diverso", "minore", "maggiore"}
            and self.condizione_totale_semplice(expr.left)
            and self.condizione_totale_semplice(expr.right)
        )
    def espressione_booleana(self, expr: Any, nomi: set[str] | None = None) -> bool:
        """Riconosce soltanto espressioni Naturale64 provatamente in {0, 1}."""
        booleani = self._nomi_booleani if nomi is None else nomi
        if isinstance(expr, self.si.LitNum):
            return expr.value in {0, 1}
        if isinstance(expr, self.si.Name):
            return expr.name in booleani
        if not isinstance(expr, self.si.BinOp):
            return False
        if expr.op in {"uguale", "diverso", "minore", "maggiore"}:
            return True
        if expr.op == "più" and self.casi_uguaglianza_disgiunti(expr) is not None:
            return True
        if expr.op == "per":
            return self.espressione_booleana(
                expr.left, booleani
            ) and self.espressione_booleana(expr.right, booleani)
        return (
            expr.op == "meno"
            and isinstance(expr.left, self.si.LitNum)
            and expr.left.value == 1
            and self.espressione_booleana(expr.right, booleani)
        )
    def casi_uguaglianza_disgiunti(
        self, expr: Any
    ) -> tuple[str, frozenset[int]] | None:
        """Estrae somme di confronti ``x == costante`` mutuamente esclusivi."""
        if isinstance(expr, self.si.BinOp) and expr.op == "più":
            sinistra = self.casi_uguaglianza_disgiunti(expr.left)
            destra = self.casi_uguaglianza_disgiunti(expr.right)
            if (
                sinistra is None
                or destra is None
                or sinistra[0] != destra[0]
                or not sinistra[1].isdisjoint(destra[1])
            ):
                return None
            return sinistra[0], sinistra[1] | destra[1]
        if not isinstance(expr, self.si.BinOp) or expr.op != "uguale":
            return None
        if isinstance(expr.left, self.si.LitNum) == isinstance(
            expr.right, self.si.LitNum
        ):
            return None
        if isinstance(expr.left, self.si.LitNum):
            valore, discriminante = expr.left.value, expr.right
        else:
            valore, discriminante = expr.right.value, expr.left
        return repr(discriminante), frozenset((valore,))
    def nomi_booleani(self, routine: Any) -> set[str]:
        """Trova locali le cui assegnazioni conservano sempre un valore logico."""
        assegnazioni: dict[str, list[Any]] = {}

        def visita(node: Any) -> None:
            if isinstance(node, self.si.Sia):
                assegnazioni.setdefault(node.name, []).append(node.expr)
                visita(node.expr)
                return
            if isinstance(node, self.si.Restituisce):
                visita(node.expr)
                return
            if isinstance(node, self.si.Se):
                visita(node.cond)
                visita(node.then)
                visita(node.altrimenti)
                return
            if isinstance(node, self.si.Mentre):
                visita(node.cond)
                for elemento in node.body:
                    visita(elemento)
                return
            if isinstance(node, self.si.Call):
                for argomento in node.args:
                    visita(argomento)
                return
            if isinstance(node, self.si.ListLit):
                for elemento in node.elems:
                    visita(elemento)
                return
            if isinstance(node, self.si.Index):
                visita(node.base)
                visita(node.index)
                return
            if isinstance(node, self.si.BinOp):
                visita(node.left)
                visita(node.right)

        for istruzione in routine.body:
            visita(istruzione)
        candidati = set(assegnazioni) - {nome for nome, _ in routine.params}
        cambiato = True
        while cambiato:
            cambiato = False
            for nome in tuple(candidati):
                espressioni = [
                    expr
                    for expr in assegnazioni[nome]
                    if not (isinstance(expr, self.si.Name) and expr.name == nome)
                ]
                if not espressioni or any(
                    not self.espressione_booleana(expr, candidati)
                    for expr in espressioni
                ):
                    candidati.remove(nome)
                    cambiato = True
        fondati: set[str] = set()
        cambiato = True
        while cambiato:
            cambiato = False
            for nome in candidati - fondati:
                if any(
                    self.espressione_booleana(expr, fondati)
                    for expr in assegnazioni[nome]
                    if not (isinstance(expr, self.si.Name) and expr.name == nome)
                ):
                    fondati.add(nome)
                    cambiato = True
        return candidati & fondati
    def patch_rel(self, op_off: int, dest: int) -> None:
        struct.pack_into("<i", self.code, op_off + 1, dest - (op_off + 5))
    def patch_calls(self) -> None:
        for op_off, name in self._call_patches:
            if name not in self.entries: raise RuntimeError(f"call assente: {name}")
            self.patch_rel(op_off, self.entries[name])
    def collect_slots(self, routine: Any) -> dict[str, int]:
        slots = {n: i for i, (n, _) in enumerate(routine.params)}
        next_slot = len(routine.params)
        def walk(node: Any) -> None:
            nonlocal next_slot
            if isinstance(node, self.si.Sia):
                if node.name not in slots:
                    slots[node.name] = next_slot; next_slot += 1
                walk(node.expr); return
            if isinstance(node, self.si.Restituisce): walk(node.expr); return
            if isinstance(node, self.si.Se):
                walk(node.cond); walk(node.then); walk(node.altrimenti); return
            if isinstance(node, self.si.Mentre):
                walk(node.cond)
                for s in node.body: walk(s)
                return
            if isinstance(node, self.si.Call):
                for a in node.args: walk(a); return
            if isinstance(node, self.si.ListLit):
                for e in node.elems: walk(e); return
            if isinstance(node, self.si.Index):
                walk(node.base); walk(node.index); return
            if isinstance(node, self.si.BinOp):
                walk(node.left); walk(node.right); return
        for st in routine.body: walk(st)
        if next_slot > 64: raise RuntimeError(f"troppi slot in {routine.name}")
        return slots
    def assegnazioni_inerti(self, routine: Any) -> set[int]:
        """Individua assegnazioni locali totali morte con analisi all'indietro.

        L'ottimizzazione resta volutamente stretta: elimina soltanto copie e
        letterali non osservati. Chiamate, indicizzazioni e calcoli continuano
        a essere valutati anche quando il valore assegnato non viene riusato.
        """
        inerti: set[int] = set()

        def nomi(expr: Any, destinazione: set[str]) -> None:
            if isinstance(expr, self.si.Name):
                destinazione.add(expr.name)
                return
            if isinstance(expr, self.si.Call):
                for argomento in expr.args:
                    nomi(argomento, destinazione)
                return
            if isinstance(expr, self.si.ListLit):
                for elemento in expr.elems:
                    nomi(elemento, destinazione)
                return
            if isinstance(expr, self.si.Index):
                nomi(expr.base, destinazione)
                nomi(expr.index, destinazione)
                return
            if isinstance(expr, self.si.BinOp):
                nomi(expr.left, destinazione)
                nomi(expr.right, destinazione)

        def visita(st: Any, vive_dopo: set[str], *, marca: bool = True) -> set[str]:
            if isinstance(st, self.si.Sia):
                dipendenze: set[str] = set()
                nomi(st.expr, dipendenze)
                vive_prima = set(vive_dopo)
                osservata = st.name in vive_prima
                vive_prima.discard(st.name)
                if (
                    not osservata
                    and isinstance(st.expr, (self.si.LitNum, self.si.Name))
                ):
                    if marca:
                        inerti.add(id(st))
                    return vive_prima
                vive_prima.update(dipendenze)
                return vive_prima
            if isinstance(st, self.si.Restituisce):
                vive_prima: set[str] = set()
                nomi(st.expr, vive_prima)
                return vive_prima
            if isinstance(st, self.si.Se):
                vive_prima = visita(st.then, set(vive_dopo), marca=marca)
                vive_prima.update(visita(st.altrimenti, set(vive_dopo), marca=marca))
                nomi(st.cond, vive_prima)
                return vive_prima
            if isinstance(st, self.si.Mentre):
                # Punto fisso conservativo: durante il calcolo non marchiare,
                # poi visita una volta con l'insieme stabile.
                testa = set(vive_dopo)
                nomi(st.cond, testa)
                cambiata = True
                while cambiata:
                    corpo = set(testa)
                    for elemento in reversed(st.body):
                        corpo = visita(elemento, corpo, marca=False)
                    nuovo = set(vive_dopo)
                    nuovo.update(corpo)
                    nomi(st.cond, nuovo)
                    cambiata = nuovo != testa
                    testa = nuovo
                corpo = set(testa)
                for elemento in reversed(st.body):
                    corpo = visita(elemento, corpo, marca=marca)
                testa.update(corpo)
                return testa
            raise RuntimeError(type(st).__name__)

        vive: set[str] = set()
        for elemento in reversed(routine.body):
            vive = visita(elemento, vive)
        return inerti
    def param_types(self, routine: Any) -> dict[str, str]:
        return {n: t for n, t in routine.params}
    def frequenze_letterali(self, routine: Any) -> dict[int, int]:
        """Conta gli immediati u64 emessi come espressioni autonome.

        I letterali dentro liste restano esclusi: la compattazione a parole da
        otto byte li tratta come un'unica codifica e non come espressioni.
        """
        frequenze: dict[int, int] = {}

        def walk(node: Any) -> None:
            if isinstance(node, self.si.LitNum):
                if node.value > 0xFF:
                    frequenze[node.value] = frequenze.get(node.value, 0) + 1
                return
            if isinstance(node, self.si.ListLit):
                return
            if isinstance(node, self.si.Sia):
                walk(node.expr)
                return
            if isinstance(node, self.si.Restituisce):
                walk(node.expr)
                return
            if isinstance(node, self.si.Se):
                walk(node.cond)
                walk(node.then)
                walk(node.altrimenti)
                return
            if isinstance(node, self.si.Mentre):
                walk(node.cond)
                for elemento in node.body:
                    walk(elemento)
                return
            if isinstance(node, self.si.Call):
                for argomento in node.args:
                    walk(argomento)
                return
            if isinstance(node, self.si.Index):
                walk(node.base)
                walk(node.index)
                return
            if isinstance(node, self.si.BinOp):
                walk(node.left)
                walk(node.right)

        for istruzione in routine.body:
            walk(istruzione)
        return frequenze

    def letterali_comuni(self, routine: Any) -> list[int]:
        """Trova immediati ripetuti che conviene caricare da uno slot."""
        return [
            valore
            for valore, frequenza in sorted(
                self.frequenze_letterali(routine).items()
            )
            if frequenza >= 4
        ]
    def expr_type(self, expr: Any, types: dict[str, str]) -> str:
        if isinstance(expr, self.si.LitNum): return "Naturale64"
        if isinstance(expr, self.si.Name): return types.get(expr.name, "Naturale64")
        if isinstance(expr, self.si.ListLit): return "Elenco[Byte]"
        if isinstance(expr, self.si.Index): return "Naturale64"
        if isinstance(expr, self.si.Call): return self.ret_types.get(expr.name, "Naturale64")
        if isinstance(expr, self.si.BinOp) and expr.op == "più":
            if _is_elenco_type(self.expr_type(expr.left, types)) or _is_elenco_type(self.expr_type(expr.right, types)):
                return "Elenco[Byte]"
        return "Naturale64"
    def espandi_alias_chiamata(
        self, name: str, args: list[Any]
    ) -> tuple[str, list[Any]]:
        """Elimina involucri che inoltrano i parametri e aggiungono costanti."""
        if not self.compatta_alias_chiamata:
            return name, args
        visitati: set[str] = set()
        while name not in visitati and name in self.prog.routines:
            visitati.add(name)
            if not (name.startswith("Talec") and name.endswith("Frontend")):
                break
            routine = self.prog.routines[name]
            if len(routine.body) != 1 or not isinstance(
                routine.body[0], self.si.Restituisce
            ):
                break
            chiamata = routine.body[0].expr
            if not isinstance(chiamata, self.si.Call):
                break
            nomi_parametri = [parametro for parametro, _ in routine.params]
            if len(chiamata.args) < len(nomi_parametri):
                break
            inoltrati = chiamata.args[:len(nomi_parametri)]
            if any(
                not isinstance(argomento, self.si.Name)
                or argomento.name != nomi_parametri[indice]
                for indice, argomento in enumerate(inoltrati)
            ):
                break
            costanti = chiamata.args[len(nomi_parametri):]
            if any(
                not isinstance(argomento, self.si.LitNum)
                or argomento.value > 15
                for argomento in costanti
            ):
                break
            name = chiamata.name
            args = list(args) + list(costanti)
        return name, args
    def emit_expr(self, expr: Any, slots: dict[str, int], types: dict[str, str]) -> None:
        if isinstance(expr, self.si.LitNum):
            if expr.value in self._slot_letterali:
                self.carica(self._slot_letterali[expr.value])
            elif expr.value in self._nomi_letterali_globali:
                self.call_named(self._nomi_letterali_globali[expr.value])
            else:
                self.push_nat(expr.value)
            return
        if isinstance(expr, self.si.Name): self.carica(slots[expr.name]); return
        if isinstance(expr, self.si.ListLit):
            chiave_lista = tuple(
                elemento.value & 0xFF
                for elemento in expr.elems
                if isinstance(elemento, self.si.LitNum)
            )
            if (
                not self._emette_lista_globale
                and len(chiave_lista) == len(expr.elems)
                and chiave_lista in self._nomi_liste_globali
            ):
                self.call_named(self._nomi_liste_globali[chiave_lista])
                return
            if (
                self.compatta_letterali_byte
                and len(expr.elems) >= 8
                and all(isinstance(elemento, self.si.LitNum) for elemento in expr.elems)
            ):
                valori = [elemento.value & 0xFF for elemento in expr.elems]
                primo = True
                fine_512 = (
                    len(valori) - (len(valori) % 64)
                    if self.compatta_blocchi_letterali
                    else 0
                )
                for offset in range(0, fine_512, 64):
                    for parola in range(8):
                        inizio = offset + (parola * 8)
                        self.push_nat(int.from_bytes(bytes(valori[inizio : inizio + 8]), "little"))
                    self.call_named("Pack512F0")
                    if not primo:
                        self.raw(OP_CONCAT)
                    primo = False
                fine_256 = (
                    fine_512 + ((len(valori) - fine_512) // 32 * 32)
                    if self.compatta_blocchi_letterali
                    else 0
                )
                for offset in range(fine_512, fine_256, 32):
                    for parola in range(4):
                        inizio = offset + (parola * 8)
                        self.push_nat(int.from_bytes(bytes(valori[inizio : inizio + 8]), "little"))
                    self.call_named("Pack256F0")
                    if not primo:
                        self.raw(OP_CONCAT)
                    primo = False
                fine_compatta = fine_256 + ((len(valori) - fine_256) // 8 * 8)
                for offset in range(fine_256, fine_compatta, 8):
                    self.push_nat(int.from_bytes(bytes(valori[offset : offset + 8]), "little"))
                    self.call_named("Pack64F0")
                    if not primo:
                        self.raw(OP_CONCAT)
                    primo = False
                for valore in valori[fine_compatta:]:
                    self.push_nat(valore)
                    self.raw(OP_DA_BYTE)
                    if not primo:
                        self.raw(OP_CONCAT)
                    primo = False
                return
            if self.compatta_blocchi_letterali and expr.elems:
                # DA_BYTE produce già un elenco unitario: il primo elemento
                # non richiede quindi ELENCO_VUOTO seguito da CONCAT.
                self.emit_expr(expr.elems[0], slots, types)
                self.raw(OP_DA_BYTE)
                for elemento in expr.elems[1:]:
                    self.emit_expr(elemento, slots, types)
                    self.raw(OP_DA_BYTE, OP_CONCAT)
                return
            self.raw(OP_ELENCO_VUOTO)
            for e in expr.elems:
                self.emit_expr(e, slots, types); self.raw(OP_DA_BYTE); self.raw(OP_CONCAT)
            return
        if isinstance(expr, self.si.Index):
            self.emit_expr(expr.base, slots, types); self.emit_expr(expr.index, slots, types); self.raw(OP_INDICE); return
        if isinstance(expr, self.si.Call):
            nome_chiamata, argomenti = self.espandi_alias_chiamata(
                expr.name, list(expr.args)
            )
            if not self.compatta_risultati_vuoti and nome_chiamata in {
                "ErroreSintassiF0", "RisultatoVuotoF0"
            }:
                for a in argomenti:
                    self.emit_expr(a, slots, types)
                if nome_chiamata == "ErroreSintassiF0":
                    self.push_nat(1102)
                self.raw(OP_ELENCO_VUOTO)
                self.push_nat(0)
                self.call_named("RisultatoF0")
                return
            for a in argomenti: self.emit_expr(a, slots, types)
            self.call_named(nome_chiamata); return
        if isinstance(expr, self.si.BinOp):
            if expr.op == "più" and (_is_elenco_type(self.expr_type(expr.left, types)) or _is_elenco_type(self.expr_type(expr.right, types))):
                self.emit_expr(expr.left, slots, types); self.emit_expr(expr.right, slots, types); self.raw(OP_CONCAT); return
            op = BINOPS_NAT.get(expr.op)
            if op is None: raise RuntimeError(f"op: {expr.op}")
            self.emit_expr(expr.left, slots, types); self.emit_expr(expr.right, slots, types); self.raw(op); return
        raise RuntimeError(type(expr).__name__)
    def emit_condizione(self, expr: Any, slots: dict[str, int], types: dict[str, str]) -> None:
        """Emette il valore di verità consumato immediatamente da JZ."""
        if self.compatta_condizioni_zero and isinstance(expr, self.si.BinOp):
            diretto = (
                expr.op in {"diverso", "maggiore"}
                and isinstance(expr.right, self.si.LitNum)
                and expr.right.value == 0
            )
            diretto = diretto or (
                expr.op in {"diverso", "minore"}
                and isinstance(expr.left, self.si.LitNum)
                and expr.left.value == 0
            )
            if diretto:
                # Naturale64 e Byte non hanno valori negativi: nei salti
                # condizionali ``x > 0``, ``0 < x`` e ``x != 0`` hanno la
                # stessa verità di ``x`` e non richiedono un confronto.
                altro = expr.left if isinstance(expr.right, self.si.LitNum) else expr.right
                self.emit_expr(altro, slots, types)
                return
            uno_booleano = (
                expr.op == "uguale"
                and isinstance(expr.right, self.si.LitNum)
                and expr.right.value == 1
                and self.espressione_booleana(expr.left)
            )
            uno_booleano = uno_booleano or (
                expr.op == "uguale"
                and isinstance(expr.left, self.si.LitNum)
                and expr.left.value == 1
                and self.espressione_booleana(expr.right)
            )
            if uno_booleano:
                # Un valore provatamente limitato a zero o uno coincide con
                # il confronto a uno consumato immediatamente dal salto.
                altro = expr.left if isinstance(expr.right, self.si.LitNum) else expr.right
                self.emit_expr(altro, slots, types)
                return
        self.emit_expr(expr, slots, types)
    def emit_stmt(self, st: Any, slots: dict[str, int], types: dict[str, str]) -> None:
        if isinstance(st, self.si.Sia):
            if (
                self.compatta_assegnazioni_inerti
                and id(st) in self._assegnazioni_inerti
            ):
                # Limita l'eliminazione alle due forme totali: chiamate,
                # indicizzazioni e calcoli restano valutati anche se il loro
                # risultato locale non viene poi osservato.
                types[st.name] = st.typ
                return
            if (
                self.compatta_codice
                and isinstance(st.expr, self.si.Name)
                and st.expr.name == st.name
            ):
                types[st.name] = st.typ
                return
            self.emit_expr(st.expr, slots, types); self.deposita(slots[st.name]); types[st.name] = st.typ; return
        if isinstance(st, self.si.Restituisce):
            if self.compatta_chiamate_terminali and isinstance(
                st.expr, self.si.Call
            ):
                nome_chiamata, argomenti = self.espandi_alias_chiamata(
                    st.expr.name, list(st.expr.args)
                )
                if (
                    not self.compatta_risultati_vuoti
                    and nome_chiamata in {"ErroreSintassiF0", "RisultatoVuotoF0"}
                ):
                    for argomento in argomenti:
                        self.emit_expr(argomento, slots, types)
                    if nome_chiamata == "ErroreSintassiF0":
                        self.push_nat(1102)
                    self.raw(OP_ELENCO_VUOTO)
                    self.push_nat(0)
                    self.salto_named("RisultatoF0")
                    return
                for argomento in argomenti:
                    self.emit_expr(argomento, slots, types)
                # Il frame corrente e il suo indirizzo di ritorno possono
                # essere riusati: dopo la chiamata non resta alcun lavoro.
                self.salto_named(nome_chiamata)
                return
            self.emit_expr(st.expr, slots, types); self.raw(OP_RET); return
        if isinstance(st, self.si.Se):
            if (
                self.compatta_condizioni_zero
                and isinstance(st.then, self.si.Sia)
                and isinstance(st.altrimenti, self.si.Sia)
                and st.then.name == st.altrimenti.name
                and st.then.typ == st.altrimenti.typ
                and isinstance(st.then.expr, self.si.LitNum)
                and isinstance(st.altrimenti.expr, self.si.LitNum)
                and {st.then.expr.value, st.altrimenti.expr.value} == {0, 1}
                and self.espressione_booleana(st.cond)
            ):
                # I confronti e i booleani provati producono gia' zero o uno.
                # La selezione 1/0 coincide con la condizione; la forma 0/1
                # con il suo complemento. Entrambi i rami sono letterali e
                # non introducono quindi differenze di valutazione.
                if st.then.expr.value == 0:
                    self.push_nat(1)
                self.emit_expr(st.cond, slots, types)
                if st.then.expr.value == 0:
                    self.raw(OP_MENO)
                self.deposita(slots[st.then.name])
                types[st.then.name] = st.then.typ
                return
            if (
                self.compatta_assegnazioni_inerti
                and id(st.then) in self._assegnazioni_inerti
                and id(st.altrimenti) in self._assegnazioni_inerti
                and self.condizione_totale_semplice(st.cond)
            ):
                # Entrambi i rami producono soltanto assegnazioni morte e la
                # condizione non può fallire: l'intera selezione è inerte.
                types[st.then.name] = st.then.typ
                types[st.altrimenti.name] = st.altrimenti.typ
                return
            if (
                self.compatta_assegnazioni_comuni
                and isinstance(st.then, self.si.Sia)
                and isinstance(st.altrimenti, self.si.Sia)
                and st.then.name == st.altrimenti.name
                and st.then.typ == st.altrimenti.typ
                and st.then.expr == st.altrimenti.expr
                and self.condizione_totale_semplice(st.cond)
            ):
                # La condizione non ha effetti e i due rami assegnano lo
                # stesso valore: emettere direttamente l'assegnazione conserva
                # il comportamento evitando due salti e una copia duplicata.
                self.emit_expr(st.then.expr, slots, types)
                self.deposita(slots[st.then.name])
                types[st.then.name] = st.then.typ
                return
            if (
                self.compatta_assegnazioni_comuni
                and isinstance(st.then, self.si.Sia)
                and isinstance(st.altrimenti, self.si.Sia)
                and st.then.name == st.altrimenti.name
                and st.then.typ == st.altrimenti.typ
                and not self.autoassegnazione(st.then)
                and not self.autoassegnazione(st.altrimenti)
            ):
                # Entrambi i rami assegnano lo stesso slot. Lascia sullo stack
                # il valore scelto e depositalo una sola volta al ricongiungimento.
                self.emit_condizione(st.cond, slots, types)
                jz = self.salto_placeholder(OP_SALTO_SE_ZERO)
                self.emit_expr(st.then.expr, slots, types)
                jmp_end = self.salto_placeholder(OP_SALTO)
                self.patch_rel(jz, self.pos())
                self.emit_expr(st.altrimenti.expr, slots, types)
                self.patch_rel(jmp_end, self.pos())
                self.deposita(slots[st.then.name])
                types[st.then.name] = st.then.typ
                return
            self.emit_condizione(st.cond, slots, types)
            jz = self.salto_placeholder(OP_SALTO_SE_ZERO)
            self.emit_stmt(st.then, slots, types)
            if self.compatta_codice and self.termina(st.then):
                self.patch_rel(jz, self.pos())
                if (
                    self.compatta_condizioni_zero
                    and
                    self.compatta_rami_vuoti
                    and self.autoassegnazione(st.altrimenti)
                ):
                    # Il ramo di successo si limita a confermare lo slot dopo
                    # un ramo terminante: non ha effetti ed è irraggiungibile
                    # dal ramo che ha già eseguito RET.
                    types[st.altrimenti.name] = st.altrimenti.typ
                    return
                self.emit_stmt(st.altrimenti, slots, types)
                return
            if self.compatta_rami_vuoti and self.autoassegnazione(st.altrimenti):
                # Il ramo falso e' semanticamente vuoto: entrambe le strade
                # possono ricongiungersi subito dopo il ramo vero. Conserva
                # comunque il tipo dichiarato, usato per scegliere gli opcode
                # delle espressioni successive.
                types[st.altrimenti.name] = st.altrimenti.typ
                self.patch_rel(jz, self.pos())
                return
            jmp_end = self.salto_placeholder(OP_SALTO)
            else_pos = self.pos(); self.patch_rel(jz, else_pos)
            self.emit_stmt(st.altrimenti, slots, types)
            self.patch_rel(jmp_end, self.pos()); return
        if isinstance(st, self.si.Mentre):
            head = self.pos()
            self.emit_condizione(st.cond, slots, types)
            jz = self.salto_placeholder(OP_SALTO_SE_ZERO)
            for s in st.body: self.emit_stmt(s, slots, types)
            back = self.salto_placeholder(OP_SALTO); self.patch_rel(back, head)
            self.patch_rel(jz, self.pos()); return
        raise RuntimeError(type(st).__name__)
    def collect_calls(self, routine: Any) -> list[str]:
        found: list[str] = []

        def walk(node: Any) -> None:
            if isinstance(node, self.si.Sia):
                walk(node.expr)
                return
            if isinstance(node, self.si.Restituisce):
                walk(node.expr)
                return
            if isinstance(node, self.si.Se):
                walk(node.cond)
                walk(node.then)
                walk(node.altrimenti)
                return
            if isinstance(node, self.si.Mentre):
                walk(node.cond)
                for s in node.body:
                    walk(s)
                return
            if isinstance(node, self.si.Call):
                nome_chiamata, argomenti = self.espandi_alias_chiamata(
                    node.name, list(node.args)
                )
                if (
                    not self.compatta_risultati_vuoti
                    and nome_chiamata in {"ErroreSintassiF0", "RisultatoVuotoF0"}
                ):
                    found.append("RisultatoF0")
                else:
                    found.append(nome_chiamata)
                for a in argomenti:
                    walk(a)
                return
            if isinstance(node, self.si.ListLit):
                for e in node.elems:
                    walk(e)
                return
            if isinstance(node, self.si.Index):
                walk(node.base)
                walk(node.index)
                return
            if isinstance(node, self.si.BinOp):
                walk(node.left)
                walk(node.right)
                return

        for st in routine.body:
            walk(st)
        return found

    def reachable_routines(self, ingresso: str) -> list[str]:
        """Chiusura delle procedure raggiungibili da ingresso (F2b-8)."""
        if ingresso not in self.prog.routines:
            raise RuntimeError(f"ingresso assente: {ingresso}")
        ordered: list[str] = []
        seen: set[str] = set()
        stack = [ingresso]
        while stack:
            name = stack.pop()
            if name in seen:
                continue
            if name not in self.prog.routines:
                raise RuntimeError(f"call assente: {name}")
            seen.add(name)
            ordered.append(name)
            for callees in self.collect_calls(self.prog.routines[name]):
                if callees not in seen:
                    stack.append(callees)
        return ordered

    def emit_routine(self, name: str) -> None:
        routine = self.prog.routines[name]
        self.entries[name] = self.pos()
        slots = self.collect_slots(routine); types = self.param_types(routine)
        self._nomi_booleani = self.nomi_booleani(routine)
        self._assegnazioni_inerti = self.assegnazioni_inerti(routine)
        for i in range(len(routine.params) - 1, -1, -1): self.deposita(i)
        self._slot_letterali = {}
        if self.compatta_letterali_comuni:
            prossimo_slot = len(slots)
            for valore in self.letterali_comuni(routine):
                if prossimo_slot >= 64:
                    break
                self._slot_letterali[valore] = prossimo_slot
                self.push_nat(valore)
                self.deposita(prossimo_slot)
                prossimo_slot += 1
        for st in routine.body: self.emit_stmt(st, slots, types)
    def build_entry(self, ingresso: str) -> bytes:
        self.code = bytearray()
        self.entries = {}
        self._call_patches = []
        self._usa_ripetizione_byte = False
        self.entries["_ingresso"] = 0
        self.call_named(ingresso)
        self.raw(OP_HALT)
        routines = self.reachable_routines(ingresso)
        if self.compatta_blocchi_letterali:
            for helper in ("Pack512F0", "Pack256F0", "Pack64F0"):
                if helper not in self.prog.routines:
                    raise RuntimeError(f"{helper} assente per i letterali compatti")
                for name in self.reachable_routines(helper):
                    if name not in routines:
                        routines.append(name)
        self._prepara_letterali_globali(routines)
        self._prepara_liste_globali(routines)
        for name in routines:
            self.emit_routine(name)
        self._emetti_liste_globali()
        self._emetti_letterali_globali()
        self.patch_calls()
        dim = len(self.code)
        header = struct.pack("<4sHHI III Q", b"SBCv", 1, 1, 0, 32, dim, 0, 32 + dim)
        return header + bytes(self.code)

    def build_entry_with_bytes(
        self,
        ingresso: str,
        payload: bytes,
        extra_args: tuple[int, ...] = (),
        *,
        pack_u64: bool = False,
        pack_u256: bool = False,
        pack_u512: bool = False,
        payload_tokens: tuple[bytes, ...] = (),
    ) -> bytes:
        """Materializza un ingresso byte esterno nel solo involucro seedbc."""
        self.code = bytearray()
        self.entries = {}
        self._call_patches = []
        self._usa_ripetizione_byte = False
        self.entries["_ingresso"] = 0
        payload_materializzato = payload
        decodificatore: str | None = None
        if payload_tokens:
            codificato = bytearray()
            posizione = 0
            while posizione < len(payload):
                trovato = next(
                    (
                        (indice, token)
                        for indice, token in enumerate(payload_tokens, start=1)
                        if payload.startswith(token, posizione)
                    ),
                    None,
                )
                if trovato is not None:
                    indice, token = trovato
                    codificato.append(indice)
                    posizione += len(token)
                else:
                    byte = payload[posizione]
                    if byte <= len(payload_tokens):
                        codificato.extend((0, byte))
                    else:
                        codificato.append(byte)
                    posizione += 1
            # La codifica resta un'ottimizzazione dell'involucro, non un
            # requisito dell'ingresso: byte ostili che richiedono escaping
            # non devono trasformare un sorgente corto in un payload più
            # grande. In quel caso materializza direttamente i byte originali.
            # Una riduzione marginale non ripaga il decodificatore raggiungibile
            # nell'artefatto: richiedi anche un margine stabile di 256 byte.
            if len(codificato) + 256 < len(payload):
                payload_materializzato = bytes(codificato)
                decodificatore = "EspandiSorgenteF0"
        self._emit_payload_bytes(
            payload_materializzato,
            pack_u64=pack_u64,
            pack_u256=pack_u256,
            pack_u512=pack_u512,
        )
        if decodificatore is not None:
            self.push_nat(len(payload_materializzato))
            self.call_named(decodificatore)
        self.push_nat(len(payload))
        for value in extra_args:
            self.push_nat(value)
        self.call_named(ingresso)
        self.raw(OP_HALT)
        return self._finalize_external_entry(
            ingresso,
            pack_u64=pack_u64,
            pack_u256=pack_u256,
            pack_u512=pack_u512,
            payload_decoder=decodificatore,
        )

    def build_entry_with_two_bytes(
        self,
        ingresso: str,
        first: bytes,
        second: bytes,
        *,
        pack_u64: bool = False,
    ) -> bytes:
        """Materializza due unità byte esterne ordinate nell'involucro seedbc."""
        self.code = bytearray()
        self.entries = {}
        self._call_patches = []
        self.entries["_ingresso"] = 0
        self._emit_payload_bytes(first, pack_u64=pack_u64)
        self.push_nat(len(first))
        self._emit_payload_bytes(second, pack_u64=pack_u64)
        self.push_nat(len(second))
        self.call_named(ingresso)
        self.raw(OP_HALT)
        return self._finalize_external_entry(ingresso, pack_u64=pack_u64)

    def build_entry_with_three_bytes(
        self,
        ingresso: str,
        first: bytes,
        second: bytes,
        third: bytes,
        *,
        pack_u64: bool = False,
    ) -> bytes:
        """Materializza tre unità byte esterne ordinate nell'involucro seedbc."""
        self.code = bytearray()
        self.entries = {}
        self._call_patches = []
        self.entries["_ingresso"] = 0
        for payload in (first, second, third):
            self._emit_payload_bytes(payload, pack_u64=pack_u64)
            self.push_nat(len(payload))
        self.call_named(ingresso)
        self.raw(OP_HALT)
        return self._finalize_external_entry(ingresso, pack_u64=pack_u64)

    def build_entry_with_four_bytes(
        self,
        ingresso: str,
        first: bytes,
        second: bytes,
        third: bytes,
        fourth: bytes,
        *,
        pack_u64: bool = False,
    ) -> bytes:
        """Materializza quattro unità byte esterne ordinate nell'involucro."""
        self.code = bytearray()
        self.entries = {}
        self._call_patches = []
        self.entries["_ingresso"] = 0
        for payload in (first, second, third, fourth):
            self._emit_payload_bytes(payload, pack_u64=pack_u64)
            self.push_nat(len(payload))
        self.call_named(ingresso)
        self.raw(OP_HALT)
        return self._finalize_external_entry(ingresso, pack_u64=pack_u64)

    def _emit_payload_bytes(
        self,
        payload: bytes,
        *,
        pack_u64: bool,
        pack_u256: bool = False,
        pack_u512: bool = False,
    ) -> None:
        # Il solo involucro a blocchi da 512 bit puo' iniziare direttamente
        # dal primo blocco. Gli altri profili conservano la codifica storica
        # ``elenco_vuoto; ...; concat`` e restano quindi byte-identici.
        limite_letterale = len(payload)
        coda_ripetuta = 0
        if pack_u512 and payload:
            ultimo = payload[-1]
            inizio_coda = len(payload) - 1
            while inizio_coda > 0 and payload[inizio_coda - 1] == ultimo:
                inizio_coda -= 1
            if len(payload) - inizio_coda >= 64:
                limite_letterale = inizio_coda
                coda_ripetuta = len(payload) - inizio_coda
        ha_contenuto = not pack_u512
        if ha_contenuto:
            self.raw(OP_ELENCO_VUOTO)
        packed_512_end = (
            limite_letterale - (limite_letterale % 64) if pack_u512 else 0
        )
        for offset in range(0, packed_512_end, 64):
            for parola in range(8):
                inizio = offset + (parola * 8)
                self.push_nat(
                    int.from_bytes(payload[inizio : inizio + 8], "little")
                )
            self.call_named("Pack512F0")
            if ha_contenuto:
                self.raw(OP_CONCAT)
            ha_contenuto = True
        packed_256_end = packed_512_end
        if pack_u256:
            packed_256_end += (limite_letterale - packed_512_end) // 32 * 32
        for offset in range(packed_512_end, packed_256_end, 32):
            for parola in range(4):
                inizio = offset + (parola * 8)
                self.push_nat(
                    int.from_bytes(payload[inizio : inizio + 8], "little")
                )
            self.call_named("Pack256F0")
            if ha_contenuto:
                self.raw(OP_CONCAT)
            ha_contenuto = True
        # Il raggruppamento a 256 bit usa quattro parole e implica quindi
        # l'impacchettamento a 64 bit dell'eventuale coda completa.
        packed_end = (
            limite_letterale - (limite_letterale % 8)
            if pack_u64 or pack_u256 or pack_u512
            else 0
        )
        for offset in range(packed_256_end, packed_end, 8):
            self.push_nat(int.from_bytes(payload[offset : offset + 8], "little"))
            self.call_named("Pack64F0")
            if ha_contenuto:
                self.raw(OP_CONCAT)
            ha_contenuto = True
        for byte in payload[packed_end:limite_letterale]:
            self.push_nat(byte)
            self.raw(OP_DA_BYTE)
            if ha_contenuto:
                self.raw(OP_CONCAT)
            ha_contenuto = True
        if coda_ripetuta:
            self.push_nat(payload[-1])
            self.push_nat(coda_ripetuta)
            self.call_named("RipetiByteF0")
            if ha_contenuto:
                self.raw(OP_CONCAT)
            ha_contenuto = True
            self._usa_ripetizione_byte = True
        if not ha_contenuto:
            self.raw(OP_ELENCO_VUOTO)

    def _finalize_external_entry(
        self,
        ingresso: str,
        *,
        pack_u64: bool,
        pack_u256: bool = False,
        pack_u512: bool = False,
        payload_decoder: str | None = None,
    ) -> bytes:
        routines = self.reachable_routines(ingresso)
        if payload_decoder is not None:
            if payload_decoder not in self.prog.routines:
                raise RuntimeError(f"{payload_decoder} assente per l'involucro")
            for name in self.reachable_routines(payload_decoder):
                if name not in routines:
                    routines.append(name)
        if pack_u512:
            if "Pack512F0" not in self.prog.routines:
                raise RuntimeError("Pack512F0 assente per l'involucro compatto")
            for name in self.reachable_routines("Pack512F0"):
                if name not in routines:
                    routines.append(name)
        if self._usa_ripetizione_byte:
            if "RipetiByteF0" not in self.prog.routines:
                raise RuntimeError("RipetiByteF0 assente per l'involucro compatto")
            for name in self.reachable_routines("RipetiByteF0"):
                if name not in routines:
                    routines.append(name)
        if pack_u256:
            if "Pack256F0" not in self.prog.routines:
                raise RuntimeError("Pack256F0 assente per l'involucro compatto")
            for name in self.reachable_routines("Pack256F0"):
                if name not in routines:
                    routines.append(name)
        if self.compatta_blocchi_letterali:
            for helper in ("Pack512F0", "Pack256F0"):
                if helper not in self.prog.routines:
                    raise RuntimeError(f"{helper} assente per i letterali compatti")
                for name in self.reachable_routines(helper):
                    if name not in routines:
                        routines.append(name)
        if pack_u64 or pack_u256 or pack_u512 or self.compatta_letterali_byte:
            if "Pack64F0" not in self.prog.routines:
                raise RuntimeError("Pack64F0 assente per l'involucro compatto")
            for name in self.reachable_routines("Pack64F0"):
                if name not in routines:
                    routines.append(name)
        self._prepara_letterali_globali(routines)
        self._prepara_liste_globali(routines)
        for name in routines:
            self.emit_routine(name)
        self._emetti_liste_globali()
        self._emetti_letterali_globali()
        self.patch_calls()
        dim = len(self.code)
        header = struct.pack("<4sHHI III Q", b"SBCv", 1, 1, 0, 32, dim, 0, 32 + dim)
        return header + bytes(self.code)

    def _prepara_letterali_globali(self, routines: list[str]) -> None:
        self._nomi_letterali_globali = {}
        if not self.compatta_letterali_comuni:
            return
        residue: dict[int, int] = {}
        for name in routines:
            for valore, frequenza in self.frequenze_letterali(
                self.prog.routines[name]
            ).items():
                if frequenza < 4:
                    residue[valore] = residue.get(valore, 0) + frequenza
        self._nomi_letterali_globali = {
            valore: f"#letterale:{valore}"
            for valore, frequenza in sorted(residue.items())
            if frequenza >= 3
        }

    def _emetti_letterali_globali(self) -> None:
        for valore, nome in self._nomi_letterali_globali.items():
            self.entries[nome] = self.pos()
            self.push_nat(valore)
            self.raw(OP_RET)

    def _costo_lista_letterale(self, valori: tuple[int, ...]) -> int:
        def costo_immediato(valore: int) -> int:
            if valore <= 0xFF:
                return 2
            if self.compatta_immediati and valore <= 0xFE01:
                return 5 if valore % 0xFF == 0 else 8
            return 9

        if self.compatta_letterali_byte and len(valori) >= 8:
            costo = 0
            primo = True
            fine_512 = (
                len(valori) - (len(valori) % 64)
                if self.compatta_blocchi_letterali
                else 0
            )
            for offset in range(0, fine_512, 64):
                for parola in range(8):
                    inizio = offset + (parola * 8)
                    valore = int.from_bytes(bytes(valori[inizio : inizio + 8]), "little")
                    costo += costo_immediato(valore)
                costo += 5
                if not primo:
                    costo += 1
                primo = False
            fine_256 = (
                fine_512 + ((len(valori) - fine_512) // 32 * 32)
                if self.compatta_blocchi_letterali
                else 0
            )
            for offset in range(fine_512, fine_256, 32):
                for parola in range(4):
                    inizio = offset + (parola * 8)
                    valore = int.from_bytes(bytes(valori[inizio : inizio + 8]), "little")
                    costo += costo_immediato(valore)
                costo += 5
                if not primo:
                    costo += 1
                primo = False
            fine = fine_256 + ((len(valori) - fine_256) // 8 * 8)
            for offset in range(fine_256, fine, 8):
                parola = int.from_bytes(bytes(valori[offset : offset + 8]), "little")
                costo += costo_immediato(parola) + 5
                if not primo:
                    costo += 1
                primo = False
            for valore in valori[fine:]:
                costo += (2 if valore <= 0xFF else 9) + 1
                if not primo:
                    costo += 1
                primo = False
            return costo
        if self.compatta_blocchi_letterali and valori:
            return sum(costo_immediato(valore) + 2 for valore in valori) - 1
        return 1 + sum((2 if valore <= 0xFF else 9) + 2 for valore in valori)

    def _prepara_liste_globali(self, routines: list[str]) -> None:
        self._nomi_liste_globali = {}
        if not self.compatta_liste_comuni:
            return
        frequenze: dict[tuple[int, ...], int] = {}

        def walk(node: Any) -> None:
            if isinstance(node, self.si.ListLit):
                if all(isinstance(elemento, self.si.LitNum) for elemento in node.elems):
                    chiave = tuple(elemento.value & 0xFF for elemento in node.elems)
                    frequenze[chiave] = frequenze.get(chiave, 0) + 1
                for elemento in node.elems:
                    walk(elemento)
                return
            if isinstance(node, self.si.Sia):
                walk(node.expr)
                return
            if isinstance(node, self.si.Restituisce):
                walk(node.expr)
                return
            if isinstance(node, self.si.Se):
                walk(node.cond)
                walk(node.then)
                walk(node.altrimenti)
                return
            if isinstance(node, self.si.Mentre):
                walk(node.cond)
                for elemento in node.body:
                    walk(elemento)
                return
            if isinstance(node, self.si.Call):
                for argomento in node.args:
                    walk(argomento)
                return
            if isinstance(node, self.si.Index):
                walk(node.base)
                walk(node.index)
                return
            if isinstance(node, self.si.BinOp):
                walk(node.left)
                walk(node.right)

        for nome in routines:
            for istruzione in self.prog.routines[nome].body:
                walk(istruzione)
        for indice, (valori, frequenza) in enumerate(sorted(frequenze.items())):
            costo = self._costo_lista_letterale(valori)
            # Corpo condiviso + RET e una CALL per uso devono essere
            # strettamente minori delle copie in linea.
            if frequenza * costo > costo + 1 + (frequenza * 5):
                self._nomi_liste_globali[valori] = f"#lista:{indice}"

    def _emetti_liste_globali(self) -> None:
        self._emette_lista_globale = True
        try:
            for valori, nome in self._nomi_liste_globali.items():
                self.entries[nome] = self.pos()
                letterale = self.si.ListLit(
                    [self.si.LitNum(valore) for valore in valori]
                )
                self.emit_expr(letterale, {}, {})
                self.raw(OP_RET)
        finally:
            self._emette_lista_globale = False

    def build_abbassa(self, ingresso: str = "AbbassaFixture") -> bytes:
        return self.build_entry(ingresso)

def bytes_to_hex_tipografico(data: bytes, width: int = 16) -> str:
    return "\n".join(" ".join(f"{b:02x}" for b in data[i:i+width]) for i in range(0, len(data), width)) + "\n"

def emit_abbassa(*, write: bool, verbose: bool) -> bytes:
    si = _load_interprete()
    prog = si.load_seed(SEED_ABBASSA)
    for need in ("AbbassaFixture", "AbbassaFixtureTaleld", "AbbassaFixtureTalec"):
        if need not in prog.routines:
            raise RuntimeError(f"manca {need}")
    em = StructuredEmitter(si, prog)
    blob = em.build_abbassa("AbbassaFixture")
    em_t = StructuredEmitter(si, prog)
    blob_t = em_t.build_abbassa("AbbassaFixtureTaleld")
    if verbose:
        print(
            f"abbassa.seedbc strutturato: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso=AbbassaFixture"
        )
        print(
            f"abbassa-taleld.seedbc strutturato: {len(blob_t)} byte; "
            f"procs={len(em_t.entries)} ingresso=AbbassaFixtureTaleld"
        )
    if len(blob) > 0x10000 or len(blob_t) > 0x10000:
        raise RuntimeError("oltre FILE_CAP")
    if write:
        OUT_BIN.write_bytes(blob)
        OUT_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
        OUT_BIN_TALELD.write_bytes(blob_t)
        OUT_HEX_TALELD.write_text(
            bytes_to_hex_tipografico(blob_t), encoding="utf-8"
        )
        if verbose:
            print(f"scritto {OUT_BIN}")
            print(f"scritto {OUT_HEX}")
            print(f"scritto {OUT_BIN_TALELD}")
            print(f"scritto {OUT_HEX_TALELD}")
    return blob

SEED_TALEC = ROOT / "src" / "seed" / "talec.seed"
OUT_TALEC_BIN = ROOT / "src" / "seed" / "talec.seedbc.bin"
OUT_TALEC_HEX = ROOT / "src" / "seed" / "talec.seedbc.hex"
OUT_TALEC_TALO_BIN = ROOT / "src" / "seed" / "talec-talo.seedbc.bin"
OUT_TALEC_TALO_HEX = ROOT / "src" / "seed" / "talec-talo.seedbc.hex"
SEED_ABBASSA_TALEC = ROOT / "src" / "seed" / "abbassa.seed"
OUT_ABBASSA_TALEC_BIN = ROOT / "src" / "seed" / "abbassa-talec.seedbc.bin"
OUT_ABBASSA_TALEC_HEX = ROOT / "src" / "seed" / "abbassa-talec.seedbc.hex"
SEED_TALELD = ROOT / "src" / "seed" / "taleld.seed"
OUT_TALELD_STRUTT_BIN = ROOT / "src" / "seed" / "taleld-strutturato.seedbc.bin"
OUT_TALELD_STRUTT_HEX = ROOT / "src" / "seed" / "taleld-strutturato.seedbc.hex"
OUT_ABBASSA_TALELD_STRUTT_BIN = ROOT / "src" / "seed" / "abbassa-taleld-strutturato.seedbc.bin"
OUT_ABBASSA_TALELD_STRUTT_HEX = ROOT / "src" / "seed" / "abbassa-taleld-strutturato.seedbc.hex"
SEED_TALEC_FUNZIONI = ROOT / "src" / "seed" / "talec-funzioni.seed"
SEED_TALEC_FUNZIONI_FRONTEND = ROOT / "src" / "seed" / "talec-funzioni-frontend.seed"
SEED_TALELD_MODULI = ROOT / "src" / "seed" / "taleld-moduli.seed"
SEED_TALEC_MODULI_SORGENTE = ROOT / "src" / "seed" / "talec-moduli-sorgente.seed"
SEED_TALELD_MODULI_MULTIPLI = ROOT / "src" / "seed" / "taleld-moduli-multipli.seed"
SEED_TALEC_MODULI_MULTIPLI_SORGENTE = ROOT / "src" / "seed" / "talec-moduli-multipli-sorgente.seed"
SEED_TALEC_INTERFACCIA_MODULI = ROOT / "src" / "seed" / "talec-interfaccia-moduli.seed"
SEED_TALEC_INTERFACCIA_PUBBLICA = ROOT / "src" / "seed" / "talec-interfaccia-pubblica.seed"
SEED_TALEC_CODEGEN_INTERFACCIA = ROOT / "src" / "seed" / "talec-codegen-interfaccia.seed"
SEED_TALEC_IMPORTI_PARAMETRICI = ROOT / "src" / "seed" / "talec-importi-parametrici.seed"
SEED_TALEC_FIRME_INTERFACCIA = ROOT / "src" / "seed" / "talec-firme-interfaccia.seed"
SEED_TALEC_FIRME_BINARIE = ROOT / "src" / "seed" / "talec-firme-binarie.seed"
SEED_TALEC_TRE_MODULI = ROOT / "src" / "seed" / "talec-tre-moduli.seed"
SEED_TALEC_DIPENDENZA_TRANSITIVA = ROOT / "src" / "seed" / "talec-dipendenza-transitiva.seed"
SEED_TALEC_GRAFO_DIAMANTE = ROOT / "src" / "seed" / "talec-grafo-diamante.seed"
SEED_TALEC_GRAFO_CINQUE = ROOT / "src" / "seed" / "talec-grafo-cinque.seed"
SEED_TALELD_ORDINE_OGGETTI = ROOT / "src" / "seed" / "taleld-ordine-oggetti.seed"
SEED_TALELD_PACCHETTO_OGGETTI = ROOT / "src" / "seed" / "taleld-pacchetto-oggetti.seed"
SEED_TALELD_PACCHETTO_PARAMETRICO = ROOT / "src" / "seed" / "taleld-pacchetto-parametrico.seed"
SEED_TALELD_GRAFO_METADATI = ROOT / "src" / "seed" / "taleld-grafo-metadati.seed"
SEED_TALELD_ORDINAMENTO_TOPOLOGICO = ROOT / "src" / "seed" / "taleld-ordinamento-topologico.seed"
SEED_TALELD_PIANO_PARAMETRICO = ROOT / "src" / "seed" / "taleld-piano-parametrico.seed"
SEED_TALELD_PACCHETTO_TOPOLOGICO = ROOT / "src" / "seed" / "taleld-pacchetto-topologico.seed"
SEED_TALELD_EMISSIONE_GENERALE = ROOT / "src" / "seed" / "taleld-emissione-generale.seed"
OUT_TALEC_FUNZIONI_BIN = ROOT / "src" / "seed" / "talec-funzioni.seedbc.bin"
OUT_TALEC_FUNZIONI_HEX = ROOT / "src" / "seed" / "talec-funzioni.seedbc.hex"
OUT_TALEC_FUNZIONI_MACHO_BIN = ROOT / "src" / "seed" / "talec-funzioni-macho.seedbc.bin"
OUT_TALEC_FUNZIONI_MACHO_HEX = ROOT / "src" / "seed" / "talec-funzioni-macho.seedbc.hex"
OUT_TALEC_FUNZIONI_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-funzioni-frontend.seedbc.bin"
OUT_TALEC_FUNZIONI_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-funzioni-frontend.seedbc.hex"
OUT_TALEC_TALE0_SEMANTICA_BIN = ROOT / "src" / "seed" / "talec-tale0-semantica.seedbc.bin"
OUT_TALEC_TALE0_SEMANTICA_HEX = ROOT / "src" / "seed" / "talec-tale0-semantica.seedbc.hex"
OUT_TALEC_RIG1_BIN = ROOT / "src" / "seed" / "talec-rig1.seedbc.bin"
OUT_TALEC_RIG1_HEX = ROOT / "src" / "seed" / "talec-rig1.seedbc.hex"
OUT_TALEC_RIG1_VALIDATORE_BIN = ROOT / "src" / "seed" / "talec-rig1-validatore.seedbc.bin"
OUT_TALEC_RIG1_VALIDATORE_HEX = ROOT / "src" / "seed" / "talec-rig1-validatore.seedbc.hex"
OUT_TALEC_RIG1_BACKEND_BIN = ROOT / "src" / "seed" / "talec-rig1-backend.seedbc.bin"
OUT_TALEC_RIG1_BACKEND_HEX = ROOT / "src" / "seed" / "talec-rig1-backend.seedbc.hex"
OUT_TALELD_RIG1_BIN = ROOT / "src" / "seed" / "taleld-rig1.seedbc.bin"
OUT_TALELD_RIG1_HEX = ROOT / "src" / "seed" / "taleld-rig1.seedbc.hex"
OUT_TALEC_FUNZIONI_E2E_BIN = ROOT / "src" / "seed" / "talec-funzioni-e2e.seedbc.bin"
OUT_TALEC_FUNZIONI_E2E_HEX = ROOT / "src" / "seed" / "talec-funzioni-e2e.seedbc.hex"
OUT_TALEC_VARIABILI_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-variabili-frontend.seedbc.bin"
OUT_TALEC_VARIABILI_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-variabili-frontend.seedbc.hex"
OUT_TALEC_VARIABILI_E2E_BIN = ROOT / "src" / "seed" / "talec-variabili-e2e.seedbc.bin"
OUT_TALEC_VARIABILI_E2E_HEX = ROOT / "src" / "seed" / "talec-variabili-e2e.seedbc.hex"
OUT_TALEC_SELEZIONE_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-selezione-frontend.seedbc.bin"
OUT_TALEC_SELEZIONE_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-selezione-frontend.seedbc.hex"
OUT_TALEC_SELEZIONE_E2E_BIN = ROOT / "src" / "seed" / "talec-selezione-e2e.seedbc.bin"
OUT_TALEC_SELEZIONE_E2E_HEX = ROOT / "src" / "seed" / "talec-selezione-e2e.seedbc.hex"
OUT_TALEC_CONTROLLO_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-controllo-frontend.seedbc.bin"
OUT_TALEC_CONTROLLO_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-controllo-frontend.seedbc.hex"
OUT_TALEC_CONTROLLO_E2E_BIN = ROOT / "src" / "seed" / "talec-controllo-e2e.seedbc.bin"
OUT_TALEC_CONTROLLO_E2E_HEX = ROOT / "src" / "seed" / "talec-controllo-e2e.seedbc.hex"
OUT_TALEC_RI_MINIMA_BIN = ROOT / "src" / "seed" / "talec-ri-minima.seedbc.bin"
OUT_TALEC_RI_MINIMA_HEX = ROOT / "src" / "seed" / "talec-ri-minima.seedbc.hex"
OUT_TALEC_RI_MINIMA_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-ri-minima-frontend.seedbc.bin"
OUT_TALEC_RI_MINIMA_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-ri-minima-frontend.seedbc.hex"
OUT_TALEC_RI_MINIMA_E2E_BIN = ROOT / "src" / "seed" / "talec-ri-minima-e2e.seedbc.bin"
OUT_TALEC_RI_MINIMA_E2E_HEX = ROOT / "src" / "seed" / "talec-ri-minima-e2e.seedbc.hex"
OUT_TALEC_RI_MINIMA_BACKEND_E2E_BIN = ROOT / "src" / "seed" / "talec-ri-minima-backend-e2e.seedbc.bin"
OUT_TALEC_RI_MINIMA_BACKEND_E2E_HEX = ROOT / "src" / "seed" / "talec-ri-minima-backend-e2e.seedbc.hex"
OUT_TALEC_RI_ESTESA_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-ri-estesa-frontend.seedbc.bin"
OUT_TALEC_RI_ESTESA_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-ri-estesa-frontend.seedbc.hex"
OUT_TALEC_RI_ESTESA_BACKEND_E2E_BIN = ROOT / "src" / "seed" / "talec-ri-estesa-backend-e2e.seedbc.bin"
OUT_TALEC_RI_ESTESA_BACKEND_E2E_HEX = ROOT / "src" / "seed" / "talec-ri-estesa-backend-e2e.seedbc.hex"
OUT_TALEC_PARTE_ANTERIORE_BIN = ROOT / "src" / "seed" / "talec-parte-anteriore.seedbc.bin"
OUT_TALEC_PARTE_ANTERIORE_HEX = ROOT / "src" / "seed" / "talec-parte-anteriore.seedbc.hex"
OUT_TALEC_PARTE_ANTERIORE_COMPONIBILE_BIN = ROOT / "src" / "seed" / "talec-parte-anteriore-componibile.seedbc.bin"
OUT_TALEC_PARTE_ANTERIORE_COMPONIBILE_HEX = ROOT / "src" / "seed" / "talec-parte-anteriore-componibile.seedbc.hex"
OUT_TALEC_PARTE_ANTERIORE_SCALARE_BIN = ROOT / "src" / "seed" / "talec-parte-anteriore-scalare.seedbc.bin"
OUT_TALEC_PARTE_ANTERIORE_SCALARE_HEX = ROOT / "src" / "seed" / "talec-parte-anteriore-scalare.seedbc.hex"
RIFERIMENTO_TALEC_RI_MINIMA = ROOT / "docs" / "normativa" / "vettori" / "ri-minima" / "controllo.rim1.hex"
SORGENTE_TALEC_RI_MINIMA = ROOT / "docs" / "normativa" / "vettori" / "ri-minima" / "controllo.tale"
SORGENTE_TALEC_COMPONIBILE = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "osservazioni-fase-calcolate-risultati-inoltrati.tale"
SORGENTE_TALEC_SCALARE = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "grafo-scalare-visita-coppia.tale"
MAX_SORGENTE_TALEC_SCALARE = 485
SORGENTE_TALEC_MODULO_LIBRERIA = ROOT / "docs" / "normativa" / "vettori" / "moduli" / "libreria.tale"
SORGENTE_TALEC_MODULO_PRINCIPALE = ROOT / "docs" / "normativa" / "vettori" / "moduli" / "principale.tale"
SORGENTE_TALEC_MODULO_MULTIPLO_LIBRERIA = ROOT / "docs" / "normativa" / "vettori" / "moduli-multipli" / "libreria.tale"
SORGENTE_TALEC_MODULO_MULTIPLO_PRINCIPALE = ROOT / "docs" / "normativa" / "vettori" / "moduli-multipli" / "principale.tale"
MAX_SORGENTE_TALEC_MODULO = 512
OUT_TALEC_ITERAZIONE_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-iterazione-frontend.seedbc.bin"
OUT_TALEC_ITERAZIONE_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-iterazione-frontend.seedbc.hex"
OUT_TALEC_ITERAZIONE_E2E_BIN = ROOT / "src" / "seed" / "talec-iterazione-e2e.seedbc.bin"
OUT_TALEC_ITERAZIONE_E2E_HEX = ROOT / "src" / "seed" / "talec-iterazione-e2e.seedbc.hex"
OUT_TALEC_DATI_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-dati-frontend.seedbc.bin"
OUT_TALEC_DATI_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-dati-frontend.seedbc.hex"
OUT_TALEC_DATI_E2E_BIN = ROOT / "src" / "seed" / "talec-dati-e2e.seedbc.bin"
OUT_TALEC_DATI_E2E_HEX = ROOT / "src" / "seed" / "talec-dati-e2e.seedbc.hex"
OUT_TALEC_AGGREGATI_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-aggregati-frontend.seedbc.bin"
OUT_TALEC_AGGREGATI_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-aggregati-frontend.seedbc.hex"
OUT_TALEC_AGGREGATI_E2E_BIN = ROOT / "src" / "seed" / "talec-aggregati-e2e.seedbc.bin"
OUT_TALEC_AGGREGATI_E2E_HEX = ROOT / "src" / "seed" / "talec-aggregati-e2e.seedbc.hex"
OUT_TALEC_PASSAGGIO_AGGREGATI_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-passaggio-aggregati-frontend.seedbc.bin"
OUT_TALEC_PASSAGGIO_AGGREGATI_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-passaggio-aggregati-frontend.seedbc.hex"
OUT_TALEC_PASSAGGIO_AGGREGATI_E2E_BIN = ROOT / "src" / "seed" / "talec-passaggio-aggregati-e2e.seedbc.bin"
OUT_TALEC_PASSAGGIO_AGGREGATI_E2E_HEX = ROOT / "src" / "seed" / "talec-passaggio-aggregati-e2e.seedbc.hex"
OUT_TALEC_MEMORIA_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-memoria-frontend.seedbc.bin"
OUT_TALEC_MEMORIA_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-memoria-frontend.seedbc.hex"
OUT_TALEC_MEMORIA_E2E_BIN = ROOT / "src" / "seed" / "talec-memoria-e2e.seedbc.bin"
OUT_TALEC_MEMORIA_E2E_HEX = ROOT / "src" / "seed" / "talec-memoria-e2e.seedbc.hex"
OUT_TALEC_PRESTITI_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-prestiti-frontend.seedbc.bin"
OUT_TALEC_PRESTITI_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-prestiti-frontend.seedbc.hex"
OUT_TALEC_PRESTITI_E2E_BIN = ROOT / "src" / "seed" / "talec-prestiti-e2e.seedbc.bin"
OUT_TALEC_PRESTITI_E2E_HEX = ROOT / "src" / "seed" / "talec-prestiti-e2e.seedbc.hex"
OUT_TALEC_DOPPIO_PRESTITO_FRONTEND_BIN = ROOT / "src" / "seed" / "talec-doppio-prestito-frontend.seedbc.bin"
OUT_TALEC_DOPPIO_PRESTITO_FRONTEND_HEX = ROOT / "src" / "seed" / "talec-doppio-prestito-frontend.seedbc.hex"
OUT_TALEC_DOPPIO_PRESTITO_E2E_BIN = ROOT / "src" / "seed" / "talec-doppio-prestito-e2e.seedbc.bin"
OUT_TALEC_DOPPIO_PRESTITO_E2E_HEX = ROOT / "src" / "seed" / "talec-doppio-prestito-e2e.seedbc.hex"
OUT_TALEC_MODULO_LIBRERIA_BIN = ROOT / "src" / "seed" / "talec-modulo-libreria.seedbc.bin"
OUT_TALEC_MODULO_LIBRERIA_HEX = ROOT / "src" / "seed" / "talec-modulo-libreria.seedbc.hex"
OUT_TALEC_MODULO_PRINCIPALE_BIN = ROOT / "src" / "seed" / "talec-modulo-principale.seedbc.bin"
OUT_TALEC_MODULO_PRINCIPALE_HEX = ROOT / "src" / "seed" / "talec-modulo-principale.seedbc.hex"
OUT_TALELD_MODULI_BIN = ROOT / "src" / "seed" / "taleld-moduli.seedbc.bin"
OUT_TALELD_MODULI_HEX = ROOT / "src" / "seed" / "taleld-moduli.seedbc.hex"
OUT_TALEC_MODULO_LIBRERIA_SORGENTE_BIN = ROOT / "src" / "seed" / "talec-modulo-libreria-sorgente.seedbc.bin"
OUT_TALEC_MODULO_LIBRERIA_SORGENTE_HEX = ROOT / "src" / "seed" / "talec-modulo-libreria-sorgente.seedbc.hex"
OUT_TALEC_MODULO_PRINCIPALE_SORGENTE_BIN = ROOT / "src" / "seed" / "talec-modulo-principale-sorgente.seedbc.bin"
OUT_TALEC_MODULO_PRINCIPALE_SORGENTE_HEX = ROOT / "src" / "seed" / "talec-modulo-principale-sorgente.seedbc.hex"
OUT_TALEC_MODULI_SORGENTE_E2E_BIN = ROOT / "src" / "seed" / "talec-moduli-sorgente-e2e.seedbc.bin"
OUT_TALEC_MODULI_SORGENTE_E2E_HEX = ROOT / "src" / "seed" / "talec-moduli-sorgente-e2e.seedbc.hex"
OUT_TALEC_MODULI_RIG1_BIN = ROOT / "src" / "seed" / "talec-moduli-rig1.seedbc.bin"
OUT_TALEC_MODULI_RIG1_HEX = ROOT / "src" / "seed" / "talec-moduli-rig1.seedbc.hex"
OUT_TALEC_INTERFACCIA_PUBBLICA_BIN = ROOT / "src" / "seed" / "talec-interfaccia-pubblica.seedbc.bin"
OUT_TALEC_INTERFACCIA_PUBBLICA_HEX = ROOT / "src" / "seed" / "talec-interfaccia-pubblica.seedbc.hex"
OUT_TALEC_OGGETTO_LIBRERIA_INTERFACCIA_BIN = ROOT / "src" / "seed" / "talec-oggetto-libreria-interfaccia.seedbc.bin"
OUT_TALEC_OGGETTO_LIBRERIA_INTERFACCIA_HEX = ROOT / "src" / "seed" / "talec-oggetto-libreria-interfaccia.seedbc.hex"
OUT_TALEC_OGGETTO_PRINCIPALE_INTERFACCIA_BIN = ROOT / "src" / "seed" / "talec-oggetto-principale-interfaccia.seedbc.bin"
OUT_TALEC_OGGETTO_PRINCIPALE_INTERFACCIA_HEX = ROOT / "src" / "seed" / "talec-oggetto-principale-interfaccia.seedbc.hex"
OUT_TALELD_INTERFACCIA_PUBBLICA_BIN = ROOT / "src" / "seed" / "taleld-interfaccia-pubblica.seedbc.bin"
OUT_TALELD_INTERFACCIA_PUBBLICA_HEX = ROOT / "src" / "seed" / "taleld-interfaccia-pubblica.seedbc.hex"
OUT_TALEC_OGGETTO_PRINCIPALE_TRE_INTERFACCIA_BIN = ROOT / "src" / "seed" / "talec-oggetto-principale-tre-interfaccia.seedbc.bin"
OUT_TALEC_OGGETTO_PRINCIPALE_TRE_INTERFACCIA_HEX = ROOT / "src" / "seed" / "talec-oggetto-principale-tre-interfaccia.seedbc.hex"
OUT_TALEC_OGGETTO_MATEMATICA_TRE_INTERFACCIA_BIN = ROOT / "src" / "seed" / "talec-oggetto-matematica-tre-interfaccia.seedbc.bin"
OUT_TALEC_OGGETTO_MATEMATICA_TRE_INTERFACCIA_HEX = ROOT / "src" / "seed" / "talec-oggetto-matematica-tre-interfaccia.seedbc.hex"
OUT_TALEC_OGGETTO_PRINCIPALE_TRANSITIVO_INTERFACCIA_BIN = ROOT / "src" / "seed" / "talec-oggetto-principale-transitivo-interfaccia.seedbc.bin"
OUT_TALEC_OGGETTO_PRINCIPALE_TRANSITIVO_INTERFACCIA_HEX = ROOT / "src" / "seed" / "talec-oggetto-principale-transitivo-interfaccia.seedbc.hex"
OUT_TALELD_TRE_INTERFACCIA_PUBBLICA_BIN = ROOT / "src" / "seed" / "taleld-tre-interfaccia-pubblica.seedbc.bin"
OUT_TALELD_TRE_INTERFACCIA_PUBBLICA_HEX = ROOT / "src" / "seed" / "taleld-tre-interfaccia-pubblica.seedbc.hex"
OUT_TALEC_OGGETTO_PRINCIPALE_DIAMANTE_INTERFACCIA_BIN = ROOT / "src" / "seed" / "talec-oggetto-principale-diamante-interfaccia.seedbc.bin"
OUT_TALEC_OGGETTO_PRINCIPALE_DIAMANTE_INTERFACCIA_HEX = ROOT / "src" / "seed" / "talec-oggetto-principale-diamante-interfaccia.seedbc.hex"
OUT_TALELD_DIAMANTE_INTERFACCIA_PUBBLICA_BIN = ROOT / "src" / "seed" / "taleld-diamante-interfaccia-pubblica.seedbc.bin"
OUT_TALELD_DIAMANTE_INTERFACCIA_PUBBLICA_HEX = ROOT / "src" / "seed" / "taleld-diamante-interfaccia-pubblica.seedbc.hex"
OUT_TALELD_CREA_PACCHETTO_INTERFACCIA_PUBBLICA_BIN = ROOT / "src" / "seed" / "taleld-crea-pacchetto-interfaccia-pubblica.seedbc.bin"
OUT_TALELD_CREA_PACCHETTO_INTERFACCIA_PUBBLICA_HEX = ROOT / "src" / "seed" / "taleld-crea-pacchetto-interfaccia-pubblica.seedbc.hex"
OUT_TALELD_PACCHETTO_INTERFACCIA_PUBBLICA_BIN = ROOT / "src" / "seed" / "taleld-pacchetto-interfaccia-pubblica.seedbc.bin"
OUT_TALELD_PACCHETTO_INTERFACCIA_PUBBLICA_HEX = ROOT / "src" / "seed" / "taleld-pacchetto-interfaccia-pubblica.seedbc.hex"
OUT_TALEC_MODULO_LIBRERIA_MULTIPLA_BIN = ROOT / "src" / "seed" / "talec-modulo-libreria-multipla.seedbc.bin"
OUT_TALEC_MODULO_LIBRERIA_MULTIPLA_HEX = ROOT / "src" / "seed" / "talec-modulo-libreria-multipla.seedbc.hex"
OUT_TALEC_MODULO_PRINCIPALE_MULTIPLO_BIN = ROOT / "src" / "seed" / "talec-modulo-principale-multiplo.seedbc.bin"
OUT_TALEC_MODULO_PRINCIPALE_MULTIPLO_HEX = ROOT / "src" / "seed" / "talec-modulo-principale-multiplo.seedbc.hex"
OUT_TALEC_MODULI_MULTIPLI_E2E_BIN = ROOT / "src" / "seed" / "talec-moduli-multipli-e2e.seedbc.bin"
OUT_TALEC_MODULI_MULTIPLI_E2E_HEX = ROOT / "src" / "seed" / "talec-moduli-multipli-e2e.seedbc.hex"
OUT_TALEC_INTERFACCIA_MATEMATICA_BIN = ROOT / "src" / "seed" / "talec-interfaccia-matematica.seedbc.bin"
OUT_TALEC_INTERFACCIA_MATEMATICA_HEX = ROOT / "src" / "seed" / "talec-interfaccia-matematica.seedbc.hex"
OUT_TALEC_PRINCIPALE_DA_INTERFACCIA_BIN = ROOT / "src" / "seed" / "talec-principale-da-interfaccia.seedbc.bin"
OUT_TALEC_PRINCIPALE_DA_INTERFACCIA_HEX = ROOT / "src" / "seed" / "talec-principale-da-interfaccia.seedbc.hex"
OUT_TALEC_MODULI_INTERFACCIA_E2E_BIN = ROOT / "src" / "seed" / "talec-moduli-interfaccia-e2e.seedbc.bin"
OUT_TALEC_MODULI_INTERFACCIA_E2E_HEX = ROOT / "src" / "seed" / "talec-moduli-interfaccia-e2e.seedbc.hex"
OUT_TALEC_PRINCIPALE_IMPORTI_INVERTITI_BIN = ROOT / "src" / "seed" / "talec-principale-importi-invertiti.seedbc.bin"
OUT_TALEC_PRINCIPALE_IMPORTI_INVERTITI_HEX = ROOT / "src" / "seed" / "talec-principale-importi-invertiti.seedbc.hex"
OUT_TALEC_MODULI_CODEGEN_INTERFACCIA_BIN = ROOT / "src" / "seed" / "talec-moduli-codegen-interfaccia.seedbc.bin"
OUT_TALEC_MODULI_CODEGEN_INTERFACCIA_HEX = ROOT / "src" / "seed" / "talec-moduli-codegen-interfaccia.seedbc.hex"
OUT_TALEC_PRINCIPALE_UN_IMPORTO_BIN = ROOT / "src" / "seed" / "talec-principale-un-importo.seedbc.bin"
OUT_TALEC_PRINCIPALE_UN_IMPORTO_HEX = ROOT / "src" / "seed" / "talec-principale-un-importo.seedbc.hex"
OUT_TALEC_MODULI_IMPORTI_PARAMETRICI_BIN = ROOT / "src" / "seed" / "talec-moduli-importi-parametrici.seedbc.bin"
OUT_TALEC_MODULI_IMPORTI_PARAMETRICI_HEX = ROOT / "src" / "seed" / "talec-moduli-importi-parametrici.seedbc.hex"
OUT_TALEC_INTERFACCIA_FIRME_BIN = ROOT / "src" / "seed" / "talec-interfaccia-firme.seedbc.bin"
OUT_TALEC_INTERFACCIA_FIRME_HEX = ROOT / "src" / "seed" / "talec-interfaccia-firme.seedbc.hex"
OUT_TALEC_PRINCIPALE_FIRMA_NULLARIA_BIN = ROOT / "src" / "seed" / "talec-principale-firma-nullaria.seedbc.bin"
OUT_TALEC_PRINCIPALE_FIRMA_NULLARIA_HEX = ROOT / "src" / "seed" / "talec-principale-firma-nullaria.seedbc.hex"
OUT_TALEC_MODULI_FIRMA_NULLARIA_BIN = ROOT / "src" / "seed" / "talec-moduli-firma-nullaria.seedbc.bin"
OUT_TALEC_MODULI_FIRMA_NULLARIA_HEX = ROOT / "src" / "seed" / "talec-moduli-firma-nullaria.seedbc.hex"
OUT_TALEC_INTERFACCIA_FIRME_BINARIE_BIN = ROOT / "src" / "seed" / "talec-interfaccia-firme-binarie.seedbc.bin"
OUT_TALEC_INTERFACCIA_FIRME_BINARIE_HEX = ROOT / "src" / "seed" / "talec-interfaccia-firme-binarie.seedbc.hex"
OUT_TALEC_PRINCIPALE_FIRMA_BINARIA_BIN = ROOT / "src" / "seed" / "talec-principale-firma-binaria.seedbc.bin"
OUT_TALEC_PRINCIPALE_FIRMA_BINARIA_HEX = ROOT / "src" / "seed" / "talec-principale-firma-binaria.seedbc.hex"
OUT_TALEC_MODULI_FIRMA_BINARIA_BIN = ROOT / "src" / "seed" / "talec-moduli-firma-binaria.seedbc.bin"
OUT_TALEC_MODULI_FIRMA_BINARIA_HEX = ROOT / "src" / "seed" / "talec-moduli-firma-binaria.seedbc.hex"
OUT_TALEC_INTERFACCIA_ALGEBRA_TRE_BIN = ROOT / "src" / "seed" / "talec-interfaccia-algebra-tre.seedbc.bin"
OUT_TALEC_INTERFACCIA_ALGEBRA_TRE_HEX = ROOT / "src" / "seed" / "talec-interfaccia-algebra-tre.seedbc.hex"
OUT_TALEC_INTERFACCIA_MATEMATICA_TRE_BIN = ROOT / "src" / "seed" / "talec-interfaccia-matematica-tre.seedbc.bin"
OUT_TALEC_INTERFACCIA_MATEMATICA_TRE_HEX = ROOT / "src" / "seed" / "talec-interfaccia-matematica-tre.seedbc.hex"
OUT_TALEC_PRINCIPALE_TRE_BIN = ROOT / "src" / "seed" / "talec-principale-tre.seedbc.bin"
OUT_TALEC_PRINCIPALE_TRE_HEX = ROOT / "src" / "seed" / "talec-principale-tre.seedbc.hex"
OUT_TALEC_TRE_MODULI_BIN = ROOT / "src" / "seed" / "talec-tre-moduli.seedbc.bin"
OUT_TALEC_TRE_MODULI_HEX = ROOT / "src" / "seed" / "talec-tre-moduli.seedbc.hex"
OUT_TALEC_INTERFACCIA_MATEMATICA_TRANSITIVA_BIN = ROOT / "src" / "seed" / "talec-interfaccia-matematica-transitiva.seedbc.bin"
OUT_TALEC_INTERFACCIA_MATEMATICA_TRANSITIVA_HEX = ROOT / "src" / "seed" / "talec-interfaccia-matematica-transitiva.seedbc.hex"
OUT_TALEC_MATEMATICA_TRANSITIVA_BIN = ROOT / "src" / "seed" / "talec-matematica-transitiva.seedbc.bin"
OUT_TALEC_MATEMATICA_TRANSITIVA_HEX = ROOT / "src" / "seed" / "talec-matematica-transitiva.seedbc.hex"
OUT_TALEC_PRINCIPALE_TRANSITIVO_BIN = ROOT / "src" / "seed" / "talec-principale-transitivo.seedbc.bin"
OUT_TALEC_PRINCIPALE_TRANSITIVO_HEX = ROOT / "src" / "seed" / "talec-principale-transitivo.seedbc.hex"
OUT_TALEC_DIPENDENZA_TRANSITIVA_BIN = ROOT / "src" / "seed" / "talec-dipendenza-transitiva.seedbc.bin"
OUT_TALEC_DIPENDENZA_TRANSITIVA_HEX = ROOT / "src" / "seed" / "talec-dipendenza-transitiva.seedbc.hex"
OUT_TALEC_INTERFACCIA_CALCOLO_DIAMANTE_BIN = ROOT / "src" / "seed" / "talec-interfaccia-calcolo-diamante.seedbc.bin"
OUT_TALEC_INTERFACCIA_CALCOLO_DIAMANTE_HEX = ROOT / "src" / "seed" / "talec-interfaccia-calcolo-diamante.seedbc.hex"
OUT_TALEC_CALCOLO_DIAMANTE_BIN = ROOT / "src" / "seed" / "talec-calcolo-diamante.seedbc.bin"
OUT_TALEC_CALCOLO_DIAMANTE_HEX = ROOT / "src" / "seed" / "talec-calcolo-diamante.seedbc.hex"
OUT_TALEC_PRINCIPALE_DIAMANTE_BIN = ROOT / "src" / "seed" / "talec-principale-diamante.seedbc.bin"
OUT_TALEC_PRINCIPALE_DIAMANTE_HEX = ROOT / "src" / "seed" / "talec-principale-diamante.seedbc.hex"
OUT_TALEC_GRAFO_DIAMANTE_BIN = ROOT / "src" / "seed" / "talec-grafo-diamante.seedbc.bin"
OUT_TALEC_GRAFO_DIAMANTE_HEX = ROOT / "src" / "seed" / "talec-grafo-diamante.seedbc.hex"
OUT_TALELD_ORDINE_OGGETTI_BIN = ROOT / "src" / "seed" / "taleld-ordine-oggetti.seedbc.bin"
OUT_TALELD_ORDINE_OGGETTI_HEX = ROOT / "src" / "seed" / "taleld-ordine-oggetti.seedbc.hex"
OUT_TALELD_PACCHETTO_OGGETTI_BIN = ROOT / "src" / "seed" / "taleld-pacchetto-oggetti.seedbc.bin"
OUT_TALELD_PACCHETTO_OGGETTI_HEX = ROOT / "src" / "seed" / "taleld-pacchetto-oggetti.seedbc.hex"
OUT_TALELD_PACCHETTO_PARAMETRICO_BIN = ROOT / "src" / "seed" / "taleld-pacchetto-parametrico.seedbc.bin"
OUT_TALELD_PACCHETTO_PARAMETRICO_HEX = ROOT / "src" / "seed" / "taleld-pacchetto-parametrico.seedbc.hex"
OUT_TALELD_PACCHETTO_PARAMETRICO_DUE_BIN = ROOT / "src" / "seed" / "taleld-pacchetto-parametrico-due.seedbc.bin"
OUT_TALELD_PACCHETTO_PARAMETRICO_DUE_HEX = ROOT / "src" / "seed" / "taleld-pacchetto-parametrico-due.seedbc.hex"
OUT_TALELD_PACCHETTO_PARAMETRICO_TRE_BIN = ROOT / "src" / "seed" / "taleld-pacchetto-parametrico-tre.seedbc.bin"
OUT_TALELD_PACCHETTO_PARAMETRICO_TRE_HEX = ROOT / "src" / "seed" / "taleld-pacchetto-parametrico-tre.seedbc.hex"
OUT_TALELD_GRAFO_METADATI_BIN = ROOT / "src" / "seed" / "taleld-grafo-metadati.seedbc.bin"
OUT_TALELD_GRAFO_METADATI_HEX = ROOT / "src" / "seed" / "taleld-grafo-metadati.seedbc.hex"
OUT_TALELD_ORDINAMENTO_TOPOLOGICO_BIN = ROOT / "src" / "seed" / "taleld-ordinamento-topologico.seedbc.bin"
OUT_TALELD_ORDINAMENTO_TOPOLOGICO_HEX = ROOT / "src" / "seed" / "taleld-ordinamento-topologico.seedbc.hex"
OUT_TALELD_PIANO_PARAMETRICO_BIN = ROOT / "src" / "seed" / "taleld-piano-parametrico.seedbc.bin"
OUT_TALELD_PIANO_PARAMETRICO_HEX = ROOT / "src" / "seed" / "taleld-piano-parametrico.seedbc.hex"
OUT_TALELD_PIANO_PARAMETRICO_DUE_BIN = ROOT / "src" / "seed" / "taleld-piano-parametrico-due.seedbc.bin"
OUT_TALELD_PIANO_PARAMETRICO_DUE_HEX = ROOT / "src" / "seed" / "taleld-piano-parametrico-due.seedbc.hex"
OUT_TALELD_PIANO_PARAMETRICO_TRE_BIN = ROOT / "src" / "seed" / "taleld-piano-parametrico-tre.seedbc.bin"
OUT_TALELD_PIANO_PARAMETRICO_TRE_HEX = ROOT / "src" / "seed" / "taleld-piano-parametrico-tre.seedbc.hex"
OUT_TALELD_PACCHETTO_TOPOLOGICO_BIN = ROOT / "src" / "seed" / "taleld-pacchetto-topologico.seedbc.bin"
OUT_TALELD_PACCHETTO_TOPOLOGICO_HEX = ROOT / "src" / "seed" / "taleld-pacchetto-topologico.seedbc.hex"
OUT_TALELD_PACCHETTO_TOPOLOGICO_DUE_BIN = ROOT / "src" / "seed" / "taleld-pacchetto-topologico-due.seedbc.bin"
OUT_TALELD_PACCHETTO_TOPOLOGICO_DUE_HEX = ROOT / "src" / "seed" / "taleld-pacchetto-topologico-due.seedbc.hex"
OUT_TALELD_PACCHETTO_TOPOLOGICO_TRE_BIN = ROOT / "src" / "seed" / "taleld-pacchetto-topologico-tre.seedbc.bin"
OUT_TALELD_PACCHETTO_TOPOLOGICO_TRE_HEX = ROOT / "src" / "seed" / "taleld-pacchetto-topologico-tre.seedbc.hex"
OUT_TALELD_PACCHETTO_TOPOLOGICO_CINQUE_BIN = ROOT / "src" / "seed" / "taleld-pacchetto-topologico-cinque.seedbc.bin"
OUT_TALELD_PACCHETTO_TOPOLOGICO_CINQUE_HEX = ROOT / "src" / "seed" / "taleld-pacchetto-topologico-cinque.seedbc.hex"
OUT_TALELD_EMISSIONE_GENERALE_BIN = ROOT / "src" / "seed" / "taleld-emissione-generale.seedbc.bin"
OUT_TALELD_EMISSIONE_GENERALE_HEX = ROOT / "src" / "seed" / "taleld-emissione-generale.seedbc.hex"
OUT_TALELD_EMISSIONE_GENERALE_DUE_BIN = ROOT / "src" / "seed" / "taleld-emissione-generale-due.seedbc.bin"
OUT_TALELD_EMISSIONE_GENERALE_DUE_HEX = ROOT / "src" / "seed" / "taleld-emissione-generale-due.seedbc.hex"
OUT_TALELD_EMISSIONE_GENERALE_TRE_BIN = ROOT / "src" / "seed" / "taleld-emissione-generale-tre.seedbc.bin"
OUT_TALELD_EMISSIONE_GENERALE_TRE_HEX = ROOT / "src" / "seed" / "taleld-emissione-generale-tre.seedbc.hex"
OUT_TALELD_EMISSIONE_GENERALE_CINQUE_BIN = ROOT / "src" / "seed" / "taleld-emissione-generale-cinque.seedbc.bin"
OUT_TALELD_EMISSIONE_GENERALE_CINQUE_HEX = ROOT / "src" / "seed" / "taleld-emissione-generale-cinque.seedbc.hex"


def emit_talec_funzioni_frontend(
    *,
    write: bool,
    verbose: bool,
    ingresso: str = "TalecFunzioniFrontendCanone",
    input_sorgente: bytes | None = None,
) -> bytes:
    """PNT-0318…0358 Accettate e PNT-0359…0411 Bozze: TALE → TALE-0 Seed."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    em = StructuredEmitter(
        si,
        prog,
        compatta_codice=input_sorgente is not None,
        compatta_rami_vuoti=input_sorgente is not None,
        compatta_assegnazioni_inerti=input_sorgente is not None,
        compatta_risultati_vuoti=input_sorgente is not None,
    )
    blob = (
        em.build_entry(ingresso)
        if input_sorgente is None
        else em.build_entry_with_bytes(ingresso, input_sorgente)
    )
    if verbose:
        print(
            f"talec-funzioni-frontend.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-funzioni-frontend oltre FILE_CAP")
    if write:
        OUT_TALEC_FUNZIONI_FRONTEND_BIN.write_bytes(blob)
        OUT_TALEC_FUNZIONI_FRONTEND_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec_tale0_semantica(
    *,
    write: bool,
    verbose: bool,
    input_storica: bytes | None = None,
) -> bytes:
    """PNT-0365/0372…0411 Bozze: forme storiche o sorgente → T0Z1 nel prodotto Seed."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = (
        "TalecTale0SemanticaCanone"
        if input_storica is None
        else "TalecTale0SemanticaDaT0"
    )
    em = StructuredEmitter(si, prog)
    blob = (
        em.build_entry(ingresso)
        if input_storica is None
        else em.build_entry_with_bytes(ingresso, input_storica)
    )
    if verbose:
        print(
            f"talec-tale0-semantica.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-tale0-semantica oltre FILE_CAP")
    if write:
        OUT_TALEC_TALE0_SEMANTICA_BIN.write_bytes(blob)
        OUT_TALEC_TALE0_SEMANTICA_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec_parte_anteriore_componibile(
    *,
    write: bool,
    verbose: bool,
    input_source: bytes | None = None,
) -> bytes:
    """PNT-0443…0475 Bozze: sorgente semanticamente composto -> T0Z1 o TFD1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecTale0ParteAnterioreComponibileEsterna"
    em = StructuredEmitter(
        si,
        prog,
        compatta_codice=True,
        compatta_rami_vuoti=True,
        compatta_assegnazioni_inerti=True,
        compatta_assegnazioni_comuni=True,
        compatta_risultati_vuoti=True,
        compatta_letterali_byte=True,
        compatta_letterali_comuni=True,
        compatta_liste_comuni=True,
        compatta_alias_chiamata=True,
        compatta_condizioni_zero=True,
        compatta_chiamate_terminali=True,
        compatta_blocchi_letterali=True,
        compatta_immediati=True,
    )
    payload = (
        SORGENTE_TALEC_COMPONIBILE.read_bytes()
        if input_source is None
        else input_source
    )
    if len(payload) > 2048:
        raise RuntimeError("ingresso sorgente oltre 2048 byte")
    # Materializza l'ingresso in gruppi di otto parole: la lista osservata
    # dalla procedura Seed resta identica, mentre il caso contrattuale da 2.048
    # byte conserva margine sotto FILE_CAP con la parte anteriore PNT-0475.
    blob = em.build_entry_with_bytes(
        ingresso,
        payload,
        pack_u64=True,
        pack_u256=True,
        pack_u512=True,
        payload_tokens=(
            b"RisultatoIntero",
            b" restituisce ",
            b".\nfunzione ",
            b":Intero",
            b"controllaSintassi",
            b"controllaTipi",
            b"sondaTipi",
            b" uguale atteso allora success",
            b"aDiagnostica(",
            b"ingressoFase",
            b" altrimenti ",
            b"nt",
            b"recupera(",
            b"elemento(",
            b".\nsia ",
            b".\nrestituisce ",
            b"preparaFase",
            b"combina(",
            b"osservato",
            b"aSintassi(",
            b") restituisce Intero",
            b" pi\xc3\xb9 ",
            b"Intero",
            b"baseSintassi",
        ),
    )
    if verbose:
        print(
            f"talec-parte-anteriore-componibile.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso} "
            f"sorgente={len(payload)} byte"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-parte-anteriore-componibile oltre FILE_CAP")
    if write:
        OUT_TALEC_PARTE_ANTERIORE_COMPONIBILE_BIN.write_bytes(blob)
        OUT_TALEC_PARTE_ANTERIORE_COMPONIBILE_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec_inoltro_due_risultati(
    *,
    verbose: bool,
    input_source: bytes,
) -> bytes:
    """PNT-0476 Bozza: candidato Seed PNT-0407 per il comando unificato."""
    if len(input_source) > 2048:
        raise RuntimeError("ingresso sorgente oltre 2048 byte")
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecTale0InoltroDueRisultatiCompostiEsterna"
    em = StructuredEmitter(
        si,
        prog,
        compatta_codice=True,
        compatta_rami_vuoti=True,
        compatta_assegnazioni_inerti=True,
        compatta_assegnazioni_comuni=True,
        compatta_risultati_vuoti=True,
        compatta_letterali_byte=True,
        compatta_letterali_comuni=True,
        compatta_liste_comuni=True,
        compatta_alias_chiamata=True,
        compatta_condizioni_zero=True,
        compatta_chiamate_terminali=True,
        compatta_blocchi_letterali=True,
        compatta_immediati=True,
    )
    blob = em.build_entry_with_bytes(
        ingresso,
        input_source,
        pack_u64=True,
        pack_u256=True,
        pack_u512=True,
    )
    if verbose:
        print(
            f"talec-inoltro-due-risultati.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso} "
            f"sorgente={len(input_source)} byte"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-inoltro-due-risultati oltre FILE_CAP")
    return blob


def emit_talec_ripiego_scalare_inoltro_due_risultati(
    *,
    verbose: bool,
    input_source: bytes,
) -> bytes:
    """PNT-0477 Bozza: candidato Seed PNT-0408 per il comando unificato."""
    if len(input_source) > 2048:
        raise RuntimeError("ingresso sorgente oltre 2048 byte")
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecTale0RipiegoScalareInoltroDueRisultatiCompostiEsterna"
    em = StructuredEmitter(
        si,
        prog,
        compatta_codice=True,
        compatta_rami_vuoti=True,
        compatta_assegnazioni_inerti=True,
        compatta_assegnazioni_comuni=True,
        compatta_risultati_vuoti=True,
        compatta_letterali_byte=True,
        compatta_letterali_comuni=True,
        compatta_liste_comuni=True,
        compatta_alias_chiamata=True,
        compatta_condizioni_zero=True,
        compatta_chiamate_terminali=True,
        compatta_blocchi_letterali=True,
        compatta_immediati=True,
    )
    blob = em.build_entry_with_bytes(
        ingresso,
        input_source,
        pack_u64=True,
        pack_u256=True,
        pack_u512=True,
    )
    if verbose:
        print(
            f"talec-ripiego-scalare-inoltro-due-risultati.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso} "
            f"sorgente={len(input_source)} byte"
        )
    if len(blob) > 0x10000:
        raise RuntimeError(
            "talec-ripiego-scalare-inoltro-due-risultati oltre FILE_CAP"
        )
    return blob


def emit_talec_verifiche_parametriche_risultati_inoltrati(
    *,
    verbose: bool,
    input_source: bytes,
) -> bytes:
    """PNT-0478 Bozza: candidato Seed PNT-0409 per il comando unificato."""
    if len(input_source) > 2048:
        raise RuntimeError("ingresso sorgente oltre 2048 byte")
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecTale0VerificheParametricheRisultatiInoltratiEsterna"
    em = StructuredEmitter(
        si,
        prog,
        compatta_codice=True,
        compatta_rami_vuoti=True,
        compatta_assegnazioni_inerti=True,
        compatta_assegnazioni_comuni=True,
        compatta_risultati_vuoti=True,
        compatta_letterali_byte=True,
        compatta_letterali_comuni=True,
        compatta_liste_comuni=True,
        compatta_alias_chiamata=True,
        compatta_condizioni_zero=True,
        compatta_chiamate_terminali=True,
        compatta_blocchi_letterali=True,
        compatta_immediati=True,
    )
    blob = em.build_entry_with_bytes(
        ingresso,
        input_source,
        pack_u64=True,
        pack_u256=True,
        pack_u512=True,
    )
    if verbose:
        print(
            f"talec-verifiche-parametriche-risultati-inoltrati.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso} "
            f"sorgente={len(input_source)} byte"
        )
    if len(blob) > 0x10000:
        raise RuntimeError(
            "talec-verifiche-parametriche-risultati-inoltrati oltre FILE_CAP"
        )
    return blob


def emit_talec_verifiche_fase_atteso_osservato_risultati_inoltrati(
    *,
    verbose: bool,
    input_source: bytes,
) -> bytes:
    """PNT-0479 Bozza: candidato Seed PNT-0410 per il comando unificato."""
    if len(input_source) > 2048:
        raise RuntimeError("ingresso sorgente oltre 2048 byte")
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecTale0VerificheFaseAttesoOsservatoRisultatiInoltratiEsterna"
    em = StructuredEmitter(
        si,
        prog,
        compatta_codice=True,
        compatta_rami_vuoti=True,
        compatta_assegnazioni_inerti=True,
        compatta_assegnazioni_comuni=True,
        compatta_risultati_vuoti=True,
        compatta_letterali_byte=True,
        compatta_letterali_comuni=True,
        compatta_liste_comuni=True,
        compatta_alias_chiamata=True,
        compatta_condizioni_zero=True,
        compatta_chiamate_terminali=True,
        compatta_blocchi_letterali=True,
        compatta_immediati=True,
    )
    blob = em.build_entry_with_bytes(
        ingresso,
        input_source,
        pack_u64=True,
        pack_u256=True,
        pack_u512=True,
    )
    if verbose:
        print(
            f"talec-verifiche-fase-atteso-osservato-risultati-inoltrati.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso} "
            f"sorgente={len(input_source)} byte"
        )
    if len(blob) > 0x10000:
        raise RuntimeError(
            "talec-verifiche-fase-atteso-osservato-risultati-inoltrati oltre FILE_CAP"
        )
    return blob


def emit_talec_parte_anteriore_scalare(
    *,
    write: bool,
    verbose: bool,
    input_source: bytes | None = None,
) -> bytes:
    """PNT-0416…0426 Bozze: sorgente funzionale scalare -> T0Z1 o TFD1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecTale0ParteAnterioreScalareEsterna"
    em = StructuredEmitter(
        si,
        prog,
        compatta_codice=True,
        compatta_rami_vuoti=True,
        compatta_assegnazioni_inerti=True,
        compatta_assegnazioni_comuni=True,
        compatta_risultati_vuoti=True,
        compatta_letterali_byte=True,
        compatta_letterali_comuni=True,
        compatta_liste_comuni=True,
        compatta_alias_chiamata=True,
    )
    payload = (
        SORGENTE_TALEC_SCALARE.read_bytes()
        if input_source is None
        else input_source
    )
    if len(payload) > MAX_SORGENTE_TALEC_SCALARE:
        raise RuntimeError(
            f"ingresso scalare oltre {MAX_SORGENTE_TALEC_SCALARE} byte"
        )
    blob = em.build_entry_with_bytes(ingresso, payload, pack_u64=True)
    if verbose:
        print(
            f"talec-parte-anteriore-scalare.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso} "
            f"sorgente={len(payload)} byte"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-parte-anteriore-scalare oltre FILE_CAP")
    if write:
        OUT_TALEC_PARTE_ANTERIORE_SCALARE_BIN.write_bytes(blob)
        OUT_TALEC_PARTE_ANTERIORE_SCALARE_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec_rig1(
    *,
    write: bool,
    verbose: bool,
    ingresso: str = "TalecRIG1Canone",
    input_t0z: bytes | None = None,
) -> bytes:
    """PNT-0366/0372…0411/0444/0445 Bozze: T0Z1 → RIG1 nel prodotto TALE-Seed."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    em = StructuredEmitter(
        si,
        prog,
        compatta_codice=True,
        compatta_rami_vuoti=True,
        compatta_assegnazioni_inerti=True,
        compatta_assegnazioni_comuni=True,
        compatta_risultati_vuoti=True,
        compatta_letterali_byte=True,
        compatta_letterali_comuni=True,
        compatta_liste_comuni=True,
        compatta_alias_chiamata=True,
        compatta_condizioni_zero=True,
        compatta_chiamate_terminali=True,
        compatta_blocchi_letterali=True,
        compatta_immediati=True,
    )
    if input_t0z is not None and ingresso == "TalecRIG1Canone":
        ingresso = "TalecRIG1ParteAnterioreDaT0Z"
    blob = (
        em.build_entry(ingresso)
        if input_t0z is None
        else em.build_entry_with_bytes(
            ingresso,
            input_t0z,
            pack_u64=True,
            pack_u256=True,
            pack_u512=True,
        )
    )
    if verbose:
        print(
            f"talec-rig1.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-rig1 oltre FILE_CAP")
    if write:
        OUT_TALEC_RIG1_BIN.write_bytes(blob)
        OUT_TALEC_RIG1_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec_rig1_validatore(*, write: bool, verbose: bool) -> bytes:
    """PNT-0366 Bozza: validatore strutturale e semantico RIG1 in TALE-Seed."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecValidaRIG1Canone"
    em = StructuredEmitter(
        si,
        prog,
        compatta_codice=True,
        compatta_rami_vuoti=True,
        compatta_assegnazioni_inerti=True,
        compatta_assegnazioni_comuni=True,
        compatta_risultati_vuoti=True,
        compatta_letterali_byte=True,
        compatta_letterali_comuni=True,
        compatta_liste_comuni=True,
        compatta_alias_chiamata=True,
        compatta_condizioni_zero=True,
        compatta_chiamate_terminali=True,
        compatta_blocchi_letterali=True,
        compatta_immediati=True,
    )
    blob = em.build_entry(ingresso)
    if verbose:
        print(
            f"talec-rig1-validatore.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-rig1-validatore oltre FILE_CAP")
    if write:
        OUT_TALEC_RIG1_VALIDATORE_BIN.write_bytes(blob)
        OUT_TALEC_RIG1_VALIDATORE_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec_rig1_backend(
    *, write: bool, verbose: bool, input_rig1: bytes | None = None
) -> bytes:
    """PNT-0364/0366 Bozze: RIG1 esterna validata → AArch64/TALO."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli RIG1: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    payload = input_rig1
    if payload is None:
        payload = bytes(si.Interpreter(prog).call("TalecRIG1Canone", []))
    ingresso = "TalecRIG1BackendDiagnostico"
    em = StructuredEmitter(
        si,
        prog,
        compatta_codice=True,
        compatta_rami_vuoti=True,
        compatta_assegnazioni_inerti=True,
        compatta_assegnazioni_comuni=True,
        compatta_risultati_vuoti=True,
        compatta_letterali_byte=True,
        compatta_letterali_comuni=True,
        compatta_liste_comuni=True,
        compatta_alias_chiamata=True,
        compatta_condizioni_zero=True,
        compatta_chiamate_terminali=True,
        compatta_blocchi_letterali=True,
        compatta_immediati=True,
    )
    blob = em.build_entry_with_bytes(
        ingresso,
        payload,
        pack_u64=True,
        pack_u256=True,
        pack_u512=True,
    )
    if verbose:
        print(
            f"talec-rig1-backend.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso} rig1={len(payload)}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-rig1-backend oltre FILE_CAP")
    if write:
        OUT_TALEC_RIG1_BACKEND_BIN.write_bytes(blob)
        OUT_TALEC_RIG1_BACKEND_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_taleld_rig1(
    *, write: bool, verbose: bool, input_talo: bytes | None = None
) -> bytes:
    """PNT-0004 e PNT-0364/0366: TALO RIG1 esterno → Mach-O pre-firma."""
    si = _load_interprete()
    linker = si.load_seed(SEED_TALEC_FUNZIONI)
    payload = input_talo
    if payload is None:
        frontend = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
        duplicati = set(frontend.routines) & set(linker.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nei moduli RIG1: {sorted(duplicati)}")
        frontend.routines.update(linker.routines)
        interprete = si.Interpreter(frontend)
        rig1 = interprete.call("TalecRIG1Canone", [])
        payload = bytes(interprete.call("TalecRIG1Backend", [rig1, len(rig1)]))
    ingresso = "TaleldRIG1TaloDiagnostico"
    em = StructuredEmitter(si, linker)
    blob = em.build_entry_with_bytes(ingresso, payload)
    if verbose:
        print(
            f"taleld-rig1.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso} talo={len(payload)}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("taleld-rig1 oltre FILE_CAP")
    if write:
        OUT_TALELD_RIG1_BIN.write_bytes(blob)
        OUT_TALELD_RIG1_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec_funzioni_e2e(*, write: bool, verbose: bool) -> bytes:
    """PNT-0318 Accettata: sorgente → TALE-0 → TALO → Mach-O, tutto Seed."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli funzioni: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecFunzioniE2ECanone"
    em = StructuredEmitter(si, prog, compatta_codice=True)
    blob = em.build_entry(ingresso)
    if verbose:
        print(
            f"talec-funzioni-e2e.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-funzioni-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_FUNZIONI_E2E_BIN.write_bytes(blob)
        OUT_TALEC_FUNZIONI_E2E_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec_variabili_frontend(*, write: bool, verbose: bool) -> bytes:
    """PNT-0319 Accettata: sorgente con legami locali → TALE-0 T0V1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecVariabiliFrontendCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(
            f"talec-variabili-frontend.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-variabili-frontend oltre FILE_CAP")
    if write:
        OUT_TALEC_VARIABILI_FRONTEND_BIN.write_bytes(blob)
        OUT_TALEC_VARIABILI_FRONTEND_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec_variabili_e2e(*, write: bool, verbose: bool) -> bytes:
    """PNT-0319 Accettata: sorgente con locali → T0V1 → TALO → Mach-O."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli variabili: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecVariabiliE2ECanone"
    em = StructuredEmitter(si, prog, compatta_codice=True)
    blob = em.build_entry(ingresso)
    if verbose:
        print(
            f"talec-variabili-e2e.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-variabili-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_VARIABILI_E2E_BIN.write_bytes(blob)
        OUT_TALEC_VARIABILI_E2E_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec_selezione_frontend(*, write: bool, verbose: bool) -> bytes:
    """PNT-0320 Accettata: sorgente con selezione → TALE-0 T0S1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecSelezioneFrontendCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-selezione-frontend.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-selezione-frontend oltre FILE_CAP")
    if write:
        OUT_TALEC_SELEZIONE_FRONTEND_BIN.write_bytes(blob)
        OUT_TALEC_SELEZIONE_FRONTEND_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_selezione_e2e(*, write: bool, verbose: bool) -> bytes:
    """PNT-0320 Accettata: sorgente → T0S1 → TALO → Mach-O."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli selezione: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecSelezioneE2ECanone"
    em = StructuredEmitter(si, prog, compatta_codice=True)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-selezione-e2e.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-selezione-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_SELEZIONE_E2E_BIN.write_bytes(blob)
        OUT_TALEC_SELEZIONE_E2E_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_controllo_frontend(*, write: bool, verbose: bool) -> bytes:
    """PNT-0321 Accettata: sorgente con ambiti e controllo → TALE-0 T0C1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecControlloFrontendCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-controllo-frontend.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-controllo-frontend oltre FILE_CAP")
    if write:
        OUT_TALEC_CONTROLLO_FRONTEND_BIN.write_bytes(blob)
        OUT_TALEC_CONTROLLO_FRONTEND_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_controllo_e2e(*, write: bool, verbose: bool) -> bytes:
    """PNT-0321 Accettata: sorgente → T0C1 → TALO → Mach-O."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli controllo: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecControlloE2ECanone"
    em = StructuredEmitter(si, prog, compatta_codice=True)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-controllo-e2e.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-controllo-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_CONTROLLO_E2E_BIN.write_bytes(blob)
        OUT_TALEC_CONTROLLO_E2E_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def _emit_talec_ri_minima(
    ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool
) -> bytes:
    """PNT-0350 Accettata: TALE-0 → RIM1 e percorso completo tramite RIM1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli RI: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    # I prodotti RIM1 Accettati restano byte-identici: le compattazioni nuove
    # sono riservate alla parte anteriore RIG1 candidata.
    em = StructuredEmitter(si, prog, compatta_codice=True)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_ri_minima(*, write: bool, verbose: bool) -> bytes:
    return _emit_talec_ri_minima(
        "TalecRiMinimaCanone",
        "talec-ri-minima",
        OUT_TALEC_RI_MINIMA_BIN,
        OUT_TALEC_RI_MINIMA_HEX,
        write=write,
        verbose=verbose,
    )


def emit_talec_ri_minima_frontend(
    *,
    write: bool,
    verbose: bool,
    input_source: bytes | None = None,
    input_profile: int = 9,
) -> bytes:
    """PNT-0412 Bozza: sorgente e profilo esterni -> RIM1 o diagnostica Seed."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli RI: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecRiMinimaFrontendProfiloEsterno"
    em = StructuredEmitter(si, prog, compatta_codice=True)
    payload = SORGENTE_TALEC_RI_MINIMA.read_bytes() if input_source is None else input_source
    # Ogni byte occupa quattro byte di istruzioni nell'involucro meccanico.
    # Il limite conservativo lascia margine al prodotto e rispetta FILE_CAP.
    if len(payload) > 2048:
        raise RuntimeError("ingresso sorgente oltre 2048 byte")
    blob = em.build_entry_with_bytes(ingresso, payload, (input_profile,))
    if verbose:
        print(
            f"talec-ri-minima-frontend.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso} "
            f"profilo={input_profile} sorgente={len(payload)} byte"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-ri-minima-frontend oltre FILE_CAP")
    if write:
        OUT_TALEC_RI_MINIMA_FRONTEND_BIN.write_bytes(blob)
        OUT_TALEC_RI_MINIMA_FRONTEND_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec_ri_estesa_frontend(
    *,
    write: bool,
    verbose: bool,
    input_source: bytes | None = None,
    input_profile: int = 9,
) -> bytes:
    """PNT-0413 Bozza: sorgente esterno -> profilo RIM1 esteso 0…14."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli RI estesa: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecRiEstesaFrontendProfiloEsterno"
    em = StructuredEmitter(si, prog, compatta_codice=True)
    payload = SORGENTE_TALEC_RI_MINIMA.read_bytes() if input_source is None else input_source
    if len(payload) > 2048:
        raise RuntimeError("ingresso sorgente oltre 2048 byte")
    blob = em.build_entry_with_bytes(ingresso, payload, (input_profile,))
    if verbose:
        print(
            f"talec-ri-estesa-frontend.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso} "
            f"profilo={input_profile} sorgente={len(payload)} byte"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-ri-estesa-frontend oltre FILE_CAP")
    if write:
        OUT_TALEC_RI_ESTESA_FRONTEND_BIN.write_bytes(blob)
        OUT_TALEC_RI_ESTESA_FRONTEND_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec_parte_anteriore(
    *,
    write: bool,
    verbose: bool,
    input_source: bytes | None = None,
) -> bytes:
    """PNT-0414 Bozza: un solo ingresso sorgente -> RIM1 o diagnostica Seed."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli talec: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecRiParteAnterioreUnificataEsterna"
    em = StructuredEmitter(si, prog, compatta_codice=True)
    payload = SORGENTE_TALEC_RI_MINIMA.read_bytes() if input_source is None else input_source
    if len(payload) > 2048:
        raise RuntimeError("ingresso sorgente oltre 2048 byte")
    blob = em.build_entry_with_bytes(ingresso, payload)
    if verbose:
        print(
            f"talec-parte-anteriore.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso} "
            f"sorgente={len(payload)} byte"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-parte-anteriore oltre FILE_CAP")
    if write:
        OUT_TALEC_PARTE_ANTERIORE_BIN.write_bytes(blob)
        OUT_TALEC_PARTE_ANTERIORE_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec_ri_minima_e2e(*, write: bool, verbose: bool) -> bytes:
    return _emit_talec_ri_minima(
        "TalecRiMinimaE2ECanone",
        "talec-ri-minima-e2e",
        OUT_TALEC_RI_MINIMA_E2E_BIN,
        OUT_TALEC_RI_MINIMA_E2E_HEX,
        write=write,
        verbose=verbose,
    )


def _leggi_riferimento_ri_minima() -> bytes:
    return bytes.fromhex(RIFERIMENTO_TALEC_RI_MINIMA.read_text(encoding="utf-8"))


def emit_talec_ri_minima_backend_e2e(
    *, write: bool, verbose: bool, input_ri: bytes | None = None
) -> bytes:
    """Secondo stadio: involucro di byte RIM1 esterni → Mach-O."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI)
    ingresso = "TalecRiMinimaBackendE2E"
    em = StructuredEmitter(si, prog)
    payload = _leggi_riferimento_ri_minima() if input_ri is None else input_ri
    if len(payload) > 4096:
        raise RuntimeError("ingresso RIM1 oltre 4096 byte")
    blob = em.build_entry_with_bytes(ingresso, payload)
    if verbose:
        print(
            f"talec-ri-minima-backend-e2e.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-ri-minima-backend-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_RI_MINIMA_BACKEND_E2E_BIN.write_bytes(blob)
        OUT_TALEC_RI_MINIMA_BACKEND_E2E_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec_ri_estesa_backend_e2e(
    *, write: bool, verbose: bool, input_ri: bytes | None = None
) -> bytes:
    """PNT-0413 Bozza: RIM1 estesa esterna -> Mach-O o TRD1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI)
    ingresso = "TalecRiEstesaBackendE2E"
    em = StructuredEmitter(si, prog)
    payload = _leggi_riferimento_ri_minima() if input_ri is None else input_ri
    if len(payload) > 4096:
        raise RuntimeError("ingresso RIM1 oltre 4096 byte")
    blob = em.build_entry_with_bytes(ingresso, payload)
    if verbose:
        print(
            f"talec-ri-estesa-backend-e2e.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-ri-estesa-backend-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_RI_ESTESA_BACKEND_E2E_BIN.write_bytes(blob)
        OUT_TALEC_RI_ESTESA_BACKEND_E2E_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec_iterazione_frontend(*, write: bool, verbose: bool) -> bytes:
    """PNT-0322 Accettata: sorgente con riduzione finita → TALE-0 T0I1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecIterazioneFrontendCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-iterazione-frontend.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-iterazione-frontend oltre FILE_CAP")
    if write:
        OUT_TALEC_ITERAZIONE_FRONTEND_BIN.write_bytes(blob)
        OUT_TALEC_ITERAZIONE_FRONTEND_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_iterazione_e2e(*, write: bool, verbose: bool) -> bytes:
    """PNT-0322 Accettata: sorgente → T0I1 → TALO → Mach-O."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli iterazione: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecIterazioneE2ECanone"
    em = StructuredEmitter(si, prog, compatta_codice=True)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-iterazione-e2e.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-iterazione-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_ITERAZIONE_E2E_BIN.write_bytes(blob)
        OUT_TALEC_ITERAZIONE_E2E_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_dati_frontend(*, write: bool, verbose: bool) -> bytes:
    """PNT-0323 Accettata: coppia indicizzabile totalizzata → TALE-0 T0D1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecDatiFrontendCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-dati-frontend.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-dati-frontend oltre FILE_CAP")
    if write:
        OUT_TALEC_DATI_FRONTEND_BIN.write_bytes(blob)
        OUT_TALEC_DATI_FRONTEND_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_dati_e2e(*, write: bool, verbose: bool) -> bytes:
    """PNT-0323 Accettata: sorgente → T0D1 → TALO → Mach-O."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli dati: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecDatiE2ECanone"
    em = StructuredEmitter(si, prog, compatta_codice=True)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-dati-e2e.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-dati-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_DATI_E2E_BIN.write_bytes(blob)
        OUT_TALEC_DATI_E2E_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_aggregati_frontend(*, write: bool, verbose: bool) -> bytes:
    """PNT-0324 Accettata: vettore immutabile nominabile -> TALE-0 T0A1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecAggregatiFrontendCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-aggregati-frontend.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-aggregati-frontend oltre FILE_CAP")
    if write:
        OUT_TALEC_AGGREGATI_FRONTEND_BIN.write_bytes(blob)
        OUT_TALEC_AGGREGATI_FRONTEND_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_aggregati_e2e(*, write: bool, verbose: bool) -> bytes:
    """PNT-0324 Accettata: sorgente -> T0A1 -> TALO -> Mach-O."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli aggregati: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecAggregatiE2ECanone"
    em = StructuredEmitter(si, prog, compatta_codice=True)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-aggregati-e2e.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-aggregati-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_AGGREGATI_E2E_BIN.write_bytes(blob)
        OUT_TALEC_AGGREGATI_E2E_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_passaggio_aggregati_frontend(*, write: bool, verbose: bool) -> bytes:
    """PNT-0325 Accettata: parametro Vettore per valore -> TALE-0 T0P1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecPassaggioAggregatiFrontendCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-passaggio-aggregati-frontend.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-passaggio-aggregati-frontend oltre FILE_CAP")
    if write:
        OUT_TALEC_PASSAGGIO_AGGREGATI_FRONTEND_BIN.write_bytes(blob)
        OUT_TALEC_PASSAGGIO_AGGREGATI_FRONTEND_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_passaggio_aggregati_e2e(*, write: bool, verbose: bool) -> bytes:
    """PNT-0325 Accettata: sorgente -> T0P1 -> TALO -> Mach-O."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli passaggio aggregati: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecPassaggioAggregatiE2ECanone"
    em = StructuredEmitter(si, prog, compatta_codice=True)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-passaggio-aggregati-e2e.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-passaggio-aggregati-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_PASSAGGIO_AGGREGATI_E2E_BIN.write_bytes(blob)
        OUT_TALEC_PASSAGGIO_AGGREGATI_E2E_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_memoria_frontend(*, write: bool, verbose: bool) -> bytes:
    """PNT-0326 Accettata: vettore posseduto -> TALE-0 T0M1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecMemoriaFrontendCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-memoria-frontend.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-memoria-frontend oltre FILE_CAP")
    if write:
        OUT_TALEC_MEMORIA_FRONTEND_BIN.write_bytes(blob)
        OUT_TALEC_MEMORIA_FRONTEND_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_memoria_e2e(*, write: bool, verbose: bool) -> bytes:
    """PNT-0326 Accettata: sorgente -> T0M1 -> TALO -> Mach-O."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli memoria: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecMemoriaE2ECanone"
    em = StructuredEmitter(si, prog, compatta_codice=True)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-memoria-e2e.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-memoria-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_MEMORIA_E2E_BIN.write_bytes(blob)
        OUT_TALEC_MEMORIA_E2E_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_prestiti_frontend(*, write: bool, verbose: bool) -> bytes:
    """PNT-0327 Accettata: prestito immutabile -> TALE-0 T0R1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecPrestitiFrontendCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-prestiti-frontend.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-prestiti-frontend oltre FILE_CAP")
    if write:
        OUT_TALEC_PRESTITI_FRONTEND_BIN.write_bytes(blob)
        OUT_TALEC_PRESTITI_FRONTEND_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_prestiti_e2e(*, write: bool, verbose: bool) -> bytes:
    """PNT-0327 Accettata: sorgente -> T0R1 -> TALO -> Mach-O."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli prestiti: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecPrestitiE2ECanone"
    em = StructuredEmitter(si, prog, compatta_codice=True)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-prestiti-e2e.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-prestiti-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_PRESTITI_E2E_BIN.write_bytes(blob)
        OUT_TALEC_PRESTITI_E2E_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_doppio_prestito_frontend(*, write: bool, verbose: bool) -> bytes:
    """PNT-0328 Accettata: due prestiti immutabili -> TALE-0 T0B1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    ingresso = "TalecDoppioPrestitoFrontendCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-doppio-prestito-frontend.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-doppio-prestito-frontend oltre FILE_CAP")
    if write:
        OUT_TALEC_DOPPIO_PRESTITO_FRONTEND_BIN.write_bytes(blob)
        OUT_TALEC_DOPPIO_PRESTITO_FRONTEND_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_doppio_prestito_e2e(*, write: bool, verbose: bool) -> bytes:
    """PNT-0328 Accettata: sorgente -> T0B1 -> TALO -> Mach-O."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    backend = si.load_seed(SEED_TALEC_FUNZIONI)
    duplicati = set(prog.routines) & set(backend.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli doppio prestito: {sorted(duplicati)}")
    prog.routines.update(backend.routines)
    ingresso = "TalecDoppioPrestitoE2ECanone"
    # Il prodotto composto condivide ormai più trasformazioni della parte
    # anteriore: applica la stessa compattazione semantica già usata dal
    # percorso RI, senza modificare il limite osservabile FILE_CAP.
    em = StructuredEmitter(si, prog, compatta_codice=True)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"talec-doppio-prestito-e2e.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("talec-doppio-prestito-e2e oltre FILE_CAP")
    if write:
        OUT_TALEC_DOPPIO_PRESTITO_E2E_BIN.write_bytes(blob)
        OUT_TALEC_DOPPIO_PRESTITO_E2E_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def _emit_moduli(ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool) -> bytes:
    """PNT-0329 Accettata: abbassa un ingresso del prodotto a due oggetti."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI)
    moduli = si.load_seed(SEED_TALELD_MODULI)
    duplicati = set(prog.routines) & set(moduli.routines)
    if duplicati:
        raise RuntimeError(f"procedure duplicate nei moduli separati: {sorted(duplicati)}")
    prog.routines.update(moduli.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_modulo_libreria(*, write: bool, verbose: bool) -> bytes:
    return _emit_moduli("TalecModuloLibreriaCanone", "talec-modulo-libreria", OUT_TALEC_MODULO_LIBRERIA_BIN, OUT_TALEC_MODULO_LIBRERIA_HEX, write=write, verbose=verbose)


def emit_talec_modulo_principale(*, write: bool, verbose: bool) -> bytes:
    return _emit_moduli("TalecModuloPrincipaleCanone", "talec-modulo-principale", OUT_TALEC_MODULO_PRINCIPALE_BIN, OUT_TALEC_MODULO_PRINCIPALE_HEX, write=write, verbose=verbose)


def emit_taleld_moduli(*, write: bool, verbose: bool) -> bytes:
    return _emit_moduli("TaleldModuliCanone", "taleld-moduli", OUT_TALELD_MODULI_BIN, OUT_TALELD_MODULI_HEX, write=write, verbose=verbose)


def _emit_moduli_sorgente(
    ingresso: str,
    ingresso_esterno: str,
    nome: str,
    out_bin: Path,
    out_hex: Path,
    *,
    input_source: bytes | None = None,
    write: bool,
    verbose: bool,
) -> bytes:
    """PNT-0330 Accettata: abbassa il frontend sorgente multi-unità."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI)
    for path in (SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE):
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nei moduli sorgente: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    if input_source is None:
        blob = em.build_entry(ingresso)
    else:
        if len(input_source) > MAX_SORGENTE_TALEC_MODULO:
            raise RuntimeError(
                f"ingresso di {nome} oltre {MAX_SORGENTE_TALEC_MODULO} byte"
            )
        blob = em.build_entry_with_bytes(ingresso_esterno, input_source)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_modulo_libreria_sorgente(
    *, input_source: bytes | None = None, write: bool, verbose: bool
) -> bytes:
    return _emit_moduli_sorgente(
        "TalecModuloLibreriaSorgenteCanone",
        "TalecModuloLibreriaSorgente",
        "talec-modulo-libreria-sorgente",
        OUT_TALEC_MODULO_LIBRERIA_SORGENTE_BIN,
        OUT_TALEC_MODULO_LIBRERIA_SORGENTE_HEX,
        input_source=input_source,
        write=write,
        verbose=verbose,
    )


def emit_talec_modulo_principale_sorgente(
    *, input_source: bytes | None = None, write: bool, verbose: bool
) -> bytes:
    return _emit_moduli_sorgente(
        "TalecModuloPrincipaleSorgenteCanone",
        "TalecModuloPrincipaleSorgente",
        "talec-modulo-principale-sorgente",
        OUT_TALEC_MODULO_PRINCIPALE_SORGENTE_BIN,
        OUT_TALEC_MODULO_PRINCIPALE_SORGENTE_HEX,
        input_source=input_source,
        write=write,
        verbose=verbose,
    )


def emit_talec_moduli_sorgente_e2e(*, write: bool, verbose: bool) -> bytes:
    return _emit_moduli_sorgente(
        "TalecModuliSorgenteCanone",
        "TalecModuliSorgente",
        "talec-moduli-sorgente-e2e",
        OUT_TALEC_MODULI_SORGENTE_E2E_BIN,
        OUT_TALEC_MODULI_SORGENTE_E2E_HEX,
        write=write,
        verbose=verbose,
    )


def emit_talec_moduli_rig1(
    *,
    write: bool,
    verbose: bool,
    input_libreria: bytes | None = None,
    input_principale: bytes | None = None,
) -> bytes:
    """PNT-0427 Bozza: due unità sorgente ordinate -> RIG1 o TFD1."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI_FRONTEND)
    moduli = si.load_seed(SEED_TALEC_MODULI_SORGENTE)
    duplicati = set(prog.routines) & set(moduli.routines)
    if duplicati:
        raise RuntimeError(
            f"procedure duplicate nel frontend modulare RIG1: {sorted(duplicati)}"
        )
    prog.routines.update(moduli.routines)
    libreria = (
        SORGENTE_TALEC_MODULO_LIBRERIA.read_bytes()
        if input_libreria is None
        else input_libreria
    )
    principale = (
        SORGENTE_TALEC_MODULO_PRINCIPALE.read_bytes()
        if input_principale is None
        else input_principale
    )
    for ruolo, payload in (("libreria", libreria), ("principale", principale)):
        if len(payload) > MAX_SORGENTE_TALEC_MODULO:
            raise RuntimeError(
                f"unità modulo {ruolo} oltre {MAX_SORGENTE_TALEC_MODULO} byte"
            )
    ingresso = "TalecModuliSorgenteRIG1"
    em = StructuredEmitter(
        si,
        prog,
        compatta_codice=True,
        compatta_rami_vuoti=True,
        compatta_assegnazioni_inerti=True,
        compatta_assegnazioni_comuni=True,
        compatta_risultati_vuoti=True,
        compatta_letterali_byte=True,
        compatta_letterali_comuni=True,
        compatta_liste_comuni=True,
        compatta_alias_chiamata=True,
    )
    blob = em.build_entry_with_two_bytes(
        ingresso, libreria, principale, pack_u64=True
    )
    if verbose:
        print(
            f"talec-moduli-rig1.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso} "
            f"libreria={len(libreria)} principale={len(principale)}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-moduli-rig1 oltre FILE_CAP")
    if write:
        OUT_TALEC_MODULI_RIG1_BIN.write_bytes(blob)
        OUT_TALEC_MODULI_RIG1_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def _carica_programma_interfaccia_pubblica():
    """Carica PNT-0329…0347 con gli adattatori pubblici PNT-0428…PNT-0442."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI,
        SEED_TALELD_MODULI,
        SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI,
        SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI,
        SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI,
        SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE,
        SEED_TALEC_TRE_MODULI,
        SEED_TALEC_DIPENDENZA_TRANSITIVA,
        SEED_TALEC_GRAFO_DIAMANTE,
        SEED_TALEC_GRAFO_CINQUE,
        SEED_TALELD_ORDINE_OGGETTI,
        SEED_TALELD_PACCHETTO_OGGETTI,
        SEED_TALELD_PACCHETTO_PARAMETRICO,
        SEED_TALELD_GRAFO_METADATI,
        SEED_TALELD_ORDINAMENTO_TOPOLOGICO,
        SEED_TALELD_PIANO_PARAMETRICO,
        SEED_TALELD_EMISSIONE_GENERALE,
        SEED_TALELD_PACCHETTO_TOPOLOGICO,
        SEED_TALEC_INTERFACCIA_PUBBLICA,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(
                "procedure duplicate nell'interfaccia pubblica: "
                f"{sorted(duplicati)}"
            )
        prog.routines.update(aggiunta.routines)
    return si, prog


def _valore_canone_interfaccia_pubblica(ingresso: str) -> bytes:
    si, prog = _carica_programma_interfaccia_pubblica()
    return bytes(si.Interpreter(prog).call(ingresso, []))


def _emit_interfaccia_pubblica_esterna(
    ingresso: str,
    nome: str,
    first: bytes,
    second: bytes | None,
    third: bytes | None,
    out_bin: Path,
    out_hex: Path,
    *,
    fourth: bytes | None = None,
    extra_args: tuple[int, ...] = (),
    max_input_size: int = MAX_SORGENTE_TALEC_MODULO,
    write: bool,
    verbose: bool,
) -> bytes:
    """Materializza uno stadio separato della candidata PNT-0428."""
    for indice, payload in enumerate(
        (first,)
        if second is None
        else (first, second)
        if third is None
        else (first, second, third)
        if fourth is None
        else (first, second, third, fourth),
        start=1,
    ):
        if len(payload) > max_input_size:
            raise RuntimeError(
                f"ingresso {indice} di {nome} oltre "
                f"{max_input_size} byte"
            )
    si, prog = _carica_programma_interfaccia_pubblica()
    em = StructuredEmitter(
        si,
        prog,
        compatta_codice=True,
        compatta_rami_vuoti=True,
        compatta_assegnazioni_inerti=True,
        compatta_assegnazioni_comuni=True,
        compatta_risultati_vuoti=True,
        compatta_letterali_comuni=True,
        compatta_liste_comuni=True,
        compatta_alias_chiamata=True,
    )
    if second is None:
        blob = em.build_entry_with_bytes(ingresso, first, extra_args)
    elif third is None:
        if extra_args:
            raise RuntimeError("argomenti naturali non ammessi con due unità byte")
        blob = em.build_entry_with_two_bytes(ingresso, first, second)
    elif fourth is None:
        if extra_args:
            raise RuntimeError("argomenti naturali non ammessi con tre unità byte")
        blob = em.build_entry_with_three_bytes(ingresso, first, second, third)
    else:
        if extra_args:
            raise RuntimeError("argomenti naturali non ammessi con quattro unità byte")
        blob = em.build_entry_with_four_bytes(
            ingresso, first, second, third, fourth
        )
    if verbose:
        dimensioni = f"{len(first)}" + (
            "" if second is None else f"+{len(second)}"
        ) + (
            "" if third is None else f"+{len(third)}"
        ) + (
            "" if fourth is None else f"+{len(fourth)}"
        )
        print(
            f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} "
            f"ingresso={ingresso} dati={dimensioni}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_interfaccia_pubblica(
    *,
    write: bool,
    verbose: bool,
    input_source: bytes | None = None,
    expected_modular_role: int | None = None,
) -> bytes:
    sorgente = (
        SORGENTE_TALEC_MODULO_MULTIPLO_LIBRERIA.read_bytes()
        if input_source is None
        else input_source
    )
    return _emit_interfaccia_pubblica_esterna(
        "TalecInterfacciaPubblica"
        if expected_modular_role is None
        else "TalecInterfacciaModularePubblica",
        "talec-interfaccia-pubblica"
        if expected_modular_role is None
        else "talec-interfaccia-modulare-pubblica",
        sorgente,
        None,
        None,
        OUT_TALEC_INTERFACCIA_PUBBLICA_BIN,
        OUT_TALEC_INTERFACCIA_PUBBLICA_HEX,
        extra_args=()
        if expected_modular_role is None
        else (expected_modular_role,),
        write=write,
        verbose=verbose,
    )


def emit_talec_oggetto_libreria_interfaccia(
    *,
    write: bool,
    verbose: bool,
    input_source: bytes | None = None,
    expected_modular_role: int | None = None,
) -> bytes:
    sorgente = (
        SORGENTE_TALEC_MODULO_MULTIPLO_LIBRERIA.read_bytes()
        if input_source is None
        else input_source
    )
    return _emit_interfaccia_pubblica_esterna(
        "TalecOggettoLibreriaInterfacciaPubblica"
        if expected_modular_role is None
        else "TalecOggettoLibreriaTrePubblico",
        "talec-oggetto-libreria-interfaccia"
        if expected_modular_role is None
        else "talec-oggetto-libreria-tre-pubblico",
        sorgente,
        None,
        None,
        OUT_TALEC_OGGETTO_LIBRERIA_INTERFACCIA_BIN,
        OUT_TALEC_OGGETTO_LIBRERIA_INTERFACCIA_HEX,
        extra_args=()
        if expected_modular_role is None
        else (expected_modular_role,),
        write=write,
        verbose=verbose,
    )


def emit_talec_oggetto_principale_interfaccia(
    *,
    write: bool,
    verbose: bool,
    input_source: bytes | None = None,
    input_tali: bytes | None = None,
) -> bytes:
    sorgente = (
        SORGENTE_TALEC_MODULO_MULTIPLO_PRINCIPALE.read_bytes()
        if input_source is None
        else input_source
    )
    tali = (
        _valore_canone_interfaccia_pubblica("InterfacciaMatematicaCanone")
        if input_tali is None
        else input_tali
    )
    return _emit_interfaccia_pubblica_esterna(
        "TalecOggettoPrincipaleInterfacciaPubblica",
        "talec-oggetto-principale-interfaccia",
        sorgente,
        tali,
        None,
        OUT_TALEC_OGGETTO_PRINCIPALE_INTERFACCIA_BIN,
        OUT_TALEC_OGGETTO_PRINCIPALE_INTERFACCIA_HEX,
        write=write,
        verbose=verbose,
    )


def emit_taleld_interfaccia_pubblica(
    *,
    write: bool,
    verbose: bool,
    input_libreria: bytes | None = None,
    input_principale: bytes | None = None,
) -> bytes:
    libreria = (
        _valore_canone_interfaccia_pubblica("TalecModuloLibreriaMultiplaCanone")
        if input_libreria is None
        else input_libreria
    )
    principale = (
        _valore_canone_interfaccia_pubblica("TalecModuloPrincipaleMultiploCanone")
        if input_principale is None
        else input_principale
    )
    return _emit_interfaccia_pubblica_esterna(
        "TaleldInterfacciaPubblica",
        "taleld-interfaccia-pubblica",
        libreria,
        principale,
        None,
        OUT_TALELD_INTERFACCIA_PUBBLICA_BIN,
        OUT_TALELD_INTERFACCIA_PUBBLICA_HEX,
        write=write,
        verbose=verbose,
    )


def emit_talec_oggetto_principale_tre_interfaccia(
    *,
    write: bool,
    verbose: bool,
    input_source: bytes | None = None,
    input_tali_algebra: bytes | None = None,
    input_tali_matematica: bytes | None = None,
) -> bytes:
    sorgente = (
        _valore_canone_interfaccia_pubblica("TestoCanonePrincipaleTreS")
        if input_source is None
        else input_source
    )
    tali_algebra = (
        _valore_canone_interfaccia_pubblica("TalecInterfacciaAlgebraTreCanone")
        if input_tali_algebra is None
        else input_tali_algebra
    )
    tali_matematica = (
        _valore_canone_interfaccia_pubblica("TalecInterfacciaMatematicaTreCanone")
        if input_tali_matematica is None
        else input_tali_matematica
    )
    return _emit_interfaccia_pubblica_esterna(
        "TalecOggettoPrincipaleTreInterfacciaPubblica",
        "talec-oggetto-principale-tre-interfaccia",
        sorgente,
        tali_algebra,
        tali_matematica,
        OUT_TALEC_OGGETTO_PRINCIPALE_TRE_INTERFACCIA_BIN,
        OUT_TALEC_OGGETTO_PRINCIPALE_TRE_INTERFACCIA_HEX,
        write=write,
        verbose=verbose,
    )


def emit_talec_oggetto_matematica_tre_interfaccia(
    *,
    write: bool,
    verbose: bool,
    input_source: bytes | None = None,
    input_tali_algebra: bytes | None = None,
) -> bytes:
    sorgente = (
        _valore_canone_interfaccia_pubblica("TestoCanoneMatematicaTransitivaS")
        if input_source is None
        else input_source
    )
    tali_algebra = (
        _valore_canone_interfaccia_pubblica("TalecInterfacciaAlgebraTreCanone")
        if input_tali_algebra is None
        else input_tali_algebra
    )
    return _emit_interfaccia_pubblica_esterna(
        "TalecOggettoRamoPubblico",
        "talec-oggetto-matematica-tre-interfaccia",
        sorgente,
        tali_algebra,
        None,
        OUT_TALEC_OGGETTO_MATEMATICA_TRE_INTERFACCIA_BIN,
        OUT_TALEC_OGGETTO_MATEMATICA_TRE_INTERFACCIA_HEX,
        write=write,
        verbose=verbose,
    )


def emit_talec_oggetto_principale_diamante_interfaccia(
    *,
    write: bool,
    verbose: bool,
    input_source: bytes | None = None,
    input_tali_matematica: bytes | None = None,
    input_tali_calcolo: bytes | None = None,
) -> bytes:
    sorgente = (
        _valore_canone_interfaccia_pubblica("TestoCanonePrincipaleDiamanteS")
        if input_source is None
        else input_source
    )
    tali_matematica = (
        _valore_canone_interfaccia_pubblica(
            "TalecInterfacciaMatematicaTransitivaCanone"
        )
        if input_tali_matematica is None
        else input_tali_matematica
    )
    tali_calcolo = (
        _valore_canone_interfaccia_pubblica(
            "TalecInterfacciaCalcoloDiamanteCanone"
        )
        if input_tali_calcolo is None
        else input_tali_calcolo
    )
    return _emit_interfaccia_pubblica_esterna(
        "TalecOggettoPrincipaleDiamanteInterfacciaPubblica",
        "talec-oggetto-principale-diamante-interfaccia",
        sorgente,
        tali_matematica,
        tali_calcolo,
        OUT_TALEC_OGGETTO_PRINCIPALE_DIAMANTE_INTERFACCIA_BIN,
        OUT_TALEC_OGGETTO_PRINCIPALE_DIAMANTE_INTERFACCIA_HEX,
        write=write,
        verbose=verbose,
    )


def emit_talec_oggetto_principale_transitivo_interfaccia(
    *,
    write: bool,
    verbose: bool,
    input_source: bytes | None = None,
    input_tali_matematica: bytes | None = None,
) -> bytes:
    sorgente = (
        _valore_canone_interfaccia_pubblica("TestoCanonePrincipaleTransitivoS")
        if input_source is None
        else input_source
    )
    tali_matematica = (
        _valore_canone_interfaccia_pubblica(
            "TalecInterfacciaMatematicaTransitivaCanone"
        )
        if input_tali_matematica is None
        else input_tali_matematica
    )
    return _emit_interfaccia_pubblica_esterna(
        "TalecOggettoPrincipaleTransitivoInterfacciaPubblica",
        "talec-oggetto-principale-transitivo-interfaccia",
        sorgente,
        tali_matematica,
        None,
        OUT_TALEC_OGGETTO_PRINCIPALE_TRANSITIVO_INTERFACCIA_BIN,
        OUT_TALEC_OGGETTO_PRINCIPALE_TRANSITIVO_INTERFACCIA_HEX,
        write=write,
        verbose=verbose,
    )


def emit_taleld_tre_interfaccia_pubblica(
    *,
    write: bool,
    verbose: bool,
    input_algebra: bytes | None = None,
    input_matematica: bytes | None = None,
    input_principale: bytes | None = None,
) -> bytes:
    algebra = (
        _valore_canone_interfaccia_pubblica("TalecModuloAlgebraTreCanone")
        if input_algebra is None
        else input_algebra
    )
    matematica = (
        _valore_canone_interfaccia_pubblica("TalecModuloMatematicaTreCanone")
        if input_matematica is None
        else input_matematica
    )
    principale = (
        _valore_canone_interfaccia_pubblica("TalecModuloPrincipaleTreCanone")
        if input_principale is None
        else input_principale
    )
    return _emit_interfaccia_pubblica_esterna(
        "TaleldTreInterfacciaPubblica",
        "taleld-tre-interfaccia-pubblica",
        algebra,
        matematica,
        principale,
        OUT_TALELD_TRE_INTERFACCIA_PUBBLICA_BIN,
        OUT_TALELD_TRE_INTERFACCIA_PUBBLICA_HEX,
        write=write,
        verbose=verbose,
    )


def emit_taleld_diamante_interfaccia_pubblica(
    *,
    write: bool,
    verbose: bool,
    input_algebra: bytes | None = None,
    input_matematica: bytes | None = None,
    input_calcolo: bytes | None = None,
    input_principale: bytes | None = None,
    input_objects: tuple[bytes, bytes, bytes, bytes] | None = None,
) -> bytes:
    if input_objects is not None:
        if any(
            oggetto is not None
            for oggetto in (
                input_algebra,
                input_matematica,
                input_calcolo,
                input_principale,
            )
        ):
            raise RuntimeError(
                "input_objects non è combinabile con gli ingressi nominati"
            )
        if len(input_objects) != 4:
            raise RuntimeError("il collegatore pubblico richiede quattro TALO")
        oggetti = input_objects
    else:
        algebra = (
            _valore_canone_interfaccia_pubblica("TalecModuloAlgebraTreCanone")
            if input_algebra is None
            else input_algebra
        )
        matematica = (
            _valore_canone_interfaccia_pubblica(
                "TalecModuloMatematicaTransitivaCanone"
            )
            if input_matematica is None
            else input_matematica
        )
        calcolo = (
            _valore_canone_interfaccia_pubblica(
                "TalecModuloCalcoloDiamanteCanone"
            )
            if input_calcolo is None
            else input_calcolo
        )
        principale = (
            _valore_canone_interfaccia_pubblica(
                "TalecModuloPrincipaleDiamanteCanone"
            )
            if input_principale is None
            else input_principale
        )
        if all(
            oggetto is None
            for oggetto in (
                input_algebra,
                input_matematica,
                input_calcolo,
                input_principale,
            )
        ):
            # Testimone attuativo non canonico della proprietà PNT-0436.
            oggetti = (calcolo, principale, algebra, matematica)
        else:
            # Compatibilità per i chiamanti PNT-0435 con argomenti nominati.
            oggetti = (algebra, matematica, calcolo, principale)
    return _emit_interfaccia_pubblica_esterna(
        "TaleldDiamanteInterfacciaPubblica",
        "taleld-diamante-interfaccia-pubblica",
        oggetti[0],
        oggetti[1],
        oggetti[2],
        OUT_TALELD_DIAMANTE_INTERFACCIA_PUBBLICA_BIN,
        OUT_TALELD_DIAMANTE_INTERFACCIA_PUBBLICA_HEX,
        fourth=oggetti[3],
        write=write,
        verbose=verbose,
    )


def emit_taleld_crea_pacchetto_interfaccia_pubblica(
    *,
    write: bool,
    verbose: bool,
    input_objects: tuple[bytes, ...] | None = None,
) -> bytes:
    if input_objects is None:
        oggetti = (
            _valore_canone_interfaccia_pubblica(
                "TalecModuloCalcoloDiamanteCanone"
            ),
            _valore_canone_interfaccia_pubblica(
                "TalecModuloPrincipaleDiamanteCanone"
            ),
            _valore_canone_interfaccia_pubblica("TalecModuloAlgebraTreCanone"),
            _valore_canone_interfaccia_pubblica(
                "TalecModuloMatematicaTransitivaCanone"
            ),
        )
    else:
        if len(input_objects) not in (2, 3, 4):
            raise RuntimeError("il produttore TALP v2 pubblico richiede 2–4 TALO")
        oggetti = input_objects
    ingressi = {
        2: "TaleldCreaPacchettoParametricoDueInterfacciaPubblica",
        3: "TaleldCreaPacchettoParametricoTreInterfacciaPubblica",
        4: "TaleldCreaPacchettoParametricoQuattroInterfacciaPubblica",
    }
    return _emit_interfaccia_pubblica_esterna(
        ingressi[len(oggetti)],
        "taleld-crea-pacchetto-interfaccia-pubblica",
        oggetti[0],
        oggetti[1],
        oggetti[2] if len(oggetti) >= 3 else None,
        OUT_TALELD_CREA_PACCHETTO_INTERFACCIA_PUBBLICA_BIN,
        OUT_TALELD_CREA_PACCHETTO_INTERFACCIA_PUBBLICA_HEX,
        fourth=oggetti[3] if len(oggetti) == 4 else None,
        write=write,
        verbose=verbose,
    )


def emit_taleld_pacchetto_interfaccia_pubblica(
    *,
    write: bool,
    verbose: bool,
    input_package: bytes | None = None,
) -> bytes:
    pacchetto = (
        _valore_canone_interfaccia_pubblica("PacchettoParametricoQuattroCanone")
        if input_package is None
        else input_package
    )
    return _emit_interfaccia_pubblica_esterna(
        "TaleldDaPacchettoParametricoInterfacciaPubblica",
        "taleld-pacchetto-interfaccia-pubblica",
        pacchetto,
        None,
        None,
        OUT_TALELD_PACCHETTO_INTERFACCIA_PUBBLICA_BIN,
        OUT_TALELD_PACCHETTO_INTERFACCIA_PUBBLICA_HEX,
        max_input_size=2048,
        write=write,
        verbose=verbose,
    )


def emit_talec_catena_interfaccia_pubblica(
    *, write: bool, verbose: bool
) -> tuple[bytes, ...]:
    """Rigenera gli stadi osservabili delle candidate PNT-0428…PNT-0442."""
    return (
        emit_talec_interfaccia_pubblica(write=write, verbose=verbose),
        emit_talec_oggetto_libreria_interfaccia(write=write, verbose=verbose),
        emit_talec_oggetto_principale_interfaccia(
            write=write, verbose=verbose
        ),
        emit_taleld_interfaccia_pubblica(write=write, verbose=verbose),
        emit_talec_oggetto_principale_tre_interfaccia(
            write=write, verbose=verbose
        ),
        emit_talec_oggetto_matematica_tre_interfaccia(
            write=write, verbose=verbose
        ),
        emit_talec_oggetto_principale_transitivo_interfaccia(
            write=write, verbose=verbose
        ),
        emit_taleld_tre_interfaccia_pubblica(
            write=write, verbose=verbose
        ),
        emit_talec_oggetto_principale_diamante_interfaccia(
            write=write, verbose=verbose
        ),
        emit_taleld_diamante_interfaccia_pubblica(
            write=write, verbose=verbose
        ),
        emit_taleld_crea_pacchetto_interfaccia_pubblica(
            write=write, verbose=verbose
        ),
        emit_taleld_pacchetto_interfaccia_pubblica(
            write=write, verbose=verbose
        ),
    )


def _emit_moduli_multipli(ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool) -> bytes:
    """PNT-0331 Accettata: due esportazioni e due rilocazioni sorgente."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI,
        SEED_TALELD_MODULI,
        SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI,
        SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nei moduli multipli: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_modulo_libreria_multipla(*, write: bool, verbose: bool) -> bytes:
    return _emit_moduli_multipli("TalecModuloLibreriaMultiplaSorgenteCanone", "talec-modulo-libreria-multipla", OUT_TALEC_MODULO_LIBRERIA_MULTIPLA_BIN, OUT_TALEC_MODULO_LIBRERIA_MULTIPLA_HEX, write=write, verbose=verbose)


def emit_talec_modulo_principale_multiplo(*, write: bool, verbose: bool) -> bytes:
    return _emit_moduli_multipli("TalecModuloPrincipaleMultiploSorgenteCanone", "talec-modulo-principale-multiplo", OUT_TALEC_MODULO_PRINCIPALE_MULTIPLO_BIN, OUT_TALEC_MODULO_PRINCIPALE_MULTIPLO_HEX, write=write, verbose=verbose)


def emit_talec_moduli_multipli_e2e(*, write: bool, verbose: bool) -> bytes:
    return _emit_moduli_multipli("TalecModuliMultipliSorgenteCanone", "talec-moduli-multipli-e2e", OUT_TALEC_MODULI_MULTIPLI_E2E_BIN, OUT_TALEC_MODULI_MULTIPLI_E2E_HEX, write=write, verbose=verbose)


def _emit_interfaccia_moduli(ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool) -> bytes:
    """PNT-0332 Accettata: produce o consuma l'interfaccia binaria TALI."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI,
        SEED_TALELD_MODULI,
        SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI,
        SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI,
        SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nell'interfaccia moduli: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_interfaccia_matematica(*, write: bool, verbose: bool) -> bytes:
    return _emit_interfaccia_moduli("TalecInterfacciaLibreriaCanone", "talec-interfaccia-matematica", OUT_TALEC_INTERFACCIA_MATEMATICA_BIN, OUT_TALEC_INTERFACCIA_MATEMATICA_HEX, write=write, verbose=verbose)


def emit_talec_principale_da_interfaccia(*, write: bool, verbose: bool) -> bytes:
    return _emit_interfaccia_moduli("TalecPrincipaleDaInterfacciaCanone", "talec-principale-da-interfaccia", OUT_TALEC_PRINCIPALE_DA_INTERFACCIA_BIN, OUT_TALEC_PRINCIPALE_DA_INTERFACCIA_HEX, write=write, verbose=verbose)


def emit_talec_moduli_interfaccia_e2e(*, write: bool, verbose: bool) -> bytes:
    return _emit_interfaccia_moduli("TalecModuliConInterfacciaCanone", "talec-moduli-interfaccia-e2e", OUT_TALEC_MODULI_INTERFACCIA_E2E_BIN, OUT_TALEC_MODULI_INTERFACCIA_E2E_HEX, write=write, verbose=verbose)


def emit_talec_principale_importi_invertiti(*, write: bool, verbose: bool) -> bytes:
    return _emit_interfaccia_moduli("TalecPrincipaleImportiInvertitiCanone", "talec-principale-importi-invertiti", OUT_TALEC_PRINCIPALE_IMPORTI_INVERTITI_BIN, OUT_TALEC_PRINCIPALE_IMPORTI_INVERTITI_HEX, write=write, verbose=verbose)


def emit_talec_moduli_codegen_interfaccia(*, write: bool, verbose: bool) -> bytes:
    return _emit_interfaccia_moduli("TalecModuliCodegenInterfacciaCanone", "talec-moduli-codegen-interfaccia", OUT_TALEC_MODULI_CODEGEN_INTERFACCIA_BIN, OUT_TALEC_MODULI_CODEGEN_INTERFACCIA_HEX, write=write, verbose=verbose)


def emit_talec_principale_un_importo(*, write: bool, verbose: bool) -> bytes:
    return _emit_interfaccia_moduli("TalecPrincipaleUnImportoCanone", "talec-principale-un-importo", OUT_TALEC_PRINCIPALE_UN_IMPORTO_BIN, OUT_TALEC_PRINCIPALE_UN_IMPORTO_HEX, write=write, verbose=verbose)


def emit_talec_moduli_importi_parametrici(*, write: bool, verbose: bool) -> bytes:
    return _emit_interfaccia_moduli("TalecModuliImportiParametriciCanone", "talec-moduli-importi-parametrici", OUT_TALEC_MODULI_IMPORTI_PARAMETRICI_BIN, OUT_TALEC_MODULI_IMPORTI_PARAMETRICI_HEX, write=write, verbose=verbose)


def _emit_firme_interfaccia(ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool) -> bytes:
    """PNT-0335 Accettata: firme TALI unarie/nullarie osservabili."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nelle firme TALI: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_interfaccia_firme(*, write: bool, verbose: bool) -> bytes:
    return _emit_firme_interfaccia("TalecInterfacciaFirmeCanone", "talec-interfaccia-firme", OUT_TALEC_INTERFACCIA_FIRME_BIN, OUT_TALEC_INTERFACCIA_FIRME_HEX, write=write, verbose=verbose)


def emit_talec_principale_firma_nullaria(*, write: bool, verbose: bool) -> bytes:
    return _emit_firme_interfaccia("TalecPrincipaleFirmaNullariaCanone", "talec-principale-firma-nullaria", OUT_TALEC_PRINCIPALE_FIRMA_NULLARIA_BIN, OUT_TALEC_PRINCIPALE_FIRMA_NULLARIA_HEX, write=write, verbose=verbose)


def emit_talec_moduli_firma_nullaria(*, write: bool, verbose: bool) -> bytes:
    return _emit_firme_interfaccia("TalecModuliFirmaNullariaCanone", "talec-moduli-firma-nullaria", OUT_TALEC_MODULI_FIRMA_NULLARIA_BIN, OUT_TALEC_MODULI_FIRMA_NULLARIA_HEX, write=write, verbose=verbose)


def _emit_firme_binarie(ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool) -> bytes:
    """PNT-0336 Accettata: firma binaria omogenea e argomenti X0/X1."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nelle firme binarie: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_interfaccia_firme_binarie(*, write: bool, verbose: bool) -> bytes:
    return _emit_firme_binarie("TalecInterfacciaFirmeBinarieCanone", "talec-interfaccia-firme-binarie", OUT_TALEC_INTERFACCIA_FIRME_BINARIE_BIN, OUT_TALEC_INTERFACCIA_FIRME_BINARIE_HEX, write=write, verbose=verbose)


def emit_talec_principale_firma_binaria(*, write: bool, verbose: bool) -> bytes:
    return _emit_firme_binarie("TalecPrincipaleFirmaBinariaCanone", "talec-principale-firma-binaria", OUT_TALEC_PRINCIPALE_FIRMA_BINARIA_BIN, OUT_TALEC_PRINCIPALE_FIRMA_BINARIA_HEX, write=write, verbose=verbose)


def emit_talec_moduli_firma_binaria(*, write: bool, verbose: bool) -> bytes:
    return _emit_firme_binarie("TalecModuliFirmaBinariaCanone", "talec-moduli-firma-binaria", OUT_TALEC_MODULI_FIRMA_BINARIA_BIN, OUT_TALEC_MODULI_FIRMA_BINARIA_HEX, write=write, verbose=verbose)


def _emit_tre_moduli(ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool) -> bytes:
    """PNT-0337 Accettata: due TALI, tre oggetti e due librerie indipendenti."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE, SEED_TALEC_TRE_MODULI,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nei tre moduli: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_interfaccia_algebra_tre(*, write: bool, verbose: bool) -> bytes:
    return _emit_tre_moduli("TalecInterfacciaAlgebraTreCanone", "talec-interfaccia-algebra-tre", OUT_TALEC_INTERFACCIA_ALGEBRA_TRE_BIN, OUT_TALEC_INTERFACCIA_ALGEBRA_TRE_HEX, write=write, verbose=verbose)


def emit_talec_interfaccia_matematica_tre(*, write: bool, verbose: bool) -> bytes:
    return _emit_tre_moduli("TalecInterfacciaMatematicaTreCanone", "talec-interfaccia-matematica-tre", OUT_TALEC_INTERFACCIA_MATEMATICA_TRE_BIN, OUT_TALEC_INTERFACCIA_MATEMATICA_TRE_HEX, write=write, verbose=verbose)


def emit_talec_principale_tre(*, write: bool, verbose: bool) -> bytes:
    return _emit_tre_moduli("TalecPrincipaleTreCanone", "talec-principale-tre", OUT_TALEC_PRINCIPALE_TRE_BIN, OUT_TALEC_PRINCIPALE_TRE_HEX, write=write, verbose=verbose)


def emit_talec_tre_moduli(*, write: bool, verbose: bool) -> bytes:
    return _emit_tre_moduli("TalecTreModuliCanone", "talec-tre-moduli", OUT_TALEC_TRE_MODULI_BIN, OUT_TALEC_TRE_MODULI_HEX, write=write, verbose=verbose)


def _emit_dipendenza_transitiva(ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool) -> bytes:
    """PNT-0338 Accettata: una libreria importa e chiama un'altra libreria."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE, SEED_TALEC_TRE_MODULI,
        SEED_TALEC_DIPENDENZA_TRANSITIVA,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nella dipendenza transitiva: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_interfaccia_matematica_transitiva(*, write: bool, verbose: bool) -> bytes:
    return _emit_dipendenza_transitiva("TalecInterfacciaMatematicaTransitivaCanone", "talec-interfaccia-matematica-transitiva", OUT_TALEC_INTERFACCIA_MATEMATICA_TRANSITIVA_BIN, OUT_TALEC_INTERFACCIA_MATEMATICA_TRANSITIVA_HEX, write=write, verbose=verbose)


def emit_talec_matematica_transitiva(*, write: bool, verbose: bool) -> bytes:
    return _emit_dipendenza_transitiva("TalecMatematicaTransitivaCanone", "talec-matematica-transitiva", OUT_TALEC_MATEMATICA_TRANSITIVA_BIN, OUT_TALEC_MATEMATICA_TRANSITIVA_HEX, write=write, verbose=verbose)


def emit_talec_principale_transitivo(*, write: bool, verbose: bool) -> bytes:
    return _emit_dipendenza_transitiva("TalecPrincipaleTransitivoCanone", "talec-principale-transitivo", OUT_TALEC_PRINCIPALE_TRANSITIVO_BIN, OUT_TALEC_PRINCIPALE_TRANSITIVO_HEX, write=write, verbose=verbose)


def emit_talec_dipendenza_transitiva(*, write: bool, verbose: bool) -> bytes:
    return _emit_dipendenza_transitiva("TalecDipendenzaTransitivaCanone", "talec-dipendenza-transitiva", OUT_TALEC_DIPENDENZA_TRANSITIVA_BIN, OUT_TALEC_DIPENDENZA_TRANSITIVA_HEX, write=write, verbose=verbose)


def _emit_grafo_diamante(ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool) -> bytes:
    """PNT-0339 Accettata: due librerie condividono la stessa dipendenza."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE, SEED_TALEC_TRE_MODULI,
        SEED_TALEC_DIPENDENZA_TRANSITIVA, SEED_TALEC_GRAFO_DIAMANTE,
        SEED_TALEC_GRAFO_CINQUE,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nel grafo a diamante: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_talec_interfaccia_calcolo_diamante(*, write: bool, verbose: bool) -> bytes:
    return _emit_grafo_diamante("TalecInterfacciaCalcoloDiamanteCanone", "talec-interfaccia-calcolo-diamante", OUT_TALEC_INTERFACCIA_CALCOLO_DIAMANTE_BIN, OUT_TALEC_INTERFACCIA_CALCOLO_DIAMANTE_HEX, write=write, verbose=verbose)


def emit_talec_calcolo_diamante(*, write: bool, verbose: bool) -> bytes:
    return _emit_grafo_diamante("TalecCalcoloDiamanteCanone", "talec-calcolo-diamante", OUT_TALEC_CALCOLO_DIAMANTE_BIN, OUT_TALEC_CALCOLO_DIAMANTE_HEX, write=write, verbose=verbose)


def emit_talec_principale_diamante(*, write: bool, verbose: bool) -> bytes:
    return _emit_grafo_diamante("TalecPrincipaleDiamanteCanone", "talec-principale-diamante", OUT_TALEC_PRINCIPALE_DIAMANTE_BIN, OUT_TALEC_PRINCIPALE_DIAMANTE_HEX, write=write, verbose=verbose)


def emit_talec_grafo_diamante(*, write: bool, verbose: bool) -> bytes:
    return _emit_grafo_diamante("TalecGrafoDiamanteCanone", "talec-grafo-diamante", OUT_TALEC_GRAFO_DIAMANTE_BIN, OUT_TALEC_GRAFO_DIAMANTE_HEX, write=write, verbose=verbose)


def emit_taleld_ordine_oggetti(*, write: bool, verbose: bool) -> bytes:
    """PNT-0340 Accettata: normalizzazione dell'ordine dei quattro TALO."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE, SEED_TALEC_TRE_MODULI,
        SEED_TALEC_DIPENDENZA_TRANSITIVA, SEED_TALEC_GRAFO_DIAMANTE,
        SEED_TALELD_ORDINE_OGGETTI,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nell'ordine oggetti: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry("TaleldGrafoDiamanteSenzaOrdineCanone")
    if verbose:
        print(f"taleld-ordine-oggetti.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso=TaleldGrafoDiamanteSenzaOrdineCanone")
    if len(blob) > 0x10000:
        raise RuntimeError("taleld-ordine-oggetti oltre FILE_CAP")
    if write:
        OUT_TALELD_ORDINE_OGGETTI_BIN.write_bytes(blob)
        OUT_TALELD_ORDINE_OGGETTI_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_taleld_pacchetto_oggetti(*, write: bool, verbose: bool) -> bytes:
    """PNT-0341 Accettata: pacchetto TALP v1 dei quattro TALO."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE, SEED_TALEC_TRE_MODULI,
        SEED_TALEC_DIPENDENZA_TRANSITIVA, SEED_TALEC_GRAFO_DIAMANTE,
        SEED_TALELD_ORDINE_OGGETTI, SEED_TALELD_PACCHETTO_OGGETTI,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nel pacchetto oggetti: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry("TaleldPacchettoOggettiCanone")
    if verbose:
        print(f"taleld-pacchetto-oggetti.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso=TaleldPacchettoOggettiCanone")
    if len(blob) > 0x10000:
        raise RuntimeError("taleld-pacchetto-oggetti oltre FILE_CAP")
    if write:
        OUT_TALELD_PACCHETTO_OGGETTI_BIN.write_bytes(blob)
        OUT_TALELD_PACCHETTO_OGGETTI_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def _emit_taleld_pacchetto_parametrico(
    ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool
) -> bytes:
    """Abbassa un ingresso TALP v2 del prodotto conforme a PNT-0342."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE, SEED_TALEC_TRE_MODULI,
        SEED_TALEC_DIPENDENZA_TRANSITIVA, SEED_TALEC_GRAFO_DIAMANTE,
        SEED_TALELD_ORDINE_OGGETTI, SEED_TALELD_PACCHETTO_OGGETTI,
        SEED_TALELD_PACCHETTO_PARAMETRICO,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nel pacchetto parametrico: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_taleld_pacchetto_parametrico_due(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_pacchetto_parametrico("TaleldPacchettoParametricoDueCanone", "taleld-pacchetto-parametrico-due", OUT_TALELD_PACCHETTO_PARAMETRICO_DUE_BIN, OUT_TALELD_PACCHETTO_PARAMETRICO_DUE_HEX, write=write, verbose=verbose)


def emit_taleld_pacchetto_parametrico_tre(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_pacchetto_parametrico("TaleldPacchettoParametricoTreCanone", "taleld-pacchetto-parametrico-tre", OUT_TALELD_PACCHETTO_PARAMETRICO_TRE_BIN, OUT_TALELD_PACCHETTO_PARAMETRICO_TRE_HEX, write=write, verbose=verbose)


def emit_taleld_pacchetto_parametrico(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_pacchetto_parametrico("TaleldPacchettoParametricoCanone", "taleld-pacchetto-parametrico", OUT_TALELD_PACCHETTO_PARAMETRICO_BIN, OUT_TALELD_PACCHETTO_PARAMETRICO_HEX, write=write, verbose=verbose)


def emit_taleld_grafo_metadati(*, write: bool, verbose: bool) -> bytes:
    """PNT-0343 Accettata: deriva il diamante dalle sezioni SIMBOLI/STRINGHE."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE, SEED_TALEC_TRE_MODULI,
        SEED_TALEC_DIPENDENZA_TRANSITIVA, SEED_TALEC_GRAFO_DIAMANTE,
        SEED_TALELD_ORDINE_OGGETTI, SEED_TALELD_GRAFO_METADATI,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nel grafo da metadati: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    ingresso = "TaleldGrafoDaMetadatiCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"taleld-grafo-metadati.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("taleld-grafo-metadati oltre FILE_CAP")
    if write:
        OUT_TALELD_GRAFO_METADATI_BIN.write_bytes(blob)
        OUT_TALELD_GRAFO_METADATI_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_taleld_ordinamento_topologico(*, write: bool, verbose: bool) -> bytes:
    """PNT-0344 Accettata: piano topologico deterministico da simboli TALO."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE, SEED_TALEC_TRE_MODULI,
        SEED_TALEC_DIPENDENZA_TRANSITIVA, SEED_TALEC_GRAFO_DIAMANTE,
        SEED_TALELD_ORDINE_OGGETTI, SEED_TALELD_GRAFO_METADATI,
        SEED_TALELD_ORDINAMENTO_TOPOLOGICO,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nell'ordinamento topologico: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    ingresso = "TaleldGrafoTopologicoCanone"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"taleld-ordinamento-topologico.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError("taleld-ordinamento-topologico oltre FILE_CAP")
    if write:
        OUT_TALELD_ORDINAMENTO_TOPOLOGICO_BIN.write_bytes(blob)
        OUT_TALELD_ORDINAMENTO_TOPOLOGICO_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def _emit_taleld_piano_parametrico(
    ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool
) -> bytes:
    """Abbassa un ingresso del piano parametrico attuato secondo PNT-0345."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE, SEED_TALEC_TRE_MODULI,
        SEED_TALEC_DIPENDENZA_TRANSITIVA, SEED_TALEC_GRAFO_DIAMANTE,
        SEED_TALELD_ORDINE_OGGETTI, SEED_TALELD_GRAFO_METADATI,
        SEED_TALELD_ORDINAMENTO_TOPOLOGICO, SEED_TALELD_PIANO_PARAMETRICO,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nel piano parametrico: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_taleld_piano_parametrico_due(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_piano_parametrico("TaleldPianoParametricoDueCanone", "taleld-piano-parametrico-due", OUT_TALELD_PIANO_PARAMETRICO_DUE_BIN, OUT_TALELD_PIANO_PARAMETRICO_DUE_HEX, write=write, verbose=verbose)


def emit_taleld_piano_parametrico_tre(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_piano_parametrico("TaleldPianoParametricoTreCanone", "taleld-piano-parametrico-tre", OUT_TALELD_PIANO_PARAMETRICO_TRE_BIN, OUT_TALELD_PIANO_PARAMETRICO_TRE_HEX, write=write, verbose=verbose)


def emit_taleld_piano_parametrico(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_piano_parametrico("TaleldPianoParametricoCanone", "taleld-piano-parametrico", OUT_TALELD_PIANO_PARAMETRICO_BIN, OUT_TALELD_PIANO_PARAMETRICO_HEX, write=write, verbose=verbose)


def _emit_taleld_pacchetto_topologico(
    ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool
) -> bytes:
    """Abbassa un ingresso TALP v2 topologico attuato secondo PNT-0346."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE, SEED_TALEC_TRE_MODULI,
        SEED_TALEC_DIPENDENZA_TRANSITIVA, SEED_TALEC_GRAFO_DIAMANTE,
        SEED_TALEC_GRAFO_CINQUE,
        SEED_TALELD_ORDINE_OGGETTI, SEED_TALELD_PACCHETTO_OGGETTI,
        SEED_TALELD_PACCHETTO_PARAMETRICO, SEED_TALELD_GRAFO_METADATI,
        SEED_TALELD_ORDINAMENTO_TOPOLOGICO, SEED_TALELD_PIANO_PARAMETRICO,
        SEED_TALELD_EMISSIONE_GENERALE, SEED_TALELD_PACCHETTO_TOPOLOGICO,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nel pacchetto topologico: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_taleld_pacchetto_topologico_due(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_pacchetto_topologico("TaleldPacchettoTopologicoDueCanone", "taleld-pacchetto-topologico-due", OUT_TALELD_PACCHETTO_TOPOLOGICO_DUE_BIN, OUT_TALELD_PACCHETTO_TOPOLOGICO_DUE_HEX, write=write, verbose=verbose)


def emit_taleld_pacchetto_topologico_tre(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_pacchetto_topologico("TaleldPacchettoTopologicoTreCanone", "taleld-pacchetto-topologico-tre", OUT_TALELD_PACCHETTO_TOPOLOGICO_TRE_BIN, OUT_TALELD_PACCHETTO_TOPOLOGICO_TRE_HEX, write=write, verbose=verbose)


def emit_taleld_pacchetto_topologico(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_pacchetto_topologico("TaleldPacchettoTopologicoCanone", "taleld-pacchetto-topologico", OUT_TALELD_PACCHETTO_TOPOLOGICO_BIN, OUT_TALELD_PACCHETTO_TOPOLOGICO_HEX, write=write, verbose=verbose)


def emit_taleld_pacchetto_topologico_cinque(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_pacchetto_topologico("TaleldPacchettoTopologicoCinqueCanone", "taleld-pacchetto-topologico-cinque", OUT_TALELD_PACCHETTO_TOPOLOGICO_CINQUE_BIN, OUT_TALELD_PACCHETTO_TOPOLOGICO_CINQUE_HEX, write=write, verbose=verbose)


def _emit_taleld_emissione_generale(
    ingresso: str, nome: str, out_bin: Path, out_hex: Path, *, write: bool, verbose: bool
) -> bytes:
    """Abbassa un ingresso dell'emettitore generale attuato secondo PNT-0347."""
    si = _load_interprete()
    percorsi = (
        SEED_TALEC_FUNZIONI, SEED_TALELD_MODULI, SEED_TALEC_MODULI_SORGENTE,
        SEED_TALELD_MODULI_MULTIPLI, SEED_TALEC_MODULI_MULTIPLI_SORGENTE,
        SEED_TALEC_INTERFACCIA_MODULI, SEED_TALEC_CODEGEN_INTERFACCIA,
        SEED_TALEC_IMPORTI_PARAMETRICI, SEED_TALEC_FIRME_INTERFACCIA,
        SEED_TALEC_FIRME_BINARIE, SEED_TALEC_TRE_MODULI,
        SEED_TALEC_DIPENDENZA_TRANSITIVA, SEED_TALEC_GRAFO_DIAMANTE,
        SEED_TALEC_GRAFO_CINQUE,
        SEED_TALELD_ORDINE_OGGETTI, SEED_TALELD_GRAFO_METADATI,
        SEED_TALELD_ORDINAMENTO_TOPOLOGICO, SEED_TALELD_PIANO_PARAMETRICO,
        SEED_TALELD_EMISSIONE_GENERALE,
    )
    prog = si.load_seed(percorsi[0])
    for path in percorsi[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(prog.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate nell'emissione generale: {sorted(duplicati)}")
        prog.routines.update(aggiunta.routines)
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(f"{nome}.seedbc: {len(blob)} byte; procs={len(em.entries)} ingresso={ingresso}")
    if len(blob) > 0x10000:
        raise RuntimeError(f"{nome} oltre FILE_CAP")
    if write:
        out_bin.write_bytes(blob)
        out_hex.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
    return blob


def emit_taleld_emissione_generale_due(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_emissione_generale("TaleldEmissioneGeneraleDueCanone", "taleld-emissione-generale-due", OUT_TALELD_EMISSIONE_GENERALE_DUE_BIN, OUT_TALELD_EMISSIONE_GENERALE_DUE_HEX, write=write, verbose=verbose)


def emit_taleld_emissione_generale_tre(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_emissione_generale("TaleldEmissioneGeneraleTreCanone", "taleld-emissione-generale-tre", OUT_TALELD_EMISSIONE_GENERALE_TRE_BIN, OUT_TALELD_EMISSIONE_GENERALE_TRE_HEX, write=write, verbose=verbose)


def emit_taleld_emissione_generale(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_emissione_generale("TaleldEmissioneGeneraleCanone", "taleld-emissione-generale", OUT_TALELD_EMISSIONE_GENERALE_BIN, OUT_TALELD_EMISSIONE_GENERALE_HEX, write=write, verbose=verbose)


def emit_taleld_emissione_generale_cinque(*, write: bool, verbose: bool) -> bytes:
    return _emit_taleld_emissione_generale("TaleldEmissioneGeneraleCinqueCanone", "taleld-emissione-generale-cinque", OUT_TALELD_EMISSIONE_GENERALE_CINQUE_BIN, OUT_TALELD_EMISSIONE_GENERALE_CINQUE_HEX, write=write, verbose=verbose)


def emit_talec_funzioni(*, write: bool, verbose: bool) -> bytes:
    """PNT-0318 Accettata: backend Seed → TALO con BL/RET e tre simboli."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI)
    ingresso = "TalecFunzioniTaloExit42"
    if ingresso not in prog.routines:
        raise RuntimeError(f"manca {ingresso} in talec-funzioni.seed")
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(
            f"talec-funzioni.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-funzioni oltre FILE_CAP")
    if write:
        OUT_TALEC_FUNZIONI_BIN.write_bytes(blob)
        OUT_TALEC_FUNZIONI_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
        if verbose:
            print(f"scritto {OUT_TALEC_FUNZIONI_BIN}")
            print(f"scritto {OUT_TALEC_FUNZIONI_HEX}")
    return blob


def emit_talec_funzioni_macho(*, write: bool, verbose: bool) -> bytes:
    """PNT-0318 Accettata: compilazione e collegamento Seed → Mach-O."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC_FUNZIONI)
    ingresso = "TalecFunzioniMachOExit42"
    em = StructuredEmitter(si, prog)
    blob = em.build_entry(ingresso)
    if verbose:
        print(
            f"talec-funzioni-macho.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso={ingresso}"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("talec-funzioni-macho oltre FILE_CAP")
    if write:
        OUT_TALEC_FUNZIONI_MACHO_BIN.write_bytes(blob)
        OUT_TALEC_FUNZIONI_MACHO_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
    return blob


def emit_talec(*, write: bool, verbose: bool) -> bytes:
    """F2b-1: seedbc strutturato ingresso TalecExit42 (≠ golden C2 taleas/taleld)."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC)
    if "TalecExit42" not in prog.routines:
        raise RuntimeError("manca TalecExit42 in talec.seed")
    em = StructuredEmitter(si, prog)
    blob = em.build_entry("TalecExit42")
    if verbose:
        print(
            f"talec.seedbc strutturato: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso=TalecExit42"
        )
    over = len(blob) > 0x10000
    if over and verbose:
        print(
            f"NOTA: talec {len(blob)} byte > FILE_CAP 65536 "
            "(host TalecExit42; skip write VM; PNT-0064 §5.8)"
        )
    if over and write:
        if verbose:
            print("skip write talec.seedbc (FILE_CAP)")
        return blob
    if write:
        OUT_TALEC_BIN.write_bytes(blob)
        OUT_TALEC_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
        if verbose:
            print(f"scritto {OUT_TALEC_BIN}")
            print(f"scritto {OUT_TALEC_HEX}")
    return blob


def emit_talec_talo(*, write: bool, verbose: bool) -> bytes:
    """F2b-6: seedbc strutturato ingresso TalecTaloExit42 → TALO canone."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALEC)
    if "TalecTaloExit42" not in prog.routines:
        raise RuntimeError("manca TalecTaloExit42 in talec.seed")
    em = StructuredEmitter(si, prog)
    blob = em.build_entry("TalecTaloExit42")
    if verbose:
        print(
            f"talec-talo.seedbc strutturato: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso=TalecTaloExit42"
        )
    over = len(blob) > 0x10000
    if over and verbose:
        print(
            f"NOTA: talec-talo {len(blob)} byte > FILE_CAP 65536 "
            "(host TalecTaloExit42; skip write VM; PNT-0063 §5.8)"
        )
    if over and write:
        if verbose:
            print("skip write talec-talo.seedbc (FILE_CAP)")
        return blob
    if write:
        OUT_TALEC_TALO_BIN.write_bytes(blob)
        OUT_TALEC_TALO_HEX.write_text(bytes_to_hex_tipografico(blob), encoding="utf-8")
        if verbose:
            print(f"scritto {OUT_TALEC_TALO_BIN}")
            print(f"scritto {OUT_TALEC_TALO_HEX}")
    return blob


def emit_abbassa_talec(*, write: bool, verbose: bool) -> bytes:
    """F2b-8: seedbc da abbassa.seed ingresso AbbassaFixtureTalec → ≡ talec.seedbc."""
    si = _load_interprete()
    prog = si.load_seed(SEED_ABBASSA_TALEC)
    if "AbbassaFixtureTalec" not in prog.routines:
        raise RuntimeError("manca AbbassaFixtureTalec in abbassa.seed")
    em = StructuredEmitter(si, prog)
    blob = em.build_entry("AbbassaFixtureTalec")
    if verbose:
        print(
            f"abbassa-talec.seedbc strutturato: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso=AbbassaFixtureTalec"
        )
    over = len(blob) > 0x10000
    if over and verbose:
        print(
            f"NOTA: abbassa-talec {len(blob)} byte > FILE_CAP 65536 "
            "(host AbbassaFixtureTalec; skip write VM)"
        )
    if over and write:
        if verbose:
            print("skip write abbassa-talec.seedbc (FILE_CAP)")
        return blob
    if write:
        OUT_ABBASSA_TALEC_BIN.write_bytes(blob)
        OUT_ABBASSA_TALEC_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
        if verbose:
            print(f"scritto {OUT_ABBASSA_TALEC_BIN}")
            print(f"scritto {OUT_ABBASSA_TALEC_HEX}")
    return blob


def emit_taleld_strutturato(*, write: bool, verbose: bool) -> bytes:
    """F2b-9: seedbc strutturato TaleldExit42 → Mach-O canone (≠ C2 flattened)."""
    si = _load_interprete()
    prog = si.load_seed(SEED_TALELD)
    if "TaleldExit42" not in prog.routines:
        raise RuntimeError("manca TaleldExit42 in taleld.seed")
    em = StructuredEmitter(si, prog)
    blob = em.build_entry("TaleldExit42")
    if verbose:
        print(
            f"taleld-strutturato.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso=TaleldExit42"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("oltre FILE_CAP")
    if write:
        OUT_TALELD_STRUTT_BIN.write_bytes(blob)
        OUT_TALELD_STRUTT_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
        if verbose:
            print(f"scritto {OUT_TALELD_STRUTT_BIN}")
            print(f"scritto {OUT_TALELD_STRUTT_HEX}")
    return blob


def emit_abbassa_taleld_strutturato(*, write: bool, verbose: bool) -> bytes:
    """F2b-11: AbbassaFixtureTaleldStrutturato → ≡ taleld-strutturato.seedbc."""
    si = _load_interprete()
    prog = si.load_seed(SEED_ABBASSA)
    if "AbbassaFixtureTaleldStrutturato" not in prog.routines:
        raise RuntimeError("manca AbbassaFixtureTaleldStrutturato in abbassa.seed")
    em = StructuredEmitter(si, prog)
    blob = em.build_entry("AbbassaFixtureTaleldStrutturato")
    if verbose:
        print(
            f"abbassa-taleld-strutturato.seedbc: {len(blob)} byte; "
            f"procs={len(em.entries)} ingresso=AbbassaFixtureTaleldStrutturato"
        )
    if len(blob) > 0x10000:
        raise RuntimeError("oltre FILE_CAP")
    if write:
        OUT_ABBASSA_TALELD_STRUTT_BIN.write_bytes(blob)
        OUT_ABBASSA_TALELD_STRUTT_HEX.write_text(
            bytes_to_hex_tipografico(blob), encoding="utf-8"
        )
        if verbose:
            print(f"scritto {OUT_ABBASSA_TALELD_STRUTT_BIN}")
            print(f"scritto {OUT_ABBASSA_TALELD_STRUTT_HEX}")
    return blob


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("-v", "--verbose", action="store_true")
    ap.add_argument(
        "--talec-funzioni-e2e",
        action="store_true",
        help="emetti catena funzioni completa da sorgente a Mach-O",
    )
    ap.add_argument(
        "--talec-variabili-e2e",
        action="store_true",
        help="emetti catena variabili completa da sorgente a Mach-O",
    )
    ap.add_argument(
        "--talec-variabili-frontend",
        action="store_true",
        help="emetti frontend variabili Seed fino a TALE-0 T0V1",
    )
    ap.add_argument("--talec-selezione-e2e", action="store_true", help="emetti catena selezione completa")
    ap.add_argument("--talec-selezione-frontend", action="store_true", help="emetti frontend selezione T0S1")
    ap.add_argument("--talec-controllo-e2e", action="store_true", help="emetti catena controllo completa")
    ap.add_argument("--talec-controllo-frontend", action="store_true", help="emetti frontend controllo T0C1")
    ap.add_argument("--talec-ri-minima", action="store_true", help="emetti traduttore TALE-0 → RIM1 PNT-0350")
    ap.add_argument("--talec-ri-minima-frontend", action="store_true", help="emetti lo stadio sorgente esterno → RIM1 PNT-0412")
    ap.add_argument("--talec-ri-minima-e2e", action="store_true", help="emetti catena sorgente → RIM1 → Mach-O PNT-0350")
    ap.add_argument("--talec-ri-minima-backend-e2e", action="store_true", help="emetti lo stadio separato RIM1 → Mach-O")
    ap.add_argument("--talec-ri-estesa-frontend", action="store_true", help="emetti lo stadio sorgente → RIM1 profili 0…14 PNT-0413")
    ap.add_argument("--talec-ri-estesa-backend-e2e", action="store_true", help="emetti lo stadio RIM1 profili 0…14 → Mach-O PNT-0413")
    ap.add_argument("--talec-parte-anteriore", action="store_true", help="emetti la parte anteriore unificata sorgente → RIM1 PNT-0414")
    ap.add_argument("--talec-parte-anteriore-componibile", action="store_true", help="emetti la parte anteriore componibile sorgente → T0Z1 PNT-0443…0475")
    ap.add_argument("--talec-parte-anteriore-scalare", action="store_true", help="emetti la parte anteriore scalare sorgente → T0Z1 PNT-0416…0426")
    ap.add_argument("--source-input", type=Path, help="file sorgente esterno per una parte anteriore")
    ap.add_argument("--profilo-rim1", type=int, default=9, help="numero esplicito del profilo RIM1 sorgente (0…14)")
    ap.add_argument("--ri-input", type=Path, help="file RIM1 esterno per la parte posteriore separata")
    ap.add_argument("--talec-iterazione-e2e", action="store_true", help="emetti catena iterazione completa")
    ap.add_argument("--talec-iterazione-frontend", action="store_true", help="emetti frontend iterazione T0I1")
    ap.add_argument("--talec-dati-e2e", action="store_true", help="emetti catena dati completa")
    ap.add_argument("--talec-dati-frontend", action="store_true", help="emetti frontend dati T0D1")
    ap.add_argument("--talec-aggregati-e2e", action="store_true", help="emetti catena aggregati completa")
    ap.add_argument("--talec-aggregati-frontend", action="store_true", help="emetti frontend aggregati T0A1")
    ap.add_argument("--talec-passaggio-aggregati-e2e", action="store_true", help="emetti catena passaggio aggregati completa")
    ap.add_argument("--talec-passaggio-aggregati-frontend", action="store_true", help="emetti frontend passaggio aggregati T0P1")
    ap.add_argument("--talec-memoria-e2e", action="store_true", help="emetti catena memoria posseduta completa")
    ap.add_argument("--talec-memoria-frontend", action="store_true", help="emetti frontend memoria posseduta T0M1")
    ap.add_argument("--talec-prestiti-e2e", action="store_true", help="emetti catena prestito immutabile completa")
    ap.add_argument("--talec-prestiti-frontend", action="store_true", help="emetti frontend prestito immutabile T0R1")
    ap.add_argument("--talec-doppio-prestito-e2e", action="store_true", help="emetti catena con due prestiti immutabili completa")
    ap.add_argument("--talec-doppio-prestito-frontend", action="store_true", help="emetti frontend doppio prestito T0B1")
    ap.add_argument("--talec-modulo-libreria", action="store_true", help="emetti l'oggetto libreria TALO PNT-0329")
    ap.add_argument("--talec-modulo-principale", action="store_true", help="emetti l'oggetto principale TALO PNT-0329")
    ap.add_argument("--taleld-moduli", action="store_true", help="emetti il collegatore Seed dei due oggetti PNT-0329")
    ap.add_argument("--talec-modulo-libreria-sorgente", action="store_true", help="compila il sorgente libreria PNT-0330")
    ap.add_argument("--talec-modulo-principale-sorgente", action="store_true", help="compila il sorgente principale PNT-0330")
    ap.add_argument("--talec-moduli-sorgente-e2e", action="store_true", help="compila e collega i due sorgenti PNT-0330")
    ap.add_argument("--talec-moduli-rig1", action="store_true", help="fonde due unità modulo nella RIG1 comune PNT-0427")
    ap.add_argument("--talec-modulo-libreria-multipla", action="store_true", help="compila la libreria a due simboli PNT-0331")
    ap.add_argument("--talec-modulo-principale-multiplo", action="store_true", help="compila il principale a due usi PNT-0331")
    ap.add_argument("--talec-moduli-multipli-e2e", action="store_true", help="compila e collega il profilo PNT-0331")
    ap.add_argument("--talec-interfaccia-matematica", action="store_true", help="emetti l'interfaccia TALI PNT-0332")
    ap.add_argument("--talec-principale-da-interfaccia", action="store_true", help="compila il principale consumando TALI PNT-0332")
    ap.add_argument("--talec-moduli-interfaccia-e2e", action="store_true", help="compila e collega passando per TALI PNT-0332")
    ap.add_argument("--talec-catena-interfaccia-pubblica", action="store_true", help="emetti gli stadi separati dell'invocazione pubblica PNT-0428…0442")
    ap.add_argument("--talec-principale-importi-invertiti", action="store_true", help="emetti il TALO con ordine importi PNT-0333")
    ap.add_argument("--talec-moduli-codegen-interfaccia", action="store_true", help="emetti la catena name-driven PNT-0333")
    ap.add_argument("--talec-principale-un-importo", action="store_true", help="emetti il TALO parametrico a un importo PNT-0334")
    ap.add_argument("--talec-moduli-importi-parametrici", action="store_true", help="emetti la catena parametrica PNT-0334")
    ap.add_argument("--talec-interfaccia-firme", action="store_true", help="emetti TALI a firme miste PNT-0335")
    ap.add_argument("--talec-principale-firma-nullaria", action="store_true", help="emetti TALO con chiamata nullaria PNT-0335")
    ap.add_argument("--talec-moduli-firma-nullaria", action="store_true", help="emetti catena a firma nullaria PNT-0335")
    ap.add_argument("--talec-interfaccia-firme-binarie", action="store_true", help="emetti TALI con firma binaria PNT-0336")
    ap.add_argument("--talec-principale-firma-binaria", action="store_true", help="emetti TALO con chiamata binaria PNT-0336")
    ap.add_argument("--talec-moduli-firma-binaria", action="store_true", help="emetti catena a firma binaria PNT-0336")
    ap.add_argument("--talec-interfaccia-algebra-tre", action="store_true", help="emetti TALI algebra PNT-0337")
    ap.add_argument("--talec-interfaccia-matematica-tre", action="store_true", help="emetti TALI matematica PNT-0337")
    ap.add_argument("--talec-principale-tre", action="store_true", help="emetti principale a due interfacce PNT-0337")
    ap.add_argument("--talec-tre-moduli", action="store_true", help="emetti catena a tre moduli PNT-0337")
    ap.add_argument("--talec-interfaccia-matematica-transitiva", action="store_true", help="emetti TALI matematica PNT-0338")
    ap.add_argument("--talec-matematica-transitiva", action="store_true", help="emetti libreria con importo PNT-0338")
    ap.add_argument("--talec-principale-transitivo", action="store_true", help="emetti principale transitivo PNT-0338")
    ap.add_argument("--talec-dipendenza-transitiva", action="store_true", help="emetti catena transitiva PNT-0338")
    ap.add_argument("--talec-interfaccia-calcolo-diamante", action="store_true", help="emetti TALI calcolo PNT-0339")
    ap.add_argument("--talec-calcolo-diamante", action="store_true", help="emetti ramo calcolo PNT-0339")
    ap.add_argument("--talec-principale-diamante", action="store_true", help="emetti principale del diamante PNT-0339")
    ap.add_argument("--talec-grafo-diamante", action="store_true", help="emetti catena a diamante PNT-0339")
    ap.add_argument("--taleld-ordine-oggetti", action="store_true", help="emetti linker indipendente dall'ordine PNT-0340")
    ap.add_argument("--taleld-pacchetto-oggetti", action="store_true", help="emetti linker da pacchetto TALP PNT-0341")
    ap.add_argument("--taleld-pacchetto-parametrico", action="store_true", help="emetti linker TALP parametrico PNT-0342")
    ap.add_argument("--taleld-pacchetto-parametrico-due", action="store_true", help="emetti profilo TALP v2 a due TALO")
    ap.add_argument("--taleld-pacchetto-parametrico-tre", action="store_true", help="emetti profilo TALP v2 a tre TALO")
    ap.add_argument("--taleld-grafo-metadati", action="store_true", help="emetti linker guidato dai metadati PNT-0343")
    ap.add_argument("--taleld-ordinamento-topologico", action="store_true", help="emetti linker con piano topologico PNT-0344")
    ap.add_argument("--taleld-piano-parametrico", action="store_true", help="emetti piano topologico N=4 PNT-0345")
    ap.add_argument("--taleld-piano-parametrico-due", action="store_true", help="emetti piano topologico N=2 PNT-0345")
    ap.add_argument("--taleld-piano-parametrico-tre", action="store_true", help="emetti piano topologico N=3 PNT-0345")
    ap.add_argument("--taleld-pacchetto-topologico", action="store_true", help="emetti TALP topologico N=4 PNT-0346")
    ap.add_argument("--taleld-pacchetto-topologico-due", action="store_true", help="emetti TALP topologico N=2 PNT-0346")
    ap.add_argument("--taleld-pacchetto-topologico-tre", action="store_true", help="emetti TALP topologico N=3 PNT-0346")
    ap.add_argument("--taleld-pacchetto-topologico-cinque", action="store_true", help="emetti TALP topologico N=5 PNT-0349")
    ap.add_argument("--taleld-emissione-generale", action="store_true", help="emetti linker generale N=4 PNT-0347")
    ap.add_argument("--taleld-emissione-generale-due", action="store_true", help="emetti linker generale N=2 PNT-0347")
    ap.add_argument("--taleld-emissione-generale-tre", action="store_true", help="emetti linker generale N=3 PNT-0347")
    ap.add_argument("--taleld-emissione-generale-cinque", action="store_true", help="emetti linker generale N=5 PNT-0348")
    ap.add_argument(
        "--talec-funzioni-frontend",
        action="store_true",
        help="emetti frontend funzioni Seed fino a TALE-0",
    )
    ap.add_argument(
        "--talec-tale0-semantica",
        action="store_true",
        help="emetti trasformatore Seed da forme storiche o sorgente diretto → T0Z1 PNT-0365/0367/0372…0411",
    )
    ap.add_argument(
        "--talec-rig1",
        action="store_true",
        help="emetti abbassatore Seed T0Z1 → RIG1 PNT-0366",
    )
    ap.add_argument(
        "--talec-rig1-validatore",
        action="store_true",
        help="emetti validatore strutturale e semantico Seed RIG1 PNT-0366",
    )
    ap.add_argument(
        "--talec-rig1-backend",
        action="store_true",
        help="emetti parte posteriore Seed RIG1 → AArch64/TALO PNT-0364/0366",
    )
    ap.add_argument(
        "--rig1-input",
        type=Path,
        help="file RIG1 esterno per la parte posteriore RIG1",
    )
    ap.add_argument(
        "--taleld-rig1",
        action="store_true",
        help="emetti collegatore Seed separato TALO RIG1 → Mach-O",
    )
    ap.add_argument(
        "--talo-input",
        type=Path,
        help="file TALO esterno per il collegatore RIG1",
    )
    ap.add_argument(
        "--talec-funzioni",
        action="store_true",
        help="emetti backend funzioni PNT-0318 (TalecFunzioniTaloExit42)",
    )
    ap.add_argument(
        "--talec-funzioni-macho",
        action="store_true",
        help="emetti catena funzioni Seed fino a Mach-O",
    )
    ap.add_argument(
        "--talec",
        action="store_true",
        help="emetti talec.seedbc (TalecExit42); default = abbassa*",
    )
    ap.add_argument(
        "--talec-talo",
        action="store_true",
        help="emetti talec-talo.seedbc (TalecTaloExit42)",
    )
    ap.add_argument(
        "--abbassa-talec",
        action="store_true",
        help="emetti abbassa-talec.seedbc (AbbassaFixtureTalec)",
    )
    ap.add_argument(
        "--taleld-strutturato",
        action="store_true",
        help="emetti taleld-strutturato.seedbc (TaleldExit42; ≠ C2 flattened)",
    )
    ap.add_argument(
        "--abbassa-taleld-strutturato",
        action="store_true",
        help="emetti abbassa-taleld-strutturato.seedbc (fixture → ≡ taleld-strutturato)",
    )
    args = ap.parse_args()
    try:
        flags = sum(
            bool(x)
            for x in (
                args.talec,
                args.talec_talo,
                args.abbassa_talec,
                args.taleld_strutturato,
                args.abbassa_taleld_strutturato,
                args.talec_funzioni_e2e,
                args.talec_funzioni_frontend,
                args.talec_tale0_semantica,
                args.talec_rig1,
                args.talec_rig1_validatore,
                args.talec_rig1_backend,
                args.taleld_rig1,
                args.talec_funzioni,
                args.talec_funzioni_macho,
                args.talec_variabili_e2e,
                args.talec_variabili_frontend,
                args.talec_selezione_e2e,
                args.talec_selezione_frontend,
                args.talec_controllo_e2e,
                args.talec_controllo_frontend,
                args.talec_ri_minima,
                args.talec_ri_minima_frontend,
                args.talec_ri_minima_e2e,
                args.talec_ri_minima_backend_e2e,
                args.talec_parte_anteriore,
                args.talec_parte_anteriore_componibile,
                args.talec_parte_anteriore_scalare,
                args.talec_ri_estesa_frontend,
                args.talec_ri_estesa_backend_e2e,
                args.talec_iterazione_e2e,
                args.talec_iterazione_frontend,
                args.talec_dati_e2e,
                args.talec_dati_frontend,
                args.talec_aggregati_e2e,
                args.talec_aggregati_frontend,
                args.talec_passaggio_aggregati_e2e,
                args.talec_passaggio_aggregati_frontend,
                args.talec_memoria_e2e,
                args.talec_memoria_frontend,
                args.talec_prestiti_e2e,
                args.talec_prestiti_frontend,
                args.talec_doppio_prestito_e2e,
                args.talec_doppio_prestito_frontend,
                args.talec_modulo_libreria,
                args.talec_modulo_principale,
                args.taleld_moduli,
                args.talec_modulo_libreria_sorgente,
                args.talec_modulo_principale_sorgente,
                args.talec_moduli_sorgente_e2e,
                args.talec_moduli_rig1,
                args.talec_modulo_libreria_multipla,
                args.talec_modulo_principale_multiplo,
                args.talec_moduli_multipli_e2e,
                args.talec_interfaccia_matematica,
                args.talec_principale_da_interfaccia,
                args.talec_moduli_interfaccia_e2e,
                args.talec_catena_interfaccia_pubblica,
                args.talec_principale_importi_invertiti,
                args.talec_moduli_codegen_interfaccia,
                args.talec_principale_un_importo,
                args.talec_moduli_importi_parametrici,
                args.talec_interfaccia_firme,
                args.talec_principale_firma_nullaria,
                args.talec_moduli_firma_nullaria,
                args.talec_interfaccia_firme_binarie,
                args.talec_principale_firma_binaria,
                args.talec_moduli_firma_binaria,
                args.talec_interfaccia_algebra_tre,
                args.talec_interfaccia_matematica_tre,
                args.talec_principale_tre,
                args.talec_tre_moduli,
                args.talec_interfaccia_matematica_transitiva,
                args.talec_matematica_transitiva,
                args.talec_principale_transitivo,
                args.talec_dipendenza_transitiva,
                args.talec_interfaccia_calcolo_diamante,
                args.talec_calcolo_diamante,
                args.talec_principale_diamante,
                args.talec_grafo_diamante,
                args.taleld_ordine_oggetti,
                args.taleld_pacchetto_oggetti,
                args.taleld_pacchetto_parametrico,
                args.taleld_pacchetto_parametrico_due,
                args.taleld_pacchetto_parametrico_tre,
                args.taleld_grafo_metadati,
                args.taleld_ordinamento_topologico,
                args.taleld_piano_parametrico,
                args.taleld_piano_parametrico_due,
                args.taleld_piano_parametrico_tre,
                args.taleld_pacchetto_topologico,
                args.taleld_pacchetto_topologico_due,
                args.taleld_pacchetto_topologico_tre,
                args.taleld_pacchetto_topologico_cinque,
                args.taleld_emissione_generale,
                args.taleld_emissione_generale_due,
                args.taleld_emissione_generale_tre,
                args.taleld_emissione_generale_cinque,
            )
        )
        if flags > 1:
            print(
                "FAIL: un solo flag tra --talec / --talec-talo / "
                "--abbassa-talec / --taleld-strutturato / "
                "--abbassa-taleld-strutturato / --talec-funzioni-frontend / "
                "--talec-funzioni / --talec-funzioni-macho / --talec-funzioni-e2e / "
                "--talec-variabili-frontend / --talec-variabili-e2e / "
                "--talec-selezione-frontend / --talec-selezione-e2e / "
                "--talec-controllo-frontend / --talec-controllo-e2e / "
                "--talec-ri-minima-frontend / --talec-ri-minima / "
                "--talec-ri-minima-backend-e2e / --talec-ri-minima-e2e / "
                "--talec-parte-anteriore / --talec-parte-anteriore-componibile / "
                "--talec-parte-anteriore-scalare / "
                "--talec-ri-estesa-frontend / --talec-ri-estesa-backend-e2e / "
                "--talec-iterazione-frontend / --talec-iterazione-e2e / "
                "--talec-dati-frontend / --talec-dati-e2e / "
                "--talec-aggregati-frontend / --talec-aggregati-e2e / "
                "--talec-passaggio-aggregati-frontend / --talec-passaggio-aggregati-e2e / "
                "--talec-memoria-frontend / --talec-memoria-e2e / "
                "--talec-prestiti-frontend / --talec-prestiti-e2e / "
                "--talec-doppio-prestito-frontend / --talec-doppio-prestito-e2e / "
                "--talec-modulo-libreria / --talec-modulo-principale / --taleld-moduli / "
                "--talec-modulo-libreria-sorgente / --talec-modulo-principale-sorgente / "
                "--talec-moduli-sorgente-e2e / --talec-moduli-rig1 / --talec-modulo-libreria-multipla / "
                "--talec-modulo-principale-multiplo / --talec-moduli-multipli-e2e"
                " / --talec-interfaccia-matematica / --talec-principale-da-interfaccia / "
                "--talec-moduli-interfaccia-e2e / --talec-principale-importi-invertiti / "
                "--talec-moduli-codegen-interfaccia / --talec-principale-un-importo / "
                "--talec-moduli-importi-parametrici / --talec-interfaccia-firme / "
                "--talec-principale-firma-nullaria / --talec-moduli-firma-nullaria / "
                "--talec-interfaccia-firme-binarie / --talec-principale-firma-binaria / "
                "--talec-moduli-firma-binaria / --talec-interfaccia-algebra-tre / "
                "--talec-interfaccia-matematica-tre / --talec-principale-tre / --talec-tre-moduli / "
                "--talec-interfaccia-matematica-transitiva / --talec-matematica-transitiva / "
                "--talec-principale-transitivo / --talec-dipendenza-transitiva",
                "--talec-interfaccia-calcolo-diamante / --talec-calcolo-diamante / "
                "--talec-principale-diamante / --talec-grafo-diamante",
                "--taleld-ordine-oggetti",
                "--taleld-pacchetto-oggetti",
                "--taleld-pacchetto-parametrico",
                "--taleld-pacchetto-parametrico-due / --taleld-pacchetto-parametrico-tre",
                "--taleld-grafo-metadati",
                "--taleld-ordinamento-topologico",
                "--taleld-piano-parametrico",
                "--taleld-piano-parametrico-due / --taleld-piano-parametrico-tre",
                "--taleld-pacchetto-topologico",
                "--taleld-pacchetto-topologico-due / --taleld-pacchetto-topologico-tre",
                "--taleld-emissione-generale",
                "--taleld-emissione-generale-due / --taleld-emissione-generale-tre",
                "--taleld-emissione-generale-cinque",
                file=sys.stderr,
            )
            return 2
        if args.ri_input is not None and not (
            args.talec_ri_minima_backend_e2e or args.talec_ri_estesa_backend_e2e
        ):
            print("FAIL: --ri-input richiede una parte posteriore RIM1", file=sys.stderr)
            return 2
        if args.source_input is not None and not (
            args.talec_parte_anteriore
            or args.talec_parte_anteriore_componibile
            or args.talec_parte_anteriore_scalare
            or args.talec_ri_minima_frontend
            or args.talec_ri_estesa_frontend
        ):
            print("FAIL: --source-input richiede una parte anteriore", file=sys.stderr)
            return 2
        if args.rig1_input is not None and not args.talec_rig1_backend:
            print("FAIL: --rig1-input richiede --talec-rig1-backend", file=sys.stderr)
            return 2
        if args.talo_input is not None and not args.taleld_rig1:
            print("FAIL: --talo-input richiede --taleld-rig1", file=sys.stderr)
            return 2
        if args.talec_parte_anteriore_scalare:
            input_source = args.source_input.read_bytes() if args.source_input is not None else None
            emit_talec_parte_anteriore_scalare(
                write=args.write,
                verbose=args.verbose or args.write,
                input_source=input_source,
            )
        elif args.talec_parte_anteriore_componibile:
            input_source = args.source_input.read_bytes() if args.source_input is not None else None
            emit_talec_parte_anteriore_componibile(
                write=args.write,
                verbose=args.verbose or args.write,
                input_source=input_source,
            )
        elif args.talec_parte_anteriore:
            input_source = args.source_input.read_bytes() if args.source_input is not None else None
            emit_talec_parte_anteriore(
                write=args.write,
                verbose=args.verbose or args.write,
                input_source=input_source,
            )
        elif args.talec_ri_estesa_frontend:
            input_source = args.source_input.read_bytes() if args.source_input is not None else None
            emit_talec_ri_estesa_frontend(
                write=args.write,
                verbose=args.verbose or args.write,
                input_source=input_source,
                input_profile=args.profilo_rim1,
            )
        elif args.talec_ri_estesa_backend_e2e:
            input_ri = args.ri_input.read_bytes() if args.ri_input is not None else None
            emit_talec_ri_estesa_backend_e2e(
                write=args.write,
                verbose=args.verbose or args.write,
                input_ri=input_ri,
            )
        elif args.talec_ri_minima_frontend:
            input_source = args.source_input.read_bytes() if args.source_input is not None else None
            emit_talec_ri_minima_frontend(
                write=args.write,
                verbose=args.verbose or args.write,
                input_source=input_source,
                input_profile=args.profilo_rim1,
            )
        elif args.talec_ri_minima_backend_e2e:
            input_ri = args.ri_input.read_bytes() if args.ri_input is not None else None
            emit_talec_ri_minima_backend_e2e(
                write=args.write,
                verbose=args.verbose or args.write,
                input_ri=input_ri,
            )
        elif args.talec_ri_minima_e2e:
            emit_talec_ri_minima_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_ri_minima:
            emit_talec_ri_minima(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_pacchetto_topologico_cinque:
            emit_taleld_pacchetto_topologico_cinque(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_emissione_generale_cinque:
            emit_taleld_emissione_generale_cinque(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_emissione_generale_due:
            emit_taleld_emissione_generale_due(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_emissione_generale_tre:
            emit_taleld_emissione_generale_tre(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_emissione_generale:
            emit_taleld_emissione_generale(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_pacchetto_topologico_due:
            emit_taleld_pacchetto_topologico_due(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_pacchetto_topologico_tre:
            emit_taleld_pacchetto_topologico_tre(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_pacchetto_topologico:
            emit_taleld_pacchetto_topologico(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_piano_parametrico_due:
            emit_taleld_piano_parametrico_due(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_piano_parametrico_tre:
            emit_taleld_piano_parametrico_tre(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_piano_parametrico:
            emit_taleld_piano_parametrico(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_ordinamento_topologico:
            emit_taleld_ordinamento_topologico(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_grafo_metadati:
            emit_taleld_grafo_metadati(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_pacchetto_parametrico_due:
            emit_taleld_pacchetto_parametrico_due(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_pacchetto_parametrico_tre:
            emit_taleld_pacchetto_parametrico_tre(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_pacchetto_parametrico:
            emit_taleld_pacchetto_parametrico(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_pacchetto_oggetti:
            emit_taleld_pacchetto_oggetti(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_ordine_oggetti:
            emit_taleld_ordine_oggetti(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_grafo_diamante:
            emit_talec_grafo_diamante(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_principale_diamante:
            emit_talec_principale_diamante(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_calcolo_diamante:
            emit_talec_calcolo_diamante(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_interfaccia_calcolo_diamante:
            emit_talec_interfaccia_calcolo_diamante(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_dipendenza_transitiva:
            emit_talec_dipendenza_transitiva(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_principale_transitivo:
            emit_talec_principale_transitivo(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_matematica_transitiva:
            emit_talec_matematica_transitiva(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_interfaccia_matematica_transitiva:
            emit_talec_interfaccia_matematica_transitiva(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_tre_moduli:
            emit_talec_tre_moduli(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_principale_tre:
            emit_talec_principale_tre(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_interfaccia_matematica_tre:
            emit_talec_interfaccia_matematica_tre(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_interfaccia_algebra_tre:
            emit_talec_interfaccia_algebra_tre(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_moduli_firma_binaria:
            emit_talec_moduli_firma_binaria(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_principale_firma_binaria:
            emit_talec_principale_firma_binaria(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_interfaccia_firme_binarie:
            emit_talec_interfaccia_firme_binarie(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_moduli_firma_nullaria:
            emit_talec_moduli_firma_nullaria(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_principale_firma_nullaria:
            emit_talec_principale_firma_nullaria(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_interfaccia_firme:
            emit_talec_interfaccia_firme(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_moduli_importi_parametrici:
            emit_talec_moduli_importi_parametrici(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_principale_un_importo:
            emit_talec_principale_un_importo(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_moduli_codegen_interfaccia:
            emit_talec_moduli_codegen_interfaccia(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_principale_importi_invertiti:
            emit_talec_principale_importi_invertiti(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_catena_interfaccia_pubblica:
            emit_talec_catena_interfaccia_pubblica(
                write=args.write, verbose=args.verbose or args.write
            )
        elif args.talec_moduli_interfaccia_e2e:
            emit_talec_moduli_interfaccia_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_principale_da_interfaccia:
            emit_talec_principale_da_interfaccia(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_interfaccia_matematica:
            emit_talec_interfaccia_matematica(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_moduli_multipli_e2e:
            emit_talec_moduli_multipli_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_modulo_principale_multiplo:
            emit_talec_modulo_principale_multiplo(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_modulo_libreria_multipla:
            emit_talec_modulo_libreria_multipla(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_moduli_rig1:
            emit_talec_moduli_rig1(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_moduli_sorgente_e2e:
            emit_talec_moduli_sorgente_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_modulo_principale_sorgente:
            emit_talec_modulo_principale_sorgente(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_modulo_libreria_sorgente:
            emit_talec_modulo_libreria_sorgente(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_moduli:
            emit_taleld_moduli(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_modulo_principale:
            emit_talec_modulo_principale(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_modulo_libreria:
            emit_talec_modulo_libreria(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_doppio_prestito_e2e:
            emit_talec_doppio_prestito_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_doppio_prestito_frontend:
            emit_talec_doppio_prestito_frontend(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_prestiti_e2e:
            emit_talec_prestiti_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_prestiti_frontend:
            emit_talec_prestiti_frontend(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_memoria_e2e:
            emit_talec_memoria_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_memoria_frontend:
            emit_talec_memoria_frontend(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_passaggio_aggregati_e2e:
            emit_talec_passaggio_aggregati_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_passaggio_aggregati_frontend:
            emit_talec_passaggio_aggregati_frontend(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_aggregati_e2e:
            emit_talec_aggregati_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_aggregati_frontend:
            emit_talec_aggregati_frontend(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_dati_e2e:
            emit_talec_dati_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_dati_frontend:
            emit_talec_dati_frontend(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_iterazione_e2e:
            emit_talec_iterazione_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_iterazione_frontend:
            emit_talec_iterazione_frontend(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_controllo_e2e:
            emit_talec_controllo_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_controllo_frontend:
            emit_talec_controllo_frontend(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_selezione_e2e:
            emit_talec_selezione_e2e(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_selezione_frontend:
            emit_talec_selezione_frontend(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_variabili_e2e:
            emit_talec_variabili_e2e(
                write=args.write, verbose=args.verbose or args.write
            )
        elif args.talec_variabili_frontend:
            emit_talec_variabili_frontend(
                write=args.write, verbose=args.verbose or args.write
            )
        elif args.talec_funzioni_e2e:
            emit_talec_funzioni_e2e(
                write=args.write, verbose=args.verbose or args.write
            )
        elif args.talec_funzioni_frontend:
            emit_talec_funzioni_frontend(
                write=args.write, verbose=args.verbose or args.write
            )
        elif args.talec_tale0_semantica:
            emit_talec_tale0_semantica(
                write=args.write, verbose=args.verbose or args.write
            )
        elif args.talec_rig1:
            emit_talec_rig1(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_rig1_validatore:
            emit_talec_rig1_validatore(
                write=args.write, verbose=args.verbose or args.write
            )
        elif args.talec_rig1_backend:
            payload = args.rig1_input.read_bytes() if args.rig1_input else None
            emit_talec_rig1_backend(
                write=args.write,
                verbose=args.verbose or args.write,
                input_rig1=payload,
            )
        elif args.taleld_rig1:
            payload = args.talo_input.read_bytes() if args.talo_input else None
            emit_taleld_rig1(
                write=args.write,
                verbose=args.verbose or args.write,
                input_talo=payload,
            )
        elif args.talec_funzioni_macho:
            emit_talec_funzioni_macho(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_funzioni:
            emit_talec_funzioni(write=args.write, verbose=args.verbose or args.write)
        elif args.talec:
            emit_talec(write=args.write, verbose=args.verbose or args.write)
        elif args.talec_talo:
            emit_talec_talo(write=args.write, verbose=args.verbose or args.write)
        elif args.abbassa_talec:
            emit_abbassa_talec(write=args.write, verbose=args.verbose or args.write)
        elif args.taleld_strutturato:
            emit_taleld_strutturato(
                write=args.write, verbose=args.verbose or args.write
            )
        elif args.abbassa_taleld_strutturato:
            emit_abbassa_taleld_strutturato(
                write=args.write, verbose=args.verbose or args.write
            )
        else:
            emit_abbassa(write=args.write, verbose=args.verbose or args.write)
    except Exception as exc:
        print(f"FAIL seed-emit-strutturato: {exc}", file=sys.stderr); return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())

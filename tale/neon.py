# SPDX-License-Identifier: Apache-2.0
"""Calcolo ARM64 a due corsie per lotti già ammessi dalla CPU scalare."""

from pathlib import Path
import subprocess

from .dimostra import ErroreProva, _risolvi


_BASE = Path(__file__).resolve().parents[1] / "strumenti" / "neon.c"
_BINARIE = {"+": "vaddq_u64", "-": "vsubq_u64", "*": "prodotto",
            "e": "vandq_u64", "o": "vorrq_u64", "=": "vceqq_u64"}
_CONFRONTI = {"<": "vcltq_s64", "<=": "vcleq_s64", ">": "vcgtq_s64", ">=": "vcgeq_s64"}


def _espressione(nodo, nomi, funzioni):
    # Solo nomi interni e costanti numeriche possono entrare nel sorgente C.
    op = nodo.op
    if op == "numero":
        return f"vdupq_n_u64(UINT64_C({nodo.valore % (1 << 64)}))"
    if op == "nome":
        return nomi[nodo.valore]
    figli = [_espressione(f, nomi, funzioni) for f in nodo.argomenti]
    argomenti = ", ".join(figli)
    if op == "chiamata":
        return f"{funzioni[nodo.valore]}({argomenti})"
    if op == "se":
        return f"vbslq_u64({argomenti})"
    if op == "neg":
        return f"vsubq_u64(vdupq_n_u64(0), {argomenti})"
    if op in ("non", "!="):
        valore = figli[0] if op == "non" else f"vceqq_u64({argomenti})"
        return f"veorq_u64({valore}, vdupq_n_u64(UINT64_MAX))"
    if op in _CONFRONTI:
        a, b = figli
        return f"{_CONFRONTI[op]}(vreinterpretq_s64_u64({a}), vreinterpretq_s64_u64({b}))"
    if op not in _BINARIE:
        raise ValueError("Operazione fuori dal profilo NEON.")
    return f"{_BINARIE[op]}({argomenti})"


def sorgente(programma):
    righe = [_BASE.read_text(encoding="utf-8")]
    nomi = {}
    for indice, funzione in enumerate((*programma.funzioni, programma)):
        nome = "calcola" if funzione is programma else f"f{indice}"
        parametri = dict(zip(funzione.parametri, ("x", "y")))
        firma = "V x, V y" if funzione is programma or len(parametri) == 2 else "V x"
        corpo = _espressione(funzione.corpo, parametri, nomi)
        righe.append(f"static V {nome}({firma}) {{ return {corpo}; }}")
        nomi[funzione.nome] = nome
    return "\n".join(righe).encode("utf-8")


# La proprietà è locale a una corsia. Per il prodotto, riporto è il
# quoziente scartato dalla somma a 32 bit dei termini misti.
_PRODOTTO = """; Prodotto in una corsia. Le metà sono cifre in base B.
(set-logic QF_NIA)
(define-fun B () Int 4294967296)
(declare-const a Int)
(declare-const b Int)
(declare-const c Int)
(declare-const d Int)
(declare-const riporto Int)
(define-fun misto () Int (- (+ (* a d) (* b c)) (* riporto B)))
(define-fun pieno () Int (* (+ a (* b B)) (+ c (* d B))))
(assert (distinct pieno (+ (* a c) (* B misto) (* B B (+ (* b d) riporto)))))
(check-sat)
"""
_SCELTA = """(set-logic QF_BV)
(declare-const condizione Bool)
(declare-const a (_ BitVec 64))
(declare-const b (_ BitVec 64))
(define-fun maschera () (_ BitVec 64)
  (ite condizione #xffffffffffffffff #x0000000000000000))
(assert (distinct (ite condizione a b)
                  (bvor (bvand maschera a) (bvand (bvnot maschera) b))))
(check-sat)
"""


def verifica_corsie():
    for formula in (_PRODOTTO, _SCELTA):
        if _risolvi(formula) != "unsat":
            raise ErroreProva("Equivalenza NEON non stabilita.")


def costruisci(programma, cartella):
    """Il compilatore di sistema gestisce registri, firma locale e convenzione C."""
    verifica_corsie()
    binario = cartella / "neon"
    esito = subprocess.run(
        ["/usr/bin/clang", "-arch", "arm64", "-std=c11", "-O3", "-x", "c", "-", "-o", binario],
        input=sorgente(programma), capture_output=True, timeout=30,
    )
    if esito.returncode:
        raise ValueError("Compilazione NEON fallita.")
    subprocess.run(["/usr/bin/codesign", "--verify", "--strict", binario],
                   capture_output=True, timeout=10, check=True)
    return binario

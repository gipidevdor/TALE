# SPDX-License-Identifier: Apache-2.0
"""Equivalenza locale fra confronti TALE e coppie di parole AArch64 riscontrate."""

from .dimostra import ErroreProva, _risolvi


_PREDICATI = {"=": "=", "!=": "distinct", ">": "bvsgt", ">=": "bvsge",
              "<": "bvslt", "<=": "bvsle"}
_ZERO = "(_ bv0 64)"
_UNO = "(_ bv1 64)"


def _differenza(nodo, cmp, scelta, nomi):
    # Il riscontro ha già riconosciuto i codici e le dimensioni delle istruzioni.
    # Qui gli operandi macchina provengono dai byte, quelli attesi dall'albero.
    def registro(parola, posizione):
        numero = (parola >> posizione) & 31
        if f"x{numero}" not in nomi.values():
            raise ValueError(f"Lettura di x{numero} fuori dal piano dei registri.")
        return f"x{numero}"

    if cmp & 31 != 31 or scelta & 31 != 0:
        raise ValueError("Il confronto deve scartare il dato e la scelta deve scrivere x0.")
    a = registro(cmp, 5)
    b = registro(cmp, 16)
    confronto = nodo.argomenti[0] if nodo.op == "se" else nodo
    sinistro, destro = (nomi[n.valore] for n in confronto.argomenti)
    predicato = f"({_PREDICATI[confronto.op]} {sinistro} {destro})"
    codice = (scelta >> 12) & 15
    condizione = {
        0: "Z", 1: "(not Z)", 10: "(= N V)", 11: "(distinct N V)",
        12: "(and (not Z) (= N V))", 13: "(or Z (distinct N V))",
    }[codice]
    if nodo.op == "se":
        vero, falso = (nomi[n.valore] for n in nodo.argomenti[1:])
        atteso = f"(ite {predicato} {vero} {falso})"
        ottenuto = f"(ite {condizione} {registro(scelta, 5)} {registro(scelta, 16)})"
    else:
        # CSINC sceglie zero quando vale la condizione codificata, altrimenti uno.
        atteso = f"(ite {predicato} {_UNO} {_ZERO})"
        ottenuto = f"(ite {condizione} {_ZERO} {_UNO})"
    return f"""(let ((a {a}) (b {b}))
  (let ((d (bvsub a b)))
    (let ((N (segno d)) (Z (= d {_ZERO})) (C (bvuge a b))
          (V (and (distinct (segno a) (segno b)) (distinct (segno d) (segno a)))))
      (distinct {ottenuto} {atteso}))))"""


def verifica(parametri, coppie, istruzioni, *, risolvi=None):
    righe = [f"; CPU arm64 · corpo di {istruzioni} istruzioni · ingressi scalari",
             "; Coppie dirette nel requisito e nel corpo: " + str(len(coppie))]
    if not coppie:
        return "\n".join(righe + ["; Nessuna coppia da dimostrare."]) + "\n"

    registri = parametri if isinstance(parametri, dict) else dict(zip(parametri, (19, 21)))
    nomi = {nome: f"x{numero}" for nome, numero in registri.items()}
    righe.extend([
        "; Per coppia: CMP aggiorna NZCV, CSEL o CSET scrive x0, PC avanza di 8 byte.",
        "; x1…x30, SP, v0…v31, FPCR, FPSR e memoria invariati. x18 riservato.",
        "(set-logic QF_BV)",
        *(f"(declare-const {nome} (_ BitVec 64))" for nome in nomi.values()),
        "(define-fun segno ((x (_ BitVec 64))) Bool (= ((_ extract 63 63) x) #b1))",
        "(assert (or",
    ])
    for indice, nodo, cmp, scelta in coppie:
        istruzione = "CSEL" if nodo.op == "se" else "CSET"
        righe.append(f"; Parola {indice}: {cmp:08x} {scelta:08x} · CMP {istruzione}")
        righe.append(_differenza(nodo, cmp, scelta, nomi))
    testo = "\n".join(righe + ["))", "(check-sat)"]) + "\n"
    # La posizione e i byte restano nel piano esportato. Due confronti
    # uguali dopo la rilettura hanno la stessa tesi sui registri.
    formula = "\n".join(riga for riga in testo.splitlines() if not riga.startswith(";"))
    esito = (risolvi or _risolvi)(formula + "\n")
    if esito == "sat":
        raise ErroreProva("Il codice ARM64 può dare un risultato diverso dal sorgente.")
    if esito != "unsat":
        raise ErroreProva(f"Prova ARM64 inconclusa, risposta di z3: {esito!r}")
    return testo

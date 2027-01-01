# SPDX-License-Identifier: Apache-2.0
"""Origine, permessi e durata delle viste attraverso le firme private."""

from dataclasses import dataclass

from .dimostra import ErroreProva, _intero, _risolvi
from .prestiti import Evento


@dataclass(frozen=True)
class Attestazione:
    """La stessa firma accompagna il parametro in ingresso e la riapertura in uscita."""
    funzione: str
    ingresso: str
    ritorno: str
    reale: str
    formale: str
    prodotta: str
    uscente: str


_VISTE = ("osserva", "modifica")
_APERTURE = ("spazio", "sposta", *_VISTE)


def _ambito(nome):
    """I nomi interni includono l'identità della visita, anche in caso di omonimia."""
    if not nome.startswith("$"):
        return ""
    numero, _, locale = nome[1:].partition("$")
    if not numero.isdecimal() or not locale:
        raise ErroreProva("Identità interna della vista non valida.")
    return numero


def _modello(eventi):
    # Il parametro testimone distingue anche due viste sullo stesso blocco,
    # con gli stessi estremi. Il tempo individua un qualunque uso diretto o
    # transitivo. Nessuna ipotesi limita le due scelte alla traccia corretta.
    righe = [
        "; Durata delle viste fra funzioni: identità, intervalli e ultimo uso.",
        "(set-logic QF_LIA)",
        "(declare-const parametro Int)",
        "(declare-const istante Int)",
    ]
    nascite, termini, usi = {}, {}, {}
    annunci, restituzioni = {}, {}
    chiamate = {}

    def indice(nome):
        if nome not in nascite:
            raise ErroreProva(f"Origine della vista non disponibile: «{nome}».")
        return nascite[nome]

    def definisci(nome, tipo, formula):
        righe.append(f"(define-fun {nome} () {tipo} {formula})")

    obblighi = []

    def esigi(formula):
        if formula is not True:
            obblighi.append("false" if formula is False else formula)

    for i, e in enumerate(eventi, 1):
        nome = e.nome
        if e.op in ("scade", "rilascia"):
            indice(nome)
            esigi(nome not in termini and (e.op == "scade") == (eventi[indice(nome) - 1].op in _VISTE))
            termini[nome] = i
            continue
        if e.op in ("leggi", "scrivi"):
            j = indice(nome)
            usi[nome].append(f"(= istante {i})")
            esigi(f"(and (<= 0 {_intero(e.inizio)}) (= {_intero(e.fine)} (+ 1 {_intero(e.inizio)}))"
                  f" (<= (+ base{j} {_intero(e.fine)}) fine{j}))")
            if e.op == "scrivi":
                esigi(f"modificabile{j}")
            continue
        if e.op not in _APERTURE or not nome or nome in nascite:
            raise ErroreProva("Dichiarazione o identità della vista incoerente.")
        if e.op != "spazio":
            j = indice(e.origine)
        nascite[nome] = i
        usi[nome] = [f"(= istante {i})"]
        if e.op == "spazio":
            definisci(f"blocco{i}", "Int", str(i))
            definisci(f"base{i}", "Int", "0")
            definisci(f"fine{i}", "Int", _intero(e.fine))
            definisci(f"modificabile{i}", "Bool", "true")
            definisci(f"discende{i}", "Bool", f"(= parametro {i})")
            esigi(f"(<= 1 fine{i} 4096)")
            continue
        definisci(f"blocco{i}", "Int", f"blocco{j}")
        if e.op == "sposta":
            esigi(eventi[j - 1].op in ("spazio", "sposta") and e.origine not in termini)
            termini[e.origine] = i
            definisci(f"base{i}", "Int", f"base{j}")
            definisci(f"fine{i}", "Int", f"fine{j}")
            definisci(f"modificabile{i}", "Bool", "true")
            definisci(f"discende{i}", "Bool", f"(= parametro {i})")
            continue
        definisci(f"base{i}", "Int", f"(+ base{j} {_intero(e.inizio)})")
        definisci(f"fine{i}", "Int", f"(+ base{j} {_intero(e.fine)})")
        definisci(f"modificabile{i}", "Bool", "true" if e.op == "modifica" else "false")
        definisci(f"discende{i}", "Bool", f"(or (= parametro {i}) discende{j})")
        esigi(f"(<= base{j} base{i} fine{i} fine{j})")
        esigi(f"(=> modificabile{i} modificabile{j})")
        usi[e.origine].append(f"uso{i}")
        if isinstance(e.dato, Attestazione):
            if nome == e.dato.formale:
                annunci[nome] = e.dato
            elif nome == e.dato.uscente:
                firma = e.dato
                esigi(firma.formale not in restituzioni)
                restituzioni[firma.formale] = firma
            else:
                raise ErroreProva("Attestazione associata alla vista sbagliata.")
        elif e.dato is not None and not isinstance(e.dato, str):
            raise ErroreProva("Firma interna del prestito non valida.")
        if isinstance(e.dato, str) or nome in annunci:
            # La firma concede l'intera vista reale per questa chiamata.
            ambito = _ambito(nome)
            funzione = e.dato if isinstance(e.dato, str) else e.dato.funzione
            esigi(bool(ambito and funzione) and ambito != _ambito(e.origine))
            esigi(chiamate.setdefault(ambito, funzione) == funzione)
            esigi(f"(and (= base{i} base{j}) (= fine{i} fine{j}))")
        else:
            esigi(_ambito(nome) == _ambito(e.origine))

    esigi(annunci == restituzioni)
    # La fine lessicale chiude il nome. L'uso di una figlia conserva il
    # prestito, mentre una chiusura senza accesso non ne prolunga la vita.
    for nome, i in reversed(tuple(nascite.items())):
        termine = termini.get(nome, 0)
        definisci(f"uso{i}", "Bool", f"(or {' '.join(usi[nome])})")
        esigi(f"(=> uso{i} (and (<= {i} istante) (< istante {termine})))")

    for nome, firma in annunci.items():
        reale, formale = indice(firma.reale), indice(nome)
        prodotto, uscita = indice(firma.prodotta), indice(firma.uscente)
        ingresso = eventi[formale - 1]
        ritorno = eventi[uscita - 1]
        esigi(bool(firma.funzione) and ingresso.op == firma.ingresso and ingresso.origine == firma.reale)
        esigi(ritorno.op == firma.ritorno and ritorno.origine == firma.reale)
        esigi(eventi[prodotto - 1].op in _VISTE and _ambito(firma.prodotta) == _ambito(nome))
        righe.append(f"; Riapertura {uscita}: il prestito nel chiamante deriva dal medesimo parametro.")
        esigi(f"(=> (= parametro {formale}) discende{prodotto})")
        esigi(f"(= blocco{reale} blocco{formale} blocco{prodotto} blocco{uscita})")
        esigi(f"(= base{uscita} base{prodotto})")
        esigi(f"(= fine{uscita} fine{prodotto})")
        esigi(f"(=> modificabile{uscita} (and modificabile{formale} modificabile{prodotto}))")
        esigi(f"(< {reale} {formale})")
        esigi(f"(<= {formale} {prodotto} {termini.get(firma.prodotta, 0)} {termini.get(nome, 0)})")
        esigi(f"(< {termini.get(nome, 0)} {uscita} {termini.get(firma.reale, 0)})")
        esigi(f"(=> uso{uscita} (and (<= {reale} istante) (< istante {termini.get(firma.reale, 0)})))")

    righe.extend(("(assert (not (and", *(f"  {v}" for v in obblighi or ("true",)), ")))", "(check-sat)"))
    return "\n".join(righe) + "\n"


def piano_durate(eventi: tuple[Evento, ...]) -> str:
    """Controlla un solo percorso prima di ridurre il prestito ai byte del chiamante."""
    testo = _modello(eventi)
    risposta = _risolvi(testo)
    if risposta == "sat":
        raise ErroreProva("Origine, permesso o durata di una vista fra funzioni non dimostrati.")
    if risposta != "unsat":
        raise ErroreProva(f"Prova di durata inconclusa, risposta di Z3: {risposta!r}.")
    return testo

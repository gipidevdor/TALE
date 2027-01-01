# SPDX-License-Identifier: Apache-2.0
"""Prova indipendente dei permessi sul byte arbitrario di un blocco locale."""

from dataclasses import dataclass

from .dimostra import ErroreProva, _intero, _risolvi
from .prestiti import Evento


_VISTE = ("osserva", "modifica")
_LETTURE = ("leggi", "scrivi")


@dataclass(frozen=True)
class _Risorsa:
    identita: int
    titolo: int
    inizio: str
    lunghezza: str
    esclusivi: int
    modificabile: bool
    proprietario: bool


def _durate(eventi):
    """Propaga all'origine la data dell'uso finale, non quella di scadenza."""
    ultimo = {}
    for i in reversed(range(len(eventi))):
        e = eventi[i]
        if e.op in _LETTURE:
            ultimo.setdefault(e.nome, i)
        elif e.op in _VISTE:
            ultimo[e.origine] = max(i, ultimo.get(e.origine, i), ultimo.get(e.nome, i))
    return ultimo


def _modello(eventi):
    # Un testimone cerca un blocco e un byte che violino una regola. Gli
    # estremi non sono ipotesi: un intervallo mal formato deve dare sat
    # anche se non può contenere alcuna posizione.
    righe = [
        "; Memoria locale TALE: permessi e inizializzazione prima della riduzione scalare.",
        "; Nessuna allocazione fisica. Intervalli di byte con estremo destro escluso.",
        "(set-logic QF_LIA)",
        "(declare-const blocco Int)",
        "(declare-const posizione Int)",
        "(define-fun copre ((id Int) (da Int) (a Int)) Bool",
        "  (and (= blocco id) (<= da posizione) (< posizione a)))",
        "(define-fun lettori0 () Int 0)",
        "(define-fun scrittori0 () Int 0)",
        "(define-fun inizializzato0 () Bool false)",
        "(define-fun titolare0 () Int 0)",
        "(define-fun prestiti0 () Int 0)",
    ]
    presenti = {}
    riservati = set()
    ultimo = _durate(eventi)
    termina = {}
    titolare, prestiti = "titolare0", "prestiti0"
    obblighi = []
    lettori, scrittori = "lettori0", "scrittori0"
    inizializzato = "inizializzato0"

    def definisci(nome, tipo, valore):
        righe.append(f"(define-fun {nome} () {tipo} {valore})")
        return nome

    def obbligo(formula):
        obblighi.append(definisci(f"valido{len(obblighi)}", "Bool", formula))

    def aggiorna(tipo, vecchio, variazione, segno):
        nuovo = definisci(f"{tipo}{len(righe)}", "Int", f"({segno} {vecchio} (ite {variazione} 1 0))")
        obbligo(f"(>= {nuovo} 0)")
        return nuovo

    def dato(nome):
        if nome not in presenti:
            raise ErroreProva(f"Permesso locale assente o già consumato per «{nome}».")
        return presenti[nome]

    for i, evento in enumerate(eventi, 1):
        op, nome, origine = evento.op, evento.nome, evento.origine
        if not nome or type(evento.inizio) is not int or type(evento.fine) is not int:
            raise ErroreProva("Identità o limiti del dato locale non validi.")
        if op not in (*_VISTE, *_LETTURE, "spazio", "sposta", "rilascia", "scade"):
            raise ErroreProva(f"Operazione sullo spazio locale sconosciuta: «{op}».")
        righe.append(f"; {i}. {op}")
        if op in (*_VISTE, "spazio", "sposta"):
            if nome in riservati:
                raise ErroreProva(f"Identità locale ripetuta per «{nome}».")
            riservati.add(nome)
        if op == "spazio":
            dimensione = definisci(f"capienza{i}", "Int", _intero(evento.fine))
            obbligo(f"(and (= 0 {_intero(evento.inizio)}) (<= 1 {dimensione} 4096))")
            presenti[nome] = _Risorsa(i, i, "0", dimensione, 0, True, True)
            obbligo(f"(=> (= blocco {i}) (= {titolare} 0))")
            titolare = definisci(f"titolare{i}", "Int", f"(ite (= blocco {i}) {i} {titolare})")
        elif op in ("sposta", "rilascia"):
            padre = dato(origine if op == "sposta" else nome)
            blocco = f"(= blocco {padre.identita})"
            obbligo(f"(and {str(padre.proprietario).lower()} "
                    f"(=> {blocco} (and (= {titolare} {padre.titolo}) (= {prestiti} 0))))")
            del presenti[origine if op == "sposta" else nome]
            if op == "sposta":
                # L'identità dei byte segue il trasferimento, il vecchio nome si esaurisce.
                presenti[nome] = _Risorsa(padre.identita, i, padre.inizio, padre.lunghezza, 0, True, True)
                titolare = definisci(f"titolare{i}", "Int", f"(ite {blocco} {i} {titolare})")
            else:
                titolare = definisci(f"titolare{i}", "Int", f"(ite {blocco} 0 {titolare})")
                inizializzato = definisci(f"inizializzato{i}", "Bool",
                                         f"(and {inizializzato} (distinct blocco {padre.identita}))")
        elif op == "scade":
            vista = dato(nome)
            obbligo(f"(and {str(not vista.proprietario).lower()} (< {ultimo.get(nome, -1) + 1} {i}))")
            del presenti[nome]
        else:
            prestito = op in _VISTE
            padre = dato(origine if prestito else nome)
            obbligo(f"(=> (= blocco {padre.identita}) (= {titolare} {padre.titolo}))")
            da, a = _intero(evento.inizio), _intero(evento.fine)
            scrive = op in ("scrivi", "modifica")
            obbligo(f"(<= 0 {da} {a} {padre.lunghezza})")
            sinistra = definisci(f"base{i}", "Int", f"(+ {padre.inizio} {da})")
            destra = definisci(f"fine{i}", "Int", f"(+ {padre.inizio} {a})")
            dentro = definisci(f"zona{i}", "Bool", f"(copre {padre.identita} {sinistra} {destra})")
            obbligo(f"(<= 0 {sinistra} {destra} capienza{padre.identita})")
            if scrive:
                obbligo(str(padre.modificabile).lower())
            # Ogni scrittore della catena contribuisce una volta. Qualsiasi
            # altro scrittore su questo byte è quindi un conflitto. Le letture
            # condivise, invece, escludono soltanto un nuovo scrittore.
            esclusivo = f"(= {lettori} 0)" if scrive else "true"
            obbligo(f"(=> {dentro} (and (= {scrittori} {padre.esclusivi}) {esclusivo}))")
            if prestito:
                estensione = definisci(f"estensione{i}", "Int", f"(- {a} {da})")
                presenti[nome] = _Risorsa(padre.identita, padre.titolo, sinistra, estensione,
                                           padre.esclusivi + int(scrive), scrive, False)
                fine = ultimo.get(nome, -1) + 1
                if fine > i:
                    # Una discesa lungo la catena non allunga la durata
                    # residua del padre. Il conteggio si spegne all'ultimo uso.
                    obbligo(f"(<= 1 (- {fine} {i}) (- {ultimo[origine]+1} {i}))")
                    prestiti = aggiorna("prestiti", prestiti, f"(= blocco {padre.identita})", "+")
                    termina.setdefault(fine, []).append((padre.identita, scrive, dentro))
                    if scrive:
                        scrittori = aggiorna("scrittori", scrittori, dentro, "+")
                    else:
                        lettori = aggiorna("lettori", lettori, dentro, "+")
            else:
                obbligo(f"(= (- {destra} {sinistra}) 1)")
                if scrive:
                    inizializzato = definisci(f"inizializzato{i}", "Bool", f"(or {inizializzato} {dentro})")
                else:
                    obbligo(f"(=> {dentro} {inizializzato})")
        for identita, scrive, dentro in termina.pop(i, ()):
            prestiti = aggiorna("prestiti", prestiti, f"(= blocco {identita})", "-")
            if scrive:
                scrittori = aggiorna("scrittori", scrittori, dentro, "-")
            else:
                lettori = aggiorna("lettori", lettori, dentro, "-")

    obbligo(f"(and (= {lettori} 0) (= {scrittori} 0) (not {inizializzato}))")
    obbligo(f"(and (= {titolare} 0) (= {prestiti} 0))")
    obbligo("false" if presenti or termina else "true")
    righe.extend(("(assert (not (and", *(f"  {v}" for v in obblighi), ")))", "(check-sat)"))
    return "\n".join(righe) + "\n"


def piano_memoria(eventi: tuple[Evento, ...]) -> str:
    """Autorizza l'eliminazione dello spazio solo dopo la prova sul percorso."""
    modello = _modello(eventi)
    risposta = _risolvi(modello)
    if risposta == "sat":
        raise ErroreProva("Accesso, durata o rilascio del blocco locale privi di garanzia.")
    if risposta != "unsat":
        raise ErroreProva(f"Prova di memoria locale inconclusa, risposta di Z3: {risposta!r}.")
    return modello

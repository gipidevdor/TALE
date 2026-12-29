# SPDX-License-Identifier: Apache-2.0
"""Obblighi di prova di TALE sugli interi matematici, verificabili con z3."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import os
import re
import subprocess
from typing import Optional

from .modello import Nodo, Programma


class ErroreProva(ValueError):
    """Un obbligo è falso o il risolutore non ha potuto deciderlo."""


def _intero(n: int) -> str:
    return str(n) if n >= 0 else f"(- {-n})"


def _risolvi(testo: str) -> str:
    try:
        esito = subprocess.run(
            ["z3", "-in", "-smt2"], input=testo, capture_output=True,
            encoding="utf-8", timeout=5,
        )
    except subprocess.TimeoutExpired as errore:
        raise ErroreProva("Tempo esaurito durante la dimostrazione.") from errore
    except (OSError, UnicodeError) as errore:
        raise ErroreProva(f"Impossibile eseguire z3: {errore}") from errore
    if esito.returncode or esito.stderr:
        messaggio = esito.stderr or esito.stdout
        raise ErroreProva(f"Errore di z3: {messaggio.strip()}")
    return esito.stdout.strip()


def _esempio(problema: str, simboli: tuple[str, ...]) -> Optional[tuple[int, ...]]:
    """Restituisce None soltanto dopo una risposta esplicita di insoddisfacibilità."""
    domanda = problema + "\n(check-sat)\n"
    stato = _risolvi(domanda)
    if stato == "unsat":
        return None
    if stato != "sat":
        raise ErroreProva(f"Dimostrazione inconclusa, risposta di z3: {stato!r}")

    if not simboli:
        return ()

    # get-value è lecito solo quando il problema ammette un modello.
    risposta = _risolvi(domanda + f"(get-value ({' '.join(simboli)}))\n")
    intero = r"([0-9]{1,19}|\(-\s+[0-9]{1,19}\))"
    coppie = r"\s+".join(rf"\({nome}\s+{intero}\)" for nome in simboli)
    modello = re.fullmatch(rf"sat\s+\({coppie}\)", risposta)
    if not modello:
        raise ErroreProva("z3 non ha restituito un esempio intero leggibile.")
    dati = tuple(-int(v[2:-1]) if v.startswith("(") else int(v) for v in modello.groups())
    if any(not -(2**63) <= dato < 2**63 for dato in dati):
        raise ErroreProva("z3 ha restituito un esempio fuori dai limiti a 64 bit.")
    return dati


_OPERATORI = {
    "neg": "-", "+": "+", "-": "-", "*": "*",
    "=": "=", "!=": "distinct", "<": "<", ">": ">", "<=": "<=", ">=": ">=",
    "e": "and", "o": "or", "non": "not", "se": "ite",
}


class _Traduzione:
    def __init__(self, parametri: tuple[str, ...], provate: dict[str, Programma]):
        self.provate = provate
        self.parametri = parametri
        self.simboli = tuple("dato" if i == 1 else f"dato{i}" for i in range(1, len(parametri) + 1))
        self.nomi = {}
        self.righe = [
            "(set-logic QF_NIA)",
            "(define-fun entro64 ((x Int)) Bool (<= (- 9223372036854775808) x 9223372036854775807))",
        ]
        for parametro, simbolo in zip(parametri, self.simboli):
            self.nomi[parametro] = (simbolo, "Int")
            self.righe.append(f"(declare-const {simbolo} Int)")
            self.righe.append(f"(assert (entro64 {simbolo}))")
        # Le proiezioni di una funzione pura sugli stessi argomenti
        # descrivono sempre lo stesso risultato, anche in rami diversi.
        self.proiezioni = {}
        for funzione in provate.values():
            if funzione.proiezioni:
                self.righe[0] = "(set-logic QF_UFNIA)"
                simbolo = f"parte{len(self.proiezioni)}"
                self.proiezioni[funzione.nome] = simbolo
                ingressi = " ".join("Int" for _ in funzione.parametri)
                tipo = "Bool" if funzione.ritorno == "Logico" else "Int"
                self.righe.append(f"(declare-fun {simbolo} ({ingressi}) {tipo})")
        self.composti = {}
        self.verifiche = []
        self.rischi = []
        self.ipotesi = []
        self.obblighi = []
        self.ricorsiva = None
        self.misura = None
        self.passo_ricorsivo = None
        self.operatore_accumulato = None
        self.figli = []

    def chiamata(self, nodo: Nodo, percorso: Optional[str]) -> tuple[str, str]:
        funzione = self.provate.get(nodo.valore)
        if self.ricorsiva is not None and nodo.valore == self.ricorsiva.nome:
            funzione = self.ricorsiva
        if percorso is None or funzione is None:
            raise ErroreProva(f"Chiamata non ammessa alla riga {nodo.riga}.")
        if self.operatore_accumulato is not None:
            return self.ripresa(nodo, percorso)
        if len(funzione.parametri) != len(nodo.argomenti):
            raise ErroreProva(f"Numero di argomenti errato alla riga {nodo.riga}.")

        # Una chiamata pura che restituisce molti campi richiede un solo
        # controllo congiunto a parità di percorso e di ingressi scalari.
        # Non riusare ipotesi tra rami, né saltare il calcolo di un argomento.
        chiave = None
        if funzione.proiezioni and all(a.op in ("nome", "numero") for a in nodo.argomenti):
            chiave = (funzione.proiezioni, percorso, nodo.argomenti)
            if chiave in self.composti:
                return self.composti[chiave][nodo.valore]

        # Ogni argomento appartiene ancora all'ambiente del chiamante.
        argomenti = [self.traduci(a, percorso) for a in nodo.argomenti]
        if self.rischi:
            self.sicurezza(f"Superamento dei 64 bit prima della chiamata a {funzione.nome}")
        ambiente = self.nomi
        self.nomi = dict(zip(funzione.parametri, argomenti))
        try:
            dominio, _ = self.traduci(funzione.richiede, percorso=None)
            self.verifica(
                f"(and {percorso} (not {dominio}))",
                f"Precondizione di {funzione.nome} violata alla riga {nodo.riga}",
            )
            if funzione is self.ricorsiva:
                # L'ipotesi induttiva vale solo per un ingresso ammesso di
                # misura strettamente minore. Il risultato non è ancora noto.
                nuova, _ = self.traduci(funzione.misura, percorso=None)
                self.verifica(
                    f"(and {percorso} (or (< {nuova} 0) (>= {nuova} {self.misura})))",
                    f"Misura ricorsiva non decrescente o negativa alla riga {nodo.riga}",
                )
            # Ogni chiamata ha un risultato arbitrario conforme al contratto.
            # Il corpo e i lemmi privati non sono ipotesi del chiamante.
            vincoli = []
            nomi = funzione.proiezioni or (funzione.nome,)
            parti = {}
            parametri = " ".join(v for v, _ in argomenti)
            for nome, (risultato, foglia) in zip(nomi, funzione.risultati()):
                tipo = "Bool" if foglia == "Logico" else "Int"
                if funzione.proiezioni:
                    valore = f"({self.proiezioni[nome]} {parametri})"
                else:
                    valore = f"esito{len(self.righe)}"
                    self.righe.append(f"(declare-const {valore} {tipo})")
                self.nomi[risultato] = (valore, tipo)
                if tipo == "Int":
                    vincoli.append(f"(entro64 {valore})")
                parti[nome] = valore, tipo
            for promessa in funzione.garantisce:
                vincoli.append(self.traduci(promessa, percorso=None)[0])
            self.assumi(f"(=> {percorso} (and {' '.join(vincoli)}))")
            if funzione is self.ricorsiva and funzione.accumulazione is not None:
                self.passo_ricorsivo = percorso, argomenti, parti[nodo.valore][0]
            if funzione is self.ricorsiva and funzione.sospese is not None:
                self.figli.append((percorso, argomenti[0][0], parti[nodo.valore]))
            if chiave is not None:
                self.composti[chiave] = parti
            return parti[nodo.valore]
        finally:
            self.nomi = ambiente

    def ripresa(self, nodo, percorso):
        """Confronta il passo emesso con la chiamata del corpo originario."""
        if nodo.valore != self.ricorsiva.nome or self.passo_ricorsivo is None:
            raise ErroreProva("Chiamata inattesa nel calcolo con accumulatore.")
        guardia, attesi, esito = self.passo_ricorsivo
        self.passo_ricorsivo = None
        *nuovi, accumulato = [self.traduci(a, percorso)[0] for a in nodo.argomenti]
        if len(nuovi) != len(attesi):
            raise ErroreProva("Numero di parametri alterato nel passo con accumulatore.")
        uguali = " ".join(f"(= {x} {y})" for x, (y, _) in zip(nuovi, attesi))
        self.verifica(f"(or (xor {guardia} {percorso}) (and {percorso} (not (and {uguali}))))",
                      "La ripresa cambia la guardia o gli argomenti della ricorsione")
        return f"({self.operatore_accumulato} {accumulato} {esito})", "Int"

    def accumula(self, piano):
        """Per induzione, il ciclo con prefisso a restituisce a ⊕ f(x).

        Basta che il risultato composto sia rappresentabile. La chiamata ha
        già superato i controlli di dominio e discesa, il suo risultato è un
        intero arbitrario conforme al contratto sul dato più piccolo.
        """
        esito = self.nomi["risultato"][0]
        self.operatore_accumulato = "+" if piano.iniziale == 0 else "*"
        atteso = f"({self.operatore_accumulato} prefisso {esito})"
        self.righe.append("(declare-const prefisso Int)")
        self.nomi[piano.parametri[-1]] = "prefisso", "Int"
        self.parametri += ("accumulatore",)
        self.simboli += ("prefisso",)
        self.verifica(f"(not (= ({self.operatore_accumulato} {piano.iniziale} {esito}) {esito}))",
                      "Valore iniziale dell'accumulatore non neutro")
        self.assumi(f"(and (entro64 prefisso) (entro64 {atteso}))")
        ottenuto, _ = self.traduci(piano.corpo)
        if self.passo_ricorsivo is not None:
            raise ErroreProva("Manca la ripresa nel calcolo con accumulatore.")
        self.sicurezza("Superamento dei 64 bit nel calcolo dell'accumulatore")
        self.verifica(f"(not (= {ottenuto} {atteso}))",
                      "Il calcolo con accumulatore cambia il risultato")

    def riprendi(self, piano):
        """Ogni figlio torna nella propria posizione e con gli stessi argomenti."""
        if (piano.cornice != 32 or len(self.figli) not in (1, 2)
                or len(self.figli) != len(piano.decrementi)):
            raise ErroreProva("Cornice o numero di riprese incoerente con il corpo.")
        guardia, _ = self.traduci(piano.guardia)
        ramo = f"(not {guardia})"
        base, _ = self.traduci(piano.base, guardia)
        for i, ((percorso, dato, valore), k) in enumerate(zip(self.figli, piano.decrementi), 1):
            self.verifica(
                f"(or (xor {ramo} {percorso}) (and {ramo} (not (= {dato} (- {self.misura} {_intero(k)})))))",
                f"La chiamata sospesa {i} cambia la guardia o il parametro",
            )
            self.nomi[f"figlio{i}$"] = valore
        passo, _ = self.traduci(piano.passo, ramo)
        self.sicurezza("Superamento dei 64 bit alla ripresa delle chiamate")
        esito = self.nomi["risultato"][0]
        self.verifica(f"(not (= (ite {guardia} {base} {passo}) {esito}))",
                      "La ripresa delle chiamate cambia il risultato")

    def assumi(self, formula: str):
        ipotesi = f"(assert {formula})"
        self.ipotesi.append(ipotesi)
        self.verifiche.append(ipotesi)

    def traduci(self, nodo: Nodo, percorso: Optional[str] = "true") -> tuple[str, str]:
        if nodo.op == "chiamata":
            return self.chiamata(nodo, percorso)
        if nodo.op == "numero":
            return _intero(nodo.valore), "Int"
        if nodo.op == "nome":
            return self.nomi[nodo.valore]

        # La guardia riguarda la sicurezza delle operazioni eseguite. Il
        # valore matematico di ciascuna espressione resta definito ovunque.
        primo, *altri = nodo.argomenti
        sinistro, _ = self.traduci(primo, percorso)
        argomenti = [sinistro]
        aritmetica = nodo.op in ("neg", "+", "-", "*")
        tipo = "Int" if aritmetica else "Bool"

        def ramo(guardia):
            return f"(and {percorso} {guardia})" if percorso is not None else None

        if nodo.op == "se":
            vero, tipo = self.traduci(altri[0], ramo(sinistro))
            falso, _ = self.traduci(altri[1], ramo(f"(not {sinistro})"))
            argomenti.extend([vero, falso])
        elif nodo.op in ("e", "o"):
            guardia = sinistro if nodo.op == "e" else f"(not {sinistro})"
            destro, _ = self.traduci(altri[0], ramo(guardia))
            argomenti.append(destro)
        else:
            argomenti.extend(self.traduci(a, percorso)[0] for a in altri)

        nome = f"v{len(self.righe)}"
        valore = f"({_OPERATORI[nodo.op]} {' '.join(argomenti)})"
        self.righe.append(f"(define-fun {nome} () {tipo} {valore})")
        if aritmetica and percorso is not None:
            self.rischi.append(f"(and {percorso} (not (entro64 {nome})))")
        return nome, tipo

    def verifica(self, violazione: str, titolo: str):
        asserzione = f"(assert {violazione})"
        self.obblighi.append((titolo, len(self.ipotesi), asserzione))
        self.verifiche.extend([f"; {titolo}", "(push 1)", asserzione, "(check-sat)", "(pop 1)"])

    def controlla(self) -> str:
        testo = "\n".join(self.righe + self.verifiche) + "\n"
        risposte = _risolvi(testo).splitlines()
        if len(risposte) != len(self.obblighi):
            raise ErroreProva(f"Numero di risposte di z3 inatteso: {risposte!r}")
        for risposta, obbligo in zip(risposte, self.obblighi):
            if risposta == "sat":
                self.controesempio(*obbligo)
            if risposta != "unsat":
                raise ErroreProva(f"Dimostrazione inconclusa, risposta di z3: {risposta!r}")
        return testo

    def controesempio(self, titolo: str, quante: int, asserzione: str):
        # Ricostruiamo solo le ipotesi disponibili prima di questo obbligo.
        problema = "\n".join(self.righe + self.ipotesi[:quante] + [asserzione])
        esempio = _esempio(problema, self.simboli)
        if esempio is None:
            raise ErroreProva(f"Risposte discordanti di z3 per {titolo}.")
        if not self.parametri:
            raise ErroreProva(f"{titolo}.")
        dati = ", ".join(f"{p} = {v}" for p, v in zip(self.parametri, esempio))
        raise ErroreProva(f"{titolo}. Controesempio: {dati}.")

    def sicurezza(self, titolo: str):
        violazione = "(or " + " ".join(self.rischi) + ")" if self.rischi else "false"
        self.verifica(violazione, titolo)
        self.rischi.clear()


def dimostra_espressione(corpo: Nodo, provate: dict[str, Programma]):
    """Verifica un calcolo chiuso usando solo le firme già provate nella sessione."""
    prova = _Traduzione((), provate)
    prova.traduci(corpo)
    prova.sicurezza("Superamento dei 64 bit nel calcolo del risultato")
    prova.controlla()


def _funzione(programma: Programma, provate: dict[str, Programma]) -> str:
    prova = _Traduzione(programma.parametri, provate)

    def controlla_capienza(fase):
        for punto, condizione in programma.capienza:
            if punto == fase:
                rischio, _ = prova.traduci(condizione, percorso="true" if fase == "corpo" else None)
                prova.verifica(rischio, f"Profondità ricorsiva superata alla riga {condizione.riga}")

    controlla_capienza("requisito")
    dominio, _ = prova.traduci(programma.richiede)
    controlla_prima = bool(prova.rischi)
    prova.sicurezza("Superamento dei 64 bit nella precondizione")
    if controlla_prima:
        prova.controlla()

    # Una precondizione impossibile renderebbe vera qualsiasi promessa.
    # Fissiamo tutti gli ingressi, così anche questa verifica si ripete con unsat.
    esempio = _esempio("\n".join(prova.righe + [f"(assert {dominio})"]), prova.simboli)
    if esempio is None:
        raise ErroreProva("Nessun valore di ingresso soddisfa la precondizione.")
    dati = list(zip(prova.simboli, esempio))
    vincoli = " ".join(f"(= {nome} {_intero(v)})" for nome, v in dati)
    descrizione = ", ".join(f"{nome} = {v}" for nome, v in dati)
    prova.verifica(
        f"(and {vincoli} (not {dominio}))",
        f"Testimone del dominio per {descrizione}",
    )

    prova.assumi(dominio)
    if programma.misura is not None:
        # La misura è una formula matematica sui parametri, mai calcolata
        # dalla macchina. Il dominio deve includere anche i casi terminali.
        prova.misura, _ = prova.traduci(programma.misura, percorso=None)
        prova.verifica(f"(< {prova.misura} 0)", "Misura ricorsiva negativa all'ingresso")
        prova.ricorsiva = programma
    controlla_capienza("corpo")
    for (nome, _), parte in zip(programma.risultati(), (programma.corpo, *programma.componenti)):
        prova.nomi[nome] = prova.traduci(parte)
    prova.sicurezza("Superamento dei 64 bit nel calcolo del risultato")
    controlla_capienza("contratto")
    for passo in programma.passi:
        # La risposta al lemma precede tutte quelle che lo usano.
        lemma, _ = prova.traduci(passo, percorso=None)
        prova.verifica(f"(not {lemma})", f"Passo di prova falso alla riga {passo.riga}")
        prova.assumi(lemma)
    for promessa in programma.garantisce:
        # Le garanzie descrivono proprietà matematiche, senza limite di parola.
        tesi, _ = prova.traduci(promessa, percorso=None)
        prova.verifica(f"(not {tesi})", f"Garanzia violata alla riga {promessa.riga}")
    if programma.accumulazione is not None:
        prova.accumula(programma.accumulazione)
    if programma.sospese is not None:
        prova.riprendi(programma.sospese)
    return prova.controlla()


def _ciclo(ciclo, provate: dict[str, Programma]) -> str:
    """L'invariante vale all'ingresso e dopo ciascun byte consumato.

    Un byte rifiutato lascia invariati indice e prefisso. Ogni uscita con
    arresto anticipato deve quindi delimitare un prefisso della vista.
    """
    ingressi = ("lunghezza", "primo")
    if ciclo.accetta is not None:
        ingressi += ("base",)
    prova = _Traduzione((*ingressi, "indice", "prefisso", "byte"), provate)
    testa = prova.nomi
    lettura = testa.pop("byte")
    lunghezza, primo = prova.simboli[:2]
    indice, _, byte = prova.simboli[-3:]
    prova.nomi = {nome: testa[nome] for nome in ingressi}
    prova.assumi(f"(<= 1 {lunghezza} 65536)")
    prova.assumi(f"(<= 0 {primo} 255)")
    base = "0"
    if ciclo.accetta is not None:
        base, _ = testa["base"]
        prova.assumi(f"(and (<= 0 {base}) (< {base} {lunghezza}))")

        # Il ciclo esterno usa soltanto il limite sull'indice di uscita,
        # provato sotto. Lo stato è un intero con segno anche per altri lettori.
        # Il conteggio esclude i quattro byte di intestazione.
        prova.righe.extend([
            "(declare-const occupati Int)",
            "(declare-const fine_precedente Int)",
            "(declare-const fine Int)",
            "(declare-const stato Int)",
            "(define-fun blocco ((i Int) (n Int) (ultimo Int)) Bool "
            "(and (<= 0 n (* 16 i)) (<= 0 ultimo i)))",
            f"(define-fun avanza () Bool (> fine {base}))",
            f"(define-fun prossimo () Int (ite avanza fine (+ {base} 1)))",
            "(define-fun scritti () Int (ite avanza (ite (= stato 3) 4 (ite (= stato 0) 16 0)) 0))",
            "(define-fun nuova_fine () Int (ite (> scritti 0) fine fine_precedente))",
            f"(define-fun passo_blocco () Bool (and (blocco {base} occupati fine_precedente) "
            f"(<= {base} fine {lunghezza}) (entro64 stato)))",
            f"(define-fun intervallo () Int (+ {base} (* (- fine 1) 65536)))",
        ])
        prova.verifica("(not (blocco 0 0 0))", "Invariante falso all'ingresso del blocco")
        prova.verifica(
            "(and passo_blocco (not (blocco prossimo (+ occupati scritti) nuova_fine)))",
            "Invariante violato dal passo del blocco",
        )
        prova.verifica(
            f"(and passo_blocco (not (and (< {base} prossimo) (<= 0 (- {lunghezza} prossimo)) "
            f"(< (- {lunghezza} prossimo) (- {lunghezza} {base})))))",
            "Misura non decrescente nel blocco",
        )
        prova.verifica(
            f"(and passo_blocco (not (<= 0 occupati (+ occupati scritti) (* 16 {lunghezza}) 1048576)))",
            "Capienza della risposta in blocco superata",
        )
        # I due campi di 16 bit non si sovrappongono. La fine inclusiva
        # permette di rappresentare anche il limite esclusivo 65536.
        prova.verifica(
            f"(and passo_blocco (> scritti 0) (not (and (<= fine_precedente {base} (- fine 1) 65535) "
            f"(<= 0 intervallo 4294967295) (distinct intervallo 65535) "
            f"(= (mod intervallo 65536) {base}) (= (div intervallo 65536) (- fine 1)))))",
            "Intervallo del blocco non ordinato o non decodificabile",
        )

    def calcola(nodo, nome, percorso="true"):
        espressione = prova.traduci(nodo, percorso)
        if prova.rischi:
            prova.sicurezza(f"Superamento dei 64 bit nel calcolo di {nome} alla riga {nodo.riga}")
        return espressione

    # L'ingresso deve soddisfare l'invariante per ogni vista ammessa.
    prova.nomi["direzione"] = calcola(ciclo.direzione, "direzione")
    inizio = calcola(ciclo.inizio, "inizio")
    iniziale = calcola(ciclo.iniziale, "prefisso iniziale")
    prova.nomi["indice"] = inizio
    prova.nomi["prefisso"] = iniziale
    ingresso, _ = prova.traduci(ciclo.invariante, percorso=None)
    prova.verifica(f"(not {ingresso})", "Invariante falso all'ingresso del ciclo")

    # Alla testa indice e prefisso sono arbitrari. Vista e direzione restano fisse.
    testa["direzione"] = prova.nomi["direzione"]
    prova.nomi = testa.copy()
    invariante, _ = prova.traduci(ciclo.invariante, percorso=None)
    prova.assumi(invariante)
    misura, _ = prova.traduci(ciclo.misura, percorso=None)
    prova.verifica(f"(< {misura} 0)", "Misura negativa alla testa del ciclo")
    guardia, _ = calcola(ciclo.guardia, "guardia")
    prova.verifica(
        f"(and {guardia} (or (< {indice} {base}) (>= {indice} {lunghezza})))",
        "Lettura fuori dai limiti della sequenza",
    )
    prova.assumi(f"(<= 0 {byte} 255)")
    prova.assumi(f"(=> (= {indice} {base}) (= {byte} {primo}))")
    prova.nomi["byte"] = lettura
    consuma = guardia
    uscita = f"(not {guardia})"
    if ciclo.accetta is not None:
        # La guardia autorizza la lettura. Il criterio decide se consumare il byte.
        accetta, _ = calcola(ciclo.accetta, "accettazione del byte", guardia)
        consuma = f"(and {guardia} {accetta})"
        fermato = f"(and {guardia} (not {accetta}))"
        uscita = f"(or (not {guardia}) {fermato})"
        prova.verifica(
            f"(and {uscita} (not (<= {base} {indice} {lunghezza})))",
            "Indice fuori dai limiti all'uscita del ciclo",
        )
    successivo = calcola(ciclo.passo, "passo", consuma)
    prova.nomi["successivo"] = successivo
    for relazione in ciclo.transizione:
        tesi, _ = prova.traduci(relazione, percorso=None)
        prova.verifica(f"(and {consuma} (not {tesi}))",
                       f"Relazione del passo falsa alla riga {relazione.riga}")
    del prova.nomi["successivo"]
    del prova.nomi["byte"]
    avanzato = f"(+ {indice} 1)"
    prova.verifica(f"(and {consuma} (not (entro64 {avanzato})))", "Superamento dei 64 bit nell'avanzamento")
    prova.nomi["indice"] = (avanzato, "Int")
    prova.nomi["prefisso"] = successivo
    conservato, _ = prova.traduci(ciclo.invariante, percorso=None)
    prova.verifica(f"(and {consuma} (not {conservato}))", "Invariante violato dal passo del ciclo")
    nuova, _ = prova.traduci(ciclo.misura, percorso=None)
    prova.verifica(f"(and {consuma} (>= {nuova} {misura}))", "Misura del ciclo non decrescente")

    # L'uscita osserva lo stato alla testa, senza applicare il passo.
    prova.nomi = testa
    prova.nomi["risultato"] = calcola(ciclo.valore, "valore finale", uscita)
    prova.nomi["stato"] = calcola(ciclo.stato, "stato finale", uscita)
    if ciclo.accetta is not None:
        prova.nomi["fermato"] = (fermato, "Bool")
    garanzia, _ = prova.traduci(ciclo.garanzia, percorso=None)
    prova.verifica(f"(and {uscita} (not {garanzia}))", "Garanzia violata all'uscita del ciclo")
    return prova.controlla()


def _dipendenze(nodo):
    if nodo.op == "chiamata":
        yield nodo.valore
    for figlio in nodo.argomenti:
        yield from _dipendenze(figlio)


def gruppi_di_prova(programma: Programma):
    """Ogni gruppo dipende soltanto dai contratti dei gruppi precedenti."""
    funzioni = (*programma.funzioni, programma)
    # Le proiezioni private condividono la prova di tutti i campi.
    per_nome = {f.nome: f for f in funzioni}
    attesa = {}
    for funzione in funzioni:
        nomi = funzione.proiezioni or (funzione.nome,)
        corpi = [per_nome[n].corpo for n in nomi] + list(funzione.componenti)
        corpi.extend(nodo for _, nodo in funzione.capienza)
        attesa[funzione.nome] = {n for corpo in corpi for n in _dipendenze(corpo)}
        if funzione.misura is not None:
            attesa[funzione.nome].discard(funzione.nome)
    concluse = set()
    while attesa:
        pronte = [f for f in funzioni if f.nome in attesa and attesa[f.nome] <= concluse]
        if not pronte:
            raise ErroreProva("Dipendenza ciclica o funzione sconosciuta.")
        yield pronte
        for funzione in pronte:
            concluse.add(funzione.nome)
            del attesa[funzione.nome]


def processi_disponibili():
    return min(4, os.cpu_count() or 1)


def dimostra(programma: Programma) -> str:
    """Ogni funzione ha un contesto SMT-LIB autonomo, in ordine di dipendenza."""
    if programma.catena is not None:
        return programma.catena.dimostra()
    ciclo = programma.ciclo
    if not programma.funzioni and ciclo is None:
        return _funzione(programma, {})

    funzioni = (*programma.funzioni, programma)
    provate = {}
    formule = {}
    verifica_ciclo = None
    # I risolutori sono processi indipendenti. Le diagnosi restano ordinate.
    with ThreadPoolExecutor(max_workers=processi_disponibili()) as gruppo:
        for pronte in gruppi_di_prova(programma):
            # Ricomponi il valore prima della prova. Nessuna ipotesi su
            # un campo può precedere la verifica del contratto congiunto.
            per_nome = {f.nome: f for f in pronte}
            intere = []
            for f in pronte:
                if f.proiezioni:
                    if f.nome != f.proiezioni[0]:
                        continue
                    f = replace(f, componenti=tuple(per_nome[n].corpo for n in f.proiezioni[1:]))
                intere.append(f)
            lavori = [gruppo.submit(_funzione, f, provate) for f in intere]
            # Il ciclo può usare solo funzioni private. Quando sono tutte
            # provate, può essere controllato insieme all’ingresso pubblico.
            if ciclo is not None and len(provate) == len(programma.funzioni):
                verifica_ciclo = gruppo.submit(_ciclo, ciclo, provate.copy())
            for funzione, lavoro in zip(intere, lavori):
                try:
                    formule[funzione.nome] = lavoro.result()
                except ErroreProva as errore:
                    if funzione is programma:
                        raise
                    raise ErroreProva(f"Funzione {funzione.nome}: {errore}") from errore
            provate.update((f.nome, f) for f in pronte)
        if ciclo is not None and verifica_ciclo is None:
            verifica_ciclo = gruppo.submit(_ciclo, ciclo, provate)
    contesti = [formule[f.nome] for f in funzioni if f.nome in formule]
    if verifica_ciclo is not None:
        contesti.append(verifica_ciclo.result())
    return "(reset)\n".join(contesti)

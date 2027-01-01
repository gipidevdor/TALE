# SPDX-License-Identifier: Apache-2.0
"""Obblighi di prova di TALE sugli interi matematici, verificabili con z3."""

from collections import OrderedDict
from concurrent.futures import Future, ThreadPoolExecutor
from contextlib import ExitStack, contextmanager, nullcontext
from contextvars import ContextVar, copy_context
from dataclasses import replace
import os
import re
import subprocess
from threading import Lock, Timer
from typing import Optional

from .modello import Errore, Nodo, Programma, _cornice_composta, _percorsi_composti, _tipo


class ErroreProva(ValueError):
    """Un obbligo è falso o il risolutore non ha potuto deciderlo."""


def _intero(n: int) -> str:
    return str(n) if n >= 0 else f"(- {-n})"


class _Risposte:
    """Verdetti esatti, con un limite complessivo anche per le formule lunghe."""
    def __init__(self):
        self.voci = OrderedDict()
        self.spazio = 0
        self.blocco = Lock()

    def cerca(self, testo):
        with self.blocco:
            esito = self.voci.get(testo)
            if esito is not None:
                self.voci.move_to_end(testo)
            return esito

    def scarta(self, testo):
        with self.blocco:
            esito = self.voci.pop(testo, None)
            if esito is not None:
                self.spazio -= len(testo) + len(esito)

    def registra(self, testo, esito):
        # I testi SMT sono ASCII. Anche un lotto con molte risposte conta
        # nel bilancio. Modelli, risposte parziali e unknown restano esclusi.
        costo = len(testo) + len(esito)
        limite = 8 << 20
        if costo > limite or "(get-value" in testo:
            return
        stati = esito.splitlines()
        if not stati or len(stati) != testo.count("(check-sat)") or any(
                stato not in ("sat", "unsat") for stato in stati):
            return
        with self.blocco:
            if testo in self.voci:
                return
            while len(self.voci) >= 128 or self.spazio + costo > limite:
                domanda, risposta = self.voci.popitem(last=False)
                self.spazio -= len(domanda) + len(risposta)
            self.voci[testo] = esito
            self.spazio += costo


_risposte = ContextVar("risposte", default=None)


@contextmanager
def prove_incrementali():
    """Condividi soltanto domande complete nella stessa sessione di sviluppo."""
    chiave = _risposte.set(_Risposte())
    try:
        yield
    finally:
        _risposte.reset(chiave)


def _risolvi(testo: str) -> str:
    memoria = _risposte.get()
    if memoria is None:
        return _esegui_z3(testo)
    risposta = memoria.cerca(testo)
    if risposta is not None:
        return risposta
    esito = _esegui_z3(testo)
    memoria.registra(testo, esito)
    return esito


def _esegui_z3(testo: str) -> str:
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


@contextmanager
def _sessione_z3(*, per_domanda=False):
    """Un solo processo. Ogni domanda apre un contesto SMT nuovo."""
    try:
        with subprocess.Popen(["z3", "-in", "-smt2"], stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              encoding="utf-8") as processo:
            @contextmanager
            def entro_limite():
                limite = Timer(5, processo.kill)
                limite.start()
                try:
                    yield
                finally:
                    limite.cancel()

            def invia(testo):
                with entro_limite() if per_domanda else nullcontext():
                    processo.stdin.write("(reset)\n" + testo + '\n(echo "fine")\n')
                    processo.stdin.flush()
                    righe = []
                    for riga in processo.stdout:
                        if riga == "fine\n":
                            return "".join(righe).strip()
                        righe.append(riga)
                    raise ErroreProva("Risposta di z3 interrotta o tempo esaurito.")

            try:
                with nullcontext() if per_domanda else entro_limite():
                    yield invia
                    with entro_limite() if per_domanda else nullcontext():
                        processo.stdin.close()
                        scarto = processo.stdout.read()
                        if processo.wait() or scarto:
                            raise ErroreProva(f"Chiusura di z3 inattesa: {scarto!r}")
            finally:
                if processo.poll() is None:
                    processo.kill()
    except (OSError, UnicodeError) as errore:
        raise ErroreProva(f"Impossibile eseguire z3: {errore}") from errore


@contextmanager
def _sessione_nativa():
    """Avvia Z3 alla prima domanda nuova e pubblica gli esiti solo dopo la chiusura."""
    memoria = _risposte.get()
    if memoria is None:
        with _sessione_z3(per_domanda=True) as invia:
            yield invia
        return

    nuove = {}
    with ExitStack() as servizi:
        invia = None

        def risolvi(testo):
            nonlocal invia
            risposta = memoria.cerca(testo)
            if risposta is not None:
                return risposta
            if invia is None:
                invia = servizi.enter_context(_sessione_z3(per_domanda=True))
            esito = invia(testo)
            nuove[testo] = esito
            return esito

        yield risolvi
    for testo, esito in nuove.items():
        memoria.registra(testo, esito)


def _domande_comuni():
    """Una sola esecuzione per testo SMT esatto, entro questa dimostrazione."""
    richieste = {}
    blocco = Lock()

    def risolvi(testo):
        with blocco:
            risposta = richieste.get(testo)
            if risposta is None:
                risposta = richieste[testo] = Future()
                esegui = True
            else:
                esegui = False
        if esegui:
            try:
                risposta.set_result(_risolvi(testo))
            except BaseException as errore:
                risposta.set_exception(errore)
                raise
        return risposta.result()

    return risolvi


def _esempio(problema: str, simboli: tuple[str, ...], risolvi=None) -> Optional[tuple[int, ...]]:
    """Restituisce None soltanto dopo una risposta esplicita di insoddisfacibilità."""
    domanda = problema + "\n(check-sat)\n"
    risolvi = risolvi or _risolvi
    stato = risolvi(domanda)
    if stato == "unsat":
        return None
    if stato != "sat":
        raise ErroreProva(f"Dimostrazione inconclusa, risposta di z3: {stato!r}")

    if not simboli:
        return ()

    # get-value è lecito solo quando il problema ammette un modello.
    try:
        risposta = risolvi(domanda + f"(get-value ({' '.join(simboli)}))\n")
        return _leggi_esempio(risposta, simboli)
    except ErroreProva:
        # Se il modello non conferma sat, ripetere anche la prima domanda.
        memoria = _risposte.get()
        if memoria is not None:
            memoria.scarta(domanda)
        raise


def _leggi_esempio(risposta, simboli):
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
            if funzione.proiezioni and funzione.sospese is None:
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
        self.induzione = {}
        self.misura = None
        self.passo_ricorsivo = None
        self.operatore_accumulato = None
        self.figli = []
        self.visite = {}

    def chiamata(self, nodo: Nodo, percorso: Optional[str], ripresa=None) -> tuple[str, str]:
        origine = nodo.riga, nodo.colonna
        if origine in self.visite and percorso is not None:
            dati, parti = self.visite[origine]
            if nodo.argomenti != dati or nodo.valore not in parti:
                raise ErroreProva("Le proiezioni devono riferirsi alla stessa chiamata composta.")
            return parti[nodo.valore]
        induttiva = nodo.valore in self.induzione
        funzione = self.induzione[nodo.valore] if induttiva else self.provate.get(nodo.valore)
        if percorso is None or funzione is None:
            raise ErroreProva(f"Chiamata non ammessa alla riga {nodo.riga}.")
        if induttiva and funzione.aggregati and funzione.sospese and ripresa is None:
            raise ErroreProva(f"Visita composta fuori ordine alla riga {nodo.riga}.")
        if self.operatore_accumulato is not None:
            return self.ripresa(nodo, percorso)
        if len(funzione.parametri) != len(nodo.argomenti):
            raise ErroreProva(f"Numero di argomenti errato alla riga {nodo.riga}.")

        # Una chiamata pura che restituisce molti campi richiede un solo
        # controllo congiunto a parità di percorso e di ingressi scalari.
        # Non riusare ipotesi tra rami, né saltare il calcolo di un argomento.
        chiave = None
        if (funzione.proiezioni and funzione.sospese is None
                and all(a.op in ("nome", "numero") for a in nodo.argomenti)):
            chiave = (funzione.proiezioni, percorso, nodo.argomenti)
            if chiave in self.composti:
                return self.composti[chiave][nodo.valore]

        # Ogni argomento appartiene ancora all'ambiente del chiamante.
        argomenti = [self.traduci(a, percorso) for a in nodo.argomenti]
        # Le chiamate già specializzate hanno parole intere. Al prompt
        # la firma sorgente accetta ancora «vero» e «falso».
        for indice in funzione.parametri_logici:
            valore, tipo = argomenti[indice]
            if tipo == "Bool":
                argomenti[indice] = (f"(ite {valore} 1 0)", "Int")
        if self.rischi:
            self.sicurezza(f"Superamento dei 64 bit prima della chiamata a {funzione.nome}")
        if ripresa is not None:
            self.confronta_visita(percorso, argomenti, *ripresa)
        ambiente = self.nomi
        self.nomi = dict(zip(funzione.parametri, argomenti))
        try:
            dominio, _ = self.traduci(funzione.richiede, percorso=None)
            self.verifica(
                f"(and {percorso} (not {dominio}))",
                f"Precondizione di {funzione.nome} violata alla riga {nodo.riga}",
            )
            if induttiva:
                # L'ipotesi induttiva vale solo per un ingresso ammesso di
                # misura strettamente minore. Il risultato non è ancora noto.
                nuova, _ = self.traduci(funzione.misura, percorso=None)
                self.verifica(
                    f"(and {percorso} (or (< {nuova} 0) (>= {nuova} {self.misura})))",
                    f"Misura ricorsiva non decrescente o negativa alla riga {nodo.riga}",
                )
            elif (funzione.sospese is not None and funzione.sospese.ingresso is None
                  and funzione.sospese.argomenti):
                # Per una delega la prova del corpo pubblico ha già controllato
                # la misura della privata sui suoi argomenti effettivi.
                self.misura_iniziale(funzione, percorso)
            # Ogni chiamata ha un risultato arbitrario conforme al contratto.
            # Il corpo e i lemmi privati non sono ipotesi del chiamante.
            vincoli = []
            nomi = funzione.proiezioni or (funzione.nome,)
            parti = {}
            parametri = " ".join(v for v, _ in argomenti)
            for nome, (risultato, foglia) in zip(nomi, funzione.risultati()):
                tipo = "Bool" if foglia == "Logico" else "Int"
                if funzione.proiezioni and funzione.sospese is None:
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
            if induttiva and funzione.accumulazione is not None:
                self.passo_ricorsivo = percorso, argomenti, parti[nodo.valore][0]
            if funzione.sospese is not None and funzione.aggregati:
                self.visite[origine] = nodo.argomenti, parti
            elif induttiva and funzione.sospese is not None:
                self.figli.append((nodo.valore, percorso, argomenti, tuple(parti.values())))
            if chiave is not None:
                self.composti[chiave] = parti
            return parti[nodo.valore]
        finally:
            self.nomi = ambiente

    def ripresa(self, nodo, percorso):
        """Confronta il passo emesso con la chiamata del corpo originario."""
        if nodo.valore not in self.induzione or self.passo_ricorsivo is None:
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

    def misura_iniziale(self, funzione, percorso="true"):
        """Solo la radice calcola davvero la misura per scegliere la riserva."""
        misura, _ = self.traduci(funzione.misura, percorso)
        self.sicurezza(f"Superamento dei 64 bit nella misura iniziale di {funzione.nome}")
        return misura

    def visita_composta(self, funzione):
        """La guardia esterna separa il ramo privo di visite dal resto del corpo.

        Se anche la decisione richiede un figlio, la guardia esterna è falsa.
        La decisione originale resta nel passo e può leggere solo visite già provate.
        """
        corpi = (funzione.corpo, *funzione.componenti)
        guardia = funzione.sospese.guardia
        if any(c.op != "se" or len(c.argomenti) != 3 or c.argomenti[0] != guardia for c in corpi):
            raise ErroreProva("Guardia incoerente con le componenti del risultato ricorsivo.")
        if any(n for c in corpi for n in _richiami(c.argomenti[1])):
            raise ErroreProva("Il caso base composto non può chiamare altre funzioni.")
        piano = funzione.sospese
        try:
            visite = _percorsi_composti(tuple(c.argomenti[2] for c in corpi))
        except Errore as causa:
            raise ErroreProva(f"Percorso composto incoerente: {causa}") from causa
        if not visite or tuple(visite) != piano.origini:
            raise ErroreProva("Origini incoerenti nel passo composto.")
        campi = {nome: f for f in self.induzione.values() for nome in f.proiezioni}
        terminale, _ = self.traduci(guardia)
        ramo = f"(not {terminale})"
        parola = 0
        for indice, (origine, (prima, condizione)) in enumerate(visite.items()):
            figlio = campi.get(prima.valore)
            if figlio is None or figlio.nome != piano.destinazioni[indice]:
                raise ErroreProva(f"Destinazione alterata nella chiamata sospesa {indice + 1}.")
            percorso = self.percorso_visita(condizione, ramo)
            self.chiamata(replace(prima, valore=figlio.nome), percorso, (piano, indice, ramo))
            # I rami saltati lasciano una parola nulla per ogni campo.
            # Solo i richiami successivi possono leggere queste posizioni.
            _, parti = self.visite[origine]
            for valore, tipo in parti.values():
                parola += 1
                if condizione is not None:
                    zero = "false" if tipo == "Bool" else "0"
                    valore = f"(ite {percorso} {valore} {zero})"
                self.nomi[f"figlio{parola}$"] = valore, tipo
        for fase, rischio in funzione.capienza:
            if fase == "corpo":
                for nodo in _richiami(rischio):
                    if (nodo.riga, nodo.colonna) not in self.visite:
                        raise ErroreProva("Richiamo di capienza assente dal passo composto.")

    def percorso_visita(self, condizione, ramo):
        if condizione is None:
            return ramo
        attiva, _ = self.traduci(condizione, ramo)
        return f"(and {ramo} {attiva})"

    def confronta_visita(self, percorso, argomenti, piano, indice, ramo):
        """Provare la visita prima che il suo contratto diventi un'ipotesi."""
        condizione = piano.condizioni[indice] if piano.condizioni else None
        attiva = self.percorso_visita(condizione, ramo)
        dati = [self.traduci(a, attiva) for a in piano.argomenti[indice]]
        if self.rischi:
            self.sicurezza(f"Superamento dei 64 bit nella chiamata sospesa {indice + 1}")
        uguali = " ".join(f"(= {x} {y})" for (x, _), (y, _) in zip(dati, argomenti))
        self.verifica(
            f"(or (xor {attiva} {percorso}) (and {attiva} (not (and {uguali}))))",
            f"La chiamata sospesa {indice + 1} cambia la guardia o il parametro",
        )

    def riprendi(self, piano):
        """Ogni figlio torna nella propria posizione e con gli stessi argomenti."""
        passi = piano.argomenti or piano.decrementi
        if not piano.passi and (not self.figli or not len(self.figli) == len(passi) == len(piano.destinazioni)):
            raise ErroreProva("Il numero di riprese non corrisponde al corpo.")
        guardia, _ = self.traduci(piano.guardia)
        ramo = f"(not {guardia})"
        basi = [self.traduci(n, guardia) for n in piano.basi or (piano.base,)]
        coppie = zip(self.figli, passi, piano.destinazioni)
        parola = 0
        for i, ((nome, percorso, argomenti, valori), k, destinazione) in enumerate(coppie, 1):
            if nome != destinazione or (not piano.argomenti and not 1 <= k < 2**63):
                raise ErroreProva(f"Destinazione o decremento alterato nella chiamata sospesa {i}.")
            if piano.argomenti:
                if len(k) != len(argomenti):
                    raise ErroreProva(f"Numero di argomenti alterato nella chiamata sospesa {i}.")
                attesi = [esito for esito, _ in argomenti]
                nuovi = [self.traduci(a, ramo)[0] for a in k]
                uguali = " ".join(f"(= {x} {y})" for x, y in zip(nuovi, attesi))
            else:
                uguali = f"(= {argomenti[0][0]} (- {self.misura} {_intero(k)}))"
            self.verifica(
                f"(or (xor {ramo} {percorso}) (and {ramo} (not (and {uguali}))))",
                f"La chiamata sospesa {i} cambia la guardia o il parametro",
            )
            if piano.secondi:
                # Il secondo argomento appartiene al padre, anche quando il
                # primo argomento è già diminuito e i figli precedenti sono noti.
                nuovo, _ = self.traduci(piano.secondi[i - 1], ramo)
                self.verifica(f"(and {ramo} (not (= {nuovo} {argomenti[1][0]})))",
                              f"La chiamata sospesa {i} cambia il secondo parametro")
            for valore in valori:
                parola += 1
                self.nomi[f"figlio{parola}$"] = valore
        passi = [self.traduci(n, ramo) for n in piano.passi or (piano.passo,)]
        self.sicurezza("Superamento dei 64 bit alla ripresa delle chiamate")
        for i, ((base, _), (passo, _)) in enumerate(zip(basi, passi)):
            esito = self.nomi[f"risultato${i}" if i else "risultato"][0]
            self.verifica(f"(not (= (ite {guardia} {base} {passo}) {esito}))",
                          f"La ripresa delle chiamate cambia il risultato alla parola {i + 1}")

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

    def controlla(self, risolvi=None) -> str:
        testo = "\n".join(self.righe + self.verifiche) + "\n"
        # Le righe di diagnosi rimangono nel piano di ogni funzione.
        domanda = testo
        if risolvi:
            domanda = "\n".join(riga for riga in testo.splitlines() if not riga.startswith(";")) + "\n"
        risposte = (risolvi or _risolvi)(domanda).splitlines()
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


def dimostra_dichiarazione(funzione: Programma, provate: dict[str, Programma]):
    """Prova il nuovo corpo usando i contratti già accettati nella sessione."""
    if funzione.sospese is not None:
        # Un gruppo sospeso deve essere verificato come unità induttiva autonoma.
        dimostra(funzione)
    else:
        _funzione(funzione, provate)


def _funzione(programma: Programma, provate: dict[str, Programma],
              simultanee: Optional[dict[str, Programma]] = None, radice=True, risolvi=None) -> str:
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
        prova.controlla(risolvi)

    # Una precondizione impossibile renderebbe vera qualsiasi promessa.
    # Fissiamo tutti gli ingressi, così anche questa verifica si ripete con unsat.
    esempio = _esempio("\n".join(prova.righe + [f"(assert {dominio})"]), prova.simboli, risolvi)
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
        # La coda e i discendenti usano la misura soltanto per induzione.
        # La riserva privata richiede un calcolo nativo una volta all'ingresso.
        if radice and programma.sospese is not None and programma.sospese.argomenti:
            prova.misura = prova.misura_iniziale(programma)
        else:
            prova.misura, _ = prova.traduci(programma.misura, percorso=None)
        prova.verifica(f"(< {prova.misura} 0)", "Misura ricorsiva negativa all'ingresso")
        # L'induzione è sulla misura comune, non sull'ordine delle funzioni.
        # Per ogni arco si usa il contratto della destinazione soltanto dopo
        # aver verificato il suo dominio e la discesa rispetto al chiamante.
        prova.induzione = simultanee or {programma.nome: programma}
        if programma.sospese is not None and programma.aggregati:
            prova.visita_composta(programma)
    if programma.memoria:
        # Anche una scrittura superata o eliminata richiede la prova sul byte.
        for scelte, formula, tipo, titolo in programma.memoria.vincoli:
            percorso = "true"
            for guardia, verso in scelte:
                test, _ = prova.traduci(guardia, percorso)
                ramo = test if verso else f"(not {test})"
                percorso = f"(and {percorso} {ramo})"
            valore, _ = prova.traduci(formula, percorso)
            prova.sicurezza(f"Superamento dei 64 bit nella chiamata alla riga {formula.riga}")
            if tipo == "logico":
                prova.verifica(f"(and {percorso} (not {valore}))", titolo)
        for scelte, valore in programma.memoria.scritture:
            percorso = "true"
            for guardia, verso in scelte:
                test, _ = prova.traduci(guardia, percorso)
                condizione = test if verso else f"(not {test})"
                percorso = f"(and {percorso} {condizione})"
            dato, _ = prova.traduci(valore, percorso)
            prova.sicurezza(f"Superamento dei 64 bit nella scrittura alla riga {valore.riga}")
            prova.verifica(f"(and {percorso} (not (<= 0 {dato} 255)))",
                           f"Valore fuori dall’intervallo di un byte alla riga {valore.riga}")
        programma.memoria.verifica_valori(prova)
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
    if programma.sospese is not None and programma.sospese.ingresso is None:
        prova.riprendi(programma.sospese)
    formule = prova.controlla(risolvi)
    if programma.memoria:
        from .memoria_locale import piano_memoria
        percorsi = [piano_memoria(traccia) for traccia in programma.memoria.percorsi]
        if programma.memoria.vincoli or any(
            e.op in ("osserva", "modifica") and e.dato is not None
            for t in programma.memoria.percorsi for e in t
        ):
            from .durate import piano_durate
            percorsi.extend(piano_durate(t) for t in programma.memoria.percorsi)
        formule += "(reset)\n" + "(reset)\n".join(percorsi)
    return formule


def _invariante_parole(prova, byte, consuma):
    """Induzione su ogni arco p --lettera--> p·lettera del dizionario.

    Rappresentiamo una sequenza come un intero in base 256 con cifra iniziale
    1, anche per il vuoto. La rappresentazione vive soltanto nella prova.
    Il riscontro indipendente verifica l'unicità di ogni arco entrante.
    """
    prova.righe.extend([
        "(declare-const letti Int)",
        "(declare-const padre Int)",
        "(declare-const lettera Int)",
        "(declare-const nel_padre Bool)",
        "(declare-const nel_figlio Bool)",
        "(define-fun estendi ((p Int) (b Int)) Int (+ (* p 256) b))",
        "(define-fun figlio () Int (estendi padre lettera))",
        f"(define-fun prossimi_byte () Int (ite {consuma} (estendi letti {byte}) letti))",
        f"(define-fun prossimo_figlio () Bool (ite {consuma} "
        f"(and nel_padre (= {byte} lettera)) nel_figlio))",
        "(define-fun arco () Bool (and (>= padre 1) (<= 0 lettera 255)))",
    ])
    prova.verifica(
        "(and arco (not (< 1 figlio)))",
        "Un prefisso non vuoto coincide con lo stato iniziale",
    )
    prova.verifica(
        "(and arco (>= letti 1) (= nel_padre (= letti padre)) (= nel_figlio (= letti figlio)) "
        "(not (and (>= prossimi_byte 1) (= prossimo_figlio (= prossimi_byte figlio)))))",
        "Invariante dei prefissi delle parole violato dal passo o dal rifiuto",
    )


def _invariante_coordinate(prova, ciclo, base, lunghezza):
    """Il prefisso contiene a LF e b teste NFC dopo l'ultimo LF.

    Alla sua fine la posizione è (a + 1, b + 1). Anche i byte che
    separano unità concorrono alla misura. Il passo non legge oltre fine.
    """
    prova.righe.extend([
        "(declare-const cursore Int)",
        "(declare-const classe Int)",
        "(declare-const a Int)",
        "(declare-const b Int)",
        "(declare-const r Int)",
        "(declare-const c Int)",
        "(define-fun posizione ((i Int) (n Int) (k Int) (y Int) (x Int)) Bool "
        "(and (<= 0 n) (<= 0 k) (<= (+ n k) i) (= y (+ 1 n)) (= x (+ 1 k))))",
        "(define-fun lf () Bool (= classe 10))",
        "(define-fun testa () Bool (or (< classe 128) (>= classe 192)))",
        "(define-fun righe_dopo () Int (ite lf (+ a 1) a))",
        "(define-fun colonne_dopo () Int (ite lf 0 (ite testa (+ b 1) b)))",
        f"(define-fun consuma_byte () Bool (and passo_blocco (<= {base} cursore) "
        "(< cursore prossimo) (<= 0 classe 255) (posizione cursore a b r c)))",
        "(define-fun punto () Int (+ (- r 1) (* 65536 (- c 1))))",
    ])
    prova.verifica("(not (posizione 0 0 0 1 1))", "Coordinate iniziali errate")
    prova.verifica(
        f"(and consuma_byte (not (and (<= 0 cursore) (< cursore {lunghezza}) "
        "(<= 0 (- prossimo (+ cursore 1))) (< (- prossimo (+ cursore 1)) (- prossimo cursore)))))",
        "Indice delle coordinate fuori vista o misura non decrescente",
    )
    ambiente = prova.nomi
    nuovi = []
    for nome, simbolo, campo in zip(("riga", "colonna"), ("r", "c"), ciclo.coordinate):
        prova.nomi = {nome: (simbolo, "Int"), "byte": ("classe", "Int")}
        valore, _ = prova.traduci(campo, percorso="consuma_byte")
        prova.sicurezza(f"Superamento dei 64 bit nel calcolo di {nome}")
        nuovi.append(valore)
    prova.nomi = ambiente
    prova.verifica(
        f"(and consuma_byte (not (posizione (+ cursore 1) righe_dopo colonne_dopo {nuovi[0]} {nuovi[1]})))",
        "Invariante delle coordinate violato dal passo",
    )
    prova.verifica(
        f"(and passo_blocco (posizione {base} a b r c) (not (and (<= 1 r 65536) (<= 1 c 65536) "
        "(= (mod punto 65536) (- r 1)) (= (div punto 65536) (- c 1)))))",
        "Coordinate iniziali non rappresentabili nella risposta",
    )
    prova.verifica(
        f"(and (posizione {lunghezza} a b r c) (not (and (<= 1 r 65537) (<= 1 c 65537))))",
        "Coordinate di fine documento fuori intervallo",
    )
    # Per il record composto la seconda parola inizia dopo + o -.
    # Il segno ASCII non è LF né una continuazione. Occupa una colonna.
    cifra = "false"
    if ciclo.parole:
        primo = prova.simboli[1]
        cifra = f"(and (or (= stato 0) (= stato 1)) (or (= {primo} 43) (= {primo} 45)) (> fine (+ {base} 1)))"
        prova.verifica(
            f"(and passo_blocco (posizione {base} a b r c) {cifra} "
            f"(not (and (< {base} 65535) (<= 1 c 65535) "
            "(= (mod (+ punto 65536) 65536) (- r 1)) (= (div (+ punto 65536) 65536) c))))",
            "Posizione della prima cifra errata dopo il segno",
        )
    prova.verifica(
        f"(and passo_blocco (not (<= (+ occupati scritti (* 4 {base}) "
        f"(ite (> scritti 0) 4 0) (ite {cifra} 4 0) 8) "
        f"(+ (* 20 prossimo) 8) (+ (* 20 {lunghezza}) 8) 1310728)))",
        "Risposta con coordinate fuori dalla riserva della pila",
    )


def _ciclo(ciclo, provate: dict[str, Programma], risolvi=None) -> str:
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
        # Il conteggio esclude i quattro byte di intestazione. Solo il
        # profilo con parole premette un codice di segno o di superamento.
        altri = "(ite (= stato 0) 16 0)"
        if ciclo.parole:
            altri = f"(ite (= stato 4) 8 (ite (= stato 1) 8 {altri}))"
        prova.righe.extend([
            "(declare-const occupati Int)",
            "(declare-const fine_precedente Int)",
            "(declare-const fine Int)",
            "(declare-const stato Int)",
            "(define-fun blocco ((i Int) (n Int) (ultimo Int)) Bool "
            "(and (<= 0 n (* 16 i)) (<= 0 ultimo i)))",
            f"(define-fun avanza () Bool (> fine {base}))",
            f"(define-fun prossimo () Int (ite avanza fine (+ {base} 1)))",
            f"(define-fun scritti () Int (ite avanza (ite (= stato 3) 4 {altri}) 0))",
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
        if ciclo.coordinate:
            _invariante_coordinate(prova, ciclo, base, lunghezza)
        if ciclo.parole:
            # Una parola usa una coppia invertita, distinta sia dai nomi
            # (base <= ultimo) sia dal marcatore decimale (65535, 0).
            # La prova copre tutti i 63 codici anche con un lessico più corto.
            prova.righe.extend([
                "(declare-const codice Int)",
                "(define-fun emette_parola () Bool "
                "(and passo_blocco avanza (= stato 3) (<= 1 codice 63)))",
                f"(define-fun parola () Int (ite (< {base} 65472) "
                f"(+ (- 65535 codice) (* {base} 65536)) "
                f"(+ 65535 (* (+ 1 (* (- 65535 {base}) 64) codice) 65536))))",
                "(define-fun basso () Int (mod parola 65536))",
                "(define-fun alto () Int (div parola 65536))",
                "(define-fun base_letta () Int (ite (= basso 65535) "
                "(- 65535 (div (- alto 1) 64)) alto))",
                "(define-fun codice_letto () Int (ite (= basso 65535) "
                "(mod (- alto 1) 64) (- 65535 basso)))",
                # Dopo 65535, lo zero indica una costante e uno un superamento.
                # Le parole in coda usano 2…4096 e i segni 8192…8703.
                "(define-fun marcatore ((c Int)) Int (+ 65535 (* c 65536)))",
                "(define-fun marcatore_segno () Int (marcatore codice))",
                "(define-fun testa_segno () Int (mod marcatore_segno 65536))",
                "(define-fun codice_segno () Int (div marcatore_segno 65536))",
            ])
            prova.verifica(
                "(and emette_parola (not (and (= scritti 4) (<= 0 parola 4294967295) "
                "(> basso alto) (distinct parola 65535) (=> (= basso 65535) (<= 2 alto 4096)))))",
                "Codifica della parola troppo lunga o confusa con un nome o una costante",
            )
            prova.verifica(
                f"(and emette_parola (not (and (= base_letta {base}) (= codice_letto codice))))",
                "Posizione o codice della parola alterati dalla decodifica",
            )
            prova.verifica(
                "(and passo_blocco avanza (= stato 1) (not (and (= scritti 8) (= (marcatore 1) 131071))))",
                "Marcatore del superamento fuori intervallo o di larghezza errata",
            )
            prova.verifica(
                "(and passo_blocco avanza (= stato 4) (<= 8192 codice 8703) "
                "(not (and (= scritti 8) (<= 0 marcatore_segno 4294967295) "
                "(= testa_segno 65535) (> testa_segno codice_segno) "
                "(> codice_segno 4096) (= codice_segno codice))))",
                "Marcatore del segno ambiguo o non decodificabile",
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
    if ciclo.parole:
        _invariante_parole(prova, byte, consuma)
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
    if ciclo.parole:
        # L'automa parte dal prefisso vuoto all'indice iniziale. La risposta
        # usa invece base: per un nome devono delimitare la stessa sequenza.
        stato, _ = prova.nomi["stato"]
        prova.verifica(
            f"(and {uscita} (= {stato} 3) (distinct {inizio[0]} {base}))",
            "La parola inizia dopo la base della scansione",
        )
        # L'intervallo emesso parte dalla base, anche quando il primo byte
        # è stato consumato all'ingresso del ciclo. La classe 192 indica
        # soltanto la testa UTF-8 estranea: le continuazioni restano da saltare.
        valore, _ = prova.nomi["risultato"]
        prova.verifica(
            f"(and {uscita} (= {stato} 4) (not (and (<= 8192 {valore} 8703) "
            f"(= (mod {valore} 256) {primo}) "
            f"(= (- {indice} {base}) (ite (< {valore} 8448) 1 2)) "
            f"(=> (>= {valore} 8448) (or (= {primo} 33) (<= 60 {primo} 62))) "
            f"(=> (= {primo} 192) (= {indice} (+ {base} 1))))))",
            "Codice del segno incoerente con il primo byte o la lunghezza",
        )
    garanzia, _ = prova.traduci(ciclo.garanzia, percorso=None)
    prova.verifica(f"(and {uscita} (not {garanzia}))", "Garanzia violata all'uscita del ciclo")
    return prova.controlla(risolvi)


def _richiami(nodo):
    if nodo.op == "chiamata":
        yield nodo
    for figlio in nodo.argomenti:
        yield from _richiami(figlio)


def _dipendenze(nodo):
    return (n.valore for n in _richiami(nodo))


def _interi(argomenti, parametri) -> bool:
    """Escludi anche richiami nei rami inattivi e risultati dei figli precedenti."""
    nomi = dict.fromkeys(parametri, "intero")
    try:
        return all(_tipo(a, nomi) == "intero" for a in argomenti)
    except Errore:
        return False


def _delega(programma: Programma, ingresso: Programma) -> bool:
    """Ricontrolla la firma e gli argomenti prima di usare il contratto privato."""
    corpo = programma.corpo
    if (programma.misura is not None or not programma.parametri or programma.sequenza
            or programma.aggregati != ingresso.aggregati
            or programma.tipi_uscita != ingresso.tipi_uscita or programma.ritorno != ingresso.ritorno
            or len(corpo.argomenti) != len(ingresso.parametri)
            or not _interi(corpo.argomenti, programma.parametri)):
        return False
    parti = (corpo, *programma.componenti)
    nomi = ingresso.proiezioni or (ingresso.nome,)
    return (len(parti) == len(nomi)
            and all(n.op == "chiamata" and n.valore == nome and n.argomenti == corpo.argomenti
                    and (n.riga, n.colonna) == (corpo.riga, corpo.colonna)
                    for n, nome in zip(parti, nomi)))


def _piano_composto(funzione, figli):
    """Ogni parola mantiene il suo tipo anche nei rami che non la leggono."""
    piano = funzione.sospese
    tipi = funzione.tipi_uscita
    ampiezza = len(tipi)
    attese = tuple(f"{funzione.nome}${i}" if i else funzione.nome for i in range(ampiezza))
    if (ampiezza != 1 + len(funzione.componenti) or len(piano.basi) != ampiezza
            or len(piano.passi) != ampiezza or piano.base != piano.basi[0] or piano.passo != piano.passi[0]
            or funzione.ritorno != tipi[0] or not figli
            or funzione.proiezioni != attese):
        raise ErroreProva(f"Componenti del risultato incoerenti per «{funzione.nome}».")
    if len(piano.origini) != len(figli):
        raise ErroreProva("Origini incoerenti nel passo composto.")
    nomi = dict.fromkeys(funzione.parametri, "intero")
    try:
        if _tipo(piano.guardia, nomi) != "logico":
            raise ErroreProva("La guardia composta deve essere logica.")
        for i, (nodo, tipo) in enumerate(zip(piano.basi, tipi), 1):
            if _tipo(nodo, nomi) != tipo.lower():
                raise ErroreProva(f"Tipo errato nella base alla parola {i}.")
        if piano.condizioni and len(piano.condizioni) != len(figli):
            raise ErroreProva("Il numero di condizioni non corrisponde alle visite.")
        indice = 0
        for i, figlio in enumerate(figli):
            condizione = piano.condizioni[i] if piano.condizioni else None
            if condizione is not None and _tipo(condizione, nomi) != "logico":
                raise ErroreProva(f"Condizione non logica nella visita {i + 1}.")
            if any(_tipo(a, nomi) != "intero" for a in piano.argomenti[i]):
                raise ErroreProva(f"Argomenti sospesi incoerenti nella visita {i + 1}.")
            for tipo in figlio.tipi_uscita:
                indice += 1
                nomi[f"figlio{indice}$"] = tipo.lower()
        for i, (nodo, tipo) in enumerate(zip(piano.passi, tipi), 1):
            if _tipo(nodo, nomi) != tipo.lower():
                raise ErroreProva(f"Tipo errato nel passo alla parola {i}.")
    except Errore as causa:
        raise ErroreProva(f"Ripresa composta incoerente per «{funzione.nome}»: {causa}") from causa


def gruppi_di_prova(programma: Programma):
    """Un gruppo ricorsivo si prova per intero senza anticipare contratti."""
    if programma.sospese is not None:
        piano = programma.sospese
        if piano.ingresso is None:
            pubblica = replace(programma, funzioni=(), sospese=replace(piano, gruppo=()))
            membri = (pubblica, *programma.funzioni)
            if piano.gruppo != (membri if programma.funzioni or programma.aggregati else ()):
                raise ErroreProva("Gruppo ricorsivo incoerente con le funzioni dichiarate.")
        else:
            # Il calcolo dell'argomento e il dominio della prima privata si
            # verificano nel contesto pubblico, fuori dall'ipotesi induttiva.
            membri = programma.funzioni
            if (not membri or piano.gruppo != membri or piano.ingresso != membri[0].nome
                    or replace(piano, gruppo=(), ingresso=None) != membri[0].sospese
                    or not _delega(programma, membri[0])):
                raise ErroreProva("Ingresso incoerente con il gruppo ricorsivo privato.")
        firme = {f.nome: len(f.parametri) for f in membri}
        if len(firme) != len(membri) or (piano.ingresso is not None and programma.nome in firme):
            raise ErroreProva("Nomi duplicati nel gruppo ricorsivo.")
        generale = bool(piano.argomenti)
        if not generale and (len(programma.parametri) > 2 or len(set(firme.values())) != 1):
            raise ErroreProva("Firme diverse o estese richiedono gli argomenti di ogni chiamata sospesa.")
        for f in membri:
            if (f.sospese is None or f.sospese.gruppo or f.sospese.ingresso is not None
                    or f.misura is None or not _interi((f.misura,), f.parametri)
                    or not f.parametri or f.aggregati != programma.aggregati or f.sequenza):
                raise ErroreProva(f"Piano o misura incoerente per «{f.nome}».")
            if f.aggregati:
                if not generale:
                    raise ErroreProva("Il passo composto richiede gli argomenti di ogni figlio.")
            elif f.ritorno != "Intero" or f.sospese.basi or f.sospese.passi or f.sospese.condizioni:
                raise ErroreProva(f"Risultato non scalare per «{f.nome}».")
            if generale:
                figli = f.sospese
                if (figli.decrementi or figli.secondi or not figli.argomenti
                        or len(figli.argomenti) != len(figli.destinazioni)):
                    raise ErroreProva(f"Argomenti sospesi incoerenti per «{f.nome}».")
                # Nel passo composto ogni figlio già tornato amplia i nomi
                # disponibili. _piano_composto controlla i tipi in quell'ordine.
                for dati, nome in zip(figli.argomenti, figli.destinazioni):
                    if len(dati) != firme.get(nome) or (not f.aggregati and not _interi(dati, f.parametri)):
                        raise ErroreProva(f"Argomenti sospesi incoerenti da «{f.nome}» a «{nome}».")
                continue
            arità = len(f.parametri)
            if (arità > 2 or f.sospese.argomenti or f.misura.op != "nome"
                    or f.misura.valore != f.parametri[0]):
                raise ErroreProva(f"Piano o misura incoerente per «{f.nome}».")
            attesi = len(f.sospese.decrementi) if arità == 2 else 0
            if len(f.sospese.secondi) != attesi or not _interi(f.sospese.secondi, f.parametri):
                raise ErroreProva(f"Secondi argomenti incoerenti per «{f.nome}».")
        # Parametri del padre, fase e risultati dei figli già tornati.
        # I massimi di parametri e figli possono appartenere a padri diversi.
        if programma.aggregati:
            per_nome = {f.nome: f for f in membri}
            cornice = 0
            for f in membri:
                figli = tuple(per_nome[nome] for nome in f.sospese.destinazioni)
                _piano_composto(f, figli)
                cornice = max(cornice, _cornice_composta(f, figli))
        else:
            parole = max(len(f.parametri) + len(f.sospese.destinazioni) for f in membri)
            cornice = 16 * max(2, (parole + 1) // 2)
        if any(f.sospese.cornice != cornice for f in membri):
            raise ErroreProva("Cornice incoerente con la ripresa più ampia del gruppo.")
        if piano.ingresso is None:
            yield [programma, *programma.funzioni]
        else:
            yield list(membri)
            yield [programma]
        return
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


def dimostra(programma: Programma, *, nucleo=False, eseguibile=False) -> str:
    """Un solo Z3 per nucleo o per ingresso nativo senza funzioni ausiliarie."""
    if nucleo:
        with _sessione_z3() as risolvi:
            return _dimostra(programma, risolvi)
    return _dimostra(programma, None, eseguibile=eseguibile)


def _dimostra(programma, sessione, *, eseguibile=False):
    """Ogni funzione ha un contesto SMT-LIB autonomo, in ordine di dipendenza."""
    if programma.catena is not None:
        return programma.catena.dimostra()
    ciclo = programma.ciclo
    if not programma.funzioni and ciclo is None and programma.sospese is None:
        if eseguibile and sessione is None:
            with _sessione_nativa() as invia:
                return _funzione(programma, {}, risolvi=invia)
        return _funzione(programma, {}, risolvi=sessione)

    funzioni = (*programma.funzioni, programma)
    provate = {}
    formule = {}
    risolvi = sessione or _domande_comuni()
    verifica_ciclo = None
    # Il canale del nucleo ammette una domanda alla volta. Le funzioni
    # del sorgente usano invece più processi, in ordine di dipendenza.
    with ThreadPoolExecutor(max_workers=1 if sessione else processi_disponibili()) as gruppo:
        for pronte in gruppi_di_prova(programma):
            # Ricomponi il valore prima della prova. Nessuna ipotesi su
            # un campo può precedere la verifica del contratto congiunto.
            per_nome = {f.nome: f for f in pronte}
            intere = []
            for f in pronte:
                if f.proiezioni and f.sospese is None:
                    if f.nome != f.proiezioni[0]:
                        continue
                    f = replace(f, componenti=tuple(per_nome[n].corpo for n in f.proiezioni[1:]))
                intere.append(f)
            simultanee = per_nome if programma.sospese is not None and not provate else None
            # Ogni lavoratore riceve la memoria di prova della sessione corrente.
            lavori = [gruppo.submit(copy_context().run, _funzione, f, provate, simultanee,
                                    f is programma, risolvi) for f in intere]
            # Il ciclo può usare solo funzioni private. Quando sono tutte
            # provate, può essere controllato insieme all’ingresso pubblico.
            if ciclo is not None and len(provate) == len(programma.funzioni):
                verifica_ciclo = gruppo.submit(copy_context().run, _ciclo, ciclo, provate.copy(), sessione)
            for funzione, lavoro in zip(intere, lavori):
                try:
                    formule[funzione.nome] = lavoro.result()
                except ErroreProva as errore:
                    if funzione is programma:
                        raise
                    raise ErroreProva(f"Funzione {funzione.nome}: {errore}") from errore
            provate.update((f.nome, f) for f in pronte)
        if ciclo is not None and verifica_ciclo is None:
            verifica_ciclo = gruppo.submit(copy_context().run, _ciclo, ciclo, provate, sessione)
    contesti = [formule[f.nome] for f in funzioni if f.nome in formule]
    if verifica_ciclo is not None:
        contesti.append(verifica_ciclo.result())
    return "(reset)\n".join(contesti)

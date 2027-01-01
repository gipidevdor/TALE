# SPDX-License-Identifier: Apache-2.0
"""Induzione sulle due componenti proprie di una variante binaria."""

from dataclasses import dataclass, replace
from typing import Optional

from .modello import Nodo, Programma, _errore, _tipo
from .specializza import _nodo, _unisci

MASSIMO_NODI = (1 << 59) - 2  # 16 byte per cella, inclusa la prima foglia.
_NODI = "nodi$"
_DATI = "dato$"
_FIGLI = ("sinistro$", "destro$")
_MISURE = ("quanti_s$", "quanti_d$")


@dataclass(frozen=True)
class Albero:
    requisito: Nodo
    garanzie: tuple
    lemmi: tuple
    base: Nodo
    passo: Nodo
    con_dato: bool
    con_foglia: bool
    misura: Optional[Nodo]

    def dimostra(self):
        """La garanzia dei figli è disponibile solo dopo le prove di discesa."""
        from .dimostra import _Traduzione, _esempio, _intero, ErroreProva

        prova = _Traduzione((_NODI, *_MISURE, *_FIGLI, _DATI), {})
        n = prova.nomi[_NODI][0]
        s, d = (prova.nomi[m][0] for m in _MISURE)
        pieno = f"(> {n} 0)"
        prova.assumi(f"(<= 0 {n} {MASSIMO_NODI})")
        dominio, _ = prova.traduci(self.requisito)
        prova.sicurezza("Superamento dei 64 bit nella precondizione")
        esempio = _esempio("\n".join(prova.righe + prova.ipotesi + [f"(assert {dominio})"]), prova.simboli)
        if esempio is None:
            raise ErroreProva("Nessun albero soddisfa la precondizione.")
        dati = " ".join(f"(= {x} {_intero(v)})" for x, v in zip(prova.simboli, esempio))
        prova.verifica(f"(and {dati} (not {dominio}))", "Testimone del dominio")
        prova.assumi(dominio)
        if self.misura is not None:
            misura_padre, _ = prova.traduci(self.misura, None)
            prova.verifica(f"(< {misura_padre} 0)", "Misura negativa all'ingresso")
        prova.assumi(f"(and (>= {s} 0) (>= {d} 0) (=> {pieno} (= {n} (+ 1 {s} {d}))))")
        vuoto = f"(= {n} 0)"
        base, _ = prova.traduci(self.base, vuoto)
        prova.sicurezza("Superamento dei 64 bit nel caso terminale")
        iniziali = prova.nomi.copy()
        for lato, misura, esito in zip(("sinistro", "destro"), _MISURE, _FIGLI):
            k, _ = iniziali[misura]
            prova.verifica(f"(and {pieno} (not (and (<= 0 {k}) (< {k} {n}))))",
                           f"Misura non decrescente nel figlio {lato}")
            prova.nomi = {_NODI: iniziali[misura]}
            if self.misura is not None:
                misura_figlio, _ = prova.traduci(self.misura, None)
                prova.verifica(f"(and {pieno} (or (< {misura_figlio} 0) (>= {misura_figlio} {misura_padre})))",
                               f"Misura dichiarata non decrescente o negativa nel figlio {lato}")
            ammesso, _ = prova.traduci(self.requisito, pieno)
            prova.sicurezza(f"Superamento dei 64 bit nel requisito del figlio {lato}")
            prova.verifica(f"(and {pieno} (not {ammesso}))", f"Precondizione violata sul figlio {lato}")
            prova.nomi["risultato"] = iniziali[esito]
            for garanzia in self.garanzie:
                ipotesi, _ = prova.traduci(garanzia, None)
                prova.assumi(f"(=> {pieno} {ipotesi})")

        prova.nomi = iniziali
        passo, _ = prova.traduci(self.passo, pieno)
        prova.sicurezza("Superamento dei 64 bit dopo le chiamate sui figli")
        prova.nomi["risultato"] = f"(ite {vuoto} {base} {passo})", "Int"
        for lemma in self.lemmi:
            tesi, _ = prova.traduci(lemma, None)
            prova.verifica(f"(not {tesi})", f"Passo di prova falso alla riga {lemma.riga}")
            prova.assumi(tesi)
        for garanzia in self.garanzie:
            tesi, _ = prova.traduci(garanzia, None)
            prova.verifica(f"(not {tesi})", f"Garanzia violata alla riga {garanzia.riga}")
        return prova.controlla()

    def interpreta(self, parole, intero, valuta):
        """Riduci in ordine postfisso. La pila contiene soltanto sottoalberi interi."""
        totale = intero(next(parole, b""))
        if not 0 <= totale <= MASSIMO_NODI or not valuta(self.requisito, {_NODI: totale}, {}):
            raise ValueError("Controlla il numero dei nodi e la precondizione.")
        pila = []
        restanti = totale
        for parola in parole:
            caso = intero(parola)
            if caso == 0 and len(pila) <= totale:
                nomi = {_NODI: 0}
                if self.con_foglia:
                    nomi[_DATI] = intero(next(parole, b""))
                pila.append((valuta(self.base, nomi, {}), 0))
            elif caso == 1 and restanti and len(pila) >= 2:
                destro, d = pila.pop()
                sinistro, s = pila.pop()
                nomi = dict(zip((*_FIGLI, *_MISURE), (sinistro, destro, s, d)))
                nomi[_NODI] = 1 + s + d
                if self.con_dato:
                    nomi[_DATI] = intero(next(parole, b""))
                pila.append((valuta(self.passo, nomi, {}), nomi[_NODI]))
                restanti -= 1
            else:
                raise ValueError("Indice di caso o numero di figli incoerente.")
        if restanti or len(pila) != 1:
            raise ValueError("Serve un solo albero completo.")
        return pila[0][0]


def albero(lettore, tipi, firme):
    """Specializza Vuoto | Nodo(Ramo), con due figli del medesimo tipo."""
    if len(tipi) != 2 or len(firme) != 1:
        return
    firma, = firme.values()
    if not firma.parametri:
        return
    dati, tipo = firma.parametri[0]
    variante = tipi.get(tipo.partition("[")[0])
    if (not variante or variante.forma != "variante" or variante.profondità
            or len(variante.membri) != 2):
        return
    (fine, assente), (nodo, contenuto) = variante.membri
    struttura = tipi.get(contenuto.partition("[")[0])
    if not struttura or struttura.forma != "struttura":
        return
    if sum(t.partition("[")[0] == variante.nome.testo for _, t in struttura.membri) != 2:
        return

    from .composti import Modulo, Istanza
    modulo = Modulo(lettore, tipi, firme, espandi=False)
    origine = firma.nome
    if (not firma.pubblica or firma.generico or len(firma.parametri) != 1
            or firma.ritorno != "Intero"):
        _errore(origine, "serve una funzione pubblica da un albero a un Intero.")
    for nome in (dati, *firme, *tipi, "nodi"):
        if nome in lettore.costanti or nome in lettore.predicati:
            _errore(origine, f"«{nome}» è già in uso.")
    if dati in (*firme, *tipi, "nodi", "risultato") or origine.testo == "nodi":
        _errore(origine, "nome ambiguo nella firma della funzione ricorsiva.")
    istanza = Istanza(modulo, firma, {})
    concreto = istanza.parametri[dati]
    casi_concreti = modulo.catalogo.membri(concreto)
    if casi_concreti[fine] not in ("", "Intero"):
        _errore(origine, "il primo caso può essere vuoto o portare un Intero.")
    campi = modulo.catalogo.membri(casi_concreti[nodo])
    figli = tuple(k for k, t in campi.items() if t == concreto)
    extra = [k for k in campi if k not in figli]
    if len(figli) != 2 or len(extra) > 1 or any(campi[k] != "Intero" for k in extra):
        _errore(origine, "il ramo richiede due figli dello stesso tipo e un eventuale valore Intero.")

    corpo = istanza.albero(firma.corpo)
    soggetto, *rami = corpo.argomenti or (corpo,)
    if corpo.op != "esamina" or soggetto.op != "nome" or soggetto.valore != dati:
        _errore(corpo, "il corpo deve esaminare l’albero.")
    casi = dict(zip(corpo.valore, rami))
    dati_base = [(nome, legame) for nome, legame in casi if nome == fine]
    if len(dati_base) != 1 or bool(dati_base[0][1]) != bool(assente):
        _errore(corpo, "il caso terminale deve corrispondere al primo caso della variante.")
    _, foglia = dati_base[0]
    base = casi.pop(dati_base[0])
    if base is None or len(casi) != 1:
        _errore(corpo, "servono il caso terminale e il caso ricorsivo.")
    ((caso, legame), passo), = casi.items()
    if caso != nodo or not legame:
        _errore(corpo, f"serve un legame per il caso «{nodo}».")

    def campo(x):
        if x.op == "campo":
            padre, = x.argomenti
            if padre.op == "vincolo" and padre.valore == legame:
                return x.valore

    def scalare(x, nel_passo=False, nella_base=False):
        if nella_base and foglia and x.op == "vincolo" and x.valore == foglia:
            return _nodo(x, "nome", valore=_DATI)
        if x.op == "chiamata" and len(x.argomenti) == 1:
            soggetto, = x.argomenti
            if x.valore == "nodi" and soggetto.op == "nome" and soggetto.valore == dati:
                return _nodo(x, "nome", valore=_NODI)
            if nel_passo and campo(soggetto) in figli:
                indice = figli.index(campo(soggetto))
                if x.valore == origine.testo:
                    return _nodo(x, "nome", valore=_FIGLI[indice])
                if x.valore == "nodi":
                    return _nodo(x, "nome", valore=_MISURE[indice])
        if nel_passo and campo(x) in extra:
            return _nodo(x, "nome", valore=_DATI)
        if x.op in ("chiamata", "istanza", "campo", "vincolo", "esamina", "struttura", "variante"):
            _errore(x, "la misura deve diminuire. Chiama la funzione soltanto su un figlio diretto.")
        return replace(x, argomenti=tuple(scalare(a, nel_passo, nella_base) for a in x.argomenti))

    def clausole(blocchi):
        return tuple(scalare(istanza.albero(b)) for b in blocchi)

    requisito = _unisci(origine, clausole(firma.richiede), lettore.riduci)
    garanzie = clausole(firma.garantisce)
    lemmi = clausole(firma.passi)
    base = scalare(base, nella_base=True)
    passo = scalare(passo, True)
    ambiente = dict.fromkeys((_NODI, *_FIGLI, *_MISURE, _DATI), "intero")
    if _tipo(passo, ambiente) != "intero":
        _errore(passo, "il ramo ricorsivo deve restituire un intero.")
    misura = scalare(istanza.albero(firma.misura)) if firma.misura else None
    if misura is not None and _tipo(misura, {_NODI: "intero"}) != "intero":
        _errore(misura, "«diminuisce» richiede una misura intera.")
    piano = Albero(requisito, garanzie, lemmi, base, passo, bool(extra), bool(foglia), misura)
    parametri = (_NODI, _DATI) if foglia else (_NODI,)
    return origine, Programma(origine.testo, parametri, requisito, garanzie, base, lemmi, catena=piano)

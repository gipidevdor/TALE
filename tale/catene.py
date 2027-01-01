# SPDX-License-Identifier: Apache-2.0
"""Ricorsione strutturale su una variante lineare letta una sola volta."""

from dataclasses import dataclass, replace
from typing import Optional

from .modello import Nodo, Programma, _errore, _tipo
from .specializza import _nodo, _unisci

_LUNGHEZZA = "lunghezza$"
_TESTA = "testa$"


@dataclass(frozen=True)
class Catena:
    parametri: tuple
    requisito: Nodo
    garanzie: tuple
    passi: tuple
    base: Nodo
    passo: Optional[Nodo]
    con_testa: bool
    misura: Optional[Nodo]

    def dimostra(self):
        from .dimostra import _Traduzione, _esempio, _intero, ErroreProva

        prova = _Traduzione((*self.parametri, _TESTA, "risultato"), {})
        n = prova.nomi[_LUNGHEZZA][0]
        prova.assumi(f"(>= {n} 0)")
        dominio, _ = prova.traduci(self.requisito)
        prova.sicurezza("Superamento dei 64 bit nella precondizione")
        esempio = _esempio("\n".join(prova.righe + prova.ipotesi + [f"(assert {dominio})"]), prova.simboli)
        if esempio is None:
            raise ErroreProva("Nessun valore di ingresso soddisfa la precondizione.")
        dati = " ".join(f"(= {s} {_intero(v)})" for s, v in zip(prova.simboli, esempio))
        prova.verifica(f"(and {dati} (not {dominio}))", "Testimone del dominio")
        prova.assumi(dominio)
        if self.misura is not None:
            prima, _ = prova.traduci(self.misura, None)
            prova.verifica(f"(< {prima} 0)", "Misura negativa all'ingresso")
        vuota = f"(= {n} 0)"
        piena = f"(> {n} 0)"
        base, _ = prova.traduci(self.base, vuota)
        nuovo = prova.traduci(self.passo, piena) if self.passo else None
        prova.sicurezza("Superamento dei 64 bit nella base o nel passo")

        # Prima di usare l'ipotesi induttiva dimostra l'accessibilità della
        # testa, la discesa strutturale e l'intero dominio della coda.
        # L'indice di consumo è matematico. Il codice conserva soltanto
        # il residuo in x24 e non calcola un indirizzo a partire da esso.
        prova.righe.extend((
            "(declare-const totale Int)",
            f"(define-fun letti () Int (- totale {n}))",
            f"(define-fun residui () Int (- {n} 1))",
        ))
        prova.assumi(f"(<= {n} totale 9223372036854775807)")
        prova.verifica(f"(and {piena} (not (and (<= 0 letti) (< letti totale) "
                       "(= (+ letti 1 residui) totale))))",
                       "Accesso alla testa fuori dalla lista")
        prova.verifica(f"(and {piena} (not (and (entro64 residui) (<= 0 residui) (< residui {n}))))",
                       "Misura non decrescente")
        iniziali = prova.nomi.copy()
        prova.nomi[_LUNGHEZZA] = "residui", "Int"
        if nuovo is not None:
            prova.nomi[self.parametri[1]] = nuovo
        if self.misura is not None:
            dopo, _ = prova.traduci(self.misura, None)
            prova.verifica(f"(and {piena} (or (< {dopo} 0) (>= {dopo} {prima})))",
                           "Misura dichiarata non decrescente o negativa sulla coda")
        ammessa, _ = prova.traduci(self.requisito, piena)
        prova.sicurezza("Superamento dei 64 bit nella precondizione sulla coda")
        prova.verifica(f"(and {piena} (not {ammessa}))", "Precondizione violata sulla coda")
        for garanzia in self.garanzie:
            ipotesi, _ = prova.traduci(garanzia, None)
            prova.assumi(f"(=> {piena} {ipotesi})")

        prova.nomi = iniziali
        prova.nomi["risultato"] = f"(ite {vuota} {base} {iniziali['risultato'][0]})", "Int"
        for passo in self.passi:
            lemma, _ = prova.traduci(passo, None)
            prova.verifica(f"(not {lemma})", f"Passo di prova falso alla riga {passo.riga}")
            prova.assumi(lemma)
        for garanzia in self.garanzie:
            tesi, _ = prova.traduci(garanzia, None)
            prova.verifica(f"(not {tesi})", f"Garanzia violata alla riga {garanzia.riga}")
        return prova.controlla()


def catena(lettore, tipi, firme):
    """Riconosci lo schema nominale Fine | Nodo({testa: Intero, coda: Lista})."""
    if len(tipi) not in (1, 2) or len(firme) != 1:
        return
    firma, = firme.values()
    origine = firma.nome
    if not firma.parametri:
        return
    dati, tipo = firma.parametri[0]
    lista = tipi.get(tipo.partition("[")[0])
    if not lista or lista.forma != "variante" or lista.profondità or len(lista.membri) != 2:
        return
    (fine, assente), (nodo, contenuto) = lista.membri
    if assente or not contenuto:
        return
    diretto = contenuto.partition("[")[0] == lista.nome.testo
    if diretto:
        if len(tipi) != 1:
            return
    else:
        struttura = tipi.get(contenuto.partition("[")[0])
        if not struttura or struttura.forma != "struttura" or len(struttura.membri) != 2:
            return
        if not any(t.partition("[")[0] == lista.nome.testo for _, t in struttura.membri):
            return
    from .composti import Modulo, Istanza
    modulo = Modulo(lettore, tipi, firme, espandi=False)
    catalogo = modulo.catalogo
    concreto = catalogo.tipo(tipo, {}, origine)
    testa = coda = None
    if not diretto:
        campi = catalogo.membri(catalogo.membri(concreto)[nodo])
        if sorted(campi.values()) != sorted(["Intero", concreto]):
            _errore(origine, "la struttura del nodo richiede un Intero e una coda dello stesso tipo.")
        testa = next(k for k, t in campi.items() if t == "Intero")
        coda = next(k for k, t in campi.items() if t == concreto)
    if (not firma.pubblica or firma.generico or firma.ritorno != "Intero"
            or any(t != "Intero" for _, t in firma.parametri[1:])):
        _errore(origine, "serve una funzione pubblica sulla lista con accumulatore Intero facoltativo e risultato Intero.")
    nomi = dict(firma.parametri)
    for nome in (*nomi, *firme, *tipi, "lunghezza"):
        if nome in lettore.costanti or nome in lettore.predicati:
            _errore(origine, f"«{nome}» è già in uso.")
    if set(nomi) & (set(tipi) | set(firme) | {"risultato", "lunghezza"}) or origine.testo == "lunghezza":
        _errore(origine, "nome ambiguo nella firma della funzione ricorsiva.")
    parametri = (_LUNGHEZZA, *tuple(nomi)[1:])
    # Riusa il lettore delle espressioni composte, inclusi legami e predicati.
    istanza = Istanza(modulo, firma, {})

    def scalare(x, legame=None):
        if x.op == "chiamata" and x.valore == "lunghezza" and len(x.argomenti) == 1:
            soggetto, = x.argomenti
            if soggetto.op == "nome" and soggetto.valore == dati:
                return _nodo(x, "nome", valore=_LUNGHEZZA)
        if x.op == "campo" and legame and x.valore == testa and vincolo(x.argomenti[0], legame):
            return _nodo(x, "nome", valore=_TESTA)
        if x.op in ("chiamata", "istanza", "campo", "vincolo", "esamina", "struttura", "variante"):
            _errore(x, "qui serve un valore scalare. La coda si può solo trasferire alla chiamata finale.")
        return replace(x, argomenti=tuple(scalare(a, legame) for a in x.argomenti))

    def vincolo(x, nome):
        return x.op == "vincolo" and x.valore == nome

    def clausole(blocchi):
        return tuple(scalare(istanza.albero(b)) for b in blocchi)

    requisito = _unisci(origine, clausole(firma.richiede), lettore.riduci)
    garanzie = clausole(firma.garantisce)
    passi = clausole(firma.passi)
    corpo = istanza.albero(firma.corpo)
    soggetto, *rami = corpo.argomenti or (corpo,)
    if corpo.op != "esamina" or soggetto.op != "nome" or soggetto.valore != dati:
        _errore(corpo, "la funzione ricorsiva deve esaminare la lista.")
    casi = dict(zip(corpo.valore, rami))
    base = casi.pop((fine, ""), None)
    if base is None or len(casi) != 1:
        _errore(corpo, "servono il caso terminale e il caso ricorsivo.")
    ((caso, legame), chiamata), = casi.items()
    if caso != nodo or not legame:
        _errore(corpo, f"serve un legame per il caso «{nodo}».")
    if (chiamata.op != "chiamata" or chiamata.valore != origine.testo
            or len(chiamata.argomenti) != len(nomi)):
        _errore(chiamata, "attendo una chiamata ricorsiva in coda con la stessa firma.")
    figlio = chiamata.argomenti[0]
    if diretto:
        decresce = vincolo(figlio, legame)
    else:
        decresce = (figlio.op == "campo" and figlio.valore == coda
                    and vincolo(figlio.argomenti[0], legame))
    if not decresce:
        _errore(figlio, "la misura non diminuisce: passa la coda del nodo corrente.")
    passo = None
    if len(nomi) == 2:
        passo = scalare(chiamata.argomenti[1], legame)
        if _tipo(passo, dict.fromkeys((*parametri, _TESTA), "intero")) != "intero":
            _errore(passo, "l'accumulatore richiede un intero.")
    base = scalare(base)
    misura = scalare(istanza.albero(firma.misura)) if firma.misura else None
    if misura is not None and _tipo(misura, dict.fromkeys(parametri, "intero")) != "intero":
        _errore(misura, "«diminuisce» richiede una misura intera.")
    piano = Catena(parametri, requisito, garanzie, passi, base, passo, not diretto, misura)
    return origine, Programma(origine.testo, parametri, requisito, garanzie, base, passi, catena=piano)

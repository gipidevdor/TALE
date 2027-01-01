# SPDX-License-Identifier: Apache-2.0
"""Ricontrolla derivazioni aritmetiche, di ordine, di intervallo e di chiamata senza Z3."""

import argparse
from operator import add, eq, ge, gt, le, lt, mul, sub
from pathlib import Path
import sys
from typing import NamedTuple

from .modello import Programma, leggi


_INTERO = (-(1 << 63), (1 << 63) - 1)


def _intervallo(minimo, massimo):
    if not _INTERO[0] <= minimo <= massimo <= _INTERO[1]:
        raise ValueError(f"Intervallo [{minimo}, {massimo}] fuori dai 64 bit.")
    return minimo, massimo


def _dominio(requisito, parametro):
    # I confronti con due costanti rappresentabili sono sicuri anche
    # prima di assumere il requisito, su tutto il dominio di Intero.
    if requisito.op != "e":
        raise ValueError("Servono i due estremi inclusi del parametro.")
    estremi = []
    for confronto, operatore in zip(requisito.argomenti, (">=", "<=")):
        if confronto.op != operatore:
            raise ValueError(f"Atteso il confronto {operatore} sul parametro.")
        nome, limite = confronto.argomenti
        if nome.op != "nome" or nome.valore != parametro or limite.op != "numero":
            raise ValueError("Ogni estremo deve confrontare il parametro con una costante.")
        estremi.append(limite.valore)
    return _intervallo(*estremi)


def _limiti(op, sinistra, destra):
    """Estremi matematici. Solo nel corpo ogni passo deve anche entrare in Intero."""
    a, b = sinistra
    c, d = destra
    if op == "+":
        return a + c, b + d
    if op == "-":
        return a - d, b - c
    prodotti = (a * c, a * d, b * c, b * d)
    return min(prodotti), max(prodotti)


class _Valore(NamedTuple):
    """Il testo identifica il passo, gli estremi e la forma normale lo giustificano."""
    testo: str
    estremi: tuple[int, int]
    forma: dict[tuple[str, ...], int]


def _simbolo(nome, estremi):
    a, b = estremi
    if a == b:
        return _Valore(nome, estremi, {(): a} if a else {})
    return _Valore(nome, estremi, {(nome,): 1})


def _combina(op, sinistra, destra):
    """Un monomio è la tupla ordinata dei nomi. La tupla vuota indica 1."""
    termini = {}
    if op in ("+", "-"):
        termini.update(sinistra)
        for termine, coefficiente in destra.items():
            valore = coefficiente if op == "+" else -coefficiente
            termini[termine] = termini.get(termine, 0) + valore
    else:
        for i, a in sinistra.items():
            for j, b in destra.items():
                termine = tuple(sorted(i + j))
                termini[termine] = termini.get(termine, 0) + a * b
    forma = {termine: n for termine, n in termini.items() if n}
    if any(len(termine) > 2 for termine in forma):
        raise ValueError("Il prodotto supera il secondo grado.")
    return forma


def _espressione(nodo, ambiente, esigi=None, chiama=None):
    """Solo i passi nel corpo devono rientrare in Intero. Le formule usano ℤ."""
    if nodo.op == "numero":
        n = nodo.valore
        return _simbolo(str(n), (n, n))
    if nodo.op == "nome":
        if nodo.valore not in ambiente:
            raise ValueError("Il valore promesso deve dipendere solo dal parametro e dalle costanti.")
        return ambiente[nodo.valore]
    if nodo.op == "chiamata" and chiama is not None:
        argomenti = [_espressione(a, ambiente, esigi, chiama) for a in nodo.argomenti]
        return chiama(nodo, argomenti)
    if nodo.op not in ("+", "-", "*"):
        raise ValueError(f"Operazione fuori profilo alla riga {nodo.riga}: {nodo.op}.")
    sinistra, destra = nodo.argomenti
    sx = _espressione(sinistra, ambiente, esigi, chiama)
    dx = _espressione(destra, ambiente, esigi, chiama)
    testo = f"{sx.testo} {dx.testo} {nodo.op}"
    estremi = _limiti(nodo.op, sx.estremi, dx.estremi)
    if esigi is not None:
        _intervallo(*estremi)
        passo = f"calcolo {testo} : {estremi[0]} {estremi[1]}"
        # La stessa forma normale dà lo stesso valore su ciascun ingresso.
        # Due intervalli uguali da soli non giustificano questa conclusione.
        if nodo.op == "*" and sx.forma == dx.forma and estremi[0] < 0:
            if esigi(passo, alternativa=f"quadrato {testo} : 0 {estremi[1]}"):
                estremi = (0, estremi[1])
        else:
            esigi(passo)
    return _Valore(testo, estremi, _combina(nodo.op, sx.forma, dx.forma))


def verifica(sorgente: str, prova: str):
    """Ricostruisce i passi dal programma tipato, prima i chiamati e poi il chiamante."""
    programma = leggi(sorgente)
    righe = iter(prova.splitlines())
    profilo = next(righe, None)

    def esigi(attesa, *, alternativa=None):
        riga = next(righe, None)
        if alternativa is not None and riga == alternativa:
            return True
        if riga != attesa:
            scelte = f"«{attesa}»" if alternativa is None else f"«{attesa}» oppure «{alternativa}»"
            raise ValueError(f"Passo mancante o diverso. Atteso {scelte}.")
        return False

    if profilo == "aritmetica 1" and len(programma.parametri) == 1:
        _scalare(programma)
        _aritmetica(programma, righe, esigi)
    elif profilo == "intervalli 1":
        _scalare(programma)
        _raffinamenti(programma, righe, esigi)
    elif profilo == "ordine 1" and len(programma.parametri) == 2:
        _profilo_ordine(programma)
        esigi(f"funzione {programma.nome} {' '.join(programma.parametri)}")
        _testimone(righe, _INTERO, _INTERO)
        for passo in _passi_ordine(programma):
            esigi(passo)
    elif profilo == "chiamata 1":
        _chiamata(programma, righe, esigi)
    elif profilo == "chiamata 2":
        _annidate(programma, righe, esigi)
    else:
        raise ValueError("Profilo sconosciuto o incompatibile con la firma.")
    if next(righe, None) is not None:
        raise ValueError("La derivazione contiene passi in più.")
    return programma.nome


def _scalare(programma, funzioni=()):
    # Accetta solo i campi coperti dalle regole di questo profilo.
    scalare = Programma(programma.nome, programma.parametri, programma.richiede,
                        programma.garantisce, programma.corpo, programma.passi, funzioni=funzioni)
    if programma != scalare:
        raise ValueError("Serve una funzione scalare senza cicli o dipendenze aggiuntive.")


def _dato(campo, dominio):
    minimo, massimo = dominio
    cifre = campo.removeprefix("-")
    if len(cifre) > 19 or not cifre.isascii() or not cifre.isdecimal():
        raise ValueError("Il testimone deve essere un intero decimale a 64 bit.")
    valore = int(campo)
    if str(valore) != campo or not minimo <= valore <= massimo:
        raise ValueError("Testimone fuori dominio o in forma non canonica.")
    return valore


def _testimone(righe, *domini):
    campi = next(righe, "").split()
    if len(campi) != len(domini) + 1 or campi[0] != "testimone":
        raise ValueError("Serve un testimone per ogni parametro.")
    return tuple(_dato(campo, dominio) for campo, dominio in zip(campi[1:], domini))


def _raffinamenti(programma, righe, esigi):
    """Ogni riga «somma» prova un’inclusione tramite una combinazione non negativa."""
    esigi(f"funzione {programma.nome} {' '.join(programma.parametri)}")
    domini = (_INTERO,) * len(programma.parametri)
    valori = _testimone(righe, *domini)
    dati = dict(zip(programma.parametri, valori))
    simboli = {nome: _simbolo(nome, _INTERO) for nome in dati}

    def confronti(clausola):
        if clausola.op == "e":
            for parte in clausola.argomenti:
                yield from confronti(parte)
        elif clausola.op in (">=", "<=", "=", ">", "<"):
            yield clausola
        else:
            raise ValueError(f"Confronto fuori profilo alla riga {clausola.riga}.")

    def differenze(op, sx, dx):
        # Ogni forma rappresenta un polinomio maggiore o uguale a zero.
        if op in ("<", "<="):
            sx, dx = dx, sx
        forma = _combina("-", sx, dx)
        if op in ("<", ">"):
            forma = _combina("-", forma, {(): 1})
        yield forma
        if op == "=":
            yield _combina("-", dx, sx)

    ipotesi = []
    for confronto in confronti(programma.richiede):
        if any(n.op not in ("nome", "numero") for n in confronto.argomenti):
            raise ValueError("Nel dominio confronta direttamente parametri e numeri.")
        sx, dx = (_espressione(n, simboli) for n in confronto.argomenti)
        for forma in differenze(confronto.op, sx.forma, dx.forma):
            if forma.get((), 0) + sum(forma.get((x,), 0) * dati[x] for x in dati) < 0:
                raise ValueError("Il testimone viola il dominio dipendente.")
            ipotesi.append(forma)

    def prova(obiettivo):
        campi = next(righe, "").split()
        if len(campi) != len(ipotesi) + 1 or campi[0] != "somma":
            raise ValueError("Serve un peso naturale per ogni ipotesi.")
        resto = obiettivo.copy()
        for campo, premessa in zip(campi[1:], ipotesi):
            peso = _dato(campo, (0, _INTERO[1]))
            for termine, coefficiente in premessa.items():
                resto[termine] = resto.get(termine, 0) - peso * coefficiente
        # Il solo resto ammesso è una costante non negativa.
        if resto.pop((), 0) < 0 or any(resto.values()):
            raise ValueError("La somma non dimostra il limite richiesto.")

    def calcolo(nodo):
        if nodo.op in ("numero", "nome"):
            return _espressione(nodo, simboli)
        if nodo.op not in ("+", "-"):
            raise ValueError(f"Calcolo fuori profilo alla riga {nodo.riga}.")
        sx, dx = map(calcolo, nodo.argomenti)
        forma = _combina(nodo.op, sx.forma, dx.forma)
        testo = f"{sx.testo} {dx.testo} {nodo.op}"
        esigi(f"calcolo {testo}")
        prova(_combina("-", forma, {(): _INTERO[0]}))
        prova(_combina("-", {(): _INTERO[1]}, forma))
        return _Valore(testo, _INTERO, forma)

    corpo = calcolo(programma.corpo)
    esigi(f"corpo {corpo.testo}")
    simboli["risultato"] = corpo._replace(testo="risultato")
    for clausola in (*programma.passi, *programma.garantisce):
        for confronto in confronti(clausola):
            sx, dx = (_espressione(n, simboli) for n in confronto.argomenti)
            esigi(f"tesi {sx.testo} {dx.testo} {confronto.op}")
            for forma in differenze(confronto.op, sx.forma, dx.forma):
                prova(forma)


def _firma(programma, righe, esigi):
    parametro, = programma.parametri
    esigi(f"funzione {programma.nome} {parametro}")
    minimo, massimo = _dominio(programma.richiede, parametro)
    _testimone(righe, (minimo, massimo))
    esigi(f"dominio {minimo} {massimo}")
    return minimo, massimo


def _aritmetica(programma, righe, esigi):
    parametro, = programma.parametri
    minimo, massimo = _firma(programma, righe, esigi)

    ambiente = {parametro: _Valore(parametro, (minimo, massimo), {(parametro,): 1})}
    corpo = _espressione(programma.corpo, ambiente, esigi)
    _clausole(programma, ambiente, corpo, esigi, parametro)
    return minimo, massimo


def _clausole(funzione, ambiente, corpo, esigi, variabile=None):
    esigi(f"corpo {corpo.testo}")
    formule = dict(ambiente, risultato=corpo._replace(testo="risultato"))
    for titolo, clausole in (("lemma", funzione.passi), ("garanzia", funzione.garantisce)):
        for clausola in clausole:
            if titolo == "garanzia" and clausola.op in (">=", "<=", "e"):
                testo = _dimostra_limiti(clausola, corpo.estremi, f"di {funzione.nome}")
                esigi(f"garanzia {testo} : {corpo.estremi[0]} {corpo.estremi[1]}")
                continue
            if clausola.op != "=":
                raise ValueError(f"Serve un’uguaglianza alla riga {clausola.riga}.")
            sx, dx = (_espressione(n, formule) for n in clausola.argomenti)
            if sx.forma != dx.forma:
                motivo = "Garanzia" if titolo == "garanzia" and variabile is None else "Identità"
                raise ValueError(f"{motivo} non dimostrata alla riga {clausola.riga} di {funzione.nome}.")
            passo = f"{titolo} {sx.testo} = {dx.testo}"
            if variabile is not None:
                # I profili originari riportano anche i coefficienti di 1, x, x².
                coefficienti = [sx.forma.get((variabile,) * i, 0) for i in range(3)]
                passo += " : " + " ".join(map(str, coefficienti))
            esigi(passo)


def _vincolo(clausola):
    if clausola.op not in (">=", "<="):
        raise ValueError(f"Serve un limite sul risultato alla riga {clausola.riga}.")
    nome, numero = clausola.argomenti
    if nome.op != "nome" or nome.valore != "risultato" or numero.op != "numero":
        raise ValueError(f"Atteso un confronto fra risultato e costante alla riga {clausola.riga}.")
    n = numero.valore
    limiti = (n, _INTERO[1]) if clausola.op == ">=" else (_INTERO[0], n)
    return f"risultato {n} {clausola.op}", limiti


def _dimostra_limiti(clausola, estremi, titolo):
    if clausola.op == "e":
        sx, dx = clausola.argomenti
        a = _dimostra_limiti(sx, estremi, titolo)
        b = _dimostra_limiti(dx, estremi, titolo)
        return f"{a} {b} e"
    testo, (minimo, massimo) = _vincolo(clausola)
    if not minimo <= estremi[0] <= estremi[1] <= massimo:
        raise ValueError(f"Garanzia {titolo} non dimostrata alla riga {clausola.riga}.")
    return testo


def _contratto(garanzia, legami, riferimento, *, postfissa=False):
    """Istanzia la sola promessa, senza il corpo o i lemmi del chiamato."""
    if garanzia.op != "=":
        testo, estremi = _vincolo(garanzia)
        # Due usi della stessa disuguaglianza lasciano liberi due valori distinti.
        return testo, _simbolo(riferimento, estremi)
    sx, dx = garanzia.argomenti
    if sx.op != "nome" or sx.valore != "risultato":
        raise ValueError("La garanzia privata deve specificare il risultato.")
    valore = _espressione(dx, legami)
    testo = f"risultato {valore.testo} =" if postfissa else f"risultato = {valore.testo}"
    return testo, valore._replace(testo=riferimento)


def _chiamata(programma, righe, esigi):
    if len(programma.funzioni) != 1 or len(programma.parametri) != 1 or programma.passi:
        raise ValueError("Serve un chiamante con un parametro, una funzione privata e nessun lemma pubblico.")
    privata, = programma.funzioni
    _scalare(programma, (privata,))
    _scalare(privata)
    if len(privata.parametri) != 1 or len(privata.garantisce) != 1:
        raise ValueError("La funzione privata deve avere un parametro e una garanzia.")
    ammessi = _aritmetica(privata, righe, esigi)

    ingressi = _firma(programma, righe, esigi)
    corpo = programma.corpo
    if corpo.op != "chiamata" or corpo.valore != privata.nome:
        raise ValueError("Il corpo deve chiamare direttamente la funzione privata.")
    argomento, = corpo.argomenti
    if argomento.op != "nome" or argomento.valore != programma.parametri[0]:
        raise ValueError("La chiamata deve passare il parametro del chiamante.")
    esigi(f"chiamata {privata.nome} {argomento.valore}")
    if not ammessi[0] <= ingressi[0] <= ingressi[1] <= ammessi[1]:
        raise ValueError(f"Requisito di chiamata non dimostrato per {privata.nome} alla riga {corpo.riga}.")
    esigi(f"requisito {ingressi[0]} {ingressi[1]} entro {ammessi[0]} {ammessi[1]}")

    legami = {privata.parametri[0]: _simbolo(argomento.valore, ingressi)}
    testo, valore = _contratto(privata.garantisce[0], legami, "risultato", postfissa=True)
    estremi = valore.estremi
    esigi(f"contratto {privata.nome} {testo}")
    esigi(f"ritorno {estremi[0]} {estremi[1]}")
    for garanzia in programma.garantisce:
        passo = _dimostra_limiti(garanzia, estremi, "del chiamante")
        esigi(f"garanzia {passo}")


def _domini(funzione):
    """Congiunzioni di confronti tra parametro e costante, anche a un solo estremo."""
    domini = dict.fromkeys(funzione.parametri, _INTERO)

    def restringi(nodo):
        if nodo.op == "e":
            for parte in nodo.argomenti:
                restringi(parte)
            return
        if nodo.op not in ("=", ">", "<", ">=", "<="):
            raise ValueError(f"Requisito fuori profilo alla riga {nodo.riga}.")
        nome, limite = nodo.argomenti
        if limite.op != "numero":
            raise ValueError("Il requisito deve confrontare un parametro con una costante.")
        n = limite.valore
        # Il requisito implicito del lettore è 0 == 0.
        if nodo.op == "=" and nome.op == "numero" and nome.valore == n == 0:
            return
        if nome.op != "nome" or nome.valore not in domini:
            raise ValueError("Parametro inatteso nel requisito.")
        a, b = domini[nome.valore]
        if nodo.op in (">", ">=", "="):
            a = max(a, n + (nodo.op == ">"))
        if nodo.op in ("<", "<=", "="):
            b = min(b, n - (nodo.op == "<"))
        domini[nome.valore] = _intervallo(a, b)

    restringi(funzione.richiede)
    return domini


def _applica(nodo, argomenti, contratti, indice, esigi):
    if nodo.valore not in contratti:
        raise ValueError(f"Contratto non ancora dimostrato per {nodo.valore}.")
    domini, promessa = contratti[nodo.valore]
    esigi(f"chiamata {indice} {nodo.valore}")
    # I valori sono già nel contesto del chiamante. Il legame simultaneo
    # impedisce che un nome del chiamante venga sostituito una seconda volta.
    legami = dict(zip(domini, argomenti))
    for nome, dato in legami.items():
        a, b = dato.estremi
        minimo, massimo = domini[nome]
        if not minimo <= a <= b <= massimo:
            raise ValueError(f"Requisito di chiamata non dimostrato per {nodo.valore} "
                             f"alla riga {nodo.riga}, parametro {nome}.")
        esigi(f"requisito {nome} {dato.testo} : {a} {b} entro {minimo} {massimo}")

    testo, ritorno = _contratto(promessa, legami, f"@{indice}")
    esigi(f"contratto {nodo.valore} {testo}")
    # Le formule usano interi matematici, ma il ritorno è sempre un Intero.
    # L’intervallo può risultare più largo se due operandi sono correlati.
    a, b = ritorno.estremi
    a, b = _intervallo(max(a, _INTERO[0]), min(b, _INTERO[1]))
    esigi(f"ritorno {indice} : {a} {b}")
    return ritorno._replace(estremi=(a, b))


def _annidate(programma, righe, esigi):
    if not programma.funzioni:
        raise ValueError("Serve almeno una funzione privata.")
    contratti = {}
    # Il lettore tipato ordina le dipendenze prima di chi le usa.
    for funzione in (*programma.funzioni, programma):
        pubblica = funzione is programma
        _scalare(funzione, programma.funzioni if pubblica else ())
        if not pubblica and len(funzione.garantisce) != 1:
            raise ValueError("Ogni funzione privata deve avere una sola garanzia.")
        esigi(f"funzione {funzione.nome} {' '.join(funzione.parametri)}")
        domini = _domini(funzione)
        _testimone(righe, *domini.values())
        ambiente = {}
        for nome, (a, b) in domini.items():
            esigi(f"dominio {nome} {a} {b}")
            ambiente[nome] = _simbolo(nome, (a, b))

        numero = 0

        def chiama(nodo, argomenti):
            nonlocal numero
            numero += 1
            return _applica(nodo, argomenti, contratti, numero, esigi)

        corpo = _espressione(funzione.corpo, ambiente, esigi, chiama)
        _clausole(funzione, ambiente, corpo, esigi)
        if not pubblica:
            contratti[funzione.nome] = domini, funzione.garantisce[0]


# Casi dell'ordine totale fra due Interi, compreso il confine comune.
_CASI = {"<": {"<"}, "=": {"="}, ">": {">"}, "<=": {"<", "="}, ">=": {">", "="}}
_COMPLEMENTO = {">": "<=", "<=": ">", "<": ">=", ">=": "<"}
_INVERSO = {">": "<", "<": ">", ">=": "<=", "<=": ">="}
_CONFRONTI = {"<": lt, "<=": le, "=": eq, ">": gt, ">=": ge}


def _confronto(nodo, nomi):
    if nodo.op not in _CASI:
        raise ValueError(f"Serve un confronto di ordine alla riga {nodo.riga}.")
    for argomento in nodo.argomenti:
        if argomento.op != "nome" or argomento.valore not in nomi:
            raise ValueError(f"Operando fuori profilo alla riga {argomento.riga}.")
    sx, dx = nodo.argomenti
    return sx.valore, nodo.op, dx.valore


def _alternative(clausola, parametri):
    nomi = (*parametri, "risultato")
    confronti = clausola.argomenti if clausola.op == "o" else (clausola,)
    return tuple(_confronto(nodo, nomi) for nodo in confronti)


def _garanzia(clausola, parametri, risultato, sinistro_guardia, ipotesi):
    # Sostituisci il risultato del solo ramo corrente. Il confronto fra
    # nomi diversi ha lo stesso verso della guardia o il verso opposto.
    enunciati = []
    motivo = None
    alternative = _alternative(clausola, parametri)
    lati = ("sinistra ", "destra ") if len(alternative) == 2 else ("",)
    coperti = set()
    for lato, (sx, op, dx) in zip(lati, alternative):
        enunciati.append(f"{sx} {dx} {op}")
        a = risultato if sx == "risultato" else sx
        b = risultato if dx == "risultato" else dx
        if a == b:
            relazione = "="
        else:
            relazione = ipotesi if a == sinistro_guardia else _INVERSO[ipotesi]
            # Riporta ciascun lato al verso della guardia prima di unirne i casi.
            verso = op if a == sinistro_guardia else _INVERSO.get(op, op)
            coperti.update(_CASI[verso])
        if motivo is None and _CASI[relazione] <= _CASI[op]:
            motivo = lato + relazione
    if motivo is None and _CASI[ipotesi] <= coperti:
        motivo = f"insieme {ipotesi}"
    if motivo is None:
        raise ValueError(f"Garanzia non dimostrata alla riga {clausola.riga} sotto l’ipotesi {ipotesi}.")
    if len(alternative) == 2:
        enunciati.append("o")
    return f"garanzia {' '.join(enunciati)} : {motivo}"


def _profilo_ordine(programma):
    _scalare(programma)
    if len(programma.parametri) != 2:
        raise ValueError("Il profilo di ordine richiede due parametri.")
    x, y = programma.parametri
    # Il lettore rappresenta il requisito implicito con 0 == 0.
    requisito = programma.richiede
    if requisito.op != "=" or any(n.op != "numero" or n.valore != 0 for n in requisito.argomenti):
        raise ValueError("Il profilo di ordine richiede l’intero dominio dei parametri.")
    if programma.passi or programma.corpo.op != "se" or x == y:
        raise ValueError("Servono due parametri liberi e una scelta senza lemmi.")
    guardia, vero, falso = programma.corpo.argomenti
    sx, op, dx = _confronto(guardia, programma.parametri)
    if sx == dx or op not in _COMPLEMENTO:
        raise ValueError("La guardia deve ordinare i due parametri distinti.")
    for ramo, corpo in (("vero", vero), ("falso", falso)):
        if corpo.op != "nome" or corpo.valore not in programma.parametri:
            raise ValueError(f"Il ramo {ramo} deve restituire un parametro.")
    for clausola in programma.garantisce:
        _alternative(clausola, programma.parametri)


def _passi_ordine(programma):
    guardia, vero, falso = programma.corpo.argomenti
    sx, op, dx = _confronto(guardia, programma.parametri)
    yield "dominio Intero Intero"
    yield f"confronto {sx} {op} {dx}"
    for ramo, ipotesi, corpo in (("vero", op, vero), ("falso", _COMPLEMENTO[op], falso)):
        yield f"ramo {ramo} {sx} {ipotesi} {dx}"
        yield f"corpo {corpo.valore}"
        for clausola in programma.garantisce:
            yield _garanzia(clausola, programma.parametri, corpo.valore, sx, ipotesi)


def _smentita_ordine(programma, dati):
    """Valuta i confronti sui dati concreti senza assumere le ipotesi della derivazione."""
    guardia, vero, falso = programma.corpo.argomenti
    sx, dx = guardia.argomenti
    scelta = _CONFRONTI[guardia.op](dati[sx.valore], dati[dx.valore])
    ramo = "vero" if scelta else "falso"
    risultato = dati[vero.valore if scelta else falso.valore]
    valori = dict(dati, risultato=risultato)
    for clausola in programma.garantisce:
        if not any(_CONFRONTI[op](valori[a], valori[b])
                   for a, op, b in _alternative(clausola, programma.parametri)):
            ingressi = ", ".join(f"{nome} = {dato}" for nome, dato in dati.items())
            return (f"Controesempio controllato per {programma.nome} con {ingressi}. "
                    f"Ramo {ramo}, risultato = {risultato}. Garanzia violata alla riga {clausola.riga}.")
    return None


class _GaranziaViolata(ValueError):
    """Un ingresso ammesso smentisce il contratto durante la ricerca."""


def genera_ordine(sorgente: str) -> str:
    """Cerca una coppia che smentisca il contratto oppure costruisce la prova dei due rami."""
    programma = leggi(sorgente)
    _profilo_ordine(programma)
    x, y = programma.parametri
    # Il profilo ammette solo confronti e copie. L’ordine fra i due dati
    # determina sia il ramo scelto sia il valore di verità di ogni clausola.
    for a, b in ((1, 0), (0, 1), (0, 0)):
        smentita = _smentita_ordine(programma, {x: a, y: b})
        if smentita:
            raise _GaranziaViolata(smentita)
    righe = ["ordine 1", f"funzione {programma.nome} {x} {y}", "testimone 0 0"]
    righe.extend(_passi_ordine(programma))
    prova = "\n".join(righe) + "\n"
    verifica(sorgente, prova)
    return prova


class _Superamento(Exception):
    """Prima operazione non rappresentabile durante il calcolo concreto."""


def verifica_controesempio(sorgente: str, ingressi: list[str]) -> str:
    """Ricontrolla un superamento di Intero o una garanzia di ordine violata."""
    programma = leggi(sorgente)
    scelta = programma.corpo.op == "se"
    if scelta:
        _profilo_ordine(programma)
        domini = dict.fromkeys(programma.parametri, _INTERO)
    else:
        _scalare(programma)
        domini = _domini(programma)
    if len(ingressi) != len(domini):
        raise ValueError("Serve un valore per ogni parametro della funzione.")
    dati = {nome: _dato(campo, domini[nome]) for nome, campo in zip(programma.parametri, ingressi)}
    if scelta:
        smentita = _smentita_ordine(programma, dati)
        if smentita:
            return smentita
        raise ValueError("Tutte le garanzie valgono per questi ingressi.")

    operazioni = {"+": add, "-": sub, "*": mul}

    def calcola(nodo):
        if nodo.op == "numero":
            return nodo.valore
        if nodo.op == "nome":
            return dati[nodo.valore]
        if nodo.op not in operazioni:
            raise ValueError(f"Operazione fuori profilo alla riga {nodo.riga}: {nodo.op}.")
        # Calcola sugli interi matematici, senza troncare o semplificare gli intermedi.
        sx, dx = map(calcola, nodo.argomenti)
        valore = operazioni[nodo.op](sx, dx)
        if not _INTERO[0] <= valore <= _INTERO[1]:
            raise _Superamento(f"Alla riga {nodo.riga}, colonna {nodo.colonna}, "
                               f"{sx} {nodo.op} {dx} = {valore} supera i limiti di Intero.")
        return valore

    try:
        calcola(programma.corpo)
    except _Superamento as errore:
        valori = ", ".join(f"{nome} = {dato}" for nome, dato in dati.items())
        return f"Controesempio controllato per {programma.nome} con {valori}. {errore}"
    raise ValueError("Il calcolo del risultato resta nei 64 bit per questi ingressi.")


def principale():
    comando = argparse.ArgumentParser(description=__doc__)
    comando.add_argument("sorgente", type=Path)
    modo = comando.add_mutually_exclusive_group(required=True)
    modo.add_argument("prova", type=Path, nargs="?")
    modo.add_argument("--controesempio", nargs="+", metavar="INTERO",
                      help="ricontrolla un superamento dei 64 bit o una garanzia di ordine falsa")
    modo.add_argument("--genera-ordine", action="store_true",
                      help="scrive la derivazione di ordine o segnala una coppia che viola il contratto")
    opzioni = comando.parse_args()
    try:
        sorgente = opzioni.sorgente.read_text(encoding="utf-8")
        if opzioni.genera_ordine:
            print(genera_ordine(sorgente), end="")
            return 0
        if opzioni.controesempio is not None:
            print(verifica_controesempio(sorgente, opzioni.controesempio))
            return 0
        nome = verifica(sorgente, opzioni.prova.read_text(encoding="utf-8"))
    except _GaranziaViolata as errore:
        print(errore, file=sys.stderr)
        return 1
    except (OSError, ValueError) as errore:
        print(f"Prova respinta. {errore}", file=sys.stderr)
        return 1
    print(f"Prova controllata per {nome}.")
    return 0


if __name__ == "__main__":
    sys.exit(principale())

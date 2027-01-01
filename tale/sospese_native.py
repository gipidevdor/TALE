# SPDX-License-Identifier: Apache-2.0
"""Passi ricorsivi sospesi in un’area privata, con ritorno per stato."""

from .nativo import (_Codice, _EQ, _NE, _HI, _HS, _LO, _leggi, _scrivi,
                     _macho, _espressione, _errore, _parametri, _spazio)
from .riscontro import testo_immagine
from .modello import _PAROLE_SOSPESE


_DATI = (19, 21, 12, 13)


def _ambiente(c, funzione, blocco):
    if blocco:
        _parametri(c, funzione.parametri, True)
        return
    c.registri = dict(zip(funzione.parametri, _DATI))
    c.posizioni = {}


def _trasferisci(c, argomenti, blocco):
    if blocco:
        # x20 resta sulla sorgente. Le espressioni bilanciano sp a ogni
        # argomento, così ne conserviamo il valore nella parola definitiva.
        for indice, dato in enumerate(argomenti):
            _espressione(c, dato)
            c.emetti(0xF90003E0 | indice << 10)  # str x0, [sp, indice * 8]
        c.emetti(0x910003F4)  # mov x20, sp
        return
    # Tutti i calcoli leggono ancora il padre. Solo dopo l'ultimo calcolo
    # aggiorniamo i registri, mantenendo la pila allineata a ogni passo.
    for dato in argomenti:
        _espressione(c, dato)
        c.emetti(0xF81F0FE0)  # str x0, [sp, -16]!
    for registro in reversed(_DATI[:len(argomenti)]):
        c.emetti(0xF84107E0 | registro)  # ldr xN, [sp], 16


def _riserva(c, cornice, generale):
    # x24 è la lunghezza in byte. Il limite sul parametro esclude il
    # riavvolgimento di (n + 1) * cornice e il cambio del segno del prodotto.
    c.emetti(0x910006F8 if generale else 0x91000678)  # add x24, misura, 1
    if cornice == 32:
        c.emetti(0xD37BEB18)  # lsl x24, x24, 5
    elif cornice >= 4096:
        # La stessa misura in byte serve ai controlli e ai movimenti della
        # cima. x26 è libero dopo la lettura e si conserva durante mmap.
        c.costante(26, cornice)
        c.emetti(0x9B1A7F18)  # mul x24, x24, x26
    else:
        c.costante(1, cornice)
        c.emetti(0x9B017F18)  # mul x24, x24, x1
    c.costante(0, 0)
    c.emetti(0xAA1803E1)  # mov x1, x24
    c.costante(2, 3)      # PROT_READ | PROT_WRITE
    c.costante(3, 0x1002)  # MAP_ANON | MAP_PRIVATE
    c.emetti(0x92800004)  # movn x4, 0
    c.costante(5, 0)
    c.costante(16, 197)   # mmap
    c.emetti(0xD4001001)
    c.salta("ingresso", _HS)
    c.emetti(0xAA0003FB)  # mov x27, x0
    c.emetti(0xAA0003F9)  # mov x25, x0
    c.emetti(0xAB18037C)  # adds x28, x27, x24
    c.salta("ingresso", _HS)


def _scendi(c, decremento, meta):
    # La misura diminuisce nel dominio dimostrato. LO blocca la discesa
    # se la sottrazione ha prodotto un prestito.
    c.costante(0, decremento)
    c.emetti(0xEB000273)  # subs x19, x19, x0
    c.salta("ingresso", _LO)
    c.salta(meta)


def _risultato(c, parole, inizio_esiti):
    # Alla base x20 punta ai dati a sp. La prima parola può essere la
    # discriminante di una variante e non deve coprire il primo parametro.
    for indice, dato in enumerate(parole):
        _espressione(c, dato)
        c.emetti(0xF90003E0 | (inizio_esiti + indice) << 10)  # str x0, [sp, esito]


def _visita(c, funzione, blocco=False, inizio_esiti=0):
    piano = funzione.sospese
    _ambiente(c, funzione, blocco)
    sospendi = ("sospendi", funzione.nome)
    c.marca(("visita", funzione.nome))
    _espressione(c, piano.guardia)
    c.emetti(0xF100001F)
    c.salta(sospendi, _EQ)
    if inizio_esiti:
        _risultato(c, piano.basi, inizio_esiti)
    else:
        _espressione(c, piano.base)
    c.salta("ritorno")
    c.marca(sospendi)
    c.emetti(0xCB190380)  # sub x0, x28, x25
    if piano.cornice >= 4096:
        c.emetti(0xEB1A001F)  # cmp x0, x26
    else:
        c.emetti(0xF100001F | piano.cornice << 10)  # cmp x0, cornice
    c.salta("ingresso", _LO)


def _ritorno(c, cornice):
    c.marca("ritorno")
    c.emetti(0xCB1B0321)  # sub x1, x25, x27
    c.emetti(0xF100003F)  # cmp x1, 0
    c.salta("radice", _EQ)
    if cornice >= 4096:
        c.emetti(0xEB1A003F)  # cmp x1, x26
    else:
        c.emetti(0xF100003F | cornice << 10)  # cmp x1, cornice
    c.salta("ingresso", _LO)
    if cornice >= 4096:
        c.emetti(0xCB1A0339)  # sub x25, x25, x26
    else:
        c.emetti(0xD1000339 | cornice << 10)  # sub x25, x25, cornice


def _avanza(c, cornice):
    if cornice >= 4096:
        c.emetti(0x8B1A0339)  # add x25, x25, x26
    else:
        c.emetti(0x91000339 | cornice << 10)  # add x25, x25, cornice


def _autonoma(c, funzione):
    """Uno o due figli della stessa funzione possono rientrare nei registri."""
    piano = funzione.sospese
    _visita(c, funzione)

    # x25 indica la prima cella libera. Una cella occupa 32 byte:
    # parametro del padre, risultato sinistro, fase, parola di allineamento.
    c.emetti(0xA8817F33)  # stp x19, xzr, [x25], 16
    c.emetti(0xA8817F3F)  # stp xzr, xzr, [x25], 16
    _scendi(c, piano.decrementi[0], ("visita", funzione.nome))

    _ritorno(c, piano.cornice)
    c.emetti(0xA9405733)  # ldp x19, x21, [x25]
    c.registri["figlio1$"] = 21
    if len(piano.decrementi) == 2:
        # Con il primo figlio pronto riusiamo la cornice appena letta.
        # Il secondo ritorno legge il primo risultato e completa il passo.
        c.emetti(0xF9400B36)  # ldr x22, [x25, 16]
        c.emetti(0xF10002DF)  # cmp x22, 0
        c.salta("unisci", _NE)
        c.emetti(0xF9000720)  # str x0, [x25, 8]
        c.costante(22, 1)
        c.emetti(0xF9000B36)  # str x22, [x25, 16]
        c.emetti(0x91008339)  # add x25, x25, 32
        _scendi(c, piano.decrementi[1], ("visita", funzione.nome))
        c.marca("unisci")
        c.emetti(0xAA0003F6)  # mov x22, x0
        c.registri["figlio2$"] = 22
    else:
        c.emetti(0xAA0003F5)  # mov x21, x0
    _espressione(c, piano.passo)
    c.salta("ritorno")


def _figlio(c, funzione, indice, blocco, esiti, inizio_esiti):
    piano = funzione.sospese
    if piano.argomenti:
        if esiti:
            condizione = piano.condizioni[indice] if piano.condizioni else None
            if condizione is not None:
                # La fase è già quella di questo figlio. Se la guardia è
                # falsa, riprendiamo il padre senza calcolare gli argomenti.
                esegui = ("esegui", funzione.nome, indice)
                _espressione(c, condizione)
                c.emetti(0xF100001F)  # cmp x0, 0
                c.salta(esegui, _NE)
                for i in range(esiti[piano.destinazioni[indice]]):
                    c.emetti(0xF90003FF | (inizio_esiti + i) << 10)  # str xzr, [sp, esito]
                c.salta("ritorno")
                c.marca(esegui)
        else:
            _ambiente(c, funzione, blocco)
        _trasferisci(c, piano.argomenti[indice], blocco)
        c.salta(("visita", piano.destinazioni[indice]))
        return
    if piano.secondi:
        # x19 e x21 appartengono ancora al padre, anche dopo il ritorno di
        # un fratello. Il nuovo secondo argomento può leggere entrambi.
        _parametri(c, funzione.parametri, False)
        _espressione(c, piano.secondi[indice])
        c.emetti(0xAA0003F5)  # mov x21, x0
    _scendi(c, piano.decrementi[indice], ("visita", piano.destinazioni[indice]))


def _gruppo(c, funzioni, cornice, blocco, esiti, inizio_esiti):
    # La fase identifica insieme il chiamante e il figlio da completare.
    # La prima visita appartiene alla destinazione dell’ingresso pubblico.
    riprese = []
    for funzione in funzioni:
        quanti = len(funzione.parametri)
        piano = funzione.sospese
        _visita(c, funzione, blocco, inizio_esiti)
        c.costante(22, len(riprese))
        if blocco:
            # La fase in testa si legge prima di conoscere la firma del padre.
            c.emetti(0xF9000336)  # str x22, [x25]
            for indice in range(quanti):
                c.emetti(0xF9400280 | indice << 10)  # ldr x0, [x20, indice * 8]
                c.emetti(0xF9000320 | (indice + 1) << 10)  # str x0, [x25, (indice + 1) * 8]
            # Il figlio scrive a sp. Come nelle riprese, tutti i suoi dati
            # si calcolano dalla copia del padre, dopo la parola di fase.
            c.emetti(0x91002334)  # add x20, x25, 8
        elif quanti >= 2:
            c.emetti(0xA9005733)  # stp x19, x21, [x25]
            if quanti == 3:
                c.emetti(0xF9000B2C)  # str x12, [x25, 16]
            elif quanti == 4:
                c.emetti(0xA901372C)  # stp x12, x13, [x25, 16]
            c.emetti(0xF9000336 | quanti << 10)  # str x22, [x25, fase]
        else:
            c.emetti(0xA9005B33)  # stp x19, x22, [x25]
        _avanza(c, cornice)
        _figlio(c, funzione, 0, blocco, esiti, inizio_esiti)
        # La stessa destinazione può comparire più volte. La posizione di
        # ripresa dipende da tutte le parole dei fratelli che la precedono.
        precedenti = 0
        for indice, nome in enumerate(piano.destinazioni):
            larghezza = esiti.get(nome, 1)
            riprese.append((funzione, indice, precedenti, larghezza))
            precedenti += larghezza

    _ritorno(c, cornice)
    if blocco:
        c.emetti(0xF9400336)  # ldr x22, [x25]
        c.emetti(0x91002334)  # add x20, x25, 8
    elif quanti >= 2:
        c.emetti(0xA9405733)  # ldp x19, x21, [x25]
        if quanti == 3:
            c.emetti(0xF9400B2C)  # ldr x12, [x25, 16]
        elif quanti == 4:
            c.emetti(0xA941372C)  # ldp x12, x13, [x25, 16]
        c.emetti(0xF9400336 | quanti << 10)  # ldr x22, [x25, fase]
    else:
        c.emetti(0xA9405B33)  # ldp x19, x22, [x25]
    for fase in range(len(riprese)):
        c.emetti(0xF10002DF | fase << 10)  # cmp x22, fase
        c.salta(("riprendi", fase), _EQ)
    c.salta("ingresso")

    for fase, (funzione, indice, precedenti, larghezza) in enumerate(riprese):
        piano = funzione.sospese
        quanti = len(funzione.parametri)
        posizione_fase = 0 if blocco else quanti
        c.marca(("riprendi", fase))
        if esiti:
            # Le riprese di ogni padre sono contigue. Aggiungiamo soltanto
            # le parole appena salvate alla vista che parte dopo la fase.
            if indice == 0:
                _parametri(c, funzione.parametri, True)
            # La cornice conserva i parametri seguiti dagli esiti completi,
            # anche quando il prossimo figlio produce più parole di questo.
            inizio = quanti + 1 + precedenti
            for i in range(larghezza):
                c.emetti(0xF94003E0 | (inizio_esiti + i) << 10)  # ldr x0, [sp, esito]
                parola = inizio + i
                if parola < 4096:
                    c.emetti(0xF9000320 | parola << 10)  # str x0, [x25, esito]
                else:
                    c.costante(1, parola * 8)
                    c.emetti(0xF8216B20)  # str x0, [x25, x1]
                c.posizioni[f"figlio{precedenti + i + 1}$"] = parola - 1
        if indice + 1 < len(piano.destinazioni):
            # La cornice appena controllata resta del padre. Nel profilo
            # scalare manca ancora il deposito del valore arrivato in x0.
            if not esiti:
                c.emetti(0xF9000320 | (quanti + 1 + indice) << 10)  # str x0, [x25, esito]
            c.costante(22, fase + 1)
            c.emetti(0xF9000336 | posizione_fase << 10)  # str x22, [x25, fase]
            _avanza(c, cornice)
            _figlio(c, funzione, indice + 1, blocco, esiti, inizio_esiti)
        elif esiti:
            _risultato(c, piano.passi, inizio_esiti)
            c.salta("ritorno")
        else:
            # Dopo l'ultimo ritorno possiamo riusare la fase. Il passo
            # legge parametri e figli dalla sola cornice in corso.
            c.emetti(0xF9000320 | posizione_fase << 10)  # str x0, [x25, fase]
            c.emetti(0xAA1903F4)  # mov x20, x25
            primi = tuple(f"figlio{i}$" for i in range(1, indice + 1))
            ultimo = f"figlio{indice + 1}$"
            dati = (ultimo, *funzione.parametri) if blocco else (*funzione.parametri, ultimo)
            _parametri(c, (*dati, *primi), True)
            _espressione(c, piano.passo)
            c.salta("ritorno")


def _dominio(c, programma):
    _espressione(c, programma.richiede)
    c.emetti(0xF100001F)  # cmp x0, 0
    c.salta("requisito", _EQ)


def _ingresso(c, argomenti):
    _espressione(c, argomenti[0])
    if len(argomenti) == 1:
        c.emetti(0xAA0003F3)  # mov x19, x0
    else:
        # Il secondo calcolo deve ancora vedere i registri pubblici. La
        # misura privata occupa una cella allineata fino al suo termine.
        c.emetti(0xF81F0FE0)  # str x0, [sp, -16]!
        _espressione(c, argomenti[1])
        c.emetti(0xAA0003F5)  # mov x21, x0
        c.emetti(0xF84107F3)  # ldr x19, [sp], 16


def prepara_sospese(programma, seleziona=None):
    from .riscontro_sospese import controlla_sospese

    piano = programma.sospese
    funzioni = piano.gruppo or (programma,)
    quanti = len(funzioni[0].parametri)
    firme = {f.nome: len(f.parametri) for f in funzioni}
    arita = set(firme.values())
    composti = programma.aggregati
    esiti = {f.nome: len(f.tipi_uscita) or 1 for f in funzioni} if composti else {}
    blocco = composti or len(arita) > 1 or max(arita) > len(_DATI)
    spazio = _spazio(max(arita)) if blocco else 0
    inizio_esiti = spazio // 8 if composti else 0
    if composti:
        spazio += _spazio(max(esiti.values()))
    pubblici = len(programma.parametri)
    generale = bool(piano.argomenti)
    if (not 1 <= pubblici <= 256 or min(arita) < 1 or max(arita) > 256
            or ((blocco or max(pubblici, quanti) > 2) and not generale)):
        raise ValueError("Codice nativo incoerente con il numero di parametri.")
    for f in funzioni:
        sospese = f.sospese
        if (sospese is None or not sospese.destinazioni or f.misura is None
                or any(nome not in firme for nome in sospese.destinazioni)):
            raise ValueError("Codice nativo incoerente con le destinazioni della ricorsione.")
        figli = len(sospese.destinazioni)
        if sospese.condizioni and (not composti or len(sospese.condizioni) != figli):
            raise ValueError("Codice nativo incoerente con le condizioni delle visite.")
        if composti and (len(sospese.origini) != figli or not 1 <= esiti[f.nome] <= 128
                         or len(sospese.basi) != esiti[f.nome] or len(sospese.passi) != esiti[f.nome]):
            raise ValueError("Codice nativo incoerente con le parole del risultato ricorsivo.")
        if (len(sospese.argomenti) != (figli if generale else 0)
                or any(len(dati) != firme[meta]
                       for dati, meta in zip(sospese.argomenti, sospese.destinazioni))
                or len(sospese.decrementi) != (0 if generale else figli)
                or len(sospese.secondi) != (figli if not generale and quanti == 2 else 0)):
            raise ValueError("Codice nativo incoerente con gli argomenti della ricorsione.")
    massimo = max(len(f.sospese.destinazioni) for f in funzioni)
    if composti:
        # Alla fase e ai parametri seguono tutti i risultati senza buchi.
        parole = max(1 + len(f.parametri) + sum(esiti[n] for n in f.sospese.destinazioni)
                     for f in funzioni)
        uscite = len(programma.tipi_uscita) or 1
        if uscite != esiti[funzioni[0].nome]:
            raise ValueError("Codice nativo incoerente con il risultato della delega.")
    else:
        # L'ultimo risultato scalare riusa la parola della fase.
        parole = max(len(f.sospese.destinazioni) + len(f.parametri) for f in funzioni)
        uscite = int(pubblici > 2)
    cornice = 16 * max(2, (parole + 1) // 2)
    if (piano.cornice != cornice or parole - 1 > _PAROLE_SOSPESE
            or any(f.sospese.cornice != cornice for f in funzioni)
            or sum(len(f.sospese.destinazioni) for f in funzioni) > 4096):
        raise ValueError("Codice nativo incoerente con la cornice ricorsiva.")
    c = _Codice(seleziona, estendi=True)
    _parametri(c, programma.parametri, bool(uscite))
    _leggi(c, pubblici, uscite)
    argomenti = programma.corpo.argomenti if piano.ingresso is not None else ()
    if piano.ingresso is not None and len(argomenti) != quanti:
        raise ValueError("Codice nativo incoerente con gli argomenti della delega.")
    prepara = bool(argomenti) and (
        pubblici > 2 or pubblici != quanti or any(
            dato.op != "nome" or dato.valore != nome
            for dato, nome in zip(argomenti, programma.parametri)
        )
    )
    if generale:
        _dominio(c, programma)
        if blocco:
            c.emetti(0xD10003FF | spazio << 10)  # sub sp, sp, spazio
            if argomenti:
                _trasferisci(c, argomenti, True)
            elif uscite:
                for indice in range(pubblici):
                    c.emetti(0xF9400280 | indice << 10)  # ldr x0, [x20, indice * 8]
                    c.emetti(0xF90003E0 | indice << 10)  # str x0, [sp, indice * 8]
                c.emetti(0x910003F4)  # mov x20, sp
            else:
                # La pubblica corta entra nei registri anche quando chiama
                # una funzione con più dati nel gruppo reciproco.
                for indice, registro in enumerate(_DATI[:pubblici]):
                    c.emetti(0xF90003E0 | indice << 10 | registro)  # str xN, [sp, indice * 8]
                c.emetti(0x910003F4)  # mov x20, sp
        elif prepara:
            _trasferisci(c, argomenti, False)
        elif pubblici > 2:
            for indice, registro in enumerate(_DATI[:quanti]):
                c.emetti(0xF9400280 | indice << 10 | registro)  # ldr xN, [x20, indice * 8]
        _ambiente(c, funzioni[0], blocco)
        _espressione(c, funzioni[0].misura)
        c.emetti(0xAA0003F7)  # mov x23, x0
    elif prepara:
        # Il requisito legge ancora tutti i parametri pubblici. Solo dopo
        # la sua accettazione calcoliamo la misura su cui dimensionare l’area.
        _dominio(c, programma)
        _ingresso(c, argomenti)
    c.costante(0, (2**63 - 1) // cornice - 1)
    c.emetti(0xEB0002FF if generale else 0xEB00027F)  # cmp misura, x0 senza segno
    c.salta("ingresso", _HI)
    if not prepara and not generale:
        # Se la delega lascia intatti i parametri, x19 contiene già la misura.
        # Valgono le stesse istruzioni della funzione pubblicata direttamente.
        _dominio(c, programma)
    # La prima visita riceve x19 senza collegamento né cornice pubblica.
    _riserva(c, cornice, generale)
    if generale or quanti == 2 or len(funzioni) > 1 or massimo > 2:
        _gruppo(c, funzioni, cornice, blocco, esiti, inizio_esiti)
    else:
        _autonoma(c, funzioni[0])

    c.marca("radice")
    posizione = 32 + _spazio(pubblici)
    if composti:
        for i in range(uscite):
            c.emetti(0xF94003E0 | (inizio_esiti + i) << 10)  # ldr x0, [sp, esito]
            c.emetti(0xF90003E0 | ((posizione + spazio) // 8 + i) << 10)  # str x0, [sp, uscita]
    else:
        c.emetti(0xAA0003F3)  # mov x19, x0
    c.emetti(0xAA1B03E0)  # mov x0, x27
    c.emetti(0xAA1803E1)  # mov x1, x24
    c.costante(16, 73)    # munmap
    c.emetti(0xD4001001)
    c.salta("ingresso", _HS)
    if not composti:
        c.emetti(0xAA1303E0)  # mov x0, x19
    if blocco:
        c.emetti(0x910003FF | spazio << 10)  # add sp, sp, spazio
    if uscite and not composti:
        c.emetti(0xF90003E0 | (posizione // 8) << 10)  # str x0, [sp, posizione]
    _scrivi(c, False, uscite, posizione)
    _errore(c, "ingresso", "Controlla la misura e la memoria disponibile.")
    _errore(c, "requisito", "L’ingresso non soddisfa la precondizione.")
    _errore(c, "limite", "Il calcolo supera i limiti di un intero.")
    _errore(c, "uscita", "Non riesco a scrivere il risultato.")
    codice = c.completa()
    immagine = _macho(codice)
    testo = testo_immagine(immagine)
    if testo != codice:
        raise ValueError("Testo Mach-O incoerente con le istruzioni emesse.")
    return immagine, controlla_sospese(testo, programma)

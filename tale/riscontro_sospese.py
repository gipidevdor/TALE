# SPDX-License-Identifier: Apache-2.0
"""Ricostruzione delle sospensioni e delle riprese senza etichette del generatore."""

from dataclasses import replace

from .macchina import verifica
from .memoria_sospese import verifica_memoria
from .modello import Errore, _PAROLE_SOSPESE, _tipo
from .riscontro import _Lettura, controlla_salti


_DATI = (19, 21, 12, 13)


def _intero(nodo, parametri):
    """Escludi anche richiami in rami irraggiungibili omettendo tutte le firme."""
    try:
        return _tipo(nodo, dict.fromkeys(parametri, "intero")) == "intero"
    except Errore:
        return False


def _ordine_composto(l, funzione, firme):
    """Ricostruisci una discesa e tutte le sue proiezioni dal corpo appiattito."""
    piano = funzione.sospese
    l.esigi(1 <= len(piano.destinazioni) == len(piano.argomenti) == len(piano.origini))
    l.esigi(not piano.decrementi and not piano.secondi)
    l.esigi(len(set(piano.origini)) == len(piano.origini))
    condizioni = piano.condizioni or (None,) * len(piano.origini)
    l.esigi(len(condizioni) == len(piano.origini))
    l.esigi(bool(piano.condizioni) == any(c is not None for c in condizioni))
    tipi = dict.fromkeys(funzione.parametri, "intero")
    proprietari = {}
    richiesti = {}
    visite = {}
    parole = 0

    def verifica_tipo(nodo, atteso):
        try:
            l.esigi(_tipo(nodo, tipi) == atteso)
        except Errore:
            l.esigi(False)

    for luogo, meta, dati, condizione in zip(piano.origini, piano.destinazioni, piano.argomenti, condizioni):
        l.esigi(meta in firme)
        figlio = firme[meta]
        l.esigi(len(dati) == len(figlio.parametri))
        for valore in dati:
            verifica_tipo(valore, "intero")
        if condizione is not None:
            verifica_tipo(condizione, "logico")
        # La guardia precede gli argomenti. Anche quando il lettore
        # appiattisce i campi al contrario, ogni nome proviene già da una
        # visita terminata, incontrata prima di assegnare la nuova firma.
        pila = [*reversed(dati)]
        if condizione is not None:
            pila.append(condizione)
        richiesti[luogo] = []
        while pila:
            valore = pila.pop()
            if valore.op == "nome" and valore.valore in proprietari:
                richiesti[luogo].append(proprietari[valore.valore])
            pila.extend(reversed(valore.argomenti))
        proiezioni = figlio.proiezioni or (figlio.nome,)
        l.esigi(len(proiezioni) == 1 + len(figlio.componenti) and len(set(proiezioni)) == len(proiezioni))
        visite[luogo] = (dati, proiezioni, parole)
        for etichetta in figlio.tipi_uscita:
            parole += 1
            tipi[f"figlio{parole}$"] = etichetta.lower()
            proprietari[f"figlio{parole}$"] = luogo
    parti = (funzione.corpo, *funzione.componenti)
    l.esigi(1 <= len(parti) == len(piano.basi) == len(piano.passi) == len(funzione.tipi_uscita) <= 128)
    l.esigi(funzione.ritorno == funzione.tipi_uscita[0])
    l.esigi(len(funzione.proiezioni or (funzione.nome,)) == len(parti))
    l.esigi(not funzione.proiezioni or funzione.proiezioni[0] == funzione.nome)
    l.esigi(piano.basi[0] == piano.base and piano.passi[0] == piano.passo)
    percorsi = {}

    def proiezione(fonte, percorso):
        """Segui soltanto le condizioni richieste dalla semantica del nodo."""
        if fonte.op == "chiamata":
            luogo = (fonte.riga, fonte.colonna)
            l.esigi(luogo in visite)
            dati, proiezioni, prima_parola = visite[luogo]
            l.esigi(fonte.valore in proiezioni and len(fonte.argomenti) == len(dati))
            numero = prima_parola + proiezioni.index(fonte.valore) + 1
            for prima, dopo in zip(fonte.argomenti, dati):
                associa(prima, dopo, percorso)
            percorsi.setdefault(luogo, []).append(percorso)
            return f"figlio{numero}$"
        return None

    def associa(fonte, passo, percorso):
        nome = proiezione(fonte, percorso)
        if nome is not None:
            l.esigi(passo.op == "nome" and passo.valore == nome and not passo.argomenti
                    and (passo.riga, passo.colonna) == (fonte.riga, fonte.colonna))
            return
        l.esigi(fonte.op == passo.op and fonte.valore == passo.valore)
        l.esigi(len(fonte.argomenti) == len(passo.argomenti))
        for i, (prima, dopo) in enumerate(zip(fonte.argomenti, passo.argomenti)):
            ramo = percorso
            if i and fonte.op in ("se", "e", "o"):
                richiesta = passo.argomenti[0]
                if i == 2 or fonte.op == "o":
                    richiesta = replace(richiesta, op="non", valore=None, argomenti=(richiesta,))
                ramo = (*percorso, richiesta)
            associa(prima, dopo, ramo)

    def confronta(atteso, valore):
        # I connettivi sintetici non hanno una propria posizione nel sorgente.
        l.esigi(valore is not None and (atteso.op, atteso.valore) == (valore.op, valore.valore))
        l.esigi(len(atteso.argomenti) == len(valore.argomenti))
        for figlio, termine in zip(atteso.argomenti, valore.argomenti):
            confronta(figlio, termine)

    def collega(op, nodi):
        if len(nodi) == 1:
            return nodi[0]
        centro = len(nodi) // 2
        sinistra = collega(op, nodi[:centro])
        destra = collega(op, nodi[centro:])
        return replace(sinistra, op=op, valore=None, argomenti=(sinistra, destra))

    for corpo, base, passo in zip(parti, piano.basi, piano.passi):
        l.esigi(corpo.op == "se" and len(corpo.argomenti) == 3)
        prova, vero, falso = corpo.argomenti
        l.esigi(prova == piano.guardia and base == vero)
        associa(falso, passo, ())
    l.esigi(percorsi.keys() == visite.keys())
    ordine = {}

    def visita(luogo):
        if luogo in ordine:
            return
        for prima in richiesti[luogo]:
            visita(prima)
        ordine[luogo] = None

    for origine in sorted(percorsi):
        visita(origine)
    l.esigi(tuple(ordine) == piano.origini)
    for luogo, condizione in zip(piano.origini, condizioni):
        strade = dict.fromkeys(percorsi[luogo])
        if () in strade:
            l.esigi(condizione is None)
        else:
            richieste = [collega("e", strada) for strada in strade
                         if not any(strada[:i] in strade for i in range(len(strada)))]
            confronta(collega("o", richieste), condizione)



def _ordine(l, programma, nomi):
    """Associa ogni esito alla chiamata che occupa quella posizione nel sorgente."""
    piano = programma.sospese
    parametro = programma.parametri[0]
    l.esigi(piano.destinazioni)
    l.esigi(programma.corpo.op == "se")
    prova, vero, falso = programma.corpo.argomenti
    if piano.guardia == prova:
        l.esigi(piano.base == vero)
        ramo = falso
    else:
        l.esigi(piano.guardia.op == "non" and piano.guardia.argomenti == (prova,))
        l.esigi(piano.base == falso)
        ramo = vero
    chiamate = []
    secondi = []
    argomenti = []

    def termine(fonte, trasformato):
        if fonte.op == "chiamata":
            l.esigi(len(chiamate) < len(piano.destinazioni))
            l.esigi(fonte.valore in nomi and len(fonte.argomenti) == nomi[fonte.valore])
            if piano.argomenti:
                l.esigi(all(_intero(dato, programma.parametri) for dato in fonte.argomenti))
                argomenti.append(fonte.argomenti)
            else:
                calcolo = fonte.argomenti[0]
                if len(fonte.argomenti) == 2:
                    valore = fonte.argomenti[1]
                    l.esigi(_intero(valore, programma.parametri))
                    secondi.append(valore)
                l.esigi(calcolo.op == "-" and len(calcolo.argomenti) == 2)
                nome, passo = calcolo.argomenti
                l.esigi(nome.op == "nome" and nome.valore == parametro and passo.op == "numero")
                l.esigi(1 <= passo.valore < 2**63)
                l.esigi(passo.valore == piano.decrementi[len(chiamate)])
            chiamate.append(fonte.valore)
            l.esigi(trasformato.op == "nome" and trasformato.valore == f"figlio{len(chiamate)}$")
            return
        l.esigi(fonte.op == trasformato.op and fonte.valore == trasformato.valore)
        l.esigi(len(fonte.argomenti) == len(trasformato.argomenti))
        for prima, dopo in zip(fonte.argomenti, trasformato.argomenti):
            termine(prima, dopo)

    if piano.argomenti:
        l.esigi(not piano.decrementi and len(piano.argomenti) == len(piano.destinazioni))
    else:
        l.esigi(len(piano.decrementi) == len(piano.destinazioni))
    termine(ramo, piano.passo)
    l.esigi(tuple(chiamate) == piano.destinazioni)
    l.esigi(tuple(argomenti) == piano.argomenti)
    l.esigi(tuple(secondi) == piano.secondi)


def _grafo(l, programma):
    """Ricostruisci i confini delle firme e l'ordine lessicale delle fasi."""
    piano = programma.sospese
    gruppo = piano.gruppo
    if piano.ingresso is not None:
        # La pubblica non crea una cornice. L'argomento viene calcolato
        # nel suo ambiente, poi i registri passano alla prima privata.
        l.esigi(gruppo and gruppo == programma.funzioni and programma.misura is None)
        l.esigi(programma.nome not in {f.nome for f in gruppo})
        l.esigi(not programma.sequenza and (programma.aggregati or programma.ritorno == "Intero"))
        l.esigi(1 <= len(programma.parametri) <= 256 and programma.corpo.op == "chiamata")
        l.esigi(programma.corpo.valore == piano.ingresso == gruppo[0].nome)
        l.esigi(len(programma.corpo.argomenti) == len(gruppo[0].parametri))
        if programma.aggregati:
            l.esigi(programma.tipi_uscita == gruppo[0].tipi_uscita)
            proiezioni = gruppo[0].proiezioni or (gruppo[0].nome,)
            l.esigi(len(proiezioni) == len(programma.componenti) + 1)
            for nome, nodo in zip(proiezioni, (programma.corpo, *programma.componenti)):
                l.esigi(nodo.op == "chiamata" and nodo.valore == nome
                        and nodo.argomenti == programma.corpo.argomenti)
        l.esigi(all(_intero(dato, programma.parametri) for dato in programma.corpo.argomenti))
        l.esigi(replace(piano, gruppo=(), ingresso=None) == gruppo[0].sospese)
    elif gruppo:
        ingresso = replace(programma, funzioni=(), sospese=replace(piano, gruppo=()))
        l.esigi(gruppo == (ingresso, *programma.funzioni))
    else:
        l.esigi(not programma.funzioni)
        gruppo = (programma,)
    nomi = {f.nome: len(f.parametri) for f in gruppo}
    l.esigi(len(nomi) == len(gruppo))
    generale = bool(piano.argomenti)
    l.esigi(all(1 <= n <= 256 for n in nomi.values()))
    l.esigi(generale or (len(set(nomi.values())) == 1 and max(*nomi.values(), len(programma.parametri)) <= 2))
    for funzione in gruppo:
        l.esigi(funzione.sospese is not None and not funzione.sospese.gruppo
                and funzione.sospese.ingresso is None)
        l.esigi(funzione.misura is not None
                and bool(funzione.sospese.argomenti) == generale)
        if generale:
            l.esigi(_intero(funzione.misura, funzione.parametri))
        else:
            l.esigi(funzione.misura.op == "nome" and funzione.misura.valore == funzione.parametri[0])
        if programma.aggregati:
            l.esigi(generale and funzione.aggregati and funzione.sospese.basi)
            _ordine_composto(l, funzione, {f.nome: f for f in gruppo})
        else:
            l.esigi(not funzione.sospese.basi and not funzione.sospese.passi)
            _ordine(l, funzione, nomi)
    massimo = max(len(f.sospese.destinazioni) for f in gruppo)
    # Parametri, fase e risultati precedenti. L’ultimo risultato
    # riusa lo spazio della fase quando non esistono più chiamate differite.
    if programma.aggregati:
        esiti = {f.nome: len(f.sospese.basi) for f in gruppo}
        parole = max(1 + len(f.parametri) + sum(esiti[d] for d in f.sospese.destinazioni)
                     for f in gruppo)
    else:
        parole = max(len(f.parametri) + len(f.sospese.destinazioni) for f in gruppo)
    byte = max(32, ((8 * parole + 15) // 16) * 16)
    # Il primo vincolo riguarda la ricostruzione delle firme, il secondo
    # l'immediato delle istruzioni CMP che selezionano una fase del gruppo.
    l.esigi(parole - 1 <= _PAROLE_SOSPESE)
    l.esigi(sum(len(f.sospese.destinazioni) for f in gruppo) <= 4096)
    l.esigi(all(f.sospese.cornice == byte for f in gruppo))
    return gruppo, massimo, byte


def controlla_sospese(testo, programma):
    errore, requisito, limite, uscita = controlla_salti(testo, messaggi=True)
    l = _Lettura(testo, 0, errore, limite, programma.parametri, estendi=True)
    gruppo, massimo, byte = _grafo(l, programma)
    grande = byte >= 4096

    def dimensione(registro, atteso):
        # Decodifica MOVZ e l'eventuale MOVK della metà alta. L'indice
        # effettivo è in byte quando STR usa un registro senza scalatura.
        bassa = l.leggi()
        l.esigi(bassa & 0xFFE0001F == 0xD2800000 | registro)
        valore = (bassa >> 5) & 65535
        if atteso >= 65536:
            alta = l.leggi()
            l.esigi(alta & 0xFFE0001F == 0xF2A00000 | registro)
            valore += ((alta >> 5) & 65535) * 65536
        l.esigi(valore == atteso)

    def salva_parola(posizione):
        l.esigi(0 <= posizione and 8 * (posizione + 1) <= byte)
        if posizione < 4096:
            l.attendi(0xF9000320 | posizione << 10)
        else:
            dimensione(1, 8 * posizione)
            l.attendi(0xF8216B20)  # STR x0, [x25, x1]

    avanti = 0x8B1A0339 if grande else 0x91000339 | byte << 10
    indietro = 0xCB1A0339 if grande else 0xD1000339 | byte << 10
    quanti = len(gruppo[0].parametri)
    larghezze = tuple(len(f.parametri) for f in gruppo)
    composta = programma.aggregati
    esiti = {f.nome: len(f.sospese.basi) for f in gruppo} if composta else {}
    blocco = composta or max(larghezze) > 4 or len(set(larghezze)) > 1
    parole_dati = 2 * ((max(larghezze) + 1) // 2) if blocco else 0
    parole_esito = 2 * ((max(esiti.values(), default=0) + 1) // 2)
    spazio_blocco = 8 * (parole_dati + parole_esito)
    generale = bool(programma.sospese.argomenti)
    pubblici = len(programma.parametri)
    estesa = generale or quanti == 2 or len(gruppo) > 1 or massimo > 2
    piano = gruppo[0].sospese
    parti = []
    dati = programma.corpo.argomenti if programma.sospese.ingresso is not None else ()
    identica = len(dati) == len(programma.parametri) and all(
        dato.op == "nome" and dato.valore == nome and not dato.argomenti
        for dato, nome in zip(dati, programma.parametri))
    prepara = bool(dati) and (not identica or pubblici > 2)
    if dati:
        registri = ", ".join(f"x{i}" for i in _DATI[:quanti]) if generale else ("x19 e x21" if quanti == 2 else "x19")
        if blocco:
            registri = "un blocco con base x20"
        parti.append(f"; Ingresso diretto da {programma.nome} a {gruppo[0].nome} in {registri}, senza cornice.\n")
    collegamenti = []
    ingressi = {}

    def ambiente(funzione):
        l.parametri(funzione.parametri, blocco)
        if generale and not blocco:
            l.estesi = False
            l.registri = dict(zip(funzione.parametri, _DATI))

    def calcolo(nome, espressione, *, ripristina=False):
        inizio = l.indice
        partenza = l.occupata
        if ripristina:
            l.secondo(espressione, 0xAA0003F5, 0xF84107F3)
        else:
            l.espressione(espressione)
        l.esigi(l.occupata == partenza)
        parti.append(f"; {nome}\n" + verifica(l.registri, l.coppie, l.indice - inizio))
        l.coppie = []

    def trasferisci(nome, valori):
        if blocco:
            for i, valore in enumerate(valori):
                calcolo(f"{nome}, argomento {i + 1}", valore)
                l.attendi(0xF90003E0 | i << 10)  # STR x0, [sp, #8*i]
            l.attendi(0x910003F4)  # MOV x20, sp
            return
        # I depositi allineati non cambiano la vista x20 dell'ingresso pubblico.
        # Ogni dato vede ancora tutti i registri del padre.
        for i, valore in enumerate(valori, 1):
            calcolo(f"{nome}, argomento {i}", valore)
            l.attendi(0xF81F0FE0)
            l.occupata += 16
            l.massimo = max(l.massimo, l.occupata)
        for registro in reversed(_DATI[:quanti]):
            l.attendi(0xF84107E0 | registro)
            l.occupata -= 16
        l.esigi(l.occupata == 0)

    def risultato(nome, espressioni):
        for i, nodo in enumerate(espressioni):
            calcolo(f"{nome}, parola {i + 1}", nodo)
            l.attendi(0xF90003E0 | (parole_dati + i) << 10)

    def discesa(funzione, indice):
        firma = funzione.sospese
        if generale:
            if composta:
                if indice == 0:
                    l.parametri(funzione.parametri, True)
                if firma.condizioni and firma.condizioni[indice] is not None:
                    calcolo(f"Guardia di {funzione.nome}, figlio {indice + 1}", firma.condizioni[indice])
                    l.attendi(0xF100001F)
                    attiva = l.salto(1)
                    for i in range(esiti[firma.destinazioni[indice]]):
                        l.attendi(0xF90003FF | (parole_dati + i) << 10)
                    ritorni.append(l.salto())
                    l.esigi(l.indice == attiva)
            else:
                ambiente(funzione)
            trasferisci(f"Discesa da {funzione.nome}, figlio {indice + 1}", firma.argomenti[indice])
            collegamenti.append((l.salto(), firma.destinazioni[indice]))
            return
        if quanti == 2:
            # Il padre è già salvato. Entrambi i vecchi argomenti restano
            # disponibili fino all'ultima istruzione che produce il secondo.
            l.parametri(funzione.parametri)
            calcolo(f"Secondo dato di {funzione.nome}, figlio {indice + 1}", firma.secondi[indice])
            l.attendi(0xAA0003F5)  # MOV x21, x0
        l.numero(firma.decrementi[indice])
        l.attendi(0xEB000273)  # SUBS x19, x19, x0
        l.esigi(l.salto(3) == errore)
        collegamenti.append((l.salto(), firma.destinazioni[indice]))

    def capienza():
        l.numero((2**63 - 1) // byte - 1)
        l.attendi(0xEB0002FF if generale else 0xEB00027F)
        l.esigi(l.salto(8) == errore)

    uscite = 1 + len(programma.componenti) if composta else int(pubblici > 2)
    posizione_uscita = 32 + 16 * ((pubblici + 1) // 2)
    l.spazio = posizione_uscita + 16 * ((uscite + 1) // 2) if uscite else 32
    if composta:
        l.esigi(1 <= uscite == esiti[gruppo[0].nome] <= 128 and max(esiti.values()) <= 128)
        l.parametri(programma.parametri, True)
    l.esigi(l.ingressi(uscite) == errore)
    if not prepara and not generale:
        # La delega identità conserva la sequenza della funzione autonoma.
        capienza()
    calcolo(f"Dominio iniziale di {programma.nome}", programma.richiede)
    l.attendi(0xF100001F)
    l.esigi(l.salto(0) == requisito)
    if generale:
        if blocco:
            l.attendi(0xD10003FF | spazio_blocco << 10)
            l.occupata = l.massimo = spazio_blocco
        if prepara or (dati and blocco):
            trasferisci(f"Ingresso di {gruppo[0].nome}", dati)
        elif blocco and not uscite:
            l.attendi(0xF90003F3)
            if pubblici == 2:
                l.attendi(0xF90007F5)
            l.attendi(0x910003F4)
        elif blocco:
            for i in range(quanti):
                l.attendi(0xF9400280 | i << 10, 0xF90003E0 | i << 10)
            l.attendi(0x910003F4)
        elif pubblici > 2:
            for indice, registro in enumerate(_DATI[:quanti]):
                l.attendi(0xF9400280 | indice << 10 | registro)
        ambiente(gruppo[0])
        calcolo(f"Misura iniziale di {gruppo[0].nome}", gruppo[0].misura)
        l.attendi(0xAA0003F7)  # MOV x23, x0
        capienza()
    elif prepara:
        calcolo(f"Argomento iniziale per {gruppo[0].nome}", dati[0])
        if quanti == 2:
            calcolo(f"Secondo argomento per {gruppo[0].nome}", dati[1], ripristina=True)
        else:
            l.attendi(0xAA0003F3)  # MOV x19, x0 prima del limite e di mmap
        capienza()

    # x24 è la lunghezza arrotondata a celle intere. L'area è anonima,
    # privata, leggibile e scrivibile. Escludi errore e riporto prima degli STP.
    l.attendi(0x910006F8 if generale else 0x91000678)
    if grande:
        dimensione(26, byte)
        l.attendi(0x9B1A7F18)  # MUL x24, x24, x26
    elif byte > 32:
        l.attendi(0xD2800001 | byte << 5)
        l.attendi(0x9B017F18)  # MUL x24, x24, x1
    else:
        l.attendi(0xD37BEB18)
    l.attendi(0xD2800000, 0xAA1803E1, 0xD2800062, 0xD2820043,
              0x92800004, 0xD2800005, 0xD28018B0, 0xD4001001)
    l.esigi(l.salto(2) == errore)
    l.attendi(0xAA0003FB, 0xAA0003F9, 0xAB18037C)
    l.esigi(l.salto(2) == errore)

    ritorni = []
    fasi = []
    for funzione in gruppo:
        firma = funzione.sospese
        ambiente(funzione)
        ingressi[funzione.nome] = l.indice
        calcolo(f"Guardia terminale di {funzione.nome}", firma.guardia)
        l.attendi(0xF100001F)
        sospendi = l.salto(0)
        if composta:
            risultato(f"Caso terminale di {funzione.nome}", firma.basi)
        else:
            calcolo(f"Caso terminale di {funzione.nome}", firma.base)
        ritorni.append(l.salto())
        l.esigi(l.indice == sospendi)
        l.attendi(0xCB190380, 0xEB1A001F if grande else 0xF100001F | byte << 10)
        l.esigi(l.salto(3) == errore)
        if estesa:
            l.attendi(0xD2800016 | len(fasi) << 5)
            if blocco:
                l.attendi(0xF9000336)
                for i in range(len(funzione.parametri)):
                    l.attendi(0xF9400280 | i << 10, 0xF9000320 | (i + 1) << 10)
                # Anche il primo figlio deve leggere la copia del padre.
                # La destinazione dei nuovi dati è il blocco corrente su SP.
                l.attendi(0x91002334)  # ADD x20, x25, #8
            elif quanti >= 2:
                l.attendi(0xA9005733)
                if quanti == 3:
                    l.attendi(0xF9000B2C)
                elif quanti == 4:
                    l.attendi(0xA901372C)
                l.attendi(0xF9000336 | quanti << 10)
            else:
                l.attendi(0xA9005B33)
            l.attendi(avanti)
            fasi.extend((funzione, i) for i in range(len(firma.destinazioni)))
        else:
            l.attendi(0xA8817F33, 0xA8817F3F)
        discesa(funzione, 0)

    # La radice esce senza leggere la cima. Il ripristino del padre
    # precede ogni uso del parametro nel passo o nelle discese successive.
    ritorno = l.indice
    l.attendi(0xCB1B0321, 0xF100003F)
    radice = l.salto(0)
    l.attendi(0xEB1A003F if grande else 0xF100003F | byte << 10)
    l.esigi(l.salto(3) == errore)
    l.attendi(indietro)
    if estesa:
        if blocco:
            l.attendi(0xF9400336, 0x91002334)
        elif quanti >= 2:
            l.attendi(0xA9405733)
            if quanti == 3:
                l.attendi(0xF9400B2C)
            elif quanti == 4:
                l.attendi(0xA941372C)
            l.attendi(0xF9400336 | quanti << 10)
        else:
            l.attendi(0xA9405B33)
        riprese = []
        for fase in range(len(fasi)):
            l.attendi(0xF10002DF | fase << 10)
            riprese.append(l.salto(0))
        l.esigi(l.salto() == errore)
        for fase, (funzione, indice) in enumerate(fasi):
            l.esigi(l.indice == riprese[fase])
            firma = funzione.sospese
            figli = len(firma.destinazioni)
            marcatore = 0 if blocco else quanti
            if composta:
                # Le fasi dello stesso padre sono contigue. La parola di fase
                # precede x20: ogni deposito verificato estende la vista di uno.
                if indice == 0:
                    l.parametri(funzione.parametri, True)
                parole = esiti[firma.destinazioni[indice]]
                for i in range(parole):
                    posizione = len(l.posizioni) + 1
                    l.attendi(0xF94003E0 | (parole_dati + i) << 10)
                    salva_parola(posizione)
                    nome = f"figlio{posizione - len(funzione.parametri)}$"
                    l.esigi(posizione <= _PAROLE_SOSPESE and nome not in l.posizioni)
                    l.posizioni[nome] = posizione - 1
                if indice + 1 < figli:
                    l.attendi(0xD2800016 | (fase + 1) << 5, 0xF9000336, avanti)
                    discesa(funzione, indice + 1)
                    continue
                risultato(f"Ripresa di {funzione.nome}", firma.passi)
                l.esigi(l.salto() == ritorno)
            elif indice + 1 < figli:
                posizione = len(funzione.parametri) + 1 + indice
                salva_parola(posizione)
                l.attendi(0xD2800016 | (fase + 1) << 5,
                          0xF9000336 | marcatore << 10, avanti)
                discesa(funzione, indice + 1)
            else:
                l.attendi(0xF9000320 | marcatore << 10, 0xAA1903F4)
                precedenti = tuple(f"figlio{i}$" for i in range(1, figli))
                ultimo = f"figlio{figli}$"
                nomi = (ultimo, *funzione.parametri) if blocco else (*funzione.parametri, ultimo)
                l.parametri((*nomi, *precedenti), True, sospese=True)
                calcolo(f"Ripresa di {funzione.nome}", firma.passo)
                l.esigi(l.salto() == ritorno)
    else:
        l.attendi(0xA9405733)
        l.registri["figlio1$"] = 21
        if len(piano.decrementi) == 2:
            l.attendi(0xF9400B36, 0xF10002DF)
            unisci = l.salto(1)
            l.attendi(0xF9000720, 0xD2800036, 0xF9000B36, 0x91008339)
            discesa(gruppo[0], 1)
            l.esigi(l.indice == unisci)
            l.attendi(0xAA0003F6)
            l.registri["figlio2$"] = 22
        else:
            l.attendi(0xAA0003F5)
        calcolo("Ripresa del padre", piano.passo)
        l.esigi(l.salto() == ritorno)
    l.esigi(all(meta == ritorno for meta in ritorni))
    l.esigi(all(indirizzo == ingressi[nome] for indirizzo, nome in collegamenti))

    l.esigi(l.indice == radice)
    if composta:
        for i in range(uscite):
            parola = (posizione_uscita + spazio_blocco) // 8 + i
            l.attendi(0xF94003E0 | (parole_dati + i) << 10, 0xF90003E0 | parola << 10)
    else:
        l.attendi(0xAA0003F3)
    l.attendi(0xAA1B03E0, 0xAA1803E1, 0xD2800930, 0xD4001001)
    l.esigi(l.salto(2) == errore)
    if not composta:
        l.attendi(0xAA1303E0)
    if blocco:
        l.attendi(0x910003FF | spazio_blocco << 10)
        l.occupata -= spazio_blocco
        l.esigi(l.occupata == 0)
    if uscite and not composta:
        l.attendi(0xF90003E0 | (posizione_uscita // 8) << 10)
    l.esigi(l.stampa(False, uscite, posizione_uscita) == uscita)
    l.esigi(l.indice == errore)
    arita = tuple(len(f.sospese.destinazioni) for f in gruppo)
    ampiezze = tuple(tuple(esiti[meta] for meta in f.sospese.destinazioni)
                     for f in gruppo) if composta else ()
    condizioni = tuple(c is not None for f in gruppo
                       for c in (f.sospese.condizioni or (None,) * len(f.sospese.destinazioni)))
    parti.append(verifica_memoria(l.massimo, byte, arita, larghezze,
                                  generale=generale, pubblici=pubblici, esiti=ampiezze, uscite=uscite,
                                  condizioni=condizioni if any(condizioni) else ()))
    if blocco:
        registri = f"; Blocco dati di {spazio_blocco} byte a SP, x20 base, x22 fase, x23 misura, x24 spazio,\n"
    elif generale:
        nomi = ", ".join(f"x{i}" for i in _DATI[:quanti])
        registri = f"; Parametri in {nomi}. x23 misura iniziale, x22 fase, x20 base. x24 spazio,\n"
    elif estesa:
        registri = "; x19 misura, x22 fase, x20 cursore o base della cornice. x24 spazio,\n"
    else:
        registri = "; x19 parametro, x20 cursore, x21 primo esito, x22 fase o secondo esito. x24 spazio,\n"
    if not generale and quanti == 2:
        parti.insert(0, "; x21 secondo parametro del padre a 8 byte dalla base. Fase a 16 byte.\n")
    elif not generale and len(programma.parametri) == 2 and estesa:
        parti.insert(0, "; x21 secondo parametro pubblico fino al trasferimento della misura.\n")
    if grande:
        parti.insert(0, f"; x26 conserva il passo di {byte} byte tra due cornici, inclusa la fase.\n")
    titolo = (
        f"; Pila massima: {l.spazio + l.massimo} byte, inclusi {l.spazio} byte di ingresso e uscita.\n"
        f"; Memoria privata: {byte} × (misura iniziale + 1) byte. CPU scalare ARM64.\n"
        f"{registri}"
        "; x25 prima libera, x27 base, x28 limite escluso. SP allineato e ripristinato.\n"
        "; x0…x10, x16 e NZCV per lettura, calcolo e sistema.\n"
        "; Nessun BL ricorsivo. x18, x30 e registri vettoriali preservati.\n"
    )
    return titolo + "(reset)\n".join(parti)

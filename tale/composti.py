# SPDX-License-Identifier: Apache-2.0
"""Specializza le firme e riconduce ogni componente agli alberi scalari di TALE."""

from dataclasses import replace

from .espressioni import Espressioni
from .modello import _dimensione, _errore, _FUNZIONI, _NODI
from .specializza import Valore, _nodo, _numero, _unisci, genera
from .tipi import Catalogo, dichiarazioni


def _scelta(dove, test, vero, falso):
    falso.esigi(dove, vero.tipo)
    return Valore(vero.tipo, tuple(_nodo(dove, "se", test, a, b)
                                  for a, b in zip(vero.parti, falso.parti)))


def _zero(dove, dato, tipo):
    if tipo == "Logico":
        return _nodo(dove, "non", dato)
    return _nodo(dove, "=", dato, _numero(dove, 0))


def _adatta(dove, dati, fonte, meta):
    """Sposta le foglie per percorso, conservando anche i campi dopo la coda."""
    if fonte is meta or fonte.percorsi == meta.percorsi:
        return dati, ()
    valori = dict(zip(fonte.percorsi, dati))
    parti = []
    for chiave, tipo in zip(meta.percorsi, meta.foglie):
        dato = valori.pop(chiave, None)
        if dato is None:
            zero = _numero(dove, 0)
            dato = zero if tipo == "Intero" else _nodo(dove, "!=", zero, zero)
        parti.append(dato)
    # Oltre alle foglie rimosse controlla il caso del nodo terminale.
    verifiche = [_zero(dove, valori[chiave], t) for chiave, t in zip(fonte.percorsi, fonte.foglie)
                 if chiave in valori]
    terminali = {fonte.percorsi[i] for i in fonte.termini}
    for indice in meta.termini:
        if meta.percorsi[indice] not in terminali:
            verifiche.append(_zero(dove, parti[indice], "Intero"))
    return tuple(parti), verifiche


class Modulo:
    def __init__(self, lettore, tipi, firme, *, espandi=True):
        self.lettore = lettore
        self.tipi = tipi
        self.catalogo = Catalogo(tipi, espandi=espandi)
        self.firme = firme
        self.istanze = {}
        self.attive = set()
        self.programmi = []

    def foglie(self, tipo):
        return self.catalogo.schema(tipo).foglie

    def percorsi(self, tipo, nome):
        for cammino in self.catalogo.schema(tipo).percorsi:
            yield nome + cammino

    def separa(self, valore):
        # Un ramo interno ha meno spazio per la ricorsione. Quando diventa
        # un valore autonomo, ripristina le posizioni mancanti con il caso zero.
        schema = self.catalogo.schema(valore.tipo)
        for indice, (nome, figlio, inizio) in enumerate(schema.figli):
            if figlio is None:
                parte = Valore("", ())
            else:
                parole = valore.parti[inizio:inizio + len(figlio.foglie)]
                intero = self.catalogo.schema(figlio.tipo)
                parti, _ = _adatta(valore.parti[0], parole, figlio, intero)
                parte = Valore(figlio.tipo, parti)
            yield indice, nome, parte

    def dominio(self, origine, dato):
        """Un controllo per indice e per area inattiva, anche nelle code annidate."""
        schema = self.catalogo.schema(dato.tipo)
        yield from self._vincoli(origine, schema, dato.parti)

    def _vincoli(self, origine, schema, parti):
        if schema.chiuso:
            yield _nodo(origine, "=", parti[0], _numero(origine, 0))
            return
        variante = self.catalogo.forma(schema.tipo) == "variante"
        if variante:
            etichetta = parti[0]
            yield _nodo(origine, ">=", etichetta, _numero(origine, 0))
            yield _nodo(origine, "<", etichetta, _numero(origine, len(schema.figli)))
        for indice, (_, figlio, inizio) in enumerate(schema.figli):
            if figlio is None:
                continue
            dati = parti[inizio:inizio + len(figlio.foglie)]
            if variante:
                # Se il primo caso è senza dato, la sua etichetta nulla
                # impone a sua volta lo zero a tutte le parti discendenti.
                attivo = _nodo(origine, "=", etichetta, _numero(origine, indice))
                yield _nodo(origine, "o", attivo, _unisci(origine,
                            self._inattivi(origine, figlio, dati)))
            yield from self._vincoli(origine, figlio, dati)

    def _inattivi(self, origine, schema, parti):
        if self.catalogo.forma(schema.tipo) == "struttura":
            for _, figlio, inizio in schema.figli:
                fine = inizio + len(figlio.foglie)
                yield from self._inattivi(origine, figlio, parti[inizio:fine])
            return
        for parola, tipo in zip(parti, schema.foglie):
            yield _zero(origine, parola, tipo)
            if schema.chiuso or (schema.figli and schema.figli[0][1] is None):
                break

    def istanzia(self, origine, nome, tipi):
        if nome not in self.firme:
            _errore(origine, f"non conosco la funzione «{nome}».")
        firma = self.firme[nome]
        if len(tipi) != len(firma.generico):
            _errore(origine, f"«{nome}» richiede {len(firma.generico)} argomenti di tipo.")
        if nome in self.attive and (not firma.misura or (nome, tipi) not in self.istanze):
            _errore(origine, f"chiamata ciclica a «{nome}».")
        chiave = nome, tipi
        if chiave not in self.istanze:
            if len(self.istanze) >= _FUNZIONI:
                _errore(origine, "troppe specializzazioni di funzione.")
            self.attive.add(nome)
            ambiente = dict(zip(firma.generico, tipi))
            istanza = Istanza(self, firma, ambiente)
            self.istanze[chiave] = istanza
            genera(istanza)
            self.attive.remove(nome)
        return self.istanze[chiave]


class Istanza:
    def __init__(self, modulo, firma, ambiente):
        self.modulo = modulo
        self.indice = len(modulo.istanze) + 1
        self.firma = firma
        self.ambiente = ambiente
        self.catalogo = modulo.catalogo
        self.parametri = {nome: self.tipo(t, firma.nome) for nome, t in firma.parametri}
        self.ritorno = self.tipo(firma.ritorno, firma.nome)
        self.costo = 0
        self.nomi = []
        self.obblighi = []
        self.percorso = ()
        if firma.pubblica and "Logico" in (*self.parametri.values(), self.ritorno):
            _errore(firma.nome, "per un dato logico pubblico usa un campo o un caso di variante.")

    def tipo(self, testo, dove):
        return self.catalogo.tipo(testo, self.ambiente, dove)

    def albero(self, parole):
        lettore = Espressioni("", self.modulo.lettore.scansiona)
        # Un legame ricorsivo condiviso conserva la posizione della visita.
        lettore.visite_condivise = bool(self.firma.misura)
        lettore.tipi = self.modulo.tipi
        lettore.firme = self.modulo.firme
        lettore.generici = set(self.ambiente)
        lettore.parametri = set(self.parametri)
        lettore.costanti = self.modulo.lettore.costanti
        lettore.predicati = self.modulo.lettore.predicati
        lettore.dichiarati = self.modulo.lettore.dichiarati
        lettore.attuale = parole[0]._replace(testo="{")
        lettore.parole = iter([*parole, parole[-1]._replace(testo="}"), parole[-1]._replace(testo="")])
        radice = lettore.blocco()
        lettore.concludi_arena()
        self.costo += lettore.nodi
        if self.costo > _NODI:
            _errore(radice, f"la funzione supera il limite di {_NODI} nodi.")
        _dimensione(radice)
        return radice

    def costruisci(self, nodo, dati):
        scritto, nomi = nodo.valore
        tipo = self.tipo(scritto, nodo)
        if self.catalogo.forma(tipo) != nodo.op:
            _errore(nodo, f"«{tipo}» non è una {nodo.op}.")
        membri = self.catalogo.membri(tipo)
        if nodo.op == "struttura":
            campi = dict(zip(nomi, dati))
            if membri.keys() != campi.keys() or len(campi) != len(dati):
                _errore(nodo, f"servono tutti e soli i campi di «{tipo}» una volta ciascuno.")
            parti = []
            for nome, atteso in membri.items():
                parti.extend(campi[nome].esigi(nodo, atteso).parti)
            return Valore(tipo, tuple(parti))

        if nomi not in membri:
            _errore(nodo, f"«{tipo}» non ha il caso «{nomi}».")
        if len(dati) != int(bool(membri[nomi])):
            _errore(nodo, f"numero di dati errato per il caso «{nomi}».")
        parti = [_numero(nodo, tuple(membri).index(nomi))]
        for caso, figlio, _ in self.catalogo.schema(tipo).figli:
            if figlio is None:
                continue
            if caso == nomi:
                valore = dati[0].esigi(nodo, figlio.tipo)
                intero = self.catalogo.schema(figlio.tipo)
                adattate, controlli = _adatta(nodo, valore.parti, intero, figlio)
                if controlli:
                    self.obblighi.append((nodo, self.percorso, _unisci(nodo, controlli)))
                parti.extend(adattate)
            else:
                for foglia in figlio.foglie:
                    zero = _numero(nodo, 0)
                    parti.append(zero if foglia == "Intero" else _nodo(nodo, "!=", zero, zero))
        return Valore(tipo, tuple(parti))

    def sotto(self, condizione, espressione, nomi):
        """Un costruttore deve avere spazio soltanto nel ramo che lo esegue."""
        prima = self.percorso
        self.percorso = (*prima, condizione)
        try:
            return self.valuta(espressione, nomi)
        finally:
            self.percorso = prima

    def esamina(self, nodo, nomi):
        soggetto, *rami = nodo.argomenti
        dato = self.valuta(soggetto, nomi)
        if self.catalogo.forma(dato.tipo) != "variante":
            _errore(soggetto, "i casi con nome richiedono una variante.")
        casi = {nome: (i, parte) for i, nome, parte in self.modulo.separa(dato)}
        scelte = []
        for (nome, legame), ramo in zip(nodo.valore, rami):
            if nome not in casi:
                _errore(ramo, f"caso «{nome}» sconosciuto o ripetuto.")
            indice, parte = casi.pop(nome)
            if bool(legame) != bool(parte.tipo):
                _errore(ramo, f"controlla il dato del caso «{nome}».")
            locali = dict(nomi)
            if legame:
                locali[legame] = parte
            test = _nodo(ramo, "=", dato.parti[0], _numero(ramo, indice))
            scelte.append((test, self.sotto(test, ramo, locali)))
        if casi:
            _errore(nodo, f"manca il caso «{next(iter(casi))}».")
        _, valore = scelte.pop()
        for test, ramo in reversed(scelte):
            valore = _scelta(nodo, test, ramo, valore)
        return valore

    def chiama(self, nodo, dati):
        if nodo.op == "istanza":
            nome, scritti = nodo.valore
            tipi = tuple(self.tipo(t, nodo) for t in scritti)
        else:
            nome, tipi = nodo.valore, ()
        funzione = self.modulo.istanzia(nodo, nome, tipi)
        if funzione.firma.pubblica and not (self.firma.misura and funzione.firma.misura):
            _errore(nodo, "si possono chiamare solo funzioni private.")
        if len(dati) != len(funzione.parametri):
            _errore(nodo, f"numero di argomenti errato per «{nome}».")
        argomenti = []
        for dato, tipo in zip(dati, funzione.parametri.values()):
            dato.esigi(nodo, tipo)
            for parte, foglia in zip(dato.parti, self.modulo.foglie(tipo)):
                if foglia == "Logico":
                    parte = _nodo(nodo, "se", parte, _numero(nodo, 1), _numero(nodo, 0))
                argomenti.append(parte)
        parti = tuple(_nodo(nodo, "chiamata", *argomenti, valore=n) for n in funzione.nomi)
        return Valore(funzione.ritorno, parti)

    def valuta(self, nodo, nomi):
        op = nodo.op
        if op in ("nome", "vincolo"):
            if nodo.valore not in nomi:
                _errore(nodo, f"non conosco il nome «{nodo.valore}».")
            return nomi[nodo.valore]
        if op == "numero":
            return Valore("Intero", (nodo,))
        if op == "esamina":
            return self.esamina(nodo, nomi)
        if op in ("se", "e", "o"):
            primo, secondo, *coda = nodo.argomenti
            test = self.valuta(primo, nomi).singolo(primo, "Logico")
            inverso = _nodo(nodo, "non", test)
            destro = self.sotto(inverso if op == "o" else test, secondo, nomi)
            if op == "se":
                return _scelta(nodo, test, destro, self.sotto(inverso, coda[0], nomi))
            parte = destro.singolo(secondo, "Logico")
            return Valore("Logico", (_nodo(nodo, op, test, parte),))
        dati = [self.valuta(a, nomi) for a in nodo.argomenti]
        if op in ("variante", "struttura"):
            return self.costruisci(nodo, dati)
        if op == "campo":
            base = dati[0]
            if self.catalogo.forma(base.tipo) == "struttura":
                for _, nome, valore in self.modulo.separa(base):
                    if nome == nodo.valore:
                        return valore
            _errore(nodo, f"«{base.tipo}» non ha il campo «{nodo.valore}».")
        if op in ("istanza", "chiamata"):
            return self.chiama(nodo, dati)
        if op in ("=", "!="):
            primo, secondo = dati
            secondo.esigi(nodo, primo.tipo)
            uguali = _unisci(nodo, (_nodo(nodo, "=", a, b)
                                    for a, b in zip(primo.parti, secondo.parti)))
            return Valore("Logico", (uguali if op == "=" else _nodo(nodo, "non", uguali),))
        atteso = "Logico" if op in ("non", "e", "o") else "Intero"
        scalari = tuple(d.singolo(a, atteso) for d, a in zip(dati, nodo.argomenti))
        ritorno = "Intero" if op in ("+", "-", "*", "neg") else "Logico"
        return Valore(ritorno, (replace(nodo, argomenti=scalari),))


def specializza(lettore, parole):
    tipi, firme = dichiarazioni(parole, lettore.delimitatori, lettore.confini, lettore.ruoli, lettore.fasi)
    from .alberi import albero
    from .catene import catena
    dinamica = albero(lettore, tipi, firme) or catena(lettore, tipi, firme)
    if dinamica:
        yield True, dinamica[0], dinamica[1]
        return
    modulo = Modulo(lettore, tipi, firme)
    for nome, firma in firme.items():
        if nome in lettore.costanti or nome in lettore.predicati:
            _errore(firma.nome, f"«{nome}» è già in uso.")
        if firma.pubblica and firma.generico:
            _errore(firma.nome, "la funzione pubblica deve avere una firma concreta.")
        for parametro, _ in firma.parametri:
            if parametro in tipi or parametro in firma.generico or parametro in firme:
                _errore(firma.nome, f"il parametro «{parametro}» è già in uso.")
        if not firma.generico:
            modulo.istanzia(firma.nome, nome, ())
    for nome, firma in firme.items():
        if firma.generico and not any(n == nome for n, _ in modulo.istanze):
            _errore(firma.nome, f"manca un uso concreto di «{nome}».")
    yield from modulo.programmi

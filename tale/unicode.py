# SPDX-License-Identifier: Apache-2.0
"""Memoria e tabelle del lettore. I cicli sul documento girano nei nastri TALE."""

from functools import lru_cache
import re
from struct import Struct
from unicodedata import combining, decomposition

from .coppie_unicode import coppie


# Un solo prefisso ASCII può partecipare alla composizione.
_TRATTI = re.compile(r"[\x00-\x7f]?[^\x00-\x7f]+")
_CELLA = Struct("<4q")
_INGRESSO = Struct("<17q")
_USCITA = Struct("<9q")


def _nastro(canale, dati):
    if not 1 <= len(dati) // 32 <= 131072 or len(dati) % 32:
        raise ValueError("Il nastro richiede da 1 a 131072 celle complete.")
    return canale.richiesta(dati, len(dati), numero=len(dati) // 32)


def decodifica(canale, dati):
    """Il passo TALE sceglie la prossima finestra e si arresta sul primo rifiuto."""
    if dati.isascii():
        return str(dati, "ascii")
    # Ciascun tratto ASCII è identità. Un solo zero lo rappresenta sul
    # nastro. Delimita le sequenze troncate anche in mezzo al documento.
    parti = re.split(rb"([\x00-\x7f]+)", dati)
    # Il primo esemplare conserva l'ordine degli eventuali rifiuti.
    distinti = tuple(dict.fromkeys(parti[::2]))
    corpo = b"\0".join(distinti)
    finestre = bytearray(len(corpo) * 32)
    for i in range(min(4, len(corpo))):
        finestre[8 * i::32] = corpo[i:] + bytes(i)
    uscita = _nastro(canale, finestre)
    # Le righe visitate portano la marca -1. Nelle altre il terzo campo
    # resta un byte. La serializzazione non sceglie la prossima finestra.
    testo = []
    estensione = 0
    for indice, (codice, quanti, marca, _) in enumerate(_CELLA.iter_unpack(uscita)):
        if marca != -1:
            continue
        if estensione != indice:
            raise ValueError("Finestre UTF-8 non consecutive.")
        if quanti == 0:
            errato = distinti[corpo.count(0, 0, indice)]
            relativo = indice - corpo.rfind(0, 0, indice) - 1
            prima = parti.index(errato)
            origine = sum(map(len, parti[:prima])) + relativo
            raise UnicodeDecodeError("utf-8", dati, origine, origine + 1, "sequenza UTF-8 non valida")
        if not (1 <= quanti <= 4 and 0 <= codice <= 0x10FFFF and not 0xD800 <= codice <= 0xDFFF):
            raise ValueError("Passo UTF-8 fuori dominio.")
        testo.append(chr(codice))
        estensione += quanti
    if estensione != len(corpo):
        raise ValueError("Risposta UTF-8 incompleta.")
    tratti = "".join(testo).split("\0")
    if len(tratti) != len(distinti):
        raise ValueError("Separazione UTF-8 incoerente.")
    decodificati = dict(zip(distinti, tratti))
    parti[::2] = [decodificati[x] for x in parti[::2]]
    for i in range(1, len(parti), 2):
        parti[i] = str(parti[i], "ascii")
    return "".join(parti)


def _mappa(codice):
    """I due termini diretti della banca dati, prima della scelta canonica."""
    indice = codice - 0xAC00
    if 0 <= indice < 11172:
        sillaba, coda = divmod(indice, 28)
        iniziale, vocale = divmod(sillaba, 21)
        return 0, 0, False, 0x1100 + iniziale, 0x1161 + vocale, coda
    dati = decomposition(chr(codice))
    if not dati:
        return 0, 0, False, 0, 0, 0
    compatibile = dati.startswith("<")
    parti = dati.split()[int(compatibile):]
    return int(parti[0], 16), int(parti[1], 16) if len(parti) > 1 else 0, compatibile, 0, 0, 0


@lru_cache(maxsize=1)
def _indice_coppie():
    """Per ogni secondo termine, le righe ammesse, incluse le sillabe Hangul."""
    esiti = {}
    for (a, b), risultato in coppie().items():
        esiti.setdefault(b, []).append((a, b, risultato, 0))
    for b in range(0x1161, 0x1176):
        esiti[b] = [(a, b, 0xAC00 + ((a - 0x1100) * 21 + b - 0x1161) * 28, 0)
                    for a in range(0x1100, 0x1113)]
    for b in range(0x11A8, 0x11C3):
        esiti[b] = [(a, b, a + b - 0x11A7, 0) for a in range(0xAC00, 0xD7A4, 28)]
    return esiti


def _dizionario(secondi):
    # La tabella è una banca dati indicizzata per ricerca binaria. Nessuna
    # proposta dipende dall'ordine con cui gli scalari saranno visitati.
    indice = _indice_coppie()
    righe = sorted(riga for b in secondi for riga in indice.get(b, ()))
    dati = bytearray(len(righe) * 32)
    def riempi(i, it):
        if i <= len(righe):
            riempi(i * 2, it)
            _CELLA.pack_into(dati, 32 * (i - 1), *next(it))
            riempi(i * 2 + 1, it)
    riempi(1, iter(righe))
    return dati


def _dato(codice, proposta=None):
    c = chr(codice)
    dati = _mappa(codice)
    a, b = dati[:2]
    # Proponi anche l'inverso diretto. Il passo TALE accetta il certificato
    # di stabilità solo se la mappa è effettivamente invertibile.
    if proposta is None:
        proposta = coppie().get((a, b), 0) if b else 0
    return (codice, combining(c), c.isspace(), c.isdecimal(), c.isalnum(),
            proposta, *dati, codice in _indice_coppie())


class Trasduttore:
    def __init__(self, servizio, anticipa):
        self.servizio = servizio
        self.anticipa = anticipa
        self.canale = servizio("unicode")
        self._allinea = lru_cache(maxsize=4096)(self._allinea)
        self.scalari = {}
        self._tratto = lru_cache(maxsize=256)(self._tratto)

    def _lotto(self, righe):
        # Una riga di Dato e Memoria per passo. I limiti dei lotti sono
        # indipendenti dalla dimensione della forma canonica decomposta.
        for i in range(0, len(righe), 65536):
            blocco = righe[i:i + 65536]
            dati = b"".join(_INGRESSO.pack(*riga) for riga in blocco)
            esiti = self.canale.esegui(dati)
            yield from _USCITA.iter_unpack(esiti)

    def _carica(self, codici):
        mancanti = set(codici).difference(self.scalari)
        while mancanti:
            richiesti = tuple(mancanti)
            righe = [(*_dato(c), -1, 0, 0, 0) for c in richiesti]
            mancanti.clear()
            for codice, passo in zip(richiesti, self._lotto(righe)):
                self.scalari[codice] = passo
                prima, seconda = passo[6:8]
                if prima != codice:
                    mancanti.add(prima)
                    if seconda:
                        mancanti.add(seconda)
            mancanti.difference_update(self.scalari)

    def _allinea(self, distanza):
        riga = (*_dato(0), -1, 0, 0, distanza)
        return next(self._lotto([riga]))[5]

    def _espandi(self, codici, posizioni):
        """Consegna solo le mappe dirette, incluse le destinazioni transitive."""
        for i in range(0, len(codici), 16384):
            blocco = codici[i:i + 16384]
            yield from self._blocco(blocco, posizioni[i:i + 16384])

    def _blocco(self, codici, posizioni):
        self._carica(codici)
        n = len(codici)
        base = n + 1 + min(4 * n, 98304)
        mappa = {c: base + i for i, c in enumerate(
            c for c, passo in self.scalari.items() if passo[6] != c)}
        righe = bytearray(_CELLA.pack(n, base, 0, 0))
        for codice, origine in zip(codici, posizioni):
            righe.extend(_CELLA.pack(codice, mappa.get(codice, 0), origine, 0))
        righe.extend(bytes(32 * (base - n - 1)))
        for codice in mappa:
            a, b = self.scalari[codice][6:8]
            righe.extend(_CELLA.pack(a, mappa.get(a, 0), b, mappa.get(b, 0)))
        esito = _nastro(self.servizio("espandi"), righe)
        quanti = _CELLA.unpack_from(esito)[0]
        if not n <= quanti < base - n:
            raise ValueError("Espansione canonica fuori dalla riserva.")
        return _CELLA.iter_unpack(memoryview(esito)[(n + 1)*32:(n + 1 + quanti)*32])

    def _in_ordine(self, codici):
        ultima = -1
        for codice in codici:
            classe = self.scalari[codice][3]
            if classe != -1 and classe < ultima:
                return False
            ultima = classe
        return True

    def _normalizza(self, codici):
        """Le classi e la tabella delle coppie sono dati di sola consultazione."""
        n = len(codici)
        in_ordine = self._in_ordine(codici)
        righe = bytearray(_CELLA.pack(n, 0, int(in_ordine), 0))
        for i, codice in enumerate(codici, 1):
            classe = self.scalari[codice][3]
            successivo = i + 1 if in_ordine and i < n else 0
            righe.extend(_CELLA.pack(codice, max(0, classe), successivo, 0))
        if not in_ordine:
            righe.extend(bytes(256 * 32))
            ordinati = _nastro(self.servizio("ordina"), righe)
            righe = bytearray(ordinati[:32 * (n + 1)])
        righe.extend(_dizionario(frozenset(codici)))
        uscita = _nastro(self.servizio("componi"), righe)
        celle = memoryview(uscita).cast("q")
        indice = celle[2]
        composti = []
        # Il ponte serializza la lista prodotta dal nastro, senza decidere
        # quando cambiare la base o quale segno possa attraversare un altro.
        for _ in range(n):
            if not 1 <= indice <= n:
                raise ValueError("Collegamento NFC fuori intervallo.")
            emesso = celle[indice * 4 + 3]
            if emesso:
                composti.append(emesso - 1)
            indice = celle[indice * 4 + 2]
        if indice:
            raise ValueError("Il nastro NFC non termina dopo l'ultimo scalare.")
        return composti

    def _stabile(self, codice):
        passo = self.scalari[codice]
        if not passo[8]:
            return False
        a, b = passo[6:8]
        return a == codice or (self.scalari[a][6] == a and self.scalari[b][6] == b)

    def _tratto(self, testo):
        sorgente = list(map(ord, testo))
        # Un blocco di sole basi stabili non può avere segni da riordinare
        # né una coppia che attraversi il confine fra due basi.
        if all(self._stabile(c) for c in sorgente):
            vista = bytearray()
            for c in sorgente:
                vista.append(self.scalari[c][4])
                vista.extend(b"\x80" * (self._allinea(len(chr(c).encode())) - 1))
            return testo, bytes(vista)
        # Due foglie, la prima di classe zero: nessuna permutazione,
        # nessun segno frapposto. Il passo TALE decide l'unica fusione.
        if len(sorgente) == 2:
            a, b = sorgente
            if (self.scalari[a][3] == -1 and self.scalari[a][6] == a
                    and self.scalari[b][6] == b):
                coppia = coppie().get((a, b), 0)
                if coppia:
                    riga = _dato(b, proposta=coppia)
                    passo = next(self._lotto([(*riga, a, 0, 0, len(testo.encode()))]))
                    if passo[2] == -1:
                        codice = passo[0]
                        self._carica([codice])
                        return chr(codice), bytes([self.scalari[codice][4]]) + b"\x80" * (passo[5] - 1)
        self.anticipa("componi")
        inizio = 0
        posizioni = []
        for c in testo:
            posizioni.append(inizio)
            inizio += len(c.encode())
        if all(self.scalari[c][6] == c for c in sorgente):
            decomposti, origini = sorgente, posizioni
        else:
            self.anticipa("espandi")
            decomposti, origini = [], []
            for codice, _, origine, _ in self._espandi(sorgente, posizioni):
                decomposti.append(codice)
                origini.append(origine)
        origini.append(inizio)
        composti = self._normalizza(decomposti)
        estensione = inizio
        vista = bytearray(b"\x80") * estensione
        inizio = passo = 0
        self._carica(composti)
        # Una coppia di foglie non ha altri livelli da esplorare.
        memoria = []
        for i, codice in enumerate(composti):
            a, b = self.scalari[codice][6:8]
            if a != codice and (self.scalari[a][6] != a or (b and self.scalari[b][6] != b)):
                memoria = [j for _, _, j, _ in self._espandi(composti, range(len(composti)))]
                break
            memoria.append(i)
            if b:
                memoria.append(i)
        for indice in memoria:
            passo += 1
            if passo < len(decomposti) and indice == memoria[passo]:
                continue
            vista[inizio] = self.scalari[composti[indice]][4]
            inizio += self._allinea(max(0, origini[passo] - inizio))
        if inizio != estensione or passo != len(decomposti):
            raise ValueError("Vista Unicode non allineata al sorgente.")
        return "".join(map(chr, composti)), bytes(vista)

    def prepara(self, testo, dati):
        vista = bytearray(dati)
        parti = []
        prima = base = 0
        tratti = list(_TRATTI.finditer(testo))
        self._carica(ord(c) for tratto in tratti for c in tratto[0])
        for tratto in tratti:
            parti.append(testo[prima:tratto.start()])
            base += tratto.start() - prima
            composto, classi = self._tratto(tratto[0])
            parti.append(composto)
            vista[base:base + len(classi)] = classi
            base += len(classi)
            prima = tratto.end()
        parti.append(testo[prima:])
        return "".join(parti), bytes(vista)

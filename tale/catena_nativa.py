# SPDX-License-Identifier: Apache-2.0
"""Abbassa la ricorsione strutturale a un consumatore ARM64 a pila costante."""

from .alberi import Albero
from .catene import _TESTA, _LUNGHEZZA
from .nativo import (_Codice, _EQ, _NE, _LT, _GE, _leggi, _scrivi, _errore,
                     _macho, _parametri, _espressione)
from .riscontro import testo_immagine


def prepara_catena(catena, seleziona=None):
    if isinstance(catena, Albero):
        from .albero_nativo import prepara_albero
        return prepara_albero(catena, seleziona)
    from .riscontro_catene import controlla_catena

    c = _Codice(seleziona)
    # x24 negativo distingue accumulatore iniziale e lunghezza dal passo.
    # x23 + x26 è positivo esattamente quando segue un'altra parola.
    c.emetti(0x92800018 | (len(catena.parametri) - 1) << 5)  # movn x24, misura della firma
    _leggi(c, 1, catena=True)
    c.emetti(0xB100071F)  # cmn x24, 1
    c.salta("lunghezza", _EQ)
    if catena.passo:
        if catena.con_testa:
            c.salta("nodo", _GE)
        c.emetti(0xAA0A03F5)  # mov x21, x10
        c.emetti(0x91000718)  # add x24, x24, 1
        c.salta("prossimo")
    elif catena.con_testa:
        c.salta("nodo")
    c.marca("lunghezza")
    c.emetti(0xF100015F)  # cmp x10, 0
    c.salta("ingresso", _LT)
    c.emetti(0xAA0A03F8)  # mov x24, x10
    c.emetti(0xAA0A03F3)  # mov x19, x10
    _parametri(c, catena.parametri, False)
    _espressione(c, catena.requisito)
    c.emetti(0xF100001F)
    c.salta("requisito", _EQ)
    c.salta("misura")
    c.marca("nodo")
    if catena.passo:
        c.emetti(0xAA0A03F3)  # mov x19, x10
        _parametri(c, (_TESTA, catena.parametri[1]), False)
        c.registri[_LUNGHEZZA] = 24
        _espressione(c, catena.passo)
        c.emetti(0xAA0003F5)  # mov x21, x0
    c.emetti(0xD1000718)  # sub x24, x24, 1
    c.marca("misura")
    c.emetti(0xF100031F)  # cmp x24, 0
    c.salta("base", _EQ)
    if not catena.con_testa:
        c.salta("nodo")
    c.marca("prossimo")
    c.emetti(0xAB1A02FF)  # cmn x23, x26
    c.salta("ingresso", _EQ)
    c.emetti(0xF10002FF)  # cmp x23, 0
    c.salta("argomento", _NE)
    c.salta("prepara")
    c.marca("base")
    c.emetti(0xAB1A02FF)
    c.salta("ingresso", _NE)
    c.emetti(0xAA1803F3)  # mov x19, x24
    _parametri(c, catena.parametri, False)
    _espressione(c, catena.base)
    _scrivi(c, False)
    _errore(c, "ingresso", "Controlla la lunghezza e gli elementi della lista.")
    _errore(c, "requisito", "L’ingresso non soddisfa la precondizione.")
    _errore(c, "limite", "Il calcolo supera i limiti di un intero.")
    _errore(c, "uscita", "Non riesco a scrivere il risultato.")
    immagine = _macho(c.completa())
    return immagine, controlla_catena(testo_immagine(immagine), catena)


def esegui_catene(catena, file, immagine, pubblica):
    """Ogni riga ha una lunghezza propria. Pubblica solo dopo l'ultima verifica."""
    import subprocess
    import sys
    import tempfile
    from contextlib import nullcontext
    from pathlib import Path
    from .canale import LIMITE_BYTE
    from .interprete import _valuta

    if len(file) > 64 or file.count(Path("-")) > 1:
        raise ValueError("Fornisci fino a 64 lotti con un solo ingresso ordinario.")
    risultati = []
    attese = None
    disponibili = LIMITE_BYTE
    with tempfile.TemporaryDirectory(prefix="tale-liste-") as spazio:
        eseguibile = Path(spazio) / "liste"
        if immagine is not None:
            pubblica(eseguibile, immagine, eseguibile=True)
        for indice, percorso in enumerate(file, 1):
            flusso = nullcontext(sys.stdin.buffer) if percorso == Path("-") else percorso.open("rb")
            righe = 0
            with flusso as ingresso:
                while riga := ingresso.readline(disponibili + 1):
                    righe += 1
                    disponibili -= len(riga)
                    if disponibili < 0 or len(risultati) >= 1 << 20:
                        raise ValueError("Superato il limite complessivo del lotto di varianti ricorsive.")
                    try:
                        if immagine is None:
                            valore = _interpreta(catena, riga, _valuta)
                        else:
                            esito = subprocess.run([eseguibile], input=riga, capture_output=True, timeout=30)
                            if esito.returncode:
                                raise ValueError(esito.stderr.decode().strip() or "Valore ricorsivo rifiutato.")
                            valore = int(esito.stdout)
                    except ValueError as errore:
                        raise ValueError(f"Lotto {indice}, riga {righe}: {errore}") from errore
                    risultati.append(valore)
            if attese is None:
                attese = righe
            elif attese != righe:
                raise ValueError(f"Lotto {indice}: i lotti devono avere la stessa dimensione.")
    for valore in risultati:
        print(valore)


def _interpreta(catena, riga, valuta):
    """Stesso ordine dei nodi del lettore ARM64, compreso il caso vuoto."""
    import re

    def intero(campo):
        if not re.fullmatch(rb"-?[0-9]+", campo):
            raise ValueError("Serve un intero decimale.")
        cifre = campo.lstrip(b"-").lstrip(b"0") or b"0"
        n = int(cifre) if len(cifre) <= 19 else 1 << 64
        valore = -n if campo.startswith(b"-") else n
        if not -(1 << 63) <= valore < 1 << 63:
            raise ValueError("Il dato supera i 64 bit.")
        return valore

    parole = iter(riga.rstrip(b"\n").split(b" "))
    if isinstance(catena, Albero):
        return catena.interpreta(parole, intero, valuta)
    nomi = {}
    if catena.passo:
        nomi[catena.parametri[1]] = intero(next(parole, b""))
    lunghezza = intero(next(parole, b""))
    nomi[_LUNGHEZZA] = lunghezza
    if lunghezza < 0 or not valuta(catena.requisito, nomi, {}):
        raise ValueError("Controlla lunghezza e precondizione.")
    elementi = parole if catena.con_testa else range(lunghezza)
    for campo in elementi:
        if not nomi[_LUNGHEZZA]:
            raise ValueError("Lista più lunga del dichiarato.")
        if catena.con_testa:
            nomi[_TESTA] = intero(campo)
        if catena.passo:
            nomi[catena.parametri[1]] = valuta(catena.passo, nomi, {})
        nomi[_LUNGHEZZA] -= 1
    if nomi[_LUNGHEZZA] or next(parole, None) is not None:
        raise ValueError("Lista incompleta.")
    return valuta(catena.base, nomi, {})

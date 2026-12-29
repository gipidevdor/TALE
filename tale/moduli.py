# SPDX-License-Identifier: Apache-2.0
"""Le direttive «usa» riuniscono i sorgenti prima della verifica dei contratti."""

import os
import re
import stat
from contextlib import nullcontext
from pathlib import Path
from struct import pack
from unicodedata import normalize

from .modello import Errore, Programma, _Lettore, _sorgente, leggi_unita


_LIMITE = 65536
_MASSIMO = 15


def _apertura(dati, scansiona=None):
    testo = dati.decode("utf-8")
    righe = testo.split("\n")
    sorgente = _sorgente(scansiona)
    # Il file completo conserva le stesse coordinate nella firma e nel corpo.
    with sorgente(dati) if dati and sorgente else nullcontext(None) as leggi:
        nome_tale = getattr(leggi, "identificatore", None)
        base = 0
        nomi = {}
        for numero, riga in enumerate(righe, 1):
            frase = riga.partition("//")[0].strip()
            if frase and not re.match(r"usa\b", frase):
                break
            if frase:
                testo_nome = frase[3:].strip()
                nome = normalize("NFC", testo_nome)
                if nome_tale and testo_nome:
                    colonna = riga.index(testo_nome, riga.index("usa") + 3)
                    inizio = base + len(riga[:colonna].encode())
                    try:
                        _, fine = nome_tale(inizio)
                    except ValueError:
                        fine = inizio
                    semplice = fine == inizio + len(testo_nome.encode())
                else:
                    semplice = bool(re.fullmatch(r"[^\W\d_]\w*", nome))
                if not semplice or not nome.isidentifier():
                    raise Errore(f"Riga {numero}: dopo «usa» serve un solo nome semplice.")
                if nome in nomi:
                    raise Errore(f"Riga {numero}: «{nome}» è già richiesto alla riga {nomi[nome]}.")
                if len(nomi) >= _MASSIMO:
                    raise Errore(f"Riga {numero}: si possono usare al massimo {_MASSIMO} funzioni esterne.")
                nomi[nome] = numero
                righe[numero - 1] = ""  # Conserva i numeri di riga delle dichiarazioni.
            base += len(riga.encode()) + 1
    return "\n".join(righe), nomi


def _leggi_privata(percorso, residui):
    # La verifica riguarda il descrittore aperto. O_NONBLOCK evita che una
    # condotta senza scrittore blocchi il lettore prima del controllo del tipo.
    opzioni = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    try:
        with os.fdopen(os.open(percorso, opzioni), "rb") as ingresso:
            if not stat.S_ISREG(os.fstat(ingresso.fileno()).st_mode):
                raise Errore("serve un file ordinario.")
            dati = ingresso.read(residui + 1)
    except OSError as errore:
        raise Errore("serve un file leggibile nella stessa cartella, senza collegamenti simbolici.") from errore
    if len(dati) > residui:
        raise Errore(f"i sorgenti insieme superano {_LIMITE} byte.")
    return dati


def leggi_modulo(sorgente: Path, dati: bytes, scansiona=None) -> tuple[Programma, bytes]:
    """Restituisce il programma e i byte da includere nell’impronta delle prove."""
    if len(dati) > _LIMITE:
        raise Errore(f"il sorgente supera {_LIMITE} byte.")
    testo, nomi = _apertura(dati, scansiona)
    if not nomi:
        return leggi_unita((testo,), scansiona=scansiona), dati

    testi = [testo]
    originali = [dati]
    residui = _LIMITE - len(dati)
    for nome, riga in nomi.items():
        percorso = sorgente.with_name(nome + ".tale")
        try:
            privato = _leggi_privata(percorso, residui)
            fonte, dipendenze = _apertura(privato, scansiona)
            if dipendenze:
                raise Errore("una funzione importata non può usare altre direttive «usa».")
            # Controlla solo la firma. L’unico lettore del corpo resta leggi_unita.
            lettore = _Lettore(fonte, scansiona, privato)
            lettore.costanti_di_modulo()
            lettore.predicati_di_modulo()
            lettore.esigi("pubblica")
            lettore.esigi("funzione")
            dichiarato = lettore.nome()
            if dichiarato != nome:
                raise Errore(f"attendevo «{nome}», trovo «{dichiarato}».")
        except UnicodeDecodeError as errore:
            raise Errore(f"Riga {riga}, {percorso.name}: UTF-8 non valido al byte {errore.start}.") from errore
        except Errore as errore:
            raise Errore(f"Riga {riga}, {percorso.name}: {errore}") from errore
        testi.append(fonte)
        originali.append(privato)
        residui -= len(privato)

    programma = leggi_unita(tuple(testi), scansiona=scansiona, originali=originali)
    # Il byte iniziale FF è impossibile in un sorgente UTF-8 isolato.
    materiale = b"\xffTALE\x01" + b"".join(pack(">I", len(f)) + f for f in originali)
    return programma, materiale

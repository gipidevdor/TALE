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


def _direttive_avvio(testo):
    for numero, riga in enumerate(testo.split("\n"), 1):
        frase = riga.partition("//")[0].strip()
        if not frase:
            continue
        if not re.match(r"usa\b", frase):
            break
        nome = normalize("NFC", frase[3:].strip())
        yield numero, nome if re.fullmatch(r"[^\W\d_]\w*", nome) else ""


def _direttive_tale(dati, leggi):
    # Intervalli e coordinate appartengono alla stessa risposta. Rimane
    # da leggere nei byte originali soltanto la grafia di un nome libero.
    # Una seconda apertura dello stesso documento deve ritrovare anche «usa».
    apertura = getattr(leggi, "apertura", leggi.unita)
    voci = iter(apertura().items())
    coordinate = leggi.coordinate()
    voce = next(voci, None)
    while voce and voce[1][1] == "usa":
        numero = coordinate[voce[0]][0]
        candidato = next(voci, None)
        voce = next(voci, None)
        if (candidato is None or coordinate[candidato[0]][0] != numero
                or (voce and coordinate[voce[0]][0] == numero)):
            yield numero, ""
            return
        inizio, (termine, forma) = candidato
        if forma is None:
            grafia = getattr(leggi, "forma_nfc", None)
            forma = grafia(inizio, termine) if grafia else normalize("NFC", dati[inizio:termine].decode())
        yield numero, forma


def _apertura(dati, scansiona=None):
    prepara = getattr(scansiona, "__dict__", {}).get("unicode")
    testo = prepara(dati)[0] if callable(prepara) else dati.decode("utf-8")
    sorgente = _sorgente(scansiona)
    # Il file completo conserva le stesse coordinate nella firma e nel corpo.
    with sorgente(dati) if dati and sorgente else nullcontext(None) as leggi:
        nativo = hasattr(leggi, "unita") and hasattr(leggi, "coordinate")
        direttive = _direttive_tale(dati, leggi) if nativo else _direttive_avvio(testo)
        nomi = {}
        for numero, nome in direttive:
            if not isinstance(nome, str) or not nome.isidentifier() or nome.startswith("_"):
                raise Errore(f"Riga {numero}: dopo «usa» serve un solo nome semplice.")
            if nome in nomi:
                raise Errore(f"Riga {numero}: «{nome}» è già richiesto alla riga {nomi[nome]}.")
            if len(nomi) >= _MASSIMO:
                raise Errore(f"Riga {numero}: si possono usare al massimo {_MASSIMO} funzioni esterne.")
            nomi[nome] = numero
        escludi = getattr(leggi, "escludi", None)
        if nomi and escludi:
            escludi(nomi.values())
            # La scelta della grammatica storica avviene prima del lessico.
            # «La» e i commenti con punto e virgola devono restare in testa.
            primo = next(iter(leggi.unita()), len(dati))
            if not dati[primo:primo + 2].lower().startswith((b"la", b";")):
                return testo, nomi
    if nomi:
        righe = testo.split("\n")
        for numero in nomi.values():
            righe[numero - 1] = ""  # Conserva i numeri di riga delle dichiarazioni.
        testo = "\n".join(righe)
    return testo, nomi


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
    programma, materiale, _ = _leggi_modulo(sorgente, dati, scansiona)
    return programma, materiale


def carica_modulo(sorgente: Path):
    """I nomi ottenuti con «usa» appartengono solo al modulo che li richiede."""
    if sorgente.suffix != ".tale" or not sorgente.is_file():
        raise Errore("serve un file .tale leggibile.")
    with sorgente.open("rb") as ingresso:
        dati = ingresso.read(_LIMITE + 1)
    programma, _, importate = _leggi_modulo(sorgente, dati, None)
    return programma, importate


def _leggi_modulo(sorgente, dati, scansiona):
    if len(dati) > _LIMITE:
        raise Errore(f"il sorgente supera {_LIMITE} byte.")
    testo, nomi = _apertura(dati, scansiona)
    if not nomi:
        return leggi_unita((testo,), scansiona=scansiona, originali=(dati,)), dati, nomi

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
    return programma, materiale, nomi

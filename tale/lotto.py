# SPDX-License-Identifier: Apache-2.0
"""Esecuzione locale e confronto fra destinazioni a parità di dati."""

import re
import struct
import subprocess
import sys
import tempfile
from contextlib import ExitStack
from pathlib import Path
from statistics import median
from time import perf_counter_ns

from .canale import Canale, LIMITE_BYTE, RifiutoLotto
from .grafica import nucleo
from .rete import configurazione
from . import neon


_LIMITE = 1 << 20
_CPU = "CPU ARM64"
_NEON = "CPU NEON"
_GPU = "GPU Metal"
_NEURALE = "Core ML con preferenza Neural Engine"
_STRUMENTI = Path(__file__).resolve().parents[1] / "strumenti"


def leggi_lotto(flusso, quanti, *, aggregati=False, uscite=1, limite=_LIMITE):
    """Una riga per posizione, una colonna per parola. Evita uscite parziali."""
    if not (1 <= quanti <= 256 and 1 <= uscite <= 128):
        raise ValueError("Dimensioni del lotto fuori dai limiti della firma.")
    # Gli eseguibili scalari e le unità vettoriali ricevono sempre coppie.
    colonne = quanti if aggregati else max(2, quanti)
    riga_binaria = struct.Struct(f"<{colonne}q")
    ampiezza = max(256, quanti * 22)
    massimo = min(_LIMITE, limite, LIMITE_BYTE // (8 * max(colonne, uscite)))
    dati = bytearray()
    for indice in range(1, massimo + 2):
        riga = flusso.readline(ampiezza + 1)
        if not riga:
            break
        if indice > massimo:
            raise ValueError(f"Riga {indice} del lotto: superato il limite complessivo "
                             "di 1 048 576 righe o 16 MiB per direzione.")
        campi = riga.split()
        if len(riga) > ampiezza or len(campi) != quanti:
            raise ValueError(f"Riga {indice} del lotto: attesi {quanti} interi in {ampiezza} byte.")
        valori = []
        for posizione, campo in enumerate(campi, 1):
            if not re.fullmatch(rb"-?[0-9]+", campo):
                raise ValueError(f"Riga {indice} del lotto, parola {posizione}: serve un intero decimale.")
            # I molti zeri iniziali di una riga larga non devono superare il
            # limite di cifre imposto da Python alla conversione decimale.
            cifre = campo.lstrip(b"-").lstrip(b"0") or b"0"
            valore = int(cifre) if len(cifre) <= 19 else 1 << 64
            if campo.startswith(b"-"):
                valore = -valore
            if not -(1 << 63) <= valore < 1 << 63:
                raise ValueError(f"Riga {indice} del lotto, parola {posizione}: il dato supera i 64 bit.")
            valori.append(valore)
        if len(valori) < colonne:
            valori.append(0)
        dati.extend(riga_binaria.pack(*valori))
    return bytes(dati)


def _costruisci(nome, cartella):
    binario = cartella / nome
    esito = subprocess.run(["swiftc", "-O", _STRUMENTI / (nome + ".swift"), "-o", binario],
                           capture_output=True, timeout=90)
    if esito.returncode:
        raise ValueError("Il compilatore Swift non ha preparato l’unità.")
    return binario


def _misura(canale, dati, riferimento=None):
    inizio = perf_counter_ns()
    risposta = canale.esegui(dati)
    durata = perf_counter_ns() - inizio
    if riferimento is not None and risposta != riferimento:
        raise ValueError("Il risultato differisce dal calcolo ARM64.")
    return durata, risposta


def _scegli(tempi):
    """Il confronto include il trasporto. A parità prevale il primo candidato."""
    return min(tempi, key=lambda nome: median(tempi[nome]))


def _serie_successiva(programma, canali, scelta, dati):
    """Un nuovo invio riusa la scelta per una forma già misurata."""
    atteso = canali[_CPU].esegui(dati)
    if scelta == _CPU:
        return atteso, scelta, ""
    try:
        # Lo stesso numero di righe può avere valori fuori dal dominio FP16.
        if scelta == _NEURALE:
            configurazione(programma, dati)
        _, risposta = _misura(canali[scelta], dati, atteso)
        return risposta, scelta, ""
    except (OSError, ValueError) as errore:
        return atteso, _CPU, f"{scelta} esclusa · {errore}"


def _riga_respinta(cpu, dati, ingressi, uscite):
    """Il binario segnala 65 per l’intero invio. Isola il primo dato respinto."""
    larghezza = 8 * ingressi
    prima, ultima = 1, len(dati) // larghezza
    while prima < ultima:
        centro = (prima + ultima) // 2
        try:
            with Canale(cpu, ingressi=ingressi, uscite=uscite) as prova:
                prova.esegui(memoryview(dati)[(prima - 1) * larghezza:centro * larghezza])
        except RifiutoLotto:
            ultima = centro
        else:
            prima = centro + 1
    return prima


def _composti(cpu, lotti, ingressi, uscite):
    """I percorsi vettoriali ammettono solo coppie con un risultato scalare."""
    note = [f"{_CPU} · firma composta · {ingressi} parole in ingresso, {uscite} in uscita."]
    risultati = bytearray()
    with Canale(cpu, ingressi=ingressi, uscite=uscite) as canale:
        for indice, dati in enumerate(lotti, 1):
            try:
                durata, esito = _misura(canale, dati)
            except RifiutoLotto as errore:
                riga = _riga_respinta(cpu, dati, ingressi, uscite)
                raise ValueError(f"Lotto {indice}, riga {riga}: controlla la rappresentazione "
                                 "dei dati composti e le precondizioni.") from errore
            except ValueError as errore:
                raise ValueError(f"Lotto {indice}: {errore}") from errore
            risultati.extend(esito)
            note.append(f"Lotto {indice} · {len(dati) // (8 * ingressi)} righe · {durata / 1000:.1f} µs")
    return bytes(risultati), note


def esegui_lotto(programma, dati, immagine, pubblica, successivi=()):
    """Verifica il dominio nativo per tutto il lotto prima di inviarlo altrove."""
    ingressi = len(programma.parametri) if programma.aggregati else max(2, len(programma.parametri))
    uscite = 1 + len(programma.componenti)
    righe, resto = divmod(len(dati), 8 * ingressi)
    if resto:
        raise ValueError("Il lotto contiene una riga incompleta.")
    if any(len(altro) != len(dati) for altro in successivi):
        raise ValueError("Per riusare una misura servono lotti della stessa dimensione.")
    totale = righe * (1 + len(successivi))
    if totale > _LIMITE or totale * max(ingressi, uscite) * 8 > LIMITE_BYTE:
        raise ValueError("I lotti insieme superano 1 048 576 righe o 16 MiB per direzione.")
    if not dati:
        return b"", ["Lotto vuoto. Nessuna unità avviata."]
    note = [f"{programma.nome} · {righe} elementi · tempi locali in microsecondi"]
    with tempfile.TemporaryDirectory(prefix="tale-lotto-") as spazio, ExitStack() as aperti:
        cartella = Path(spazio)
        cpu = cartella / "cpu"
        pubblica(cpu, immagine, eseguibile=True)
        if programma.sospese:
            # Una riserva privata per ingresso. Come per gli alberi, il
            # processo termina prima di passare alla riga successiva.
            risultati = bytearray()
            for indice, lotto in enumerate((dati, *successivi), 1):
                for riga, valori in enumerate(struct.iter_unpack(f"<{ingressi}q", lotto), 1):
                    argomenti = map(str, valori[:len(programma.parametri)])
                    esito = subprocess.run([cpu, *argomenti], capture_output=True, timeout=30)
                    if esito.returncode:
                        motivo = esito.stderr.decode().strip() or "Richiamo rifiutato."
                        raise ValueError(f"Lotto {indice}, riga {riga}: {motivo}")
                    parole = tuple(map(int, esito.stdout.split()))
                    if len(parole) != uscite:
                        raise ValueError(f"Lotto {indice}, riga {riga}: risultato ricorsivo incompleto.")
                    risultati.extend(struct.pack(f"<{uscite}q", *parole))
            return bytes(risultati), ["CPU ARM64 · pila privata per le chiamate sospese."]
        if programma.aggregati:
            return _composti(cpu, (dati, *successivi), ingressi, uscite)
        canali = {_CPU: aperti.enter_context(Canale(cpu))}
        try:
            primo, atteso = _misura(canali[_CPU], dati)
        except ValueError as errore:
            raise ValueError("Lotto rifiutato dalla CPU. Controlla precondizioni e ingressi.") from errore
        # Le espressioni vettoriali valutano anche il ramo escluso. Una
        # ricorsione deve invece fermarsi appena raggiunge il caso base.
        ricorsione = any(f.misura is not None for f in (*programma.funzioni, programma))
        if righe == 1 or ricorsione:
            risposte = [atteso] + [canali[_CPU].esegui(altro) for altro in successivi]
            motivo = "ricorsione in coda" if ricorsione else "una riga per lotto"
            return b"".join(risposte), note + [f"CPU ARM64 · {primo / 1000:.1f} µs · {motivo}."]

        for nome, strumento in ((_NEON, "neon"), (_GPU, "grafica"), (_NEURALE, "neurale")):
            try:
                inizio = perf_counter_ns()
                if nome == _NEON:
                    percorso = neon.costruisci(programma, cartella)
                    impostazioni = b""
                else:
                    impostazioni = (nucleo(programma) if nome == _GPU
                                    else configurazione(programma, dati))
                    percorso = _costruisci(strumento, cartella)
                canale = aperti.enter_context(Canale(percorso, impostazioni))
                _misura(canale, dati, atteso)
                avvio = (perf_counter_ns() - inizio) / 1e6
                note.append(f"{nome} · preparazione e prima esecuzione {avvio:.1f} ms")
                canali[nome] = canale
            except (ValueError, OSError, subprocess.SubprocessError) as errore:
                note.append(f"{nome} esclusa · {str(errore).partition(chr(10))[0][:230]}")

        # Alterna l’ordine per evitare che un candidato parta sempre per primo.
        tempi = {nome: [] for nome in canali}
        for giro in range(5):
            ordine = list(tempi)
            for nome in ordine[giro % len(ordine):] + ordine[:giro % len(ordine)]:
                try:
                    durata, _ = _misura(canali[nome], dati, atteso)
                    tempi[nome].append(durata)
                except (ValueError, OSError) as errore:
                    if nome == _CPU:
                        raise
                    del tempi[nome]
                    note.append(f"{nome} esclusa · {errore}")
        for nome, serie in tempi.items():
            note.append(f"{nome} · mediana {median(serie) / 1000:.1f} µs · "
                        f"intervallo {min(serie) / 1000:.1f}–{max(serie) / 1000:.1f} µs")
        scelta = _scegli(tempi)
        try:
            _, risultato = _misura(canali[scelta], dati, atteso)
        except (ValueError, OSError) as errore:
            if scelta == _CPU:
                raise
            note.append(f"{scelta} esclusa al controllo finale · {errore}")
            scelta, risultato = _CPU, atteso
        note.append(f"Unità scelta a regime: {scelta}. Risultati controllati su tutto il lotto.")
        risposte = [risultato]
        for indice, altro in enumerate(successivi, 2):
            risposta, scelta, errore = _serie_successiva(programma, canali, scelta, altro)
            if errore:
                note.append(errore)
            note.append(f"Lotto {indice} · {scelta} · controllo completo con la CPU.")
            risposte.append(risposta)
        return b"".join(risposte), note


def stampa(esito, parole=1):
    formato = struct.Struct(f"<{parole}q")
    passo = (65536 // formato.size) * formato.size
    for inizio in range(0, len(esito), passo):
        gruppo = formato.iter_unpack(esito[inizio:inizio + passo])
        sys.stdout.write("".join(" ".join(map(str, riga)) + "\n" for riga in gruppo))

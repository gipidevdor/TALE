# SPDX-License-Identifier: Apache-2.0
"""Dal sorgente al contratto verificato, poi all'eseguibile firmato."""

import argparse
from contextlib import contextmanager, nullcontext
import hashlib
import os
from pathlib import Path
import platform
from struct import iter_unpack, pack, unpack
import subprocess
import sys
import tempfile

from .canale import Canale, LIMITE_BYTE
from .dimostra import dimostra, gruppi_di_prova, processi_disponibili
from .interprete import interpreta
from .lotto import esegui_lotto, leggi_lotto, stampa
from .lotto_nativo import immagine_avvio, immagine_lotto, prepara_avvio, prepara_lotto
from .moduli import leggi_modulo
from .riscontro import testo_immagine
from .nativo import _prepara, immagine


class Comando(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        self.exit(2, "talec: controlla il sorgente e le opzioni indicate.\n")


def opzioni():
    comando = Comando(
        prog="talec", add_help=False,
        description="Senza argomenti, avvia la sessione interattiva. Con il solo sorgente, verifica i contratti e interpreta le righe dall’ingresso ordinario fino a fine dati.",
        usage="talec\n       talec SORGENTE.tale [--interpreta | --compila | -o PROGRAMMA | --verifica | --obblighi FILE | --piano] [--lotto FILE] [--scansione]",
        allow_abbrev=False,
    )
    ingresso = comando.add_argument_group("Sorgente")
    ingresso.add_argument("sorgente", type=Path, metavar="SORGENTE.tale", help="testo in UTF-8")
    scelte = comando.add_argument_group("Opzioni")
    scelte.add_argument("-h", "--aiuto", "--help", action="help", help="mostra questa guida")
    scelte.add_argument("--scansione", action="store_true",
                        help="genera il canale persistente per il ciclo sui byte e il calcolo scalare")
    modi = scelte.add_mutually_exclusive_group()
    modi.add_argument("--compila", action="store_true",
                      help="crea l’eseguibile accanto al sorgente oppure esegui il lotto nativo con --lotto")
    modi.add_argument("--interpreta", action="store_true",
                      help="interpreta le righe dell’ingresso ordinario (modalità predefinita)")
    modi.add_argument("-o", type=Path, metavar="PROGRAMMA", help="scegli il nome dell’eseguibile")
    modi.add_argument("--verifica", action="store_true", help="controlla i contratti e le chiamate")
    modi.add_argument("--obblighi", type=Path, metavar="FILE", help="salva le formule SMT-LIB verificate")
    modi.add_argument("--piano", action="store_true", help="mostra unità di calcolo, pila e prove ARM64")
    scelte.add_argument("--lotto", type=Path, metavar="FILE", action="append",
                       help="interpreta FILE o - (ingresso ordinario), ripeti per lotti di pari lunghezza")
    argomenti = comando.parse_args()
    if argomenti.scansione and (argomenti.lotto or argomenti.interpreta):
        comando.error("La scansione richiede il canale dei byte.")
    if not (argomenti.compila or argomenti.o or argomenti.verifica
            or argomenti.obblighi or argomenti.piano):
        if argomenti.scansione:
            comando.error("Per compilare la scansione usa --compila o -o.")
        argomenti.interpreta = True
        argomenti.lotto = argomenti.lotto or [Path("-")]
    elif argomenti.lotto and not argomenti.compila:
        comando.error("Usa --lotto da solo o con --compila.")
    return argomenti


def pubblica(percorso, dati, eseguibile=False):
    # La sostituzione è atomica anche se una firma fallisce o due processi
    # compilano contemporaneamente nella stessa cartella.
    with tempfile.TemporaryDirectory(dir=percorso.parent, prefix=".talec-") as cartella:
        pronto = Path(cartella) / "tale"
        pronto.write_bytes(dati)
        if eseguibile:
            atteso = testo_immagine(dati)
            pronto.chmod(0o755)
            for parametri in (["--sign", "-"], ["--verify", "--strict"]):
                firma = subprocess.run(
                    ["/usr/bin/codesign", *parametri, str(pronto)],
                    capture_output=True, timeout=30,
                )
                if firma.returncode:
                    raise ValueError("firma locale dell’eseguibile non riuscita")
            if testo_immagine(pronto.read_bytes(), firmata=True) != atteso:
                raise ValueError("La firma ha modificato il testo Mach-O verificato.")
        os.replace(pronto, percorso)


def _intervalli(risposta, lunghezza):
    """La fine inclusa entra in sedici bit anche sul byte di indice 65535."""
    if len(risposta) % 4:
        raise ValueError("Ultimo intervallo incompleto.")
    nomi, numeri = {}, {}
    elementi = iter_unpack("<HH", risposta)
    precedente = 0
    for base, ultimo in elementi:
        numero = base == 65535 and ultimo == 0
        if numero:
            try:
                base, ultimo = next(elementi)
                basso, alto = next(elementi)
                medio, segno = next(elementi)
            except StopIteration:
                raise ValueError("Intervallo decimale incompleto.") from None
        if not precedente <= base <= ultimo < lunghezza:
            raise ValueError("Intervalli fuori ordine o fuori dalla vista.")
        precedente = ultimo + 1
        if numero:
            valore = basso | alto << 16 | medio << 32 | segno << 48
            if valore >= 1 << 63:
                valore -= 1 << 64
            numeri[base] = valore, precedente
        else:
            nomi[base] = base, precedente
    return nomi, numeri


def _classi_utf8(dati):
    """Mantiene gli offset originali. Solo i casi speciali ricevono una classe."""
    if dati.isascii():
        return dati
    # TALE distingue testa e continuazioni UTF-8. Il servizio Unicode
    # classifica i caratteri estranei e le cifre ammesse soltanto in coda.
    from unicodedata import normalize

    vista = bytearray(dati)
    posizione = 0
    precedente = ""
    for carattere in dati.decode():
        if carattere.isascii():
            posizione += 1
        else:
            if not carattere.isalnum():
                composto = normalize("NFC", precedente + carattere)
                # Anche più segni consecutivi possono comporre una lettera.
                if len(composto) == 1 and composto.isalnum():
                    vista[posizione] = 128
                    carattere = composto
                else:
                    vista[posizione] = 192
            elif carattere.isdecimal():
                vista[posizione] = 128
            posizione += 1
            while posizione < len(dati) and 128 <= dati[posizione] < 192:
                posizione += 1
        precedente = carattere
    return bytes(vista)


@contextmanager
def strumenti():
    """Un processo TALE per nomi, costanti e scelte della compilazione."""
    radice = Path(__file__).resolve().parents[1]
    fonte = radice / "compilatore/avvio.tale"
    # Il primo passaggio usa il lettore e il codificatore di avvio in Python.
    nucleo, _ = leggi_modulo(fonte, fonte.read_bytes())
    dimostra(nucleo)
    with tempfile.TemporaryDirectory(prefix="talec-") as cartella:
        binario = Path(cartella) / "avvio"
        pubblica(binario, immagine_avvio(nucleo), eseguibile=True)
        with Canale(binario) as canale:
            vista = nucleo.ciclo.accetta is not None
            larghezza = 24 if vista else 16

            def decodifica(risposta):
                valore, stato = unpack("<qq", risposta[:16])
                if stato == 1:
                    raise OverflowError("Costante fuori intervallo.")
                if stato:
                    raise ValueError("Il nucleo ha rifiutato la costante decimale.")
                return valore

            ultimo = None
            caricata = None

            def scansiona(testo):
                nonlocal caricata
                if not 1 <= len(testo) <= 65536:
                    raise ValueError("Lunghezza della costante decimale non valida.")
                if not testo.isascii():
                    testo = "".join(str(int(c)) if c.isdecimal() else c for c in testo)
                dati = testo.encode("ascii")
                caricata = None
                risposta = canale.richiesta(dati, larghezza)
                valore = decodifica(risposta)
                if vista and unpack("<q", risposta[16:])[0] != len(dati):
                    raise ValueError("Il nucleo non ha letto tutta la costante.")
                return valore

            @contextmanager
            def sorgente(dati):
                if not isinstance(dati, bytes) or not 1 <= len(dati) <= 65536:
                    raise ValueError("La vista richiede da 1 a 65536 byte.")
                attiva = True
                # La direttiva usa e la dichiarazione condividono la stessa
                # tabella finché il documento è il medesimo oggetto immutabile.
                confini = ultimo[1] if ultimo and ultimo[0] is dati else None

                def controlla(inizio):
                    if not attiva or type(inizio) is not int or not 0 <= inizio < len(dati):
                        raise ValueError("Posizione di lettura fuori dalla vista.")

                def consulta(inizio):
                    nonlocal caricata
                    if caricata is not dati:
                        # Se una lettura puntuale riparte dentro un nome, la
                        # vista deve avere le stesse classi Unicode del blocco.
                        vista = _classi_utf8(dati) if confini is not None else dati
                        canale.richiesta(vista, 0, numero=65536 + len(dati))
                        caricata = dati
                    risposta = canale.richiesta(b"", 24, numero=131073 + inizio)
                    fine, = unpack("<q", risposta[16:])
                    if not inizio < fine <= len(dati):
                        raise ValueError("Il nucleo ha restituito una posizione fuori dalla vista.")
                    return risposta, fine

                def leggi(inizio):
                    controlla(inizio)
                    if confini is not None and inizio in confini[1]:
                        return confini[1][inizio]
                    risposta, fine = consulta(inizio)
                    try:
                        return decodifica(risposta), fine
                    except OverflowError as errore:
                        errore.fine = fine
                        raise

                def cerca_nome():
                    nonlocal caricata, confini, ultimo
                    if not attiva:
                        raise ValueError("La vista è chiusa.")
                    if confini is None:
                        vista = _classi_utf8(dati)
                        risposta = canale.richiesta(vista, 16 * len(dati),
                                                    numero=196608 + len(dati), variabile=True)
                        caricata = dati
                        confini = _intervalli(risposta, len(dati))
                        ultimo = dati, confini
                    return confini[0].get

                def identificatore(inizio):
                    controlla(inizio)
                    intervallo = cerca_nome()(inizio)
                    if intervallo is not None:
                        return intervallo
                    # Una richiesta esplicita può partire dentro un'altra parola.
                    # Il suffisso deve rispettare anche la regola del primo byte.
                    risposta, fine = consulta(inizio)
                    origine, stato, _ = unpack("<qqq", risposta)
                    if stato != 3 or origine != inizio:
                        raise ValueError("Qui non inizia un identificatore.")
                    return origine, fine

                # Il lessico procede dai primi byte, le interrogazioni libere
                # possono invece cominciare anche nel mezzo di un intervallo.
                identificatore.cerca = cerca_nome
                leggi.identificatore = identificatore
                try:
                    yield leggi
                finally:
                    attiva = False

            if vista:
                scansiona.sorgente = sorgente

            def seleziona(vero, falso):
                nonlocal caricata
                caricata = None
                richiesta = pack("<qq", vero + 1, falso)
                try:
                    risposta = canale.richiesta(richiesta, larghezza, numero=0)
                except ValueError as errore:
                    raise ValueError(f"Il nucleo ha rifiutato la richiesta di scelta. {errore}") from errore
                parola, stato = unpack("<qq", risposta[:16])
                if stato or not 0 <= parola < 1 << 32:
                    raise ValueError("Il nucleo ha rifiutato i registri.")
                return parola

            yield scansiona, seleziona


def compila(argomenti):
    sorgente = argomenti.sorgente
    if sorgente.suffix != ".tale" or not sorgente.is_file():
        raise ValueError("serve un file .tale leggibile")
    uscita = argomenti.obblighi or argomenti.o or sorgente.with_suffix("")
    if not (argomenti.verifica or argomenti.piano or argomenti.lotto):
        if uscita.is_dir() or uscita.is_symlink() or uscita.suffix == ".tale":
            raise ValueError("scegli un file di destinazione diverso da un sorgente o un collegamento")
        if uscita.exists() and sorgente.samefile(uscita):
            raise ValueError("la destinazione coincide con il sorgente")
    with sorgente.open("rb") as ingresso:
        dati = ingresso.read(65537)
    if len(dati) > 65536:
        raise ValueError("il sorgente supera 65536 byte")
    genera_codice = argomenti.compila or argomenti.o is not None
    if genera_codice and (sys.platform != "darwin" or platform.machine() != "arm64"):
        raise ValueError("la generazione nativa richiede macOS su Apple Silicon")
    funzioni = strumenti() if genera_codice else nullcontext((None, None))
    with funzioni as (scansiona, seleziona):
        programma, materiale = leggi_modulo(sorgente, dati, scansiona=scansiona)
        if argomenti.scansione and programma.ciclo is None:
            raise ValueError("Il modulo deve dichiarare una scansione.")
        formule = dimostra(programma)
        if argomenti.piano:
            if argomenti.scansione:
                piano = prepara_avvio(programma, seleziona=seleziona)[1]
            else:
                piano = _prepara(programma, seleziona=seleziona)[2]
                if programma.aggregati:
                    # Mostra i due percorsi che il comando può firmare.
                    lotto = prepara_lotto(programma, seleziona=seleziona)[1]
                    piano = f"; Firma decimale\n{piano}(reset)\n; Lotto composto\n{lotto}"
            for pronte in gruppi_di_prova(programma):
                quanti = min(len(pronte), processi_disponibili())
                nomi = ", ".join(f.nome for f in pronte)
                print(f"; Verifica CPU · processi Z3 simultanei fino a {quanti} · {nomi}")
            if programma.sequenza and not any(f.misura is not None for f in programma.funzioni):
                print("; Per ogni posizione il contratto della funzione privata vale sugli elementi.")
                print("; Con --compila --lotto misuro CPU, NEON, Metal e le reti esatte ammesse da Core ML.")
            print(piano, end="")
            return
        if genera_codice:
            if argomenti.scansione:
                genera = immagine_avvio
            else:
                persistente = (programma.sequenza or argomenti.lotto) and not (programma.catena or programma.sospese)
                genera = immagine_lotto if persistente else immagine
            dati_nativi = genera(programma, seleziona=seleziona)
    if argomenti.lotto and programma.catena:
        from .catena_nativa import esegui_catene
        esegui_catene(programma.catena, argomenti.lotto, None if argomenti.interpreta else dati_nativi, pubblica)
    elif argomenti.lotto:
        lotti = []
        parametri = len(programma.parametri)
        ingressi = parametri if programma.aggregati else 2
        uscite = 1 + len(programma.componenti)
        disponibili = min(1 << 20, LIMITE_BYTE // (8 * max(ingressi, uscite)))
        if len(argomenti.lotto) > 64 or argomenti.lotto.count(Path("-")) > 1:
            raise ValueError("Fornisci fino a 64 lotti con un solo ingresso ordinario.")
        attese = None
        for indice, file in enumerate(argomenti.lotto, 1):
            if file == Path("-") and sys.stdin.isatty():
                colonne = "un intero" if parametri == 1 else f"{parametri} interi"
                print(f"Lotto {indice}: inserisci {colonne} per riga. Termina con Ctrl+D su una riga vuota.",
                      file=sys.stderr)
            flusso = nullcontext(sys.stdin.buffer) if file == Path("-") else file.open("rb")
            with flusso as ingresso:
                try:
                    lotto = leggi_lotto(ingresso, parametri, aggregati=programma.aggregati,
                                        uscite=uscite, limite=disponibili)
                except ValueError as errore:
                    raise ValueError(f"Lotto {indice} ({file}): {errore}") from errore
            righe = len(lotto) // (8 * ingressi)
            if attese is None:
                attese = righe
            elif righe != attese:
                raise ValueError(f"Lotto {indice} ({file}): i lotti devono avere la stessa dimensione. "
                                 f"Righe attese: {attese}, righe lette: {righe}.")
            disponibili -= righe
            lotti.append(lotto)
        if argomenti.interpreta:
            esito = interpreta(programma, lotti)
        else:
            esito, note = esegui_lotto(programma, lotti[0], dati_nativi, pubblica, lotti[1:])
            print("\n".join(note), file=sys.stderr)
        stampa(esito, uscite)
    elif argomenti.obblighi:
        impronta = hashlib.sha256(materiale).hexdigest()
        pubblica(uscita, f"; SHA-256 del sorgente: {impronta}\n{formule}".encode("utf-8"))
        print(f"Obblighi verificati e salvati in {uscita}.")
    elif argomenti.verifica:
        print(f"Contratto verificato per {programma.nome}.")
    else:
        pubblica(uscita, dati_nativi, eseguibile=True)
        print(f"Contratto verificato per {programma.nome}. Eseguibile creato in {uscita}.")


def principale():
    if len(sys.argv) == 1:
        from .sessione import interagisci
        return interagisci()
    argomenti = opzioni()
    try:
        compila(argomenti)
    except UnicodeDecodeError as errore:
        print(f"{argomenti.sorgente}: UTF-8 non valido al byte {errore.start}.", file=sys.stderr)
        return 1
    except (ValueError, OSError, subprocess.SubprocessError) as errore:
        print(f"{argomenti.sorgente}: {errore}", file=sys.stderr)
        return 1
    return 0

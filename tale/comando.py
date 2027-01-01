# SPDX-License-Identifier: Apache-2.0
"""Dal sorgente al contratto verificato, poi all'eseguibile firmato."""

import argparse
from contextlib import ExitStack, contextmanager, nullcontext
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import hashlib
import os
from pathlib import Path
import platform
from struct import iter_unpack, pack, unpack
import subprocess
import sys
import tempfile

from .canale import Canale, CanaleInterrotto, LIMITE_BYTE
from .delimitatori import DELIMITATORI
from .dimostra import dimostra, gruppi_di_prova, processi_disponibili, prove_incrementali
from .fasi import FASI
from .lettura import ATOMI, IMPLICITI
from .lotto_nativo import (immagine_avvio, immagine_lotto, immagine_nastro,
                            prepara_avvio, prepara_lotto, prepara_nastro)
from .modello import _CHIAVI, _OPERATORI, leggi
from .moduli import leggi_modulo
from .riscontro import testo_immagine
from .ruoli import RUOLI
from .nativo import _prepara, immagine


class Comando(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        self.exit(2, "talec: controlla il sorgente e le opzioni indicate.\n")


def opzioni():
    comando = Comando(
        prog="talec", add_help=False,
        description="Senza argomenti, avvia la sessione interattiva. Con il solo sorgente, verifica i contratti e interpreta le righe dall’ingresso ordinario fino a fine dati.",
        epilog="Nella sessione scrivi :carica FILE.tale per chiamare le funzioni del file e :aiuto per gli altri comandi.",
        usage="talec\n       talec SORGENTE.tale [--interpreta | --compila | -o PROGRAMMA | --verifica | --obblighi FILE | --piano] [--continuo | --lotto FILE] [--scansione | --nastro]",
        allow_abbrev=False,
    )
    ingresso = comando.add_argument_group("Sorgente")
    ingresso.add_argument("sorgente", type=Path, metavar="SORGENTE.tale", help="testo in UTF-8")
    scelte = comando.add_argument_group("Opzioni")
    scelte.add_argument("-h", "--aiuto", "--help", action="help", help="mostra questa guida")
    profili = scelte.add_mutually_exclusive_group()
    profili.add_argument("--scansione", action="store_true",
                         help="genera il canale persistente del ciclo sui byte e del calcolo scalare")
    profili.add_argument("--nastro", action="store_true",
                         help="itera una transizione su celle di quattro interi")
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
    scelte.add_argument("--continuo", action="store_true",
                        help="compila subito e a ogni Invio, termina con Ctrl+D")
    argomenti = comando.parse_args()
    if argomenti.continuo:
        if argomenti.lotto or argomenti.verifica or argomenti.obblighi or argomenti.piano or argomenti.interpreta:
            comando.error("Usa --continuo da solo o con --compila o -o.")
        argomenti.compila = True
    if argomenti.nastro and (argomenti.lotto or not (argomenti.compila or argomenti.o or argomenti.piano)):
        comando.error("Per il nastro scegli --compila, -o o --piano.")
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


# Il codice del nucleo identifica già il segno intero. I caratteri
# estranei conservano il testo originale per la diagnosi in colonna NFC.
_SEGNI = {8192 + ord(s): s for s in "(){}:,<>+-*=.[]"}
_SEGNI.update({8448 + ord(s): s + "=" for s in "!<=>"})


def _intervalli(risposta, lunghezza, parole=(), dati=None, coordinate=None):
    """Le chiavi in ordine di emissione sono posizioni in byte nel sorgente."""
    if len(risposta) % 4:
        raise ValueError("Ultimo intervallo incompleto.")
    if coordinate is not None:
        if len(risposta) < 8:
            raise ValueError("Manca la posizione finale del documento.")
        chiusura = unpack("<II", risposta[-8:])
        risposta = memoryview(risposta)[:-8]
        ultima_riga, ultima_colonna = 1, 1
    unita = {}
    elementi = iter_unpack("<HH", risposta)
    precedente = 0
    for base, ultimo in elementi:
        marcatore = base == 65535 and (ultimo <= 1 or 8192 <= ultimo <= 8703)
        if marcatore:
            codice = ultimo
            try:
                base, ultimo = next(elementi)
                if codice == 0:
                    basso, alto = next(elementi)
                    medio, segno = next(elementi)
            except StopIteration:
                raise ValueError("Intervallo marcato incompleto.") from None
        elif base > ultimo:
            if base == 65535:
                distanza, codice = divmod(ultimo - 1, 64)
                base = 65535 - distanza
                if distanza >= 64:
                    raise ValueError("Posizione della parola fuori dalla coda.")
            else:
                codice, base = 65535 - base, ultimo
                if base >= 65472:
                    raise ValueError("Codifica non canonica della parola.")
            if not 1 <= codice <= len(parole):
                raise ValueError("Codice di parola sconosciuto.")
            forma = parole[codice - 1]
            ultimo = base + len(forma) - 1
        else:
            forma = None
        if not precedente <= base <= ultimo < lunghezza:
            raise ValueError("Intervalli fuori ordine o fuori dalla vista.")
        precedente = ultimo + 1
        if marcatore:
            if codice >= 8192:
                if ultimo - base != (codice >> 8) - 32:
                    raise ValueError("Lunghezza del segno incoerente con il codice.")
                forma = _SEGNI.get(codice, "")
                if not forma and codice >= 8448:
                    raise ValueError("Codice di confronto sconosciuto.")
            else:
                valore = None
                if codice == 0:
                    valore = basso | alto << 16 | medio << 32 | segno << 48
                    if valore >= 1 << 63:
                        valore -= 1 << 64
                forma = dati[base] == 45 if dati else False, valore
        if coordinate is not None:
            try:
                y, x = next(elementi)
            except StopIteration:
                raise ValueError("Coordinate incomplete.") from None
            riga, colonna = y + 1, x + 1
            if (riga < ultima_riga or (riga == ultima_riga and colonna < ultima_colonna)
                    or x + y > base):
                raise ValueError("Coordinate fuori sequenza.")
            coordinate[base] = riga, colonna
            if isinstance(forma, tuple) and dati and dati[base] in (43, 45):
                if precedente == base + 1:
                    raise ValueError("Costante con segno priva di cifre.")
                try:
                    cifra_y, cifra_x = next(elementi)
                except StopIteration:
                    raise ValueError("Manca la posizione dopo il segno.") from None
                if cifra_y != y or cifra_x <= x or cifra_x + cifra_y > base + 1:
                    raise ValueError("Posizione della prima cifra incoerente.")
                colonna = cifra_x + 1
                coordinate[base + 1] = riga, colonna
            ultima_riga, ultima_colonna = riga, colonna
        unita[base] = precedente, forma
    if coordinate is not None:
        riga, colonna = chiusura
        if (riga < ultima_riga or colonna < 1 or riga + colonna > lunghezza + 2
                or (riga == ultima_riga and colonna < ultima_colonna)):
            raise ValueError("Coordinate finali fuori dalla vista.")
        coordinate[lunghezza] = chiusura
    return unita


def _precedenze(percorso):
    # Il vocabolario è chiuso. L'indice conserva la grafia completa anche
    # quando al programma bastano i primi due caratteri di «implica».
    dati = b"".join(pack("<qq", ord(nome[0]), ord(nome[1]) if len(nome) > 1 else 0)
                    for nome in _OPERATORI)
    with Canale(percorso, uscite=2) as canale:
        risposta = canale.esegui(dati)
    if len(risposta) != len(dati):
        raise ValueError("Tabella delle precedenze di lunghezza errata.")
    operatori = {}
    legami = iter_unpack("<qq", risposta)
    for (nome, (atteso, minimo, op)), (livello, destra) in zip(_OPERATORI.items(), legami):
        if livello != atteso:
            raise ValueError(f"La precedenza di «{nome}» non coincide con quella del primo avvio.")
        if destra != minimo:
            raise ValueError(f"Il minimo destro di «{nome}» non coincide con quello del primo avvio.")
        operatori[nome] = livello, destra, op
    return operatori


@contextmanager
def strumenti(anticipa_unicode=False, *, generazione=None):
    """Il lettore e il canale Unicode durano quanto la compilazione."""
    if sys.platform != "darwin" or platform.machine() != "arm64":
        raise ValueError("la generazione nativa richiede macOS su Apple Silicon")
    radice = Path(__file__).resolve().parents[1]
    sorgenti = radice / "compilatore" if generazione is None else generazione.sorgenti
    fonte = sorgenti / "avvio.tale"
    # Il primo passaggio usa il lettore e il codificatore di avvio in Python.
    if generazione is None:
        nucleo, _ = leggi_modulo(fonte, fonte.read_bytes())
    else:
        nucleo = generazione.leggi(fonte)
    parole = nucleo.ciclo.parole
    # Anche gli indici contano: atomi.tale usa, per esempio, 39 per «se».
    if parole != tuple(sorted(_CHIAVI)):
        raise ValueError("Il vocabolario di avvio non coincide con la grammatica moderna.")
    with tempfile.TemporaryDirectory(prefix="talec-") as cartella, ExitStack() as servizi, \
            ThreadPoolExecutor(max_workers=processi_disponibili() + 1) as coda:
        # Numero di parole in ingresso e in uscita dei nuclei a lotti.
        tabelle = {"atomi": (ATOMI, 2), "impliciti": (IMPLICITI, 8), "ruoli": (RUOLI, 2),
                   "delimitatori": (DELIMITATORI, 2), "fasi": (FASI, 2)}
        firme = {"unicode": (17, 9), "precedenza": (2, 2), "nodi": (4, 6), "operazioni": (7, 5)}
        for nome, (righe, uscite) in tabelle.items():
            firme[nome] = len(righe[0]), uscite

        def costruisci(nome):
            percorso = sorgenti / (nome + ".tale")
            if generazione is None:
                passo = leggi(percorso.read_text(encoding="utf-8"))
            else:
                passo = generazione.leggi(percorso)
            eseguibile = Path(cartella) / nome
            with ThreadPoolExecutor(max_workers=1) as controllo:
                if generazione is None:
                    genera = immagine_lotto if nome in firme else immagine_nastro
                    immagine_passo = controllo.submit(genera, passo)
                else:
                    prepara = prepara_lotto if nome in firme else prepara_nastro
                    immagine_passo = controllo.submit(generazione.genera, nome, passo, prepara)
                obblighi = dimostra(passo, nucleo=True)
                if generazione is not None:
                    generazione.registra(nome, obblighi)
                pubblica(eseguibile, immagine_passo.result(), eseguibile=True)
            return eseguibile

        def prepara_precedenze():
            return _precedenze(costruisci("precedenza"))

        def tabella(nome, righe):
            ingressi, uscite = firme[nome]
            richiesta = b"".join(pack(f"<{ingressi}q", *riga) for riga in righe)
            with Canale(costruisci(nome), ingressi=ingressi, uscite=uscite) as canale:
                risposta = canale.esegui(richiesta)
            if len(risposta) != len(righe) * 8 * uscite:
                raise ValueError(f"Risposta di «{nome}» di lunghezza errata.")
            return dict(zip(righe, iter_unpack(f"<{uscite}q", risposta)))

        def apri(nome, vita):
            percorso = costruisci(nome)
            ingressi, uscite = firme.get(nome, (4, 4))
            return vita.enter_context(Canale(percorso, ingressi=ingressi, uscite=uscite))

        canali = {}

        def anticipa(nome):
            if nome not in canali:
                # Ogni lavoro possiede il canale fino alla chiusura della coda.
                # Anche un processo mai richiesto si chiude prima dei file.
                vita = servizi.enter_context(ExitStack())
                canali[nome] = coda.submit(apri, nome, vita)

        @lru_cache(maxsize=None)
        def canale_tale(nome):
            anticipa(nome)
            return canali[nome].result()

        # Un lavoro per l'immagine del lettore, gli altri per i nuclei.
        if generazione is None:
            immagine_lettore = coda.submit(immagine_avvio, nucleo)
        else:
            immagine_lettore = coda.submit(generazione.genera, "avvio", nucleo, prepara_avvio)
        # Il lotto usa un canale privato e non attende la firma del lettore.
        precedenze = coda.submit(prepara_precedenze)
        # Le tabelle sono indipendenti dal sorgente. Ciascun lotto
        # può finire e chiudere il processo mentre avvio prepara il lessico.
        lotti = {nome: coda.submit(tabella, nome, righe) for nome, (righe, _) in tabelle.items()}
        anticipa("nodi")
        anticipa("richieste")
        anticipa("arena")
        anticipa("operazioni")
        if anticipa_unicode:
            anticipa("utf8")
            anticipa("unicode")
        obblighi = dimostra(nucleo, nucleo=True)
        if generazione is not None:
            generazione.registra("avvio", obblighi)
        binario = Path(cartella) / "avvio"
        pubblica(binario, immagine_lettore.result(), eseguibile=True)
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

            # Le firme dei moduli precedono i corpi. Conserva gli indici
            # dell'intera unità entro il limite complessivo dei sorgenti.
            indici = {}
            spazio = 0
            caricata = None
            trasduttore = None

            @lru_cache(maxsize=16)
            def documento(dati):
                nonlocal trasduttore
                if not isinstance(dati, bytes) or len(dati) > 65536:
                    raise ValueError("Il documento Unicode supera 65536 byte.")
                if dati.isascii():
                    return str(dati, "ascii"), dati, None
                from .unicode import Trasduttore, decodifica
                originale = decodifica(canale_tale("utf8"), dati)
                if trasduttore is None:
                    trasduttore = Trasduttore(canale_tale, anticipa)
                composto, classi = trasduttore.prepara(originale, dati)
                # Un intervallo può tagliare un byte della grafia originale,
                # per esempio quando un singolo scalare si espande in due.
                righe = composto.split("\n")
                return composto, classi, righe

            def unicode(dati):
                testo, classi, _ = documento(dati)
                return testo, classi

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
                conservati = indici.get(dati)
                confini, punti = (conservati[2], conservati[1]) if conservati else (None, None)

                def controlla(inizio):
                    if not attiva or type(inizio) is not int or not 0 <= inizio < len(dati):
                        raise ValueError("Posizione di lettura fuori dalla vista.")

                def consulta(inizio):
                    nonlocal caricata
                    if caricata is not dati:
                        # Se una lettura puntuale riparte dentro un nome, la
                        # vista deve avere le stesse classi Unicode del blocco.
                        vista = documento(dati)[1] if confini is not None else dati
                        canale.richiesta(vista, 0, numero=65536 + len(dati))
                        caricata = dati
                    risposta = canale.richiesta(b"", 24, numero=131073 + inizio)
                    fine, = unpack("<q", risposta[16:])
                    if not inizio < fine <= len(dati):
                        raise ValueError("Il nucleo ha restituito una posizione fuori dalla vista.")
                    return risposta, fine

                def leggi(inizio):
                    controlla(inizio)
                    if confini is not None and inizio in confini:
                        fine, forma = confini[inizio]
                        if isinstance(forma, tuple):
                            if forma[1] is None:
                                errore = OverflowError("Costante fuori intervallo.")
                                errore.fine = fine
                                raise errore
                            return forma[1], fine
                    risposta, fine = consulta(inizio)
                    try:
                        return decodifica(risposta), fine
                    except OverflowError as errore:
                        errore.fine = fine
                        raise

                def unita():
                    nonlocal caricata, confini, punti, spazio
                    if not attiva:
                        raise ValueError("La vista è chiusa.")
                    if confini is None:
                        vista = documento(dati)[1]
                        risposta = canale.richiesta(vista, 20 * len(dati) + 8,
                                                    numero=262144 + len(dati), variabile=True)
                        caricata = dati
                        punti = {}
                        confini = _intervalli(risposta, len(dati), parole, dati, punti)
                        if spazio + len(dati) > 65536 or len(indici) == 16:
                            indici.clear()
                            spazio = 0
                        indici[dati] = confini, punti, confini
                        spazio += len(dati)
                    return confini

                def coordinate():
                    unita()
                    return punti

                def apertura():
                    # La stessa fonte può essere riletta per una firma o una
                    # compilazione successiva. Le direttive rimangono in cache.
                    unita()
                    return indici[dati][0] if dati in indici else confini

                def escludi(righe):
                    nonlocal confini
                    if righe:
                        posizioni = coordinate()
                        confini = {base: voce for base, voce in apertura().items()
                                   if posizioni[base][0] not in righe}
                        if dati in indici:
                            indici[dati] = indici[dati][0], punti, confini

                def indice_nomi():
                    nomi = [None] * len(dati)
                    for base, (fine, forma) in unita().items():
                        if forma is None or forma in parole:
                            nomi[base] = base, fine, forma
                    return nomi

                def identificatore(inizio):
                    controlla(inizio)
                    intervallo = unita().get(inizio)
                    if intervallo is not None and (intervallo[1] is None or intervallo[1] in parole):
                        return inizio, intervallo[0]
                    # Una richiesta esplicita può partire dentro un'altra parola.
                    # Il suffisso deve rispettare anche la regola del primo byte.
                    risposta, fine = consulta(inizio)
                    origine, stato, _ = unpack("<qqq", risposta)
                    if stato != 3 or origine != inizio:
                        raise ValueError("Qui non inizia un identificatore.")
                    return origine, fine

                # Il lessico procede dai primi byte, le interrogazioni libere
                # possono invece cominciare anche nel mezzo di un intervallo.
                def cerca_nome():
                    indice = indice_nomi()
                    return lambda base: indice[base] if 0 <= base < len(indice) else None

                identificatore.indice = indice_nomi
                identificatore.cerca = cerca_nome

                def forma_nfc(inizio, fine):
                    if dati.isascii():
                        return documento(dati)[0][inizio:fine]
                    _, classi, righe = documento(dati)
                    riga, colonna = coordinate()[inizio]
                    scalari = fine - inizio - classi.count(128, inizio, fine)
                    return righe[riga - 1][colonna - 1:colonna - 1 + scalari]

                leggi.forma_nfc = forma_nfc
                leggi.vista_unicode = lambda: documento(dati)[1]
                leggi.coordinate = coordinate
                leggi.apertura = apertura
                leggi.escludi = escludi
                leggi.unita = unita
                leggi.identificatore = identificatore
                try:
                    yield leggi
                finally:
                    attiva = False

            if vista:
                scansiona.sorgente = sorgente
                scansiona.unicode = unicode

            def seleziona(vero, falso):
                nonlocal caricata
                caricata = None
                richiesta = pack("<qq", vero + 1, falso)
                try:
                    risposta = canale.richiesta(richiesta, larghezza, numero=0)
                except CanaleInterrotto as errore:
                    raise CanaleInterrotto(f"Il nucleo ha rifiutato la richiesta di scelta. {errore}") from errore
                parola, stato = unpack("<qq", risposta[:16])
                if stato or not 0 <= parola < 1 << 32:
                    raise ValueError("Il nucleo ha rifiutato i registri.")
                return parola

            def riduzione(nome):
                ingressi, uscite = firme[nome]

                def esegui(*dati):
                    richiesta = pack(f"<{ingressi}q", *dati)
                    risposta = canale_tale(nome).esegui(richiesta)
                    if len(risposta) != 8 * uscite:
                        raise ValueError(f"Risposta di «{nome}» di lunghezza errata.")
                    return unpack(f"<{uscite}q", risposta)

                return esegui

            def prepara_richieste(dati):
                return canale_tale("richieste").esegui(dati)

            def arena(dati):
                return canale_tale("arena").esegui(dati)

            def trova_confini(dati):
                return canale_tale("confini").esegui(dati)

            def consulta(lotto):
                # Attendi la tabella solo al primo accesso. La lettura delle
                # parole successive non deve riacquisire il blocco del Future.
                @lru_cache(maxsize=1)
                def tabella_pronta():
                    return lotto.result()

                def cerca(*dati):
                    righe = tabella_pronta()
                    try:
                        return righe[dati]
                    except KeyError:
                        raise ValueError(f"Riduzione fuori dominio: {dati}") from None

                return cerca

            scansiona.richieste = prepara_richieste
            scansiona.arena = arena
            scansiona.confini = trova_confini
            scansiona.nodi = riduzione("nodi")
            for nome, lotto in lotti.items():
                setattr(scansiona, nome, consulta(lotto))
            scansiona.operatori = precedenze.result()

            def operazioni(dati):
                return canale_tale("operazioni").esegui(dati)

            seleziona.operazioni = operazioni
            yield scansiona, seleziona


def compila(argomenti, *, canali=None):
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
    if canali is not None:
        funzioni = nullcontext(canali)
    elif genera_codice:
        funzioni = strumenti() if dati.isascii() else strumenti(anticipa_unicode=True)
    else:
        funzioni = nullcontext((None, None))
    with funzioni as (scansiona, seleziona):
        programma, materiale = leggi_modulo(sorgente, dati, scansiona=scansiona)
        if argomenti.scansione and programma.ciclo is None:
            raise ValueError("Il modulo deve dichiarare una scansione.")
        formule = dimostra(programma, eseguibile=genera_codice)
        if argomenti.piano:
            if argomenti.nastro:
                piano = prepara_nastro(programma, seleziona=seleziona)[1]
            elif argomenti.scansione:
                piano = prepara_avvio(programma, seleziona=seleziona)[1]
            else:
                piano = _prepara(programma, seleziona=seleziona)[2]
                if programma.aggregati and not programma.sospese:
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
            if any(f.memoria for f in (*programma.funzioni, programma)):
                print("; Spazi locali · byte sostituiti da valori scalari · nessuna riserva fisica.")
                print(formule, end="")
                print("(reset)")
            print(piano, end="")
            return
        if genera_codice:
            if argomenti.nastro:
                genera = immagine_nastro
            elif argomenti.scansione:
                genera = immagine_avvio
            else:
                persistente = (programma.sequenza or argomenti.lotto) and not (programma.catena or programma.sospese)
                genera = immagine_lotto if persistente else immagine
            dati_nativi = genera(programma, seleziona=seleziona)
    if argomenti.lotto and programma.catena:
        from .catena_nativa import esegui_catene
        esegui_catene(programma.catena, argomenti.lotto, None if argomenti.interpreta else dati_nativi, pubblica)
    elif argomenti.lotto:
        from .lotto import leggi_lotto, stampa
        lotti = []
        parametri = len(programma.parametri)
        ingressi = parametri if programma.aggregati else max(2, parametri)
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
            from .interprete import interpreta
            esito = interpreta(programma, lotti)
        else:
            from .lotto import esegui_lotto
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


def _segnala(sorgente, errore):
    if isinstance(errore, UnicodeDecodeError):
        errore = f"UTF-8 non valido al byte {errore.start}."
    print(f"{sorgente}: {errore}", file=sys.stderr, flush=True)


def _continuo(argomenti):
    """Ogni Invio rilegge l’intero modulo e pubblica solo dopo la firma."""
    with ExitStack() as servizi, prove_incrementali():
        canali = None
        while True:
            if canali is None:
                canali = servizi.enter_context(strumenti())
            try:
                compila(argomenti, canali=canali)
                esito = 0
            except (ValueError, OSError, subprocess.SubprocessError) as errore:
                if isinstance(errore, CanaleInterrotto):
                    # Anche gli indici del lettore appartengono al processo perso.
                    servizi.close()
                    canali = None
                _segnala(argomenti.sorgente, errore)
                esito = 1
            sys.stdout.flush()
            if not sys.stdin.readline().endswith("\n"):
                return esito


def principale():
    if len(sys.argv) == 1:
        from .sessione import interagisci
        return interagisci()
    argomenti = opzioni()
    try:
        if argomenti.continuo:
            return _continuo(argomenti)
        compila(argomenti)
    except (ValueError, OSError, subprocess.SubprocessError) as errore:
        _segnala(argomenti.sorgente, errore)
        return 1
    return 0

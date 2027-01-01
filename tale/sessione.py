# SPDX-License-Identifier: Apache-2.0
"""Lettura, verifica ed esecuzione di una frase alla volta."""

import json
import os
import re
import stat
import subprocess
import sys
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
from unicodedata import normalize

from .dimostra import dimostra, dimostra_dichiarazione, dimostra_espressione
from .interprete import _valuta
from .moduli import carica_modulo
from .modello import (Errore, FineInattesa, Programma, _FUNZIONI, _Lettore,
                      _RISERVATE, _controlla_argomenti, _errore, _ordina, _tipo)


_LIMITE = 65536
_PAROLE = _RISERVATE | {"vero", "falso", "diminuisce", "volte", "da", "applica"}
_COMANDI = {":aiuto", ":azzera", ":carica", ":esci"}
_SEPARATORI = " \t\n(){}[],.+-*=!<>/"


class Sessione:
    def __init__(self):
        self.azzera()

    def azzera(self):
        self.legami = {}
        self.costanti = {}
        self.funzioni = {}

    def completamenti(self, testo):
        # libedit può consegnare anche l'operatore a sinistra del nome.
        inizio = len(testo)
        while inizio and testo[inizio - 1] not in _SEPARATORI:
            inizio -= 1
        prima = testo[:inizio]
        prefisso = normalize("NFC", testo[inizio:])
        nomi = self.legami.keys() | self.costanti.keys() | self.funzioni.keys()
        proposte = [nome for nome in nomi if nome.startswith(prefisso)]
        if not proposte:
            proposte = [nome for nome in _PAROLE | _COMANDI if nome.startswith(prefisso)]
        return [prima + nome for nome in sorted(proposte)]

    def libero(self, nome, origine=None):
        if (nome in self.legami or nome in self.costanti or nome in self.funzioni
                or nome in ("vero", "falso")):
            messaggio = f"il nome «{nome}» è già in uso."
            if origine is None:
                raise Errore(messaggio)
            _errore(origine, messaggio)

    def carica(self, percorso):
        programma, importate = carica_modulo(percorso)
        dimostra(programma)
        nuove = {}
        for funzione in (programma, *programma.funzioni):
            nome = funzione.nome
            # Le firme scalari con più di due parametri condividono il
            # canale nativo degli aggregati, ma non hanno tipi di uscita espansi.
            if (nome in importate or not nome.isidentifier() or funzione.sequenza
                    or funzione.catena or funzione.componenti or funzione.proiezioni
                    or (funzione.aggregati and funzione.tipi_uscita)):
                continue
            self.libero(nome)
            # Un membro privato può diventare il primo passo del gruppo al prompt.
            piano = funzione.sospese
            if piano and not piano.gruppo and programma.sospese:
                altri = tuple(f for f in programma.sospese.gruppo if f.nome != nome)
                piano = replace(piano, gruppo=(funzione, *altri))
            nuove[nome] = replace(funzione, funzioni=programma.funzioni, sospese=piano)
        if not nuove:
            raise Errore("il file non contiene funzioni scalari chiamabili nella sessione.")
        if len(self.funzioni) + len(nuove) > _FUNZIONI:
            raise Errore(f"la sessione ammette fino a {_FUNZIONI} funzioni.")
        self.funzioni.update(nuove)
        return nuove

    def esegui(self, testo):
        comando = testo.strip().split(maxsplit=1)
        if comando and comando[0] == ":carica":
            if len(comando) == 1:
                raise Errore("scrivi :carica seguito dal percorso di un file .tale.")
            percorso = comando[1]
            if len(percorso) >= 2 and percorso[0] in ('"', "'") and percorso[0] == percorso[-1]:
                percorso = percorso[1:-1]
            try:
                nuove = self.carica(Path(percorso).expanduser())
            except UnicodeDecodeError as errore:
                raise Errore(f"{percorso}: UTF-8 non valido al byte {errore.start}.") from errore
            except (ValueError, OSError, RuntimeError) as errore:
                raise Errore(f"{percorso}: {errore}") from errore
            if sys.stdin.isatty():
                firme = (f"{f.nome}({', '.join(f.parametri)})" for f in nuove.values())
                return "Puoi chiamare " + ", ".join(firme) + "."
            return
        lettore = _Lettore(testo + "\n", None)
        lettore.legami = self.legami.copy()
        lettore.costanti = self.costanti.copy()
        origine = lettore.attuale
        if not origine.testo:
            return
        if origine.testo == "costante":
            lettore.costanti_di_modulo()
            if lettore.attuale.testo or len(lettore.dichiarati) != 1:
                _errore(lettore.attuale, "scrivi una sola costante alla volta.")
            nome, = lettore.dichiarati
            self.libero(nome, origine)
            self.costanti = lettore.costanti
            return
        if origine.testo in ("funzione", "pubblica"):
            pubblica = lettore.accetta("pubblica")
            funzione = lettore.funzione(pubblica)
            if lettore.attuale.testo:
                _errore(lettore.attuale, "scrivi una funzione alla volta.")
            if not isinstance(funzione, Programma):
                _errore(origine, "nella sessione serve una funzione scalare.")
            nome = funzione.nome
            self.libero(nome, origine)
            if len(self.funzioni) >= _FUNZIONI:
                _errore(origine, f"la sessione ammette fino a {_FUNZIONI} funzioni.")
            programma = _ordina(funzione, {nome: funzione}, {nome: origine}, esterne=self.funzioni)
            dimostra_dichiarazione(programma, self.funzioni)
            self.funzioni[nome] = programma
            return

        nome = None
        if lettore.accetta("sia"):
            lettore.riga_legame = origine.riga
            parola = lettore.attuale
            nome = lettore.nome()
            self.libero(nome, parola)
            lettore.esigi("=")
        corpo = lettore.espressione()
        if lettore.attuale.testo:
            _errore(lettore.attuale, "scrivi una sola espressione alla volta.")

        chiamate = []
        _tipo(corpo, {}, chiamate=chiamate, firme=self.funzioni)
        for nodo in chiamate:
            _controlla_argomenti(nodo, self.funzioni[nodo.valore])
        dimostra_espressione(corpo, self.funzioni)
        valore = _valuta(corpo, {}, self.funzioni)
        if nome:
            # Un legame conserva il risultato già calcolato, anche dopo una chiamata.
            if isinstance(valore, bool):
                zero = lettore.nodo(parola, "numero", valore=0)
                fissato = lettore.nodo(parola, "=" if valore else "!=", zero, zero)
            else:
                fissato = lettore.nodo(parola, "numero", valore=valore)
            self.legami[nome] = fissato, True, False
        if isinstance(valore, bool):
            return "vero" if valore else "falso"
        return str(valore)


def _continua(testo):
    # Le parentesi nei commenti non aprono una nuova riga di calcolo.
    codice = re.sub(r"//[^\n]*", "", testo)
    return (re.match(r"\s*(?:pubblica|funzione|se)\b", codice)
            or codice.count("{") > codice.count("}")
            or codice.count("(") > codice.count(")"))


@contextmanager
def _cronologia(readline):
    """Una riga JSON per istruzione, anche se il blocco occupa più righe."""
    archivio = None
    try:
        percorso = Path.home() / ".talec_cronologia"
        opzioni = os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW | os.O_NONBLOCK
        descrittore = os.open(percorso, opzioni, 0o600)
        archivio = os.fdopen(descrittore, "a+b", buffering=0)
        stato = os.fstat(descrittore)
        if not stat.S_ISREG(stato.st_mode) or stato.st_uid != os.getuid() or stato.st_nlink != 1:
            raise OSError("serve un file personale ordinario")
        archivio.seek(0)
        for riga in archivio:
            try:
                testo = json.loads(riga.decode("utf-8"))
                if (isinstance(testo, str) and testo.strip() and "\x00" not in testo
                        and len(testo.encode()) <= _LIMITE):
                    readline.add_history(testo)
            except (ValueError, RecursionError):
                # Una voce danneggiata non esclude quelle successive.
                continue
    except (OSError, RuntimeError) as errore:
        if archivio is not None:
            archivio.close()
        archivio = None
        print(f"Cronologia disponibile solo in questa sessione: {errore}", file=sys.stderr)

    def ricorda(istruzione):
        nonlocal archivio
        readline.add_history(istruzione)
        if archivio is None:
            return
        # Un'unica aggiunta per blocco conserva anche i dati di altri terminali.
        dati = (json.dumps(istruzione, ensure_ascii=False) + "\n").encode()
        try:
            if archivio.write(dati) != len(dati):
                raise OSError("scrittura parziale")
        except OSError as errore:
            print(f"Cronologia non salvata: {errore}", file=sys.stderr)
            archivio.close()
            archivio = None

    try:
        yield ricorda
    finally:
        if archivio is not None:
            archivio.close()


def interagisci():
    sessione = Sessione()
    if not sys.stdin.isatty():
        return _ciclo(sessione)

    import readline

    proposte = iter(())

    def completa(testo, indice):
        nonlocal proposte
        if indice == 0:
            proposte = iter(sessione.completamenti(testo))
        return next(proposte, None)

    precedente = readline.get_completer()
    separatori = readline.get_completer_delims()
    libedit = (getattr(readline, "backend", "") == "editline"
               or "libedit" in (readline.__doc__ or ""))
    readline.parse_and_bind("bind ^I rl_complete" if libedit else "tab: complete")
    readline.set_completer_delims(_SEPARATORI)
    readline.set_completer(completa)
    readline.set_auto_history(False)
    try:
        with _cronologia(readline) as ricorda:
            return _ciclo(sessione, ricorda)
    finally:
        readline.set_auto_history(True)
        readline.set_completer(precedente)
        readline.set_completer_delims(separatori)


def _ciclo(sessione, ricorda=None):
    testo = ""
    if ricorda:
        print("TALE · :aiuto per i comandi, :esci per terminare.")
    while True:
        try:
            if ricorda:
                try:
                    riga = input("... " if testo else "tale> ") + "\n"
                except EOFError:
                    riga = ""
            else:
                riga = sys.stdin.readline(_LIMITE + 1)
            if not riga:
                if ricorda:
                    print()
                if testo:
                    print("Istruzione incompleta a fine ingresso.", file=sys.stderr)
                    return 1
                return 0
            comando = riga.strip()
            if comando == ":esci":
                return 0
            if comando == ":azzera":
                sessione.azzera()
            elif comando == ":aiuto":
                print("Usa ↑ e ↓ per la cronologia e Tab per completare un nome.\n"
                      "Scrivi un'espressione, un legame come «sia lato = 3», una costante o una funzione.\n"
                      ":carica FILE.tale verifica il modulo e registra le sue funzioni scalari.\n"
                      ":azzera cancella i nomi, :esci o Ctrl+D termina la sessione.", flush=True)
            else:
                testo += riga
                if len(testo.encode()) > _LIMITE:
                    while riga and not riga.endswith("\n"):
                        riga = sys.stdin.readline(_LIMITE + 1)
                    raise Errore(f"L'istruzione supera {_LIMITE} byte.")
                risultato = sessione.esegui(testo)
                if risultato is not None:
                    print(risultato, flush=True)
        except FineInattesa as errore:
            if _continua(testo):
                continue
            print(errore, file=sys.stderr)
        except KeyboardInterrupt:
            print(file=sys.stderr)
        except (ValueError, OSError, subprocess.SubprocessError) as errore:
            print(errore, file=sys.stderr)
        if ricorda and testo.strip() and len(testo.encode()) <= _LIMITE:
            ricorda(testo.rstrip("\n"))
        testo = ""

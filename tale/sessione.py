# SPDX-License-Identifier: Apache-2.0
"""Lettura, verifica ed esecuzione di una frase alla volta."""

import re
import subprocess
import sys
from unicodedata import normalize

from .dimostra import dimostra, dimostra_espressione
from .interprete import _valuta
from .modello import (Errore, FineInattesa, Programma, _FUNZIONI, _Lettore,
                      _RISERVATE, _controlla_argomenti, _errore, _ordina, _tipo)


_PAROLE = _RISERVATE | {"vero", "falso", "diminuisce", "volte", "da", "applica"}
_COMANDI = {":aiuto", ":azzera", ":esci"}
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

    def libero(self, origine, nome):
        if (nome in self.legami or nome in self.costanti or nome in self.funzioni
                or nome in ("vero", "falso")):
            _errore(origine, f"il nome «{nome}» è già in uso.")

    def esegui(self, testo):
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
            self.libero(origine, nome)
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
            self.libero(origine, nome)
            if len(self.funzioni) >= _FUNZIONI:
                _errore(origine, f"la sessione ammette fino a {_FUNZIONI} funzioni.")
            firme = {**self.funzioni, nome: funzione}
            programma = _ordina(funzione, firme, dict.fromkeys(firme, origine))
            dimostra(programma)
            self.funzioni[nome] = funzione
            return

        nome = None
        if lettore.accetta("sia"):
            lettore.riga_legame = origine.riga
            parola = lettore.attuale
            nome = lettore.nome()
            self.libero(parola, nome)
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
        return _ciclo(sessione, readline)
    finally:
        readline.set_auto_history(True)
        readline.set_completer(precedente)
        readline.set_completer_delims(separatori)


def _ciclo(sessione, readline=None):
    testo = ""
    if readline:
        print("TALE · :aiuto per i comandi, :esci per terminare.")
    while True:
        try:
            if readline:
                try:
                    riga = input("... " if testo else "tale> ") + "\n"
                except EOFError:
                    riga = ""
            else:
                riga = sys.stdin.readline(65537)
            if not riga:
                if readline:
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
                      ":azzera cancella i nomi, :esci o Ctrl+D termina la sessione.", flush=True)
            else:
                testo += riga
                if len(testo.encode()) > 65536:
                    while riga and not riga.endswith("\n"):
                        riga = sys.stdin.readline(65537)
                    raise Errore("L'istruzione supera 65536 byte.")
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
        if readline and testo.strip():
            readline.add_history(testo.rstrip("\n"))
        testo = ""

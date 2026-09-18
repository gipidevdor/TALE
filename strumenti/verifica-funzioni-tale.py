#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Oracolo dei profili canonici PNT-0318…0328 e della Bozza PNT-0360 (non è ``talec``/``taleld``).

Rende verificabili analisi, TALE-0 serializzata, semantica e codifica AArch64.
Il percorso prodotto Seed è verificato separatamente: questo file non può
essere usato come sostituto silenzioso degli strumenti ufficiali.
"""
from __future__ import annotations

import argparse
import binascii
import importlib.util
import json
import struct
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import NoReturn

ROOT = Path(__file__).resolve().parents[1]
VETTORI = ROOT / "docs" / "normativa" / "vettori" / "funzioni"
NEGATIVI = VETTORI / "negativi"
VETTORI_VARIABILI = ROOT / "docs" / "normativa" / "vettori" / "variabili"
NEGATIVI_VARIABILI = VETTORI_VARIABILI / "negativi"
VETTORI_SELEZIONE = ROOT / "docs" / "normativa" / "vettori" / "selezione"
NEGATIVI_SELEZIONE = VETTORI_SELEZIONE / "negativi"
VETTORI_CONTROLLO = ROOT / "docs" / "normativa" / "vettori" / "controllo"
NEGATIVI_CONTROLLO = VETTORI_CONTROLLO / "negativi"
VETTORI_ITERAZIONE = ROOT / "docs" / "normativa" / "vettori" / "iterazione"
NEGATIVI_ITERAZIONE = VETTORI_ITERAZIONE / "negativi"
VETTORI_DATI = ROOT / "docs" / "normativa" / "vettori" / "dati"
NEGATIVI_DATI = VETTORI_DATI / "negativi"
VETTORI_AGGREGATI = ROOT / "docs" / "normativa" / "vettori" / "aggregati"
NEGATIVI_AGGREGATI = VETTORI_AGGREGATI / "negativi"
VETTORI_PASSAGGIO = ROOT / "docs" / "normativa" / "vettori" / "passaggio-aggregati"
NEGATIVI_PASSAGGIO = VETTORI_PASSAGGIO / "negativi"
VETTORI_MEMORIA = ROOT / "docs" / "normativa" / "vettori" / "memoria-posseduta"
NEGATIVI_MEMORIA = VETTORI_MEMORIA / "negativi"
VETTORI_PRESTITI = ROOT / "docs" / "normativa" / "vettori" / "prestiti"
NEGATIVI_PRESTITI = VETTORI_PRESTITI / "negativi"
VETTORI_DOPPIO_PRESTITO = ROOT / "docs" / "normativa" / "vettori" / "doppio-prestito"
NEGATIVI_DOPPIO_PRESTITO = VETTORI_DOPPIO_PRESTITO / "negativi"
VETTORI_FUNZIONALE = ROOT / "docs" / "normativa" / "vettori" / "funzionale-ricorsivo"
NEGATIVI_FUNZIONALE = VETTORI_FUNZIONALE / "negativi"
MACHO_REF = ROOT / "strumenti" / "macho42-ref.py"
TALO_REF = ROOT / "strumenti" / "verifica-talo.py"


@dataclass(frozen=True)
class Token:
    genere: str
    testo: str
    riga: int
    colonna: int


class Diagnosi(Exception):
    def __init__(self, codice: str, token: Token, dettaglio: str) -> None:
        super().__init__(f"{codice}:{token.riga}:{token.colonna}: {dettaglio}")
        self.codice = codice
        self.token = token
        self.dettaglio = dettaglio


@dataclass(frozen=True)
class Letterale:
    valore: int
    token: Token


@dataclass(frozen=True)
class Nome:
    nome: str
    token: Token


@dataclass(frozen=True)
class Somma:
    sinistro: "Espressione"
    destro: "Espressione"
    token: Token


@dataclass(frozen=True)
class Sottrazione:
    sinistro: "Espressione"
    destro: "Espressione"
    token: Token


@dataclass(frozen=True)
class Prodotto:
    sinistro: "Espressione"
    destro: "Espressione"
    token: Token


@dataclass(frozen=True)
class Chiamata:
    nome: str
    argomenti: tuple["Espressione", ...]
    token: Token


@dataclass(frozen=True)
class Risultato:
    variante: str
    contenuto: "Espressione"
    token: Token


@dataclass(frozen=True)
class Recupero:
    risultato: "Espressione"
    ripiego: "Espressione"
    token: Token


@dataclass(frozen=True)
class Selezione:
    confronto_sinistro: "Espressione"
    confronto_destro: "Espressione"
    valore_vero: "Espressione"
    valore_falso: "Espressione"
    token: Token


@dataclass(frozen=True)
class Coppia:
    primo: Letterale
    secondo: Letterale
    token: Token


@dataclass(frozen=True)
class Vettore:
    elementi: tuple["Espressione", ...]
    token: Token
    compatto: bool = False


@dataclass(frozen=True)
class Presta:
    struttura: Nome
    token: Token


@dataclass(frozen=True)
class Lunghezza:
    struttura: Coppia | Vettore | Nome
    token: Token


@dataclass(frozen=True)
class Elemento:
    struttura: Coppia | Vettore | Nome
    indice: "Espressione"
    ripiego: "Espressione"
    token: Token


Espressione = Letterale | Nome | Somma | Sottrazione | Prodotto | Chiamata | Risultato | Recupero | Selezione | Coppia | Vettore | Presta | Lunghezza | Elemento


def componente_vettore_calcolata(expr: Espressione) -> bool:
    if isinstance(expr, (Letterale, Nome)):
        return True
    if isinstance(expr, (Somma, Sottrazione, Prodotto)):
        return componente_vettore_calcolata(expr.sinistro) and componente_vettore_calcolata(expr.destro)
    return False


def componente_vettore_costante(expr: Espressione) -> bool:
    if isinstance(expr, Letterale):
        return True
    if isinstance(expr, (Somma, Sottrazione, Prodotto)):
        return componente_vettore_costante(expr.sinistro) and componente_vettore_costante(expr.destro)
    return False


def valore_componente_costante(expr: Espressione) -> int:
    if isinstance(expr, Letterale):
        return expr.valore
    if isinstance(expr, Somma):
        return valore_componente_costante(expr.sinistro) + valore_componente_costante(expr.destro)
    if isinstance(expr, Sottrazione):
        return valore_componente_costante(expr.sinistro) - valore_componente_costante(expr.destro)
    if isinstance(expr, Prodotto):
        return valore_componente_costante(expr.sinistro) * valore_componente_costante(expr.destro)
    raise AssertionError("componente del vettore non costante")


@dataclass(frozen=True)
class Parametro:
    nome: str
    tipo: str
    token: Token


@dataclass(frozen=True)
class LegameLocale:
    nome: str
    tipo: str
    inizializzatore: "Espressione"
    token: Token


@dataclass(frozen=True)
class Blocco:
    locali: tuple[LegameLocale, ...]
    risultato: Espressione


@dataclass(frozen=True)
class Controllo:
    confronto_sinistro: Espressione
    confronto_destro: Espressione
    ramo_vero: Blocco
    ramo_falso: Blocco
    token: Token


@dataclass(frozen=True)
class Iterazione:
    indice: str
    indice_token: Token
    inizio: Espressione
    limite: Espressione
    accumulatore: str
    accumulatore_token: Token
    tipo_accumulatore: str
    iniziale: Espressione
    passo: Espressione
    token: Token


@dataclass(frozen=True)
class Procedura:
    nome: str
    parametri: tuple[Parametro, ...]
    tipo_risultato: str
    locali: tuple[LegameLocale, ...]
    corpo: Espressione | Controllo | Iterazione | None
    token: Token
    categoria: str


def lessico(testo: str) -> list[Token]:
    out: list[Token] = []
    i = 0
    riga = colonna = 1
    while i < len(testo):
        c = testo[i]
        if c == ";":
            while i < len(testo) and testo[i] != "\n":
                i += 1
                colonna += 1
            continue
        if c.isspace():
            if c == "\n":
                riga += 1
                colonna = 1
            else:
                colonna += 1
            i += 1
            continue
        if c in "().,:=":
            out.append(Token(c, c, riga, colonna))
            i += 1
            colonna += 1
            continue
        if c.isascii() and c.isdigit():
            j = i
            while j < len(testo) and testo[j].isascii() and testo[j].isdigit():
                j += 1
            out.append(Token("numero", testo[i:j], riga, colonna))
            colonna += j - i
            i = j
            continue
        if testo.startswith("più", i):
            out.append(Token("parola", "più", riga, colonna))
            i += 3
            colonna += 3
            continue
        if c.isascii() and c.isalpha():
            j = i
            while j < len(testo) and testo[j].isascii() and testo[j].isalpha():
                j += 1
            out.append(Token("parola", testo[i:j], riga, colonna))
            colonna += j - i
            i = j
            continue
        tok = Token("illegale", c, riga, colonna)
        raise Diagnosi("TALE-E-TALEC-LESSICO-FUNZIONE-001", tok, "carattere non ammesso")
    out.append(Token("fine", "", riga, colonna))
    return out


class Parser:
    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.i = 0

    @property
    def corrente(self) -> Token:
        return self.tokens[self.i]

    def errore(self, dettaglio: str) -> NoReturn:
        raise Diagnosi("TALE-E-TALEC-SINTASSI-FUNZIONE-001", self.corrente, dettaglio)

    def parola(self, attesa: str | None = None) -> Token:
        tok = self.corrente
        if tok.genere != "parola" or (attesa is not None and tok.testo != attesa):
            self.errore(f"atteso {attesa or 'identificatore'}")
        self.i += 1
        return tok

    def simbolo(self, atteso: str) -> Token:
        tok = self.corrente
        if tok.genere != atteso:
            self.errore(f"atteso {atteso}")
        self.i += 1
        return tok

    def programma(self) -> tuple[Procedura, ...]:
        procedure: list[Procedura] = []
        while self.corrente.genere != "fine":
            procedure.append(self.procedura())
        return tuple(procedure)

    def procedura(self) -> Procedura:
        categoria = self.parola()
        if categoria.testo not in ("procedura", "funzione"):
            self.errore("attesa procedura o funzione")
        nome = self.parola()
        self.simbolo("(")
        parametri: list[Parametro] = []
        if self.corrente.genere != ")":
            while True:
                pnome = self.parola()
                self.simbolo(":")
                ptipo = self.parola()
                parametri.append(Parametro(pnome.testo, ptipo.testo, pnome))
                if self.corrente.genere != ",":
                    break
                self.i += 1
        self.simbolo(")")
        self.parola("restituisce")
        tipo = self.parola()
        self.simbolo(".")
        locali: list[LegameLocale] = []
        while self.corrente.genere == "parola" and self.corrente.testo == "sia":
            self.i += 1
            lnome = self.parola()
            self.simbolo(":")
            ltipo = self.parola()
            self.simbolo("=")
            inizializzatore = self.espressione()
            self.simbolo(".")
            locali.append(LegameLocale(lnome.testo, ltipo.testo, inizializzatore, lnome))
        corpo: Espressione | Controllo | Iterazione | None = None
        if self.corrente.genere == "parola" and self.corrente.testo == "se":
            corpo = self.controllo()
        elif self.corrente.genere == "parola" and self.corrente.testo == "itera":
            corpo = self.iterazione()
        elif self.corrente.genere == "parola" and self.corrente.testo == "restituisce":
            self.i += 1
            corpo = self.espressione()
            self.simbolo(".")
        return Procedura(nome.testo, tuple(parametri), tipo.testo, tuple(locali), corpo, nome, categoria.testo)

    def blocco(self) -> Blocco:
        locali: list[LegameLocale] = []
        while self.corrente.genere == "parola" and self.corrente.testo == "sia":
            self.i += 1
            nome = self.parola()
            self.simbolo(":")
            tipo = self.parola()
            self.simbolo("=")
            inizializzatore = self.espressione()
            self.simbolo(".")
            locali.append(LegameLocale(nome.testo, tipo.testo, inizializzatore, nome))
        if self.corrente.genere != "parola" or self.corrente.testo != "restituisce":
            raise Diagnosi("TALE-E-TALEC-FLUSSO-001", self.corrente, "ramo senza restituzione")
        self.parola("restituisce")
        risultato = self.espressione()
        self.simbolo(".")
        return Blocco(tuple(locali), risultato)

    def controllo(self) -> Controllo:
        token = self.parola("se")
        sinistro = self.espressione()
        self.parola("uguale")
        destro = self.espressione()
        self.parola("allora")
        vero = self.blocco()
        self.parola("altrimenti")
        falso = self.blocco()
        self.parola("fine")
        self.simbolo(".")
        return Controllo(sinistro, destro, vero, falso, token)

    def iterazione(self) -> Iterazione:
        token = self.parola("itera")
        indice = self.parola()
        self.parola("da")
        inizio = self.espressione()
        self.parola("fino")
        limite = self.espressione()
        self.parola("con")
        accumulatore = self.parola()
        self.simbolo(":")
        tipo = self.parola()
        self.simbolo("=")
        iniziale = self.espressione()
        self.simbolo(".")
        self.parola("prosegue")
        passo = self.espressione()
        self.simbolo(".")
        self.parola("fine")
        self.simbolo(".")
        return Iterazione(
            indice.testo, indice, inizio, limite, accumulatore.testo,
            accumulatore, tipo.testo, iniziale, passo, token,
        )

    def espressione(self) -> Espressione:
        if self.corrente.genere == "parola" and self.corrente.testo == "se":
            token = self.corrente
            self.i += 1
            sinistro = self.espressione()
            self.parola("uguale")
            destro = self.espressione()
            self.parola("allora")
            vero = self.espressione()
            self.parola("altrimenti")
            falso = self.espressione()
            return Selezione(sinistro, destro, vero, falso, token)
        expr = self.primaria()
        while self.corrente.genere == "parola" and self.corrente.testo in ("più", "meno", "per"):
            op = self.corrente
            self.i += 1
            destro = self.primaria()
            if op.testo == "più":
                expr = Somma(expr, destro, op)
            elif op.testo == "meno":
                expr = Sottrazione(expr, destro, op)
            else:
                expr = Prodotto(expr, destro, op)
        return expr

    def primaria(self) -> Espressione:
        tok = self.corrente
        if tok.genere == "numero":
            self.i += 1
            valore = int(tok.testo)
            if valore > 65535:
                raise Diagnosi("TALE-E-TALEC-SEMANTICA-FUNZIONE-001", tok, "letterale fuori 0…65535")
            return Letterale(valore, tok)
        if tok.genere != "parola":
            self.errore("attesa espressione")
        self.i += 1
        if self.corrente.genere != "(":
            return Nome(tok.testo, tok)
        self.i += 1
        args: list[Espressione] = []
        if self.corrente.genere != ")":
            while True:
                args.append(self.espressione())
                if self.corrente.genere != ",":
                    break
                self.i += 1
        self.simbolo(")")
        if tok.testo == "coppia":
            if len(args) != 2 or not all(isinstance(a, Letterale) for a in args):
                raise Diagnosi("TALE-E-TALEC-SINTASSI-FUNZIONE-001", tok, "coppia richiede due letterali Intero")
            return Coppia(args[0], args[1], tok)
        if tok.testo in ("vettore", "sequenza"):
            tutte_letterali = all(isinstance(a, Letterale) for a in args)
            calcolato_binario = len(args) == 2 and all(componente_vettore_calcolata(a) for a in args)
            massimo = 3 if tok.testo == "sequenza" else 4
            byte_validi = tok.testo != "sequenza" or all(
                isinstance(a, Letterale) and a.valore <= 255 for a in args
            )
            if not 1 <= len(args) <= massimo or not (tutte_letterali or calcolato_binario) or not byte_validi:
                raise Diagnosi("TALE-E-TALEC-SINTASSI-FUNZIONE-001", tok, "vettore richiede letterali Intero o due componenti aritmetiche pure con nomi")
            return Vettore(tuple(args), tok, tok.testo == "sequenza")
        if tok.testo == "presta":
            if len(args) != 1 or not isinstance(args[0], Nome):
                raise Diagnosi("TALE-E-TALEC-PRESTITO-001", tok, "presta richiede il nome di un vettore posseduto")
            return Presta(args[0], tok)
        if tok.testo == "lunghezza":
            if len(args) != 1 or not isinstance(args[0], (Coppia, Vettore, Nome)):
                raise Diagnosi("TALE-E-TALEC-SINTASSI-FUNZIONE-001", tok, "lunghezza richiede una struttura")
            return Lunghezza(args[0], tok)
        if tok.testo == "elemento":
            if len(args) != 3 or not isinstance(args[0], (Coppia, Vettore, Nome)):
                raise Diagnosi("TALE-E-TALEC-SINTASSI-FUNZIONE-001", tok, "elemento richiede struttura, indice e ripiego")
            return Elemento(args[0], args[1], args[2], tok)
        if tok.testo in ("successo", "errore"):
            if len(args) != 1:
                raise Diagnosi("TALE-E-TALEC-TIPO-ARGOMENTI-001", tok, f"{tok.testo} richiede un contenuto")
            return Risultato(tok.testo, args[0], tok)
        if tok.testo == "recupera":
            if len(args) != 2:
                raise Diagnosi("TALE-E-TALEC-TIPO-ARGOMENTI-001", tok, "recupera richiede risultato e ripiego")
            return Recupero(args[0], args[1], tok)
        return Chiamata(tok.testo, tuple(args), tok)


def analizza(testo: str) -> tuple[Procedura, ...]:
    return Parser(lessico(testo)).programma()


def produttore_risultato_parametrico(proc: Procedura) -> bool:
    """Riconosce una verifica unaria PNT-0409 con esito dipendente dall'ingresso."""
    if (
        proc.categoria != "funzione"
        or len(proc.parametri) != 1
        or proc.parametri[0].tipo != "Intero"
        or proc.tipo_risultato != "RisultatoIntero"
        or proc.locali
        or not isinstance(proc.corpo, Selezione)
    ):
        return False
    parametro = proc.parametri[0]
    corpo = proc.corpo
    return (
        isinstance(corpo.confronto_sinistro, Nome)
        and corpo.confronto_sinistro.nome == parametro.nome
        and isinstance(corpo.confronto_destro, Letterale)
        and corpo.confronto_destro.valore == 0
        and isinstance(corpo.valore_vero, Risultato)
        and corpo.valore_vero.variante == "successo"
        and isinstance(corpo.valore_vero.contenuto, Letterale)
        and isinstance(corpo.valore_falso, Risultato)
        and corpo.valore_falso.variante == "errore"
        and isinstance(corpo.valore_falso.contenuto, Nome)
        and corpo.valore_falso.contenuto.nome == parametro.nome
    )


def produttore_risultato_confronto_fase(proc: Procedura) -> bool:
    """Riconosce una verifica binaria PNT-0410 su atteso e osservato."""
    if (
        proc.categoria != "funzione"
        or len(proc.parametri) != 2
        or any(parametro.tipo != "Intero" for parametro in proc.parametri)
        or proc.tipo_risultato != "RisultatoIntero"
        or proc.locali
        or not isinstance(proc.corpo, Selezione)
    ):
        return False
    atteso, osservato = proc.parametri
    corpo = proc.corpo
    return (
        atteso.nome == "atteso"
        and osservato.nome == "osservato"
        and isinstance(corpo.confronto_sinistro, Nome)
        and corpo.confronto_sinistro.nome == osservato.nome
        and isinstance(corpo.confronto_destro, Nome)
        and corpo.confronto_destro.nome == atteso.nome
        and isinstance(corpo.valore_vero, Risultato)
        and corpo.valore_vero.variante == "successo"
        and isinstance(corpo.valore_vero.contenuto, Letterale)
        and isinstance(corpo.valore_falso, Risultato)
        and corpo.valore_falso.variante == "errore"
        and isinstance(corpo.valore_falso.contenuto, Nome)
        and corpo.valore_falso.contenuto.nome == osservato.nome
    )


def inoltratore_risultato_locale(proc: Procedura) -> bool:
    """Riconosce l'identità composta chiusa candidata da PNT-0473."""
    return (
        proc.categoria == "funzione"
        and proc.nome == "inoltraDiagnostica"
        and len(proc.parametri) == 1
        and proc.parametri[0].nome == "esito"
        and proc.parametri[0].tipo == "RisultatoIntero"
        and proc.tipo_risultato == "RisultatoIntero"
        and not proc.locali
        and isinstance(proc.corpo, Nome)
        and proc.corpo.nome == proc.parametri[0].nome
    )


def politica_tre_risultati(proc: Procedura) -> bool:
    """Riconosce la politica terminale strutturata candidata da PNT-0475."""
    if (
        proc.categoria != "funzione"
        or proc.nome != "combina"
        or [parametro.tipo for parametro in proc.parametri]
        != ["RisultatoIntero", "RisultatoIntero", "RisultatoIntero"]
        or proc.tipo_risultato != "Intero"
        or proc.locali
    ):
        return False
    primo, secondo, terzo = proc.parametri
    corpo = proc.corpo
    return (
        isinstance(corpo, Recupero)
        and isinstance(corpo.risultato, Nome)
        and corpo.risultato.nome == primo.nome
        and isinstance(corpo.ripiego, Recupero)
        and isinstance(corpo.ripiego.risultato, Nome)
        and corpo.ripiego.risultato.nome == secondo.nome
        and isinstance(corpo.ripiego.ripiego, Recupero)
        and isinstance(corpo.ripiego.ripiego.risultato, Nome)
        and corpo.ripiego.ripiego.risultato.nome == terzo.nome
        and isinstance(corpo.ripiego.ripiego.ripiego, Letterale)
        and corpo.ripiego.ripiego.ripiego.valore == 1
    )


def verifiche_con_osservazioni_calcolate(proc: Procedura) -> bool:
    """Riconosce l'inoltro PNT-0411 con misure e chiamate PNT-0453…0460."""

    def misura_chiusa(expr: Espressione) -> int | None:
        if isinstance(expr, Letterale):
            return expr.valore
        if not isinstance(expr, (Somma, Sottrazione, Prodotto)):
            return None
        sinistro = misura_chiusa(expr.sinistro)
        destro = misura_chiusa(expr.destro)
        if sinistro is None or destro is None:
            return None
        if isinstance(expr, Somma):
            valore = sinistro + destro
        elif isinstance(expr, Sottrazione):
            valore = sinistro - destro
        else:
            valore = sinistro * destro
        return valore if 0 <= valore <= 65535 else None
    if (
        proc.nome != "principale"
        and len(proc.parametri) == 1
        and proc.parametri[0].tipo == "Vettore"
        and proc.tipo_risultato in ("Intero", "RisultatoIntero")
        and len(proc.locali) in (3, 4)
    ):
        parametro = proc.parametri[0]
        misure = proc.locali[:-2]
        primo, secondo = proc.locali[-2:]
        inizializzatori = (primo.inizializzatore, secondo.inizializzatore)
        accessi = [misura.inizializzatore for misura in misure]
        valori = [misura.nome for misura in misure]
        consumo_scalare = (
            proc.tipo_risultato == "Intero"
            and isinstance(proc.corpo, Chiamata)
            and len(proc.corpo.argomenti) == 3
            and isinstance(proc.corpo.argomenti[0], Nome)
            and proc.corpo.argomenti[0].nome == primo.nome
            and isinstance(proc.corpo.argomenti[1], Nome)
            and proc.corpo.argomenti[1].nome == secondo.nome
            and (
                isinstance(proc.corpo.argomenti[2], Letterale)
                if len(valori) == 1
                else isinstance(proc.corpo.argomenti[2], Nome)
                and proc.corpo.argomenti[2].nome == valori[0]
            )
        )
        consumo_diagnostico = (
            proc.tipo_risultato == "RisultatoIntero"
            and len(valori) == 2
            and isinstance(proc.corpo, Selezione)
            and isinstance(proc.corpo.confronto_sinistro, Nome)
            and proc.corpo.confronto_sinistro.nome == valori[0]
            and isinstance(proc.corpo.confronto_destro, Nome)
            and proc.corpo.confronto_destro.nome == valori[1]
            and isinstance(proc.corpo.valore_vero, Nome)
            and proc.corpo.valore_vero.nome == primo.nome
            and isinstance(proc.corpo.valore_falso, Nome)
            and proc.corpo.valore_falso.nome == secondo.nome
        )
        return (
            all(misura.tipo == "Intero" for misura in misure)
            and all(
                isinstance(accesso, Elemento)
                and isinstance(accesso.struttura, Nome)
                and accesso.struttura.nome == parametro.nome
                and isinstance(accesso.indice, Letterale)
                and accesso.indice.valore in (0, 1)
                and isinstance(accesso.ripiego, Letterale)
                for accesso in accessi
            )
            and (
                len(accessi) == 1
                or [accesso.indice.valore for accesso in accessi] == [0, 1]
            )
            and all(locale.tipo == "RisultatoIntero" for locale in (primo, secondo))
            and all(
                isinstance(inizializzatore, Chiamata)
                and len(inizializzatore.argomenti) == 2
                and isinstance(inizializzatore.argomenti[0], Nome)
                and isinstance(inizializzatore.argomenti[1], Chiamata)
                and len(inizializzatore.argomenti[1].argomenti) == 1
                and isinstance(inizializzatore.argomenti[1].argomenti[0], Nome)
                and inizializzatore.argomenti[0].nome == valore
                and inizializzatore.argomenti[1].argomenti[0].nome == valore
                for inizializzatore, valore in zip(
                    inizializzatori,
                    valori if len(valori) == 2 else valori * 2,
                    strict=True,
                )
            )
            and inizializzatori[0].nome != inizializzatori[1].nome
            and inizializzatori[0].argomenti[1].nome
            != inizializzatori[1].argomenti[1].nome
            and (consumo_scalare or consumo_diagnostico)
        )
    if (
        proc.nome != "principale"
        and len(proc.parametri) == 1
        and proc.parametri[0].tipo == "Intero"
        and proc.tipo_risultato == "Intero"
        and len(proc.locali) in (2, 3)
    ):
        parametro = proc.parametri[0]
        misura = proc.locali[0] if len(proc.locali) == 3 else None
        primo, secondo = proc.locali[-2:]
        valore = misura.nome if misura is not None else parametro.nome
        inizializzatori = (primo.inizializzatore, secondo.inizializzatore)
        return (
            (
                misura is None
                or (
                    misura.tipo == "Intero"
                    and isinstance(misura.inizializzatore, Somma)
                    and isinstance(misura.inizializzatore.sinistro, Nome)
                    and misura.inizializzatore.sinistro.nome == parametro.nome
                    and isinstance(misura.inizializzatore.destro, Nome)
                    and misura.inizializzatore.destro.nome == parametro.nome
                )
            )
            and all(
                isinstance(locale, type(primo))
                and locale.tipo == "RisultatoIntero"
                for locale in (primo, secondo)
            )
            and all(
                isinstance(inizializzatore, Chiamata)
                and len(inizializzatore.argomenti) == 2
                and isinstance(inizializzatore.argomenti[0], Nome)
                and isinstance(inizializzatore.argomenti[1], Chiamata)
                and len(inizializzatore.argomenti[1].argomenti) == 1
                and isinstance(inizializzatore.argomenti[1].argomenti[0], Nome)
                and inizializzatore.argomenti[1].argomenti[0].nome == valore
                for inizializzatore in inizializzatori
            )
            and inizializzatori[0].argomenti[0].nome == parametro.nome
            and inizializzatori[1].argomenti[0].nome == valore
            and inizializzatori[0].nome != inizializzatori[1].nome
            and inizializzatori[0].argomenti[1].nome
            != inizializzatori[1].argomenti[1].nome
            and isinstance(proc.corpo, Chiamata)
            and len(proc.corpo.argomenti) == 3
            and isinstance(proc.corpo.argomenti[0], Nome)
            and proc.corpo.argomenti[0].nome == primo.nome
            and isinstance(proc.corpo.argomenti[1], Nome)
            and proc.corpo.argomenti[1].nome == secondo.nome
            and isinstance(proc.corpo.argomenti[2], Letterale)
        )
    if (
        proc.nome != "principale"
        or proc.parametri
        or len(proc.locali) not in (2, 3, 4)
    ):
        return False
    base = proc.locali[0] if len(proc.locali) == 4 else None
    misura = proc.locali[-3] if len(proc.locali) >= 3 else None
    primo, secondo = proc.locali[-2:]
    if (
        any(locale.tipo != "RisultatoIntero" for locale in (primo, secondo))
        or (
            misura is not None
            and (
                misura.tipo != "Intero"
                or not isinstance(misura.inizializzatore, Somma)
                or (
                    base is None
                    and (
                        not isinstance(misura.inizializzatore.sinistro, Letterale)
                        or not isinstance(misura.inizializzatore.destro, Letterale)
                        or misura_chiusa(misura.inizializzatore) is None
                    )
                )
                or (
                    base is not None
                    and (
                        base.tipo != "Intero"
                        or not isinstance(base.inizializzatore, Letterale)
                        or not isinstance(misura.inizializzatore.sinistro, Nome)
                        or misura.inizializzatore.sinistro.nome != base.nome
                        or not isinstance(misura.inizializzatore.destro, Nome)
                        or misura.inizializzatore.destro.nome != base.nome
                        or base.inizializzatore.valore * 2 > 65535
                    )
                )
            )
        )
    ):
        return False
    corpo = proc.corpo
    inizializzatori = (primo.inizializzatore, secondo.inizializzatore)
    if not all(
        isinstance(inizializzatore, Chiamata)
        and len(inizializzatore.argomenti) == 2
        and isinstance(inizializzatore.argomenti[0], Letterale)
        and isinstance(inizializzatore.argomenti[1], Chiamata)
        and (
            len(inizializzatore.argomenti[1].argomenti) == 1
            and isinstance(inizializzatore.argomenti[1].argomenti[0], Nome)
            and misura is not None
            and inizializzatore.argomenti[1].argomenti[0].nome == misura.nome
            or misura is None
            and len(inizializzatore.argomenti[1].argomenti) <= 1
            and all(
                misura_chiusa(argomento) is not None
                for argomento in inizializzatore.argomenti[1].argomenti
            )
        )
        for inizializzatore in inizializzatori
    ):
        return False
    if base is not None:
        assert isinstance(base.inizializzatore, Letterale)
        atteso_sintassi = base.inizializzatore.valore
        atteso_tipi = atteso_sintassi * 2
    elif misura is not None:
        assert isinstance(misura.inizializzatore, Somma)
        assert isinstance(misura.inizializzatore.sinistro, Letterale)
        atteso_sintassi = misura.inizializzatore.sinistro.valore
        valore_misura = misura_chiusa(misura.inizializzatore)
        assert valore_misura is not None
        atteso_tipi = valore_misura
    else:
        atteso_sintassi = None
        atteso_tipi = None
    return (
        (
            misura is None
            or (
                inizializzatori[0].argomenti[0].valore
                == atteso_sintassi
                and inizializzatori[1].argomenti[0].valore
                == atteso_tipi
            )
        )
        and inizializzatori[0].nome != inizializzatori[1].nome
        and inizializzatori[0].argomenti[1].nome
        != inizializzatori[1].argomenti[1].nome
        and isinstance(corpo, Chiamata)
        and len(corpo.argomenti) == 3
        and all(isinstance(argomento, Nome) for argomento in corpo.argomenti[:2])
        and corpo.argomenti[0].nome == primo.nome
        and corpo.argomenti[1].nome == secondo.nome
        and isinstance(corpo.argomenti[2], Letterale)
    )


def coordinatrice_esito_diagnostico(proc: Procedura) -> bool:
    """Riconosce la coordinatrice PNT-0465 che conserva l'esito strutturato."""
    return (
        proc.nome != "principale"
        and proc.tipo_risultato == "RisultatoIntero"
        and verifiche_con_osservazioni_calcolate(proc)
    )


def osservazione_fase_calcolata(proc: Procedura) -> bool:
    """Riconosce l'osservatore aritmetico PNT-0449…0455."""

    def aritmetica(expr: Espressione, nomi_locali: tuple[str, ...] = ()) -> bool:
        if isinstance(expr, Letterale):
            return True
        if isinstance(expr, Nome):
            return expr.nome in nomi_locali
        if isinstance(expr, (Somma, Sottrazione, Prodotto)):
            return aritmetica(expr.sinistro, nomi_locali) and aritmetica(
                expr.destro, nomi_locali
            )
        return False

    def usa_nome(expr: Espressione, nome: str) -> bool:
        if isinstance(expr, Nome):
            return expr.nome == nome
        if isinstance(expr, (Somma, Sottrazione, Prodotto)):
            return usa_nome(expr.sinistro, nome) or usa_nome(expr.destro, nome)
        return False

    if (
        proc.categoria != "funzione"
        or len(proc.parametri) > 1
        or any(parametro.tipo != "Intero" for parametro in proc.parametri)
        or proc.tipo_risultato != "Intero"
        or proc.corpo is None
        or len(proc.locali) > 2
    ):
        return False
    nomi_parametri = tuple(parametro.nome for parametro in proc.parametri)
    if not proc.locali:
        return aritmetica(proc.corpo, nomi_parametri) and (
            not nomi_parametri or usa_nome(proc.corpo, nomi_parametri[0])
        )
    primo = proc.locali[0]
    if (
        primo.tipo != "Intero"
        or primo.nome in nomi_parametri
        or not aritmetica(primo.inizializzatore, nomi_parametri)
        or (
            nomi_parametri
            and not usa_nome(primo.inizializzatore, nomi_parametri[0])
        )
    ):
        return False
    if len(proc.locali) == 1:
        return aritmetica(proc.corpo, nomi_parametri + (primo.nome,)) and usa_nome(
            proc.corpo, primo.nome
        )
    secondo = proc.locali[1]
    return (
        secondo.tipo == "Intero"
        and secondo.nome != primo.nome
        and secondo.nome not in nomi_parametri
        and aritmetica(secondo.inizializzatore, nomi_parametri + (primo.nome,))
        and usa_nome(secondo.inizializzatore, primo.nome)
        and aritmetica(proc.corpo, nomi_parametri + (primo.nome, secondo.nome))
        and usa_nome(proc.corpo, secondo.nome)
    )


def fase_strutturata_calcolata(proc: Procedura) -> bool:
    """Riconosce la fase binaria PNT-0463 senza ampliare i Vettore generali."""

    def aritmetica(expr: Espressione, nome: str) -> bool:
        if isinstance(expr, Letterale):
            return True
        if isinstance(expr, Nome):
            return expr.nome == nome
        return isinstance(expr, (Somma, Sottrazione, Prodotto)) and aritmetica(
            expr.sinistro, nome
        ) and aritmetica(expr.destro, nome)

    def usa_nome(expr: Espressione, nome: str) -> bool:
        if isinstance(expr, Nome):
            return expr.nome == nome
        return isinstance(expr, (Somma, Sottrazione, Prodotto)) and (
            usa_nome(expr.sinistro, nome) or usa_nome(expr.destro, nome)
        )

    if (
        proc.categoria != "funzione"
        or len(proc.parametri) != 1
        or proc.parametri[0].tipo != "Intero"
        or proc.tipo_risultato != "Vettore"
        or proc.locali
        or not isinstance(proc.corpo, Vettore)
        or proc.corpo.compatto
        or len(proc.corpo.elementi) != 2
    ):
        return False
    nome = proc.parametri[0].nome
    return all(aritmetica(componente, nome) for componente in proc.corpo.elementi) and all(
        usa_nome(componente, nome) for componente in proc.corpo.elementi
    )


def due_componenti_unione_parametro_risultato(proc: Procedura) -> bool:
    """Riconosce il profilo chiuso PNT-0404 senza ampliare i locali generali."""
    if (
        len(proc.parametri) != 3
        or [parametro.tipo for parametro in proc.parametri]
        != ["RisultatoIntero", "Intero", "Intero"]
        or len(proc.locali) != 4
        or any(locale.tipo != "Intero" for locale in proc.locali)
    ):
        return False
    risultato, base, incremento = proc.parametri
    scelto, passo, ripiego, totale = proc.locali
    selezione_scelto = scelto.inizializzatore
    selezione_passo = passo.inizializzatore

    def riferimento(espressione: Espressione, nome: str) -> bool:
        return isinstance(espressione, Nome) and espressione.nome == nome

    def somma(espressione: Espressione, sinistro: str, destro: str) -> bool:
        return (
            isinstance(espressione, Somma)
            and riferimento(espressione.sinistro, sinistro)
            and riferimento(espressione.destro, destro)
        )

    def stessa_condizione(selezione: Espressione) -> bool:
        return (
            isinstance(selezione, Selezione)
            and riferimento(selezione.confronto_sinistro, incremento.nome)
            and riferimento(selezione.confronto_destro, base.nome)
        )

    return (
        stessa_condizione(selezione_scelto)
        and riferimento(selezione_scelto.valore_vero, base.nome)
        and somma(selezione_scelto.valore_falso, base.nome, incremento.nome)
        and stessa_condizione(selezione_passo)
        and riferimento(selezione_passo.valore_vero, incremento.nome)
        and riferimento(selezione_passo.valore_falso, base.nome)
        and somma(ripiego.inizializzatore, scelto.nome, passo.nome)
        and somma(totale.inizializzatore, scelto.nome, ripiego.nome)
        and isinstance(proc.corpo, Recupero)
        and riferimento(proc.corpo.risultato, risultato.nome)
        and riferimento(proc.corpo.ripiego, totale.nome)
    )


def verifica_tipi(procedure: tuple[Procedura, ...]) -> dict[str, Procedura]:
    tabella: dict[str, Procedura] = {}
    gestori_osservazioni = {
        proc.corpo.nome
        for proc in procedure
        if verifiche_con_osservazioni_calcolate(proc)
        and isinstance(proc.corpo, Chiamata)
    }
    for indice, proc in enumerate(procedure):
        if coordinatrice_esito_diagnostico(proc) and indice >= 2:
            # Nel profilo PNT-0465 la combinatrice storica precede la fase
            # produttrice. Resta dichiarata per mantenere stabile il documento.
            gestori_osservazioni.add(procedure[indice - 2].nome)
    for proc in procedure:
        if proc.nome in tabella:
            if proc.nome == "principale":
                raise Diagnosi("TALE-E-TALEC-INGRESSO-003", proc.token, "procedura principale duplicata")
            raise Diagnosi("TALE-E-TALEC-NOME-002", proc.token, "procedura duplicata")
        if proc.nome == "principale" and (proc.parametri or proc.tipo_risultato != "Intero"):
            raise Diagnosi("TALE-E-TALEC-INGRESSO-002", proc.token, "firma di principale non valida")
        visti: set[str] = set()
        for par in proc.parametri:
            if par.nome in visti:
                raise Diagnosi("TALE-E-TALEC-NOME-003", par.token, "parametro duplicato")
            visti.add(par.nome)
            if par.tipo not in ("Intero", "Vettore", "PrestitoVettore", "RisultatoIntero"):
                raise Diagnosi("TALE-E-TALEC-TIPO-ARGOMENTI-002", par.token, "tipo del parametro non supportato")
        parametri_risultato = [par for par in proc.parametri if par.tipo == "RisultatoIntero"]
        if parametri_risultato and not (
            inoltratore_risultato_locale(proc)
            or politica_tre_risultati(proc)
            or (
                proc.categoria == "funzione"
                and (proc.nome == "gestisce" or proc.nome in gestori_osservazioni)
                and [par.tipo for par in proc.parametri] in (
                    ["RisultatoIntero"],
                    ["RisultatoIntero", "Intero"],
                    ["RisultatoIntero", "Intero", "Intero"],
                    ["RisultatoIntero", "RisultatoIntero"],
                    ["RisultatoIntero", "RisultatoIntero", "Intero"],
                )
                and proc.tipo_risultato == "Intero"
            )
        ):
            raise Diagnosi(
                "TALE-E-TALEC-ABI-001", proc.token,
                "gestisce ammette uno o due RisultatoIntero e fino a due parametri Intero nel profilo",
            )
        parametri_vettore = [par for par in proc.parametri if par.tipo in ("Vettore", "PrestitoVettore")]
        firma_vettore_valida = (
            not parametri_vettore
            or (len(proc.parametri) == 1 and len(parametri_vettore) == 1)
            or (len(proc.parametri) == 2 and all(par.tipo == "PrestitoVettore" for par in proc.parametri))
        )
        if not firma_vettore_valida:
            raise Diagnosi("TALE-E-TALEC-ABI-001", proc.token, "firma aggregato non supportata dal profilo")
        if proc.tipo_risultato not in ("Intero", "RisultatoIntero", "Vettore"):
            raise Diagnosi("TALE-E-TALEC-TIPO-RISULTATO-001", proc.token, "tipo restituito non supportato")
        if proc.tipo_risultato == "Vettore" and not fase_strutturata_calcolata(proc):
            raise Diagnosi(
                "TALE-E-TALEC-TIPO-RISULTATO-001", proc.token,
                "Vettore restituito richiede la fase binaria pura candidata",
            )
        if proc.tipo_risultato == "RisultatoIntero" and (
            proc.nome == "principale"
            or not (
                proc.categoria == "funzione"
                and (
                    not proc.parametri
                    or produttore_risultato_parametrico(proc)
                    or produttore_risultato_confronto_fase(proc)
                    or coordinatrice_esito_diagnostico(proc)
                    or inoltratore_risultato_locale(proc)
                )
            )
        ):
            raise Diagnosi(
                "TALE-E-TALEC-TIPO-RISULTATO-001", proc.token,
                "RisultatoIntero richiede una funzione pura nullaria o una verifica canonica unaria o binaria",
            )
        if proc.corpo is None:
            raise Diagnosi("TALE-E-TALEC-FLUSSO-001", proc.token, "percorso senza restituzione")
        tabella[proc.nome] = proc
    principali = [p for p in procedure if p.nome == "principale"]
    if not principali:
        tok = procedure[0].token if procedure else Token("fine", "", 1, 1)
        raise Diagnosi("TALE-E-TALEC-INGRESSO-001", tok, "procedura principale assente")
    for principale in principali:
        if verifiche_con_osservazioni_calcolate(principale):
            chiamate_verifica = [
                locale.inizializzatore for locale in principale.locali
            ]
            nomi_osservatori = [
                chiamata.argomenti[1].nome
                for chiamata in chiamate_verifica
                if isinstance(chiamata, Chiamata)
                and isinstance(chiamata.argomenti[1], Chiamata)
            ]
            nomi_verifiche = [
                chiamata.nome
                for chiamata in chiamate_verifica
                if isinstance(chiamata, Chiamata)
            ]
            nome_gestore = principale.corpo.nome if isinstance(principale.corpo, Chiamata) else ""
            nomi_attesi = nomi_osservatori + nomi_verifiche + [nome_gestore, "principale"]
            if (
                len(nomi_osservatori) != 2
                or len(nomi_verifiche) != 2
                or [proc.nome for proc in procedure] != nomi_attesi
                or any(nome not in tabella for nome in nomi_osservatori)
                or any(nome not in tabella for nome in nomi_verifiche)
                or any(
                    not osservazione_fase_calcolata(tabella[nome])
                    for nome in nomi_osservatori
                )
                or any(
                    not produttore_risultato_confronto_fase(tabella[nome])
                    for nome in nomi_verifiche
                )
            ):
                raise Diagnosi(
                    "TALE-E-TALEC-TIPO-LOCALE-001", principale.token,
                    "le osservazioni di fase richiedono due funzioni nullarie aritmetiche canoniche",
                )
    legame_ripiego_verificato = False
    due_risultati_locali_distinti = False
    coordinatrici = [
        proc
        for proc in procedure
        if proc.nome != "principale" and verifiche_con_osservazioni_calcolate(proc)
    ]
    if coordinatrici:
        coordinatrice = coordinatrici[0]
        principale = principali[0]
        chiamate_verifica = [
            locale.inizializzatore for locale in coordinatrice.locali[-2:]
        ]
        nomi_osservatori = [
            chiamata.argomenti[1].nome
            for chiamata in chiamate_verifica
            if isinstance(chiamata, Chiamata)
            and isinstance(chiamata.argomenti[1], Chiamata)
        ]
        nomi_verifiche = [
            chiamata.nome
            for chiamata in chiamate_verifica
            if isinstance(chiamata, Chiamata)
        ]
        nome_gestore = (
            coordinatrice.corpo.nome
            if isinstance(coordinatrice.corpo, Chiamata)
            else procedure[procedure.index(coordinatrice) - 2].nome
        )
        esito_secondario = (
            principale.corpo.argomenti[1]
            if isinstance(principale.corpo, Chiamata)
            and len(principale.corpo.argomenti) == 3
            else None
        )
        esito_neutro = (
            isinstance(esito_secondario, Risultato)
            and esito_secondario.variante == "errore"
            and isinstance(esito_secondario.contenuto, Letterale)
            and esito_secondario.contenuto.valore == 0
        )
        carico_diagnostico_calcolato = (
            isinstance(esito_secondario, Risultato)
            and esito_secondario.variante == "errore"
            and isinstance(esito_secondario.contenuto, Chiamata)
            and len(nomi_osservatori) == 2
            and esito_secondario.contenuto.nome == nomi_osservatori[0]
            and len(esito_secondario.contenuto.argomenti) == 1
            and isinstance(esito_secondario.contenuto.argomenti[0], Letterale)
            and esito_secondario.contenuto.argomenti[0].valore == 1
        )
        esito_secondario_verificato = (
            isinstance(esito_secondario, Chiamata)
            and len(nomi_verifiche) == 2
            and esito_secondario.nome == nomi_verifiche[0]
            and len(esito_secondario.argomenti) == 2
            and isinstance(esito_secondario.argomenti[0], Letterale)
            and esito_secondario.argomenti[0].valore == 0
            and isinstance(esito_secondario.argomenti[1], Chiamata)
            and len(nomi_osservatori) == 2
            and esito_secondario.argomenti[1].nome == nomi_osservatori[0]
            and len(esito_secondario.argomenti[1].argomenti) == 1
            and isinstance(esito_secondario.argomenti[1].argomenti[0], Letterale)
            and esito_secondario.argomenti[1].argomenti[0].valore == 1
        )
        ripiego_neutro = (
            isinstance(principale.corpo, Chiamata)
            and len(principale.corpo.argomenti) == 3
            and isinstance(principale.corpo.argomenti[2], Letterale)
            and principale.corpo.argomenti[2].valore == 0
        )
        ripiego_finale_calcolato = (
            isinstance(principale.corpo, Chiamata)
            and len(principale.corpo.argomenti) == 3
            and isinstance(principale.corpo.argomenti[2], Chiamata)
            and len(nomi_osservatori) == 2
            and principale.corpo.argomenti[2].nome == nomi_osservatori[1]
            and len(principale.corpo.argomenti[2].argomenti) == 1
            and isinstance(principale.corpo.argomenti[2].argomenti[0], Letterale)
            and principale.corpo.argomenti[2].argomenti[0].valore == 1
        )
        ripiego_finale_verificato = (
            isinstance(principale.corpo, Chiamata)
            and len(principale.corpo.argomenti) == 3
            and isinstance(principale.corpo.argomenti[2], Recupero)
            and isinstance(principale.corpo.argomenti[2].ripiego, Letterale)
            and principale.corpo.argomenti[2].ripiego.valore == 1
            and isinstance(principale.corpo.argomenti[2].risultato, Chiamata)
            and len(nomi_verifiche) == 2
            and principale.corpo.argomenti[2].risultato.nome == nomi_verifiche[1]
            and len(principale.corpo.argomenti[2].risultato.argomenti) == 2
            and isinstance(
                principale.corpo.argomenti[2].risultato.argomenti[0], Letterale
            )
            and principale.corpo.argomenti[2].risultato.argomenti[0].valore == 0
            and isinstance(
                principale.corpo.argomenti[2].risultato.argomenti[1], Chiamata
            )
            and len(nomi_osservatori) == 2
            and principale.corpo.argomenti[2].risultato.argomenti[1].nome
            == nomi_osservatori[1]
            and len(
                principale.corpo.argomenti[2].risultato.argomenti[1].argomenti
            ) == 1
            and isinstance(
                principale.corpo.argomenti[2]
                .risultato.argomenti[1].argomenti[0],
                Letterale,
            )
            and principale.corpo.argomenti[2]
            .risultato.argomenti[1].argomenti[0].valore == 1
        )
        legame_ripiego = (
            principale.locali[0]
            if len(principale.locali) in (1, 2)
            else None
        )
        legame_inoltrato = (
            principale.locali[1]
            if len(principale.locali) == 2
            else legame_ripiego
        )
        inizializzatore_legame_ripiego = (
            legame_ripiego.inizializzatore
            if legame_ripiego is not None
            else None
        )
        recupero_legame_ripiego = (
            principale.corpo.argomenti[2]
            if isinstance(principale.corpo, Chiamata)
            and len(principale.corpo.argomenti) == 3
            else None
        )
        inoltro_legame_ripiego = (
            principale.corpo.argomenti[1]
            if isinstance(principale.corpo, Chiamata)
            and len(principale.corpo.argomenti) == 3
            else None
        )
        legame_ripiego_verificato = (
            legame_ripiego is not None
            and legame_ripiego.nome == "r"
            and legame_ripiego.tipo == "RisultatoIntero"
            and isinstance(inizializzatore_legame_ripiego, Chiamata)
            and len(nomi_verifiche) == 2
            and inizializzatore_legame_ripiego.nome == nomi_verifiche[1]
            and len(inizializzatore_legame_ripiego.argomenti) == 2
            and isinstance(inizializzatore_legame_ripiego.argomenti[0], Letterale)
            and inizializzatore_legame_ripiego.argomenti[0].valore == 0
            and isinstance(inizializzatore_legame_ripiego.argomenti[1], Chiamata)
            and len(nomi_osservatori) == 2
            and inizializzatore_legame_ripiego.argomenti[1].nome
            == nomi_osservatori[1]
            and len(inizializzatore_legame_ripiego.argomenti[1].argomenti) == 1
            and isinstance(
                inizializzatore_legame_ripiego.argomenti[1].argomenti[0],
                Letterale,
            )
            and inizializzatore_legame_ripiego.argomenti[1].argomenti[0].valore
            == 1
            and (
                isinstance(recupero_legame_ripiego, Recupero)
                and isinstance(recupero_legame_ripiego.risultato, Nome)
                and recupero_legame_ripiego.risultato.nome == legame_ripiego.nome
                and isinstance(recupero_legame_ripiego.ripiego, Letterale)
                and recupero_legame_ripiego.ripiego.valore == 1
                or isinstance(recupero_legame_ripiego, Nome)
                and recupero_legame_ripiego.nome == legame_ripiego.nome
                and isinstance(principale.corpo, Chiamata)
                and principale.corpo.nome in tabella
                and politica_tre_risultati(tabella[principale.corpo.nome])
            )
        )
        inizializzatore_legame_inoltrato = (
            legame_inoltrato.inizializzatore
            if legame_inoltrato is not None
            else None
        )
        due_risultati_locali_distinti = (
            len(principale.locali) == 2
            and legame_ripiego_verificato
            and legame_inoltrato is not None
            and legame_inoltrato is not legame_ripiego
            and legame_inoltrato.nome == "s"
            and legame_inoltrato.tipo == "RisultatoIntero"
            and isinstance(inizializzatore_legame_inoltrato, Chiamata)
            and len(nomi_verifiche) == 2
            and inizializzatore_legame_inoltrato.nome == nomi_verifiche[0]
            and len(inizializzatore_legame_inoltrato.argomenti) == 2
            and isinstance(inizializzatore_legame_inoltrato.argomenti[0], Letterale)
            and inizializzatore_legame_inoltrato.argomenti[0].valore == 0
            and isinstance(inizializzatore_legame_inoltrato.argomenti[1], Chiamata)
            and len(nomi_osservatori) == 2
            and inizializzatore_legame_inoltrato.argomenti[1].nome
            == nomi_osservatori[0]
            and len(inizializzatore_legame_inoltrato.argomenti[1].argomenti) == 1
            and isinstance(
                inizializzatore_legame_inoltrato.argomenti[1].argomenti[0],
                Letterale,
            )
            and inizializzatore_legame_inoltrato.argomenti[1].argomenti[0].valore
            == 1
        )
        riuso_diretto_risultato_locale = (
            legame_ripiego_verificato
            and not due_risultati_locali_distinti
            and isinstance(inoltro_legame_ripiego, Nome)
            and inoltro_legame_ripiego.nome == legame_ripiego.nome
        )
        inoltro_intermedio_risultato_locale = (
            legame_ripiego_verificato
            and isinstance(inoltro_legame_ripiego, Chiamata)
            and len(inoltro_legame_ripiego.argomenti) == 1
            and isinstance(inoltro_legame_ripiego.argomenti[0], Nome)
            and inoltro_legame_ripiego.argomenti[0].nome == legame_inoltrato.nome
            and inoltro_legame_ripiego.nome in tabella
            and inoltratore_risultato_locale(tabella[inoltro_legame_ripiego.nome])
        )
        riuso_risultato_locale = (
            riuso_diretto_risultato_locale
            or inoltro_intermedio_risultato_locale
        )
        totalizzazione_distinta = (
            coordinatrice_esito_diagnostico(coordinatrice)
            and isinstance(principale.corpo, Chiamata)
            and principale.corpo.nome == nome_gestore
            and len(principale.corpo.argomenti) == 3
            and (
                (esito_neutro and ripiego_neutro)
                or (
                    carico_diagnostico_calcolato
                    and (ripiego_neutro or ripiego_finale_calcolato)
                )
                or (
                    esito_secondario_verificato
                    and (
                        ripiego_finale_calcolato
                        or ripiego_finale_verificato
                        or legame_ripiego_verificato
                    )
                )
                or riuso_risultato_locale
            )
        )
        corpo_involucro = principale.corpo
        if (
            coordinatrice_esito_diagnostico(coordinatrice)
            and isinstance(principale.corpo, Recupero)
            and isinstance(principale.corpo.ripiego, Letterale)
        ):
            corpo_involucro = principale.corpo.risultato
        elif totalizzazione_distinta:
            corpo_involucro = principale.corpo.argomenti[0]
        argomento_ingresso = (
            corpo_involucro.argomenti[0]
            if isinstance(corpo_involucro, Chiamata)
            and len(corpo_involucro.argomenti) == 1
            else None
        )
        ingresso_letterale = (
            isinstance(argomento_ingresso, Letterale)
            and argomento_ingresso.valore <= 32767
        )
        def ingresso_strutturato_valido(espressione: Espressione | None) -> bool:
            return (
                isinstance(espressione, Elemento)
                and isinstance(espressione.struttura, Vettore)
                and espressione.struttura.compatto
                and isinstance(espressione.indice, Letterale)
                and espressione.indice.valore <= 32767
                and isinstance(espressione.ripiego, Letterale)
                and espressione.ripiego.valore <= 32767
            )

        ingresso_strutturato = ingresso_strutturato_valido(argomento_ingresso)
        fase_distinta = (
            isinstance(argomento_ingresso, Chiamata)
            and argomento_ingresso.nome not in nomi_osservatori
            and argomento_ingresso.nome in tabella
            and len(argomento_ingresso.argomenti) == 1
            and len(tabella[argomento_ingresso.nome].parametri) == 1
            and (
                osservazione_fase_calcolata(tabella[argomento_ingresso.nome])
                or fase_strutturata_calcolata(tabella[argomento_ingresso.nome])
            )
        )
        ingresso_prodotto = (
            isinstance(argomento_ingresso, Chiamata)
            and len(nomi_osservatori) == 2
            and (argomento_ingresso.nome in nomi_osservatori or fase_distinta)
            and len(argomento_ingresso.argomenti) == 1
            and ingresso_strutturato_valido(argomento_ingresso.argomenti[0])
        )
        involucro_valido = (
            (
                not principale.locali
                or legame_ripiego_verificato
                or due_risultati_locali_distinti
            )
            and isinstance(corpo_involucro, Chiamata)
            and corpo_involucro.nome == coordinatrice.nome
            and len(corpo_involucro.argomenti) == 1
            and (
                coordinatrice.tipo_risultato == "Intero"
                and corpo_involucro is principale.corpo
                or coordinatrice_esito_diagnostico(coordinatrice)
                and (
                    isinstance(principale.corpo, Recupero)
                    and isinstance(principale.corpo.ripiego, Letterale)
                    and principale.corpo.ripiego.valore == 0
                    or totalizzazione_distinta
                )
            )
            and (
                ingresso_letterale
                or ingresso_strutturato
                or ingresso_prodotto
                or (
                    fase_distinta
                    and fase_strutturata_calcolata(tabella[argomento_ingresso.nome])
                    and coordinatrice.parametri[0].tipo == "Vettore"
                )
            )
        )
        nomi_attesi = (
            nomi_osservatori
            + nomi_verifiche
            + [nome_gestore]
            + ([argomento_ingresso.nome] if fase_distinta else [])
            + [coordinatrice.nome]
            + (
                [inoltro_legame_ripiego.nome]
                if inoltro_intermedio_risultato_locale
                else []
            )
            + ["principale"]
        )
        if (
            not involucro_valido
            or len(nomi_osservatori) != 2
            or len(nomi_verifiche) != 2
            or [proc.nome for proc in procedure] != nomi_attesi
            or any(
                nome not in tabella
                or not osservazione_fase_calcolata(tabella[nome])
                for nome in nomi_osservatori
            )
            or any(
                nome not in tabella
                or not produttore_risultato_confronto_fase(tabella[nome])
                for nome in nomi_verifiche
            )
        ):
            raise Diagnosi(
                "TALE-E-TALEC-TIPO-LOCALE-001",
                coordinatrice.token,
                "la coordinatrice di fase richiede osservatori, verifiche e involucro principale canonici",
            )
    vettori_correnti: set[str] = set()
    vettori_memoria_correnti: set[str] = set()
    tipi_correnti: dict[str, str] = {}

    def tipo_expr(expr: Espressione, proc: Procedura, visibili: set[str]) -> str:
        if isinstance(expr, Letterale):
            return "Intero"
        if isinstance(expr, Nome):
            if expr.nome not in visibili:
                raise Diagnosi("TALE-E-TALEC-NOME-004", expr.token, "nome non dichiarato")
            return tipi_correnti[expr.nome]
        if isinstance(expr, Somma):
            if tipo_expr(expr.sinistro, proc, visibili) != "Intero" or tipo_expr(expr.destro, proc, visibili) != "Intero":
                raise Diagnosi("TALE-E-TALEC-TIPO-ARGOMENTI-002", expr.token, "somma applicata a una coppia")
            return "Intero"
        if isinstance(expr, Sottrazione):
            if tipo_expr(expr.sinistro, proc, visibili) != "Intero" or tipo_expr(expr.destro, proc, visibili) != "Intero":
                raise Diagnosi("TALE-E-TALEC-TIPO-ARGOMENTI-002", expr.token, "sottrazione applicata a un valore non Intero")
            return "Intero"
        if isinstance(expr, Prodotto):
            if tipo_expr(expr.sinistro, proc, visibili) != "Intero" or tipo_expr(expr.destro, proc, visibili) != "Intero":
                raise Diagnosi("TALE-E-TALEC-TIPO-ARGOMENTI-002", expr.token, "prodotto applicato a un valore non Intero")
            return "Intero"
        if isinstance(expr, Coppia):
            raise Diagnosi("TALE-E-TALEC-SINTASSI-FUNZIONE-001", expr.token, "coppia fuori da lunghezza/elemento")
        if isinstance(expr, Vettore):
            if any(tipo_expr(elemento, proc, visibili) != "Intero" for elemento in expr.elementi):
                raise Diagnosi("TALE-E-TALEC-TIPO-ARGOMENTI-002", expr.token, "le componenti del vettore devono essere Intero")
            return "Vettore"
        if isinstance(expr, Presta):
            if expr.struttura.nome not in vettori_memoria_correnti:
                raise Diagnosi("TALE-E-TALEC-PRESTITO-001", expr.token, "si può prestare soltanto un vettore posseduto")
            return "PrestitoVettore"
        if isinstance(expr, Lunghezza):
            if isinstance(expr.struttura, Nome) and expr.struttura.nome not in vettori_correnti:
                raise Diagnosi("TALE-E-TALEC-TIPO-ARGOMENTI-002", expr.token, "lunghezza richiede un Vettore")
            return "Intero"
        if isinstance(expr, Elemento):
            if isinstance(expr.struttura, Nome) and expr.struttura.nome not in vettori_correnti:
                raise Diagnosi("TALE-E-TALEC-TIPO-ARGOMENTI-002", expr.token, "elemento richiede un Vettore")
            if tipo_expr(expr.indice, proc, visibili) != "Intero" or tipo_expr(expr.ripiego, proc, visibili) != "Intero":
                raise Diagnosi("TALE-E-TALEC-TIPO-ARGOMENTI-002", expr.token, "indice e ripiego devono essere Intero")
            return "Intero"
        if isinstance(expr, Risultato):
            if tipo_expr(expr.contenuto, proc, visibili) != "Intero":
                raise Diagnosi("TALE-E-TALEC-TIPO-ARGOMENTI-002", expr.token, f"{expr.variante} richiede un Intero")
            return "RisultatoIntero"
        if isinstance(expr, Recupero):
            if tipo_expr(expr.risultato, proc, visibili) != "RisultatoIntero":
                raise Diagnosi("TALE-E-TALEC-TIPO-ARGOMENTI-002", expr.token, "recupera richiede RisultatoIntero")
            if tipo_expr(expr.ripiego, proc, visibili) != "Intero":
                raise Diagnosi("TALE-E-TALEC-TIPO-ARGOMENTI-002", expr.token, "il ripiego di recupera deve essere Intero")
            return "Intero"
        if isinstance(expr, Selezione):
            if tipo_expr(expr.confronto_sinistro, proc, visibili) != "Intero" or tipo_expr(expr.confronto_destro, proc, visibili) != "Intero":
                raise Diagnosi("TALE-E-TALEC-TIPO-ARGOMENTI-002", expr.token, "il confronto richiede due Intero")
            tipo_vero = tipo_expr(expr.valore_vero, proc, visibili)
            tipo_falso = tipo_expr(expr.valore_falso, proc, visibili)
            if tipo_vero != tipo_falso:
                raise Diagnosi("TALE-E-TALEC-TIPO-ARGOMENTI-002", expr.token, "i rami della selezione devono avere lo stesso tipo")
            return tipo_vero
        chiamata = expr
        if chiamata.nome not in tabella:
            raise Diagnosi("TALE-E-TALEC-NOME-001", chiamata.token, "procedura non dichiarata")
        firma = tabella[chiamata.nome]
        if len(chiamata.argomenti) != len(firma.parametri):
            raise Diagnosi("TALE-E-TALEC-TIPO-ARGOMENTI-001", chiamata.token, "numero di argomenti errato")
        if len(firma.parametri) == 2 and all(p.tipo == "PrestitoVettore" for p in firma.parametri):
            if all(isinstance(arg, Presta) for arg in chiamata.argomenti):
                primo, secondo = chiamata.argomenti
                assert isinstance(primo, Presta) and isinstance(secondo, Presta)
                if primo.struttura.nome == secondo.struttura.nome:
                    raise Diagnosi("TALE-E-TALEC-PRESTITO-DUPLICATO-001", secondo.token, "i due prestiti devono avere proprietari distinti")
        for arg, parametro in zip(chiamata.argomenti, firma.parametri, strict=True):
            if isinstance(arg, Nome) and arg.nome in vettori_memoria_correnti:
                raise Diagnosi("TALE-E-TALEC-PROPRIETA-001", arg.token, "un vettore posseduto non può uscire dal frame")
            if tipo_expr(arg, proc, visibili) != parametro.tipo:
                raise Diagnosi("TALE-E-TALEC-TIPO-ARGOMENTI-002", arg.token, "tipo dell'argomento incompatibile")
        return firma.tipo_risultato

    def tipo_blocco(blocco: Blocco, proc: Procedura, esterni: set[str], quanti_esterni: int) -> str:
        visibili = set(esterni)
        for indice, locale in enumerate(blocco.locali):
            if quanti_esterni + indice >= 16:
                raise Diagnosi("TALE-E-TALEC-ABI-LOCALE-001", locale.token, "oltre sedici locali attivi")
            if locale.nome in visibili:
                raise Diagnosi("TALE-E-TALEC-NOME-LOCALE-001", locale.token, "nome locale duplicato nel blocco")
            if locale.tipo != "Intero":
                raise Diagnosi("TALE-E-TALEC-TIPO-LOCALE-001", locale.token, "tipo locale non Intero")
            tipo_expr(locale.inizializzatore, proc, visibili)
            tipi_correnti[locale.nome] = "Intero"
            visibili.add(locale.nome)
        return tipo_expr(blocco.risultato, proc, visibili)

    for proc in procedure:
        assert proc.corpo is not None
        vettori_correnti.clear()
        vettori_memoria_correnti.clear()
        tipi_correnti.clear()
        tipi_correnti.update((p.nome, p.tipo) for p in proc.parametri)
        vettori_correnti.update(p.nome for p in proc.parametri if p.tipo in ("Vettore", "PrestitoVettore"))
        visibili = {p.nome for p in proc.parametri}
        for indice, locale in enumerate(proc.locali):
            if indice >= 16:
                raise Diagnosi("TALE-E-TALEC-ABI-LOCALE-001", locale.token, "oltre sedici locali")
            if locale.nome in visibili:
                raise Diagnosi("TALE-E-TALEC-NOME-LOCALE-001", locale.token, "nome locale duplicato")
            if locale.tipo == "Vettore":
                if not isinstance(locale.inizializzatore, Vettore):
                    raise Diagnosi("TALE-E-TALEC-TIPO-LOCALE-001", locale.token, "inizializzatore del Vettore non valido")
                vettori_correnti.add(locale.nome)
                if len(locale.inizializzatore.elementi) == 4:
                    vettori_memoria_correnti.add(locale.nome)
            elif locale.tipo == "Intero":
                if tipo_expr(locale.inizializzatore, proc, visibili) != "Intero":
                    raise Diagnosi("TALE-E-TALEC-TIPO-LOCALE-001", locale.token, "inizializzatore locale non Intero")
            elif locale.tipo == "RisultatoIntero":
                profilo_singolo = (
                    proc.nome == "principale"
                    and len(proc.locali) == 1
                    and isinstance(locale.inizializzatore, Chiamata)
                    and locale.inizializzatore.nome == "inoltra"
                    and not locale.inizializzatore.argomenti
                ) or (
                    proc is principale
                    and (
                        legame_ripiego_verificato
                        or due_risultati_locali_distinti
                    )
                )
                profilo_doppio_letterale = (
                    proc.nome == "principale"
                    and len(proc.locali) == 2
                    and all(legame.tipo == "RisultatoIntero" for legame in proc.locali)
                    and all(
                        isinstance(legame.inizializzatore, Chiamata)
                        and (
                            len(legame.inizializzatore.argomenti) in (0, 1, 2)
                            and all(
                                isinstance(argomento, Letterale)
                                for argomento in legame.inizializzatore.argomenti
                            )
                        )
                        for legame in proc.locali
                    )
                    and len({
                        len(legame.inizializzatore.argomenti)
                        for legame in proc.locali
                        if isinstance(legame.inizializzatore, Chiamata)
                    }) == 1
                    and len({
                        legame.inizializzatore.nome
                        for legame in proc.locali
                        if isinstance(legame.inizializzatore, Chiamata)
                    }) == 2
                )
                profilo_doppio = (
                    profilo_doppio_letterale
                    or verifiche_con_osservazioni_calcolate(proc)
                    or (proc is principale and due_risultati_locali_distinti)
                )
                if (
                    not (profilo_singolo or profilo_doppio)
                    or tipo_expr(locale.inizializzatore, proc, visibili)
                    != "RisultatoIntero"
                ):
                    raise Diagnosi(
                        "TALE-E-TALEC-TIPO-LOCALE-001", locale.token,
                        "il profilo ammette uno o due RisultatoIntero locali inizializzati da chiamate distinte e omogenee",
                    )
            else:
                raise Diagnosi("TALE-E-TALEC-TIPO-LOCALE-001", locale.token, "tipo locale non supportato")
            tipi_correnti[locale.nome] = locale.tipo
            visibili.add(locale.nome)
        locali_risultato = [locale for locale in proc.locali if locale.tipo == "RisultatoIntero"]
        if locali_risultato:
            if len(locali_risultato) == 1:
                locale_risultato = locali_risultato[0]
                recupero_locale = (
                    isinstance(proc.corpo, Recupero)
                    and isinstance(proc.corpo.risultato, Nome)
                    and proc.corpo.risultato.nome == locale_risultato.nome
                    and isinstance(proc.corpo.ripiego, Letterale)
                )
                passaggio_locale = (
                    isinstance(proc.corpo, Chiamata)
                    and (
                        proc.corpo.nome == "gestisce"
                        or verifiche_con_osservazioni_calcolate(proc)
                    )
                    and len(proc.corpo.argomenti) in (1, 2, 3)
                    and isinstance(proc.corpo.argomenti[0], Nome)
                    and proc.corpo.argomenti[0].nome == locale_risultato.nome
                    and (
                        len(proc.corpo.argomenti) == 1
                        or all(isinstance(arg, Letterale) for arg in proc.corpo.argomenti[1:])
                    )
                )
                profilo_risultati_locali = (
                    recupero_locale
                    or passaggio_locale
                    or (proc is principale and legame_ripiego_verificato)
                )
            else:
                primo, secondo = locali_risultato
                recupero_ordinato = (
                    isinstance(proc.corpo, Recupero)
                    and isinstance(proc.corpo.risultato, Nome)
                    and proc.corpo.risultato.nome == primo.nome
                    and isinstance(proc.corpo.ripiego, Recupero)
                    and isinstance(proc.corpo.ripiego.risultato, Nome)
                    and proc.corpo.ripiego.risultato.nome == secondo.nome
                    and isinstance(proc.corpo.ripiego.ripiego, Letterale)
                )
                passaggio_ordinato = (
                    isinstance(proc.corpo, Chiamata)
                    and (
                        proc.corpo.nome == "gestisce"
                        or verifiche_con_osservazioni_calcolate(proc)
                    )
                    and len(proc.corpo.argomenti) in (2, 3)
                    and all(isinstance(argomento, Nome) for argomento in proc.corpo.argomenti[:2])
                    and proc.corpo.argomenti[0].nome == primo.nome
                    and proc.corpo.argomenti[1].nome == secondo.nome
                    and (
                        len(proc.corpo.argomenti) == 2
                        or isinstance(proc.corpo.argomenti[2], Letterale)
                        or (
                            isinstance(proc.corpo.argomenti[2], Nome)
                            and verifiche_con_osservazioni_calcolate(proc)
                        )
                    )
                )
                selezione_diagnostica = coordinatrice_esito_diagnostico(proc)
                profilo_risultati_locali = (
                    recupero_ordinato
                    or passaggio_ordinato
                    or selezione_diagnostica
                    or (proc is principale and due_risultati_locali_distinti)
                )
            if not profilo_risultati_locali:
                raise Diagnosi(
                    "TALE-E-TALEC-TIPO-LOCALE-001", proc.corpo.token,
                    "i RisultatoIntero locali devono essere eliminati in ordine o passati a gestisce nel corpo",
                )
        parametri_risultato = [p for p in proc.parametri if p.tipo == "RisultatoIntero"]
        if len(parametri_risultato) == 2:
            primo_risultato, secondo_risultato = parametri_risultato
            profilo_due_parametri_risultato = (
                len(proc.parametri) in (2, 3)
                and (
                    len(proc.parametri) == 2
                    or proc.parametri[2].tipo == "Intero"
                )
                and not proc.locali
                and isinstance(proc.corpo, Recupero)
                and isinstance(proc.corpo.risultato, Nome)
                and proc.corpo.risultato.nome == primo_risultato.nome
                and isinstance(proc.corpo.ripiego, Recupero)
                and isinstance(proc.corpo.ripiego.risultato, Nome)
                and proc.corpo.ripiego.risultato.nome == secondo_risultato.nome
                and (
                    (len(proc.parametri) == 2 and isinstance(proc.corpo.ripiego.ripiego, Letterale))
                    or (
                        len(proc.parametri) == 3
                        and isinstance(proc.corpo.ripiego.ripiego, Nome)
                        and proc.corpo.ripiego.ripiego.nome == proc.parametri[2].nome
                    )
                )
            )
            if not profilo_due_parametri_risultato:
                raise Diagnosi(
                    "TALE-E-TALEC-TIPO-ARGOMENTI-002", proc.corpo.token,
                    "gestisce deve eliminare in ordine i due RisultatoIntero ricevuti",
                )
            parametri_risultato = []
        if parametri_risultato and (
            inoltratore_risultato_locale(proc) or politica_tre_risultati(proc)
        ):
            parametri_risultato = []
        if parametri_risultato:
            parametro_risultato = parametri_risultato[0]
            ripiego_parametro = (
                len(proc.parametri) == 2
                and proc.parametri[1].tipo == "Intero"
                and isinstance(proc.corpo, Recupero)
                and isinstance(proc.corpo.ripiego, Nome)
                and proc.corpo.ripiego.nome == proc.parametri[1].nome
            )
            ripiego_calcolato = (
                len(proc.parametri) == 3
                and all(p.tipo == "Intero" for p in proc.parametri[1:])
                and isinstance(proc.corpo, Recupero)
                and isinstance(proc.corpo.ripiego, Somma)
                and isinstance(proc.corpo.ripiego.sinistro, Nome)
                and proc.corpo.ripiego.sinistro.nome == proc.parametri[1].nome
                and isinstance(proc.corpo.ripiego.destro, Nome)
                and proc.corpo.ripiego.destro.nome == proc.parametri[2].nome
            )
            ripiego_locale_calcolato = (
                len(proc.parametri) == 3
                and all(p.tipo == "Intero" for p in proc.parametri[1:])
                and len(proc.locali) == 1
                and proc.locali[0].tipo == "Intero"
                and isinstance(proc.locali[0].inizializzatore, Somma)
                and isinstance(proc.locali[0].inizializzatore.sinistro, Nome)
                and proc.locali[0].inizializzatore.sinistro.nome == proc.parametri[1].nome
                and isinstance(proc.locali[0].inizializzatore.destro, Nome)
                and proc.locali[0].inizializzatore.destro.nome == proc.parametri[2].nome
                and isinstance(proc.corpo, Recupero)
                and isinstance(proc.corpo.ripiego, Nome)
                and proc.corpo.ripiego.nome == proc.locali[0].nome
            )
            ripiego_due_legami = (
                len(proc.parametri) == 3
                and all(p.tipo == "Intero" for p in proc.parametri[1:])
                and len(proc.locali) == 2
                and all(locale.tipo == "Intero" for locale in proc.locali)
                and isinstance(proc.locali[0].inizializzatore, Somma)
                and isinstance(proc.locali[0].inizializzatore.sinistro, Nome)
                and proc.locali[0].inizializzatore.sinistro.nome
                == proc.parametri[1].nome
                and isinstance(proc.locali[0].inizializzatore.destro, Nome)
                and proc.locali[0].inizializzatore.destro.nome
                == proc.parametri[2].nome
                and isinstance(proc.locali[1].inizializzatore, Nome)
                and proc.locali[1].inizializzatore.nome == proc.locali[0].nome
                and isinstance(proc.corpo, Recupero)
                and isinstance(proc.corpo.ripiego, Nome)
                and proc.corpo.ripiego.nome == proc.locali[1].nome
            )
            ripiego_due_calcoli = (
                len(proc.parametri) == 3
                and all(p.tipo == "Intero" for p in proc.parametri[1:])
                and len(proc.locali) == 2
                and all(locale.tipo == "Intero" for locale in proc.locali)
                and isinstance(proc.locali[0].inizializzatore, Somma)
                and isinstance(proc.locali[0].inizializzatore.sinistro, Nome)
                and proc.locali[0].inizializzatore.sinistro.nome
                == proc.parametri[1].nome
                and isinstance(proc.locali[0].inizializzatore.destro, Nome)
                and proc.locali[0].inizializzatore.destro.nome
                == proc.parametri[2].nome
                and isinstance(proc.locali[1].inizializzatore, Somma)
                and isinstance(proc.locali[1].inizializzatore.sinistro, Nome)
                and proc.locali[1].inizializzatore.sinistro.nome
                == proc.locali[0].nome
                and isinstance(proc.locali[1].inizializzatore.destro, Nome)
                and proc.locali[1].inizializzatore.destro.nome
                == proc.parametri[2].nome
                and isinstance(proc.corpo, Recupero)
                and isinstance(proc.corpo.ripiego, Nome)
                and proc.corpo.ripiego.nome == proc.locali[1].nome
            )
            ripiego_riuso_locale = (
                len(proc.parametri) == 3
                and all(p.tipo == "Intero" for p in proc.parametri[1:])
                and len(proc.locali) == 3
                and all(locale.tipo == "Intero" for locale in proc.locali)
                and isinstance(proc.locali[0].inizializzatore, Somma)
                and isinstance(proc.locali[0].inizializzatore.sinistro, Nome)
                and proc.locali[0].inizializzatore.sinistro.nome
                == proc.parametri[1].nome
                and isinstance(proc.locali[0].inizializzatore.destro, Nome)
                and proc.locali[0].inizializzatore.destro.nome
                == proc.parametri[2].nome
                and isinstance(proc.locali[1].inizializzatore, Somma)
                and isinstance(proc.locali[1].inizializzatore.sinistro, Nome)
                and proc.locali[1].inizializzatore.sinistro.nome
                == proc.locali[0].nome
                and isinstance(proc.locali[1].inizializzatore.destro, Nome)
                and proc.locali[1].inizializzatore.destro.nome
                == proc.parametri[2].nome
                and isinstance(proc.locali[2].inizializzatore, Somma)
                and isinstance(proc.locali[2].inizializzatore.sinistro, Nome)
                and proc.locali[2].inizializzatore.sinistro.nome
                == proc.locali[0].nome
                and isinstance(proc.locali[2].inizializzatore.destro, Nome)
                and proc.locali[2].inizializzatore.destro.nome
                == proc.locali[1].nome
                and isinstance(proc.corpo, Recupero)
                and isinstance(proc.corpo.ripiego, Nome)
                and proc.corpo.ripiego.nome == proc.locali[2].nome
            )
            ripiego_blocchi_dominati = (
                len(proc.parametri) == 3
                and all(p.tipo == "Intero" for p in proc.parametri[1:])
                and len(proc.locali) == 2
                and all(locale.tipo == "Intero" for locale in proc.locali)
                and isinstance(proc.locali[0].inizializzatore, Somma)
                and isinstance(proc.locali[0].inizializzatore.sinistro, Nome)
                and proc.locali[0].inizializzatore.sinistro.nome
                == proc.parametri[1].nome
                and isinstance(proc.locali[0].inizializzatore.destro, Nome)
                and proc.locali[0].inizializzatore.destro.nome
                == proc.parametri[2].nome
                and isinstance(proc.locali[1].inizializzatore, Selezione)
                and isinstance(
                    proc.locali[1].inizializzatore.confronto_sinistro, Nome
                )
                and proc.locali[1].inizializzatore.confronto_sinistro.nome
                == proc.parametri[2].nome
                and isinstance(
                    proc.locali[1].inizializzatore.confronto_destro, Letterale
                )
                and proc.locali[1].inizializzatore.confronto_destro.valore == 2
                and isinstance(proc.locali[1].inizializzatore.valore_vero, Somma)
                and isinstance(
                    proc.locali[1].inizializzatore.valore_vero.sinistro, Nome
                )
                and proc.locali[1].inizializzatore.valore_vero.sinistro.nome
                == proc.locali[0].nome
                and isinstance(
                    proc.locali[1].inizializzatore.valore_vero.destro, Nome
                )
                and proc.locali[1].inizializzatore.valore_vero.destro.nome
                == proc.parametri[2].nome
                and isinstance(proc.locali[1].inizializzatore.valore_falso, Somma)
                and isinstance(
                    proc.locali[1].inizializzatore.valore_falso.sinistro, Nome
                )
                and proc.locali[1].inizializzatore.valore_falso.sinistro.nome
                == proc.locali[0].nome
                and isinstance(
                    proc.locali[1].inizializzatore.valore_falso.destro, Nome
                )
                and proc.locali[1].inizializzatore.valore_falso.destro.nome
                == proc.parametri[1].nome
                and isinstance(proc.corpo, Recupero)
                and isinstance(proc.corpo.ripiego, Nome)
                and proc.corpo.ripiego.nome == proc.locali[1].nome
            )
            ripiego_unione_post_ramo = (
                len(proc.parametri) == 3
                and all(p.tipo == "Intero" for p in proc.parametri[1:])
                and len(proc.locali) == 3
                and all(locale.tipo == "Intero" for locale in proc.locali)
                and isinstance(proc.locali[0].inizializzatore, Somma)
                and isinstance(proc.locali[0].inizializzatore.sinistro, Nome)
                and proc.locali[0].inizializzatore.sinistro.nome
                == proc.parametri[1].nome
                and isinstance(proc.locali[0].inizializzatore.destro, Nome)
                and proc.locali[0].inizializzatore.destro.nome
                == proc.parametri[2].nome
                and isinstance(proc.locali[1].inizializzatore, Selezione)
                and isinstance(
                    proc.locali[1].inizializzatore.confronto_sinistro, Nome
                )
                and proc.locali[1].inizializzatore.confronto_sinistro.nome
                == proc.parametri[2].nome
                and isinstance(
                    proc.locali[1].inizializzatore.confronto_destro, Nome
                )
                and proc.locali[1].inizializzatore.confronto_destro.nome
                == proc.parametri[1].nome
                and isinstance(proc.locali[1].inizializzatore.valore_vero, Somma)
                and isinstance(
                    proc.locali[1].inizializzatore.valore_vero.sinistro, Nome
                )
                and proc.locali[1].inizializzatore.valore_vero.sinistro.nome
                == proc.locali[0].nome
                and isinstance(
                    proc.locali[1].inizializzatore.valore_vero.destro, Nome
                )
                and proc.locali[1].inizializzatore.valore_vero.destro.nome
                == proc.parametri[2].nome
                and isinstance(proc.locali[1].inizializzatore.valore_falso, Somma)
                and isinstance(
                    proc.locali[1].inizializzatore.valore_falso.sinistro, Nome
                )
                and proc.locali[1].inizializzatore.valore_falso.sinistro.nome
                == proc.locali[0].nome
                and isinstance(
                    proc.locali[1].inizializzatore.valore_falso.destro, Nome
                )
                and proc.locali[1].inizializzatore.valore_falso.destro.nome
                == proc.parametri[1].nome
                and isinstance(proc.locali[2].inizializzatore, Somma)
                and isinstance(proc.locali[2].inizializzatore.sinistro, Nome)
                and proc.locali[2].inizializzatore.sinistro.nome
                == proc.locali[1].nome
                and isinstance(proc.locali[2].inizializzatore.destro, Nome)
                and proc.locali[2].inizializzatore.destro.nome
                == proc.parametri[2].nome
                and isinstance(proc.corpo, Recupero)
                and isinstance(proc.corpo.ripiego, Nome)
                and proc.corpo.ripiego.nome == proc.locali[2].nome
            )
            ripiego_riuso_post_unione = (
                len(proc.parametri) == 3
                and all(p.tipo == "Intero" for p in proc.parametri[1:])
                and len(proc.locali) == 4
                and all(locale.tipo == "Intero" for locale in proc.locali)
                and isinstance(proc.locali[0].inizializzatore, Somma)
                and isinstance(proc.locali[0].inizializzatore.sinistro, Nome)
                and proc.locali[0].inizializzatore.sinistro.nome
                == proc.parametri[1].nome
                and isinstance(proc.locali[0].inizializzatore.destro, Nome)
                and proc.locali[0].inizializzatore.destro.nome
                == proc.parametri[2].nome
                and isinstance(proc.locali[1].inizializzatore, Selezione)
                and isinstance(proc.locali[1].inizializzatore.confronto_sinistro, Nome)
                and proc.locali[1].inizializzatore.confronto_sinistro.nome
                == proc.parametri[2].nome
                and isinstance(proc.locali[1].inizializzatore.confronto_destro, Nome)
                and proc.locali[1].inizializzatore.confronto_destro.nome
                == proc.parametri[1].nome
                and isinstance(proc.locali[1].inizializzatore.valore_vero, Somma)
                and isinstance(proc.locali[1].inizializzatore.valore_vero.sinistro, Nome)
                and proc.locali[1].inizializzatore.valore_vero.sinistro.nome
                == proc.locali[0].nome
                and isinstance(proc.locali[1].inizializzatore.valore_vero.destro, Nome)
                and proc.locali[1].inizializzatore.valore_vero.destro.nome
                == proc.parametri[2].nome
                and isinstance(proc.locali[1].inizializzatore.valore_falso, Nome)
                and proc.locali[1].inizializzatore.valore_falso.nome
                == proc.locali[0].nome
                and isinstance(proc.locali[2].inizializzatore, Somma)
                and isinstance(proc.locali[2].inizializzatore.sinistro, Nome)
                and proc.locali[2].inizializzatore.sinistro.nome
                == proc.locali[1].nome
                and isinstance(proc.locali[2].inizializzatore.destro, Nome)
                and proc.locali[2].inizializzatore.destro.nome
                == proc.parametri[2].nome
                and isinstance(proc.locali[3].inizializzatore, Somma)
                and isinstance(proc.locali[3].inizializzatore.sinistro, Nome)
                and proc.locali[3].inizializzatore.sinistro.nome
                == proc.locali[1].nome
                and isinstance(proc.locali[3].inizializzatore.destro, Nome)
                and proc.locali[3].inizializzatore.destro.nome
                == proc.locali[2].nome
                and isinstance(proc.corpo, Recupero)
                and isinstance(proc.corpo.ripiego, Nome)
                and proc.corpo.ripiego.nome == proc.locali[3].nome
            )
            ripiego_due_parametri_unione = (
                due_componenti_unione_parametro_risultato(proc)
            )
            ripiego_letterale = (
                len(proc.parametri) == 1
                and isinstance(proc.corpo, Recupero)
                and isinstance(proc.corpo.ripiego, Letterale)
            )
            ripiego_diretto = not proc.locali and (
                isinstance(proc.corpo, Recupero)
                and isinstance(proc.corpo.risultato, Nome)
                and proc.corpo.risultato.nome == parametro_risultato.nome
                and (ripiego_letterale or ripiego_parametro or ripiego_calcolato)
            )
            ripiego_locale = (
                (
                    ripiego_locale_calcolato
                    or ripiego_due_legami
                    or ripiego_due_calcoli
                    or ripiego_riuso_locale
                    or ripiego_blocchi_dominati
                    or ripiego_unione_post_ramo
                    or ripiego_riuso_post_unione
                    or ripiego_due_parametri_unione
                )
                and isinstance(proc.corpo.risultato, Nome)
                and proc.corpo.risultato.nome == parametro_risultato.nome
            )
            if not (ripiego_diretto or ripiego_locale):
                raise Diagnosi(
                    "TALE-E-TALEC-TIPO-ARGOMENTI-002", proc.corpo.token,
                    "gestisce deve eliminare il risultato con il ripiego dichiarato o con la catena locale calcolata ammessa",
                )
        if isinstance(proc.corpo, Controllo):
            if tipo_expr(proc.corpo.confronto_sinistro, proc, visibili) != "Intero" or tipo_expr(proc.corpo.confronto_destro, proc, visibili) != "Intero":
                raise Diagnosi("TALE-E-TALEC-TIPO-ARGOMENTI-002", proc.corpo.token, "il confronto richiede due Intero")
            tipo_vero = tipo_blocco(proc.corpo.ramo_vero, proc, visibili, len(proc.locali))
            tipo_falso = tipo_blocco(proc.corpo.ramo_falso, proc, visibili, len(proc.locali))
            if tipo_vero != proc.tipo_risultato or tipo_falso != proc.tipo_risultato:
                raise Diagnosi("TALE-E-TALEC-TIPO-RISULTATO-001", proc.corpo.token, "ramo incompatibile con il risultato dichiarato")
        elif isinstance(proc.corpo, Iterazione):
            ciclo = proc.corpo
            tipo_expr(ciclo.inizio, proc, visibili)
            tipo_expr(ciclo.limite, proc, visibili)
            tipo_expr(ciclo.iniziale, proc, visibili)
            if len(proc.locali) + 2 > 16:
                raise Diagnosi("TALE-E-TALEC-ABI-LOCALE-001", ciclo.indice_token, "oltre sedici locali attivi")
            if ciclo.indice in visibili or ciclo.accumulatore in visibili or ciclo.indice == ciclo.accumulatore:
                raise Diagnosi("TALE-E-TALEC-NOME-LOCALE-001", ciclo.accumulatore_token, "nome del ciclo duplicato o ombreggiato")
            if ciclo.tipo_accumulatore != "Intero":
                raise Diagnosi("TALE-E-TALEC-TIPO-LOCALE-001", ciclo.accumulatore_token, "tipo accumulatore non Intero")
            tipi_correnti[ciclo.indice] = "Intero"
            tipi_correnti[ciclo.accumulatore] = "Intero"
            tipo_expr(ciclo.passo, proc, visibili | {ciclo.indice, ciclo.accumulatore})
        else:
            tipo_corpo = tipo_expr(proc.corpo, proc, visibili)
            if tipo_corpo != proc.tipo_risultato:
                if "RisultatoIntero" in (tipo_corpo, proc.tipo_risultato):
                    raise Diagnosi("TALE-E-TALEC-TIPO-RISULTATO-001", proc.corpo.token, "corpo incompatibile con il risultato dichiarato")
                raise Diagnosi("TALE-E-TALEC-TIPO-ARGOMENTI-002", proc.corpo.token, "corpo incompatibile con il risultato dichiarato")

    def chiamate(expr: Espressione) -> set[str]:
        if isinstance(expr, (Letterale, Nome, Coppia, Presta, Lunghezza)):
            return set()
        if isinstance(expr, Vettore):
            return set().union(*(chiamate(elemento) for elemento in expr.elementi))
        if isinstance(expr, Elemento):
            return chiamate(expr.indice) | chiamate(expr.ripiego)
        if isinstance(expr, Risultato):
            return chiamate(expr.contenuto)
        if isinstance(expr, Recupero):
            return chiamate(expr.risultato) | chiamate(expr.ripiego)
        if isinstance(expr, (Somma, Sottrazione, Prodotto)):
            return chiamate(expr.sinistro) | chiamate(expr.destro)
        if isinstance(expr, Selezione):
            return (
                chiamate(expr.confronto_sinistro)
                | chiamate(expr.confronto_destro)
                | chiamate(expr.valore_vero)
                | chiamate(expr.valore_falso)
            )
        return {expr.nome} | set().union(*(chiamate(a) for a in expr.argomenti))

    def espressioni_procedura(proc: Procedura) -> list[Espressione]:
        corpo = proc.corpo
        assert corpo is not None
        risultato = [locale.inizializzatore for locale in proc.locali]
        if isinstance(corpo, Controllo):
            risultato.extend((corpo.confronto_sinistro, corpo.confronto_destro))
            for blocco in (corpo.ramo_vero, corpo.ramo_falso):
                risultato.extend(locale.inizializzatore for locale in blocco.locali)
                risultato.append(blocco.risultato)
        elif isinstance(corpo, Iterazione):
            risultato.extend((corpo.inizio, corpo.limite, corpo.iniziale, corpo.passo))
        else:
            risultato.append(corpo)
        return risultato

    grafo = {nome: set().union(*(chiamate(e) for e in espressioni_procedura(proc))) for nome, proc in tabella.items()}
    indice = 0
    indici: dict[str, int] = {}
    minimi: dict[str, int] = {}
    pila: list[str] = []
    in_pila: set[str] = set()
    componenti: list[set[str]] = []

    def componente(nome: str) -> None:
        nonlocal indice
        indici[nome] = minimi[nome] = indice
        indice += 1
        pila.append(nome)
        in_pila.add(nome)
        for destinazione in grafo[nome]:
            if destinazione not in indici:
                componente(destinazione)
                minimi[nome] = min(minimi[nome], minimi[destinazione])
            elif destinazione in in_pila:
                minimi[nome] = min(minimi[nome], indici[destinazione])
        if minimi[nome] == indici[nome]:
            gruppo: set[str] = set()
            while True:
                estratto = pila.pop()
                in_pila.remove(estratto)
                gruppo.add(estratto)
                if estratto == nome:
                    break
            componenti.append(gruppo)

    for nome in tabella:
        if nome not in indici:
            componente(nome)

    def chiamate_nodo(expr: Espressione) -> list[Chiamata]:
        if isinstance(expr, Chiamata):
            return [expr] + [nodo for arg in expr.argomenti for nodo in chiamate_nodo(arg)]
        if isinstance(expr, (Somma, Sottrazione, Prodotto)):
            return chiamate_nodo(expr.sinistro) + chiamate_nodo(expr.destro)
        if isinstance(expr, Selezione):
            return sum((chiamate_nodo(x) for x in (expr.confronto_sinistro, expr.confronto_destro, expr.valore_vero, expr.valore_falso)), [])
        if isinstance(expr, Elemento):
            return chiamate_nodo(expr.indice) + chiamate_nodo(expr.ripiego)
        if isinstance(expr, Risultato):
            return chiamate_nodo(expr.contenuto)
        if isinstance(expr, Recupero):
            return chiamate_nodo(expr.risultato) + chiamate_nodo(expr.ripiego)
        return []

    def valore_aritmetico_costante(expr: Espressione) -> int | None:
        if isinstance(expr, Letterale):
            return expr.valore
        if isinstance(expr, (Somma, Sottrazione, Prodotto)):
            sinistro = valore_aritmetico_costante(expr.sinistro)
            destro = valore_aritmetico_costante(expr.destro)
            if sinistro is None or destro is None:
                return None
            if isinstance(expr, Somma):
                return sinistro + destro
            if isinstance(expr, Sottrazione):
                return sinistro - destro
            return sinistro * destro
        return None

    def sottrazioni_valide(
        expr: Espressione,
        parametro: str,
        protetta: bool,
        costante_ammessa: bool = False,
    ) -> None:
        if isinstance(expr, Sottrazione):
            sinistro_costante = valore_aritmetico_costante(expr.sinistro)
            destro_costante = valore_aritmetico_costante(expr.destro)
            valida_costante = (
                costante_ammessa
                and sinistro_costante is not None
                and destro_costante is not None
                and sinistro_costante >= destro_costante
            )
            valida = valida_costante or (
                protetta
                and isinstance(expr.sinistro, Nome)
                and expr.sinistro.nome == parametro
                and isinstance(expr.destro, Letterale)
                and expr.destro.valore == 1
            )
            if not valida:
                raise Diagnosi("TALE-E-TALEC-SOTTRAZIONE-001", expr.token, "sottrazione non dimostrata dal caso base")
            sottrazioni_valide(expr.sinistro, parametro, protetta, costante_ammessa)
            sottrazioni_valide(expr.destro, parametro, protetta, costante_ammessa)
        elif isinstance(expr, (Somma, Prodotto)):
            sottrazioni_valide(expr.sinistro, parametro, protetta, costante_ammessa)
            sottrazioni_valide(expr.destro, parametro, protetta, costante_ammessa)
        elif isinstance(expr, Chiamata):
            for argomento in expr.argomenti:
                sottrazioni_valide(argomento, parametro, protetta, costante_ammessa)
        elif isinstance(expr, Selezione):
            for parte in (expr.confronto_sinistro, expr.confronto_destro, expr.valore_vero, expr.valore_falso):
                sottrazioni_valide(parte, parametro, protetta, costante_ammessa)
        elif isinstance(expr, Elemento):
            sottrazioni_valide(expr.indice, parametro, protetta, costante_ammessa)
            sottrazioni_valide(expr.ripiego, parametro, protetta, costante_ammessa)
        elif isinstance(expr, Risultato):
            sottrazioni_valide(expr.contenuto, parametro, protetta)
        elif isinstance(expr, Recupero):
            sottrazioni_valide(expr.risultato, parametro, protetta)
            sottrazioni_valide(expr.ripiego, parametro, protetta)

    for gruppo in componenti:
        ricorsivo = len(gruppo) > 1 or any(nome in grafo[nome] for nome in gruppo)
        if not ricorsivo:
            continue
        for nome in gruppo:
            proc = tabella[nome]
            corpo = proc.corpo
            struttura = len(proc.parametri) == 1 and proc.parametri[0].tipo == "Intero" and isinstance(corpo, Controllo)
            if not struttura:
                raise Diagnosi("TALE-E-TALEC-SEMANTICA-FUNZIONE-002", proc.token, "ricorsione fuori dal profilo disciplinato")
            assert isinstance(corpo, Controllo)
            parametro = proc.parametri[0].nome
            base_zero = isinstance(corpo.confronto_sinistro, Nome) and corpo.confronto_sinistro.nome == parametro and isinstance(corpo.confronto_destro, Letterale) and corpo.confronto_destro.valore == 0
            if not base_zero:
                raise Diagnosi("TALE-E-TALEC-RICORSIONE-BASE-001", corpo.token, "caso base ricorsivo non riconosciuto")
            base = [x.inizializzatore for x in corpo.ramo_vero.locali] + [corpo.ramo_vero.risultato]
            if any(nodo.nome in gruppo for expr in base for nodo in chiamate_nodo(expr)):
                raise Diagnosi("TALE-E-TALEC-RICORSIONE-BASE-001", corpo.ramo_vero.risultato.token, "chiamata ricorsiva nel caso base")
            ricorsive = [nodo for expr in [*[x.inizializzatore for x in corpo.ramo_falso.locali], corpo.ramo_falso.risultato] for nodo in chiamate_nodo(expr) if nodo.nome in gruppo]
            if not ricorsive:
                raise Diagnosi("TALE-E-TALEC-RICORSIONE-MISURA-001", corpo.ramo_falso.risultato.token, "componente senza arco decrescente")
            for nodo in ricorsive:
                argomento = nodo.argomenti[0] if len(nodo.argomenti) == 1 else None
                decrescente = isinstance(argomento, Sottrazione) and isinstance(argomento.sinistro, Nome) and argomento.sinistro.nome == parametro and isinstance(argomento.destro, Letterale) and argomento.destro.valore == 1
                if not decrescente:
                    raise Diagnosi("TALE-E-TALEC-RICORSIONE-MISURA-001", nodo.token, "argomento ricorsivo non strettamente decrescente")

    for proc in procedure:
        parametro = proc.parametri[0].nome if len(proc.parametri) == 1 else ""
        corpo = proc.corpo
        assert corpo is not None
        costante_ammessa = (
            osservazione_fase_calcolata(proc)
            or fase_strutturata_calcolata(proc)
            or verifiche_con_osservazioni_calcolate(proc)
        )
        for locale in proc.locali:
            sottrazioni_valide(
                locale.inizializzatore, parametro, False, costante_ammessa
            )
        if isinstance(corpo, Controllo):
            base_zero = (
                isinstance(corpo.confronto_sinistro, Nome)
                and corpo.confronto_sinistro.nome == parametro
                and isinstance(corpo.confronto_destro, Letterale)
                and corpo.confronto_destro.valore == 0
            )
            sottrazioni_valide(corpo.ramo_vero.risultato, parametro, False)
            sottrazioni_valide(corpo.ramo_falso.risultato, parametro, base_zero)
        else:
            for expr in espressioni_procedura(proc):
                sottrazioni_valide(expr, parametro, False, costante_ammessa)
    return tabella


def forma_ir(procedure: tuple[Procedura, ...]) -> bytes:
    variabili = any(p.locali for p in procedure)

    def contiene_sottrazione(e: Espressione) -> bool:
        if isinstance(e, Sottrazione):
            return True
        if isinstance(e, (Somma, Prodotto)):
            return contiene_sottrazione(e.sinistro) or contiene_sottrazione(e.destro)
        if isinstance(e, Chiamata):
            return any(contiene_sottrazione(a) for a in e.argomenti)
        if isinstance(e, Selezione):
            return any(contiene_sottrazione(x) for x in (e.confronto_sinistro, e.confronto_destro, e.valore_vero, e.valore_falso))
        if isinstance(e, Elemento):
            return contiene_sottrazione(e.indice) or contiene_sottrazione(e.ripiego)
        if isinstance(e, Risultato):
            return contiene_sottrazione(e.contenuto)
        if isinstance(e, Recupero):
            return contiene_sottrazione(e.risultato) or contiene_sottrazione(e.ripiego)
        return False

    def contiene_selezione(e: Espressione) -> bool:
        if isinstance(e, Selezione):
            return True
        if isinstance(e, (Somma, Sottrazione, Prodotto)):
            return contiene_selezione(e.sinistro) or contiene_selezione(e.destro)
        if isinstance(e, Chiamata):
            return any(contiene_selezione(a) for a in e.argomenti)
        if isinstance(e, Elemento):
            return contiene_selezione(e.indice) or contiene_selezione(e.ripiego)
        if isinstance(e, Risultato):
            return contiene_selezione(e.contenuto)
        if isinstance(e, Recupero):
            return contiene_selezione(e.risultato) or contiene_selezione(e.ripiego)
        return False

    def contiene_dati(e: Espressione) -> bool:
        if isinstance(e, (Coppia, Lunghezza, Elemento)):
            return True
        if isinstance(e, (Somma, Sottrazione, Prodotto)):
            return contiene_dati(e.sinistro) or contiene_dati(e.destro)
        if isinstance(e, Chiamata):
            return any(contiene_dati(a) for a in e.argomenti)
        if isinstance(e, Selezione):
            return any(contiene_dati(x) for x in (e.confronto_sinistro, e.confronto_destro, e.valore_vero, e.valore_falso))
        if isinstance(e, Risultato):
            return contiene_dati(e.contenuto)
        if isinstance(e, Recupero):
            return contiene_dati(e.risultato) or contiene_dati(e.ripiego)
        return False

    def contiene_aggregati(e: Espressione) -> bool:
        if isinstance(e, Vettore):
            return True
        if isinstance(e, (Lunghezza, Elemento)):
            if isinstance(e.struttura, (Nome, Vettore)):
                return True
        if isinstance(e, (Somma, Sottrazione, Prodotto)):
            return contiene_aggregati(e.sinistro) or contiene_aggregati(e.destro)
        if isinstance(e, Chiamata):
            return any(contiene_aggregati(a) for a in e.argomenti)
        if isinstance(e, Selezione):
            return any(contiene_aggregati(x) for x in (e.confronto_sinistro, e.confronto_destro, e.valore_vero, e.valore_falso))
        if isinstance(e, Elemento):
            return contiene_aggregati(e.indice) or contiene_aggregati(e.ripiego)
        if isinstance(e, Risultato):
            return contiene_aggregati(e.contenuto)
        if isinstance(e, Recupero):
            return contiene_aggregati(e.risultato) or contiene_aggregati(e.ripiego)
        return False

    selezione = any(
        (isinstance(p.corpo, (Letterale, Nome, Somma, Sottrazione, Prodotto, Chiamata, Selezione)) and contiene_selezione(p.corpo))
        or any(contiene_selezione(l.inizializzatore) for l in p.locali)
        for p in procedure
    )
    dati = any(
        any(contiene_dati(l.inizializzatore) for l in p.locali)
        or (isinstance(p.corpo, Iterazione) and any(contiene_dati(x) for x in (p.corpo.inizio, p.corpo.limite, p.corpo.iniziale, p.corpo.passo)))
        or (isinstance(p.corpo, Controllo) and any(contiene_dati(x) for x in (p.corpo.confronto_sinistro, p.corpo.confronto_destro)))
        or (isinstance(p.corpo, (Letterale, Nome, Somma, Sottrazione, Prodotto, Chiamata, Selezione, Coppia, Lunghezza, Elemento)) and contiene_dati(p.corpo))
        for p in procedure
    )
    aggregati = any(
        any(par.tipo in ("Vettore", "PrestitoVettore") for par in p.parametri)
        or
        any(contiene_aggregati(l.inizializzatore) for l in p.locali)
        or (isinstance(p.corpo, Iterazione) and any(contiene_aggregati(x) for x in (p.corpo.inizio, p.corpo.limite, p.corpo.iniziale, p.corpo.passo)))
        or (isinstance(p.corpo, (Letterale, Nome, Somma, Sottrazione, Prodotto, Chiamata, Selezione, Coppia, Vettore, Lunghezza, Elemento)) and contiene_aggregati(p.corpo))
        for p in procedure
    )

    doppio_prestito = any(len(p.parametri) == 2 and all(par.tipo == "PrestitoVettore" for par in p.parametri) for p in procedure)
    prestito = any(any(par.tipo == "PrestitoVettore" for par in p.parametri) for p in procedure)
    passaggio = any(any(par.tipo == "Vettore" for par in p.parametri) for p in procedure)
    memoria = any(
        isinstance(locale.inizializzatore, Vettore) and len(locale.inizializzatore.elementi) == 4
        for p in procedure for locale in p.locali
    )
    vettori_ir: set[str] = set()
    tipi_ir: dict[str, str] = {}

    def expr(e: Espressione, nomi_locali: set[str]) -> dict:
        if isinstance(e, Letterale):
            return {"forma": "letterale", "tipo": "Intero", "valore": e.valore}
        if isinstance(e, Nome):
            forma = "locale" if e.nome in nomi_locali else "parametro"
            tipo = tipi_ir[e.nome]
            # Nel documento TALE-0 il parametro conserva PrestitoVettore nella
            # firma, mentre il suo uso espressivo denota la vista Vettore.
            if forma == "parametro" and tipo == "PrestitoVettore":
                tipo = "Vettore"
            return {"forma": forma, "tipo": tipo, "nome": e.nome}
        if isinstance(e, Somma):
            return {"forma": "somma", "tipo": "Intero", "operandi": [expr(e.sinistro, nomi_locali), expr(e.destro, nomi_locali)]}
        if isinstance(e, Sottrazione):
            return {"forma": "sottrazione_controllata", "tipo": "Intero", "operandi": [expr(e.sinistro, nomi_locali), expr(e.destro, nomi_locali)]}
        if isinstance(e, Prodotto):
            return {"forma": "prodotto", "tipo": "Intero", "operandi": [expr(e.sinistro, nomi_locali), expr(e.destro, nomi_locali)]}
        if isinstance(e, Selezione):
            vero = expr(e.valore_vero, nomi_locali)
            falso = expr(e.valore_falso, nomi_locali)
            if vero["tipo"] != falso["tipo"]:
                raise ValueError("alternativa TALE-0 con tipi discordanti")
            return {
                "forma": "selezione",
                "tipo": vero["tipo"],
                "condizione": {
                    "forma": "uguaglianza",
                    "operandi": [expr(e.confronto_sinistro, nomi_locali), expr(e.confronto_destro, nomi_locali)],
                },
                "allora": vero,
                "altrimenti": falso,
            }
        if isinstance(e, Coppia):
            return {"forma": "coppia", "tipo": "Coppia[Intero]", "elementi": [expr(e.primo, nomi_locali), expr(e.secondo, nomi_locali)]}
        if isinstance(e, Lunghezza):
            if isinstance(e.struttura, Coppia):
                return {"forma": "letterale", "tipo": "Intero", "valore": 2}
            return {"forma": "lunghezza", "tipo": "Intero", "struttura": expr(e.struttura, nomi_locali)}
        if isinstance(e, Vettore):
            if e.compatto:
                assert all(isinstance(x, Letterale) for x in e.elementi)
                descrittore = sum(
                    x.valore << (16 * i) for i, x in enumerate(e.elementi)
                ) | (len(e.elementi) << 48)
                return {
                    "forma": "vettore_compatto",
                    "tipo": "VettoreCompatto[Intero]",
                    "descrittore": descrittore,
                }
            nodo = {"forma": "vettore", "tipo": "Vettore", "elementi": [expr(x, nomi_locali) for x in e.elementi]}
            if len(e.elementi) == 4:
                nodo["rappresentazione"] = "frame-posseduto"
            return nodo
        if isinstance(e, Presta):
            return {"forma": "prestito_immutabile", "tipo": "PrestitoVettore", "struttura": expr(e.struttura, nomi_locali)}
        if isinstance(e, Elemento):
            return {
                "forma": "accesso_totalizzato", "tipo": "Intero",
                "struttura": expr(e.struttura, nomi_locali),
                "indice": expr(e.indice, nomi_locali), "ripiego": expr(e.ripiego, nomi_locali),
            }
        if isinstance(e, Risultato):
            return {
                "forma": "risultato", "tipo": "RisultatoIntero",
                "variante": e.variante, "contenuto": expr(e.contenuto, nomi_locali),
            }
        if isinstance(e, Recupero):
            return {
                "forma": "recupero_risultato", "tipo": "Intero",
                "risultato": expr(e.risultato, nomi_locali),
                "ripiego": expr(e.ripiego, nomi_locali),
            }
        assert isinstance(e, Chiamata)
        firma = next(p for p in procedure if p.nome == e.nome)
        return {"forma": "chiamata", "tipo": firma.tipo_risultato, "procedura": e.nome, "argomenti": [expr(a, nomi_locali) for a in e.argomenti]}

    controllo = any(isinstance(p.corpo, Controllo) for p in procedure)
    iterazione = any(isinstance(p.corpo, Iterazione) for p in procedure)

    def procedura_contiene_sottrazione(p: Procedura) -> bool:
        assert p.corpo is not None
        espressioni = [locale.inizializzatore for locale in p.locali]
        if isinstance(p.corpo, Controllo):
            espressioni.extend((p.corpo.confronto_sinistro, p.corpo.confronto_destro))
            for blocco in (p.corpo.ramo_vero, p.corpo.ramo_falso):
                espressioni.extend(locale.inizializzatore for locale in blocco.locali)
                espressioni.append(blocco.risultato)
        elif isinstance(p.corpo, Iterazione):
            espressioni.extend((p.corpo.inizio, p.corpo.limite, p.corpo.iniziale, p.corpo.passo))
        else:
            espressioni.append(p.corpo)
        return any(contiene_sottrazione(e) for e in espressioni)

    funzionale_ricorsivo = any(procedura_contiene_sottrazione(p) for p in procedure)
    formato = "TALE-0-funzionale-ricorsivo-v1" if funzionale_ricorsivo else ("TALE-0-doppio-prestito-v1" if doppio_prestito else ("TALE-0-prestito-immutabile-v1" if prestito else ("TALE-0-memoria-posseduta-v1" if memoria else ("TALE-0-passaggio-aggregati-v1" if passaggio else ("TALE-0-aggregati-v1" if aggregati else ("TALE-0-dati-v1" if dati else ("TALE-0-iterazione-v1" if iterazione else ("TALE-0-controllo-v1" if controllo else ("TALE-0-selezione-v1" if selezione else ("TALE-0-variabili-v1" if variabili else "TALE-0-funzioni-v1"))))))))))
    doc = {"formato": formato, "procedure": []}
    for p in procedure:
        assert p.corpo is not None
        vettori_ir.clear()
        tipi_ir.clear()
        tipi_ir.update((x.nome, x.tipo) for x in p.parametri)
        tipi_ir.update((l.nome, l.tipo) for l in p.locali)
        vettori_ir.update(x.nome for x in p.parametri if x.tipo in ("Vettore", "PrestitoVettore"))
        vettori_ir.update(l.nome for l in p.locali if l.tipo == "Vettore")
        nomi_locali: set[str] = set()
        legami: list[dict] = []
        for locale in p.locali:
            legami.append({
                "forma": "legame_locale",
                "nome": locale.nome,
                "tipo": locale.tipo,
                "inizializzatore": expr(locale.inizializzatore, nomi_locali),
            })
            nomi_locali.add(locale.nome)
        if isinstance(p.corpo, Controllo):
            def blocco_ir(blocco: Blocco) -> dict:
                nomi = set(nomi_locali)
                dichiarazioni: list[dict] = []
                for locale in blocco.locali:
                    dichiarazioni.append({"forma": "legame_locale", "nome": locale.nome, "tipo": locale.tipo, "inizializzatore": expr(locale.inizializzatore, nomi)})
                    tipi_ir[locale.nome] = locale.tipo
                    nomi.add(locale.nome)
                return {"forma": "blocco", "legami": dichiarazioni, "restituzione": {"forma": "restituzione", "espressione": expr(blocco.risultato, nomi)}}
            risultato: dict = {
                "forma": "controllo",
                "condizione": {"forma": "uguaglianza", "operandi": [expr(p.corpo.confronto_sinistro, nomi_locali), expr(p.corpo.confronto_destro, nomi_locali)]},
                "allora": blocco_ir(p.corpo.ramo_vero),
                "altrimenti": blocco_ir(p.corpo.ramo_falso),
            }
            corpo = {"forma": "sequenza", "legami": legami, "controllo": risultato}
        elif isinstance(p.corpo, Iterazione):
            nomi_ciclo = set(nomi_locali) | {p.corpo.indice, p.corpo.accumulatore}
            tipi_ir[p.corpo.indice] = "Intero"
            tipi_ir[p.corpo.accumulatore] = p.corpo.tipo_accumulatore
            risultato = {
                "forma": "iterazione",
                "intervallo": {
                    "inizio": expr(p.corpo.inizio, nomi_locali),
                    "limite": expr(p.corpo.limite, nomi_locali),
                },
                "indice": {"nome": p.corpo.indice, "tipo": "Intero"},
                "accumulatore": {
                    "nome": p.corpo.accumulatore,
                    "tipo": p.corpo.tipo_accumulatore,
                    "iniziale": expr(p.corpo.iniziale, nomi_locali),
                },
                "prosegue": expr(p.corpo.passo, nomi_ciclo),
            }
            corpo = {"forma": "sequenza", "legami": legami, "iterazione": risultato}
        else:
            corpo = {"forma": "restituzione", "espressione": expr(p.corpo, nomi_locali)}
            if variabili or selezione or iterazione or dati:
                corpo = {"forma": "sequenza", "legami": legami, "restituzione": corpo}
        doc["procedure"].append({
            "nome": p.nome,
            "parametri": [{"nome": x.nome, "tipo": x.tipo} for x in p.parametri],
            "risultato": p.tipo_risultato,
            "corpo": corpo,
        })
    return (json.dumps(doc, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def valuta(tabella: dict[str, Procedura], nome: str, args: tuple[int | tuple[int, ...], ...]) -> int | tuple[int, ...]:
    proc = tabella[nome]
    ambiente = dict(zip((p.nome for p in proc.parametri), args, strict=True))

    def ev(e: Espressione) -> int | tuple[int, ...]:
        if isinstance(e, Letterale): return e.valore
        if isinstance(e, Nome): return ambiente[e.nome]
        if isinstance(e, Somma): return ev(e.sinistro) + ev(e.destro)
        if isinstance(e, Sottrazione):
            sinistro, destro = ev(e.sinistro), ev(e.destro)
            assert isinstance(sinistro, int) and isinstance(destro, int) and sinistro >= destro
            return sinistro - destro
        if isinstance(e, Prodotto):
            sinistro, destro = ev(e.sinistro), ev(e.destro)
            assert isinstance(sinistro, int) and isinstance(destro, int)
            return sinistro * destro
        if isinstance(e, Selezione):
            sinistro = ev(e.confronto_sinistro)
            destro = ev(e.confronto_destro)
            vero = ev(e.valore_vero)
            falso = ev(e.valore_falso)
            return vero if sinistro == destro else falso
        if isinstance(e, Coppia):
            raise AssertionError("coppia fuori da un'operazione T0D1")
        if isinstance(e, Vettore): return tuple(ev(x) for x in e.elementi)
        if isinstance(e, Presta): return ambiente[e.struttura.nome]
        if isinstance(e, Lunghezza):
            return 2 if isinstance(e.struttura, Coppia) else len(ambiente[e.struttura.nome])
        if isinstance(e, Elemento):
            indice = ev(e.indice)
            if isinstance(e.struttura, Coppia):
                elementi = (e.struttura.primo.valore, e.struttura.secondo.valore)
            elif isinstance(e.struttura, Vettore):
                elementi = tuple(ev(x) for x in e.struttura.elementi)
            else:
                elementi = ambiente[e.struttura.nome]
            assert isinstance(indice, int) and isinstance(elementi, tuple)
            return elementi[indice] if 0 <= indice < len(elementi) else ev(e.ripiego)
        if isinstance(e, Risultato):
            contenuto = ev(e.contenuto)
            assert isinstance(contenuto, int)
            return (0 if e.variante == "successo" else 1, contenuto)
        if isinstance(e, Recupero):
            risultato = ev(e.risultato)
            assert isinstance(risultato, tuple) and len(risultato) == 2
            if risultato[0] == 0:
                return risultato[1]
            ripiego = ev(e.ripiego)
            assert isinstance(ripiego, int)
            return ripiego
        assert isinstance(e, Chiamata)
        return valuta(tabella, e.nome, tuple(ev(a) for a in e.argomenti))

    for locale in proc.locali:
        ambiente[locale.nome] = ev(locale.inizializzatore)
    assert proc.corpo is not None
    if isinstance(proc.corpo, Controllo):
        scelto = proc.corpo.ramo_vero if ev(proc.corpo.confronto_sinistro) == ev(proc.corpo.confronto_destro) else proc.corpo.ramo_falso
        salvato = dict(ambiente)
        for locale in scelto.locali:
            ambiente[locale.nome] = ev(locale.inizializzatore)
        risultato = ev(scelto.risultato)
        ambiente.clear()
        ambiente.update(salvato)
        return risultato
    if isinstance(proc.corpo, Iterazione):
        ciclo = proc.corpo
        inizio = ev(ciclo.inizio)
        limite = ev(ciclo.limite)
        accumulatore = ev(ciclo.iniziale)
        salvato = dict(ambiente)
        for indice in range(inizio, limite):
            ambiente[ciclo.indice] = indice
            ambiente[ciclo.accumulatore] = accumulatore
            accumulatore = ev(ciclo.passo)
        ambiente.clear()
        ambiente.update(salvato)
        return accumulatore
    return ev(proc.corpo)


def _w(n: int) -> bytes:
    return struct.pack("<I", n)


class A64:
    def __init__(self, procedure: tuple[Procedura, ...]) -> None:
        self.procedure = procedure
        self.codice = bytearray()
        self.etichette: dict[str, int] = {}
        self.chiamate: list[tuple[int, str]] = []
        self.vettori_memoria: dict[str, tuple[int, int]] = {}

    def emetti(self, parola: int) -> None:
        self.codice += _w(parola)

    def bl(self, nome: str) -> None:
        self.chiamate.append((len(self.codice), nome))
        self.emetti(0x94000000)

    def patch_b(self, pos: int, destinazione: int) -> None:
        imm26 = ((destinazione - pos) // 4) & 0x03FFFFFF
        self.codice[pos:pos + 4] = _w(0x14000000 | imm26)

    def patch_b_ne(self, pos: int, destinazione: int) -> None:
        imm19 = ((destinazione - pos) // 4) & 0x7FFFF
        self.codice[pos:pos + 4] = _w(0x54000001 | (imm19 << 5))

    def patch_b_hs(self, pos: int, destinazione: int) -> None:
        imm19 = ((destinazione - pos) // 4) & 0x7FFFF
        self.codice[pos:pos + 4] = _w(0x54000002 | (imm19 << 5))

    def espressione(self, e: Espressione, parametri: tuple[Parametro, ...], locali: dict[str, int]) -> None:
        if isinstance(e, Letterale):
            self.emetti(0xD2800000 | (e.valore << 5))
        elif isinstance(e, Nome):
            if e.nome in locali:
                indice = locali[e.nome]
                imm9 = (-16 * (indice + 1)) & 0x1FF
                self.emetti(0xF8400000 | (imm9 << 12) | (29 << 5))
            else:
                indice = [p.nome for p in parametri].index(e.nome)
                self.emetti(0xAA1303E0 if indice == 0 else 0xAA1403E0)
        elif isinstance(e, Somma):
            self.espressione(e.sinistro, parametri, locali)
            self.emetti(0xF81F0FE0)  # str x0,[sp,#-16]!
            self.espressione(e.destro, parametri, locali)
            self.emetti(0xF84107E1)  # ldr x1,[sp],#16
            self.emetti(0x8B000020)  # add x0,x1,x0
        elif isinstance(e, Sottrazione):
            self.espressione(e.sinistro, parametri, locali)
            self.emetti(0xF81F0FE0)
            self.espressione(e.destro, parametri, locali)
            self.emetti(0xF84107E1)
            self.emetti(0xCB000020)  # sub x0,x1,x0
        elif isinstance(e, Prodotto):
            self.espressione(e.sinistro, parametri, locali)
            self.emetti(0xF81F0FE0)
            self.espressione(e.destro, parametri, locali)
            self.emetti(0xF84107E1)
            self.emetti(0x9B007C20)  # mul x0,x1,x0
        elif isinstance(e, Selezione):
            self.espressione(e.confronto_sinistro, parametri, locali)
            self.emetti(0xF81F0FE0)
            self.espressione(e.confronto_destro, parametri, locali)
            self.emetti(0xF84107E1)
            self.emetti(0xEB00003F)  # cmp x1,x0
            self.emetti(0x9A9F17E0)  # cset x0,eq
            self.emetti(0xF81F0FE0)
            self.espressione(e.valore_vero, parametri, locali)
            self.emetti(0xF81F0FE0)
            self.espressione(e.valore_falso, parametri, locali)
            self.emetti(0xF84107E2)  # ldr x2,[sp],#16
            self.emetti(0xF84107E1)  # ldr x1,[sp],#16
            self.emetti(0xF100003F)  # cmp x1,#0
            self.emetti(0x9A801040)  # csel x0,x2,x0,ne
        elif isinstance(e, Lunghezza):
            if isinstance(e.struttura, Coppia):
                self.emetti(0xD2800040)  # movz x0,#2
            elif isinstance(e.struttura, Nome) and e.struttura.nome in self.vettori_memoria:
                self.emetti(0xD2800000 | (self.vettori_memoria[e.struttura.nome][1] << 5))
            elif isinstance(e.struttura, Nome) and any(p.nome == e.struttura.nome and p.tipo == "PrestitoVettore" for p in parametri):
                self.emetti(0xD2800080)  # movz x0,#4
            else:
                self.espressione(e.struttura, parametri, locali)
                self.emetti(0xD370FC00)  # lsr x0,x0,#48
        elif isinstance(e, Vettore):
            if len(e.elementi) > 3:
                raise Diagnosi("TALE-E-TALEC-PROPRIETA-001", e.token, "vettore posseduto ammesso soltanto come legame locale")
            if all(componente_vettore_costante(x) for x in e.elementi):
                valori = [valore_componente_costante(x) for x in e.elementi] + [0] * (3 - len(e.elementi))
                if any(not 0 <= valore <= 65535 for valore in valori):
                    raise Diagnosi("TALE-E-TALEC-RISORSE-001", e.token, "componente del descrittore fuori intervallo")
                descrittore = valori[0] | (valori[1] << 16) | (valori[2] << 32) | (len(e.elementi) << 48)
                self.emetti(0xD2800000 | ((descrittore & 0xFFFF) << 5))
                for hw in range(1, 4):
                    self.emetti(0xF2800000 | (hw << 21) | (((descrittore >> (16 * hw)) & 0xFFFF) << 5))
            elif len(e.elementi) == 2:
                self.espressione(e.elementi[0], parametri, locali)
                self.emetti(0xF81F0FE0)
                self.espressione(e.elementi[1], parametri, locali)
                self.emetti(0x92403C00)  # and x0,x0,#0xffff
                self.emetti(0xD370BC00)  # lsl x0,x0,#16
                self.emetti(0xAA0003E1)  # mov x1,x0
                self.emetti(0xF84107E0)
                self.emetti(0x92403C00)
                self.emetti(0xAA010000)  # orr x0,x0,x1
                self.emetti(0xD2E00041)  # movz x1,#2,lsl #48
                self.emetti(0xAA010000)
            else:
                raise Diagnosi("TALE-E-TALEC-RISORSE-001", e.token, "descrittore dinamico fuori dal profilo binario")
        elif isinstance(e, Presta):
            base, _ = self.vettori_memoria[e.struttura.nome]
            self.emetti(0xD1000000 | ((16 * (base + 1)) << 10) | (29 << 5))  # sub x0,x29,#offset
        elif isinstance(e, Elemento):
            if isinstance(e.struttura, Coppia):
                self.espressione(e.ripiego, parametri, locali)
                self.emetti(0xAA0003E3)
                self.espressione(e.indice, parametri, locali)
                self.emetti(0xAA0003E2)
                self.emetti(0xD2800001 | (e.struttura.secondo.valore << 5))
                self.emetti(0xD2800000 | (e.struttura.primo.valore << 5))
                self.emetti(0xF100045F)
                self.emetti(0x9A830023)
                self.emetti(0xF100005F)
                self.emetti(0x9A830000)
            elif isinstance(e.struttura, Nome) and e.struttura.nome in self.vettori_memoria:
                base, lunghezza = self.vettori_memoria[e.struttura.nome]
                imm9 = (-16 * (base + 1)) & 0x1FF
                self.emetti(0xF8400000 | (imm9 << 12) | (29 << 5))
                self.emetti(0xF81F0FE0)  # parola posseduta
                self.espressione(e.indice, parametri, locali)
                self.emetti(0xF81F0FE0)  # indice
                self.espressione(e.ripiego, parametri, locali)
                self.emetti(0xAA0003E2)  # ripiego
                self.emetti(0xF84107E1)  # indice
                self.emetti(0xF84107E0)  # parola posseduta
                self.emetti(0xD2800003 | (lunghezza << 5))
                self.emetti(0xEB03003F)
                self.emetti(0xD37CEC24)
                self.emetti(0x9AC42400)
                self.emetti(0x92403C00)
                self.emetti(0x9A802040)
            elif isinstance(e.struttura, Nome) and any(p.nome == e.struttura.nome and p.tipo == "PrestitoVettore" for p in parametri):
                indice_parametro = [p.nome for p in parametri].index(e.struttura.nome)
                self.emetti(0xF9400260 if indice_parametro == 0 else 0xF9400280)  # ldr x0,[x19/x20]
                self.emetti(0xF81F0FE0)
                self.espressione(e.indice, parametri, locali)
                self.emetti(0xF81F0FE0)
                self.espressione(e.ripiego, parametri, locali)
                self.emetti(0xAA0003E2)
                self.emetti(0xF84107E1)
                self.emetti(0xF84107E0)
                self.emetti(0xD2800083)  # movz x3,#4
                self.emetti(0xEB03003F)
                self.emetti(0xD37CEC24)
                self.emetti(0x9AC42400)
                self.emetti(0x92403C00)
                self.emetti(0x9A802040)
            else:
                self.espressione(e.struttura, parametri, locali)
                self.emetti(0xF81F0FE0)
                self.espressione(e.indice, parametri, locali)
                self.emetti(0xF81F0FE0)
                self.espressione(e.ripiego, parametri, locali)
                self.emetti(0xAA0003E2)  # ripiego
                self.emetti(0xF84107E1)  # indice
                self.emetti(0xF84107E0)  # descrittore
                self.emetti(0xD370FC03)
                self.emetti(0xEB03003F)
                self.emetti(0xD37CEC24)
                self.emetti(0x9AC42400)
                self.emetti(0x92403C00)
                self.emetti(0x9A802040)
        elif isinstance(e, Coppia):
            raise Diagnosi("TALE-E-TALEC-TIPO-ARGOMENTI-002", e.token, "coppia fuori da un'operazione T0D1")
        else:
            if len(e.argomenti) > 2:
                raise Diagnosi("TALE-E-TALEC-ABI-001", e.token, "il profilo AArch64 iniziale ammette al massimo due argomenti")
            if e.argomenti:
                self.espressione(e.argomenti[0], parametri, locali)
                self.emetti(0xF81F0FE0)
            if len(e.argomenti) == 2:
                self.espressione(e.argomenti[1], parametri, locali)
                self.emetti(0xAA0003E1)
            if e.argomenti:
                self.emetti(0xF84107E0)
            self.bl(e.nome)

    def blocco(self, blocco: Blocco, parametri: tuple[Parametro, ...], esterni: dict[str, int]) -> None:
        locali = dict(esterni)
        base = len(esterni)
        for indice, locale in enumerate(blocco.locali):
            self.espressione(locale.inizializzatore, parametri, locali)
            self.emetti(0xF81F0FE0)
            locali[locale.nome] = base + indice
        self.espressione(blocco.risultato, parametri, locali)
        if blocco.locali:
            self.emetti(0x910003FF | ((16 * len(blocco.locali)) << 10))

    def controllo(self, controllo: Controllo, parametri: tuple[Parametro, ...], locali: dict[str, int]) -> None:
        self.espressione(controllo.confronto_sinistro, parametri, locali)
        self.emetti(0xF81F0FE0)
        self.espressione(controllo.confronto_destro, parametri, locali)
        self.emetti(0xF84107E1)
        self.emetti(0xEB00003F)
        salto_falso = len(self.codice)
        self.emetti(0x54000001)
        self.blocco(controllo.ramo_vero, parametri, locali)
        salto_fine = len(self.codice)
        self.emetti(0x14000000)
        inizio_falso = len(self.codice)
        self.blocco(controllo.ramo_falso, parametri, locali)
        fine = len(self.codice)
        self.patch_b_ne(salto_falso, inizio_falso)
        self.patch_b(salto_fine, fine)

    def iterazione(self, ciclo: Iterazione, parametri: tuple[Parametro, ...], esterni: dict[str, int]) -> None:
        self.espressione(ciclo.inizio, parametri, esterni)
        self.emetti(0xF81F0FE0)
        self.espressione(ciclo.limite, parametri, esterni)
        self.emetti(0xF81F0FE0)
        self.espressione(ciclo.iniziale, parametri, esterni)
        self.emetti(0xF84107E1)  # limite
        self.emetti(0xF84107E2)  # inizio
        self.emetti(0xF81F0FE2)  # indice
        self.emetti(0xF81F0FE0)  # accumulatore
        self.emetti(0xF81F0FE1)  # limite nascosto
        base = len(esterni)
        locali = dict(esterni)
        locali[ciclo.indice] = base
        locali[ciclo.accumulatore] = base + 1
        imm_indice = (-16 * (base + 1)) & 0x1FF
        imm_acc = (-16 * (base + 2)) & 0x1FF
        imm_limite = (-16 * (base + 3)) & 0x1FF
        intestazione = len(self.codice)
        self.emetti(0xF8400001 | (imm_indice << 12) | (29 << 5))
        self.emetti(0xF8400002 | (imm_limite << 12) | (29 << 5))
        self.emetti(0xEB02003F)  # cmp x1,x2
        salto_fine = len(self.codice)
        self.emetti(0x54000002)  # b.hs fine
        self.espressione(ciclo.passo, parametri, locali)
        self.emetti(0xF8000000 | (imm_acc << 12) | (29 << 5))
        self.emetti(0xF8400000 | (imm_indice << 12) | (29 << 5))
        self.emetti(0x91000400)  # add x0,x0,#1
        self.emetti(0xF8000000 | (imm_indice << 12) | (29 << 5))
        salto_indietro = len(self.codice)
        self.emetti(0x14000000)
        fine = len(self.codice)
        self.emetti(0xF8400000 | (imm_acc << 12) | (29 << 5))
        self.emetti(0x9100C3FF)  # add sp,sp,#48
        self.patch_b_hs(salto_fine, fine)
        self.patch_b(salto_indietro, intestazione)

    def costruisci(self) -> tuple[bytes, dict[str, int]]:
        self.etichette["_inizio"] = 0
        self.bl("principale")
        self.emetti(0xD2800030)  # movz x16,#1
        self.emetti(0xD4001001)  # svc #0x80
        for proc in self.procedure:
            self.etichette[proc.nome] = len(self.codice)
            self.emetti(0xA9BE7BFD)  # stp x29,x30,[sp,#-32]!
            self.emetti(0xA90153F3)  # stp x19,x20,[sp,#16]
            self.emetti(0x910003FD)  # mov x29,sp
            self.emetti(0xAA0003F3)  # mov x19,x0
            self.emetti(0xAA0103F4)  # mov x20,x1
            locali: dict[str, int] = {}
            self.vettori_memoria = {}
            slot = 0
            for locale in proc.locali:
                if isinstance(locale.inizializzatore, Vettore) and len(locale.inizializzatore.elementi) == 4:
                    base = slot
                    descrittore = sum(elemento.valore << (16 * i) for i, elemento in enumerate(locale.inizializzatore.elementi))
                    self.emetti(0xD2800000 | ((descrittore & 0xFFFF) << 5))
                    for hw in range(1, 4):
                        self.emetti(0xF2800000 | (hw << 21) | (((descrittore >> (16 * hw)) & 0xFFFF) << 5))
                    self.emetti(0xF81F0FE0)
                    slot += 1
                    self.vettori_memoria[locale.nome] = (base, 4)
                else:
                    self.espressione(locale.inizializzatore, proc.parametri, locali)
                    self.emetti(0xF81F0FE0)  # str x0,[sp,#-16]!
                    locali[locale.nome] = slot
                    slot += 1
            assert proc.corpo is not None
            if isinstance(proc.corpo, Controllo):
                self.controllo(proc.corpo, proc.parametri, locali)
            elif isinstance(proc.corpo, Iterazione):
                self.iterazione(proc.corpo, proc.parametri, locali)
            else:
                self.espressione(proc.corpo, proc.parametri, locali)
            if slot:
                self.emetti(0x910003BF)  # mov sp,x29
            self.emetti(0xA94153F3)  # ldp x19,x20,[sp,#16]
            self.emetti(0xA8C27BFD)  # ldp x29,x30,[sp],#32
            self.emetti(0xD65F03C0)  # ret
        for pos, nome in self.chiamate:
            delta = self.etichette[nome] - pos
            if delta % 4 or not -(1 << 27) <= delta < (1 << 27):
                raise RuntimeError("BL fuori intervallo")
            imm26 = (delta // 4) & 0x03FFFFFF
            self.codice[pos:pos + 4] = _w(0x94000000 | imm26)
        return bytes(self.codice), dict(self.etichette)


def crea_talo(codice: bytes, simboli: dict[str, int]) -> bytes:
    nomi = ["_inizio"] + sorted(n for n in simboli if n != "_inizio")
    stringhe = bytearray(b"\0")
    indici: dict[str, int] = {}
    for nome in nomi:
        indici[nome] = len(stringhe)
        stringhe += nome.encode() + b"\0"
    records = bytearray()
    for nome in nomi:
        records += struct.pack("<IIQII", indici[nome], 0, simboli[nome], 2, 1)
    off_codice = 128
    off_simboli = (off_codice + len(codice) + 7) & ~7
    off_stringhe = (off_simboli + len(records) + 7) & ~7
    dimensione = off_stringhe + len(stringhe)
    header = struct.pack("<4sHHHHIQ", b"TALO", 1, 1, 1, 3, 0, dimensione) + b"\0" * 8
    descrittori = b"".join((
        struct.pack("<IIQQII", 1, 3, off_codice, len(codice), 4, 0),
        struct.pack("<IIQQII", 2, 2, off_simboli, len(records), 8, 0),
        struct.pack("<IIQQII", 4, 2, off_stringhe, len(stringhe), 1, 0),
    ))
    blob = bytearray(header + descrittori)
    blob += b"\0" * (off_codice - len(blob)) + codice
    blob += b"\0" * (off_simboli - len(blob)) + records
    blob += b"\0" * (off_stringhe - len(blob)) + stringhe
    azzerato = bytearray(blob)
    azzerato[24:32] = b"\0" * 8
    blob[24:32] = struct.pack("<Q", binascii.crc32(azzerato) & 0xFFFFFFFF)
    return bytes(blob)


def carica_modulo(nome: str, path: Path):
    spec = importlib.util.spec_from_file_location(nome, path)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def crea_macho(codice: bytes) -> bytes:
    ref = carica_modulo("macho_funzioni_ref", MACHO_REF)
    ref.PAYLOAD = codice
    return ref.build_macho()[0]


def leggi_manifesto(radice: Path = NEGATIVI) -> list[tuple[Path, str]]:
    casi: list[tuple[Path, str]] = []
    file_corrente: str | None = None
    for raw in (radice / "manifesto.yml").read_text().splitlines():
        line = raw.strip()
        if line.startswith("- file:"):
            file_corrente = line.split(":", 1)[1].strip()
        elif line.startswith("errore:") and file_corrente:
            casi.append((radice / file_corrente, line.split(":", 1)[1].strip()))
            file_corrente = None
    return casi


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="store_true", help="firma ed esegue il Mach-O su Apple Silicon")
    args = ap.parse_args()
    positivi = sorted(p for p in VETTORI.glob("*.tale")) + sorted(
        p for p in VETTORI_VARIABILI.glob("*.tale")
    ) + sorted(p for p in VETTORI_SELEZIONE.glob("*.tale")) + sorted(p for p in VETTORI_CONTROLLO.glob("*.tale")) + sorted(p for p in VETTORI_ITERAZIONE.glob("*.tale")) + sorted(p for p in VETTORI_DATI.glob("*.tale")) + sorted(p for p in VETTORI_AGGREGATI.glob("*.tale")) + sorted(p for p in VETTORI_PASSAGGIO.glob("*.tale")) + sorted(p for p in VETTORI_MEMORIA.glob("*.tale")) + sorted(p for p in VETTORI_PRESTITI.glob("*.tale")) + sorted(p for p in VETTORI_DOPPIO_PRESTITO.glob("*.tale")) + sorted(p for p in VETTORI_FUNZIONALE.glob("*.tale"))
    negativi = leggi_manifesto() + leggi_manifesto(NEGATIVI_VARIABILI) + leggi_manifesto(NEGATIVI_SELEZIONE) + leggi_manifesto(NEGATIVI_CONTROLLO) + leggi_manifesto(NEGATIVI_ITERAZIONE) + leggi_manifesto(NEGATIVI_DATI) + leggi_manifesto(NEGATIVI_AGGREGATI) + leggi_manifesto(NEGATIVI_PASSAGGIO) + leggi_manifesto(NEGATIVI_MEMORIA) + leggi_manifesto(NEGATIVI_PRESTITI) + leggi_manifesto(NEGATIVI_DOPPIO_PRESTITO) + leggi_manifesto(NEGATIVI_FUNZIONALE)
    # Il caso resta negativo per il frontend storico T0A1, ma PNT-0379…0389 lo
    # rende positivo nell'oracolo semantico cumulativo.
    negativi = [caso for caso in negativi if caso[0] != NEGATIVI_AGGREGATI / "membro-non-letterale.tale"]
    errori: list[str] = []
    for path in positivi:
        try:
            procedure = analizza(path.read_text())
            tabella = verifica_tipi(procedure)
            valore = valuta(tabella, "principale", ())
            ir1 = forma_ir(procedure)
            ir2 = forma_ir(procedure)
            atteso = 55 if path.parent == VETTORI_FUNZIONALE else 42
            if valore != atteso or ir1 != ir2:
                errori.append(f"{path.name}: valore/RI inattesi")
            codice, simboli = A64(procedure).costruisci()
            talo = crea_talo(codice, simboli)
            if talo[:4] != b"TALO" or len(codice) % 4:
                errori.append(f"{path.name}: AArch64/TALO non validi")
        except Exception as exc:  # resoconto compatto dell'intero corpus
            errori.append(f"{path.name}: {exc}")
    for path, atteso in negativi:
        try:
            procedure = analizza(path.read_text())
            tabella = verifica_tipi(procedure)
            valore = valuta(tabella, "principale", ())
            if not 0 <= valore <= 255:
                principale = tabella["principale"]
                raise Diagnosi("TALE-E-TALEC-SEMANTICA-FUNZIONE-001", principale.token, "risultato di principale fuori 0…255")
            errori.append(f"{path.name}: accettato, atteso {atteso}")
        except Diagnosi as exc:
            if exc.codice != atteso:
                errori.append(f"{path.name}: {exc.codice}, atteso {atteso}")
    canonico = analizza((VETTORI / "somma-42.tale").read_text())
    verifica_tipi(canonico)
    codice, simboli = A64(canonico).costruisci()
    talo = crea_talo(codice, simboli)
    validatore_talo = carica_modulo("talo_funzioni_ref", TALO_REF)
    esito_talo = validatore_talo.valida_talo(talo)
    if not esito_talo.ok:
        errori.append(f"TALO: {esito_talo.codice} {esito_talo.dettaglio}")
    parole = [int.from_bytes(codice[i:i + 4], "little") for i in range(0, len(codice), 4)]
    if not any((p & 0xFC000000) == 0x94000000 for p in parole) or 0xD65F03C0 not in parole:
        errori.append("AArch64: BL/RET non osservabili")
    macho = crea_macho(codice)
    canonico_variabili = analizza((VETTORI_VARIABILI / "catena-ordinata.tale").read_text())
    verifica_tipi(canonico_variabili)
    codice_variabili, simboli_variabili = A64(canonico_variabili).costruisci()
    talo_variabili = crea_talo(codice_variabili, simboli_variabili)
    if not validatore_talo.valida_talo(talo_variabili).ok:
        errori.append("TALO variabili non valido")
    macho_variabili = crea_macho(codice_variabili)
    canonico_selezione = analizza((VETTORI_SELEZIONE / "da-locale.tale").read_text())
    verifica_tipi(canonico_selezione)
    codice_selezione, simboli_selezione = A64(canonico_selezione).costruisci()
    talo_selezione = crea_talo(codice_selezione, simboli_selezione)
    if not validatore_talo.valida_talo(talo_selezione).ok:
        errori.append("TALO selezione non valido")
    parole_selezione = [int.from_bytes(codice_selezione[i:i + 4], "little") for i in range(0, len(codice_selezione), 4)]
    if 0x9A9F17E0 not in parole_selezione or 0x9A801040 not in parole_selezione:
        errori.append("AArch64 selezione: CSET/CSEL non osservabili")
    macho_selezione = crea_macho(codice_selezione)
    canonico_controllo = analizza((VETTORI_CONTROLLO / "ambiti-fratelli.tale").read_text())
    verifica_tipi(canonico_controllo)
    codice_controllo, simboli_controllo = A64(canonico_controllo).costruisci()
    talo_controllo = crea_talo(codice_controllo, simboli_controllo)
    if not validatore_talo.valida_talo(talo_controllo).ok:
        errori.append("TALO controllo non valido")
    parole_controllo = [int.from_bytes(codice_controllo[i:i + 4], "little") for i in range(0, len(codice_controllo), 4)]
    if not any((p & 0xFF00001F) == 0x54000001 for p in parole_controllo) or not any((p & 0xFC000000) == 0x14000000 for p in parole_controllo):
        errori.append("AArch64 controllo: B.NE/B non osservabili")
    macho_controllo = crea_macho(codice_controllo)
    canonico_iterazione = analizza((VETTORI_ITERAZIONE / "somma-intervallo.tale").read_text())
    verifica_tipi(canonico_iterazione)
    codice_iterazione, simboli_iterazione = A64(canonico_iterazione).costruisci()
    talo_iterazione = crea_talo(codice_iterazione, simboli_iterazione)
    if not validatore_talo.valida_talo(talo_iterazione).ok:
        errori.append("TALO iterazione non valido")
    parole_iterazione = [int.from_bytes(codice_iterazione[i:i + 4], "little") for i in range(0, len(codice_iterazione), 4)]
    if not any((p & 0xFF00001F) == 0x54000002 for p in parole_iterazione):
        errori.append("AArch64 iterazione: B.HS non osservabile")
    if not any((p & 0xFC000000) == 0x14000000 and (p & 0x02000000) for p in parole_iterazione):
        errori.append("AArch64 iterazione: arco all'indietro non osservabile")
    macho_iterazione = crea_macho(codice_iterazione)
    canonico_dati = analizza((VETTORI_DATI / "visita-coppia.tale").read_text())
    verifica_tipi(canonico_dati)
    codice_dati, simboli_dati = A64(canonico_dati).costruisci()
    talo_dati = crea_talo(codice_dati, simboli_dati)
    if not validatore_talo.valida_talo(talo_dati).ok:
        errori.append("TALO dati non valido")
    parole_dati = [int.from_bytes(codice_dati[i:i + 4], "little") for i in range(0, len(codice_dati), 4)]
    if 0x9A830023 not in parole_dati or 0x9A830000 not in parole_dati:
        errori.append("AArch64 dati: selezione totalizzata CSEL non osservabile")
    macho_dati = crea_macho(codice_dati)
    canonico_aggregati = analizza((VETTORI_AGGREGATI / "visita-vettore.tale").read_text())
    verifica_tipi(canonico_aggregati)
    codice_aggregati, simboli_aggregati = A64(canonico_aggregati).costruisci()
    talo_aggregati = crea_talo(codice_aggregati, simboli_aggregati)
    if not validatore_talo.valida_talo(talo_aggregati).ok:
        errori.append("TALO aggregati non valido")
    parole_aggregati = [int.from_bytes(codice_aggregati[i:i + 4], "little") for i in range(0, len(codice_aggregati), 4)]
    if 0xD370FC03 not in parole_aggregati or 0x9A802040 not in parole_aggregati:
        errori.append("AArch64 aggregati: estrazione/CSEL non osservabili")
    macho_aggregati = crea_macho(codice_aggregati)
    canonico_memoria = analizza((VETTORI_MEMORIA / "accesso-quarto.tale").read_text())
    verifica_tipi(canonico_memoria)
    codice_memoria, simboli_memoria = A64(canonico_memoria).costruisci()
    talo_memoria = crea_talo(codice_memoria, simboli_memoria)
    if not validatore_talo.valida_talo(talo_memoria).ok:
        errori.append("TALO memoria posseduta non valido")
    parole_memoria = [int.from_bytes(codice_memoria[i:i + 4], "little") for i in range(0, len(codice_memoria), 4)]
    if not any((p & 0xFFC00000) == 0xF8400000 for p in parole_memoria) or 0x9A802040 not in parole_memoria:
        errori.append("AArch64 memoria: LDR/CSEL dal frame non osservabili")
    macho_memoria = crea_macho(codice_memoria)
    canonico_prestito = analizza((VETTORI_PRESTITI / "accesso-prestato.tale").read_text())
    verifica_tipi(canonico_prestito)
    codice_prestito, simboli_prestito = A64(canonico_prestito).costruisci()
    talo_prestito = crea_talo(codice_prestito, simboli_prestito)
    if not validatore_talo.valida_talo(talo_prestito).ok:
        errori.append("TALO prestito immutabile non valido")
    parole_prestito = [int.from_bytes(codice_prestito[i:i + 4], "little") for i in range(0, len(codice_prestito), 4)]
    if 0xF9400260 not in parole_prestito or not any((p & 0xFFC003FF) == 0xD10003A0 for p in parole_prestito):
        errori.append("AArch64 prestito: indirizzo/LDR indiretto non osservabili")
    macho_prestito = crea_macho(codice_prestito)
    canonico_doppio_prestito = analizza((VETTORI_DOPPIO_PRESTITO / "somma-estremi.tale").read_text())
    verifica_tipi(canonico_doppio_prestito)
    codice_doppio_prestito, simboli_doppio_prestito = A64(canonico_doppio_prestito).costruisci()
    talo_doppio_prestito = crea_talo(codice_doppio_prestito, simboli_doppio_prestito)
    if not validatore_talo.valida_talo(talo_doppio_prestito).ok:
        errori.append("TALO doppio prestito immutabile non valido")
    parole_doppio_prestito = [int.from_bytes(codice_doppio_prestito[i:i + 4], "little") for i in range(0, len(codice_doppio_prestito), 4)]
    if 0xF9400260 not in parole_doppio_prestito or 0xF9400280 not in parole_doppio_prestito:
        errori.append("AArch64 doppio prestito: letture X19/X20 non osservabili")
    macho_doppio_prestito = crea_macho(codice_doppio_prestito)
    canonico_fibonacci = analizza((VETTORI_FUNZIONALE / "fibonacci-10.tale").read_text())
    tabella_fibonacci = verifica_tipi(canonico_fibonacci)
    if valuta(tabella_fibonacci, "principale", ()) != 55:
        errori.append("Fibonacci: valore diverso da 55")
    codice_fibonacci, simboli_fibonacci = A64(canonico_fibonacci).costruisci()
    talo_fibonacci = crea_talo(codice_fibonacci, simboli_fibonacci)
    if not validatore_talo.valida_talo(talo_fibonacci).ok:
        errori.append("TALO Fibonacci non valido")
    parole_fibonacci = [int.from_bytes(codice_fibonacci[i:i + 4], "little") for i in range(0, len(codice_fibonacci), 4)]
    if 0xCB000020 not in parole_fibonacci or not any((p & 0xFC000000) == 0x94000000 and (p & 0x02000000) for p in parole_fibonacci):
        errori.append("AArch64 Fibonacci: SUB/chiamata all'indietro non osservabili")
    macho_fibonacci = crea_macho(codice_fibonacci)
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    (build / "funzioni-42.tale0.json").write_bytes(forma_ir(canonico))
    (build / "funzioni-42.codice.bin").write_bytes(codice)
    (build / "funzioni-42.talo").write_bytes(talo)
    exe = build / "funzioni-42.macho.pre"
    exe.write_bytes(macho)
    exe.chmod(0o755)
    (build / "fibonacci-55.tale0.json").write_bytes(forma_ir(canonico_fibonacci))
    (build / "fibonacci-55.codice.bin").write_bytes(codice_fibonacci)
    (build / "fibonacci-55.talo").write_bytes(talo_fibonacci)
    exe_fibonacci = build / "fibonacci-55.macho.pre"
    exe_fibonacci.write_bytes(macho_fibonacci)
    exe_fibonacci.chmod(0o755)
    (build / "variabili-42.tale0.json").write_bytes(forma_ir(canonico_variabili))
    (build / "variabili-42.codice.bin").write_bytes(codice_variabili)
    (build / "variabili-42.talo").write_bytes(talo_variabili)
    exe_variabili = build / "variabili-42.macho.pre"
    exe_variabili.write_bytes(macho_variabili)
    exe_variabili.chmod(0o755)
    (build / "selezione-42.tale0.json").write_bytes(forma_ir(canonico_selezione))
    (build / "selezione-42.codice.bin").write_bytes(codice_selezione)
    (build / "selezione-42.talo").write_bytes(talo_selezione)
    exe_selezione = build / "selezione-42.macho.pre"
    exe_selezione.write_bytes(macho_selezione)
    exe_selezione.chmod(0o755)
    (build / "controllo-42.tale0.json").write_bytes(forma_ir(canonico_controllo))
    (build / "controllo-42.codice.bin").write_bytes(codice_controllo)
    (build / "controllo-42.talo").write_bytes(talo_controllo)
    exe_controllo = build / "controllo-42.macho.pre"
    exe_controllo.write_bytes(macho_controllo)
    exe_controllo.chmod(0o755)
    (build / "iterazione-42.tale0.json").write_bytes(forma_ir(canonico_iterazione))
    (build / "iterazione-42.codice.bin").write_bytes(codice_iterazione)
    (build / "iterazione-42.talo").write_bytes(talo_iterazione)
    exe_iterazione = build / "iterazione-42.macho.pre"
    exe_iterazione.write_bytes(macho_iterazione)
    exe_iterazione.chmod(0o755)
    (build / "dati-42.tale0.json").write_bytes(forma_ir(canonico_dati))
    (build / "dati-42.codice.bin").write_bytes(codice_dati)
    (build / "dati-42.talo").write_bytes(talo_dati)
    exe_dati = build / "dati-42.macho.pre"
    exe_dati.write_bytes(macho_dati)
    exe_dati.chmod(0o755)
    (build / "aggregati-42.tale0.json").write_bytes(forma_ir(canonico_aggregati))
    (build / "aggregati-42.codice.bin").write_bytes(codice_aggregati)
    (build / "aggregati-42.talo").write_bytes(talo_aggregati)
    exe_aggregati = build / "aggregati-42.macho.pre"
    exe_aggregati.write_bytes(macho_aggregati)
    exe_aggregati.chmod(0o755)
    (build / "memoria-42.tale0.json").write_bytes(forma_ir(canonico_memoria))
    (build / "memoria-42.codice.bin").write_bytes(codice_memoria)
    (build / "memoria-42.talo").write_bytes(talo_memoria)
    exe_memoria = build / "memoria-42.macho.pre"
    exe_memoria.write_bytes(macho_memoria)
    exe_memoria.chmod(0o755)
    (build / "prestito-42.tale0.json").write_bytes(forma_ir(canonico_prestito))
    (build / "prestito-42.codice.bin").write_bytes(codice_prestito)
    (build / "prestito-42.talo").write_bytes(talo_prestito)
    exe_prestito = build / "prestito-42.macho.pre"
    exe_prestito.write_bytes(macho_prestito)
    exe_prestito.chmod(0o755)
    (build / "doppio-prestito-42.tale0.json").write_bytes(forma_ir(canonico_doppio_prestito))
    (build / "doppio-prestito-42.codice.bin").write_bytes(codice_doppio_prestito)
    (build / "doppio-prestito-42.talo").write_bytes(talo_doppio_prestito)
    exe_doppio_prestito = build / "doppio-prestito-42.macho.pre"
    exe_doppio_prestito.write_bytes(macho_doppio_prestito)
    exe_doppio_prestito.chmod(0o755)
    if args.run:
        subprocess.run(["codesign", "-s", "-", "--force", str(exe_fibonacci)], check=True)
        rc_fibonacci = subprocess.run([str(exe_fibonacci)], check=False).returncode
        if rc_fibonacci != 55:
            errori.append(f"Mach-O Fibonacci: uscita {rc_fibonacci}, attesa 55")
        else:
            print("OK  Mach-O AArch64 Fibonacci ricorsivo: uscita 55")
        subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True)
        rc = subprocess.run([str(exe)], check=False).returncode
        if rc != 42:
            errori.append(f"Mach-O: uscita {rc}, attesa 42")
        else:
            print("OK  Mach-O AArch64 firmato: uscita 42")
        subprocess.run(["codesign", "-s", "-", "--force", str(exe_variabili)], check=True)
        rc_variabili = subprocess.run([str(exe_variabili)], check=False).returncode
        if rc_variabili != 42:
            errori.append(f"Mach-O variabili: uscita {rc_variabili}, attesa 42")
        else:
            print("OK  Mach-O AArch64 con locali firmato: uscita 42")
        subprocess.run(["codesign", "-s", "-", "--force", str(exe_selezione)], check=True)
        rc_selezione = subprocess.run([str(exe_selezione)], check=False).returncode
        if rc_selezione != 42:
            errori.append(f"Mach-O selezione: uscita {rc_selezione}, attesa 42")
        else:
            print("OK  Mach-O AArch64 con selezione firmato: uscita 42")
        subprocess.run(["codesign", "-s", "-", "--force", str(exe_controllo)], check=True)
        rc_controllo = subprocess.run([str(exe_controllo)], check=False).returncode
        if rc_controllo != 42:
            errori.append(f"Mach-O controllo: uscita {rc_controllo}, attesa 42")
        else:
            print("OK  Mach-O AArch64 con controllo e ambiti firmato: uscita 42")
        subprocess.run(["codesign", "-s", "-", "--force", str(exe_iterazione)], check=True)
        rc_iterazione = subprocess.run([str(exe_iterazione)], check=False).returncode
        if rc_iterazione != 42:
            errori.append(f"Mach-O iterazione: uscita {rc_iterazione}, attesa 42")
        else:
            print("OK  Mach-O AArch64 con iterazione limitata firmato: uscita 42")
        subprocess.run(["codesign", "-s", "-", "--force", str(exe_dati)], check=True)
        rc_dati = subprocess.run([str(exe_dati)], check=False).returncode
        if rc_dati != 42:
            errori.append(f"Mach-O dati: uscita {rc_dati}, attesa 42")
        else:
            print("OK  Mach-O AArch64 con coppia indicizzabile firmato: uscita 42")
        subprocess.run(["codesign", "-s", "-", "--force", str(exe_aggregati)], check=True)
        rc_aggregati = subprocess.run([str(exe_aggregati)], check=False).returncode
        if rc_aggregati != 42:
            errori.append(f"Mach-O aggregati: uscita {rc_aggregati}, attesa 42")
        else:
            print("OK  Mach-O AArch64 con vettore nominabile firmato: uscita 42")
        subprocess.run(["codesign", "-s", "-", "--force", str(exe_memoria)], check=True)
        rc_memoria = subprocess.run([str(exe_memoria)], check=False).returncode
        if rc_memoria != 42:
            errori.append(f"Mach-O memoria posseduta: uscita {rc_memoria}, attesa 42")
        else:
            print("OK  Mach-O AArch64 con vettore posseduto nel frame: uscita 42")
        subprocess.run(["codesign", "-s", "-", "--force", str(exe_prestito)], check=True)
        rc_prestito = subprocess.run([str(exe_prestito)], check=False).returncode
        if rc_prestito != 42:
            errori.append(f"Mach-O prestito immutabile: uscita {rc_prestito}, attesa 42")
        else:
            print("OK  Mach-O AArch64 con prestito immutabile: uscita 42")
        subprocess.run(["codesign", "-s", "-", "--force", str(exe_doppio_prestito)], check=True)
        rc_doppio_prestito = subprocess.run([str(exe_doppio_prestito)], check=False).returncode
        if rc_doppio_prestito != 42:
            errori.append(f"Mach-O doppio prestito immutabile: uscita {rc_doppio_prestito}, attesa 42")
        else:
            print("OK  Mach-O AArch64 con due prestiti immutabili: uscita 42")
    if errori:
        for errore in errori:
            print(f"FAIL {errore}", file=sys.stderr)
        return 1
    print(f"OK  {len(positivi)} positivi, {len(negativi)} negativi")
    print(f"OK  TALE-0 deterministica, AArch64 {len(codice)} byte, TALO {len(talo)} byte")
    print("verifica-funzioni-tale OK (oracolo; non talec/taleld)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

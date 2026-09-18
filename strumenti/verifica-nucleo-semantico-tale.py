#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
# SPDX-License-Identifier: BSD-3-Clause
"""Oracolo del nucleo semantico, TALE-0 centrale e RI generale.

Non è un prodotto della catena ufficiale. Rende osservabile la separazione
TALE → TALE-0 → RI → AArch64 per il primo sottoinsieme funzionale candidato.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import struct
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, NoReturn

ROOT = Path(__file__).resolve().parents[1]
ORACOLO = ROOT / "strumenti" / "verifica-funzioni-tale.py"
VETTORE = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "fibonacci-10.tale"
VETTORE_PRODOTTO = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "fattoriale-5.tale"
VETTORE_UNIONE = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "selezione-con-unione.tale"
VETTORE_PRODOTTO_SORGENTE = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "prodotto-binario.tale"
VETTORE_PRODOTTO_SEED = ROOT / "docs" / "normativa" / "vettori" / "dati" / "secondo.tale"
VETTORE_PRODOTTO_NOMINATO = ROOT / "docs" / "normativa" / "vettori" / "aggregati" / "accesso-diretto.tale"
VETTORE_PRODOTTO_RIUSATO = ROOT / "docs" / "normativa" / "vettori" / "aggregati" / "riuso-binario.tale"
VETTORE_PRODOTTO_CALCOLATO = ROOT / "docs" / "normativa" / "vettori" / "aggregati" / "calcolo-binario.tale"
VETTORE_PRODOTTO_CON_LEGAME = ROOT / "docs" / "normativa" / "vettori" / "aggregati" / "calcolo-con-legame.tale"
VETTORE_PRODOTTO_CON_DUE_LEGAMI = ROOT / "docs" / "normativa" / "vettori" / "aggregati" / "calcolo-con-due-legami.tale"
VETTORE_PRODOTTO_CON_PARAMETRO = ROOT / "docs" / "normativa" / "vettori" / "aggregati" / "calcolo-con-parametro.tale"
VETTORE_PRODOTTO_CON_DUE_PARAMETRI = ROOT / "docs" / "normativa" / "vettori" / "aggregati" / "calcolo-con-due-parametri.tale"
VETTORE_PRODOTTO_COMPOSTO = ROOT / "docs" / "normativa" / "vettori" / "aggregati" / "calcolo-composto.tale"
VETTORE_PRODOTTO_COMPOSTO_NOMINATO = ROOT / "docs" / "normativa" / "vettori" / "aggregati" / "calcolo-composto-nominato.tale"
VETTORE_DUE_RISULTATI_CALCOLATI = ROOT / "docs" / "normativa" / "vettori" / "aggregati" / "due-risultati-calcolati.tale"
VETTORE_DUE_RISULTATI_CALCOLATI_NOMINATI = ROOT / "docs" / "normativa" / "vettori" / "aggregati" / "due-risultati-calcolati-nominati.tale"
VETTORE_DUE_PRODUTTORI_DISTINTI = ROOT / "docs" / "normativa" / "vettori" / "aggregati" / "due-produttori-distinti-nominati.tale"
VETTORE_RIUSO_RISULTATO = ROOT / "docs" / "normativa" / "vettori" / "aggregati" / "riuso-risultato-fra-procedure.tale"
VETTORE_RICOMPOSIZIONE_DUE_CONSUMATORI = ROOT / "docs" / "normativa" / "vettori" / "aggregati" / "ricomposizione-due-consumatori.tale"
VETTORE_VENTAGLIO_CONDIZIONALE_DUE_CONSUMATORI = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "ventaglio-condizionale-due-consumatori.tale"
VETTORE_RISULTATO_ERRORE_INTERPROCEDURALE = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "risultato-errore-interprocedurale.tale"
VETTORE_RISULTATO_LOCALE_INTERPROCEDURALE = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "risultato-locale-interprocedurale.tale"
VETTORE_PARAMETRO_RISULTATO_INTERPROCEDURALE = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "parametro-risultato-interprocedurale.tale"
VETTORE_RIPIEGO_PARAMETRO_RISULTATO_INTERPROCEDURALE = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "ripiego-parametro-risultato-interprocedurale.tale"
VETTORE_RIPIEGO_CALCOLATO_PARAMETRO_RISULTATO_INTERPROCEDURALE = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "ripiego-calcolato-parametro-risultato-interprocedurale.tale"
VETTORE_RIPIEGO_LOCALE_CALCOLATO_PARAMETRO_RISULTATO_INTERPROCEDURALE = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "ripiego-locale-calcolato-parametro-risultato-interprocedurale.tale"
VETTORE_DUE_LEGAMI_RIPIEGO_CALCOLATO_PARAMETRO_RISULTATO_INTERPROCEDURALE = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "due-legami-ripiego-calcolato-parametro-risultato-interprocedurale.tale"
VETTORE_DUE_CALCOLI_RIPIEGO_PARAMETRO_RISULTATO_INTERPROCEDURALE = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "due-calcoli-ripiego-parametro-risultato-interprocedurale.tale"
VETTORE_RIUSO_LOCALE_RIPIEGO_PARAMETRO_RISULTATO_INTERPROCEDURALE = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "riuso-locale-ripiego-parametro-risultato-interprocedurale.tale"
VETTORE_RIUSO_LOCALE_BLOCCHI_DOMINATI_PARAMETRO_RISULTATO_INTERPROCEDURALE = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "riuso-locale-blocchi-dominati-parametro-risultato-interprocedurale.tale"
VETTORE_UNIONE_LOCALE_POST_RAMO_PARAMETRO_RISULTATO_INTERPROCEDURALE = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "unione-locale-post-ramo-parametro-risultato-interprocedurale.tale"
VETTORE_RIUSO_LOCALE_CONTINUAZIONE_UNIONE_PARAMETRO_RISULTATO_INTERPROCEDURALE = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "riuso-locale-continuazione-unione-parametro-risultato-interprocedurale.tale"
VETTORE_DUE_COMPONENTI_UNIONE_PARAMETRO_RISULTATO_INTERPROCEDURALE = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "due-componenti-unione-parametro-risultato-interprocedurale.tale"
VETTORE_RISULTATO_COMPOSTO_ATTRAVERSO_UNIONE = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "risultato-composto-attraverso-unione.tale"
VETTORE_DUE_RISULTATI_LOCALI_COMPOSTI = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "due-risultati-locali-composti.tale"
VETTORE_INOLTRO_DUE_RISULTATI_COMPOSTI = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "inoltro-due-risultati-composti.tale"
VETTORE_RIPIEGO_SCALARE_INOLTRO_DUE_RISULTATI_COMPOSTI = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "ripiego-scalare-inoltro-due-risultati-composti.tale"
VETTORE_VERIFICHE_PARAMETRICHE_RISULTATI_INOLTRATI = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "verifiche-parametriche-risultati-inoltrati.tale"
VETTORE_VERIFICHE_FASE_ATTESO_OSSERVATO_RISULTATI_INOLTRATI = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "verifiche-fase-atteso-osservato-risultati-inoltrati.tale"
VETTORE_OSSERVAZIONI_FASE_CALCOLATE_RISULTATI_INOLTRATI = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "osservazioni-fase-calcolate-risultati-inoltrati.tale"
VETTORE_PASSAGGIO_COMPATTO = ROOT / "docs" / "normativa" / "vettori" / "passaggio-aggregati" / "accesso-parametro.tale"
VETTORE_MEMORIA_POSSEDUTA = ROOT / "docs" / "normativa" / "vettori" / "memoria-posseduta" / "accesso-quarto.tale"
VETTORE_MEMORIA_POSSEDUTA_LUNGHEZZA = ROOT / "docs" / "normativa" / "vettori" / "memoria-posseduta" / "lunghezza-frame.tale"
VETTORE_COPPIA_RI = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "prodotto-binario-ri.json"
VETTORE_SOMMA_RI = ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico" / "somma-binaria-ri.json"


def carica(nome: str, percorso: Path):
    specifica = importlib.util.spec_from_file_location(nome, percorso)
    assert specifica and specifica.loader
    modulo = importlib.util.module_from_spec(specifica)
    sys.modules[nome] = modulo
    specifica.loader.exec_module(modulo)
    return modulo


tale = carica("tale_nucleo_base", ORACOLO)


class ErroreRI(ValueError):
    def __init__(self, codice: str, dettaglio: str) -> None:
        super().__init__(f"{codice}: {dettaglio}")
        self.codice = codice


def nomi_letti(espressione: Any) -> set[str]:
    """Raccoglie i riferimenti nominali di una forma sorgente pura."""
    if isinstance(espressione, tale.Nome):
        return {espressione.nome}
    if isinstance(espressione, (tale.Somma, tale.Sottrazione, tale.Prodotto)):
        return nomi_letti(espressione.sinistro) | nomi_letti(espressione.destro)
    if isinstance(espressione, tale.Vettore):
        return set().union(*(nomi_letti(e) for e in espressione.elementi))
    if isinstance(espressione, tale.Coppia):
        return nomi_letti(espressione.primo) | nomi_letti(espressione.secondo)
    if isinstance(espressione, tale.Elemento):
        return (
            nomi_letti(espressione.struttura)
            | nomi_letti(espressione.indice)
            | nomi_letti(espressione.ripiego)
        )
    if isinstance(espressione, tale.Lunghezza):
        return nomi_letti(espressione.struttura)
    if isinstance(espressione, tale.Chiamata):
        return set().union(*(nomi_letti(a) for a in espressione.argomenti))
    if isinstance(espressione, tale.Selezione):
        return set().union(*(
            nomi_letti(parte) for parte in (
                espressione.confronto_sinistro,
                espressione.confronto_destro,
                espressione.valore_vero,
                espressione.valore_falso,
            )
        ))
    return set()


def legame_scalare_composto_riusato(procedura: Any) -> bool:
    """Riconosce il profilo PNT-0384 senza allargare gli altri legami scalari."""
    if len(procedura.locali) != 1 or procedura.locali[0].tipo != "Intero":
        return False
    locale = procedura.locali[0]
    inizializzatore = locale.inizializzatore
    corpo = procedura.corpo
    return (
        isinstance(inizializzatore, tale.Chiamata)
        and len(inizializzatore.argomenti) == 1
        and isinstance(inizializzatore.argomenti[0], tale.Chiamata)
        and len(inizializzatore.argomenti[0].argomenti) == 2
        and isinstance(corpo, tale.Somma)
        and isinstance(corpo.sinistro, tale.Nome)
        and isinstance(corpo.destro, tale.Nome)
        and corpo.sinistro.nome == locale.nome
        and corpo.destro.nome == locale.nome
    )


def ripiego_locale_calcolato_parametro_risultato(procedura: Any) -> bool:
    """Riconosce il solo legame di ripiego PNT-0397 senza generalizzare i locali."""
    if (
        len(procedura.parametri) != 3
        or [parametro.tipo for parametro in procedura.parametri]
        != ["RisultatoIntero", "Intero", "Intero"]
        or len(procedura.locali) != 1
        or procedura.locali[0].tipo != "Intero"
    ):
        return False
    risultato, base, incremento = procedura.parametri
    locale = procedura.locali[0]
    inizializzatore = locale.inizializzatore
    corpo = procedura.corpo
    return (
        isinstance(inizializzatore, tale.Somma)
        and isinstance(inizializzatore.sinistro, tale.Nome)
        and inizializzatore.sinistro.nome == base.nome
        and isinstance(inizializzatore.destro, tale.Nome)
        and inizializzatore.destro.nome == incremento.nome
        and isinstance(corpo, tale.Recupero)
        and isinstance(corpo.risultato, tale.Nome)
        and corpo.risultato.nome == risultato.nome
        and isinstance(corpo.ripiego, tale.Nome)
        and corpo.ripiego.nome == locale.nome
    )


def due_legami_ripiego_calcolato_parametro_risultato(procedura: Any) -> bool:
    """Riconosce la sola catena di due ripieghi PNT-0398."""
    if (
        len(procedura.parametri) != 3
        or [parametro.tipo for parametro in procedura.parametri]
        != ["RisultatoIntero", "Intero", "Intero"]
        or len(procedura.locali) != 2
        or any(locale.tipo != "Intero" for locale in procedura.locali)
    ):
        return False
    risultato, base, incremento = procedura.parametri
    parziale, ripiego = procedura.locali
    primo = parziale.inizializzatore
    secondo = ripiego.inizializzatore
    corpo = procedura.corpo
    return (
        isinstance(primo, tale.Somma)
        and isinstance(primo.sinistro, tale.Nome)
        and primo.sinistro.nome == base.nome
        and isinstance(primo.destro, tale.Nome)
        and primo.destro.nome == incremento.nome
        and isinstance(secondo, tale.Nome)
        and secondo.nome == parziale.nome
        and isinstance(corpo, tale.Recupero)
        and isinstance(corpo.risultato, tale.Nome)
        and corpo.risultato.nome == risultato.nome
        and isinstance(corpo.ripiego, tale.Nome)
        and corpo.ripiego.nome == ripiego.nome
    )


def due_calcoli_ripiego_parametro_risultato(procedura: Any) -> bool:
    """Riconosce le due dichiarazioni calcolate PNT-0399."""
    if (
        len(procedura.parametri) != 3
        or [parametro.tipo for parametro in procedura.parametri]
        != ["RisultatoIntero", "Intero", "Intero"]
        or len(procedura.locali) != 2
        or any(locale.tipo != "Intero" for locale in procedura.locali)
    ):
        return False
    risultato, base, incremento = procedura.parametri
    parziale, ripiego = procedura.locali
    primo = parziale.inizializzatore
    secondo = ripiego.inizializzatore
    corpo = procedura.corpo
    return (
        isinstance(primo, tale.Somma)
        and isinstance(primo.sinistro, tale.Nome)
        and primo.sinistro.nome == base.nome
        and isinstance(primo.destro, tale.Nome)
        and primo.destro.nome == incremento.nome
        and isinstance(secondo, tale.Somma)
        and isinstance(secondo.sinistro, tale.Nome)
        and secondo.sinistro.nome == parziale.nome
        and isinstance(secondo.destro, tale.Nome)
        and secondo.destro.nome == incremento.nome
        and isinstance(corpo, tale.Recupero)
        and isinstance(corpo.risultato, tale.Nome)
        and corpo.risultato.nome == risultato.nome
        and isinstance(corpo.ripiego, tale.Nome)
        and corpo.ripiego.nome == ripiego.nome
    )


def riuso_locale_ripiego_parametro_risultato(procedura: Any) -> bool:
    """Riconosce il diamante di dati locale PNT-0400."""
    if (
        len(procedura.parametri) != 3
        or [parametro.tipo for parametro in procedura.parametri]
        != ["RisultatoIntero", "Intero", "Intero"]
        or len(procedura.locali) != 3
        or any(locale.tipo != "Intero" for locale in procedura.locali)
    ):
        return False
    risultato, base, incremento = procedura.parametri
    parziale, avanzato, ripiego = procedura.locali
    primo = parziale.inizializzatore
    secondo = avanzato.inizializzatore
    terzo = ripiego.inizializzatore
    corpo = procedura.corpo
    return (
        isinstance(primo, tale.Somma)
        and isinstance(primo.sinistro, tale.Nome)
        and primo.sinistro.nome == base.nome
        and isinstance(primo.destro, tale.Nome)
        and primo.destro.nome == incremento.nome
        and isinstance(secondo, tale.Somma)
        and isinstance(secondo.sinistro, tale.Nome)
        and secondo.sinistro.nome == parziale.nome
        and isinstance(secondo.destro, tale.Nome)
        and secondo.destro.nome == incremento.nome
        and isinstance(terzo, tale.Somma)
        and isinstance(terzo.sinistro, tale.Nome)
        and terzo.sinistro.nome == parziale.nome
        and isinstance(terzo.destro, tale.Nome)
        and terzo.destro.nome == avanzato.nome
        and isinstance(corpo, tale.Recupero)
        and isinstance(corpo.risultato, tale.Nome)
        and corpo.risultato.nome == risultato.nome
        and isinstance(corpo.ripiego, tale.Nome)
        and corpo.ripiego.nome == ripiego.nome
    )


def riuso_locale_blocchi_dominati_parametro_risultato(procedura: Any) -> bool:
    """Riconosce il solo riuso fra blocchi dominati PNT-0401."""
    if (
        len(procedura.parametri) != 3
        or [parametro.tipo for parametro in procedura.parametri]
        != ["RisultatoIntero", "Intero", "Intero"]
        or len(procedura.locali) != 2
        or any(locale.tipo != "Intero" for locale in procedura.locali)
    ):
        return False
    risultato, base, incremento = procedura.parametri
    parziale, ripiego = procedura.locali
    primo = parziale.inizializzatore
    selezione = ripiego.inizializzatore
    corpo = procedura.corpo

    def riferimento(espressione: Any, nome: str) -> bool:
        return isinstance(espressione, tale.Nome) and espressione.nome == nome

    def somma(espressione: Any, sinistro: str, destro: str) -> bool:
        return (
            isinstance(espressione, tale.Somma)
            and riferimento(espressione.sinistro, sinistro)
            and riferimento(espressione.destro, destro)
        )

    return (
        somma(primo, base.nome, incremento.nome)
        and isinstance(selezione, tale.Selezione)
        and riferimento(selezione.confronto_sinistro, incremento.nome)
        and isinstance(selezione.confronto_destro, tale.Letterale)
        and selezione.confronto_destro.valore == 2
        and somma(selezione.valore_vero, parziale.nome, incremento.nome)
        and somma(selezione.valore_falso, parziale.nome, base.nome)
        and isinstance(corpo, tale.Recupero)
        and riferimento(corpo.risultato, risultato.nome)
        and riferimento(corpo.ripiego, ripiego.nome)
    )


def unione_locale_post_ramo_parametro_risultato(procedura: Any) -> bool:
    """Riconosce il solo consumo locale dopo l'unione PNT-0402."""
    if (
        len(procedura.parametri) != 3
        or [parametro.tipo for parametro in procedura.parametri]
        != ["RisultatoIntero", "Intero", "Intero"]
        or len(procedura.locali) != 3
        or any(locale.tipo != "Intero" for locale in procedura.locali)
    ):
        return False
    risultato, base, incremento = procedura.parametri
    parziale, scelto, ripiego = procedura.locali
    primo = parziale.inizializzatore
    selezione = scelto.inizializzatore
    terzo = ripiego.inizializzatore
    corpo = procedura.corpo

    def riferimento(espressione: Any, nome: str) -> bool:
        return isinstance(espressione, tale.Nome) and espressione.nome == nome

    def somma(espressione: Any, sinistro: str, destro: str) -> bool:
        return (
            isinstance(espressione, tale.Somma)
            and riferimento(espressione.sinistro, sinistro)
            and riferimento(espressione.destro, destro)
        )

    return (
        somma(primo, base.nome, incremento.nome)
        and isinstance(selezione, tale.Selezione)
        and riferimento(selezione.confronto_sinistro, incremento.nome)
        and riferimento(selezione.confronto_destro, base.nome)
        and somma(selezione.valore_vero, parziale.nome, incremento.nome)
        and somma(selezione.valore_falso, parziale.nome, base.nome)
        and somma(terzo, scelto.nome, incremento.nome)
        and isinstance(corpo, tale.Recupero)
        and riferimento(corpo.risultato, risultato.nome)
        and riferimento(corpo.ripiego, ripiego.nome)
    )


def riuso_locale_continuazione_unione_parametro_risultato(procedura: Any) -> bool:
    """Riconosce il riuso del valore unito nella continuazione PNT-0403."""
    if (
        len(procedura.parametri) != 3
        or [parametro.tipo for parametro in procedura.parametri]
        != ["RisultatoIntero", "Intero", "Intero"]
        or len(procedura.locali) != 4
        or any(locale.tipo != "Intero" for locale in procedura.locali)
    ):
        return False
    risultato, base, incremento = procedura.parametri
    parziale, scelto, ripiego, totale = procedura.locali
    selezione = scelto.inizializzatore

    def riferimento(espressione: Any, nome: str) -> bool:
        return isinstance(espressione, tale.Nome) and espressione.nome == nome

    def somma(espressione: Any, sinistro: str, destro: str) -> bool:
        return (
            isinstance(espressione, tale.Somma)
            and riferimento(espressione.sinistro, sinistro)
            and riferimento(espressione.destro, destro)
        )

    return (
        somma(parziale.inizializzatore, base.nome, incremento.nome)
        and isinstance(selezione, tale.Selezione)
        and riferimento(selezione.confronto_sinistro, incremento.nome)
        and riferimento(selezione.confronto_destro, base.nome)
        and somma(selezione.valore_vero, parziale.nome, incremento.nome)
        and riferimento(selezione.valore_falso, parziale.nome)
        and somma(ripiego.inizializzatore, scelto.nome, incremento.nome)
        and somma(totale.inizializzatore, scelto.nome, ripiego.nome)
        and isinstance(procedura.corpo, tale.Recupero)
        and riferimento(procedura.corpo.risultato, risultato.nome)
        and riferimento(procedura.corpo.ripiego, totale.nome)
    )


def due_componenti_unione_parametro_risultato(procedura: Any) -> bool:
    """Riconosce le due selezioni correlate e l'unione binaria PNT-0404."""
    if (
        len(procedura.parametri) != 3
        or [parametro.tipo for parametro in procedura.parametri]
        != ["RisultatoIntero", "Intero", "Intero"]
        or len(procedura.locali) != 4
        or any(locale.tipo != "Intero" for locale in procedura.locali)
    ):
        return False
    risultato, base, incremento = procedura.parametri
    scelto, passo, ripiego, totale = procedura.locali
    selezione_scelto = scelto.inizializzatore
    selezione_passo = passo.inizializzatore

    def riferimento(espressione: Any, nome: str) -> bool:
        return isinstance(espressione, tale.Nome) and espressione.nome == nome

    def somma(espressione: Any, sinistro: str, destro: str) -> bool:
        return (
            isinstance(espressione, tale.Somma)
            and riferimento(espressione.sinistro, sinistro)
            and riferimento(espressione.destro, destro)
        )

    def stessa_condizione(selezione: Any) -> bool:
        return (
            isinstance(selezione, tale.Selezione)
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
        and isinstance(procedura.corpo, tale.Recupero)
        and riferimento(procedura.corpo.risultato, risultato.nome)
        and riferimento(procedura.corpo.ripiego, totale.nome)
    )


def risultato_composto_attraverso_unione(procedura: Any) -> bool:
    """Riconosce la selezione di RisultatoIntero composta della PNT-0405."""
    corpo = procedura.corpo
    if (
        procedura.nome != "principale"
        or procedura.parametri
        or procedura.locali
        or not isinstance(corpo, tale.Recupero)
        or not isinstance(corpo.risultato, tale.Selezione)
        or not isinstance(corpo.ripiego, tale.Letterale)
    ):
        return False
    selezione = corpo.risultato
    return (
        isinstance(selezione.confronto_sinistro, tale.Letterale)
        and isinstance(selezione.confronto_destro, tale.Letterale)
        and corpo.ripiego.valore == selezione.confronto_sinistro.valore
        and isinstance(selezione.valore_vero, tale.Risultato)
        and selezione.valore_vero.variante == "successo"
        and isinstance(selezione.valore_vero.contenuto, tale.Letterale)
        and isinstance(selezione.valore_falso, tale.Chiamata)
        and selezione.valore_falso.nome == "inoltra"
        and not selezione.valore_falso.argomenti
    )


def due_risultati_locali_composti(procedura: Any) -> bool:
    """Riconosce il recupero ordinato di due risultati locali PNT-0406."""
    if (
        procedura.nome != "principale"
        or procedura.parametri
        or len(procedura.locali) != 2
        or any(locale.tipo != "RisultatoIntero" for locale in procedura.locali)
    ):
        return False
    primo, secondo = procedura.locali
    corpo = procedura.corpo
    return (
        isinstance(primo.inizializzatore, tale.Chiamata)
        and not primo.inizializzatore.argomenti
        and isinstance(secondo.inizializzatore, tale.Chiamata)
        and not secondo.inizializzatore.argomenti
        and primo.inizializzatore.nome != secondo.inizializzatore.nome
        and isinstance(corpo, tale.Recupero)
        and isinstance(corpo.risultato, tale.Nome)
        and corpo.risultato.nome == primo.nome
        and isinstance(corpo.ripiego, tale.Recupero)
        and isinstance(corpo.ripiego.risultato, tale.Nome)
        and corpo.ripiego.risultato.nome == secondo.nome
        and isinstance(corpo.ripiego.ripiego, tale.Letterale)
    )


def inoltro_due_risultati_composti(procedura: Any) -> bool:
    """Riconosce il consumatore a due risultati composti PNT-0407."""
    if (
        procedura.nome != "gestisce"
        or [parametro.tipo for parametro in procedura.parametri]
        != ["RisultatoIntero", "RisultatoIntero"]
        or procedura.locali
    ):
        return False
    primo, secondo = procedura.parametri
    corpo = procedura.corpo
    return (
        isinstance(corpo, tale.Recupero)
        and isinstance(corpo.risultato, tale.Nome)
        and corpo.risultato.nome == primo.nome
        and isinstance(corpo.ripiego, tale.Recupero)
        and isinstance(corpo.ripiego.risultato, tale.Nome)
        and corpo.ripiego.risultato.nome == secondo.nome
        and isinstance(corpo.ripiego.ripiego, tale.Letterale)
    )


def passaggio_due_risultati_locali_composti(procedura: Any) -> bool:
    """Riconosce i due legami inoltrati al consumatore PNT-0407."""
    if (
        procedura.nome != "principale"
        or procedura.parametri
        or len(procedura.locali) != 2
        or any(locale.tipo != "RisultatoIntero" for locale in procedura.locali)
    ):
        return False
    primo, secondo = procedura.locali
    corpo = procedura.corpo
    return (
        isinstance(primo.inizializzatore, tale.Chiamata)
        and not primo.inizializzatore.argomenti
        and isinstance(secondo.inizializzatore, tale.Chiamata)
        and not secondo.inizializzatore.argomenti
        and primo.inizializzatore.nome != secondo.inizializzatore.nome
        and isinstance(corpo, tale.Chiamata)
        and corpo.nome == "gestisce"
        and len(corpo.argomenti) == 2
        and all(isinstance(argomento, tale.Nome) for argomento in corpo.argomenti)
        and corpo.argomenti[0].nome == primo.nome
        and corpo.argomenti[1].nome == secondo.nome
    )


def inoltro_due_risultati_composti_con_ripiego(procedura: Any) -> bool:
    """Riconosce il consumatore PNT-0408 con ripiego scalare parametrico."""
    if (
        procedura.nome != "gestisce"
        or [parametro.tipo for parametro in procedura.parametri]
        != ["RisultatoIntero", "RisultatoIntero", "Intero"]
        or procedura.locali
    ):
        return False
    primo, secondo, ripiego = procedura.parametri
    corpo = procedura.corpo
    return (
        isinstance(corpo, tale.Recupero)
        and isinstance(corpo.risultato, tale.Nome)
        and corpo.risultato.nome == primo.nome
        and isinstance(corpo.ripiego, tale.Recupero)
        and isinstance(corpo.ripiego.risultato, tale.Nome)
        and corpo.ripiego.risultato.nome == secondo.nome
        and isinstance(corpo.ripiego.ripiego, tale.Nome)
        and corpo.ripiego.ripiego.nome == ripiego.nome
    )


def consumatore_osservazioni_con_ripiego(procedura: Any) -> bool:
    """Riconosce il consumatore nominale della coordinatrice PNT-0411."""
    if (
        [parametro.tipo for parametro in procedura.parametri]
        != ["RisultatoIntero", "RisultatoIntero", "Intero"]
        or procedura.locali
    ):
        return False
    primo, secondo, ripiego = procedura.parametri
    corpo = procedura.corpo
    return (
        isinstance(corpo, tale.Recupero)
        and isinstance(corpo.risultato, tale.Nome)
        and corpo.risultato.nome == primo.nome
        and isinstance(corpo.ripiego, tale.Recupero)
        and isinstance(corpo.ripiego.risultato, tale.Nome)
        and corpo.ripiego.risultato.nome == secondo.nome
        and isinstance(corpo.ripiego.ripiego, tale.Nome)
        and corpo.ripiego.ripiego.nome == ripiego.nome
    )


def passaggio_due_risultati_composti_con_ripiego(procedura: Any) -> bool:
    """Riconosce i due risultati e il ripiego inoltrati in ordine PNT-0408."""
    if (
        procedura.nome != "principale"
        or procedura.parametri
        or len(procedura.locali) != 2
        or any(locale.tipo != "RisultatoIntero" for locale in procedura.locali)
    ):
        return False
    primo, secondo = procedura.locali
    corpo = procedura.corpo
    return (
        isinstance(primo.inizializzatore, tale.Chiamata)
        and not primo.inizializzatore.argomenti
        and isinstance(secondo.inizializzatore, tale.Chiamata)
        and not secondo.inizializzatore.argomenti
        and primo.inizializzatore.nome != secondo.inizializzatore.nome
        and isinstance(corpo, tale.Chiamata)
        and corpo.nome == "gestisce"
        and len(corpo.argomenti) == 3
        and all(isinstance(argomento, tale.Nome) for argomento in corpo.argomenti[:2])
        and corpo.argomenti[0].nome == primo.nome
        and corpo.argomenti[1].nome == secondo.nome
        and isinstance(corpo.argomenti[2], tale.Letterale)
    )


def passaggio_verifiche_parametriche_risultati_inoltrati(
    procedura: Any,
) -> bool:
    """Riconosce due verifiche unarie inoltrate secondo PNT-0409."""
    if (
        procedura.nome != "principale"
        or procedura.parametri
        or len(procedura.locali) != 2
        or any(locale.tipo != "RisultatoIntero" for locale in procedura.locali)
    ):
        return False
    primo, secondo = procedura.locali
    corpo = procedura.corpo
    return (
        isinstance(primo.inizializzatore, tale.Chiamata)
        and len(primo.inizializzatore.argomenti) == 1
        and isinstance(primo.inizializzatore.argomenti[0], tale.Letterale)
        and isinstance(secondo.inizializzatore, tale.Chiamata)
        and len(secondo.inizializzatore.argomenti) == 1
        and isinstance(secondo.inizializzatore.argomenti[0], tale.Letterale)
        and primo.inizializzatore.nome != secondo.inizializzatore.nome
        and isinstance(corpo, tale.Chiamata)
        and corpo.nome == "gestisce"
        and len(corpo.argomenti) == 3
        and all(isinstance(argomento, tale.Nome) for argomento in corpo.argomenti[:2])
        and corpo.argomenti[0].nome == primo.nome
        and corpo.argomenti[1].nome == secondo.nome
        and isinstance(corpo.argomenti[2], tale.Letterale)
    )


def passaggio_verifiche_fase_risultati_inoltrati(procedura: Any) -> bool:
    """Riconosce due verifiche binarie inoltrate secondo PNT-0410."""
    if (
        procedura.nome != "principale"
        or procedura.parametri
        or len(procedura.locali) != 2
        or any(locale.tipo != "RisultatoIntero" for locale in procedura.locali)
    ):
        return False
    primo, secondo = procedura.locali
    corpo = procedura.corpo
    return (
        all(
            isinstance(locale.inizializzatore, tale.Chiamata)
            and len(locale.inizializzatore.argomenti) == 2
            and all(
                isinstance(argomento, tale.Letterale)
                for argomento in locale.inizializzatore.argomenti
            )
            for locale in (primo, secondo)
        )
        and primo.inizializzatore.nome != secondo.inizializzatore.nome
        and isinstance(corpo, tale.Chiamata)
        and corpo.nome == "gestisce"
        and len(corpo.argomenti) == 3
        and all(isinstance(argomento, tale.Nome) for argomento in corpo.argomenti[:2])
        and corpo.argomenti[0].nome == primo.nome
        and corpo.argomenti[1].nome == secondo.nome
        and isinstance(corpo.argomenti[2], tale.Letterale)
    )


def due_legami_scalari_calcolati(procedura: Any) -> bool:
    """Riconosce i legami calcolati PNT-0386…0388 senza generalizzarli."""
    if len(procedura.locali) != 2 or any(
        locale.tipo != "Intero" for locale in procedura.locali
    ):
        return False
    primo, secondo = procedura.locali
    corpo = procedura.corpo
    return (
        isinstance(primo.inizializzatore, tale.Chiamata)
        and len(primo.inizializzatore.argomenti) == 1
        and isinstance(primo.inizializzatore.argomenti[0], tale.Letterale)
        and isinstance(secondo.inizializzatore, tale.Chiamata)
        and len(secondo.inizializzatore.argomenti) == 1
        and (
            isinstance(secondo.inizializzatore.argomenti[0], tale.Letterale)
            or (
                isinstance(secondo.inizializzatore.argomenti[0], tale.Nome)
                and secondo.inizializzatore.argomenti[0].nome == primo.nome
            )
        )
        and isinstance(corpo, tale.Chiamata)
        and len(corpo.argomenti) == 2
        and all(isinstance(argomento, tale.Nome) for argomento in corpo.argomenti)
        and corpo.argomenti[0].nome == primo.nome
        and corpo.argomenti[1].nome == secondo.nome
    )


def tre_legami_scalari_ricomposti(procedura: Any) -> bool:
    """Riconosce il diamante PNT-0389 senza generalizzare i legami scalari."""
    if len(procedura.locali) != 3 or any(
        locale.tipo != "Intero" for locale in procedura.locali
    ):
        return False
    origine, primo, secondo = procedura.locali
    corpo = procedura.corpo
    return (
        isinstance(origine.inizializzatore, tale.Chiamata)
        and len(origine.inizializzatore.argomenti) == 1
        and isinstance(origine.inizializzatore.argomenti[0], tale.Letterale)
        and all(
            isinstance(locale.inizializzatore, tale.Chiamata)
            and len(locale.inizializzatore.argomenti) == 1
            and isinstance(locale.inizializzatore.argomenti[0], tale.Nome)
            and locale.inizializzatore.argomenti[0].nome == origine.nome
            for locale in (primo, secondo)
        )
        and isinstance(corpo, tale.Chiamata)
        and len(corpo.argomenti) == 2
        and all(isinstance(argomento, tale.Nome) for argomento in corpo.argomenti)
        and corpo.argomenti[0].nome == primo.nome
        and corpo.argomenti[1].nome == secondo.nome
    )


def serializza(documento: dict[str, Any]) -> bytes:
    return (json.dumps(documento, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def descrittore_vettore_sorgente(vettore: Any) -> int:
    """Codifica il solo vettore compatto PNT-0324 ammesso dal candidato."""
    if not isinstance(vettore, tale.Vettore) or not 1 <= len(vettore.elementi) <= 3:
        raise ValueError("il vettore compatto richiede da uno a tre membri")
    valori: list[int] = []
    for elemento in vettore.elementi:
        if not isinstance(elemento, tale.Letterale) or not 0 <= elemento.valore <= 0xFFFF:
            raise ValueError("il vettore compatto richiede membri letterali u16")
        valori.append(elemento.valore)
    valori.extend([0] * (3 - len(valori)))
    return valori[0] | (valori[1] << 16) | (valori[2] << 32) | (len(vettore.elementi) << 48)


def parola_vettore_posseduto_sorgente(vettore: Any) -> int:
    """Codifica i quattro membri u16 del valore posseduto PNT-0326."""
    if not isinstance(vettore, tale.Vettore) or len(vettore.elementi) != 4:
        raise ValueError("il vettore posseduto richiede quattro membri")
    parola = 0
    for indice, elemento in enumerate(vettore.elementi):
        if not isinstance(elemento, tale.Letterale) or not 0 <= elemento.valore <= 0xFFFF:
            raise ValueError("il vettore posseduto richiede membri letterali u16")
        parola |= elemento.valore << (16 * indice)
    return parola


def tale0_centrale(procedure: tuple[Any, ...]) -> dict[str, Any]:
    """Produce significato sorgente risolto, inclusi i nomi PNT-0453…0457."""

    def valore_misura_chiusa(e: Any) -> int | None:
        if isinstance(e, tale.Letterale):
            return e.valore
        if not isinstance(e, (tale.Somma, tale.Sottrazione, tale.Prodotto)):
            return None
        sinistro = valore_misura_chiusa(e.sinistro)
        destro = valore_misura_chiusa(e.destro)
        if sinistro is None or destro is None:
            return None
        if isinstance(e, tale.Somma):
            valore = sinistro + destro
        elif isinstance(e, tale.Sottrazione):
            valore = sinistro - destro
        else:
            valore = sinistro * destro
        return valore if 0 <= valore <= 0xFFFF else None

    def tipo_centrale(nome: str) -> str:
        if nome == "RisultatoIntero":
            return "Risultato[Intero,Intero]"
        if nome == "PrestitoVettore":
            return "PrestitoImmutabile[VettorePosseduto[Intero;4]]"
        if nome == "Vettore":
            return "VettoreCompatto[Intero]"
        return nome

    def tipo_locale_centrale(locale: Any) -> str:
        if (
            locale.tipo == "Vettore"
            and isinstance(locale.inizializzatore, tale.Vettore)
            and len(locale.inizializzatore.elementi) == 4
        ):
            return "VettorePosseduto[Intero;4]"
        return tipo_centrale(locale.tipo)

    firme = {
        p.nome: ([tipo_centrale(x.tipo) for x in p.parametri], tipo_centrale(p.tipo_risultato))
        for p in procedure
    }
    fasi_strutturate = {
        p.nome for p in procedure if tale.fase_strutturata_calcolata(p)
    }
    coordinatrici_strutturate = {
        p.nome
        for p in procedure
        if tale.verifiche_con_osservazioni_calcolate(p)
        and len(p.parametri) == 1
        and p.parametri[0].tipo == "Vettore"
    }
    for p in procedure:
        if p.nome in fasi_strutturate:
            firme[p.nome] = (["Intero"], "Prodotto[Intero,Intero]")
        elif p.nome in coordinatrici_strutturate:
            firme[p.nome] = (
                ["Prodotto[Intero,Intero]"],
                tipo_centrale(p.tipo_risultato),
            )
    osservatori_con_misura = {
        p.nome
        for p in procedure
        if tale.osservazione_fase_calcolata(p) and len(p.parametri) == 1
    }
    locali_interi_correnti: dict[str, int] = {}
    tipi_locali_correnti: dict[str, str] = {}
    parametri_prodotto_correnti: set[str] = set()

    def accesso_locale(e: Any, nome: str) -> bool:
        return (
            isinstance(e, tale.Elemento)
            and isinstance(e.struttura, tale.Nome)
            and e.struttura.nome == nome
            and isinstance(e.indice, tale.Letterale)
            and e.indice.valore in (0, 1)
            and isinstance(e.ripiego, tale.Letterale)
        )

    def espressione(
        e: Any,
        parametri: tuple[Any, ...],
        prodotti_locali: dict[str, Any],
        prodotti_condivisi: set[str],
    ) -> dict[str, Any]:
        if isinstance(e, tale.Letterale):
            return {"forma": "letterale", "tipo": "Intero", "valore": e.valore}
        if isinstance(e, tale.Vettore):
            if len(e.elementi) == 4:
                return {
                    "forma": "vettore_posseduto",
                    "tipo": "VettorePosseduto[Intero;4]",
                    "parola": parola_vettore_posseduto_sorgente(e),
                }
            if not e.compatto and len(e.elementi) == 2:
                return {
                    "forma": "prodotto",
                    "tipo": "Prodotto[Intero,Intero]",
                    "componenti": [
                        espressione(componente, parametri, prodotti_locali, prodotti_condivisi)
                        for componente in e.elementi
                    ],
                }
            return {
                "forma": "vettore_compatto",
                "tipo": "VettoreCompatto[Intero]",
                "descrittore": descrittore_vettore_sorgente(e),
            }
        if isinstance(e, tale.Nome):
            nomi = [p.nome for p in parametri]
            if e.nome in nomi:
                indice = nomi.index(e.nome)
                return {
                    "forma": "riferimento", "tipo": (
                        "Prodotto[Intero,Intero]"
                        if e.nome in parametri_prodotto_correnti
                        else tipo_centrale(parametri[indice].tipo)
                    ),
                    "categoria": "parametro", "indice": indice,
                }
            if e.nome in locali_interi_correnti:
                return {
                    "forma": "riferimento", "tipo": tipi_locali_correnti[e.nome],
                    "categoria": "locale", "indice": locali_interi_correnti[e.nome],
                }
            raise ValueError(f"riferimento non risolto: {e.nome}")
        if isinstance(e, (tale.Somma, tale.Sottrazione, tale.Prodotto)):
            return {
                "forma": "operazione",
                "operatore": (
                    "somma" if isinstance(e, tale.Somma)
                    else "sottrazione_controllata" if isinstance(e, tale.Sottrazione)
                    else "prodotto"
                ),
                "tipo": "Intero",
                "operandi": [
                    espressione(e.sinistro, parametri, prodotti_locali, prodotti_condivisi),
                    espressione(e.destro, parametri, prodotti_locali, prodotti_condivisi),
                ],
            }
        if isinstance(e, tale.Selezione):
            valore_vero = espressione(
                e.valore_vero, parametri, prodotti_locali, prodotti_condivisi
            )
            valore_falso = espressione(
                e.valore_falso, parametri, prodotti_locali, prodotti_condivisi
            )
            if valore_vero["tipo"] != valore_falso["tipo"]:
                raise ValueError("alternativa centrale con tipi discordanti")
            return {
                "forma": "alternativa",
                "condizione": {
                    "forma": "uguaglianza",
                    "tipo": "Logico",
                    "operandi": [
                        espressione(e.confronto_sinistro, parametri, prodotti_locali, prodotti_condivisi),
                        espressione(e.confronto_destro, parametri, prodotti_locali, prodotti_condivisi),
                    ],
                },
                "quando_vero": valore_vero,
                "quando_falso": valore_falso,
                "tipo": valore_vero["tipo"],
            }
        if isinstance(e, tale.Elemento) and isinstance(e.struttura, tale.Vettore):
            struttura = espressione(
                e.struttura, parametri, prodotti_locali, prodotti_condivisi
            )
            if struttura["tipo"] != "VettoreCompatto[Intero]":
                raise ValueError("l'accesso incorporato richiede una sequenza compatta")
            return {
                "forma": "accesso_vettore_totalizzato",
                "struttura": struttura,
                "indice": espressione(
                    e.indice, parametri, prodotti_locali, prodotti_condivisi
                ),
                "ripiego": espressione(
                    e.ripiego, parametri, prodotti_locali, prodotti_condivisi
                ),
                "tipo": "Intero",
            }
        if isinstance(e, tale.Elemento) and (
            isinstance(e.struttura, tale.Coppia)
            or (
                isinstance(e.struttura, tale.Nome)
                and (
                    e.struttura.nome in prodotti_locali
                    or e.struttura.nome in parametri_prodotto_correnti
                )
            )
        ):
            if not isinstance(e.indice, tale.Letterale) or e.indice.valore not in (0, 1):
                raise ValueError("il prodotto centrale richiede un indice letterale 0 o 1")
            if not isinstance(e.ripiego, tale.Letterale):
                raise ValueError("il prodotto centrale richiede un ripiego letterale")
            struttura = (
                e.struttura
                if isinstance(e.struttura, tale.Coppia)
                else prodotti_locali.get(e.struttura.nome)
            )
            if (
                isinstance(e.struttura, tale.Nome)
                and e.struttura.nome in parametri_prodotto_correnti
            ):
                indice_parametro = [p.nome for p in parametri].index(e.struttura.nome)
                struttura_centrale = {
                    "forma": "riferimento", "tipo": "Prodotto[Intero,Intero]",
                    "categoria": "parametro", "indice": indice_parametro,
                }
            elif isinstance(e.struttura, tale.Nome) and e.struttura.nome in prodotti_condivisi:
                struttura_centrale = {
                    "forma": "riferimento", "tipo": "Prodotto[Intero,Intero]",
                    "categoria": "locale", "indice": 0,
                }
            else:
                struttura_centrale = {
                    "forma": "prodotto",
                    "tipo": "Prodotto[Intero,Intero]",
                    "componenti": [
                        espressione(struttura.elementi[0], parametri, prodotti_locali, prodotti_condivisi),
                        espressione(struttura.elementi[1], parametri, prodotti_locali, prodotti_condivisi),
                    ] if isinstance(struttura, tale.Vettore) else [
                        espressione(struttura.primo, parametri, prodotti_locali, prodotti_condivisi),
                        espressione(struttura.secondo, parametri, prodotti_locali, prodotti_condivisi),
                    ],
                }
            return {
                "forma": "accesso_totalizzato",
                "struttura": struttura_centrale,
                "indice": espressione(e.indice, parametri, prodotti_locali, prodotti_condivisi),
                "ripiego": espressione(e.ripiego, parametri, prodotti_locali, prodotti_condivisi),
                "tipo": "Intero",
            }
        if isinstance(e, tale.Elemento) and isinstance(e.struttura, tale.Nome):
            struttura = espressione(e.struttura, parametri, prodotti_locali, prodotti_condivisi)
            if struttura["tipo"] not in (
                "VettoreCompatto[Intero]", "VettorePosseduto[Intero;4]",
                "PrestitoImmutabile[VettorePosseduto[Intero;4]]",
            ):
                raise ValueError("accesso vettoriale su un valore incompatibile")
            return {
                "forma": (
                    "accesso_prestito_immutabile_totalizzato"
                    if struttura["tipo"]
                    == "PrestitoImmutabile[VettorePosseduto[Intero;4]]"
                    else "accesso_vettore_posseduto_totalizzato"
                    if struttura["tipo"] == "VettorePosseduto[Intero;4]"
                    else "accesso_vettore_totalizzato"
                ),
                "struttura": struttura,
                "indice": espressione(e.indice, parametri, prodotti_locali, prodotti_condivisi),
                "ripiego": espressione(e.ripiego, parametri, prodotti_locali, prodotti_condivisi),
                "tipo": "Intero",
            }
        if isinstance(e, tale.Lunghezza) and isinstance(e.struttura, tale.Nome):
            struttura = espressione(
                e.struttura, parametri, prodotti_locali, prodotti_condivisi
            )
            if struttura["tipo"] not in (
                "VettorePosseduto[Intero;4]",
                "PrestitoImmutabile[VettorePosseduto[Intero;4]]",
            ):
                raise ValueError("la lunghezza centrale candidata richiede il vettore posseduto")
            return {"forma": "letterale", "tipo": "Intero", "valore": 4}
        if isinstance(e, tale.Risultato):
            return {
                "forma": "risultato",
                "variante": e.variante,
                "contenuto": espressione(e.contenuto, parametri, prodotti_locali, prodotti_condivisi),
                "tipo": "Risultato[Intero,Intero]",
            }
        if isinstance(e, tale.Recupero):
            return {
                "forma": "recupero_risultato",
                "risultato": espressione(e.risultato, parametri, prodotti_locali, prodotti_condivisi),
                "ripiego": espressione(e.ripiego, parametri, prodotti_locali, prodotti_condivisi),
                "tipo": "Intero",
            }
        if isinstance(e, tale.Presta):
            return espressione(
                e.struttura, parametri, prodotti_locali, prodotti_condivisi
            )
        if isinstance(e, tale.Chiamata):
            argomenti: list[dict[str, Any]] = []
            for argomento in e.argomenti:
                valore_piegato = (
                    valore_misura_chiusa(argomento)
                    if e.nome in osservatori_con_misura
                    else None
                )
                if valore_piegato is None:
                    argomenti.append(
                        espressione(
                            argomento,
                            parametri,
                            prodotti_locali,
                            prodotti_condivisi,
                        )
                    )
                else:
                    argomenti.append(
                        {
                            "forma": "letterale",
                            "tipo": "Intero",
                            "valore": valore_piegato,
                        }
                    )
            return {
                "forma": "applicazione",
                "dichiarazione": e.nome,
                "firma": {"parametri": firme[e.nome][0], "risultato": firme[e.nome][1]},
                "argomenti": argomenti,
                "tipo": firme[e.nome][1],
            }
        raise ValueError(f"forma fuori dal nucleo: {type(e).__name__}")

    dichiarazioni: list[dict[str, Any]] = []
    for proc in procedure:
        locali_interi_correnti.clear()
        tipi_locali_correnti.clear()
        parametri_prodotto_correnti.clear()
        if proc.nome in coordinatrici_strutturate:
            parametri_prodotto_correnti.add(proc.parametri[0].nome)
        prodotti_locali: dict[str, Any] = {}
        prodotti_condivisi: set[str] = set()
        locali_interi: list[Any] = []
        locale_vettore: Any | None = None
        vettore_compatto = False
        vettore_posseduto = False
        if proc.locali:
            if (
                len(proc.locali) == 2
                and all(
                    locale.tipo == "Vettore"
                    and isinstance(locale.inizializzatore, tale.Vettore)
                    and len(locale.inizializzatore.elementi) == 4
                    for locale in proc.locali
                )
                and isinstance(proc.corpo, tale.Chiamata)
                and len(proc.corpo.argomenti) == 2
                and all(isinstance(argomento, tale.Presta) for argomento in proc.corpo.argomenti)
            ):
                locali_interi = list(proc.locali)
                locali_interi_correnti.update(
                    (locale.nome, indice)
                    for indice, locale in enumerate(locali_interi)
                )
                tipi_locali_correnti.update(
                    (locale.nome, "VettorePosseduto[Intero;4]")
                    for locale in locali_interi
                )
            elif (
                (len(proc.locali) == 1 and proc.locali[0].tipo == "RisultatoIntero")
                or due_risultati_locali_composti(proc)
                or passaggio_due_risultati_locali_composti(proc)
                or passaggio_due_risultati_composti_con_ripiego(proc)
                or passaggio_verifiche_parametriche_risultati_inoltrati(proc)
                or passaggio_verifiche_fase_risultati_inoltrati(proc)
                or tale.verifiche_con_osservazioni_calcolate(proc)
                or (
                    proc.nome == "principale"
                    and len(proc.locali) == 2
                    and all(
                        locale.tipo == "RisultatoIntero"
                        for locale in proc.locali
                    )
                )
            ):
                locali_interi = list(proc.locali)
                locali_interi_correnti.update(
                    (locale.nome, indice)
                    for indice, locale in enumerate(locali_interi)
                )
                tipi_locali_correnti.update(
                    (
                        locale.nome,
                        "Intero"
                        if proc.nome in coordinatrici_strutturate
                        and locale.tipo == "Intero"
                        else "Risultato[Intero,Intero]",
                    )
                    for locale in locali_interi
                )
            elif (
                legame_scalare_composto_riusato(proc)
                or ripiego_locale_calcolato_parametro_risultato(proc)
            ):
                locali_interi = list(proc.locali)
                locali_interi_correnti[locali_interi[0].nome] = 0
                tipi_locali_correnti[locali_interi[0].nome] = "Intero"
            elif (
                due_legami_ripiego_calcolato_parametro_risultato(proc)
                or due_calcoli_ripiego_parametro_risultato(proc)
                or riuso_locale_ripiego_parametro_risultato(proc)
                or riuso_locale_blocchi_dominati_parametro_risultato(proc)
                or unione_locale_post_ramo_parametro_risultato(proc)
                or riuso_locale_continuazione_unione_parametro_risultato(proc)
                or due_componenti_unione_parametro_risultato(proc)
            ):
                locali_interi = list(proc.locali)
                locali_interi_correnti.update(
                    (locale.nome, indice) for indice, locale in enumerate(locali_interi)
                )
                tipi_locali_correnti.update(
                    (locale.nome, "Intero") for locale in locali_interi
                )
            elif due_legami_scalari_calcolati(proc) or tre_legami_scalari_ricomposti(proc):
                locali_interi = list(proc.locali)
                locali_interi_correnti.update(
                    (locale.nome, indice) for indice, locale in enumerate(locali_interi)
                )
                tipi_locali_correnti.update((locale.nome, "Intero") for locale in locali_interi)
            elif tale.osservazione_fase_calcolata(proc) and proc.locali:
                locali_interi = list(proc.locali)
                locali_interi_correnti.update(
                    (locale.nome, indice)
                    for indice, locale in enumerate(locali_interi)
                )
                tipi_locali_correnti.update(
                    (locale.nome, "Intero") for locale in locali_interi
                )
            elif len(proc.locali) == 1:
                locale_vettore = proc.locali[0]
            elif len(proc.locali) in (2, 3) and all(
                locale.tipo == "Intero" for locale in proc.locali[:-1]
            ):
                locali_interi = list(proc.locali[:-1])
                locali_interi_correnti.update(
                    (locale.nome, indice) for indice, locale in enumerate(locali_interi)
                )
                tipi_locali_correnti.update((locale.nome, "Intero") for locale in locali_interi)
                locale_vettore = proc.locali[-1]
            else:
                raise ValueError("il nucleo ammette fino a due legami Intero e un prodotto locale binario")
            vettore_compatto = (
                locale_vettore is not None
                and locale_vettore.tipo == "Vettore"
                and isinstance(locale_vettore.inizializzatore, tale.Vettore)
                and 1 <= len(locale_vettore.inizializzatore.elementi) <= 3
                and isinstance(proc.corpo, tale.Chiamata)
            )
            vettore_posseduto = (
                locale_vettore is not None
                and locale_vettore.tipo == "Vettore"
                and isinstance(locale_vettore.inizializzatore, tale.Vettore)
                and len(locale_vettore.inizializzatore.elementi) == 4
                and isinstance(proc.corpo, (tale.Elemento, tale.Lunghezza, tale.Somma))
            )
            if locale_vettore is not None and not vettore_compatto and not vettore_posseduto and (
                locale_vettore.tipo != "Vettore"
                or not isinstance(locale_vettore.inizializzatore, tale.Vettore)
                or len(locale_vettore.inizializzatore.elementi) != 2
            ):
                raise ValueError("il nucleo ammette un solo prodotto locale binario")
            if locale_vettore is not None and len(locali_interi) == 2 and locali_interi[0].nome not in nomi_letti(
                locali_interi[1].inizializzatore
            ):
                raise ValueError("il secondo legame Intero deve dipendere dal primo")
            if vettore_compatto:
                indice_locale = len(locali_interi)
                locali_interi_correnti[locale_vettore.nome] = indice_locale
                tipi_locali_correnti[locale_vettore.nome] = "VettoreCompatto[Intero]"
            elif vettore_posseduto:
                indice_locale = len(locali_interi)
                locali_interi_correnti[locale_vettore.nome] = indice_locale
                tipi_locali_correnti[locale_vettore.nome] = "VettorePosseduto[Intero;4]"
            elif locale_vettore is not None:
                nomi_componenti = nomi_letti(locale_vettore.inizializzatore)
                if not {locale.nome for locale in locali_interi} <= nomi_componenti:
                    raise ValueError("le componenti del prodotto devono leggere tutti i legami Intero")
                prodotti_locali[locale_vettore.nome] = locale_vettore.inizializzatore
                nome_locale = locale_vettore.nome
                if accesso_locale(proc.corpo, nome_locale):
                    pass
                elif (
                    isinstance(proc.corpo, tale.Somma)
                    and accesso_locale(proc.corpo.sinistro, nome_locale)
                    and accesso_locale(proc.corpo.destro, nome_locale)
                    and {proc.corpo.sinistro.indice.valore, proc.corpo.destro.indice.valore} == {0, 1}
                ):
                    if locali_interi:
                        raise ValueError("il prodotto dipendente riusato è fuori dal profilo")
                    prodotti_condivisi.add(nome_locale)
                else:
                    raise ValueError("il prodotto locale richiede uno o due accessi statici nel profilo")
        if isinstance(proc.corpo, tale.Iterazione):
            raise ValueError("l'iterazione non appartiene al calcolo funzionale iniziale")
        if isinstance(proc.corpo, tale.Controllo):
            if proc.corpo.ramo_vero.locali or proc.corpo.ramo_falso.locali:
                raise ValueError("il nucleo iniziale non ammette legami locali nei rami")
            corpo = {
                "forma": "alternativa",
                "condizione": {
                    "forma": "uguaglianza",
                    "tipo": "Logico",
                    "operandi": [
                        espressione(proc.corpo.confronto_sinistro, proc.parametri, prodotti_locali, prodotti_condivisi),
                        espressione(proc.corpo.confronto_destro, proc.parametri, prodotti_locali, prodotti_condivisi),
                    ],
                },
                "quando_vero": espressione(proc.corpo.ramo_vero.risultato, proc.parametri, prodotti_locali, prodotti_condivisi),
                "quando_falso": espressione(proc.corpo.ramo_falso.risultato, proc.parametri, prodotti_locali, prodotti_condivisi),
                "tipo": firme[proc.nome][1],
            }
        else:
            assert proc.corpo is not None
            corpo = espressione(proc.corpo, proc.parametri, prodotti_locali, prodotti_condivisi)
            if prodotti_condivisi:
                inizializzatore = next(iter(prodotti_locali.values()))
                corpo = {
                    "forma": "legame", "tipo": firme[proc.nome][1], "indice": 0,
                    "inizializzatore": {
                        "forma": "prodotto", "tipo": "Prodotto[Intero,Intero]",
                        "componenti": [
                            espressione(inizializzatore.elementi[0], proc.parametri, prodotti_locali, set()),
                            espressione(inizializzatore.elementi[1], proc.parametri, prodotti_locali, set()),
                        ],
                    },
                    "corpo": corpo,
                }
            locali_da_avvolgere = list(locali_interi)
            if vettore_compatto or vettore_posseduto:
                locali_da_avvolgere.append(locale_vettore)
            for locale in reversed(locali_da_avvolgere):
                indice_locale = locali_da_avvolgere.index(locale)
                locali_interi_correnti.clear()
                locali_interi_correnti.update(
                    (precedente.nome, indice)
                    for indice, precedente in enumerate(locali_da_avvolgere[:indice_locale])
                )
                tipi_locali_correnti.clear()
                tipi_locali_correnti.update(
                    (precedente.nome, tipo_locale_centrale(precedente))
                    for precedente in locali_da_avvolgere[:indice_locale]
                )
                corpo = {
                    "forma": "legame", "tipo": firme[proc.nome][1],
                    "indice": indice_locale,
                    "inizializzatore": espressione(
                        locale.inizializzatore, proc.parametri, prodotti_locali, set()
                    ),
                    "corpo": corpo,
                }
        dichiarazioni.append({
            "forma": proc.categoria,
            "nome": proc.nome,
            "parametri": [
                {
                    "nome": p.nome,
                    "tipo": firme[proc.nome][0][indice],
                }
                for indice, p in enumerate(proc.parametri)
            ],
            "risultato": firme[proc.nome][1],
            "effetti": [],
            "corpo": corpo,
        })
    return {"formato": "TALE-0-semantica-v1", "modulo": {"dichiarazioni": dichiarazioni}}


@dataclass
class CostruttoreRI:
    proc: Any
    prossimo: int = 0
    prodotti_locali: dict[str, Any] | None = None
    locali_interi: dict[str, Any] | None = None
    vettori_locali: dict[str, Any] | None = None
    risultati: dict[str, str] | None = None
    parametri_prodotto: set[str] | None = None

    def nuovo(self) -> str:
        nome = f"%{self.prossimo}"
        self.prossimo += 1
        return nome

    def blocco(self, nome: str, radice: Any, terminale: dict[str, Any] | None = None) -> dict[str, Any]:
        istruzioni: list[dict[str, Any]] = []
        parametri: dict[str, str] = {}
        prodotti: dict[str, str] = {}
        valori_locali: dict[str, str] = {}

        def emetti(e: Any) -> str:
            if isinstance(e, tale.Letterale):
                destinazione = self.nuovo()
                istruzioni.append({"operazione": "costante", "destinazione": destinazione, "tipo": "Intero", "valore": e.valore})
                return destinazione
            if isinstance(e, tale.Vettore):
                if len(e.elementi) == 4:
                    destinazione = self.nuovo()
                    istruzioni.append({
                        "operazione": "inizializza_vettore_posseduto",
                        "destinazione": destinazione,
                        "tipo": "VettorePosseduto[Intero;4]",
                        "parola": parola_vettore_posseduto_sorgente(e),
                    })
                    return destinazione
                if not e.compatto and len(e.elementi) == 2:
                    sinistro = emetti(e.elementi[0])
                    destro = emetti(e.elementi[1])
                    destinazione = self.nuovo()
                    istruzioni.append({
                        "operazione": "forma_prodotto",
                        "destinazione": destinazione,
                        "tipo": "Prodotto[Intero,Intero]",
                        "operandi": [sinistro, destro],
                    })
                    return destinazione
                destinazione = self.nuovo()
                istruzioni.append({
                    "operazione": "costante_vettore_compatto",
                    "destinazione": destinazione,
                    "tipo": "VettoreCompatto[Intero]",
                    "descrittore": descrittore_vettore_sorgente(e),
                })
                return destinazione
            if isinstance(e, tale.Nome):
                if e.nome in valori_locali:
                    return valori_locali[e.nome]
                if e.nome not in parametri:
                    indice = [p.nome for p in self.proc.parametri].index(e.nome)
                    destinazione = self.nuovo()
                    tipo_parametro = (
                        "Somma[Intero,Intero]"
                        if self.proc.parametri[indice].tipo == "RisultatoIntero"
                        else "Prodotto[Intero,Intero]"
                        if e.nome in (self.parametri_prodotto or set())
                        else "VettoreCompatto[Intero]"
                        if self.proc.parametri[indice].tipo == "Vettore"
                        else self.proc.parametri[indice].tipo
                    )
                    istruzioni.append({"operazione": "parametro", "destinazione": destinazione, "tipo": tipo_parametro, "indice": indice})
                    parametri[e.nome] = destinazione
                return parametri[e.nome]
            if isinstance(e, (tale.Somma, tale.Sottrazione, tale.Prodotto)):
                sinistro, destro = emetti(e.sinistro), emetti(e.destro)
                destinazione = self.nuovo()
                istruzioni.append({
                    "operazione": (
                        "somma" if isinstance(e, tale.Somma)
                        else "sottrai" if isinstance(e, tale.Sottrazione)
                        else "moltiplica"
                    ),
                    "destinazione": destinazione,
                    "tipo": "Intero",
                    "operandi": [sinistro, destro],
                })
                return destinazione
            if isinstance(e, tale.Elemento) and isinstance(e.struttura, tale.Nome) and (
                any(
                    parametro.nome == e.struttura.nome
                    and parametro.tipo == "Vettore"
                    and parametro.nome not in (self.parametri_prodotto or set())
                    for parametro in self.proc.parametri
                )
                or e.struttura.nome in (self.vettori_locali or {})
            ):
                if not isinstance(e.ripiego, tale.Letterale) or not 0 <= e.ripiego.valore <= 0xFFFF:
                    raise ValueError("l'accesso vettoriale RIG1 richiede un ripiego letterale u16")
                vettore = emetti(e.struttura)
                indice = emetti(e.indice)
                destinazione = self.nuovo()
                posseduto = (
                    e.struttura.nome in (self.vettori_locali or {})
                    and len(self.vettori_locali[e.struttura.nome].elementi) == 4
                )
                accesso = {
                    "operazione": (
                        "elemento_vettore_posseduto_totalizzato"
                        if posseduto else "elemento_vettore_totalizzato"
                    ),
                    "destinazione": destinazione,
                    "tipo": "Intero",
                    "indice": indice,
                    "ripiego": e.ripiego.valore,
                }
                accesso["proprietario" if posseduto else "vettore"] = vettore
                istruzioni.append(accesso)
                return destinazione
            if isinstance(e, tale.Elemento) and isinstance(e.struttura, tale.Vettore):
                if (
                    not e.struttura.compatto
                    or not isinstance(e.ripiego, tale.Letterale)
                    or not 0 <= e.ripiego.valore <= 0xFFFF
                ):
                    raise ValueError("l'accesso incorporato RIG1 richiede un vettore compatto e un ripiego u16")
                vettore = emetti(e.struttura)
                indice = emetti(e.indice)
                destinazione = self.nuovo()
                istruzioni.append({
                    "operazione": "elemento_vettore_totalizzato",
                    "destinazione": destinazione,
                    "tipo": "Intero",
                    "vettore": vettore,
                    "indice": indice,
                    "ripiego": e.ripiego.valore,
                })
                return destinazione
            if isinstance(e, tale.Lunghezza) and isinstance(e.struttura, tale.Nome):
                inizializzatore = (self.vettori_locali or {}).get(e.struttura.nome)
                if not isinstance(inizializzatore, tale.Vettore) or len(inizializzatore.elementi) != 4:
                    raise ValueError("la lunghezza RIG1 candidata richiede il vettore posseduto")
                destinazione = self.nuovo()
                istruzioni.append({
                    "operazione": "costante", "destinazione": destinazione,
                    "tipo": "Intero", "valore": 4,
                })
                return destinazione
            if isinstance(e, tale.Elemento) and (
                isinstance(e.struttura, tale.Coppia)
                or (
                    isinstance(e.struttura, tale.Nome)
                    and self.prodotti_locali is not None
                    and e.struttura.nome in self.prodotti_locali
                )
                or (
                    isinstance(e.struttura, tale.Nome)
                    and e.struttura.nome in (self.parametri_prodotto or set())
                )
            ):
                if not isinstance(e.indice, tale.Letterale) or e.indice.valore not in (0, 1):
                    raise ValueError("il prodotto RIG1 richiede un indice letterale 0 o 1")
                if not isinstance(e.ripiego, tale.Letterale):
                    raise ValueError("il prodotto RIG1 richiede un ripiego letterale")
                struttura = (
                    e.struttura
                    if isinstance(e.struttura, tale.Coppia)
                    else (self.prodotti_locali or {}).get(e.struttura.nome)
                )
                nome_locale = e.struttura.nome if isinstance(e.struttura, tale.Nome) else None
                prodotto = (
                    emetti(e.struttura)
                    if nome_locale in (self.parametri_prodotto or set())
                    else prodotti.get(nome_locale)
                    if nome_locale is not None
                    else None
                )
                if prodotto is None:
                    if isinstance(struttura, tale.Vettore):
                        sinistro = emetti(struttura.elementi[0])
                        destro = emetti(struttura.elementi[1])
                    else:
                        sinistro = emetti(struttura.primo)
                        destro = emetti(struttura.secondo)
                    prodotto = self.nuovo()
                    istruzioni.append({
                        "operazione": "forma_prodotto",
                        "destinazione": prodotto,
                        "tipo": "Prodotto[Intero,Intero]",
                        "operandi": [sinistro, destro],
                    })
                    if nome_locale is not None:
                        prodotti[nome_locale] = prodotto
                destinazione = self.nuovo()
                istruzioni.append({
                    "operazione": "componente_prodotto",
                    "destinazione": destinazione,
                    "tipo": "Intero",
                    "operando": prodotto,
                    "indice": e.indice.valore,
                })
                return destinazione
            if isinstance(e, tale.Risultato):
                contenuto = emetti(e.contenuto)
                destinazione = self.nuovo()
                istruzioni.append({
                    "operazione": "inietta_somma",
                    "destinazione": destinazione,
                    "tipo": "Somma[Intero,Intero]",
                    "lato": 0 if e.variante == "successo" else 1,
                    "operando": contenuto,
                })
                return destinazione
            if isinstance(e, tale.Chiamata):
                argomenti = [emetti(a) for a in e.argomenti]
                destinazione = self.nuovo()
                tipo = (self.risultati or {}).get(e.nome, "Intero")
                istruzioni.append({"operazione": "chiama", "destinazione": destinazione, "tipo": tipo, "procedura": e.nome, "argomenti": argomenti})
                return destinazione
            raise ValueError(f"forma non abbassabile: {type(e).__name__}")

        for nome_locale, inizializzatore in (self.locali_interi or {}).items():
            valori_locali[nome_locale] = emetti(inizializzatore)
        for nome_locale, inizializzatore in (self.vettori_locali or {}).items():
            valori_locali[nome_locale] = emetti(inizializzatore)
        valore = emetti(radice)
        if terminale is None:
            istruzioni.append({"operazione": "restituisci", "valore": valore})
        else:
            termine = dict(terminale)
            if termine["operazione"] == "salta_se":
                termine["condizione"] = valore
            elif termine["operazione"] == "salta_con":
                termine["argomenti"] = [valore]
            elif termine["operazione"] == "salta_somma":
                termine["valore"] = valore
            else:
                raise ValueError("terminale parametrico sconosciuto")
            istruzioni.append(termine)
        return {"nome": nome, "istruzioni": istruzioni}


def abbassa_ri(procedure: tuple[Any, ...]) -> dict[str, Any]:
    risultato: list[dict[str, Any]] = []
    fasi_strutturate = {
        proc.nome for proc in procedure if tale.fase_strutturata_calcolata(proc)
    }
    coordinatrici_strutturate = {
        proc.nome
        for proc in procedure
        if tale.verifiche_con_osservazioni_calcolate(proc)
        and len(proc.parametri) == 1
        and proc.parametri[0].tipo == "Vettore"
    }
    tipi_risultato = {
        proc.nome: (
            "Prodotto[Intero,Intero]"
            if proc.nome in fasi_strutturate
            else "Somma[Intero,Intero]"
            if proc.tipo_risultato == "RisultatoIntero"
            else proc.tipo_risultato
        )
        for proc in procedure
    }
    for proc in procedure:
        if isinstance(proc.corpo, tale.Iterazione):
            raise ValueError("costrutto fuori dalla RI generale iniziale")
        prodotti_locali: dict[str, Any] = {}
        locali_interi: dict[str, Any] = {}
        vettori_locali: dict[str, Any] = {}
        locale_vettore: Any | None = None
        if proc.locali:
            if (
                legame_scalare_composto_riusato(proc)
                or ripiego_locale_calcolato_parametro_risultato(proc)
            ):
                locali_interi[proc.locali[0].nome] = proc.locali[0].inizializzatore
            elif (
                due_legami_ripiego_calcolato_parametro_risultato(proc)
                or due_calcoli_ripiego_parametro_risultato(proc)
                or riuso_locale_ripiego_parametro_risultato(proc)
                or riuso_locale_blocchi_dominati_parametro_risultato(proc)
                or unione_locale_post_ramo_parametro_risultato(proc)
                or riuso_locale_continuazione_unione_parametro_risultato(proc)
                or due_componenti_unione_parametro_risultato(proc)
            ):
                locali_interi.update(
                    (locale.nome, locale.inizializzatore) for locale in proc.locali
                )
            elif due_legami_scalari_calcolati(proc) or tre_legami_scalari_ricomposti(proc):
                locali_interi.update(
                    (locale.nome, locale.inizializzatore) for locale in proc.locali
                )
            elif (
                (len(proc.locali) == 1 and proc.locali[0].tipo == "RisultatoIntero")
                or due_risultati_locali_composti(proc)
                or passaggio_due_risultati_locali_composti(proc)
                or passaggio_due_risultati_composti_con_ripiego(proc)
                or passaggio_verifiche_parametriche_risultati_inoltrati(proc)
                or passaggio_verifiche_fase_risultati_inoltrati(proc)
                or tale.verifiche_con_osservazioni_calcolate(proc)
                or (
                    proc.nome == "principale"
                    and len(proc.locali) == 2
                    and all(
                        locale.tipo == "RisultatoIntero"
                        for locale in proc.locali
                    )
                )
            ):
                locali_interi.update(
                    (locale.nome, locale.inizializzatore) for locale in proc.locali
                )
            elif tale.osservazione_fase_calcolata(proc) and proc.locali:
                locali_interi.update(
                    (locale.nome, locale.inizializzatore) for locale in proc.locali
                )
            elif len(proc.locali) == 1:
                locale_vettore = proc.locali[0]
            elif len(proc.locali) in (2, 3) and all(
                locale.tipo == "Intero" for locale in proc.locali[:-1]
            ):
                locali_interi.update(
                    (locale.nome, locale.inizializzatore) for locale in proc.locali[:-1]
                )
                locale_vettore = proc.locali[-1]
            else:
                raise ValueError("la RI ammette fino a due legami Intero e un prodotto locale binario")
            vettore_compatto = (
                locale_vettore is not None
                and locale_vettore.tipo == "Vettore"
                and isinstance(locale_vettore.inizializzatore, tale.Vettore)
                and 1 <= len(locale_vettore.inizializzatore.elementi) <= 3
                and isinstance(proc.corpo, tale.Chiamata)
            )
            vettore_posseduto = (
                locale_vettore is not None
                and locale_vettore.tipo == "Vettore"
                and isinstance(locale_vettore.inizializzatore, tale.Vettore)
                and len(locale_vettore.inizializzatore.elementi) == 4
                and isinstance(proc.corpo, (tale.Elemento, tale.Lunghezza, tale.Somma))
            )
            if locale_vettore is not None and not vettore_compatto and not vettore_posseduto and (
                locale_vettore.tipo != "Vettore"
                or not isinstance(locale_vettore.inizializzatore, tale.Vettore)
                or len(locale_vettore.inizializzatore.elementi) != 2
            ):
                raise ValueError("la RI ammette un solo prodotto locale binario")
            nomi_interi = list(locali_interi)
            if locale_vettore is not None and len(nomi_interi) == 2 and nomi_interi[0] not in nomi_letti(
                locali_interi[nomi_interi[1]]
            ):
                raise ValueError("il secondo legame Intero deve dipendere dal primo")
            if vettore_compatto or vettore_posseduto:
                vettori_locali[locale_vettore.nome] = locale_vettore.inizializzatore
            elif locale_vettore is not None:
                if not set(nomi_interi) <= nomi_letti(locale_vettore.inizializzatore):
                    raise ValueError("le componenti del prodotto devono leggere tutti i legami Intero")
                prodotti_locali[locale_vettore.nome] = locale_vettore.inizializzatore
                nome_locale = locale_vettore.nome
                accesso = lambda e: (
                    isinstance(e, tale.Elemento)
                    and isinstance(e.struttura, tale.Nome)
                    and e.struttura.nome == nome_locale
                    and isinstance(e.indice, tale.Letterale)
                    and e.indice.valore in (0, 1)
                    and isinstance(e.ripiego, tale.Letterale)
                )
                if accesso(proc.corpo):
                    pass
                elif not (
                    isinstance(proc.corpo, tale.Somma)
                    and accesso(proc.corpo.sinistro)
                    and accesso(proc.corpo.destro)
                    and {proc.corpo.sinistro.indice.valore, proc.corpo.destro.indice.valore} == {0, 1}
                ):
                    raise ValueError("il prodotto locale richiede uno o due accessi statici nel profilo")
                elif locali_interi:
                    raise ValueError("il prodotto dipendente riusato è fuori dal profilo")
        costruttore = CostruttoreRI(
            proc, prodotti_locali=prodotti_locali, locali_interi=locali_interi,
            vettori_locali=vettori_locali,
            risultati=tipi_risultato,
            parametri_prodotto=(
                {proc.parametri[0].nome}
                if proc.nome in coordinatrici_strutturate
                else set()
            ),
        )
        blocchi: list[dict[str, Any]] = []
        if tale.politica_tre_risultati(proc):
            primo, secondo, terzo = proc.parametri
            blocchi.append(costruttore.blocco(
                "ingresso",
                tale.Nome(primo.nome, primo.token),
                {
                    "operazione": "salta_somma",
                    "sinistra": "successo_iniziale",
                    "destra": "errore_iniziale",
                },
            ))
            contenuto_iniziale = costruttore.nuovo()
            blocchi.append({"nome": "successo_iniziale", "istruzioni": [
                {
                    "operazione": "parametro_blocco",
                    "destinazione": contenuto_iniziale,
                    "tipo": "Intero", "indice": 0,
                },
                {"operazione": "restituisci", "valore": contenuto_iniziale},
            ]})
            codice_iniziale = costruttore.nuovo()
            valore_secondo = costruttore.nuovo()
            blocchi.append({"nome": "errore_iniziale", "istruzioni": [
                {
                    "operazione": "parametro_blocco",
                    "destinazione": codice_iniziale,
                    "tipo": "Intero", "indice": 0,
                },
                {
                    "operazione": "parametro", "destinazione": valore_secondo,
                    "tipo": "Somma[Intero,Intero]", "indice": 1,
                },
                {
                    "operazione": "salta_somma", "valore": valore_secondo,
                    "sinistra": "successo_secondario",
                    "destra": "errore_secondario",
                },
            ]})
            contenuto_secondario = costruttore.nuovo()
            blocchi.append({"nome": "successo_secondario", "istruzioni": [
                {
                    "operazione": "parametro_blocco",
                    "destinazione": contenuto_secondario,
                    "tipo": "Intero", "indice": 0,
                },
                {"operazione": "restituisci", "valore": contenuto_secondario},
            ]})
            codice_secondario = costruttore.nuovo()
            valore_terzo = costruttore.nuovo()
            blocchi.append({"nome": "errore_secondario", "istruzioni": [
                {
                    "operazione": "parametro_blocco",
                    "destinazione": codice_secondario,
                    "tipo": "Intero", "indice": 0,
                },
                {
                    "operazione": "parametro", "destinazione": valore_terzo,
                    "tipo": "Somma[Intero,Intero]", "indice": 2,
                },
                {
                    "operazione": "salta_somma", "valore": valore_terzo,
                    "sinistra": "successo_terziario",
                    "destra": "errore_terziario",
                },
            ]})
            contenuto_terziario = costruttore.nuovo()
            blocchi.append({"nome": "successo_terziario", "istruzioni": [
                {
                    "operazione": "parametro_blocco",
                    "destinazione": contenuto_terziario,
                    "tipo": "Intero", "indice": 0,
                },
                {"operazione": "restituisci", "valore": contenuto_terziario},
            ]})
            codice_terziario = costruttore.nuovo()
            ripiego = costruttore.nuovo()
            blocchi.append({"nome": "errore_terziario", "istruzioni": [
                {
                    "operazione": "parametro_blocco",
                    "destinazione": codice_terziario,
                    "tipo": "Intero", "indice": 0,
                },
                {
                    "operazione": "costante", "destinazione": ripiego,
                    "tipo": "Intero", "valore": 1,
                },
                {"operazione": "restituisci", "valore": ripiego},
            ]})
        elif (
            inoltro_due_risultati_composti(proc)
            or inoltro_due_risultati_composti_con_ripiego(proc)
            or consumatore_osservazioni_con_ripiego(proc)
        ):
            primo, secondo = proc.parametri[:2]
            blocco_ingresso = costruttore.blocco(
                "ingresso",
                tale.Nome(primo.nome, primo.token),
                {
                    "operazione": "salta_somma",
                    "sinistra": "successo_iniziale",
                    "destra": "errore_iniziale",
                },
            )
            blocchi.append(blocco_ingresso)
            contenuto_iniziale = costruttore.nuovo()
            blocchi.append({"nome": "successo_iniziale", "istruzioni": [
                {
                    "operazione": "parametro_blocco",
                    "destinazione": contenuto_iniziale,
                    "tipo": "Intero", "indice": 0,
                },
                {"operazione": "restituisci", "valore": contenuto_iniziale},
            ]})
            codice_iniziale = costruttore.nuovo()
            valore_secondo = costruttore.nuovo()
            blocchi.append({"nome": "errore_iniziale", "istruzioni": [
                {
                    "operazione": "parametro_blocco",
                    "destinazione": codice_iniziale,
                    "tipo": "Intero", "indice": 0,
                },
                {
                    "operazione": "parametro",
                    "destinazione": valore_secondo,
                    "tipo": "Somma[Intero,Intero]", "indice": 1,
                },
                {
                    "operazione": "salta_somma", "valore": valore_secondo,
                    "sinistra": "successo_alternativo",
                    "destra": "errore_alternativo",
                },
            ]})
            contenuto_alternativo = costruttore.nuovo()
            blocchi.append({"nome": "successo_alternativo", "istruzioni": [
                {
                    "operazione": "parametro_blocco",
                    "destinazione": contenuto_alternativo,
                    "tipo": "Intero", "indice": 0,
                },
                {"operazione": "restituisci", "valore": contenuto_alternativo},
            ]})
            codice_alternativo = costruttore.nuovo()
            ripiego = costruttore.nuovo()
            assert isinstance(proc.corpo, tale.Recupero)
            assert isinstance(proc.corpo.ripiego, tale.Recupero)
            ripiego_parametrico = (
                inoltro_due_risultati_composti_con_ripiego(proc)
                or consumatore_osservazioni_con_ripiego(proc)
            )
            blocchi.append({"nome": "errore_alternativo", "istruzioni": [
                {
                    "operazione": "parametro_blocco",
                    "destinazione": codice_alternativo,
                    "tipo": "Intero", "indice": 0,
                },
                ({
                    "operazione": "parametro", "destinazione": ripiego,
                    "tipo": "Intero", "indice": 2,
                } if ripiego_parametrico else {
                    "operazione": "costante", "destinazione": ripiego,
                    "tipo": "Intero", "valore": proc.corpo.ripiego.ripiego.valore,
                }),
                {"operazione": "restituisci", "valore": ripiego},
            ]})
        elif due_risultati_locali_composti(proc):
            primo, secondo = proc.locali
            blocco_ingresso = costruttore.blocco(
                "ingresso",
                tale.Nome(primo.nome, primo.token),
                {
                    "operazione": "salta_somma",
                    "sinistra": "successo_iniziale",
                    "destra": "errore_iniziale",
                },
            )
            blocchi.append(blocco_ingresso)
            valore_secondo = blocco_ingresso["istruzioni"][1]["destinazione"]
            contenuto_iniziale = costruttore.nuovo()
            blocchi.append({"nome": "successo_iniziale", "istruzioni": [
                {
                    "operazione": "parametro_blocco",
                    "destinazione": contenuto_iniziale,
                    "tipo": "Intero", "indice": 0,
                },
                {"operazione": "restituisci", "valore": contenuto_iniziale},
            ]})
            codice_iniziale = costruttore.nuovo()
            blocchi.append({"nome": "errore_iniziale", "istruzioni": [
                {
                    "operazione": "parametro_blocco",
                    "destinazione": codice_iniziale,
                    "tipo": "Intero", "indice": 0,
                },
                {
                    "operazione": "salta_somma", "valore": valore_secondo,
                    "sinistra": "successo_alternativo",
                    "destra": "errore_alternativo",
                },
            ]})
            contenuto_alternativo = costruttore.nuovo()
            blocchi.append({"nome": "successo_alternativo", "istruzioni": [
                {
                    "operazione": "parametro_blocco",
                    "destinazione": contenuto_alternativo,
                    "tipo": "Intero", "indice": 0,
                },
                {"operazione": "restituisci", "valore": contenuto_alternativo},
            ]})
            codice_alternativo = costruttore.nuovo()
            ripiego = costruttore.nuovo()
            assert isinstance(proc.corpo, tale.Recupero)
            assert isinstance(proc.corpo.ripiego, tale.Recupero)
            assert isinstance(proc.corpo.ripiego.ripiego, tale.Letterale)
            blocchi.append({"nome": "errore_alternativo", "istruzioni": [
                {
                    "operazione": "parametro_blocco",
                    "destinazione": codice_alternativo,
                    "tipo": "Intero", "indice": 0,
                },
                {
                    "operazione": "costante", "destinazione": ripiego,
                    "tipo": "Intero", "valore": proc.corpo.ripiego.ripiego.valore,
                },
                {"operazione": "restituisci", "valore": ripiego},
            ]})
        elif risultato_composto_attraverso_unione(proc):
            assert isinstance(proc.corpo, tale.Recupero)
            selezione = proc.corpo.risultato
            assert isinstance(selezione, tale.Selezione)
            fallback = proc.corpo.ripiego
            assert isinstance(fallback, tale.Letterale)
            sinistro = costruttore.nuovo()
            destro = costruttore.nuovo()
            condizione = costruttore.nuovo()
            blocchi.append({"nome": "ingresso", "istruzioni": [
                {
                    "operazione": "costante", "destinazione": sinistro,
                    "tipo": "Intero", "valore": selezione.confronto_sinistro.valore,
                },
                {
                    "operazione": "costante", "destinazione": destro,
                    "tipo": "Intero", "valore": selezione.confronto_destro.valore,
                },
                {
                    "operazione": "confronta_uguale", "destinazione": condizione,
                    "tipo": "Logico", "operandi": [sinistro, destro],
                },
                {
                    "operazione": "salta_se", "condizione": condizione,
                    "vero": "caso_successo", "falso": "caso_inoltra",
                },
            ]})
            blocchi.append(costruttore.blocco(
                "caso_inoltra", selezione.valore_falso,
                {"operazione": "salta_con", "blocco": "unione"},
            ))
            blocchi.append(costruttore.blocco(
                "caso_successo", selezione.valore_vero,
                {"operazione": "salta_con", "blocco": "unione"},
            ))
            parametro_unione = costruttore.nuovo()
            blocchi.append({"nome": "unione", "istruzioni": [
                {
                    "operazione": "parametro_blocco",
                    "destinazione": parametro_unione,
                    "tipo": "Somma[Intero,Intero]", "indice": 0,
                },
                {
                    "operazione": "salta_somma", "valore": parametro_unione,
                    "sinistra": "successo", "destra": "errore",
                },
            ]})
            contenuto_successo = costruttore.nuovo()
            blocchi.append({"nome": "successo", "istruzioni": [
                {
                    "operazione": "parametro_blocco",
                    "destinazione": contenuto_successo,
                    "tipo": "Intero", "indice": 0,
                },
                {"operazione": "restituisci", "valore": contenuto_successo},
            ]})
            contenuto_errore = costruttore.nuovo()
            blocchi.append({"nome": "errore", "istruzioni": [
                {
                    "operazione": "parametro_blocco",
                    "destinazione": contenuto_errore,
                    "tipo": "Intero", "indice": 0,
                },
                {"operazione": "restituisci", "valore": sinistro},
            ]})
        elif isinstance(proc.corpo, tale.Recupero):
            operando_diretto = isinstance(proc.corpo.risultato, tale.Chiamata)
            operando_locale = (
                isinstance(proc.corpo.risultato, tale.Nome)
                and proc.corpo.risultato.nome in locali_interi
                and any(
                    locale.nome == proc.corpo.risultato.nome and locale.tipo == "RisultatoIntero"
                    for locale in proc.locali
                )
            )
            operando_parametro = (
                isinstance(proc.corpo.risultato, tale.Nome)
                and any(
                    parametro.nome == proc.corpo.risultato.nome
                    and parametro.tipo == "RisultatoIntero"
                    for parametro in proc.parametri
                )
            )
            ripiego_parametro = (
                isinstance(proc.corpo.ripiego, tale.Nome)
                and any(
                    parametro.nome == proc.corpo.ripiego.nome
                    and parametro.tipo == "Intero"
                    for parametro in proc.parametri
                )
            )
            ripiego_calcolato = (
                isinstance(proc.corpo.ripiego, tale.Somma)
                and isinstance(proc.corpo.ripiego.sinistro, tale.Nome)
                and isinstance(proc.corpo.ripiego.destro, tale.Nome)
                and [p.nome for p in proc.parametri[1:]]
                == [proc.corpo.ripiego.sinistro.nome, proc.corpo.ripiego.destro.nome]
                and all(p.tipo == "Intero" for p in proc.parametri[1:])
                and len(proc.parametri) == 3
            )
            ripiego_locale_calcolato = (
                ripiego_locale_calcolato_parametro_risultato(proc)
                and isinstance(proc.corpo.ripiego, tale.Nome)
            )
            ripiego_due_legami = (
                due_legami_ripiego_calcolato_parametro_risultato(proc)
                and isinstance(proc.corpo.ripiego, tale.Nome)
            )
            ripiego_due_calcoli = (
                due_calcoli_ripiego_parametro_risultato(proc)
                and isinstance(proc.corpo.ripiego, tale.Nome)
            )
            ripiego_riuso_locale = (
                riuso_locale_ripiego_parametro_risultato(proc)
                and isinstance(proc.corpo.ripiego, tale.Nome)
            )
            ripiego_blocchi_dominati = (
                riuso_locale_blocchi_dominati_parametro_risultato(proc)
                and isinstance(proc.corpo.ripiego, tale.Nome)
            )
            ripiego_unione_post_ramo = (
                unione_locale_post_ramo_parametro_risultato(proc)
                and isinstance(proc.corpo.ripiego, tale.Nome)
            )
            ripiego_riuso_post_unione = (
                riuso_locale_continuazione_unione_parametro_risultato(proc)
                and isinstance(proc.corpo.ripiego, tale.Nome)
            )
            ripiego_due_parametri_unione = (
                due_componenti_unione_parametro_risultato(proc)
                and isinstance(proc.corpo.ripiego, tale.Nome)
            )
            if not (operando_diretto or operando_locale or operando_parametro) or not (
                isinstance(proc.corpo.ripiego, tale.Letterale)
                or ripiego_parametro
                or ripiego_calcolato
                or ripiego_locale_calcolato
                or ripiego_due_legami
                or ripiego_due_calcoli
                or ripiego_riuso_locale
                or ripiego_blocchi_dominati
                or ripiego_unione_post_ramo
                or ripiego_riuso_post_unione
                or ripiego_due_parametri_unione
            ):
                raise ValueError("recupera richiede un risultato ammesso e un ripiego letterale, parametro, somma o catena locale calcolata nel profilo RI")
            if (
                ripiego_locale_calcolato
                or ripiego_due_legami
                or ripiego_due_calcoli
                or ripiego_riuso_locale
                or ripiego_blocchi_dominati
                or ripiego_unione_post_ramo
                or ripiego_riuso_post_unione
                or ripiego_due_parametri_unione
            ):
                # Il legame è puro e monouso nel solo ramo d'errore: la RI lo
                # elimina e ne abbassa l'inizializzatore nel blocco dominato.
                costruttore.locali_interi = {}
            blocco_ingresso = costruttore.blocco("ingresso", proc.corpo.risultato, {
                "operazione": "salta_somma", "sinistra": "successo", "destra": "errore",
            })
            blocchi.append(blocco_ingresso)
            contenuto_successo = costruttore.nuovo()
            blocchi.append({"nome": "successo", "istruzioni": [
                {"operazione": "parametro_blocco", "destinazione": contenuto_successo, "tipo": "Intero", "indice": 0},
                {"operazione": "restituisci", "valore": contenuto_successo},
            ]})
            codice_errore = costruttore.nuovo()
            if isinstance(proc.corpo.ripiego, tale.Letterale):
                ripiego = costruttore.nuovo()
                blocchi.append({"nome": "errore", "istruzioni": [
                    {"operazione": "parametro_blocco", "destinazione": codice_errore, "tipo": "Intero", "indice": 0},
                    {"operazione": "costante", "destinazione": ripiego, "tipo": "Intero", "valore": proc.corpo.ripiego.valore},
                    {"operazione": "restituisci", "valore": ripiego},
                ]})
            elif ripiego_parametro:
                assert isinstance(proc.corpo.ripiego, tale.Nome)
                indice_ripiego = [p.nome for p in proc.parametri].index(proc.corpo.ripiego.nome)
                ripiego = costruttore.nuovo()
                blocchi.append({"nome": "errore", "istruzioni": [
                    {"operazione": "parametro_blocco", "destinazione": codice_errore, "tipo": "Intero", "indice": 0},
                    {"operazione": "parametro", "destinazione": ripiego, "tipo": "Intero", "indice": indice_ripiego},
                    {"operazione": "restituisci", "valore": ripiego},
                ]})
            elif ripiego_calcolato:
                assert ripiego_calcolato
                blocco_errore = costruttore.blocco("errore", proc.corpo.ripiego)
                blocco_errore["istruzioni"].insert(0, {
                    "operazione": "parametro_blocco",
                    "destinazione": codice_errore,
                    "tipo": "Intero",
                    "indice": 0,
                })
                blocchi.append(blocco_errore)
            elif ripiego_locale_calcolato:
                assert ripiego_locale_calcolato
                blocco_errore = costruttore.blocco(
                    "errore", proc.locali[0].inizializzatore
                )
                blocco_errore["istruzioni"].insert(0, {
                    "operazione": "parametro_blocco",
                    "destinazione": codice_errore,
                    "tipo": "Intero",
                    "indice": 0,
                })
                blocchi.append(blocco_errore)
            elif ripiego_due_parametri_unione:
                selezione = proc.locali[0].inizializzatore
                assert isinstance(selezione, tale.Selezione)
                parametro_base = costruttore.nuovo()
                parametro_incremento = costruttore.nuovo()
                condizione = costruttore.nuovo()
                blocchi.append({"nome": "errore", "istruzioni": [
                    {
                        "operazione": "parametro_blocco",
                        "destinazione": codice_errore,
                        "tipo": "Intero",
                        "indice": 0,
                    },
                    {
                        "operazione": "parametro",
                        "destinazione": parametro_base,
                        "tipo": "Intero",
                        "indice": 1,
                    },
                    {
                        "operazione": "parametro",
                        "destinazione": parametro_incremento,
                        "tipo": "Intero",
                        "indice": 2,
                    },
                    {
                        "operazione": "confronta_uguale",
                        "destinazione": condizione,
                        "tipo": "Logico",
                        "operandi": [parametro_incremento, parametro_base],
                    },
                    {
                        "operazione": "salta_se",
                        "condizione": condizione,
                        "vero": "ripiego_vero",
                        "falso": "ripiego_falso",
                    },
                ]})
                blocchi.append({"nome": "ripiego_vero", "istruzioni": [{
                    "operazione": "salta_con",
                    "blocco": "unione",
                    "argomenti": [parametro_base, parametro_incremento],
                }]})
                valore_falso = costruttore.nuovo()
                blocchi.append({"nome": "ripiego_falso", "istruzioni": [
                    {
                        "operazione": "somma",
                        "destinazione": valore_falso,
                        "tipo": "Intero",
                        "operandi": [parametro_base, parametro_incremento],
                    },
                    {
                        "operazione": "salta_con",
                        "blocco": "unione",
                        "argomenti": [valore_falso, parametro_base],
                    },
                ]})
                parametro_scelto = costruttore.nuovo()
                parametro_passo = costruttore.nuovo()
                valore_ripiego = costruttore.nuovo()
                valore_totale = costruttore.nuovo()
                blocchi.append({"nome": "unione", "istruzioni": [
                    {
                        "operazione": "parametro_blocco",
                        "destinazione": parametro_scelto,
                        "tipo": "Intero",
                        "indice": 0,
                    },
                    {
                        "operazione": "parametro_blocco",
                        "destinazione": parametro_passo,
                        "tipo": "Intero",
                        "indice": 1,
                    },
                    {
                        "operazione": "somma",
                        "destinazione": valore_ripiego,
                        "tipo": "Intero",
                        "operandi": [parametro_scelto, parametro_passo],
                    },
                    {
                        "operazione": "somma",
                        "destinazione": valore_totale,
                        "tipo": "Intero",
                        "operandi": [parametro_scelto, valore_ripiego],
                    },
                    {"operazione": "restituisci", "valore": valore_totale},
                ]})
            elif (
                ripiego_blocchi_dominati
                or ripiego_unione_post_ramo
                or ripiego_riuso_post_unione
            ):
                selezione = proc.locali[1].inizializzatore
                assert isinstance(selezione, tale.Selezione)

                parametro_base = costruttore.nuovo()
                parametro_incremento = costruttore.nuovo()
                valore_parziale = costruttore.nuovo()
                istruzioni_errore = [
                    {
                        "operazione": "parametro_blocco",
                        "destinazione": codice_errore,
                        "tipo": "Intero",
                        "indice": 0,
                    },
                    {
                        "operazione": "parametro",
                        "destinazione": parametro_base,
                        "tipo": "Intero",
                        "indice": 1,
                    },
                    {
                        "operazione": "parametro",
                        "destinazione": parametro_incremento,
                        "tipo": "Intero",
                        "indice": 2,
                    },
                    {
                        "operazione": "somma",
                        "destinazione": valore_parziale,
                        "tipo": "Intero",
                        "operandi": [parametro_base, parametro_incremento],
                    },
                ]
                if ripiego_blocchi_dominati:
                    assert isinstance(selezione.confronto_destro, tale.Letterale)
                    valore_confronto = costruttore.nuovo()
                    istruzioni_errore.append({
                        "operazione": "costante",
                        "destinazione": valore_confronto,
                        "tipo": "Intero",
                        "valore": selezione.confronto_destro.valore,
                    })
                else:
                    valore_confronto = parametro_base
                condizione = costruttore.nuovo()
                istruzioni_errore.extend([
                    {
                        "operazione": "confronta_uguale",
                        "destinazione": condizione,
                        "tipo": "Logico",
                        "operandi": [parametro_incremento, valore_confronto],
                    },
                    {
                        "operazione": "salta_se",
                        "condizione": condizione,
                        "vero": "ripiego_vero",
                        "falso": "ripiego_falso",
                    },
                ])
                blocchi.append({"nome": "errore", "istruzioni": istruzioni_errore})
                valore_vero = costruttore.nuovo()
                istruzioni_vero = [
                    {
                        "operazione": "somma",
                        "destinazione": valore_vero,
                        "tipo": "Intero",
                        "operandi": [valore_parziale, parametro_incremento],
                    },
                ]
                argomenti_vero = [valore_vero]
                istruzioni_vero.append(
                    {
                        "operazione": "salta_con",
                        "blocco": "unione",
                        "argomenti": argomenti_vero,
                    }
                    if (
                        ripiego_unione_post_ramo
                        or ripiego_riuso_post_unione
                    )
                    else {"operazione": "restituisci", "valore": valore_vero}
                )
                blocchi.append({
                    "nome": "ripiego_vero",
                    "istruzioni": istruzioni_vero,
                })
                if ripiego_riuso_post_unione:
                    blocchi.append({"nome": "ripiego_falso", "istruzioni": [
                        {
                            "operazione": "salta_con",
                            "blocco": "unione",
                            "argomenti": [valore_parziale],
                        },
                    ]})
                else:
                    valore_falso = costruttore.nuovo()
                    blocchi.append({"nome": "ripiego_falso", "istruzioni": [
                        {
                            "operazione": "somma",
                            "destinazione": valore_falso,
                            "tipo": "Intero",
                            "operandi": [valore_parziale, parametro_base],
                        },
                        (
                            {"operazione": "salta_con", "blocco": "unione", "argomenti": [valore_falso]}
                            if ripiego_unione_post_ramo
                            else {"operazione": "restituisci", "valore": valore_falso}
                        ),
                    ]})
                if (
                    ripiego_unione_post_ramo
                    or ripiego_riuso_post_unione
                ):
                    parametro_unione = costruttore.nuovo()
                    valore_ripiego = costruttore.nuovo()
                    istruzioni_unione = [
                        {
                            "operazione": "parametro_blocco",
                            "destinazione": parametro_unione,
                            "tipo": "Intero",
                            "indice": 0,
                        },
                    ]
                    istruzioni_unione.append(
                        {
                            "operazione": "somma",
                            "destinazione": valore_ripiego,
                            "tipo": "Intero",
                            "operandi": [
                                parametro_unione,
                                parametro_incremento,
                            ],
                        },
                    )
                    if ripiego_riuso_post_unione:
                        valore_totale = costruttore.nuovo()
                        istruzioni_unione.extend([
                            {
                                "operazione": "somma",
                                "destinazione": valore_totale,
                                "tipo": "Intero",
                                "operandi": [parametro_unione, valore_ripiego],
                            },
                            {"operazione": "restituisci", "valore": valore_totale},
                        ])
                    else:
                        istruzioni_unione.append(
                            {"operazione": "restituisci", "valore": valore_ripiego}
                        )
                    blocchi.append({"nome": "unione", "istruzioni": istruzioni_unione})
            else:
                assert ripiego_due_legami or ripiego_due_calcoli or ripiego_riuso_locale
                costruttore.locali_interi = {
                    locale.nome: locale.inizializzatore for locale in proc.locali
                }
                blocco_errore = costruttore.blocco("errore", proc.corpo.ripiego)
                blocco_errore["istruzioni"].insert(0, {
                    "operazione": "parametro_blocco",
                    "destinazione": codice_errore,
                    "tipo": "Intero",
                    "indice": 0,
                })
                blocchi.append(blocco_errore)
        elif tale.produttore_risultato_confronto_fase(proc):
            assert isinstance(proc.corpo, tale.Selezione)
            assert isinstance(proc.corpo.valore_vero, tale.Risultato)
            assert isinstance(proc.corpo.valore_vero.contenuto, tale.Letterale)
            atteso = costruttore.nuovo()
            osservato = costruttore.nuovo()
            condizione = costruttore.nuovo()
            blocchi.append({"nome": "ingresso", "istruzioni": [
                {
                    "operazione": "parametro", "destinazione": atteso,
                    "tipo": "Intero", "indice": 0,
                },
                {
                    "operazione": "parametro", "destinazione": osservato,
                    "tipo": "Intero", "indice": 1,
                },
                {
                    "operazione": "confronta_uguale",
                    "destinazione": condizione, "tipo": "Logico",
                    "operandi": [osservato, atteso],
                },
                {
                    "operazione": "salta_se", "condizione": condizione,
                    "vero": "caso_successo", "falso": "caso_errore",
                },
            ]})
            contenuto_successo = costruttore.nuovo()
            risultato_successo = costruttore.nuovo()
            blocchi.append({"nome": "caso_successo", "istruzioni": [
                {
                    "operazione": "costante",
                    "destinazione": contenuto_successo, "tipo": "Intero",
                    "valore": proc.corpo.valore_vero.contenuto.valore,
                },
                {
                    "operazione": "inietta_somma",
                    "destinazione": risultato_successo,
                    "tipo": "Somma[Intero,Intero]", "lato": 0,
                    "operando": contenuto_successo,
                },
                {
                    "operazione": "salta_con", "blocco": "unione",
                    "argomenti": [risultato_successo],
                },
            ]})
            risultato_errore = costruttore.nuovo()
            blocchi.append({"nome": "caso_errore", "istruzioni": [
                {
                    "operazione": "inietta_somma",
                    "destinazione": risultato_errore,
                    "tipo": "Somma[Intero,Intero]", "lato": 1,
                    "operando": osservato,
                },
                {
                    "operazione": "salta_con", "blocco": "unione",
                    "argomenti": [risultato_errore],
                },
            ]})
            parametro_unione = costruttore.nuovo()
            blocchi.append({"nome": "unione", "istruzioni": [
                {
                    "operazione": "parametro_blocco",
                    "destinazione": parametro_unione,
                    "tipo": "Somma[Intero,Intero]", "indice": 0,
                },
                {"operazione": "restituisci", "valore": parametro_unione},
            ]})
        elif tale.produttore_risultato_parametrico(proc):
            assert isinstance(proc.corpo, tale.Selezione)
            assert isinstance(proc.corpo.valore_vero, tale.Risultato)
            assert isinstance(proc.corpo.valore_vero.contenuto, tale.Letterale)
            parametro = costruttore.nuovo()
            zero = costruttore.nuovo()
            condizione = costruttore.nuovo()
            blocchi.append({"nome": "ingresso", "istruzioni": [
                {
                    "operazione": "parametro", "destinazione": parametro,
                    "tipo": "Intero", "indice": 0,
                },
                {
                    "operazione": "costante", "destinazione": zero,
                    "tipo": "Intero", "valore": 0,
                },
                {
                    "operazione": "confronta_uguale",
                    "destinazione": condizione, "tipo": "Logico",
                    "operandi": [parametro, zero],
                },
                {
                    "operazione": "salta_se", "condizione": condizione,
                    "vero": "caso_successo", "falso": "caso_errore",
                },
            ]})
            contenuto_successo = costruttore.nuovo()
            risultato_successo = costruttore.nuovo()
            blocchi.append({"nome": "caso_successo", "istruzioni": [
                {
                    "operazione": "costante",
                    "destinazione": contenuto_successo, "tipo": "Intero",
                    "valore": proc.corpo.valore_vero.contenuto.valore,
                },
                {
                    "operazione": "inietta_somma",
                    "destinazione": risultato_successo,
                    "tipo": "Somma[Intero,Intero]", "lato": 0,
                    "operando": contenuto_successo,
                },
                {
                    "operazione": "salta_con", "blocco": "unione",
                    "argomenti": [risultato_successo],
                },
            ]})
            risultato_errore = costruttore.nuovo()
            blocchi.append({"nome": "caso_errore", "istruzioni": [
                {
                    "operazione": "inietta_somma",
                    "destinazione": risultato_errore,
                    "tipo": "Somma[Intero,Intero]", "lato": 1,
                    "operando": parametro,
                },
                {
                    "operazione": "salta_con", "blocco": "unione",
                    "argomenti": [risultato_errore],
                },
            ]})
            parametro_unione = costruttore.nuovo()
            blocchi.append({"nome": "unione", "istruzioni": [
                {
                    "operazione": "parametro_blocco",
                    "destinazione": parametro_unione,
                    "tipo": "Somma[Intero,Intero]", "indice": 0,
                },
                {"operazione": "restituisci", "valore": parametro_unione},
            ]})
        elif tale.coordinatrice_esito_diagnostico(proc):
            assert isinstance(proc.corpo, tale.Selezione)
            ingresso = costruttore.blocco(
                "ingresso", proc.corpo.confronto_sinistro
            )
            ingresso["istruzioni"].pop()
            componenti = [
                istruzione["destinazione"]
                for istruzione in ingresso["istruzioni"]
                if istruzione["operazione"] == "componente_prodotto"
            ]
            esiti = [
                istruzione["destinazione"]
                for istruzione in ingresso["istruzioni"]
                if istruzione["operazione"] == "chiama"
                and istruzione["tipo"] == "Somma[Intero,Intero]"
            ]
            assert len(componenti) == 2 and len(esiti) == 2
            condizione = costruttore.nuovo()
            ingresso["istruzioni"].extend([
                {
                    "operazione": "confronta_uguale",
                    "destinazione": condizione,
                    "tipo": "Logico",
                    "operandi": componenti,
                },
                {
                    "operazione": "salta_se",
                    "condizione": condizione,
                    "vero": "esito_sintassi",
                    "falso": "esito_tipi",
                },
            ])
            blocchi.append(ingresso)
            blocchi.append({"nome": "esito_sintassi", "istruzioni": [{
                "operazione": "salta_con", "blocco": "unione",
                "argomenti": [esiti[0]],
            }]})
            blocchi.append({"nome": "esito_tipi", "istruzioni": [{
                "operazione": "salta_con", "blocco": "unione",
                "argomenti": [esiti[1]],
            }]})
            parametro_unione = costruttore.nuovo()
            blocchi.append({"nome": "unione", "istruzioni": [
                {
                    "operazione": "parametro_blocco",
                    "destinazione": parametro_unione,
                    "tipo": "Somma[Intero,Intero]",
                    "indice": 0,
                },
                {"operazione": "restituisci", "valore": parametro_unione},
            ]})
        elif isinstance(proc.corpo, (tale.Controllo, tale.Selezione)):
            selezione_espressione = isinstance(proc.corpo, tale.Selezione)
            confronto_sinistro = proc.corpo.confronto_sinistro
            confronto_destro = proc.corpo.confronto_destro
            valore_vero = proc.corpo.valore_vero if selezione_espressione else proc.corpo.ramo_vero.risultato
            valore_falso = proc.corpo.valore_falso if selezione_espressione else proc.corpo.ramo_falso.risultato
            if not selezione_espressione and (proc.corpo.ramo_vero.locali or proc.corpo.ramo_falso.locali):
                raise ValueError("legame locale nei rami fuori dalla RI generale iniziale")
            # La selezione artificiale non entra nella RI: si emettono gli
            # operandi e il confronto esplicito nel blocco d'ingresso.
            ingresso_istruzioni: list[dict[str, Any]] = []
            parametri: dict[str, str] = {}

            def termine(e: Any) -> str:
                if isinstance(e, tale.Nome):
                    if e.nome not in parametri:
                        indice = [p.nome for p in proc.parametri].index(e.nome)
                        destinazione = costruttore.nuovo()
                        ingresso_istruzioni.append({"operazione": "parametro", "destinazione": destinazione, "tipo": proc.parametri[indice].tipo, "indice": indice})
                        parametri[e.nome] = destinazione
                    return parametri[e.nome]
                if isinstance(e, tale.Letterale):
                    destinazione = costruttore.nuovo()
                    ingresso_istruzioni.append({"operazione": "costante", "destinazione": destinazione, "tipo": "Intero", "valore": e.valore})
                    return destinazione
                raise ValueError("confronto iniziale non elementare")

            sinistro = termine(confronto_sinistro)
            destro = termine(confronto_destro)
            condizione = costruttore.nuovo()
            ingresso_istruzioni.append({"operazione": "confronta_uguale", "destinazione": condizione, "tipo": "Logico", "operandi": [sinistro, destro]})
            ingresso_istruzioni.append({"operazione": "salta_se", "condizione": condizione, "vero": "caso_base", "falso": "caso_ricorsivo"})
            blocchi.append({"nome": "ingresso", "istruzioni": ingresso_istruzioni})
            blocchi.append(costruttore.blocco("caso_base", valore_vero, {"operazione": "salta_con", "blocco": "unione"}))
            blocchi.append(costruttore.blocco("caso_ricorsivo", valore_falso, {"operazione": "salta_con", "blocco": "unione"}))
            parametro_unione = costruttore.nuovo()
            tipo_unione = tipi_risultato[proc.nome]
            blocchi.append({"nome": "unione", "istruzioni": [
                {"operazione": "parametro_blocco", "destinazione": parametro_unione, "tipo": tipo_unione, "indice": 0},
                {"operazione": "restituisci", "valore": parametro_unione},
            ]})
        else:
            assert proc.corpo is not None
            blocchi.append(costruttore.blocco("ingresso", proc.corpo))
        risultato.append({
            "nome": proc.nome,
            "categoria": proc.categoria,
            "parametri": [
                "Somma[Intero,Intero]"
                if p.tipo == "RisultatoIntero"
                else "Prodotto[Intero,Intero]"
                if proc.nome in coordinatrici_strutturate and p.tipo == "Vettore"
                else "VettoreCompatto[Intero]"
                if p.tipo == "Vettore"
                else p.tipo
                for p in proc.parametri
            ],
            "risultato": tipi_risultato[proc.nome],
            "effetti": [],
            "blocchi": blocchi,
        })
    return {"formato": "RI-generale-v1", "procedure": risultato}


def fallisci(codice: str, dettaglio: str) -> NoReturn:
    raise ErroreRI(codice, dettaglio)


def valida_ri(documento: dict[str, Any]) -> None:
    if not isinstance(documento, dict):
        fallisci("TALE-E-RI-FORMA-001", "documento non strutturato")
    if documento.get("formato") != "RI-generale-v1":
        fallisci("TALE-E-RI-FORMATO-001", "formato sconosciuto")
    procedure = documento.get("procedure")
    if not isinstance(procedure, list) or not procedure:
        fallisci("TALE-E-RI-FORMA-001", "elenco procedure assente")
    firme: dict[str, tuple[list[str], str]] = {}
    for proc in procedure:
        if not isinstance(proc, dict):
            fallisci("TALE-E-RI-FORMA-001", "procedura non strutturata")
        nome = proc.get("nome")
        if not isinstance(nome, str) or nome in firme:
            fallisci("TALE-E-RI-NOME-001", "nome di procedura assente o duplicato")
        parametri = proc.get("parametri")
        risultato = proc.get("risultato")
        firma_parametro_risultato = (
            parametri in (
                ["Somma[Intero,Intero]"],
                ["Somma[Intero,Intero]", "Intero"],
                ["Somma[Intero,Intero]", "Intero", "Intero"],
                ["Somma[Intero,Intero]", "Somma[Intero,Intero]"],
                ["Somma[Intero,Intero]", "Somma[Intero,Intero]", "Intero"],
                [
                    "Somma[Intero,Intero]",
                    "Somma[Intero,Intero]",
                    "Somma[Intero,Intero]",
                ],
            )
            and proc.get("categoria") == "funzione"
            and risultato == "Intero"
            and nome != "principale"
        )
        firma_vettore_compatto = (
            parametri == ["VettoreCompatto[Intero]"]
            and proc.get("categoria") == "procedura"
            and risultato == "Intero"
            and nome != "principale"
        )
        firma_prodotto = (
            (
                parametri == ["Intero"]
                and risultato == "Prodotto[Intero,Intero]"
            )
            or (
                parametri == ["Prodotto[Intero,Intero]"]
                and risultato == "Intero"
            )
        ) and proc.get("categoria") == "funzione" and nome != "principale"
        firma_esito_prodotto = (
            parametri == ["Prodotto[Intero,Intero]"]
            and risultato == "Somma[Intero,Intero]"
            and proc.get("categoria") == "funzione"
            and nome != "principale"
        )
        firma_identita_risultato = (
            parametri == ["Somma[Intero,Intero]"]
            and risultato == "Somma[Intero,Intero]"
            and proc.get("categoria") == "funzione"
            and nome != "principale"
        )
        firma_prestito_immutabile = (
            parametri in (
                ["PrestitoImmutabile[VettorePosseduto[Intero;4]]"],
                [
                    "PrestitoImmutabile[VettorePosseduto[Intero;4]]",
                    "PrestitoImmutabile[VettorePosseduto[Intero;4]]",
                ],
            )
            and proc.get("categoria") == "procedura"
            and risultato == "Intero"
            and nome != "principale"
        )
        if (
            not isinstance(parametri, list)
            or (
                any(t != "Intero" for t in parametri)
                and not firma_parametro_risultato
                and not firma_vettore_compatto
                and not firma_prestito_immutabile
                and not firma_prodotto
                and not firma_esito_prodotto
                and not firma_identita_risultato
            )
            or risultato not in (
                "Intero", "Prodotto[Intero,Intero]", "Somma[Intero,Intero]"
            )
        ):
            fallisci("TALE-E-RI-TIPO-001", f"firma non ammessa: {nome}")
        if proc.get("effetti") != []:
            fallisci("TALE-E-RI-EFFETTO-001", f"effetti nel profilo puro: {nome}")
        if proc.get("categoria") not in ("funzione", "procedura"):
            fallisci("TALE-E-RI-EFFETTO-001", f"categoria fuori profilo: {nome}")
        if risultato == "Somma[Intero,Intero]" and (
            proc.get("categoria") != "funzione"
            or nome == "principale"
            or (
                parametri not in ([], ["Intero"], ["Intero", "Intero"])
                and not firma_esito_prodotto
                and not firma_identita_risultato
            )
        ):
            fallisci("TALE-E-RI-TIPO-001", f"firma risultato fuori profilo: {nome}")
        if risultato == "Prodotto[Intero,Intero]" and not firma_prodotto:
            fallisci("TALE-E-RI-TIPO-001", f"firma prodotto fuori profilo: {nome}")
        firme[nome] = (parametri, risultato)
    if "principale" not in firme or firme["principale"] != ([], "Intero"):
        fallisci("TALE-E-RI-INGRESSO-001", "principale assente o non nullaria")

    for proc in procedure:
        blocchi = proc.get("blocchi")
        if not isinstance(blocchi, list) or not blocchi or any(not isinstance(b, dict) for b in blocchi):
            fallisci("TALE-E-RI-BLOCCO-001", f"elenco blocchi illecito: {proc['nome']}")
        if blocchi[0].get("nome") != "ingresso":
            fallisci("TALE-E-RI-BLOCCO-001", f"ingresso assente: {proc['nome']}")
        nomi_blocchi = [b.get("nome") for b in blocchi]
        if any(not isinstance(n, str) for n in nomi_blocchi) or len(set(nomi_blocchi)) != len(nomi_blocchi):
            fallisci("TALE-E-RI-BLOCCO-001", f"blocco duplicato: {proc['nome']}")
        successori: dict[str, list[str]] = {n: [] for n in nomi_blocchi}
        definiti_procedura: set[str] = set()
        firme_blocchi: dict[str, list[str]] = {}
        for blocco in blocchi:
            firma: list[str] = []
            for istruzione in blocco.get("istruzioni", []):
                if istruzione.get("operazione") != "parametro_blocco":
                    break
                tipo_parametro = istruzione.get("tipo")
                if (
                    istruzione.get("indice") != len(firma)
                    or tipo_parametro not in ("Intero", "Somma[Intero,Intero]")
                ):
                    fallisci("TALE-E-RI-BLOCCO-002", "firma di blocco non canonica")
                firma.append(tipo_parametro)
            if len(firma) > 3 or (blocco["nome"] == "ingresso" and firma):
                fallisci("TALE-E-RI-BLOCCO-002", "parametri di blocco fuori profilo")
            firme_blocchi[blocco["nome"]] = firma

        # I valori della RI sono SSA a livello di procedura, non temporanei di
        # blocco. Un uso può quindi leggere una definizione di un dominatore,
        # ma mai una definizione di un fratello o di un successore. La prima
        # passata ricava grafo e proprietari senza anticipare la validazione
        # semantica delle singole istruzioni.
        successori_strutturali: dict[str, list[str]] = {
            nome: [] for nome in nomi_blocchi
        }
        definizioni_previste: dict[str, tuple[str, tuple[Any, ...], str]] = {}
        for blocco in blocchi:
            istruzioni_grezze = blocco.get("istruzioni")
            if not isinstance(istruzioni_grezze, list):
                continue
            for istruzione in istruzioni_grezze:
                if not isinstance(istruzione, dict):
                    continue
                destinazione = istruzione.get("destinazione")
                if isinstance(destinazione, str):
                    if destinazione in definizioni_previste:
                        fallisci(
                            "TALE-E-RI-NOME-001",
                            "valore virtuale duplicato fra blocchi",
                        )
                    definizioni_previste[destinazione] = (
                        istruzione.get("tipo"),
                        (istruzione.get("operazione"),),
                        blocco["nome"],
                    )
            if not istruzioni_grezze or not isinstance(istruzioni_grezze[-1], dict):
                continue
            terminale_grezzo = istruzioni_grezze[-1]
            operazione_terminale = terminale_grezzo.get("operazione")
            if operazione_terminale in ("salta", "salta_con"):
                destinazioni_grezze = [terminale_grezzo.get("blocco")]
            elif operazione_terminale in ("salta_se", "salta_se_con"):
                destinazioni_grezze = [
                    terminale_grezzo.get("vero"),
                    terminale_grezzo.get("falso"),
                ]
            elif operazione_terminale == "salta_somma":
                destinazioni_grezze = [
                    terminale_grezzo.get("sinistra"),
                    terminale_grezzo.get("destra"),
                ]
            else:
                destinazioni_grezze = []
            successori_strutturali[blocco["nome"]] = [
                destinazione for destinazione in destinazioni_grezze
                if destinazione in successori_strutturali
            ]

        predecessori: dict[str, set[str]] = {nome: set() for nome in nomi_blocchi}
        for origine, destinazioni in successori_strutturali.items():
            for destinazione in destinazioni:
                predecessori[destinazione].add(origine)
        insieme_blocchi = set(nomi_blocchi)
        dominatori: dict[str, set[str]] = {
            nome: ({"ingresso"} if nome == "ingresso" else set(insieme_blocchi))
            for nome in nomi_blocchi
        }
        cambiato = True
        while cambiato:
            cambiato = False
            for nome in nomi_blocchi[1:]:
                predecessori_nome = predecessori[nome]
                comuni = (
                    set.intersection(*(dominatori[p] for p in predecessori_nome))
                    if predecessori_nome else set()
                )
                nuovi = {nome} | comuni
                if nuovi != dominatori[nome]:
                    dominatori[nome] = nuovi
                    cambiato = True

        origini_ingresso: dict[str, tuple[Any, ...]] = {}
        istruzioni_ingresso = blocchi[0].get("istruzioni")
        if not isinstance(istruzioni_ingresso, list) or not istruzioni_ingresso:
            fallisci("TALE-E-RI-FORMA-001", "blocco d'ingresso vuoto")
        if any(not isinstance(i, dict) for i in istruzioni_ingresso):
            fallisci("TALE-E-RI-FORMA-001", "istruzione d'ingresso non strutturata")
        for istruzione in istruzioni_ingresso:
            op = istruzione.get("operazione")
            destinazione = istruzione.get("destinazione")
            if op == "parametro" and isinstance(destinazione, str):
                origini_ingresso[destinazione] = ("parametro", istruzione.get("indice"))
            elif op == "costante" and isinstance(destinazione, str):
                origini_ingresso[destinazione] = ("costante", istruzione.get("valore"))
            elif op == "confronta_uguale" and isinstance(destinazione, str):
                operandi = istruzione.get("operandi", [])
                if len(operandi) == 2 and all(o in origini_ingresso for o in operandi):
                    origini_ingresso[destinazione] = ("confronta_uguale", origini_ingresso[operandi[0]], origini_ingresso[operandi[1]])
        blocchi_sottrazione_sicura: set[str] = set()
        terminale_ingresso = istruzioni_ingresso[-1]
        if terminale_ingresso.get("operazione") == "salta_se":
            origine_condizione = origini_ingresso.get(terminale_ingresso.get("condizione"))
            if origine_condizione in (
                ("confronta_uguale", ("parametro", 0), ("costante", 0)),
                ("confronta_uguale", ("costante", 0), ("parametro", 0)),
            ):
                blocchi_sottrazione_sicura.add(terminale_ingresso.get("falso"))
        for blocco in blocchi:
            istruzioni = blocco.get("istruzioni")
            if not isinstance(istruzioni, list) or not istruzioni:
                fallisci("TALE-E-RI-FORMA-001", f"blocco vuoto: {blocco.get('nome')}")
            if any(not isinstance(i, dict) for i in istruzioni):
                fallisci("TALE-E-RI-FORMA-001", f"istruzione non strutturata: {blocco.get('nome')}")
            definiti: dict[str, tuple[str, tuple[Any, ...]]] = {
                valore: (tipo, origine)
                for valore, (tipo, origine, proprietario) in definizioni_previste.items()
                if proprietario != blocco["nome"]
                and proprietario in dominatori[blocco["nome"]]
            }
            terminale = False
            parametri_blocco_consumati = 0
            parametri_procedura_visti: set[int] = set()
            for posizione, istruzione in enumerate(istruzioni):
                if terminale:
                    fallisci("TALE-E-RI-FLUSSO-001", "istruzione dopo il terminale")
                operazione = istruzione.get("operazione")
                destinazione = istruzione.get("destinazione")
                tipo = istruzione.get("tipo")
                origine: tuple[Any, ...] = (operazione,)
                if operazione == "parametro_blocco":
                    indice = istruzione.get("indice")
                    firma_corrente = firme_blocchi[blocco["nome"]]
                    if (
                        posizione != parametri_blocco_consumati
                        or indice != parametri_blocco_consumati
                        or not isinstance(indice, int)
                        or indice >= len(firma_corrente)
                        or tipo != firma_corrente[indice]
                    ):
                        fallisci("TALE-E-RI-BLOCCO-002", "parametro di blocco fuori posizione")
                    parametri_blocco_consumati += 1
                    origine = (operazione, indice)
                elif operazione == "parametro":
                    indice = istruzione.get("indice")
                    if (
                        not isinstance(indice, int)
                        or not 0 <= indice < len(proc["parametri"])
                        or indice in parametri_procedura_visti
                        or tipo != proc["parametri"][indice]
                    ):
                        fallisci("TALE-E-RI-TIPO-001", "parametro illecito")
                    parametri_procedura_visti.add(indice)
                    origine = (operazione, indice)
                elif operazione == "costante":
                    valore = istruzione.get("valore")
                    if tipo != "Intero" or not isinstance(valore, int) or not 0 <= valore <= 65535:
                        fallisci("TALE-E-RI-TIPO-001", "costante illecita")
                    origine = (operazione, valore)
                elif operazione == "costante_vettore_compatto":
                    descrittore = istruzione.get("descrittore")
                    if tipo != "VettoreCompatto[Intero]" or not _descrittore_vettore_compatto_valido(descrittore):
                        fallisci("TALE-E-RI-TIPO-001", "descrittore di vettore compatto illecito")
                    origine = (operazione, descrittore)
                elif operazione == "inizializza_vettore_posseduto":
                    parola = istruzione.get("parola")
                    if (
                        tipo != "VettorePosseduto[Intero;4]"
                        or not isinstance(parola, int)
                        or not 0 <= parola < (1 << 64)
                    ):
                        fallisci("TALE-E-RI-TIPO-001", "inizializzatore posseduto illecito")
                    origine = (operazione, parola)
                elif operazione in ("somma", "sottrai", "moltiplica", "confronta_uguale", "confronta_minore_senza_segno", "forma_prodotto"):
                    operandi = istruzione.get("operandi")
                    if not isinstance(operandi, list) or len(operandi) != 2 or any(o not in definiti or definiti[o][0] != "Intero" for o in operandi):
                        fallisci("TALE-E-RI-USO-001", f"operandi non definiti: {operazione}")
                    atteso = (
                        "Logico" if operazione in ("confronta_uguale", "confronta_minore_senza_segno")
                        else "Prodotto[Intero,Intero]" if operazione == "forma_prodotto"
                        else "Intero"
                    )
                    if tipo != atteso:
                        fallisci("TALE-E-RI-TIPO-001", f"tipo errato: {operazione}")
                    origine = (operazione, *(definiti[o][1] for o in operandi))
                    if operazione == "sottrai":
                        origini_operandi = origine[1:]
                        sicura = (
                            blocco["nome"] in blocchi_sottrazione_sicura
                            and origini_operandi == (("parametro", 0), ("costante", 1))
                        ) or (
                            all(
                                isinstance(orig, tuple)
                                and len(orig) == 2
                                and orig[0] == "costante"
                                for orig in origini_operandi
                            )
                            and origini_operandi[0][1] >= origini_operandi[1][1]
                        )
                        if not sicura:
                            fallisci("TALE-E-RI-SOTTRAZIONE-001", "sottrazione non provata")
                elif operazione == "componente_prodotto":
                    operando = istruzione.get("operando")
                    indice = istruzione.get("indice")
                    if operando not in definiti or definiti[operando][0] != "Prodotto[Intero,Intero]":
                        fallisci("TALE-E-RI-USO-001", "prodotto non definito o incompatibile")
                    if tipo != "Intero" or indice not in (0, 1):
                        fallisci("TALE-E-RI-TIPO-001", "proiezione di prodotto illecita")
                    origine = (operazione, definiti[operando][1], indice)
                elif operazione == "elemento_coppia_totalizzato":
                    indice = istruzione.get("indice")
                    immediati = (
                        istruzione.get("primo"),
                        istruzione.get("secondo"),
                        istruzione.get("ripiego"),
                    )
                    if indice not in definiti or definiti[indice][0] != "Intero":
                        fallisci("TALE-E-RI-USO-001", "indice della coppia non definito o incompatibile")
                    if tipo != "Intero" or any(
                        not isinstance(valore, int) or not 0 <= valore <= 65535
                        for valore in immediati
                    ):
                        fallisci("TALE-E-RI-TIPO-001", "accesso totalizzato alla coppia illecito")
                    origine = (operazione, *immediati, definiti[indice][1])
                elif operazione == "elemento_prodotto_totalizzato":
                    prodotto = istruzione.get("prodotto")
                    indice = istruzione.get("indice")
                    ripiego = istruzione.get("ripiego")
                    if prodotto not in definiti or definiti[prodotto][0] != "Prodotto[Intero,Intero]":
                        fallisci("TALE-E-RI-USO-001", "prodotto dinamico non definito o incompatibile")
                    if indice not in definiti or definiti[indice][0] != "Intero":
                        fallisci("TALE-E-RI-USO-001", "indice del prodotto non definito o incompatibile")
                    if tipo != "Intero" or not isinstance(ripiego, int) or not 0 <= ripiego <= 65535:
                        fallisci("TALE-E-RI-TIPO-001", "accesso totalizzato al prodotto illecito")
                    origine = (operazione, definiti[prodotto][1], definiti[indice][1], ripiego)
                elif operazione == "elemento_vettore_totalizzato":
                    vettore = istruzione.get("vettore")
                    indice = istruzione.get("indice")
                    ripiego = istruzione.get("ripiego")
                    if vettore not in definiti or definiti[vettore][0] != "VettoreCompatto[Intero]":
                        fallisci("TALE-E-RI-USO-001", "vettore compatto non definito o incompatibile")
                    if indice not in definiti or definiti[indice][0] != "Intero":
                        fallisci("TALE-E-RI-USO-001", "indice del vettore non definito o incompatibile")
                    if tipo != "Intero" or not isinstance(ripiego, int) or not 0 <= ripiego <= 65535:
                        fallisci("TALE-E-RI-TIPO-001", "accesso totalizzato al vettore illecito")
                    origine = (operazione, definiti[vettore][1], definiti[indice][1], ripiego)
                elif operazione == "elemento_vettore_posseduto_totalizzato":
                    proprietario = istruzione.get("proprietario")
                    indice = istruzione.get("indice")
                    ripiego = istruzione.get("ripiego")
                    if (
                        proprietario not in definiti
                        or definiti[proprietario][0] != "VettorePosseduto[Intero;4]"
                        or definiti[proprietario][1][0] != "inizializza_vettore_posseduto"
                    ):
                        fallisci("TALE-E-RI-PROPRIETA-001", "proprietario non definito o incompatibile")
                    if indice not in definiti or definiti[indice][0] != "Intero":
                        fallisci("TALE-E-RI-USO-001", "indice del vettore posseduto non definito o incompatibile")
                    if tipo != "Intero" or not isinstance(ripiego, int) or not 0 <= ripiego <= 65535:
                        fallisci("TALE-E-RI-TIPO-001", "accesso al vettore posseduto illecito")
                    origine = (
                        operazione, definiti[proprietario][1],
                        definiti[indice][1], ripiego,
                    )
                elif operazione == "elemento_prestito_immutabile_totalizzato":
                    prestito = istruzione.get("prestito")
                    indice = istruzione.get("indice")
                    ripiego = istruzione.get("ripiego")
                    if (
                        prestito not in definiti
                        or definiti[prestito][0]
                        != "PrestitoImmutabile[VettorePosseduto[Intero;4]]"
                        or definiti[prestito][1][0] != "parametro"
                    ):
                        fallisci("TALE-E-RI-PRESTITO-001", "prestito non definito o non parametrico")
                    if indice not in definiti or definiti[indice][0] != "Intero":
                        fallisci("TALE-E-RI-USO-001", "indice del prestito non definito o incompatibile")
                    if tipo != "Intero" or not isinstance(ripiego, int) or not 0 <= ripiego <= 65535:
                        fallisci("TALE-E-RI-TIPO-001", "accesso al prestito illecito")
                    origine = (operazione, definiti[prestito][1], definiti[indice][1], ripiego)
                elif operazione == "inietta_somma":
                    operando = istruzione.get("operando")
                    lato = istruzione.get("lato")
                    if operando not in definiti or definiti[operando][0] != "Intero":
                        fallisci("TALE-E-RI-USO-001", "contenuto della somma non definito o incompatibile")
                    if tipo != "Somma[Intero,Intero]" or lato not in (0, 1):
                        fallisci("TALE-E-RI-TIPO-001", "iniezione di somma illecita")
                    origine = (operazione, lato, definiti[operando][1])
                elif operazione == "chiama":
                    chiamata = istruzione.get("procedura")
                    argomenti = istruzione.get("argomenti")
                    if chiamata not in firme or not isinstance(argomenti, list) or len(argomenti) != len(firme[chiamata][0]):
                        fallisci("TALE-E-RI-CHIAMATA-001", "firma di chiamata non valida")
                    if any(
                        a not in definiti
                        or (
                            definiti[a][0]
                            != (
                                "VettorePosseduto[Intero;4]"
                                if t == "PrestitoImmutabile[VettorePosseduto[Intero;4]]"
                                else t
                            )
                        )
                        for a, t in zip(argomenti, firme[chiamata][0], strict=True)
                    ):
                        fallisci("TALE-E-RI-USO-001", "argomento non definito o incompatibile")
                    if (
                        firme[chiamata][0]
                        == [
                            "PrestitoImmutabile[VettorePosseduto[Intero;4]]",
                            "PrestitoImmutabile[VettorePosseduto[Intero;4]]",
                        ]
                        and argomenti[0] == argomenti[1]
                    ):
                        fallisci("TALE-E-RI-PRESTITO-001", "proprietario prestato due volte")
                    if tipo != firme[chiamata][1]:
                        fallisci("TALE-E-RI-TIPO-001", "risultato di chiamata incompatibile")
                elif operazione == "salta_se":
                    condizione = istruzione.get("condizione")
                    destinazioni = [istruzione.get("vero"), istruzione.get("falso")]
                    if condizione not in definiti or definiti[condizione][0] != "Logico" or any(d not in successori or firme_blocchi.get(d) for d in destinazioni):
                        fallisci("TALE-E-RI-FLUSSO-001", "salto condizionato illecito")
                    successori[blocco["nome"]] = destinazioni
                    terminale = True
                elif operazione == "salta":
                    bersaglio = istruzione.get("blocco")
                    if bersaglio not in successori or firme_blocchi.get(bersaglio):
                        fallisci("TALE-E-RI-FLUSSO-001", "salto illecito")
                    successori[blocco["nome"]] = [bersaglio]
                    terminale = True
                elif operazione == "salta_con":
                    bersaglio = istruzione.get("blocco")
                    argomenti = istruzione.get("argomenti")
                    firma = firme_blocchi.get(bersaglio)
                    if firma is None or not isinstance(argomenti, list) or len(argomenti) != len(firma):
                        fallisci("TALE-E-RI-BLOCCO-002", "arco parametrico incompatibile")
                    if any(a not in definiti or definiti[a][0] != t for a, t in zip(argomenti, firma, strict=True)):
                        fallisci("TALE-E-RI-USO-001", "argomento di blocco non definito o incompatibile")
                    successori[blocco["nome"]] = [bersaglio]
                    terminale = True
                elif operazione == "salta_se_con":
                    condizione = istruzione.get("condizione")
                    destinazioni = [istruzione.get("vero"), istruzione.get("falso")]
                    argomenti = istruzione.get("argomenti")
                    firme_destinazione = [firme_blocchi.get(d) for d in destinazioni]
                    if (
                        condizione not in definiti
                        or definiti[condizione][0] != "Logico"
                        or len(set(destinazioni)) != 2
                        or not isinstance(argomenti, list)
                        or any(firma is None or len(firma) != len(argomenti) for firma in firme_destinazione)
                    ):
                        fallisci("TALE-E-RI-BLOCCO-002", "arco condizionale parametrico incompatibile")
                    if any(
                        argomento not in definiti or any(
                            definiti[argomento][0] != firma[indice]
                            for firma in firme_destinazione
                            if firma is not None
                        )
                        for indice, argomento in enumerate(argomenti)
                    ):
                        fallisci("TALE-E-RI-USO-001", "argomento condizionale di blocco incompatibile")
                    successori[blocco["nome"]] = destinazioni
                    terminale = True
                elif operazione == "salta_somma":
                    valore = istruzione.get("valore")
                    destinazioni = [istruzione.get("sinistra"), istruzione.get("destra")]
                    if valore not in definiti or definiti[valore][0] != "Somma[Intero,Intero]":
                        fallisci("TALE-E-RI-USO-001", "somma non definita o incompatibile")
                    if len(set(destinazioni)) != 2 or any(firme_blocchi.get(d) != ["Intero"] for d in destinazioni):
                        fallisci("TALE-E-RI-BLOCCO-002", "analisi della somma non totale")
                    successori[blocco["nome"]] = destinazioni
                    terminale = True
                elif operazione == "restituisci":
                    valore = istruzione.get("valore")
                    if valore not in definiti or definiti[valore][0] != proc["risultato"]:
                        fallisci("TALE-E-RI-USO-001", "restituzione non definita o incompatibile")
                    terminale = True
                else:
                    fallisci("TALE-E-RI-OPERAZIONE-001", f"operazione sconosciuta: {operazione}")
                if not terminale:
                    if not isinstance(destinazione, str) or destinazione in definiti_procedura:
                        fallisci("TALE-E-RI-NOME-001", "valore virtuale assente o duplicato")
                    definiti[destinazione] = (tipo, origine)
                    definiti_procedura.add(destinazione)
                if terminale and posizione != len(istruzioni) - 1:
                    fallisci("TALE-E-RI-FLUSSO-001", "terminale non ultimo")
            if not terminale:
                fallisci("TALE-E-RI-FLUSSO-001", "blocco privo di terminale")
        raggiunti = {"ingresso"}
        frontiera = ["ingresso"]
        while frontiera:
            corrente = frontiera.pop()
            for successore in successori[corrente]:
                if successore not in raggiunti:
                    raggiunti.add(successore)
                    frontiera.append(successore)
        if raggiunti != set(nomi_blocchi):
            fallisci("TALE-E-RI-FLUSSO-001", f"blocco irraggiungibile: {proc['nome']}")


def _testo_binario(testo: str) -> bytes:
    dati = testo.encode("utf-8")
    if len(dati) > 65535:
        raise ValueError("testo RIG1 troppo lungo")
    return struct.pack("<H", len(dati)) + dati


def _valore_virtuale(nome: Any) -> int:
    if not isinstance(nome, str) or not nome.startswith("%") or not nome[1:].isdigit():
        raise ValueError(f"valore virtuale non canonico: {nome!r}")
    valore = int(nome[1:])
    if valore > 65535:
        raise ValueError("valore virtuale fuori profilo")
    return valore


def _descrittore_vettore_compatto_valido(descrittore: Any) -> bool:
    if not isinstance(descrittore, int) or not 0 <= descrittore < (1 << 56):
        return False
    lunghezza = (descrittore >> 48) & 0xFF
    if lunghezza not in (1, 2, 3):
        return False
    usati = (1 << (16 * lunghezza)) - 1
    return descrittore & ((1 << 48) - 1) & ~usati == 0


def codifica_ri_binaria(documento: dict[str, Any]) -> bytes:
    """Codifica canonica RIG1 proposta da PNT-0366 (Bozza)."""
    valida_ri(documento)
    procedure = documento["procedure"]
    indici_procedure = {p["nome"]: i for i, p in enumerate(procedure)}
    record_procedure = bytearray()
    tipi = {"Intero": 1, "Logico": 2, "Prodotto[Intero,Intero]": 3, "Somma[Intero,Intero]": 4, "VettoreCompatto[Intero]": 5, "VettorePosseduto[Intero;4]": 6, "PrestitoImmutabile[VettorePosseduto[Intero;4]]": 7}
    operazioni = {
        "parametro": 1, "costante": 2, "somma": 3, "sottrai": 4,
        "confronta_uguale": 5, "chiama": 6, "salta": 7,
        "salta_se": 8, "restituisci": 9, "moltiplica": 10,
        "parametro_blocco": 11, "salta_con": 12,
        "forma_prodotto": 13, "componente_prodotto": 14,
        "inietta_somma": 15, "salta_somma": 16,
        "confronta_minore_senza_segno": 17, "salta_se_con": 18,
        "elemento_coppia_totalizzato": 19,
        "elemento_prodotto_totalizzato": 20,
        "costante_vettore_compatto": 21,
        "elemento_vettore_totalizzato": 22,
        "inizializza_vettore_posseduto": 23,
        "elemento_vettore_posseduto_totalizzato": 24,
        "elemento_prestito_immutabile_totalizzato": 25,
    }
    categorie = {"funzione": 1, "procedura": 2}
    for procedura in procedure:
        indici_blocchi = {b["nome"]: i for i, b in enumerate(procedura["blocchi"])}
        carico = bytearray(_testo_binario(procedura["nome"]))
        carico += bytes((categorie[procedura["categoria"]], len(procedura["parametri"])))
        carico += bytes(tipi[t] for t in procedura["parametri"])
        carico += bytes((tipi[procedura["risultato"]], len(procedura["effetti"])))
        carico += struct.pack("<H", len(procedura["blocchi"]))
        for blocco in procedura["blocchi"]:
            corpo = bytearray(_testo_binario(blocco["nome"]))
            corpo += struct.pack("<H", len(blocco["istruzioni"]))
            for istruzione in blocco["istruzioni"]:
                op = istruzione["operazione"]
                corpo.append(operazioni[op])
                if op in ("parametro", "parametro_blocco"):
                    corpo += struct.pack("<HBB", _valore_virtuale(istruzione["destinazione"]), tipi[istruzione["tipo"]], istruzione["indice"])
                elif op == "costante":
                    corpo += struct.pack("<HBH", _valore_virtuale(istruzione["destinazione"]), tipi[istruzione["tipo"]], istruzione["valore"])
                elif op in ("costante_vettore_compatto", "inizializza_vettore_posseduto"):
                    corpo += struct.pack(
                        "<HBQ", _valore_virtuale(istruzione["destinazione"]),
                        tipi[istruzione["tipo"]],
                        istruzione["descrittore" if op == "costante_vettore_compatto" else "parola"],
                    )
                elif op in ("somma", "sottrai", "moltiplica", "confronta_uguale", "confronta_minore_senza_segno", "forma_prodotto"):
                    corpo += struct.pack("<HBHH", _valore_virtuale(istruzione["destinazione"]), tipi[istruzione["tipo"]], *(_valore_virtuale(v) for v in istruzione["operandi"]))
                elif op == "componente_prodotto":
                    corpo += struct.pack("<HBHB", _valore_virtuale(istruzione["destinazione"]), tipi[istruzione["tipo"]], _valore_virtuale(istruzione["operando"]), istruzione["indice"])
                elif op == "elemento_coppia_totalizzato":
                    corpo += struct.pack(
                        "<HBHHHH",
                        _valore_virtuale(istruzione["destinazione"]),
                        tipi[istruzione["tipo"]],
                        istruzione["primo"],
                        istruzione["secondo"],
                        _valore_virtuale(istruzione["indice"]),
                        istruzione["ripiego"],
                    )
                elif op == "elemento_prodotto_totalizzato":
                    corpo += struct.pack(
                        "<HBHHH",
                        _valore_virtuale(istruzione["destinazione"]),
                        tipi[istruzione["tipo"]],
                        _valore_virtuale(istruzione["prodotto"]),
                        _valore_virtuale(istruzione["indice"]),
                        istruzione["ripiego"],
                    )
                elif op == "elemento_vettore_totalizzato":
                    corpo += struct.pack(
                        "<HBHHH",
                        _valore_virtuale(istruzione["destinazione"]),
                        tipi[istruzione["tipo"]],
                        _valore_virtuale(istruzione["vettore"]),
                        _valore_virtuale(istruzione["indice"]),
                        istruzione["ripiego"],
                    )
                elif op == "elemento_vettore_posseduto_totalizzato":
                    corpo += struct.pack(
                        "<HBHHH",
                        _valore_virtuale(istruzione["destinazione"]),
                        tipi[istruzione["tipo"]],
                        _valore_virtuale(istruzione["proprietario"]),
                        _valore_virtuale(istruzione["indice"]),
                        istruzione["ripiego"],
                    )
                elif op == "elemento_prestito_immutabile_totalizzato":
                    corpo += struct.pack(
                        "<HBHHH",
                        _valore_virtuale(istruzione["destinazione"]),
                        tipi[istruzione["tipo"]],
                        _valore_virtuale(istruzione["prestito"]),
                        _valore_virtuale(istruzione["indice"]),
                        istruzione["ripiego"],
                    )
                elif op == "inietta_somma":
                    corpo += struct.pack("<HBBH", _valore_virtuale(istruzione["destinazione"]), tipi[istruzione["tipo"]], istruzione["lato"], _valore_virtuale(istruzione["operando"]))
                elif op == "chiama":
                    argomenti = [_valore_virtuale(v) for v in istruzione["argomenti"]]
                    corpo += struct.pack("<HBHB", _valore_virtuale(istruzione["destinazione"]), tipi[istruzione["tipo"]], indici_procedure[istruzione["procedura"]], len(argomenti))
                    corpo += b"".join(struct.pack("<H", v) for v in argomenti)
                elif op == "salta":
                    corpo += struct.pack("<H", indici_blocchi[istruzione["blocco"]])
                elif op == "salta_con":
                    argomenti = [_valore_virtuale(v) for v in istruzione["argomenti"]]
                    corpo += struct.pack("<HB", indici_blocchi[istruzione["blocco"]], len(argomenti))
                    corpo += b"".join(struct.pack("<H", v) for v in argomenti)
                elif op == "salta_se":
                    corpo += struct.pack("<HHH", _valore_virtuale(istruzione["condizione"]), indici_blocchi[istruzione["vero"]], indici_blocchi[istruzione["falso"]])
                elif op == "salta_se_con":
                    argomenti = [_valore_virtuale(v) for v in istruzione["argomenti"]]
                    corpo += struct.pack("<HHHB", _valore_virtuale(istruzione["condizione"]), indici_blocchi[istruzione["vero"]], indici_blocchi[istruzione["falso"]], len(argomenti))
                    corpo += b"".join(struct.pack("<H", v) for v in argomenti)
                elif op == "salta_somma":
                    corpo += struct.pack("<HHH", _valore_virtuale(istruzione["valore"]), indici_blocchi[istruzione["sinistra"]], indici_blocchi[istruzione["destra"]])
                elif op == "restituisci":
                    corpo += struct.pack("<H", _valore_virtuale(istruzione["valore"]))
            carico += bytes((2,)) + struct.pack("<I", len(corpo) + 5) + corpo
        record_procedure += bytes((1,)) + struct.pack("<I", len(carico) + 5) + carico
    documento_binario = bytearray(b"RIG1" + struct.pack("<HI", len(procedure), 0)) + record_procedure
    documento_binario[6:10] = struct.pack("<I", len(documento_binario))
    return bytes(documento_binario)


class _LettoreRIG1:
    def __init__(self, dati: bytes) -> None:
        self.dati = dati
        self.p = 0

    def prendi(self, n: int) -> bytes:
        fine = self.p + n
        if n < 0 or fine > len(self.dati):
            raise ValueError("RIG1 troncata")
        risultato = self.dati[self.p:fine]
        self.p = fine
        return risultato

    def u8(self) -> int: return self.prendi(1)[0]
    def u16(self) -> int: return int.from_bytes(self.prendi(2), "little")
    def u32(self) -> int: return int.from_bytes(self.prendi(4), "little")
    def u64(self) -> int: return int.from_bytes(self.prendi(8), "little")
    def testo(self) -> str: return self.prendi(self.u16()).decode("utf-8")


def decodifica_ri_binaria(dati: bytes) -> dict[str, Any]:
    lettore = _LettoreRIG1(dati)
    if lettore.prendi(4) != b"RIG1":
        raise ValueError("firma RIG1 assente")
    quanti = lettore.u16()
    if lettore.u32() != len(dati) or quanti == 0:
        raise ValueError("dimensione o cardinalità RIG1 illecita")
    tipi = {1: "Intero", 2: "Logico", 3: "Prodotto[Intero,Intero]", 4: "Somma[Intero,Intero]", 5: "VettoreCompatto[Intero]", 6: "VettorePosseduto[Intero;4]", 7: "PrestitoImmutabile[VettorePosseduto[Intero;4]]"}
    procedure: list[dict[str, Any]] = []
    chiamate_da_risolvere: list[dict[str, Any]] = []
    salti_da_risolvere: list[tuple[dict[str, Any], str, int]] = []
    for _ in range(quanti):
        inizio = lettore.p
        if lettore.u8() != 1:
            raise ValueError("record procedura RIG1 illecito")
        dimensione = lettore.u32()
        fine = inizio + dimensione
        nome = lettore.testo()
        categoria_codice = lettore.u8()
        if categoria_codice not in (1, 2):
            raise ValueError("categoria RIG1 fuori profilo")
        arita = lettore.u8()
        parametri = [tipi.get(lettore.u8()) for _ in range(arita)]
        risultato = tipi.get(lettore.u8())
        effetti = lettore.u8()
        numero_blocchi = lettore.u16()
        if None in parametri or risultato is None or effetti != 0 or numero_blocchi == 0:
            raise ValueError("firma RIG1 illecita")
        blocchi: list[dict[str, Any]] = []
        for _ in range(numero_blocchi):
            inizio_blocco = lettore.p
            if lettore.u8() != 2:
                raise ValueError("record blocco RIG1 illecito")
            dimensione_blocco = lettore.u32()
            fine_blocco = inizio_blocco + dimensione_blocco
            nome_blocco = lettore.testo()
            istruzioni: list[dict[str, Any]] = []
            for _ in range(lettore.u16()):
                op = lettore.u8()
                if op in (1, 11):
                    i = {"operazione": "parametro" if op == 1 else "parametro_blocco", "destinazione": f"%{lettore.u16()}", "tipo": tipi.get(lettore.u8()), "indice": lettore.u8()}
                elif op == 2:
                    i = {"operazione": "costante", "destinazione": f"%{lettore.u16()}", "tipo": tipi.get(lettore.u8()), "valore": lettore.u16()}
                elif op == 21:
                    i = {"operazione": "costante_vettore_compatto", "destinazione": f"%{lettore.u16()}", "tipo": tipi.get(lettore.u8()), "descrittore": lettore.u64()}
                elif op == 23:
                    i = {"operazione": "inizializza_vettore_posseduto", "destinazione": f"%{lettore.u16()}", "tipo": tipi.get(lettore.u8()), "parola": lettore.u64()}
                elif op in (3, 4, 5, 10, 13, 17):
                    i = {"operazione": {3: "somma", 4: "sottrai", 5: "confronta_uguale", 10: "moltiplica", 13: "forma_prodotto", 17: "confronta_minore_senza_segno"}[op], "destinazione": f"%{lettore.u16()}", "tipo": tipi.get(lettore.u8()), "operandi": [f"%{lettore.u16()}", f"%{lettore.u16()}"]}
                elif op == 14:
                    i = {"operazione": "componente_prodotto", "destinazione": f"%{lettore.u16()}", "tipo": tipi.get(lettore.u8()), "operando": f"%{lettore.u16()}", "indice": lettore.u8()}
                elif op == 15:
                    i = {"operazione": "inietta_somma", "destinazione": f"%{lettore.u16()}", "tipo": tipi.get(lettore.u8()), "lato": lettore.u8(), "operando": f"%{lettore.u16()}"}
                elif op == 19:
                    i = {
                        "operazione": "elemento_coppia_totalizzato",
                        "destinazione": f"%{lettore.u16()}",
                        "tipo": tipi.get(lettore.u8()),
                        "primo": lettore.u16(),
                        "secondo": lettore.u16(),
                        "indice": f"%{lettore.u16()}",
                        "ripiego": lettore.u16(),
                    }
                elif op == 20:
                    i = {
                        "operazione": "elemento_prodotto_totalizzato",
                        "destinazione": f"%{lettore.u16()}",
                        "tipo": tipi.get(lettore.u8()),
                        "prodotto": f"%{lettore.u16()}",
                        "indice": f"%{lettore.u16()}",
                        "ripiego": lettore.u16(),
                    }
                elif op == 22:
                    i = {
                        "operazione": "elemento_vettore_totalizzato",
                        "destinazione": f"%{lettore.u16()}",
                        "tipo": tipi.get(lettore.u8()),
                        "vettore": f"%{lettore.u16()}",
                        "indice": f"%{lettore.u16()}",
                        "ripiego": lettore.u16(),
                    }
                elif op == 24:
                    i = {
                        "operazione": "elemento_vettore_posseduto_totalizzato",
                        "destinazione": f"%{lettore.u16()}",
                        "tipo": tipi.get(lettore.u8()),
                        "proprietario": f"%{lettore.u16()}",
                        "indice": f"%{lettore.u16()}",
                        "ripiego": lettore.u16(),
                    }
                elif op == 25:
                    i = {
                        "operazione": "elemento_prestito_immutabile_totalizzato",
                        "destinazione": f"%{lettore.u16()}",
                        "tipo": tipi.get(lettore.u8()),
                        "prestito": f"%{lettore.u16()}",
                        "indice": f"%{lettore.u16()}",
                        "ripiego": lettore.u16(),
                    }
                elif op == 6:
                    i = {"operazione": "chiama", "destinazione": f"%{lettore.u16()}", "tipo": tipi.get(lettore.u8()), "_procedura": lettore.u16()}
                    i["argomenti"] = [f"%{lettore.u16()}" for _ in range(lettore.u8())]
                    chiamate_da_risolvere.append(i)
                elif op == 7:
                    i = {"operazione": "salta", "_blocco": lettore.u16()}; salti_da_risolvere.append((i, "blocco", i["_blocco"]))
                elif op == 8:
                    i = {"operazione": "salta_se", "condizione": f"%{lettore.u16()}", "_vero": lettore.u16(), "_falso": lettore.u16()}
                    salti_da_risolvere.extend(((i, "vero", i["_vero"]), (i, "falso", i["_falso"])))
                elif op == 9:
                    i = {"operazione": "restituisci", "valore": f"%{lettore.u16()}"}
                elif op == 12:
                    i = {"operazione": "salta_con", "_blocco": lettore.u16()}
                    i["argomenti"] = [f"%{lettore.u16()}" for _ in range(lettore.u8())]
                    salti_da_risolvere.append((i, "blocco", i["_blocco"]))
                elif op == 16:
                    i = {"operazione": "salta_somma", "valore": f"%{lettore.u16()}", "_sinistra": lettore.u16(), "_destra": lettore.u16()}
                    salti_da_risolvere.extend(((i, "sinistra", i["_sinistra"]), (i, "destra", i["_destra"])))
                elif op == 18:
                    i = {"operazione": "salta_se_con", "condizione": f"%{lettore.u16()}", "_vero": lettore.u16(), "_falso": lettore.u16()}
                    i["argomenti"] = [f"%{lettore.u16()}" for _ in range(lettore.u8())]
                    salti_da_risolvere.extend(((i, "vero", i["_vero"]), (i, "falso", i["_falso"])))
                else:
                    raise ValueError("operazione RIG1 sconosciuta")
                istruzioni.append(i)
            if lettore.p != fine_blocco:
                raise ValueError("dimensione blocco RIG1 incoerente")
            blocchi.append({"nome": nome_blocco, "istruzioni": istruzioni})
        if lettore.p != fine:
            raise ValueError("dimensione procedura RIG1 incoerente")
        nomi_blocchi = [b["nome"] for b in blocchi]
        for istruzione, campo, indice in salti_da_risolvere:
            if campo in istruzione and not campo.startswith("_"):
                continue
            if indice >= len(nomi_blocchi):
                raise ValueError("destinazione blocco RIG1 fuori indice")
            istruzione[campo] = nomi_blocchi[indice]
            istruzione.pop(f"_{campo}", None)
        salti_da_risolvere.clear()
        procedure.append({"nome": nome, "categoria": "funzione" if categoria_codice == 1 else "procedura", "parametri": parametri, "risultato": risultato, "effetti": [], "blocchi": blocchi})
    if lettore.p != len(dati):
        raise ValueError("byte residui RIG1")
    nomi_procedure = [p["nome"] for p in procedure]
    for istruzione in chiamate_da_risolvere:
        indice = istruzione.pop("_procedura")
        if indice >= len(nomi_procedure):
            raise ValueError("procedura RIG1 fuori indice")
        istruzione["procedura"] = nomi_procedure[indice]
    documento = {"formato": "RI-generale-v1", "procedure": procedure}
    valida_ri(documento)
    return documento


def esegui_ri(
    documento: dict[str, Any], nome: str,
    argomenti: tuple[int | tuple[int, int], ...],
) -> int | tuple[int, int]:
    tabella = {p["nome"]: p for p in documento["procedure"]}
    proc = tabella[nome]
    blocchi = {b["nome"]: b for b in proc["blocchi"]}
    corrente = "ingresso"
    argomenti_blocco: tuple[int | tuple[int, int], ...] = ()
    valori: dict[str, int | bool | tuple[int, int]] = {}
    while True:
        for istruzione in blocchi[corrente]["istruzioni"]:
            op = istruzione["operazione"]
            if op == "parametro_blocco": valori[istruzione["destinazione"]] = argomenti_blocco[istruzione["indice"]]
            elif op == "parametro": valori[istruzione["destinazione"]] = argomenti[istruzione["indice"]]
            elif op == "costante": valori[istruzione["destinazione"]] = istruzione["valore"]
            elif op == "costante_vettore_compatto": valori[istruzione["destinazione"]] = istruzione["descrittore"]
            elif op == "inizializza_vettore_posseduto": valori[istruzione["destinazione"]] = istruzione["parola"]
            elif op == "somma": valori[istruzione["destinazione"]] = int(valori[istruzione["operandi"][0]]) + int(valori[istruzione["operandi"][1]])
            elif op == "moltiplica": valori[istruzione["destinazione"]] = int(valori[istruzione["operandi"][0]]) * int(valori[istruzione["operandi"][1]])
            elif op == "sottrai":
                a, b = (int(valori[x]) for x in istruzione["operandi"])
                if a < b: raise RuntimeError("sottopasso RI")
                valori[istruzione["destinazione"]] = a - b
            elif op == "confronta_uguale": valori[istruzione["destinazione"]] = valori[istruzione["operandi"][0]] == valori[istruzione["operandi"][1]]
            elif op == "confronta_minore_senza_segno": valori[istruzione["destinazione"]] = int(valori[istruzione["operandi"][0]]) < int(valori[istruzione["operandi"][1]])
            elif op == "forma_prodotto": valori[istruzione["destinazione"]] = tuple(int(valori[x]) for x in istruzione["operandi"])
            elif op == "componente_prodotto": valori[istruzione["destinazione"]] = valori[istruzione["operando"]][istruzione["indice"]]  # type: ignore[index]
            elif op == "elemento_coppia_totalizzato":
                indice = int(valori[istruzione["indice"]])
                valori[istruzione["destinazione"]] = (
                    istruzione["primo"] if indice == 0
                    else istruzione["secondo"] if indice == 1
                    else istruzione["ripiego"]
                )
            elif op == "elemento_prodotto_totalizzato":
                indice = int(valori[istruzione["indice"]])
                prodotto = valori[istruzione["prodotto"]]
                valori[istruzione["destinazione"]] = (
                    prodotto[0] if indice == 0  # type: ignore[index]
                    else prodotto[1] if indice == 1  # type: ignore[index]
                    else istruzione["ripiego"]
                )
            elif op == "elemento_vettore_totalizzato":
                indice = int(valori[istruzione["indice"]])
                descrittore = int(valori[istruzione["vettore"]])
                lunghezza = (descrittore >> 48) & 0xFF
                valori[istruzione["destinazione"]] = (
                    (descrittore >> (indice * 16)) & 0xFFFF
                    if indice < lunghezza
                    else istruzione["ripiego"]
                )
            elif op == "elemento_vettore_posseduto_totalizzato":
                indice = int(valori[istruzione["indice"]])
                parola_posseduta = int(valori[istruzione["proprietario"]])
                valori[istruzione["destinazione"]] = (
                    (parola_posseduta >> (indice * 16)) & 0xFFFF
                    if indice < 4 else istruzione["ripiego"]
                )
            elif op == "elemento_prestito_immutabile_totalizzato":
                indice = int(valori[istruzione["indice"]])
                parola_prestata = int(valori[istruzione["prestito"]])
                valori[istruzione["destinazione"]] = (
                    (parola_prestata >> (indice * 16)) & 0xFFFF
                    if indice < 4 else istruzione["ripiego"]
                )
            elif op == "inietta_somma": valori[istruzione["destinazione"]] = (istruzione["lato"], int(valori[istruzione["operando"]]))
            elif op == "chiama":
                valori_chiamata = tuple(valori[x] for x in istruzione["argomenti"])
                valori[istruzione["destinazione"]] = esegui_ri(
                    documento, istruzione["procedura"], valori_chiamata  # type: ignore[arg-type]
                )
            elif op == "salta_se":
                corrente = istruzione["vero"] if valori[istruzione["condizione"]] else istruzione["falso"]
                break
            elif op == "salta":
                argomenti_blocco = ()
                corrente = istruzione["blocco"]
                break
            elif op == "salta_con":
                argomenti_blocco = tuple(valori[x] for x in istruzione["argomenti"])  # type: ignore[assignment]
                corrente = istruzione["blocco"]
                break
            elif op == "salta_se_con":
                argomenti_blocco = tuple(valori[x] for x in istruzione["argomenti"])  # type: ignore[assignment]
                corrente = istruzione["vero"] if valori[istruzione["condizione"]] else istruzione["falso"]
                break
            elif op == "salta_somma":
                lato, contenuto = valori[istruzione["valore"]]  # type: ignore[misc]
                argomenti_blocco = (int(contenuto),)
                corrente = istruzione["sinistra"] if lato == 0 else istruzione["destra"]
                break
            elif op == "restituisci":
                risultato = valori[istruzione["valore"]]
                if proc["risultato"] in (
                    "Somma[Intero,Intero]",
                    "Prodotto[Intero,Intero]",
                ):
                    assert isinstance(risultato, tuple) and len(risultato) == 2
                    return (int(risultato[0]), int(risultato[1]))
                return int(risultato)


def parola(n: int) -> bytes:
    return struct.pack("<I", n)


class A64DaRI:
    def __init__(self, documento: dict[str, Any]) -> None:
        self.documento = documento
        self.codice = bytearray()
        self.etichette: dict[str, int] = {}
        self.chiamate: list[tuple[int, str]] = []
        self.salti: list[tuple[int, str, str]] = []

    def emetti(self, n: int) -> None: self.codice += parola(n)

    def carica(self, registro: int, slot: int) -> None:
        imm9 = (-16 * (slot + 1)) & 0x1FF
        self.emetti(0xF8400000 | (imm9 << 12) | (29 << 5) | registro)

    def salva(self, registro: int, slot: int) -> None:
        imm9 = (-16 * (slot + 1)) & 0x1FF
        self.emetti(0xF8000000 | (imm9 << 12) | (29 << 5) | registro)

    def carica_immediato64(self, registro: int, valore: int) -> None:
        self.emetti(0xD2800000 | ((valore & 0xFFFF) << 5) | registro)
        for mezzo in range(1, 4):
            self.emetti(0xF2800000 | (mezzo << 21) | (((valore >> (16 * mezzo)) & 0xFFFF) << 5) | registro)

    def costruisci(self) -> tuple[bytes, dict[str, int]]:
        self.etichette["_inizio"] = 0
        self.chiamate.append((len(self.codice), "principale")); self.emetti(0x94000000)
        self.emetti(0xD2800030); self.emetti(0xD4001001)
        firme_parametri = {p["nome"]: p["parametri"] for p in self.documento["procedure"]}
        for proc in self.documento["procedure"]:
            registri_parametro = sum(
                2 if tipo == "Somma[Intero,Intero]" else 1
                for tipo in proc["parametri"]
            )
            if registri_parametro > 8:
                raise RuntimeError("la parte posteriore AArch64 iniziale ammette al massimo otto parametri")
            self.etichette[proc["nome"]] = len(self.codice)
            destinazioni = [i["destinazione"] for b in proc["blocchi"] for i in b["istruzioni"] if "destinazione" in i]
            slot = {nome: indice for indice, nome in enumerate(destinazioni)}
            tipi_destinazioni = {
                i["destinazione"]: i.get("tipo")
                for b in proc["blocchi"] for i in b["istruzioni"]
                if "destinazione" in i
            }
            parametri_blocchi = {
                b["nome"]: [i["destinazione"] for i in b["istruzioni"] if i["operazione"] == "parametro_blocco"]
                for b in proc["blocchi"]
            }
            if len(slot) > 16:
                raise RuntimeError("oltre sedici valori virtuali nel profilo")
            base_parametri = len(slot)
            parametri_composti = sum(
                tipo == "Somma[Intero,Intero]" for tipo in proc["parametri"]
            )
            base_componenti_parametri = base_parametri + len(proc["parametri"])
            ha_composto = proc["risultato"] == "Somma[Intero,Intero]" or any(
                i.get("tipo") in ("Prodotto[Intero,Intero]", "Somma[Intero,Intero]")
                for b in proc["blocchi"] for i in b["istruzioni"]
            )
            base_componenti = base_componenti_parametri + parametri_composti
            if base_componenti > 32:
                raise RuntimeError("parametro oltre la portata del frame nel profilo")
            celle_composte_usate = [
                base_componenti + slot[i["destinazione"]]
                for b in proc["blocchi"]
                for i in b["istruzioni"]
                if "destinazione" in i
                and i.get("tipo") in ("Prodotto[Intero,Intero]", "Somma[Intero,Intero]")
            ]
            if celle_composte_usate and max(celle_composte_usate) >= 32:
                raise RuntimeError("componente oltre la portata del frame nel profilo")
            frame = 16 * (
                len(slot) + len(proc["parametri"]) + parametri_composti
                + (len(slot) if ha_composto else 0)
            )
            self.emetti(0xA9BE7BFD); self.emetti(0xA90153F3); self.emetti(0x910003FD)
            self.emetti(0xAA0003F3)
            if frame: self.emetti(0xD10003FF | (frame << 10))
            registro = 0
            composto = 0
            for indice, tipo_parametro in enumerate(proc["parametri"]):
                self.salva(registro, base_parametri + indice)
                registro += 1
                if tipo_parametro == "Somma[Intero,Intero]":
                    self.salva(registro, base_componenti_parametri + composto)
                    registro += 1
                    composto += 1
            for blocco in proc["blocchi"]:
                chiave = f"{proc['nome']}:{blocco['nome']}"
                self.etichette[chiave] = len(self.codice)
                for istruzione in blocco["istruzioni"]:
                    op = istruzione["operazione"]
                    if op == "parametro_blocco": pass
                    elif op == "parametro":
                        if istruzione["tipo"] == "Somma[Intero,Intero]":
                            indice_composto = sum(
                                tipo == "Somma[Intero,Intero]"
                                for tipo in proc["parametri"][:istruzione["indice"]]
                            )
                            self.carica(1, base_componenti_parametri + indice_composto)
                            self.salva(1, base_componenti + slot[istruzione["destinazione"]])
                        self.carica(0, base_parametri + istruzione["indice"])
                    elif op == "costante": self.emetti(0xD2800000 | (istruzione["valore"] << 5))
                    elif op == "costante_vettore_compatto": self.carica_immediato64(0, istruzione["descrittore"])
                    elif op == "inizializza_vettore_posseduto": self.carica_immediato64(0, istruzione["parola"])
                    elif op in ("somma", "sottrai", "moltiplica", "confronta_uguale", "confronta_minore_senza_segno"):
                        self.carica(1, slot[istruzione["operandi"][0]])
                        self.carica(0, slot[istruzione["operandi"][1]])
                        if op == "somma": self.emetti(0x8B000020)
                        elif op == "sottrai": self.emetti(0xCB000020)
                        elif op == "moltiplica": self.emetti(0x9B007C20)
                        elif op == "confronta_uguale": self.emetti(0xEB00003F); self.emetti(0x9A9F17E0)
                        else: self.emetti(0xEB00003F); self.emetti(0x9A9F27E0)
                    elif op == "forma_prodotto":
                        self.carica(0, slot[istruzione["operandi"][0]])
                        self.salva(0, slot[istruzione["destinazione"]])
                        self.carica(0, slot[istruzione["operandi"][1]])
                        self.salva(0, base_componenti + slot[istruzione["destinazione"]])
                    elif op == "componente_prodotto":
                        origine = slot[istruzione["operando"]]
                        self.carica(0, origine if istruzione["indice"] == 0 else base_componenti + origine)
                    elif op == "elemento_coppia_totalizzato":
                        self.emetti(0xD2800003 | (istruzione["ripiego"] << 5))
                        self.carica(2, slot[istruzione["indice"]])
                        self.emetti(0xD2800001 | (istruzione["secondo"] << 5))
                        self.emetti(0xD2800000 | (istruzione["primo"] << 5))
                        self.emetti(0xF100045F)
                        self.emetti(0x9A830023)
                        self.emetti(0xF100005F)
                        self.emetti(0x9A830000)
                    elif op == "elemento_prodotto_totalizzato":
                        origine = slot[istruzione["prodotto"]]
                        self.emetti(0xD2800003 | (istruzione["ripiego"] << 5))
                        self.carica(2, slot[istruzione["indice"]])
                        self.carica(1, base_componenti + origine)
                        self.carica(0, origine)
                        self.emetti(0xF100045F)
                        self.emetti(0x9A830023)
                        self.emetti(0xF100005F)
                        self.emetti(0x9A830000)
                    elif op == "elemento_vettore_totalizzato":
                        self.emetti(0xD2800003 | (istruzione["ripiego"] << 5))
                        self.carica(2, slot[istruzione["indice"]])
                        self.carica(0, slot[istruzione["vettore"]])
                        self.emetti(0xD370FC04)
                        self.emetti(0xEB04005F)
                        self.emetti(0xD37CEC41)
                        self.emetti(0x9AC12400)
                        self.emetti(0x92403C00)
                        self.emetti(0x9A833000)
                    elif op == "elemento_vettore_posseduto_totalizzato":
                        self.emetti(0xD2800003 | (istruzione["ripiego"] << 5))
                        self.carica(2, slot[istruzione["indice"]])
                        self.carica(0, slot[istruzione["proprietario"]])
                        self.emetti(0xD2800084)
                        self.emetti(0xEB04005F)
                        self.emetti(0xD37CEC41)
                        self.emetti(0x9AC12400)
                        self.emetti(0x92403C00)
                        self.emetti(0x9A833000)
                    elif op == "elemento_prestito_immutabile_totalizzato":
                        self.emetti(0xD2800003 | (istruzione["ripiego"] << 5))
                        self.carica(2, slot[istruzione["indice"]])
                        self.carica(0, slot[istruzione["prestito"]])
                        self.emetti(0xD2800084)
                        self.emetti(0xEB04005F)
                        self.emetti(0xD37CEC41)
                        self.emetti(0xF9400000)
                        self.emetti(0x9AC12400)
                        self.emetti(0x92403C00)
                        self.emetti(0x9A833000)
                    elif op == "inietta_somma":
                        self.emetti(0xD2800000 | (istruzione["lato"] << 5))
                        self.salva(0, slot[istruzione["destinazione"]])
                        self.carica(0, slot[istruzione["operando"]])
                        self.salva(0, base_componenti + slot[istruzione["destinazione"]])
                    elif op == "chiama":
                        tipi_argomenti = firme_parametri[istruzione["procedura"]]
                        registri_chiamata = sum(
                            2 if tipo == "Somma[Intero,Intero]" else 1
                            for tipo in tipi_argomenti
                        )
                        if registri_chiamata > 8:
                            raise RuntimeError("chiamata AArch64 con più di otto argomenti")
                        registro = 0
                        for argomento, tipo_argomento in zip(
                            istruzione["argomenti"], tipi_argomenti, strict=True
                        ):
                            if tipo_argomento == "PrestitoImmutabile[VettorePosseduto[Intero;4]]":
                                self.emetti(
                                    0xD10003A0
                                    | (((slot[argomento] + 1) * 16) << 10)
                                    | registro
                                )
                            else:
                                self.carica(registro, slot[argomento])
                            registro += 1
                            if tipo_argomento == "Somma[Intero,Intero]":
                                self.carica(registro, base_componenti + slot[argomento])
                                registro += 1
                        self.chiamate.append((len(self.codice), istruzione["procedura"])); self.emetti(0x94000000)
                        if istruzione["tipo"] == "Somma[Intero,Intero]":
                            self.salva(0, slot[istruzione["destinazione"]])
                            self.salva(1, base_componenti + slot[istruzione["destinazione"]])
                    elif op == "salta_se":
                        self.carica(0, slot[istruzione["condizione"]]); self.emetti(0xF100001F)
                        self.salti.append((len(self.codice), f"{proc['nome']}:{istruzione['vero']}", "ne")); self.emetti(0x54000001)
                        self.salti.append((len(self.codice), f"{proc['nome']}:{istruzione['falso']}", "b")); self.emetti(0x14000000)
                    elif op == "salta":
                        self.salti.append((len(self.codice), f"{proc['nome']}:{istruzione['blocco']}", "b")); self.emetti(0x14000000)
                    elif op == "salta_con":
                        for argomento, parametro in zip(istruzione["argomenti"], parametri_blocchi[istruzione["blocco"]], strict=True):
                            self.carica(0, slot[argomento]); self.salva(0, slot[parametro])
                            if tipi_destinazioni[parametro] == "Somma[Intero,Intero]":
                                self.carica(0, base_componenti + slot[argomento])
                                self.salva(0, base_componenti + slot[parametro])
                        self.salti.append((len(self.codice), f"{proc['nome']}:{istruzione['blocco']}", "b")); self.emetti(0x14000000)
                    elif op == "salta_se_con":
                        for argomento, parametro_vero, parametro_falso in zip(
                            istruzione["argomenti"],
                            parametri_blocchi[istruzione["vero"]],
                            parametri_blocchi[istruzione["falso"]],
                            strict=True,
                        ):
                            self.carica(0, slot[argomento])
                            self.salva(0, slot[parametro_vero])
                            self.salva(0, slot[parametro_falso])
                        self.carica(0, slot[istruzione["condizione"]]); self.emetti(0xF100001F)
                        self.salti.append((len(self.codice), f"{proc['nome']}:{istruzione['vero']}", "ne")); self.emetti(0x54000001)
                        self.salti.append((len(self.codice), f"{proc['nome']}:{istruzione['falso']}", "b")); self.emetti(0x14000000)
                    elif op == "salta_somma":
                        origine = slot[istruzione["valore"]]
                        sinistra = parametri_blocchi[istruzione["sinistra"]][0]
                        destra = parametri_blocchi[istruzione["destra"]][0]
                        self.carica(0, base_componenti + origine)
                        self.salva(0, slot[sinistra]); self.salva(0, slot[destra])
                        self.carica(0, origine); self.emetti(0xF100001F)
                        self.salti.append((len(self.codice), f"{proc['nome']}:{istruzione['destra']}", "ne")); self.emetti(0x54000001)
                        self.salti.append((len(self.codice), f"{proc['nome']}:{istruzione['sinistra']}", "b")); self.emetti(0x14000000)
                    elif op == "restituisci":
                        origine = slot[istruzione["valore"]]
                        self.carica(0, origine)
                        if proc["risultato"] == "Somma[Intero,Intero]":
                            self.carica(1, base_componenti + origine)
                        self.emetti(0x910003BF)
                        self.emetti(0xA94153F3); self.emetti(0xA8C27BFD); self.emetti(0xD65F03C0)
                    if "destinazione" in istruzione and op not in ("parametro_blocco", "forma_prodotto", "inietta_somma") and not (op == "chiama" and istruzione["tipo"] == "Somma[Intero,Intero]"): self.salva(0, slot[istruzione["destinazione"]])
        for posizione, destinazione in self.chiamate:
            delta = self.etichette[destinazione] - posizione
            unita = delta // 4
            if delta % 4 or not -(1 << 25) <= unita < (1 << 25):
                raise RuntimeError(f"chiamata AArch64 fuori portata: {destinazione}")
            self.codice[posizione:posizione + 4] = parola(0x94000000 | (unita & 0x03FFFFFF))
        for posizione, destinazione, tipo in self.salti:
            delta = self.etichette[destinazione] - posizione
            unita = delta // 4
            limite = 1 << (25 if tipo == "b" else 18)
            if delta % 4 or not -limite <= unita < limite:
                raise RuntimeError(f"salto AArch64 fuori portata: {destinazione}")
            if tipo == "b": codifica = 0x14000000 | (unita & 0x03FFFFFF)
            else: codifica = 0x54000001 | ((unita & 0x7FFFF) << 5)
            self.codice[posizione:posizione + 4] = parola(codifica)
        simboli = {n: p for n, p in self.etichette.items() if ":" not in n}
        return bytes(self.codice), simboli


def prova_negativi(ri: dict[str, Any]) -> None:
    casi: list[tuple[str, str, Any]] = []
    copia = json.loads(json.dumps(ri)); copia["formato"] = "RI-ignota"; casi.append(("formato", "TALE-E-RI-FORMATO-001", copia))
    copia = json.loads(json.dumps(ri)); copia["procedure"][0]["blocchi"][0]["istruzioni"][0]["operazione"] = "illecita"; casi.append(("operazione", "TALE-E-RI-OPERAZIONE-001", copia))
    copia = json.loads(json.dumps(ri)); copia["procedure"][0]["blocchi"][0]["istruzioni"][-1]["condizione"] = "%inesistente"; casi.append(("uso", "TALE-E-RI-FLUSSO-001", copia))
    copia = json.loads(json.dumps(ri)); copia["procedure"][0]["blocchi"][0]["istruzioni"][-1]["vero"] = "assente"; casi.append(("salto", "TALE-E-RI-FLUSSO-001", copia))
    copia = json.loads(json.dumps(ri)); copia["procedure"][0]["effetti"] = ["File"]; casi.append(("effetto", "TALE-E-RI-EFFETTO-001", copia))
    for nome, atteso, caso in casi:
        try:
            valida_ri(caso)
        except ErroreRI as exc:
            if exc.codice != atteso: raise AssertionError(f"{nome}: {exc.codice}, atteso {atteso}") from exc
        else:
            raise AssertionError(f"{nome}: RI illecita accettata")


def prova_negativi_rig1(rig1: bytes) -> None:
    casi = [
        b"X" + rig1[1:],
        rig1[:-1],
        rig1 + b"\x00",
        rig1[:10] + b"\x02" + rig1[11:],
    ]
    for indice, caso in enumerate(casi):
        try:
            decodifica_ri_binaria(caso)
        except (ValueError, ErroreRI, UnicodeDecodeError):
            continue
        raise AssertionError(f"RIG1 ostile {indice} accettata")


def prova_negativi_unione(ri: dict[str, Any]) -> None:
    casi: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri))
    copia["procedure"][0]["blocchi"][1]["istruzioni"][-1]["argomenti"] = []
    casi.append(copia)
    copia = json.loads(json.dumps(ri))
    copia["procedure"][0]["blocchi"][3]["istruzioni"][0]["indice"] = 1
    casi.append(copia)
    copia = json.loads(json.dumps(ri))
    terminale = copia["procedure"][0]["blocchi"][1]["istruzioni"][-1]
    terminale["operazione"] = "salta"
    terminale.pop("argomenti")
    casi.append(copia)
    for indice, caso in enumerate(casi):
        try:
            valida_ri(caso)
        except ErroreRI:
            continue
        raise AssertionError(f"unione RI ostile {indice} accettata")


def prova_negativi_prodotto(ri: dict[str, Any]) -> None:
    casi: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri)); copia["procedure"][0]["blocchi"][0]["istruzioni"][2]["tipo"] = "Intero"; casi.append(copia)
    copia = json.loads(json.dumps(ri)); copia["procedure"][0]["blocchi"][0]["istruzioni"][3]["indice"] = 2; casi.append(copia)
    copia = json.loads(json.dumps(ri)); copia["procedure"][0]["blocchi"][0]["istruzioni"][3]["operando"] = "%1"; casi.append(copia)
    for indice, caso in enumerate(casi):
        try:
            valida_ri(caso)
        except ErroreRI:
            continue
        raise AssertionError(f"prodotto RI ostile {indice} accettato")


def prova_negativi_somma(ri: dict[str, Any]) -> None:
    casi: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri)); copia["procedure"][0]["blocchi"][0]["istruzioni"][1]["lato"] = 2; casi.append(copia)
    copia = json.loads(json.dumps(ri)); copia["procedure"][0]["blocchi"][0]["istruzioni"][2]["destra"] = "caso_sinistro"; casi.append(copia)
    copia = json.loads(json.dumps(ri)); copia["procedure"][0]["blocchi"][2]["istruzioni"].pop(0); casi.append(copia)
    for indice, caso in enumerate(casi):
        try:
            valida_ri(caso)
        except ErroreRI:
            continue
        raise AssertionError(f"somma RI ostile {indice} accettata")


def prova_negativi_prodotto_sorgente() -> None:
    casi = (
        "funzione scegli(i: Intero) restituisce Intero. restituisce elemento(coppia(20, 22), i, 0). "
        "funzione principale() restituisce Intero. restituisce scegli(0).",
        "funzione principale() restituisce Intero. restituisce elemento(coppia(20, 22), 2, 0).",
        "funzione principale() restituisce Intero. restituisce elemento(coppia(20, 22), 0, 1 più 1).",
    )
    for indice, sorgente in enumerate(casi):
        procedure = tale.analizza(sorgente)
        tale.verifica_tipi(procedure)
        try:
            tale0_centrale(procedure)
        except ValueError:
            pass
        else:
            raise AssertionError(f"prodotto sorgente fuori profilo {indice} accettato in TALE-0")
        try:
            abbassa_ri(procedure)
        except ValueError:
            continue
        raise AssertionError(f"prodotto sorgente fuori profilo {indice} abbassato in RIG1")


def prova_negativi_prodotto_nominato() -> None:
    casi = (
        "procedura principale() restituisce Intero. sia dati: Vettore = vettore(42). restituisce elemento(dati, 0, 9).",
        "procedura principale() restituisce Intero. sia dati: Vettore = vettore(7, 8, 42). restituisce elemento(dati, 2, 9).",
        "procedura principale() restituisce Intero. sia dati: Vettore = vettore(7, 42). restituisce elemento(dati, 0 più 1, 9).",
        "procedura principale() restituisce Intero. sia dati: Vettore = vettore(7, 42). sia altro: Vettore = vettore(1, 2). restituisce elemento(dati, 1, 9).",
        "procedura principale() restituisce Intero. sia dati: Vettore = vettore(7, 42). restituisce elemento(dati, 0, 0) più elemento(dati, 0, 0).",
    )
    for indice, sorgente in enumerate(casi):
        procedure = tale.analizza(sorgente)
        tale.verifica_tipi(procedure)
        try:
            tale0_centrale(procedure)
        except ValueError:
            pass
        else:
            raise AssertionError(f"prodotto nominato fuori profilo {indice} accettato in TALE-0")
        try:
            abbassa_ri(procedure)
        except ValueError:
            continue
        raise AssertionError(f"prodotto nominato fuori profilo {indice} abbassato in RIG1")


def main() -> int:
    argomenti = argparse.ArgumentParser()
    argomenti.add_argument("--run", action="store_true", help="firma ed esegue il Mach-O su Apple Silicon")
    opzioni = argomenti.parse_args()
    procedure = tale.analizza(VETTORE.read_text(encoding="utf-8"))
    tale.verifica_tipi(procedure)
    if any(p.categoria != "funzione" for p in procedure):
        raise AssertionError("il canone del nucleo deve contenere soltanto funzioni")
    semantica = tale0_centrale(procedure)
    ri = abbassa_ri(procedure)
    valida_ri(ri)
    rig1 = codifica_ri_binaria(ri)
    ri_decodificata = decodifica_ri_binaria(rig1)
    if ri_decodificata != ri or codifica_ri_binaria(ri_decodificata) != rig1:
        raise AssertionError("round-trip RIG1 non canonico")
    if esegui_ri(ri, "principale", ()) != 55:
        raise AssertionError("la RI non calcola fibonacci(10) = 55")
    prova_negativi(ri)
    prova_negativi_rig1(rig1)
    codice, simboli = A64DaRI(ri).costruisci()
    talo = tale.crea_talo(codice, simboli)
    validatore = carica("talo_nucleo_semantico", ROOT / "strumenti" / "verifica-talo.py")
    if not validatore.valida_talo(talo).ok:
        raise AssertionError("TALO prodotto dalla RI non valido")
    parole = [int.from_bytes(codice[i:i + 4], "little") for i in range(0, len(codice), 4)]
    if 0xCB000020 not in parole or not any((p & 0xFC000000) == 0x94000000 and p & 0x02000000 for p in parole):
        raise AssertionError("SUB o chiamata all'indietro assente")
    macho = tale.crea_macho(codice)
    sorgente_passaggio_compatto = VETTORE_PASSAGGIO_COMPATTO.read_text(
        encoding="utf-8"
    )
    procedure_passaggio_compatto = tale.analizza(sorgente_passaggio_compatto)
    tabella_passaggio_compatto = tale.verifica_tipi(
        procedure_passaggio_compatto
    )
    semantica_passaggio_compatto = tale0_centrale(
        procedure_passaggio_compatto
    )
    ri_passaggio_compatto = abbassa_ri(procedure_passaggio_compatto)
    valida_ri(ri_passaggio_compatto)
    rig1_passaggio_compatto = codifica_ri_binaria(ri_passaggio_compatto)
    ultimo_compatto, principale_compatto = ri_passaggio_compatto["procedure"]
    if (
        ultimo_compatto["parametri"] != ["VettoreCompatto[Intero]"]
        or [
            istruzione["operazione"]
            for istruzione in ultimo_compatto["blocchi"][0]["istruzioni"]
        ]
        != [
            "parametro", "costante", "elemento_vettore_totalizzato",
            "restituisci",
        ]
        or [
            istruzione["operazione"]
            for istruzione in principale_compatto["blocchi"][0]["istruzioni"]
        ]
        != ["costante_vettore_compatto", "chiama", "restituisci"]
        or decodifica_ri_binaria(rig1_passaggio_compatto)
        != ri_passaggio_compatto
        or len(rig1_passaggio_compatto) != 135
        or tale.valuta(tabella_passaggio_compatto, "principale", ()) != 42
        or esegui_ri(ri_passaggio_compatto, "principale", ()) != 42
    ):
        raise AssertionError("il vettore compatto non attraversa la chiamata")
    casi_passaggio_compatto: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri_passaggio_compatto)); copia["procedure"][0]["parametri"][0] = "Intero"; casi_passaggio_compatto.append(copia)
    copia = json.loads(json.dumps(ri_passaggio_compatto)); copia["procedure"][0]["blocchi"][0]["istruzioni"][0]["tipo"] = "Intero"; casi_passaggio_compatto.append(copia)
    copia = json.loads(json.dumps(ri_passaggio_compatto)); copia["procedure"][0]["blocchi"][0]["istruzioni"][2]["vettore"] = "%99"; casi_passaggio_compatto.append(copia)
    copia = json.loads(json.dumps(ri_passaggio_compatto)); copia["procedure"][1]["blocchi"][0]["istruzioni"][0]["descrittore"] |= 1 << 56; casi_passaggio_compatto.append(copia)
    copia = json.loads(json.dumps(ri_passaggio_compatto)); copia["procedure"][1]["blocchi"][0]["istruzioni"][1]["argomenti"] = []; casi_passaggio_compatto.append(copia)
    for indice, caso in enumerate(casi_passaggio_compatto):
        try:
            valida_ri(caso)
        except ErroreRI:
            continue
        raise AssertionError(
            f"passaggio di vettore compatto ostile {indice} accettato"
        )
    codice_passaggio_compatto, simboli_passaggio_compatto = A64DaRI(
        ri_passaggio_compatto
    ).costruisci()
    talo_passaggio_compatto = tale.crea_talo(
        codice_passaggio_compatto, simboli_passaggio_compatto
    )
    macho_passaggio_compatto = tale.crea_macho(codice_passaggio_compatto)
    sorgente_memoria_posseduta = VETTORE_MEMORIA_POSSEDUTA.read_text(
        encoding="utf-8"
    )
    procedure_memoria_posseduta = tale.analizza(sorgente_memoria_posseduta)
    tabella_memoria_posseduta = tale.verifica_tipi(procedure_memoria_posseduta)
    semantica_memoria_posseduta = tale0_centrale(procedure_memoria_posseduta)
    ri_memoria_posseduta = abbassa_ri(procedure_memoria_posseduta)
    valida_ri(ri_memoria_posseduta)
    rig1_memoria_posseduta = codifica_ri_binaria(ri_memoria_posseduta)
    istruzioni_memoria_posseduta = ri_memoria_posseduta["procedure"][0]["blocchi"][0]["istruzioni"]
    if (
        [istruzione["operazione"] for istruzione in istruzioni_memoria_posseduta]
        != [
            "inizializza_vettore_posseduto", "costante",
            "elemento_vettore_posseduto_totalizzato", "restituisci",
        ]
        or istruzioni_memoria_posseduta[0]["tipo"] != "VettorePosseduto[Intero;4]"
        or decodifica_ri_binaria(rig1_memoria_posseduta) != ri_memoria_posseduta
        or tale.valuta(tabella_memoria_posseduta, "principale", ()) != 42
        or esegui_ri(ri_memoria_posseduta, "principale", ()) != 42
    ):
        raise AssertionError("il vettore posseduto non attraversa la RIG1 comune")
    casi_memoria_posseduta: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri_memoria_posseduta)); copia["procedure"][0]["blocchi"][0]["istruzioni"][0]["tipo"] = "VettoreCompatto[Intero]"; casi_memoria_posseduta.append(copia)
    copia = json.loads(json.dumps(ri_memoria_posseduta)); copia["procedure"][0]["blocchi"][0]["istruzioni"][0]["parola"] = 1 << 64; casi_memoria_posseduta.append(copia)
    copia = json.loads(json.dumps(ri_memoria_posseduta)); copia["procedure"][0]["blocchi"][0]["istruzioni"][2]["proprietario"] = "%99"; casi_memoria_posseduta.append(copia)
    copia = json.loads(json.dumps(ri_memoria_posseduta)); copia["procedure"][0]["blocchi"][0]["istruzioni"][1]["tipo"] = "Logico"; casi_memoria_posseduta.append(copia)
    copia = json.loads(json.dumps(ri_memoria_posseduta)); copia["procedure"][0]["blocchi"][0]["istruzioni"][2] = {"operazione": "chiama", "destinazione": "%2", "tipo": "Intero", "procedura": "principale", "argomenti": ["%0"]}; casi_memoria_posseduta.append(copia)
    for indice, caso in enumerate(casi_memoria_posseduta):
        try:
            valida_ri(caso)
        except ErroreRI:
            continue
        raise AssertionError(f"vettore posseduto ostile {indice} accettato")
    codice_memoria_posseduta, simboli_memoria_posseduta = A64DaRI(
        ri_memoria_posseduta
    ).costruisci()
    talo_memoria_posseduta = tale.crea_talo(
        codice_memoria_posseduta, simboli_memoria_posseduta
    )
    macho_memoria_posseduta = tale.crea_macho(codice_memoria_posseduta)
    procedure_memoria_lunghezza = tale.analizza(
        VETTORE_MEMORIA_POSSEDUTA_LUNGHEZZA.read_text(encoding="utf-8")
    )
    tabella_memoria_lunghezza = tale.verifica_tipi(procedure_memoria_lunghezza)
    ri_memoria_lunghezza = abbassa_ri(procedure_memoria_lunghezza)
    valida_ri(ri_memoria_lunghezza)
    rig1_memoria_lunghezza = codifica_ri_binaria(ri_memoria_lunghezza)
    if (
        tale.valuta(tabella_memoria_lunghezza, "principale", ()) != 42
        or esegui_ri(ri_memoria_lunghezza, "principale", ()) != 42
        or decodifica_ri_binaria(rig1_memoria_lunghezza) != ri_memoria_lunghezza
    ):
        raise AssertionError("la lunghezza statica del vettore posseduto non vale quattro")
    codice_memoria_lunghezza, simboli_memoria_lunghezza = A64DaRI(
        ri_memoria_lunghezza
    ).costruisci()
    macho_memoria_lunghezza = tale.crea_macho(codice_memoria_lunghezza)
    ri_iterazione = {
        "formato": "RI-generale-v1",
        "procedure": [{
            "nome": "principale", "categoria": "funzione", "parametri": [],
            "risultato": "Intero", "effetti": [], "blocchi": [
                {"nome": "ingresso", "istruzioni": [
                    {"operazione": "costante", "destinazione": "%0", "tipo": "Intero", "valore": 0},
                    {"operazione": "costante", "destinazione": "%1", "tipo": "Intero", "valore": 7},
                    {"operazione": "costante", "destinazione": "%2", "tipo": "Intero", "valore": 21},
                    {"operazione": "salta_con", "blocco": "intestazione", "argomenti": ["%0", "%1", "%2"]},
                ]},
                {"nome": "intestazione", "istruzioni": [
                    {"operazione": "parametro_blocco", "destinazione": "%3", "tipo": "Intero", "indice": 0},
                    {"operazione": "parametro_blocco", "destinazione": "%4", "tipo": "Intero", "indice": 1},
                    {"operazione": "parametro_blocco", "destinazione": "%5", "tipo": "Intero", "indice": 2},
                    {"operazione": "confronta_minore_senza_segno", "destinazione": "%6", "tipo": "Logico", "operandi": ["%3", "%4"]},
                    {"operazione": "salta_se_con", "condizione": "%6", "vero": "corpo", "falso": "uscita", "argomenti": ["%3", "%4", "%5"]},
                ]},
                {"nome": "corpo", "istruzioni": [
                    {"operazione": "parametro_blocco", "destinazione": "%7", "tipo": "Intero", "indice": 0},
                    {"operazione": "parametro_blocco", "destinazione": "%8", "tipo": "Intero", "indice": 1},
                    {"operazione": "parametro_blocco", "destinazione": "%9", "tipo": "Intero", "indice": 2},
                    {"operazione": "somma", "destinazione": "%10", "tipo": "Intero", "operandi": ["%9", "%7"]},
                    {"operazione": "costante", "destinazione": "%11", "tipo": "Intero", "valore": 1},
                    {"operazione": "somma", "destinazione": "%12", "tipo": "Intero", "operandi": ["%7", "%11"]},
                    {"operazione": "salta_con", "blocco": "intestazione", "argomenti": ["%12", "%8", "%10"]},
                ]},
                {"nome": "uscita", "istruzioni": [
                    {"operazione": "parametro_blocco", "destinazione": "%13", "tipo": "Intero", "indice": 0},
                    {"operazione": "parametro_blocco", "destinazione": "%14", "tipo": "Intero", "indice": 1},
                    {"operazione": "parametro_blocco", "destinazione": "%15", "tipo": "Intero", "indice": 2},
                    {"operazione": "restituisci", "valore": "%15"},
                ]},
            ],
        }],
    }
    valida_ri(ri_iterazione)
    rig1_iterazione = codifica_ri_binaria(ri_iterazione)
    if (
        len(rig1_iterazione) != 230
        or decodifica_ri_binaria(rig1_iterazione) != ri_iterazione
        or esegui_ri(ri_iterazione, "principale", ()) != 42
    ):
        raise AssertionError("iterazione RIG1 non canonica o risultato diverso da 42")
    ri_iterazione_vuota = json.loads(json.dumps(ri_iterazione))
    ri_iterazione_vuota["procedure"][0]["blocchi"][0]["istruzioni"][0]["valore"] = 7
    ri_iterazione_vuota["procedure"][0]["blocchi"][0]["istruzioni"][1]["valore"] = 0
    if esegui_ri(ri_iterazione_vuota, "principale", ()) != 21:
        raise AssertionError("l'intervallo vuoto non conserva l'accumulatore")
    casi_iterazione: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri_iterazione)); copia["procedure"][0]["blocchi"][1]["istruzioni"][1]["indice"] = 2; casi_iterazione.append(copia)
    copia = json.loads(json.dumps(ri_iterazione)); copia["procedure"][0]["blocchi"][1]["istruzioni"][-1]["argomenti"].pop(); casi_iterazione.append(copia)
    copia = json.loads(json.dumps(ri_iterazione)); copia["procedure"][0]["blocchi"][1]["istruzioni"][-1]["vero"] = "assente"; casi_iterazione.append(copia)
    copia = json.loads(json.dumps(ri_iterazione)); copia["procedure"][0]["blocchi"][1]["istruzioni"][-2]["tipo"] = "Intero"; casi_iterazione.append(copia)
    for indice, caso in enumerate(casi_iterazione):
        try:
            valida_ri(caso)
        except ErroreRI:
            continue
        raise AssertionError(f"iterazione RI ostile {indice} accettata")
    codice_iterazione, simboli_iterazione = A64DaRI(ri_iterazione).costruisci()
    talo_iterazione = tale.crea_talo(codice_iterazione, simboli_iterazione)
    macho_iterazione = tale.crea_macho(codice_iterazione)
    if len(talo_iterazione) != 444:
        raise AssertionError("TALO iterativo non canonico")
    procedure_prodotto = tale.analizza(VETTORE_PRODOTTO.read_text(encoding="utf-8"))
    tale.verifica_tipi(procedure_prodotto)
    semantica_prodotto = tale0_centrale(procedure_prodotto)
    ri_prodotto = abbassa_ri(procedure_prodotto)
    valida_ri(ri_prodotto)
    rig1_prodotto = codifica_ri_binaria(ri_prodotto)
    if decodifica_ri_binaria(rig1_prodotto) != ri_prodotto:
        raise AssertionError("round-trip RIG1 del prodotto non canonico")
    if esegui_ri(ri_prodotto, "principale", ()) != 120:
        raise AssertionError("la RI non calcola fattoriale(5) = 120")
    codice_prodotto, simboli_prodotto = A64DaRI(ri_prodotto).costruisci()
    parole_prodotto = [int.from_bytes(codice_prodotto[i:i + 4], "little") for i in range(0, len(codice_prodotto), 4)]
    if 0x9B007C20 not in parole_prodotto:
        raise AssertionError("MUL AArch64 assente dal fattoriale")
    talo_prodotto = tale.crea_talo(codice_prodotto, simboli_prodotto)
    macho_prodotto = tale.crea_macho(codice_prodotto)
    procedure_unione = tale.analizza(VETTORE_UNIONE.read_text(encoding="utf-8"))
    tale.verifica_tipi(procedure_unione)
    semantica_unione = tale0_centrale(procedure_unione)
    ri_unione = abbassa_ri(procedure_unione)
    valida_ri(ri_unione)
    prova_negativi_unione(ri_unione)
    rig1_unione = codifica_ri_binaria(ri_unione)
    if decodifica_ri_binaria(rig1_unione) != ri_unione:
        raise AssertionError("round-trip RIG1 dell'unione non canonico")
    if esegui_ri(ri_unione, "principale", ()) != 42:
        raise AssertionError("la RI con valori fra blocchi non calcola 42")
    codice_unione, simboli_unione = A64DaRI(ri_unione).costruisci()
    talo_unione = tale.crea_talo(codice_unione, simboli_unione)
    macho_unione = tale.crea_macho(codice_unione)
    procedure_prodotto_sorgente = tale.analizza(VETTORE_PRODOTTO_SORGENTE.read_text(encoding="utf-8"))
    tale.verifica_tipi(procedure_prodotto_sorgente)
    semantica_prodotto_sorgente = tale0_centrale(procedure_prodotto_sorgente)
    ri_prodotto_sorgente = abbassa_ri(procedure_prodotto_sorgente)
    valida_ri(ri_prodotto_sorgente)
    prova_negativi_prodotto_sorgente()
    rig1_prodotto_sorgente = codifica_ri_binaria(ri_prodotto_sorgente)
    if decodifica_ri_binaria(rig1_prodotto_sorgente) != ri_prodotto_sorgente:
        raise AssertionError("round-trip RIG1 del prodotto sorgente non canonico")
    if esegui_ri(ri_prodotto_sorgente, "principale", ()) != 42:
        raise AssertionError("il prodotto sorgente abbassato non calcola 42")
    codice_prodotto_sorgente, simboli_prodotto_sorgente = A64DaRI(ri_prodotto_sorgente).costruisci()
    talo_prodotto_sorgente = tale.crea_talo(codice_prodotto_sorgente, simboli_prodotto_sorgente)
    macho_prodotto_sorgente = tale.crea_macho(codice_prodotto_sorgente)
    procedure_prodotto_nominato = tale.analizza(VETTORE_PRODOTTO_NOMINATO.read_text(encoding="utf-8"))
    tale.verifica_tipi(procedure_prodotto_nominato)
    semantica_prodotto_nominato = tale0_centrale(procedure_prodotto_nominato)
    ri_prodotto_nominato = abbassa_ri(procedure_prodotto_nominato)
    valida_ri(ri_prodotto_nominato)
    prova_negativi_prodotto_nominato()
    rig1_prodotto_nominato = codifica_ri_binaria(ri_prodotto_nominato)
    if decodifica_ri_binaria(rig1_prodotto_nominato) != ri_prodotto_nominato:
        raise AssertionError("round-trip RIG1 del prodotto nominato non canonico")
    if esegui_ri(ri_prodotto_nominato, "principale", ()) != 42:
        raise AssertionError("il prodotto nominato abbassato non calcola 42")
    codice_prodotto_nominato, simboli_prodotto_nominato = A64DaRI(ri_prodotto_nominato).costruisci()
    talo_prodotto_nominato = tale.crea_talo(codice_prodotto_nominato, simboli_prodotto_nominato)
    macho_prodotto_nominato = tale.crea_macho(codice_prodotto_nominato)
    procedure_prodotto_riusato = tale.analizza(VETTORE_PRODOTTO_RIUSATO.read_text(encoding="utf-8"))
    tale.verifica_tipi(procedure_prodotto_riusato)
    semantica_prodotto_riusato = tale0_centrale(procedure_prodotto_riusato)
    ri_prodotto_riusato = abbassa_ri(procedure_prodotto_riusato)
    valida_ri(ri_prodotto_riusato)
    istruzioni_riuso = ri_prodotto_riusato["procedure"][0]["blocchi"][0]["istruzioni"]
    if sum(i["operazione"] == "forma_prodotto" for i in istruzioni_riuso) != 1:
        raise AssertionError("il prodotto riusato deve essere costruito una sola volta")
    if sum(i["operazione"] == "componente_prodotto" for i in istruzioni_riuso) != 2:
        raise AssertionError("il prodotto riusato richiede due proiezioni")
    rig1_prodotto_riusato = codifica_ri_binaria(ri_prodotto_riusato)
    if decodifica_ri_binaria(rig1_prodotto_riusato) != ri_prodotto_riusato:
        raise AssertionError("round-trip RIG1 del prodotto riusato non canonico")
    if esegui_ri(ri_prodotto_riusato, "principale", ()) != 42:
        raise AssertionError("il prodotto riusato abbassato non calcola 42")
    codice_prodotto_riusato, simboli_prodotto_riusato = A64DaRI(ri_prodotto_riusato).costruisci()
    talo_prodotto_riusato = tale.crea_talo(codice_prodotto_riusato, simboli_prodotto_riusato)
    macho_prodotto_riusato = tale.crea_macho(codice_prodotto_riusato)
    procedure_prodotto_calcolato = tale.analizza(VETTORE_PRODOTTO_CALCOLATO.read_text(encoding="utf-8"))
    tale.verifica_tipi(procedure_prodotto_calcolato)
    semantica_prodotto_calcolato = tale0_centrale(procedure_prodotto_calcolato)
    ri_prodotto_calcolato = abbassa_ri(procedure_prodotto_calcolato)
    valida_ri(ri_prodotto_calcolato)
    istruzioni_calcolate = ri_prodotto_calcolato["procedure"][0]["blocchi"][0]["istruzioni"]
    operazioni_calcolate = [istruzione["operazione"] for istruzione in istruzioni_calcolate]
    if operazioni_calcolate != [
        "costante", "costante", "somma", "costante", "costante", "moltiplica",
        "forma_prodotto", "componente_prodotto", "restituisci",
    ]:
        raise AssertionError("ordine RI delle componenti calcolate non canonico")
    rig1_prodotto_calcolato = codifica_ri_binaria(ri_prodotto_calcolato)
    if decodifica_ri_binaria(rig1_prodotto_calcolato) != ri_prodotto_calcolato:
        raise AssertionError("round-trip RIG1 del prodotto calcolato non canonico")
    if esegui_ri(ri_prodotto_calcolato, "principale", ()) != 42:
        raise AssertionError("il prodotto calcolato abbassato non calcola 42")
    codice_prodotto_calcolato, simboli_prodotto_calcolato = A64DaRI(ri_prodotto_calcolato).costruisci()
    talo_prodotto_calcolato = tale.crea_talo(codice_prodotto_calcolato, simboli_prodotto_calcolato)
    macho_prodotto_calcolato = tale.crea_macho(codice_prodotto_calcolato)
    procedure_prodotto_con_legame = tale.analizza(VETTORE_PRODOTTO_CON_LEGAME.read_text(encoding="utf-8"))
    tale.verifica_tipi(procedure_prodotto_con_legame)
    semantica_prodotto_con_legame = tale0_centrale(procedure_prodotto_con_legame)
    ri_prodotto_con_legame = abbassa_ri(procedure_prodotto_con_legame)
    valida_ri(ri_prodotto_con_legame)
    istruzioni_con_legame = ri_prodotto_con_legame["procedure"][0]["blocchi"][0]["istruzioni"]
    if [istruzione["operazione"] for istruzione in istruzioni_con_legame] != [
        "costante", "costante", "somma", "costante", "moltiplica",
        "forma_prodotto", "componente_prodotto", "restituisci",
    ]:
        raise AssertionError("ordine RI del prodotto con legame non canonico")
    if (
        istruzioni_con_legame[0].get("valore") != 20
        or istruzioni_con_legame[2].get("operandi") != ["%0", "%1"]
        or istruzioni_con_legame[4].get("operandi") != ["%0", "%3"]
    ):
        raise AssertionError("il legame Intero non è condiviso dal medesimo valore virtuale")
    rig1_prodotto_con_legame = codifica_ri_binaria(ri_prodotto_con_legame)
    if decodifica_ri_binaria(rig1_prodotto_con_legame) != ri_prodotto_con_legame:
        raise AssertionError("round-trip RIG1 del prodotto con legame non canonico")
    if esegui_ri(ri_prodotto_con_legame, "principale", ()) != 42:
        raise AssertionError("il prodotto con legame abbassato non calcola 42")
    codice_prodotto_con_legame, simboli_prodotto_con_legame = A64DaRI(ri_prodotto_con_legame).costruisci()
    talo_prodotto_con_legame = tale.crea_talo(codice_prodotto_con_legame, simboli_prodotto_con_legame)
    macho_prodotto_con_legame = tale.crea_macho(codice_prodotto_con_legame)
    procedure_prodotto_con_due_legami = tale.analizza(VETTORE_PRODOTTO_CON_DUE_LEGAMI.read_text(encoding="utf-8"))
    tale.verifica_tipi(procedure_prodotto_con_due_legami)
    semantica_prodotto_con_due_legami = tale0_centrale(procedure_prodotto_con_due_legami)
    ri_prodotto_con_due_legami = abbassa_ri(procedure_prodotto_con_due_legami)
    valida_ri(ri_prodotto_con_due_legami)
    istruzioni_con_due_legami = ri_prodotto_con_due_legami["procedure"][0]["blocchi"][0]["istruzioni"]
    if [istruzione["operazione"] for istruzione in istruzioni_con_due_legami] != [
        "costante", "costante", "somma", "somma", "costante", "moltiplica",
        "forma_prodotto", "componente_prodotto", "restituisci",
    ]:
        raise AssertionError("ordine RI del prodotto con due legami non canonico")
    if (
        istruzioni_con_due_legami[2].get("operandi") != ["%0", "%1"]
        or istruzioni_con_due_legami[3].get("operandi") != ["%0", "%2"]
        or istruzioni_con_due_legami[5].get("operandi") != ["%2", "%4"]
    ):
        raise AssertionError("i due legami Intero non condividono i valori virtuali attesi")
    rig1_prodotto_con_due_legami = codifica_ri_binaria(ri_prodotto_con_due_legami)
    if decodifica_ri_binaria(rig1_prodotto_con_due_legami) != ri_prodotto_con_due_legami:
        raise AssertionError("round-trip RIG1 del prodotto con due legami non canonico")
    if esegui_ri(ri_prodotto_con_due_legami, "principale", ()) != 42:
        raise AssertionError("il prodotto con due legami abbassato non calcola 42")
    codice_prodotto_con_due_legami, simboli_prodotto_con_due_legami = A64DaRI(ri_prodotto_con_due_legami).costruisci()
    talo_prodotto_con_due_legami = tale.crea_talo(codice_prodotto_con_due_legami, simboli_prodotto_con_due_legami)
    macho_prodotto_con_due_legami = tale.crea_macho(codice_prodotto_con_due_legami)
    procedure_prodotto_con_parametro = tale.analizza(VETTORE_PRODOTTO_CON_PARAMETRO.read_text(encoding="utf-8"))
    tale.verifica_tipi(procedure_prodotto_con_parametro)
    semantica_prodotto_con_parametro = tale0_centrale(procedure_prodotto_con_parametro)
    ri_prodotto_con_parametro = abbassa_ri(procedure_prodotto_con_parametro)
    valida_ri(ri_prodotto_con_parametro)
    istruzioni_ausiliaria = ri_prodotto_con_parametro["procedure"][0]["blocchi"][0]["istruzioni"]
    istruzioni_principale = ri_prodotto_con_parametro["procedure"][1]["blocchi"][0]["istruzioni"]
    if [istruzione["operazione"] for istruzione in istruzioni_ausiliaria] != [
        "parametro", "costante", "somma", "somma", "forma_prodotto",
        "componente_prodotto", "restituisci",
    ]:
        raise AssertionError("ordine RI del prodotto parametrico non canonico")
    if (
        istruzioni_ausiliaria[0].get("indice") != 0
        or istruzioni_ausiliaria[2].get("operandi") != ["%0", "%1"]
        or istruzioni_ausiliaria[3].get("operandi") != ["%0", "%2"]
        or istruzioni_ausiliaria[4].get("operandi") != ["%3", "%2"]
        or [istruzione["operazione"] for istruzione in istruzioni_principale]
        != ["costante", "chiama", "restituisci"]
        or istruzioni_principale[1].get("procedura") != "calcola"
        or istruzioni_principale[1].get("argomenti") != ["%0"]
    ):
        raise AssertionError("parametro, legame o chiamata non condividono i valori attesi")
    rig1_prodotto_con_parametro = codifica_ri_binaria(ri_prodotto_con_parametro)
    if decodifica_ri_binaria(rig1_prodotto_con_parametro) != ri_prodotto_con_parametro:
        raise AssertionError("round-trip RIG1 del prodotto parametrico non canonico")
    if esegui_ri(ri_prodotto_con_parametro, "principale", ()) != 42:
        raise AssertionError("il prodotto parametrico abbassato non calcola 42")
    codice_prodotto_con_parametro, simboli_prodotto_con_parametro = A64DaRI(
        ri_prodotto_con_parametro
    ).costruisci()
    talo_prodotto_con_parametro = tale.crea_talo(
        codice_prodotto_con_parametro, simboli_prodotto_con_parametro
    )
    macho_prodotto_con_parametro = tale.crea_macho(codice_prodotto_con_parametro)
    procedure_prodotto_con_due_parametri = tale.analizza(VETTORE_PRODOTTO_CON_DUE_PARAMETRI.read_text(encoding="utf-8"))
    tale.verifica_tipi(procedure_prodotto_con_due_parametri)
    semantica_prodotto_con_due_parametri = tale0_centrale(procedure_prodotto_con_due_parametri)
    ri_prodotto_con_due_parametri = abbassa_ri(procedure_prodotto_con_due_parametri)
    valida_ri(ri_prodotto_con_due_parametri)
    istruzioni_ausiliaria_due_parametri = ri_prodotto_con_due_parametri["procedure"][0]["blocchi"][0]["istruzioni"]
    istruzioni_principale_due_parametri = ri_prodotto_con_due_parametri["procedure"][1]["blocchi"][0]["istruzioni"]
    if [istruzione["operazione"] for istruzione in istruzioni_ausiliaria_due_parametri] != [
        "parametro", "parametro", "somma", "somma", "forma_prodotto",
        "componente_prodotto", "restituisci",
    ]:
        raise AssertionError("ordine RI del prodotto con due parametri non canonico")
    if (
        [istruzioni_ausiliaria_due_parametri[i].get("indice") for i in (0, 1)] != [0, 1]
        or istruzioni_ausiliaria_due_parametri[2].get("operandi") != ["%0", "%1"]
        or istruzioni_ausiliaria_due_parametri[3].get("operandi") != ["%2", "%0"]
        or istruzioni_ausiliaria_due_parametri[4].get("operandi") != ["%3", "%1"]
        or [istruzione["operazione"] for istruzione in istruzioni_principale_due_parametri]
        != ["costante", "costante", "chiama", "restituisci"]
        or istruzioni_principale_due_parametri[2].get("procedura") != "calcola"
        or istruzioni_principale_due_parametri[2].get("argomenti") != ["%0", "%1"]
    ):
        raise AssertionError("i due parametri, il legame o la chiamata non conservano ordine e valori")
    rig1_prodotto_con_due_parametri = codifica_ri_binaria(ri_prodotto_con_due_parametri)
    if decodifica_ri_binaria(rig1_prodotto_con_due_parametri) != ri_prodotto_con_due_parametri:
        raise AssertionError("round-trip RIG1 del prodotto con due parametri non canonico")
    if esegui_ri(ri_prodotto_con_due_parametri, "principale", ()) != 42:
        raise AssertionError("il prodotto con due parametri abbassato non calcola 42")
    codice_prodotto_con_due_parametri, simboli_prodotto_con_due_parametri = A64DaRI(
        ri_prodotto_con_due_parametri
    ).costruisci()
    talo_prodotto_con_due_parametri = tale.crea_talo(
        codice_prodotto_con_due_parametri, simboli_prodotto_con_due_parametri
    )
    macho_prodotto_con_due_parametri = tale.crea_macho(codice_prodotto_con_due_parametri)
    procedure_prodotto_composto = tale.analizza(VETTORE_PRODOTTO_COMPOSTO.read_text(encoding="utf-8"))
    tale.verifica_tipi(procedure_prodotto_composto)
    semantica_prodotto_composto = tale0_centrale(procedure_prodotto_composto)
    ri_prodotto_composto = abbassa_ri(procedure_prodotto_composto)
    valida_ri(ri_prodotto_composto)
    istruzioni_trasformatore = ri_prodotto_composto["procedure"][1]["blocchi"][0]["istruzioni"]
    istruzioni_principale_composto = ri_prodotto_composto["procedure"][2]["blocchi"][0]["istruzioni"]
    if [istruzione["operazione"] for istruzione in istruzioni_trasformatore] != [
        "parametro", "costante", "somma", "restituisci",
    ]:
        raise AssertionError("ordine RI della procedura trasformatrice non canonico")
    if (
        [istruzione["operazione"] for istruzione in istruzioni_principale_composto]
        != ["costante", "costante", "chiama", "chiama", "restituisci"]
        or istruzioni_principale_composto[2].get("procedura") != "calcola"
        or istruzioni_principale_composto[2].get("argomenti") != ["%0", "%1"]
        or istruzioni_principale_composto[3].get("procedura") != "incrementa"
        or istruzioni_principale_composto[3].get("argomenti")
        != [istruzioni_principale_composto[2].get("destinazione")]
    ):
        raise AssertionError("il risultato della chiamata interna non alimenta la chiamata esterna")
    rig1_prodotto_composto = codifica_ri_binaria(ri_prodotto_composto)
    if decodifica_ri_binaria(rig1_prodotto_composto) != ri_prodotto_composto:
        raise AssertionError("round-trip RIG1 del prodotto composto non canonico")
    if esegui_ri(ri_prodotto_composto, "principale", ()) != 42:
        raise AssertionError("il prodotto composto abbassato non calcola 42")
    codice_prodotto_composto, simboli_prodotto_composto = A64DaRI(
        ri_prodotto_composto
    ).costruisci()
    talo_prodotto_composto = tale.crea_talo(
        codice_prodotto_composto, simboli_prodotto_composto
    )
    macho_prodotto_composto = tale.crea_macho(codice_prodotto_composto)
    procedure_prodotto_composto_nominato = tale.analizza(
        VETTORE_PRODOTTO_COMPOSTO_NOMINATO.read_text(encoding="utf-8")
    )
    tale.verifica_tipi(procedure_prodotto_composto_nominato)
    semantica_prodotto_composto_nominato = tale0_centrale(
        procedure_prodotto_composto_nominato
    )
    ri_prodotto_composto_nominato = abbassa_ri(procedure_prodotto_composto_nominato)
    valida_ri(ri_prodotto_composto_nominato)
    istruzioni_principale_composto_nominato = (
        ri_prodotto_composto_nominato["procedure"][2]["blocchi"][0]["istruzioni"]
    )
    operazioni_principale_composto_nominato = [
        istruzione["operazione"]
        for istruzione in istruzioni_principale_composto_nominato
    ]
    if operazioni_principale_composto_nominato != [
        "costante", "costante", "chiama", "chiama", "somma", "restituisci",
    ]:
        raise AssertionError("ordine RI del risultato composto nominato non canonico")
    if (
        istruzioni_principale_composto_nominato[2].get("procedura") != "calcola"
        or istruzioni_principale_composto_nominato[2].get("argomenti") != ["%0", "%1"]
        or istruzioni_principale_composto_nominato[3].get("procedura") != "incrementa"
        or istruzioni_principale_composto_nominato[3].get("argomenti") != ["%2"]
        or istruzioni_principale_composto_nominato[4].get("operandi") != ["%3", "%3"]
        or operazioni_principale_composto_nominato.count("chiama") != 2
    ):
        raise AssertionError("il legame non conserva una sola composizione riusata due volte")
    rig1_prodotto_composto_nominato = codifica_ri_binaria(
        ri_prodotto_composto_nominato
    )
    if decodifica_ri_binaria(rig1_prodotto_composto_nominato) != ri_prodotto_composto_nominato:
        raise AssertionError("round-trip RIG1 del risultato composto nominato non canonico")
    if esegui_ri(ri_prodotto_composto_nominato, "principale", ()) != 42:
        raise AssertionError("il risultato composto nominato abbassato non calcola 42")
    codice_prodotto_composto_nominato, simboli_prodotto_composto_nominato = A64DaRI(
        ri_prodotto_composto_nominato
    ).costruisci()
    talo_prodotto_composto_nominato = tale.crea_talo(
        codice_prodotto_composto_nominato, simboli_prodotto_composto_nominato
    )
    macho_prodotto_composto_nominato = tale.crea_macho(
        codice_prodotto_composto_nominato
    )
    procedure_due_risultati_calcolati = tale.analizza(
        VETTORE_DUE_RISULTATI_CALCOLATI.read_text(encoding="utf-8")
    )
    tale.verifica_tipi(procedure_due_risultati_calcolati)
    semantica_due_risultati_calcolati = tale0_centrale(
        procedure_due_risultati_calcolati
    )
    ri_due_risultati_calcolati = abbassa_ri(procedure_due_risultati_calcolati)
    valida_ri(ri_due_risultati_calcolati)
    istruzioni_due_risultati = (
        ri_due_risultati_calcolati["procedure"][2]["blocchi"][0]["istruzioni"]
    )
    if [istruzione["operazione"] for istruzione in istruzioni_due_risultati] != [
        "costante", "chiama", "costante", "chiama", "chiama", "restituisci",
    ]:
        raise AssertionError("ordine RI dei due risultati calcolati non canonico")
    if (
        istruzioni_due_risultati[1].get("procedura") != "incrementa"
        or istruzioni_due_risultati[1].get("argomenti") != ["%0"]
        or istruzioni_due_risultati[3].get("procedura") != "incrementa"
        or istruzioni_due_risultati[3].get("argomenti") != ["%2"]
        or istruzioni_due_risultati[4].get("procedura") != "calcola"
        or istruzioni_due_risultati[4].get("argomenti") != ["%1", "%3"]
    ):
        raise AssertionError("i due risultati calcolati non restano distinti nella chiamata")
    rig1_due_risultati_calcolati = codifica_ri_binaria(
        ri_due_risultati_calcolati
    )
    if decodifica_ri_binaria(rig1_due_risultati_calcolati) != ri_due_risultati_calcolati:
        raise AssertionError("round-trip RIG1 dei due risultati calcolati non canonico")
    if esegui_ri(ri_due_risultati_calcolati, "principale", ()) != 42:
        raise AssertionError("i due risultati calcolati abbassati non producono 42")
    codice_due_risultati_calcolati, simboli_due_risultati_calcolati = A64DaRI(
        ri_due_risultati_calcolati
    ).costruisci()
    talo_due_risultati_calcolati = tale.crea_talo(
        codice_due_risultati_calcolati, simboli_due_risultati_calcolati
    )
    macho_due_risultati_calcolati = tale.crea_macho(
        codice_due_risultati_calcolati
    )
    procedure_due_risultati_calcolati_nominati = tale.analizza(
        VETTORE_DUE_RISULTATI_CALCOLATI_NOMINATI.read_text(encoding="utf-8")
    )
    tale.verifica_tipi(procedure_due_risultati_calcolati_nominati)
    semantica_due_risultati_calcolati_nominati = tale0_centrale(
        procedure_due_risultati_calcolati_nominati
    )
    ri_due_risultati_calcolati_nominati = abbassa_ri(
        procedure_due_risultati_calcolati_nominati
    )
    valida_ri(ri_due_risultati_calcolati_nominati)
    istruzioni_due_risultati_nominati = (
        ri_due_risultati_calcolati_nominati["procedure"][2]["blocchi"][0]["istruzioni"]
    )
    if [istruzione["operazione"] for istruzione in istruzioni_due_risultati_nominati] != [
        "costante", "chiama", "costante", "chiama", "chiama", "restituisci",
    ]:
        raise AssertionError("ordine RI dei due risultati calcolati nominati non canonico")
    if (
        istruzioni_due_risultati_nominati[1].get("procedura") != "incrementa"
        or istruzioni_due_risultati_nominati[1].get("argomenti") != ["%0"]
        or istruzioni_due_risultati_nominati[3].get("procedura") != "incrementa"
        or istruzioni_due_risultati_nominati[3].get("argomenti") != ["%2"]
        or istruzioni_due_risultati_nominati[4].get("procedura") != "calcola"
        or istruzioni_due_risultati_nominati[4].get("argomenti") != ["%1", "%3"]
    ):
        raise AssertionError("i due legami non conservano risultati distinti e ordinati")
    rig1_due_risultati_calcolati_nominati = codifica_ri_binaria(
        ri_due_risultati_calcolati_nominati
    )
    if (
        decodifica_ri_binaria(rig1_due_risultati_calcolati_nominati)
        != ri_due_risultati_calcolati_nominati
        or rig1_due_risultati_calcolati_nominati != rig1_due_risultati_calcolati
    ):
        raise AssertionError("RIG1 dei due risultati calcolati nominati non canonica")
    if esegui_ri(ri_due_risultati_calcolati_nominati, "principale", ()) != 42:
        raise AssertionError("i due risultati calcolati nominati non producono 42")
    (
        codice_due_risultati_calcolati_nominati,
        simboli_due_risultati_calcolati_nominati,
    ) = A64DaRI(ri_due_risultati_calcolati_nominati).costruisci()
    talo_due_risultati_calcolati_nominati = tale.crea_talo(
        codice_due_risultati_calcolati_nominati,
        simboli_due_risultati_calcolati_nominati,
    )
    macho_due_risultati_calcolati_nominati = tale.crea_macho(
        codice_due_risultati_calcolati_nominati
    )
    sorgente_due_produttori_distinti = VETTORE_DUE_PRODUTTORI_DISTINTI.read_text(
        encoding="utf-8"
    )
    procedure_due_produttori_distinti = tale.analizza(
        sorgente_due_produttori_distinti
    )
    tale.verifica_tipi(procedure_due_produttori_distinti)
    semantica_due_produttori_distinti = tale0_centrale(
        procedure_due_produttori_distinti
    )
    ri_due_produttori_distinti = abbassa_ri(procedure_due_produttori_distinti)
    valida_ri(ri_due_produttori_distinti)
    istruzioni_due_produttori = (
        ri_due_produttori_distinti["procedure"][3]["blocchi"][0]["istruzioni"]
    )
    if [istruzione["operazione"] for istruzione in istruzioni_due_produttori] != [
        "costante", "chiama", "costante", "chiama", "chiama", "restituisci",
    ]:
        raise AssertionError("ordine RI dei due produttori distinti non canonico")
    if (
        istruzioni_due_produttori[1].get("procedura") != "incrementa"
        or istruzioni_due_produttori[1].get("argomenti") != ["%0"]
        or istruzioni_due_produttori[3].get("procedura") != "raddoppia"
        or istruzioni_due_produttori[3].get("argomenti") != ["%2"]
        or istruzioni_due_produttori[4].get("procedura") != "calcola"
        or istruzioni_due_produttori[4].get("argomenti") != ["%1", "%3"]
    ):
        raise AssertionError("la RI perde la provenienza dei due produttori distinti")
    rig1_due_produttori_distinti = codifica_ri_binaria(ri_due_produttori_distinti)
    if decodifica_ri_binaria(rig1_due_produttori_distinti) != ri_due_produttori_distinti:
        raise AssertionError("round-trip RIG1 dei due produttori distinti non canonico")
    if esegui_ri(ri_due_produttori_distinti, "principale", ()) != 42:
        raise AssertionError("i due produttori distinti non producono 42")
    procedure_due_produttori_invertiti = tale.analizza(
        sorgente_due_produttori_distinti.replace(
            "calcola(primo, secondo)", "calcola(secondo, primo)"
        )
    )
    tabella_due_produttori_invertiti = tale.verifica_tipi(
        procedure_due_produttori_invertiti
    )
    if tale.valuta(tabella_due_produttori_invertiti, "principale", ()) != 54:
        raise AssertionError("l'inversione dei due risultati non discrimina l'ordine")
    procedure_due_produttori_alias = tale.analizza(
        sorgente_due_produttori_distinti.replace(
            "raddoppia(11)", "incrementa(11)"
        )
    )
    tabella_due_produttori_alias = tale.verifica_tipi(
        procedure_due_produttori_alias
    )
    if tale.valuta(tabella_due_produttori_alias, "principale", ()) != 32:
        raise AssertionError("l'alias del secondo produttore non è discriminabile")
    codice_due_produttori_distinti, simboli_due_produttori_distinti = A64DaRI(
        ri_due_produttori_distinti
    ).costruisci()
    talo_due_produttori_distinti = tale.crea_talo(
        codice_due_produttori_distinti, simboli_due_produttori_distinti
    )
    macho_due_produttori_distinti = tale.crea_macho(
        codice_due_produttori_distinti
    )
    sorgente_riuso_risultato = VETTORE_RIUSO_RISULTATO.read_text(
        encoding="utf-8"
    )
    procedure_riuso_risultato = tale.analizza(sorgente_riuso_risultato)
    tale.verifica_tipi(procedure_riuso_risultato)
    semantica_riuso_risultato = tale0_centrale(procedure_riuso_risultato)
    ri_riuso_risultato = abbassa_ri(procedure_riuso_risultato)
    valida_ri(ri_riuso_risultato)
    istruzioni_riuso_risultato = (
        ri_riuso_risultato["procedure"][3]["blocchi"][0]["istruzioni"]
    )
    if [istruzione["operazione"] for istruzione in istruzioni_riuso_risultato] != [
        "costante", "chiama", "chiama", "chiama", "restituisci",
    ]:
        raise AssertionError("ordine RI del riuso interprocedurale non canonico")
    if (
        istruzioni_riuso_risultato[1].get("procedura") != "incrementa"
        or istruzioni_riuso_risultato[1].get("argomenti") != ["%0"]
        or istruzioni_riuso_risultato[2].get("procedura") != "aumenta"
        or istruzioni_riuso_risultato[2].get("argomenti") != ["%1"]
        or istruzioni_riuso_risultato[3].get("procedura") != "calcola"
        or istruzioni_riuso_risultato[3].get("argomenti") != ["%1", "%2"]
        or sum(
            istruzione.get("procedura") == "incrementa"
            for istruzione in istruzioni_riuso_risultato
        ) != 1
    ):
        raise AssertionError("la RI perde il riuso del primo risultato")
    rig1_riuso_risultato = codifica_ri_binaria(ri_riuso_risultato)
    if decodifica_ri_binaria(rig1_riuso_risultato) != ri_riuso_risultato:
        raise AssertionError("round-trip RIG1 del riuso interprocedurale non canonico")
    if esegui_ri(ri_riuso_risultato, "principale", ()) != 42:
        raise AssertionError("il riuso interprocedurale non produce 42")
    procedure_riuso_letterale = tale.analizza(
        sorgente_riuso_risultato.replace("aumenta(primo)", "aumenta(13)")
    )
    tabella_riuso_letterale = tale.verifica_tipi(procedure_riuso_letterale)
    if tale.valuta(tabella_riuso_letterale, "principale", ()) != 42:
        raise AssertionError("il letterale equivalente non conserva il valore 42")
    procedure_riuso_invertito = tale.analizza(
        sorgente_riuso_risultato.replace(
            "calcola(primo, secondo)", "calcola(secondo, primo)"
        )
    )
    tabella_riuso_invertito = tale.verifica_tipi(procedure_riuso_invertito)
    if tale.valuta(tabella_riuso_invertito, "principale", ()) != 45:
        raise AssertionError("l'inversione del riuso non discrimina l'ordine")
    codice_riuso_risultato, simboli_riuso_risultato = A64DaRI(
        ri_riuso_risultato
    ).costruisci()
    talo_riuso_risultato = tale.crea_talo(
        codice_riuso_risultato, simboli_riuso_risultato
    )
    macho_riuso_risultato = tale.crea_macho(codice_riuso_risultato)
    sorgente_ricomposizione = VETTORE_RICOMPOSIZIONE_DUE_CONSUMATORI.read_text(
        encoding="utf-8"
    )
    procedure_ricomposizione = tale.analizza(sorgente_ricomposizione)
    tale.verifica_tipi(procedure_ricomposizione)
    semantica_ricomposizione = tale0_centrale(procedure_ricomposizione)
    ri_ricomposizione = abbassa_ri(procedure_ricomposizione)
    valida_ri(ri_ricomposizione)
    istruzioni_ricomposizione = (
        ri_ricomposizione["procedure"][4]["blocchi"][0]["istruzioni"]
    )
    if [istruzione["operazione"] for istruzione in istruzioni_ricomposizione] != [
        "costante", "chiama", "chiama", "chiama", "chiama", "restituisci",
    ]:
        raise AssertionError("ordine RI della ricomposizione non canonico")
    if (
        istruzioni_ricomposizione[1].get("procedura") != "incrementa"
        or istruzioni_ricomposizione[1].get("argomenti") != ["%0"]
        or istruzioni_ricomposizione[2].get("procedura") != "aumenta"
        or istruzioni_ricomposizione[2].get("argomenti") != ["%1"]
        or istruzioni_ricomposizione[3].get("procedura") != "raddoppia"
        or istruzioni_ricomposizione[3].get("argomenti") != ["%1"]
        or istruzioni_ricomposizione[4].get("procedura") != "calcola"
        or istruzioni_ricomposizione[4].get("argomenti") != ["%2", "%3"]
        or sum(
            istruzione.get("procedura") == "incrementa"
            for istruzione in istruzioni_ricomposizione
        ) != 1
    ):
        raise AssertionError("la RI perde il diamante dei due consumatori")
    rig1_ricomposizione = codifica_ri_binaria(ri_ricomposizione)
    if decodifica_ri_binaria(rig1_ricomposizione) != ri_ricomposizione:
        raise AssertionError("round-trip RIG1 della ricomposizione non canonico")
    if esegui_ri(ri_ricomposizione, "principale", ()) != 42:
        raise AssertionError("la ricomposizione dei due consumatori non produce 42")
    casi_ricomposizione = (
        ("aumenta(origine)", "aumenta(9)", 42),
        ("calcola(primo, secondo)", "calcola(secondo, primo)", 48),
        ("calcola(primo, secondo)", "calcola(primo, primo)", 36),
        ("calcola(primo, secondo)", "calcola(secondo, secondo)", 54),
    )
    for originale, sostituzione, atteso in casi_ricomposizione:
        procedure_alterate = tale.analizza(
            sorgente_ricomposizione.replace(originale, sostituzione)
        )
        tabella_alterata = tale.verifica_tipi(procedure_alterate)
        if tale.valuta(tabella_alterata, "principale", ()) != atteso:
            raise AssertionError("il vettore di ricomposizione non discrimina il profilo")
    codice_ricomposizione, simboli_ricomposizione = A64DaRI(
        ri_ricomposizione
    ).costruisci()
    talo_ricomposizione = tale.crea_talo(
        codice_ricomposizione, simboli_ricomposizione
    )
    macho_ricomposizione = tale.crea_macho(codice_ricomposizione)
    sorgente_ventaglio_condizionale = (
        VETTORE_VENTAGLIO_CONDIZIONALE_DUE_CONSUMATORI.read_text(
            encoding="utf-8"
        )
    )
    procedure_ventaglio_condizionale = tale.analizza(
        sorgente_ventaglio_condizionale
    )
    tabella_ventaglio_condizionale = tale.verifica_tipi(
        procedure_ventaglio_condizionale
    )
    semantica_ventaglio_condizionale = tale0_centrale(
        procedure_ventaglio_condizionale
    )
    ri_ventaglio_condizionale = abbassa_ri(procedure_ventaglio_condizionale)
    valida_ri(ri_ventaglio_condizionale)
    blocchi_scegli = ri_ventaglio_condizionale["procedure"][3]["blocchi"]
    if [blocco["nome"] for blocco in blocchi_scegli] != [
        "ingresso", "caso_base", "caso_ricorsivo", "unione",
    ]:
        raise AssertionError("blocchi RI del ventaglio condizionale non canonici")
    if [
        [istruzione["operazione"] for istruzione in blocco["istruzioni"]]
        for blocco in blocchi_scegli
    ] != [
        ["parametro", "costante", "confronta_uguale", "salta_se"],
        ["parametro", "chiama", "salta_con"],
        ["parametro", "chiama", "salta_con"],
        ["parametro_blocco", "restituisci"],
    ]:
        raise AssertionError("flusso RI del ventaglio condizionale non canonico")
    chiamata_vera = blocchi_scegli[1]["istruzioni"][1]
    chiamata_falsa = blocchi_scegli[2]["istruzioni"][1]
    parametro_vero = blocchi_scegli[1]["istruzioni"][0]
    parametro_falso = blocchi_scegli[2]["istruzioni"][0]
    if (
        parametro_vero.get("indice") != 0
        or parametro_falso.get("indice") != 0
        or parametro_vero.get("destinazione") == parametro_falso.get("destinazione")
        or chiamata_vera.get("procedura") != "aumenta"
        or chiamata_falsa.get("procedura") != "raddoppia"
        or chiamata_vera.get("argomenti") != [parametro_vero.get("destinazione")]
        or chiamata_falsa.get("argomenti") != [parametro_falso.get("destinazione")]
    ):
        raise AssertionError("la RI perde l'identità formale dei due rami")
    istruzioni_principale_condizionale = (
        ri_ventaglio_condizionale["procedure"][4]["blocchi"][0]["istruzioni"]
    )
    if (
        [i["operazione"] for i in istruzioni_principale_condizionale]
        != ["costante", "chiama", "costante", "chiama", "restituisci"]
        or istruzioni_principale_condizionale[1].get("procedura") != "incrementa"
        or istruzioni_principale_condizionale[3].get("procedura") != "scegli"
    ):
        raise AssertionError("ordine RI del chiamante condizionale non canonico")
    rig1_ventaglio_condizionale = codifica_ri_binaria(ri_ventaglio_condizionale)
    if decodifica_ri_binaria(rig1_ventaglio_condizionale) != ri_ventaglio_condizionale:
        raise AssertionError("round-trip RIG1 del ventaglio condizionale non canonico")
    if (
        tale.valuta(tabella_ventaglio_condizionale, "principale", ()) != 42
        or esegui_ri(ri_ventaglio_condizionale, "principale", ()) != 42
    ):
        raise AssertionError("il ventaglio condizionale non produce 42")
    casi_ventaglio_condizionale = (
        (", 1).", ", 0).", 24),
        (
            "allora aumenta(valore) altrimenti raddoppia(valore)",
            "allora raddoppia(valore) altrimenti aumenta(valore)",
            24,
        ),
        (
            "allora aumenta(valore) altrimenti raddoppia(valore)",
            "allora aumenta(valore) altrimenti aumenta(valore)",
            24,
        ),
    )
    for originale, sostituzione, atteso in casi_ventaglio_condizionale:
        procedure_alterate = tale.analizza(
            sorgente_ventaglio_condizionale.replace(originale, sostituzione)
        )
        tabella_alterata = tale.verifica_tipi(procedure_alterate)
        if tale.valuta(tabella_alterata, "principale", ()) != atteso:
            raise AssertionError("il vettore condizionale non discrimina il profilo")
    sorgente_ramo_escluso = (
        sorgente_ventaglio_condizionale
        .replace(", 1).", ", 0).")
        .replace("restituisce valore per 2.", "restituisce valore più 65535.")
    )
    tabella_ramo_escluso = tale.verifica_tipi(tale.analizza(sorgente_ramo_escluso))
    if tale.valuta(tabella_ramo_escluso, "principale", ()) != 24:
        raise AssertionError("il consumatore escluso è stato valutato")
    codice_ventaglio_condizionale, simboli_ventaglio_condizionale = A64DaRI(
        ri_ventaglio_condizionale
    ).costruisci()
    talo_ventaglio_condizionale = tale.crea_talo(
        codice_ventaglio_condizionale, simboli_ventaglio_condizionale
    )
    macho_ventaglio_condizionale = tale.crea_macho(
        codice_ventaglio_condizionale
    )
    sorgente_risultato = VETTORE_RISULTATO_ERRORE_INTERPROCEDURALE.read_text(
        encoding="utf-8"
    )
    procedure_risultato = tale.analizza(sorgente_risultato)
    tabella_risultato = tale.verifica_tipi(procedure_risultato)
    semantica_risultato = tale0_centrale(procedure_risultato)
    ri_risultato = abbassa_ri(procedure_risultato)
    valida_ri(ri_risultato)
    if [p["risultato"] for p in ri_risultato["procedure"]] != [
        "Somma[Intero,Intero]", "Somma[Intero,Intero]", "Intero",
    ]:
        raise AssertionError("la firma del risultato non attraversa la RI")
    if [i["operazione"] for i in ri_risultato["procedure"][0]["blocchi"][0]["istruzioni"]] != [
        "costante", "inietta_somma", "restituisci",
    ]:
        raise AssertionError("costruzione RI del risultato non canonica")
    blocchi_recupero = ri_risultato["procedure"][2]["blocchi"]
    if (
        [b["nome"] for b in blocchi_recupero] != ["ingresso", "successo", "errore"]
        or [i["operazione"] for i in blocchi_recupero[0]["istruzioni"]] != ["chiama", "salta_somma"]
        or blocchi_recupero[0]["istruzioni"][0].get("procedura") != "inoltra"
        or blocchi_recupero[0]["istruzioni"][0].get("tipo") != "Somma[Intero,Intero]"
        or [b["istruzioni"][0].get("operazione") for b in blocchi_recupero[1:]] != ["parametro_blocco", "parametro_blocco"]
    ):
        raise AssertionError("recupero RI non totale o chiamata duplicata")
    rig1_risultato = codifica_ri_binaria(ri_risultato)
    if decodifica_ri_binaria(rig1_risultato) != ri_risultato:
        raise AssertionError("round-trip RIG1 del risultato non canonico")
    if (
        tale.valuta(tabella_risultato, "principale", ()) != 42
        or esegui_ri(ri_risultato, "principale", ()) != 42
    ):
        raise AssertionError("il risultato d'errore non produce il ripiego 42")
    sorgente_successo = sorgente_risultato.replace("errore(7)", "successo(24)")
    procedure_successo = tale.analizza(sorgente_successo)
    tabella_successo = tale.verifica_tipi(procedure_successo)
    ri_successo = abbassa_ri(procedure_successo)
    valida_ri(ri_successo)
    if (
        tale.valuta(tabella_successo, "principale", ()) != 24
        or esegui_ri(ri_successo, "principale", ()) != 24
        or ri_successo["procedure"][0]["blocchi"][0]["istruzioni"][1].get("lato") != 0
    ):
        raise AssertionError("la variante di successo non produce 24")
    casi_sorgente_risultato = (
        ("restituisce errore(7).", "restituisce 7."),
        ("recupera(inoltra(), 42)", "recupera(7, 42)"),
        ("errore(7)", "errore(inoltra())"),
        ("recupera(inoltra(), 42)", "recupera(inoltra())"),
    )
    for originale, sostituzione in casi_sorgente_risultato:
        try:
            tale.verifica_tipi(tale.analizza(sorgente_risultato.replace(originale, sostituzione)))
        except tale.Diagnosi:
            pass
        else:
            raise AssertionError("sorgente risultato incompatibile accettato")
    casi_ri_risultato: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri_risultato)); copia["procedure"][0]["risultato"] = "Intero"; casi_ri_risultato.append(copia)
    copia = json.loads(json.dumps(ri_risultato)); copia["procedure"][1]["blocchi"][0]["istruzioni"][0]["tipo"] = "Intero"; casi_ri_risultato.append(copia)
    copia = json.loads(json.dumps(ri_risultato)); copia["procedure"][2]["blocchi"][0]["istruzioni"][1]["destra"] = "successo"; casi_ri_risultato.append(copia)
    copia = json.loads(json.dumps(ri_risultato)); copia["procedure"][2]["blocchi"][2]["istruzioni"].pop(0); casi_ri_risultato.append(copia)
    for caso in casi_ri_risultato:
        try:
            valida_ri(caso)
        except ErroreRI:
            pass
        else:
            raise AssertionError("RI risultato incompatibile accettata")
    codice_risultato, simboli_risultato = A64DaRI(ri_risultato).costruisci()
    talo_risultato = tale.crea_talo(codice_risultato, simboli_risultato)
    macho_risultato = tale.crea_macho(codice_risultato)
    sorgente_risultato_locale = VETTORE_RISULTATO_LOCALE_INTERPROCEDURALE.read_text(
        encoding="utf-8"
    )
    procedure_risultato_locale = tale.analizza(sorgente_risultato_locale)
    tabella_risultato_locale = tale.verifica_tipi(procedure_risultato_locale)
    semantica_risultato_locale = tale0_centrale(procedure_risultato_locale)
    corpo_locale = semantica_risultato_locale["modulo"]["dichiarazioni"][2]["corpo"]
    if (
        corpo_locale.get("forma") != "legame"
        or corpo_locale.get("tipo") != "Intero"
        or corpo_locale.get("indice") != 0
        or corpo_locale.get("inizializzatore", {}).get("tipo") != "Risultato[Intero,Intero]"
        or corpo_locale.get("corpo", {}).get("risultato", {}).get("tipo") != "Risultato[Intero,Intero]"
        or corpo_locale.get("corpo", {}).get("risultato", {}).get("categoria") != "locale"
    ):
        raise AssertionError("legame risultato TALE-0 non tipato o non risolto")
    ri_risultato_locale = abbassa_ri(procedure_risultato_locale)
    valida_ri(ri_risultato_locale)
    rig1_risultato_locale = codifica_ri_binaria(ri_risultato_locale)
    if rig1_risultato_locale != rig1_risultato:
        raise AssertionError("il legame locale lascia istruzioni residue nella RIG1")
    if (
        tale.valuta(tabella_risultato_locale, "principale", ()) != 42
        or esegui_ri(ri_risultato_locale, "principale", ()) != 42
    ):
        raise AssertionError("il risultato locale d'errore non produce il ripiego 42")
    sorgente_risultato_locale_successo = sorgente_risultato_locale.replace(
        "errore(7)", "successo(24)"
    )
    procedure_risultato_locale_successo = tale.analizza(sorgente_risultato_locale_successo)
    tabella_risultato_locale_successo = tale.verifica_tipi(
        procedure_risultato_locale_successo
    )
    ri_risultato_locale_successo = abbassa_ri(procedure_risultato_locale_successo)
    if (
        codifica_ri_binaria(ri_risultato_locale_successo)
        != codifica_ri_binaria(ri_successo)
        or tale.valuta(tabella_risultato_locale_successo, "principale", ()) != 24
        or esegui_ri(ri_risultato_locale_successo, "principale", ()) != 24
    ):
        raise AssertionError("il risultato locale di successo non produce 24")
    casi_sorgente_risultato_locale = (
        ("sia esito: RisultatoIntero = inoltra().", "sia esito: Intero = inoltra()."),
        ("sia esito: RisultatoIntero = inoltra().", "sia esito: RisultatoIntero = 7."),
        ("recupera(esito, 42)", "recupera(inoltra(), 42)"),
        ("recupera(esito, 42)", "recupera(assente, 42)"),
        (
            "sia esito: RisultatoIntero = inoltra().",
            "sia esito: RisultatoIntero = inoltra(). sia altro: RisultatoIntero = inoltra().",
        ),
    )
    for originale, sostituzione in casi_sorgente_risultato_locale:
        try:
            tale.verifica_tipi(
                tale.analizza(sorgente_risultato_locale.replace(originale, sostituzione))
            )
        except tale.Diagnosi:
            pass
        else:
            raise AssertionError("sorgente risultato locale incompatibile accettato")
    codice_risultato_locale, simboli_risultato_locale = A64DaRI(
        ri_risultato_locale
    ).costruisci()
    talo_risultato_locale = tale.crea_talo(
        codice_risultato_locale, simboli_risultato_locale
    )
    macho_risultato_locale = tale.crea_macho(codice_risultato_locale)
    if (
        codice_risultato_locale != codice_risultato
        or talo_risultato_locale != talo_risultato
        or macho_risultato_locale != macho_risultato
    ):
        raise AssertionError("il legame locale altera il prodotto nativo equivalente")
    sorgente_parametro_risultato = VETTORE_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_text(
        encoding="utf-8"
    )
    procedure_parametro_risultato = tale.analizza(sorgente_parametro_risultato)
    tabella_parametro_risultato = tale.verifica_tipi(procedure_parametro_risultato)
    semantica_parametro_risultato = tale0_centrale(procedure_parametro_risultato)
    dichiarazioni_parametro_risultato = semantica_parametro_risultato["modulo"]["dichiarazioni"]
    gestisce_tale0 = dichiarazioni_parametro_risultato[2]
    principale_parametro_tale0 = dichiarazioni_parametro_risultato[3]["corpo"]
    if (
        gestisce_tale0.get("parametri") != [
            {"nome": "esito", "tipo": "Risultato[Intero,Intero]"}
        ]
        or gestisce_tale0.get("risultato") != "Intero"
        or gestisce_tale0.get("corpo", {}).get("forma") != "recupero_risultato"
        or gestisce_tale0.get("corpo", {}).get("risultato", {}).get("categoria") != "parametro"
        or gestisce_tale0.get("corpo", {}).get("risultato", {}).get("indice") != 0
        or principale_parametro_tale0.get("corpo", {}).get("firma", {}).get("parametri")
        != ["Risultato[Intero,Intero]"]
        or principale_parametro_tale0.get("corpo", {}).get("argomenti", [{}])[0].get("categoria")
        != "locale"
    ):
        raise AssertionError("parametro risultato TALE-0 non tipato o non risolto")
    ri_parametro_risultato = abbassa_ri(procedure_parametro_risultato)
    valida_ri(ri_parametro_risultato)
    gestisce_ri = ri_parametro_risultato["procedure"][2]
    principale_parametro_ri = ri_parametro_risultato["procedure"][3]
    if (
        gestisce_ri.get("parametri") != ["Somma[Intero,Intero]"]
        or gestisce_ri.get("risultato") != "Intero"
        or [i["operazione"] for i in gestisce_ri["blocchi"][0]["istruzioni"]]
        != ["parametro", "salta_somma"]
        or gestisce_ri["blocchi"][0]["istruzioni"][0].get("tipo")
        != "Somma[Intero,Intero]"
        or principale_parametro_ri["blocchi"][0]["istruzioni"][1].get("argomenti")
        != ["%0"]
    ):
        raise AssertionError("parametro risultato RI non canonico")
    rig1_parametro_risultato = codifica_ri_binaria(ri_parametro_risultato)
    if (
        len(rig1_parametro_risultato) != 272
        or decodifica_ri_binaria(rig1_parametro_risultato) != ri_parametro_risultato
        or tale.valuta(tabella_parametro_risultato, "principale", ()) != 42
        or esegui_ri(ri_parametro_risultato, "principale", ()) != 42
    ):
        raise AssertionError("il parametro risultato d'errore non produce 42")
    sorgente_parametro_risultato_successo = sorgente_parametro_risultato.replace(
        "errore(7)", "successo(24)"
    )
    procedure_parametro_risultato_successo = tale.analizza(
        sorgente_parametro_risultato_successo
    )
    tabella_parametro_risultato_successo = tale.verifica_tipi(
        procedure_parametro_risultato_successo
    )
    ri_parametro_risultato_successo = abbassa_ri(
        procedure_parametro_risultato_successo
    )
    valida_ri(ri_parametro_risultato_successo)
    if (
        tale.valuta(tabella_parametro_risultato_successo, "principale", ()) != 24
        or esegui_ri(ri_parametro_risultato_successo, "principale", ()) != 24
    ):
        raise AssertionError("il parametro risultato di successo non produce 24")
    casi_sorgente_parametro_risultato = (
        ("esito: RisultatoIntero", "esito: Intero"),
        ("esito: RisultatoIntero", "esito: RisultatoIntero, altro: Intero"),
        ("funzione gestisce", "funzione tratta"),
        ("recupera(esito, 42)", "recupera(inoltra(), 42)"),
        ("restituisce gestisce(esito).", "restituisce gestisce(inoltra())."),
        ("restituisce gestisce(esito).", "restituisce inoltra()."),
    )
    for originale, sostituzione in casi_sorgente_parametro_risultato:
        try:
            tale.verifica_tipi(
                tale.analizza(
                    sorgente_parametro_risultato.replace(originale, sostituzione)
                )
            )
        except tale.Diagnosi:
            pass
        else:
            raise AssertionError("sorgente parametro risultato incompatibile accettato")
    casi_ri_parametro_risultato: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri_parametro_risultato)); copia["procedure"][2]["parametri"] = ["Intero"]; casi_ri_parametro_risultato.append(copia)
    copia = json.loads(json.dumps(ri_parametro_risultato)); copia["procedure"][2]["blocchi"][0]["istruzioni"][0]["tipo"] = "Intero"; casi_ri_parametro_risultato.append(copia)
    copia = json.loads(json.dumps(ri_parametro_risultato)); copia["procedure"][2]["blocchi"][0]["istruzioni"][0]["indice"] = 1; casi_ri_parametro_risultato.append(copia)
    copia = json.loads(json.dumps(ri_parametro_risultato)); copia["procedure"][3]["blocchi"][0]["istruzioni"][1]["argomenti"] = []; casi_ri_parametro_risultato.append(copia)
    copia = json.loads(json.dumps(ri_parametro_risultato)); copia["procedure"][3]["blocchi"][0]["istruzioni"][1]["tipo"] = "Somma[Intero,Intero]"; casi_ri_parametro_risultato.append(copia)
    for caso in casi_ri_parametro_risultato:
        try:
            valida_ri(caso)
        except ErroreRI:
            pass
        else:
            raise AssertionError("RI parametro risultato incompatibile accettata")
    codice_parametro_risultato, simboli_parametro_risultato = A64DaRI(
        ri_parametro_risultato
    ).costruisci()
    talo_parametro_risultato = tale.crea_talo(
        codice_parametro_risultato, simboli_parametro_risultato
    )
    macho_parametro_risultato = tale.crea_macho(codice_parametro_risultato)
    if (
        len(codice_parametro_risultato) != 324
        or len(talo_parametro_risultato) != 619
        or simboli_parametro_risultato != {
            "_inizio": 0,
            "tenta": 12,
            "inoltra": 80,
            "gestisce": 136,
            "principale": 256,
        }
    ):
        raise AssertionError("ABI nativa del parametro risultato non canonica")
    sorgente_ripiego_parametro = (
        VETTORE_RIPIEGO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_text(
            encoding="utf-8"
        )
    )
    procedure_ripiego_parametro = tale.analizza(sorgente_ripiego_parametro)
    tabella_ripiego_parametro = tale.verifica_tipi(procedure_ripiego_parametro)
    semantica_ripiego_parametro = tale0_centrale(procedure_ripiego_parametro)
    gestisce_tale0 = semantica_ripiego_parametro["modulo"]["dichiarazioni"][2]
    principale_tale0 = semantica_ripiego_parametro["modulo"]["dichiarazioni"][3]["corpo"]["corpo"]
    if (
        gestisce_tale0.get("parametri") != [
            {"nome": "esito", "tipo": "Risultato[Intero,Intero]"},
            {"nome": "ripiego", "tipo": "Intero"},
        ]
        or gestisce_tale0.get("corpo", {}).get("risultato", {}).get("indice") != 0
        or gestisce_tale0.get("corpo", {}).get("ripiego", {}).get("indice") != 1
        or principale_tale0.get("firma", {}).get("parametri")
        != ["Risultato[Intero,Intero]", "Intero"]
        or [a.get("tipo") for a in principale_tale0.get("argomenti", [])]
        != ["Risultato[Intero,Intero]", "Intero"]
    ):
        raise AssertionError("ripiego parametro TALE-0 non tipato o non risolto")
    ri_ripiego_parametro = abbassa_ri(procedure_ripiego_parametro)
    valida_ri(ri_ripiego_parametro)
    gestisce_ri = ri_ripiego_parametro["procedure"][2]
    principale_ri = ri_ripiego_parametro["procedure"][3]
    if (
        gestisce_ri.get("parametri")
        != ["Somma[Intero,Intero]", "Intero"]
        or gestisce_ri["blocchi"][2]["istruzioni"][1].get("operazione")
        != "parametro"
        or gestisce_ri["blocchi"][2]["istruzioni"][1].get("indice") != 1
        or principale_ri["blocchi"][0]["istruzioni"][2].get("argomenti")
        != ["%0", "%1"]
    ):
        raise AssertionError("ripiego parametro RI non canonico")
    rig1_ripiego_parametro = codifica_ri_binaria(ri_ripiego_parametro)
    if (
        len(rig1_ripiego_parametro) != 280
        or decodifica_ri_binaria(rig1_ripiego_parametro) != ri_ripiego_parametro
        or tale.valuta(tabella_ripiego_parametro, "principale", ()) != 42
        or esegui_ri(ri_ripiego_parametro, "principale", ()) != 42
    ):
        raise AssertionError("il ripiego parametro d'errore non produce 42")
    sorgente_ripiego_parametro_successo = sorgente_ripiego_parametro.replace(
        "errore(7)", "successo(24)"
    )
    procedure_ripiego_parametro_successo = tale.analizza(
        sorgente_ripiego_parametro_successo
    )
    tabella_ripiego_parametro_successo = tale.verifica_tipi(
        procedure_ripiego_parametro_successo
    )
    ri_ripiego_parametro_successo = abbassa_ri(
        procedure_ripiego_parametro_successo
    )
    valida_ri(ri_ripiego_parametro_successo)
    if (
        tale.valuta(tabella_ripiego_parametro_successo, "principale", ()) != 24
        or esegui_ri(ri_ripiego_parametro_successo, "principale", ()) != 24
    ):
        raise AssertionError("il ripiego parametro di successo non produce 24")
    sorgente_ripiego_37 = sorgente_ripiego_parametro.replace(
        "gestisce(esito, 42)", "gestisce(esito, 37)"
    )
    procedure_ripiego_37 = tale.analizza(sorgente_ripiego_37)
    tabella_ripiego_37 = tale.verifica_tipi(procedure_ripiego_37)
    ri_ripiego_37 = abbassa_ri(procedure_ripiego_37)
    if (
        tale.valuta(tabella_ripiego_37, "principale", ()) != 37
        or esegui_ri(ri_ripiego_37, "principale", ()) != 37
    ):
        raise AssertionError("il parametro scalare non discrimina il ripiego")
    casi_sorgente_ripiego_parametro = (
        (
            "esito: RisultatoIntero, ripiego: Intero",
            "ripiego: Intero, esito: RisultatoIntero",
        ),
        (
            "esito: RisultatoIntero, ripiego: Intero",
            "esito: RisultatoIntero, ripiego: Intero, altro: Intero",
        ),
        (
            "esito: RisultatoIntero, ripiego: Intero",
            "esito: RisultatoIntero, altro: RisultatoIntero",
        ),
        ("recupera(esito, ripiego)", "recupera(esito, 42)"),
        ("recupera(esito, ripiego)", "recupera(esito, assente)"),
        ("gestisce(esito, 42)", "gestisce(esito)"),
        ("gestisce(esito, 42)", "gestisce(42, esito)"),
        ("gestisce(esito, 42)", "gestisce(esito, esito)"),
        ("funzione gestisce", "funzione tratta"),
    )
    for originale, sostituzione in casi_sorgente_ripiego_parametro:
        try:
            tale.verifica_tipi(
                tale.analizza(
                    sorgente_ripiego_parametro.replace(originale, sostituzione)
                )
            )
        except tale.Diagnosi:
            pass
        else:
            raise AssertionError("sorgente ripiego parametro incompatibile accettato")
    casi_ri_ripiego_parametro: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri_ripiego_parametro)); copia["procedure"][2]["parametri"] = ["Intero", "Somma[Intero,Intero]"]; casi_ri_ripiego_parametro.append(copia)
    copia = json.loads(json.dumps(ri_ripiego_parametro)); copia["procedure"][2]["blocchi"][0]["istruzioni"][0]["tipo"] = "Intero"; casi_ri_ripiego_parametro.append(copia)
    copia = json.loads(json.dumps(ri_ripiego_parametro)); copia["procedure"][2]["blocchi"][2]["istruzioni"][1]["indice"] = 0; casi_ri_ripiego_parametro.append(copia)
    copia = json.loads(json.dumps(ri_ripiego_parametro)); copia["procedure"][3]["blocchi"][0]["istruzioni"][2]["argomenti"] = ["%0"]; casi_ri_ripiego_parametro.append(copia)
    copia = json.loads(json.dumps(ri_ripiego_parametro)); copia["procedure"][3]["blocchi"][0]["istruzioni"][2]["argomenti"] = ["%1", "%0"]; casi_ri_ripiego_parametro.append(copia)
    copia = json.loads(json.dumps(ri_ripiego_parametro)); copia["procedure"][3]["blocchi"][0]["istruzioni"][2]["tipo"] = "Somma[Intero,Intero]"; casi_ri_ripiego_parametro.append(copia)
    for caso in casi_ri_ripiego_parametro:
        try:
            valida_ri(caso)
        except ErroreRI:
            pass
        else:
            raise AssertionError("RI ripiego parametro incompatibile accettata")
    codice_ripiego_parametro, simboli_ripiego_parametro = A64DaRI(
        ri_ripiego_parametro
    ).costruisci()
    talo_ripiego_parametro = tale.crea_talo(
        codice_ripiego_parametro, simboli_ripiego_parametro
    )
    macho_ripiego_parametro = tale.crea_macho(codice_ripiego_parametro)
    if (
        len(codice_ripiego_parametro) != 340
        or len(talo_ripiego_parametro) != 635
        or simboli_ripiego_parametro != {
            "_inizio": 0,
            "tenta": 12,
            "inoltra": 80,
            "gestisce": 136,
            "principale": 260,
        }
    ):
        raise AssertionError("ABI nativa del ripiego parametro non canonica")
    sorgente_ripiego_calcolato = (
        VETTORE_RIPIEGO_CALCOLATO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_text(
            encoding="utf-8"
        )
    )
    procedure_ripiego_calcolato = tale.analizza(sorgente_ripiego_calcolato)
    tabella_ripiego_calcolato = tale.verifica_tipi(procedure_ripiego_calcolato)
    semantica_ripiego_calcolato = tale0_centrale(procedure_ripiego_calcolato)
    gestisce_tale0_calcolato = semantica_ripiego_calcolato["modulo"]["dichiarazioni"][2]
    principale_tale0_calcolato = semantica_ripiego_calcolato["modulo"]["dichiarazioni"][3]["corpo"]["corpo"]
    ripiego_tale0_calcolato = gestisce_tale0_calcolato["corpo"]["ripiego"]
    if (
        [p["tipo"] for p in gestisce_tale0_calcolato["parametri"]]
        != ["Risultato[Intero,Intero]", "Intero", "Intero"]
        or ripiego_tale0_calcolato.get("operatore") != "somma"
        or [o.get("indice") for o in ripiego_tale0_calcolato.get("operandi", [])]
        != [1, 2]
        or principale_tale0_calcolato.get("firma", {}).get("parametri")
        != ["Risultato[Intero,Intero]", "Intero", "Intero"]
    ):
        raise AssertionError("ripiego calcolato TALE-0 non tipato o non risolto")
    ri_ripiego_calcolato = abbassa_ri(procedure_ripiego_calcolato)
    valida_ri(ri_ripiego_calcolato)
    gestisce_ri_calcolato = ri_ripiego_calcolato["procedure"][2]
    principale_ri_calcolato = ri_ripiego_calcolato["procedure"][3]
    errore_ri_calcolato = gestisce_ri_calcolato["blocchi"][2]["istruzioni"]
    if (
        gestisce_ri_calcolato["parametri"]
        != ["Somma[Intero,Intero]", "Intero", "Intero"]
        or [i.get("indice") for i in errore_ri_calcolato[1:3]] != [1, 2]
        or errore_ri_calcolato[3].get("operazione") != "somma"
        or principale_ri_calcolato["blocchi"][0]["istruzioni"][3].get("argomenti")
        != ["%0", "%1", "%2"]
    ):
        raise AssertionError("ripiego calcolato RI non canonico")
    rig1_ripiego_calcolato = codifica_ri_binaria(ri_ripiego_calcolato)
    if (
        len(rig1_ripiego_calcolato) != 302
        or decodifica_ri_binaria(rig1_ripiego_calcolato) != ri_ripiego_calcolato
        or tale.valuta(tabella_ripiego_calcolato, "principale", ()) != 42
        or esegui_ri(ri_ripiego_calcolato, "principale", ()) != 42
    ):
        raise AssertionError("il ripiego calcolato d'errore non produce 42")
    varianti_ripiego_calcolato = (
        (sorgente_ripiego_calcolato.replace("errore(7)", "successo(24)"), 24),
        (sorgente_ripiego_calcolato.replace("gestisce(esito, 40, 2)", "gestisce(esito, 35, 2)"), 37),
    )
    for sorgente_variante, atteso in varianti_ripiego_calcolato:
        procedure_variante = tale.analizza(sorgente_variante)
        tabella_variante = tale.verifica_tipi(procedure_variante)
        ri_variante = abbassa_ri(procedure_variante)
        valida_ri(ri_variante)
        if (
            tale.valuta(tabella_variante, "principale", ()) != atteso
            or esegui_ri(ri_variante, "principale", ()) != atteso
        ):
            raise AssertionError("la variante del ripiego calcolato non discrimina l'uscita")
    casi_sorgente_ripiego_calcolato = (
        ("base più incremento", "base meno incremento"),
        ("base più incremento", "base più base"),
        ("base più incremento", "incremento più incremento"),
        (", incremento: Intero", ""),
        ("gestisce(esito, 40, 2)", "gestisce(esito, 40)"),
        ("incremento: Intero", "incremento: RisultatoIntero"),
    )
    for originale, sostituzione in casi_sorgente_ripiego_calcolato:
        try:
            tale.verifica_tipi(tale.analizza(sorgente_ripiego_calcolato.replace(originale, sostituzione)))
        except tale.Diagnosi:
            pass
        else:
            raise AssertionError("sorgente ripiego calcolato incompatibile accettato")
    casi_ri_ripiego_calcolato: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri_ripiego_calcolato)); copia["procedure"][2]["parametri"][2] = "Somma[Intero,Intero]"; casi_ri_ripiego_calcolato.append(copia)
    copia = json.loads(json.dumps(ri_ripiego_calcolato)); copia["procedure"][2]["blocchi"][2]["istruzioni"][2]["indice"] = 3; casi_ri_ripiego_calcolato.append(copia)
    copia = json.loads(json.dumps(ri_ripiego_calcolato)); copia["procedure"][2]["blocchi"][2]["istruzioni"][3]["operandi"] = ["%3", "%9"]; casi_ri_ripiego_calcolato.append(copia)
    copia = json.loads(json.dumps(ri_ripiego_calcolato)); copia["procedure"][3]["blocchi"][0]["istruzioni"][3]["argomenti"].pop(); casi_ri_ripiego_calcolato.append(copia)
    copia = json.loads(json.dumps(ri_ripiego_calcolato)); copia["procedure"][3]["blocchi"][0]["istruzioni"][3]["tipo"] = "Somma[Intero,Intero]"; casi_ri_ripiego_calcolato.append(copia)
    for caso in casi_ri_ripiego_calcolato:
        try:
            valida_ri(caso)
        except ErroreRI:
            pass
        else:
            raise AssertionError("RI ripiego calcolato incompatibile accettata")
    codice_ripiego_calcolato, simboli_ripiego_calcolato = A64DaRI(
        ri_ripiego_calcolato
    ).costruisci()
    talo_ripiego_calcolato = tale.crea_talo(
        codice_ripiego_calcolato, simboli_ripiego_calcolato
    )
    macho_ripiego_calcolato = tale.crea_macho(codice_ripiego_calcolato)
    if (
        len(codice_ripiego_calcolato) != 380
        or len(talo_ripiego_calcolato) != 675
        or simboli_ripiego_calcolato
        != {"_inizio": 0, "tenta": 12, "inoltra": 80, "gestisce": 136, "principale": 288}
    ):
        raise AssertionError("ABI nativa X0/X1/X2/X3 del ripiego calcolato non canonica")
    sorgente_ripiego_locale_calcolato = (
        VETTORE_RIPIEGO_LOCALE_CALCOLATO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_text(
            encoding="utf-8"
        )
    )
    procedure_ripiego_locale_calcolato = tale.analizza(
        sorgente_ripiego_locale_calcolato
    )
    tabella_ripiego_locale_calcolato = tale.verifica_tipi(
        procedure_ripiego_locale_calcolato
    )
    semantica_ripiego_locale_calcolato = tale0_centrale(
        procedure_ripiego_locale_calcolato
    )
    corpo_gestisce_locale = semantica_ripiego_locale_calcolato["modulo"]["dichiarazioni"][2]["corpo"]
    corpo_principale_locale = semantica_ripiego_locale_calcolato["modulo"]["dichiarazioni"][3]["corpo"]["corpo"]
    if (
        corpo_gestisce_locale.get("forma") != "legame"
        or corpo_gestisce_locale.get("indice") != 0
        or corpo_gestisce_locale.get("inizializzatore", {}).get("operatore") != "somma"
        or [
            operando.get("indice")
            for operando in corpo_gestisce_locale.get("inizializzatore", {}).get("operandi", [])
        ] != [1, 2]
        or corpo_gestisce_locale.get("corpo", {}).get("ripiego") != {
            "forma": "riferimento", "tipo": "Intero",
            "categoria": "locale", "indice": 0,
        }
        or corpo_principale_locale.get("firma", {}).get("parametri")
        != ["Risultato[Intero,Intero]", "Intero", "Intero"]
    ):
        raise AssertionError("ripiego locale calcolato TALE-0 non tipato o non risolto")
    ri_ripiego_locale_calcolato = abbassa_ri(
        procedure_ripiego_locale_calcolato
    )
    valida_ri(ri_ripiego_locale_calcolato)
    if ri_ripiego_locale_calcolato != ri_ripiego_calcolato:
        raise AssertionError("il solo legame di ripiego non scompare nella RI")
    rig1_ripiego_locale_calcolato = codifica_ri_binaria(
        ri_ripiego_locale_calcolato
    )
    if (
        rig1_ripiego_locale_calcolato != rig1_ripiego_calcolato
        or tale.valuta(tabella_ripiego_locale_calcolato, "principale", ()) != 42
        or esegui_ri(ri_ripiego_locale_calcolato, "principale", ()) != 42
    ):
        raise AssertionError("il ripiego locale calcolato d'errore non produce 42")
    varianti_ripiego_locale_calcolato = (
        (sorgente_ripiego_locale_calcolato.replace("errore(7)", "successo(24)"), 24),
        (sorgente_ripiego_locale_calcolato.replace("gestisce(esito, 40, 2)", "gestisce(esito, 35, 2)"), 37),
    )
    for sorgente_variante, atteso in varianti_ripiego_locale_calcolato:
        procedure_variante = tale.analizza(sorgente_variante)
        tabella_variante = tale.verifica_tipi(procedure_variante)
        ri_variante = abbassa_ri(procedure_variante)
        valida_ri(ri_variante)
        if (
            tale.valuta(tabella_variante, "principale", ()) != atteso
            or esegui_ri(ri_variante, "principale", ()) != atteso
        ):
            raise AssertionError("la variante del ripiego locale non discrimina l'uscita")
    casi_sorgente_ripiego_locale_calcolato = (
        ("sia ripiego: Intero = base più incremento.", "sia ripiego: Intero = base più base."),
        ("sia ripiego: Intero = base più incremento.", "sia ripiego: Intero = 42."),
        ("sia ripiego: Intero", "sia ripiego: RisultatoIntero"),
        ("recupera(esito, ripiego)", "recupera(esito, base)"),
        ("recupera(esito, ripiego)", "recupera(esito, base più incremento)"),
        ("sia ripiego: Intero", "sia altro: Intero"),
        ("sia ripiego: Intero = base più incremento.", "sia ripiego: Intero = base più incremento. sia altro: Intero = 0."),
    )
    for originale, sostituzione in casi_sorgente_ripiego_locale_calcolato:
        try:
            tale.verifica_tipi(
                tale.analizza(
                    sorgente_ripiego_locale_calcolato.replace(originale, sostituzione)
                )
            )
        except tale.Diagnosi:
            pass
        else:
            raise AssertionError("sorgente ripiego locale calcolato incompatibile accettato")
    casi_ri_ripiego_locale_calcolato: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri_ripiego_locale_calcolato)); copia["procedure"][2]["parametri"][2] = "Somma[Intero,Intero]"; casi_ri_ripiego_locale_calcolato.append(copia)
    copia = json.loads(json.dumps(ri_ripiego_locale_calcolato)); copia["procedure"][2]["blocchi"][2]["istruzioni"][2]["indice"] = 3; casi_ri_ripiego_locale_calcolato.append(copia)
    copia = json.loads(json.dumps(ri_ripiego_locale_calcolato)); copia["procedure"][2]["blocchi"][2]["istruzioni"][3]["operandi"] = ["%3", "%9"]; casi_ri_ripiego_locale_calcolato.append(copia)
    copia = json.loads(json.dumps(ri_ripiego_locale_calcolato)); copia["procedure"][3]["blocchi"][0]["istruzioni"][3]["argomenti"].pop(); casi_ri_ripiego_locale_calcolato.append(copia)
    copia = json.loads(json.dumps(ri_ripiego_locale_calcolato)); copia["procedure"][3]["blocchi"][0]["istruzioni"][3]["tipo"] = "Somma[Intero,Intero]"; casi_ri_ripiego_locale_calcolato.append(copia)
    for caso in casi_ri_ripiego_locale_calcolato:
        try:
            valida_ri(caso)
        except ErroreRI:
            pass
        else:
            raise AssertionError("RI ripiego locale calcolato incompatibile accettata")
    codice_ripiego_locale_calcolato, simboli_ripiego_locale_calcolato = (
        A64DaRI(ri_ripiego_locale_calcolato).costruisci()
    )
    talo_ripiego_locale_calcolato = tale.crea_talo(
        codice_ripiego_locale_calcolato, simboli_ripiego_locale_calcolato
    )
    macho_ripiego_locale_calcolato = tale.crea_macho(
        codice_ripiego_locale_calcolato
    )
    if (
        codice_ripiego_locale_calcolato != codice_ripiego_calcolato
        or talo_ripiego_locale_calcolato != talo_ripiego_calcolato
        or macho_ripiego_locale_calcolato != macho_ripiego_calcolato
    ):
        raise AssertionError("il legame di ripiego altera la parte posteriore")
    sorgente_due_legami_ripiego = (
        VETTORE_DUE_LEGAMI_RIPIEGO_CALCOLATO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_text(
            encoding="utf-8"
        )
    )
    procedure_due_legami_ripiego = tale.analizza(sorgente_due_legami_ripiego)
    tabella_due_legami_ripiego = tale.verifica_tipi(procedure_due_legami_ripiego)
    semantica_due_legami_ripiego = tale0_centrale(procedure_due_legami_ripiego)
    corpo_due_legami = semantica_due_legami_ripiego["modulo"]["dichiarazioni"][2]["corpo"]
    secondo_legame = corpo_due_legami.get("corpo", {})
    recupero_due_legami = secondo_legame.get("corpo", {})
    corpo_principale_due_legami = semantica_due_legami_ripiego["modulo"]["dichiarazioni"][3]["corpo"]["corpo"]
    if (
        corpo_due_legami.get("forma") != "legame"
        or corpo_due_legami.get("indice") != 0
        or corpo_due_legami.get("inizializzatore", {}).get("operatore") != "somma"
        or [
            operando.get("indice")
            for operando in corpo_due_legami.get("inizializzatore", {}).get("operandi", [])
        ] != [1, 2]
        or secondo_legame.get("forma") != "legame"
        or secondo_legame.get("indice") != 1
        or secondo_legame.get("inizializzatore") != {
            "forma": "riferimento", "tipo": "Intero", "categoria": "locale", "indice": 0,
        }
        or recupero_due_legami.get("ripiego") != {
            "forma": "riferimento", "tipo": "Intero", "categoria": "locale", "indice": 1,
        }
        or corpo_principale_due_legami.get("firma", {}).get("parametri")
        != ["Risultato[Intero,Intero]", "Intero", "Intero"]
    ):
        raise AssertionError("due legami di ripiego TALE-0 non tipati o non risolti")
    ri_due_legami_ripiego = abbassa_ri(procedure_due_legami_ripiego)
    valida_ri(ri_due_legami_ripiego)
    rig1_due_legami_ripiego = codifica_ri_binaria(ri_due_legami_ripiego)
    if (
        ri_due_legami_ripiego != ri_ripiego_locale_calcolato
        or rig1_due_legami_ripiego != rig1_ripiego_locale_calcolato
        or tale.valuta(tabella_due_legami_ripiego, "principale", ()) != 42
        or esegui_ri(ri_due_legami_ripiego, "principale", ()) != 42
    ):
        raise AssertionError("la catena di due legami non produce 42 o non scompare nella RI")
    varianti_due_legami_ripiego = (
        (sorgente_due_legami_ripiego.replace("errore(7)", "successo(24)"), 24),
        (sorgente_due_legami_ripiego.replace("gestisce(esito, 40, 2)", "gestisce(esito, 35, 2)"), 37),
    )
    for sorgente_variante, atteso in varianti_due_legami_ripiego:
        procedure_variante = tale.analizza(sorgente_variante)
        tabella_variante = tale.verifica_tipi(procedure_variante)
        ri_variante = abbassa_ri(procedure_variante)
        valida_ri(ri_variante)
        if (
            tale.valuta(tabella_variante, "principale", ()) != atteso
            or esegui_ri(ri_variante, "principale", ()) != atteso
        ):
            raise AssertionError("la variante dei due legami non discrimina l'uscita")
    casi_sorgente_due_legami = (
        ("base più incremento", "base più base"),
        ("sia ripiego: Intero = parziale.", "sia ripiego: Intero = incremento."),
        ("sia ripiego: Intero = parziale.", "sia ripiego: Intero = parziale più parziale."),
        ("sia ripiego: Intero", "sia ripiego: RisultatoIntero"),
        ("recupera(esito, ripiego)", "recupera(esito, parziale)"),
        ("sia ripiego: Intero", "sia altro: Intero"),
        ("sia parziale: Intero = base più incremento.", "sia parziale: Intero = ripiego."),
        ("sia ripiego: Intero = parziale.", "sia ripiego: Intero = parziale. sia altro: Intero = ripiego."),
    )
    for originale, sostituzione in casi_sorgente_due_legami:
        try:
            tale.verifica_tipi(tale.analizza(sorgente_due_legami_ripiego.replace(originale, sostituzione)))
        except tale.Diagnosi:
            pass
        else:
            raise AssertionError("sorgente con due legami incompatibile accettato")
    casi_ri_due_legami: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri_due_legami_ripiego)); copia["procedure"][2]["parametri"][2] = "Somma[Intero,Intero]"; casi_ri_due_legami.append(copia)
    copia = json.loads(json.dumps(ri_due_legami_ripiego)); copia["procedure"][2]["blocchi"][2]["istruzioni"][2]["indice"] = 3; casi_ri_due_legami.append(copia)
    copia = json.loads(json.dumps(ri_due_legami_ripiego)); copia["procedure"][2]["blocchi"][2]["istruzioni"][3]["operandi"] = ["%3", "%9"]; casi_ri_due_legami.append(copia)
    copia = json.loads(json.dumps(ri_due_legami_ripiego)); copia["procedure"][3]["blocchi"][0]["istruzioni"][3]["argomenti"].pop(); casi_ri_due_legami.append(copia)
    copia = json.loads(json.dumps(ri_due_legami_ripiego)); copia["procedure"][3]["blocchi"][0]["istruzioni"][3]["tipo"] = "Somma[Intero,Intero]"; casi_ri_due_legami.append(copia)
    for caso in casi_ri_due_legami:
        try:
            valida_ri(caso)
        except ErroreRI:
            pass
        else:
            raise AssertionError("RI dei due legami incompatibile accettata")
    codice_due_legami_ripiego, simboli_due_legami_ripiego = A64DaRI(ri_due_legami_ripiego).costruisci()
    talo_due_legami_ripiego = tale.crea_talo(codice_due_legami_ripiego, simboli_due_legami_ripiego)
    macho_due_legami_ripiego = tale.crea_macho(codice_due_legami_ripiego)
    if (
        codice_due_legami_ripiego != codice_ripiego_locale_calcolato
        or talo_due_legami_ripiego != talo_ripiego_locale_calcolato
        or macho_due_legami_ripiego != macho_ripiego_locale_calcolato
    ):
        raise AssertionError("l'alias di ripiego altera la parte posteriore")
    sorgente_due_calcoli_ripiego = (
        VETTORE_DUE_CALCOLI_RIPIEGO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_text(
            encoding="utf-8"
        )
    )
    procedure_due_calcoli_ripiego = tale.analizza(sorgente_due_calcoli_ripiego)
    tabella_due_calcoli_ripiego = tale.verifica_tipi(procedure_due_calcoli_ripiego)
    semantica_due_calcoli_ripiego = tale0_centrale(procedure_due_calcoli_ripiego)
    corpo_due_calcoli = semantica_due_calcoli_ripiego["modulo"]["dichiarazioni"][2]["corpo"]
    secondo_calcolo = corpo_due_calcoli.get("corpo", {})
    recupero_due_calcoli = secondo_calcolo.get("corpo", {})
    corpo_principale_due_calcoli = semantica_due_calcoli_ripiego["modulo"]["dichiarazioni"][3]["corpo"]["corpo"]
    if (
        corpo_due_calcoli.get("forma") != "legame"
        or corpo_due_calcoli.get("indice") != 0
        or corpo_due_calcoli.get("inizializzatore", {}).get("operatore") != "somma"
        or [
            operando.get("indice")
            for operando in corpo_due_calcoli.get("inizializzatore", {}).get("operandi", [])
        ] != [1, 2]
        or secondo_calcolo.get("forma") != "legame"
        or secondo_calcolo.get("indice") != 1
        or secondo_calcolo.get("inizializzatore", {}).get("operatore") != "somma"
        or secondo_calcolo.get("inizializzatore", {}).get("operandi") != [
            {"forma": "riferimento", "tipo": "Intero", "categoria": "locale", "indice": 0},
            {"forma": "riferimento", "tipo": "Intero", "categoria": "parametro", "indice": 2},
        ]
        or recupero_due_calcoli.get("ripiego") != {
            "forma": "riferimento", "tipo": "Intero", "categoria": "locale", "indice": 1,
        }
        or corpo_principale_due_calcoli.get("firma", {}).get("parametri")
        != ["Risultato[Intero,Intero]", "Intero", "Intero"]
    ):
        raise AssertionError("due calcoli di ripiego TALE-0 non tipati o non risolti")
    ri_due_calcoli_ripiego = abbassa_ri(procedure_due_calcoli_ripiego)
    valida_ri(ri_due_calcoli_ripiego)
    rig1_due_calcoli_ripiego = codifica_ri_binaria(ri_due_calcoli_ripiego)
    if (
        tale.valuta(tabella_due_calcoli_ripiego, "principale", ()) != 42
        or esegui_ri(ri_due_calcoli_ripiego, "principale", ()) != 42
        or len(rig1_due_calcoli_ripiego) <= len(rig1_due_legami_ripiego)
    ):
        raise AssertionError("i due calcoli dipendenti non producono 42 o non restano nella RI")
    varianti_due_calcoli_ripiego = (
        (sorgente_due_calcoli_ripiego.replace("errore(7)", "successo(24)"), 24),
        (sorgente_due_calcoli_ripiego.replace("gestisce(esito, 38, 2)", "gestisce(esito, 33, 2)"), 37),
    )
    for sorgente_variante, atteso in varianti_due_calcoli_ripiego:
        procedure_variante = tale.analizza(sorgente_variante)
        tabella_variante = tale.verifica_tipi(procedure_variante)
        ri_variante = abbassa_ri(procedure_variante)
        valida_ri(ri_variante)
        if (
            tale.valuta(tabella_variante, "principale", ()) != atteso
            or esegui_ri(ri_variante, "principale", ()) != atteso
        ):
            raise AssertionError("la variante dei due calcoli non discrimina l'uscita")
    casi_sorgente_due_calcoli = (
        ("base più incremento", "base più base"),
        ("parziale più incremento", "parziale più base"),
        ("parziale più incremento", "parziale più parziale"),
        ("parziale più incremento", "incremento più parziale"),
        ("sia ripiego: Intero", "sia ripiego: RisultatoIntero"),
        ("recupera(esito, ripiego)", "recupera(esito, parziale)"),
        ("sia ripiego: Intero", "sia altro: Intero"),
        ("sia parziale: Intero = base più incremento.", "sia parziale: Intero = ripiego."),
        ("sia ripiego: Intero = parziale più incremento.", "sia ripiego: Intero = parziale più incremento. sia altro: Intero = ripiego."),
    )
    for originale, sostituzione in casi_sorgente_due_calcoli:
        try:
            tale.verifica_tipi(tale.analizza(sorgente_due_calcoli_ripiego.replace(originale, sostituzione)))
        except tale.Diagnosi:
            pass
        else:
            raise AssertionError("sorgente con due calcoli incompatibile accettato")
    casi_ri_due_calcoli: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri_due_calcoli_ripiego)); copia["procedure"][2]["parametri"][2] = "Somma[Intero,Intero]"; casi_ri_due_calcoli.append(copia)
    copia = json.loads(json.dumps(ri_due_calcoli_ripiego)); copia["procedure"][2]["blocchi"][2]["istruzioni"][2]["indice"] = 3; casi_ri_due_calcoli.append(copia)
    copia = json.loads(json.dumps(ri_due_calcoli_ripiego)); copia["procedure"][2]["blocchi"][2]["istruzioni"][3]["operandi"] = ["%3", "%9"]; casi_ri_due_calcoli.append(copia)
    copia = json.loads(json.dumps(ri_due_calcoli_ripiego)); copia["procedure"][2]["blocchi"][2]["istruzioni"][4]["operandi"] = ["%5", "%9"]; casi_ri_due_calcoli.append(copia)
    copia = json.loads(json.dumps(ri_due_calcoli_ripiego)); copia["procedure"][2]["blocchi"][2]["istruzioni"][4]["destinazione"] = "%5"; casi_ri_due_calcoli.append(copia)
    copia = json.loads(json.dumps(ri_due_calcoli_ripiego)); copia["procedure"][3]["blocchi"][0]["istruzioni"][3]["argomenti"].pop(); casi_ri_due_calcoli.append(copia)
    for caso in casi_ri_due_calcoli:
        try:
            valida_ri(caso)
        except ErroreRI:
            pass
        else:
            raise AssertionError("RI dei due calcoli incompatibile accettata")
    codice_due_calcoli_ripiego, simboli_due_calcoli_ripiego = A64DaRI(
        ri_due_calcoli_ripiego
    ).costruisci()
    talo_due_calcoli_ripiego = tale.crea_talo(
        codice_due_calcoli_ripiego, simboli_due_calcoli_ripiego
    )
    macho_due_calcoli_ripiego = tale.crea_macho(codice_due_calcoli_ripiego)
    if (
        len(codice_due_calcoli_ripiego) <= len(codice_due_legami_ripiego)
        or len(talo_due_calcoli_ripiego) <= len(talo_due_legami_ripiego)
    ):
        raise AssertionError("il secondo calcolo non raggiunge la parte posteriore")
    sorgente_riuso_locale_ripiego = (
        VETTORE_RIUSO_LOCALE_RIPIEGO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_text(
            encoding="utf-8"
        )
    )
    procedure_riuso_locale_ripiego = tale.analizza(sorgente_riuso_locale_ripiego)
    tabella_riuso_locale_ripiego = tale.verifica_tipi(
        procedure_riuso_locale_ripiego
    )
    semantica_riuso_locale_ripiego = tale0_centrale(
        procedure_riuso_locale_ripiego
    )
    corpo_riuso = semantica_riuso_locale_ripiego["modulo"]["dichiarazioni"][2]["corpo"]
    secondo_riuso = corpo_riuso.get("corpo", {})
    terzo_riuso = secondo_riuso.get("corpo", {})
    recupero_riuso = terzo_riuso.get("corpo", {})
    if (
        corpo_riuso.get("inizializzatore", {}).get("operandi", [])
        != [
            {"forma": "riferimento", "tipo": "Intero", "categoria": "parametro", "indice": 1},
            {"forma": "riferimento", "tipo": "Intero", "categoria": "parametro", "indice": 2},
        ]
        or secondo_riuso.get("indice") != 1
        or secondo_riuso.get("inizializzatore", {}).get("operandi", [])
        != [
            {"forma": "riferimento", "tipo": "Intero", "categoria": "locale", "indice": 0},
            {"forma": "riferimento", "tipo": "Intero", "categoria": "parametro", "indice": 2},
        ]
        or terzo_riuso.get("indice") != 2
        or terzo_riuso.get("inizializzatore", {}).get("operandi", [])
        != [
            {"forma": "riferimento", "tipo": "Intero", "categoria": "locale", "indice": 0},
            {"forma": "riferimento", "tipo": "Intero", "categoria": "locale", "indice": 1},
        ]
        or recupero_riuso.get("ripiego")
        != {"forma": "riferimento", "tipo": "Intero", "categoria": "locale", "indice": 2}
    ):
        raise AssertionError("il riuso locale non forma il diamante T0Z1 atteso")
    ri_riuso_locale_ripiego = abbassa_ri(procedure_riuso_locale_ripiego)
    valida_ri(ri_riuso_locale_ripiego)
    rig1_riuso_locale_ripiego = codifica_ri_binaria(ri_riuso_locale_ripiego)
    istruzioni_errore_riuso = ri_riuso_locale_ripiego["procedure"][2]["blocchi"][2]["istruzioni"]
    if (
        tale.valuta(tabella_riuso_locale_ripiego, "principale", ()) != 42
        or esegui_ri(ri_riuso_locale_ripiego, "principale", ()) != 42
        or [i.get("operandi") for i in istruzioni_errore_riuso if i["operazione"] == "somma"]
        != [["%3", "%4"], ["%5", "%4"], ["%5", "%6"]]
        or len(rig1_riuso_locale_ripiego) <= len(rig1_due_calcoli_ripiego)
    ):
        raise AssertionError("il valore locale non raggiunge due consumatori distinti nella RI")
    varianti_riuso_locale_ripiego = (
        (sorgente_riuso_locale_ripiego.replace("errore(7)", "successo(24)"), 24),
        (
            sorgente_riuso_locale_ripiego.replace(
                "gestisce(esito, 18, 2)", "gestisce(esito, 17, 1)"
            ),
            37,
        ),
    )
    for sorgente_variante, atteso in varianti_riuso_locale_ripiego:
        procedure_variante = tale.analizza(sorgente_variante)
        tabella_variante = tale.verifica_tipi(procedure_variante)
        ri_variante = abbassa_ri(procedure_variante)
        valida_ri(ri_variante)
        if (
            tale.valuta(tabella_variante, "principale", ()) != atteso
            or esegui_ri(ri_variante, "principale", ()) != atteso
        ):
            raise AssertionError("la variante del riuso locale non discrimina l'uscita")
    casi_sorgente_riuso = (
        ("base più incremento", "base più base"),
        ("parziale più incremento", "base più incremento"),
        ("parziale più avanzato", "avanzato più avanzato"),
        ("parziale più avanzato", "avanzato più parziale"),
        ("recupera(esito, ripiego)", "recupera(esito, avanzato)"),
        ("sia avanzato: Intero", "sia avanzato: RisultatoIntero"),
        ("sia ripiego: Intero", "sia altro: Intero"),
        (
            "sia ripiego: Intero = parziale più avanzato.",
            "sia ripiego: Intero = parziale più avanzato. sia altro: Intero = ripiego.",
        ),
    )
    for originale, sostituzione in casi_sorgente_riuso:
        try:
            tale.verifica_tipi(
                tale.analizza(
                    sorgente_riuso_locale_ripiego.replace(originale, sostituzione)
                )
            )
        except tale.Diagnosi:
            pass
        else:
            raise AssertionError("sorgente con riuso locale incompatibile accettato")
    casi_ri_riuso: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri_riuso_locale_ripiego)); copia["procedure"][2]["blocchi"][2]["istruzioni"][3]["operandi"][0] = "%9"; casi_ri_riuso.append(copia)
    copia = json.loads(json.dumps(ri_riuso_locale_ripiego)); copia["procedure"][2]["blocchi"][2]["istruzioni"][4]["operandi"][0] = "%7"; casi_ri_riuso.append(copia)
    copia = json.loads(json.dumps(ri_riuso_locale_ripiego)); copia["procedure"][2]["blocchi"][2]["istruzioni"][5]["operandi"][0] = "%9"; casi_ri_riuso.append(copia)
    copia = json.loads(json.dumps(ri_riuso_locale_ripiego)); copia["procedure"][2]["blocchi"][2]["istruzioni"][5]["operandi"][1] = "%9"; casi_ri_riuso.append(copia)
    copia = json.loads(json.dumps(ri_riuso_locale_ripiego)); copia["procedure"][2]["blocchi"][2]["istruzioni"][5]["destinazione"] = "%6"; casi_ri_riuso.append(copia)
    copia = json.loads(json.dumps(ri_riuso_locale_ripiego)); copia["procedure"][2]["blocchi"][2]["istruzioni"][6]["valore"] = "%9"; casi_ri_riuso.append(copia)
    for caso in casi_ri_riuso:
        try:
            valida_ri(caso)
        except ErroreRI:
            pass
        else:
            raise AssertionError("RI del riuso locale incompatibile accettata")
    codice_riuso_locale_ripiego, simboli_riuso_locale_ripiego = A64DaRI(
        ri_riuso_locale_ripiego
    ).costruisci()
    talo_riuso_locale_ripiego = tale.crea_talo(
        codice_riuso_locale_ripiego, simboli_riuso_locale_ripiego
    )
    macho_riuso_locale_ripiego = tale.crea_macho(codice_riuso_locale_ripiego)
    if (
        len(codice_riuso_locale_ripiego) <= len(codice_due_calcoli_ripiego)
        or len(talo_riuso_locale_ripiego) <= len(talo_due_calcoli_ripiego)
    ):
        raise AssertionError("il terzo calcolo non raggiunge la parte posteriore")
    sorgente_blocchi_dominati = (
        VETTORE_RIUSO_LOCALE_BLOCCHI_DOMINATI_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_text(
            encoding="utf-8"
        )
    )
    procedure_blocchi_dominati = tale.analizza(sorgente_blocchi_dominati)
    tabella_blocchi_dominati = tale.verifica_tipi(procedure_blocchi_dominati)
    semantica_blocchi_dominati = tale0_centrale(procedure_blocchi_dominati)
    corpo_blocchi_dominati = semantica_blocchi_dominati["modulo"]["dichiarazioni"][2]["corpo"]
    alternativa_dominata = corpo_blocchi_dominati.get("corpo", {}).get(
        "inizializzatore", {}
    )
    riferimento_parziale = {
        "forma": "riferimento", "tipo": "Intero",
        "categoria": "locale", "indice": 0,
    }
    if (
        alternativa_dominata.get("forma") != "alternativa"
        or alternativa_dominata.get("condizione", {}).get("operandi", [None, None])[1]
        != {"forma": "letterale", "tipo": "Intero", "valore": 2}
        or alternativa_dominata.get("quando_vero", {}).get("operandi", [None])[0]
        != riferimento_parziale
        or alternativa_dominata.get("quando_falso", {}).get("operandi", [None])[0]
        != riferimento_parziale
    ):
        raise AssertionError("la T0Z1 non conserva il locale condiviso nei due rami")
    ri_blocchi_dominati = abbassa_ri(procedure_blocchi_dominati)
    valida_ri(ri_blocchi_dominati)
    rig1_blocchi_dominati = codifica_ri_binaria(ri_blocchi_dominati)
    blocchi_gestisce_dominati = ri_blocchi_dominati["procedure"][2]["blocchi"]
    if (
        [blocco["nome"] for blocco in blocchi_gestisce_dominati]
        != [
            "ingresso", "successo", "errore", "ripiego_vero", "ripiego_falso",
        ]
        or [
            [istruzione["operazione"] for istruzione in blocco["istruzioni"]]
            for blocco in blocchi_gestisce_dominati[2:]
        ]
        != [
            [
                "parametro_blocco", "parametro", "parametro", "somma",
                "costante", "confronta_uguale", "salta_se",
            ],
            ["somma", "restituisci"],
            ["somma", "restituisci"],
        ]
        or blocchi_gestisce_dominati[3]["istruzioni"][0].get("operandi")
        != ["%5", "%4"]
        or blocchi_gestisce_dominati[4]["istruzioni"][0].get("operandi")
        != ["%5", "%3"]
        or tale.valuta(tabella_blocchi_dominati, "principale", ()) != 42
        or esegui_ri(ri_blocchi_dominati, "principale", ()) != 42
    ):
        raise AssertionError("il valore dominante non raggiunge entrambi i rami RI")
    varianti_blocchi_dominati = (
        (sorgente_blocchi_dominati.replace("errore(7)", "successo(24)"), 24),
        (
            sorgente_blocchi_dominati.replace(
                "gestisce(esito, 38, 2)", "gestisce(esito, 18, 1)"
            ),
            37,
        ),
    )
    for sorgente_variante, atteso in varianti_blocchi_dominati:
        procedure_variante = tale.analizza(sorgente_variante)
        tabella_variante = tale.verifica_tipi(procedure_variante)
        ri_variante = abbassa_ri(procedure_variante)
        valida_ri(ri_variante)
        if (
            tale.valuta(tabella_variante, "principale", ()) != atteso
            or esegui_ri(ri_variante, "principale", ()) != atteso
        ):
            raise AssertionError("la variante dei blocchi dominati non discrimina l'uscita")
    casi_sorgente_blocchi_dominati = (
        ("base più incremento", "incremento più base"),
        ("incremento uguale 2", "base uguale 2"),
        ("incremento uguale 2", "incremento uguale 3"),
        ("parziale più incremento altrimenti", "base più incremento altrimenti"),
        ("altrimenti parziale più base", "altrimenti parziale più incremento"),
        ("altrimenti parziale più base", "altrimenti base più parziale"),
        ("recupera(esito, ripiego)", "recupera(esito, parziale)"),
        ("sia ripiego: Intero", "sia ripiego: RisultatoIntero"),
    )
    for originale, sostituzione in casi_sorgente_blocchi_dominati:
        try:
            tale.verifica_tipi(
                tale.analizza(
                    sorgente_blocchi_dominati.replace(originale, sostituzione)
                )
            )
        except tale.Diagnosi:
            pass
        else:
            raise AssertionError("sorgente con dominanza incompatibile accettato")
    casi_ri_blocchi_dominati: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri_blocchi_dominati)); copia["procedure"][2]["blocchi"][3]["istruzioni"][0]["operandi"][0] = "%9"; casi_ri_blocchi_dominati.append(copia)
    copia = json.loads(json.dumps(ri_blocchi_dominati)); copia["procedure"][2]["blocchi"][4]["istruzioni"][0]["operandi"][0] = "%8"; casi_ri_blocchi_dominati.append(copia)
    copia = json.loads(json.dumps(ri_blocchi_dominati)); copia["procedure"][2]["blocchi"][2]["istruzioni"][3]["operandi"][0] = "%8"; casi_ri_blocchi_dominati.append(copia)
    copia = json.loads(json.dumps(ri_blocchi_dominati)); copia["procedure"][2]["blocchi"][2]["istruzioni"][6]["condizione"] = "%5"; casi_ri_blocchi_dominati.append(copia)
    copia = json.loads(json.dumps(ri_blocchi_dominati)); copia["procedure"][2]["blocchi"][2]["istruzioni"][6]["vero"] = "ripiego_falso"; casi_ri_blocchi_dominati.append(copia)
    copia = json.loads(json.dumps(ri_blocchi_dominati)); copia["procedure"][2]["blocchi"][3]["istruzioni"][0]["destinazione"] = "%9"; casi_ri_blocchi_dominati.append(copia)
    for caso in casi_ri_blocchi_dominati:
        try:
            valida_ri(caso)
        except ErroreRI:
            pass
        else:
            raise AssertionError("RI con dominanza incompatibile accettata")
    codice_blocchi_dominati, simboli_blocchi_dominati = A64DaRI(
        ri_blocchi_dominati
    ).costruisci()
    talo_blocchi_dominati = tale.crea_talo(
        codice_blocchi_dominati, simboli_blocchi_dominati
    )
    macho_blocchi_dominati = tale.crea_macho(codice_blocchi_dominati)
    sorgente_unione_post_ramo = (
        VETTORE_UNIONE_LOCALE_POST_RAMO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_text(
            encoding="utf-8"
        )
    )
    procedure_unione_post_ramo = tale.analizza(sorgente_unione_post_ramo)
    tabella_unione_post_ramo = tale.verifica_tipi(procedure_unione_post_ramo)
    semantica_unione_post_ramo = tale0_centrale(procedure_unione_post_ramo)
    ri_unione_post_ramo = abbassa_ri(procedure_unione_post_ramo)
    valida_ri(ri_unione_post_ramo)
    rig1_unione_post_ramo = codifica_ri_binaria(ri_unione_post_ramo)
    blocchi_unione_post_ramo = ri_unione_post_ramo["procedure"][2]["blocchi"]
    if (
        [blocco["nome"] for blocco in blocchi_unione_post_ramo]
        != [
            "ingresso", "successo", "errore", "ripiego_vero",
            "ripiego_falso", "unione",
        ]
        or [
            [istruzione["operazione"] for istruzione in blocco["istruzioni"]]
            for blocco in blocchi_unione_post_ramo[2:]
        ]
        != [
            [
                "parametro_blocco", "parametro", "parametro", "somma",
                "confronta_uguale", "salta_se",
            ],
            ["somma", "salta_con"],
            ["somma", "salta_con"],
            ["parametro_blocco", "somma", "restituisci"],
        ]
        or blocchi_unione_post_ramo[3]["istruzioni"][1].get("argomenti")
        != ["%7"]
        or blocchi_unione_post_ramo[4]["istruzioni"][1].get("argomenti")
        != ["%8"]
        or blocchi_unione_post_ramo[5]["istruzioni"][1].get("operandi")
        != ["%9", "%4"]
        or tale.valuta(tabella_unione_post_ramo, "principale", ()) != 42
        or esegui_ri(ri_unione_post_ramo, "principale", ()) != 42
    ):
        raise AssertionError("l'unione post-ramo non conserva il valore selezionato")
    varianti_unione_post_ramo = (
        (sorgente_unione_post_ramo.replace("errore(7)", "successo(24)"), 24),
        (
            sorgente_unione_post_ramo.replace(
                "gestisce(esito, 19, 2)", "gestisce(esito, 10, 10)"
            ),
            40,
        ),
    )
    for sorgente_variante, atteso in varianti_unione_post_ramo:
        procedure_variante = tale.analizza(sorgente_variante)
        tabella_variante = tale.verifica_tipi(procedure_variante)
        ri_variante = abbassa_ri(procedure_variante)
        valida_ri(ri_variante)
        if (
            tale.valuta(tabella_variante, "principale", ()) != atteso
            or esegui_ri(ri_variante, "principale", ()) != atteso
        ):
            raise AssertionError("la variante dell'unione post-ramo non discrimina l'uscita")
    casi_sorgente_unione_post_ramo = (
        ("base più incremento", "incremento più base"),
        ("incremento uguale base", "base uguale incremento"),
        ("incremento uguale base", "incremento uguale incremento"),
        ("parziale più incremento altrimenti", "base più incremento altrimenti"),
        ("altrimenti parziale più base", "altrimenti parziale più incremento"),
        ("scelto più incremento", "incremento più scelto"),
        ("scelto più incremento", "parziale più incremento"),
        ("recupera(esito, ripiego)", "recupera(esito, scelto)"),
    )
    for originale, sostituzione in casi_sorgente_unione_post_ramo:
        try:
            tale.verifica_tipi(
                tale.analizza(
                    sorgente_unione_post_ramo.replace(originale, sostituzione)
                )
            )
        except tale.Diagnosi:
            pass
        else:
            raise AssertionError("sorgente con unione post-ramo incompatibile accettato")
    casi_ri_unione_post_ramo: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri_unione_post_ramo)); copia["procedure"][2]["blocchi"][3]["istruzioni"][0]["operandi"][0] = "%8"; casi_ri_unione_post_ramo.append(copia)
    copia = json.loads(json.dumps(ri_unione_post_ramo)); copia["procedure"][2]["blocchi"][4]["istruzioni"][0]["operandi"][0] = "%7"; casi_ri_unione_post_ramo.append(copia)
    copia = json.loads(json.dumps(ri_unione_post_ramo)); copia["procedure"][2]["blocchi"][5]["istruzioni"][1]["operandi"][0] = "%7"; casi_ri_unione_post_ramo.append(copia)
    copia = json.loads(json.dumps(ri_unione_post_ramo)); copia["procedure"][2]["blocchi"][5]["istruzioni"][1]["operandi"][1] = "%8"; casi_ri_unione_post_ramo.append(copia)
    copia = json.loads(json.dumps(ri_unione_post_ramo)); copia["procedure"][2]["blocchi"][3]["istruzioni"][1]["argomenti"][0] = "%8"; casi_ri_unione_post_ramo.append(copia)
    copia = json.loads(json.dumps(ri_unione_post_ramo)); copia["procedure"][2]["blocchi"][4]["istruzioni"][1]["argomenti"][0] = "%7"; casi_ri_unione_post_ramo.append(copia)
    copia = json.loads(json.dumps(ri_unione_post_ramo)); copia["procedure"][2]["blocchi"][5]["istruzioni"][0]["destinazione"] = "%8"; casi_ri_unione_post_ramo.append(copia)
    copia = json.loads(json.dumps(ri_unione_post_ramo)); copia["procedure"][2]["blocchi"][4]["istruzioni"][1]["blocco"] = "ripiego_vero"; casi_ri_unione_post_ramo.append(copia)
    for caso in casi_ri_unione_post_ramo:
        try:
            valida_ri(caso)
        except ErroreRI:
            pass
        else:
            raise AssertionError("RI con unione post-ramo incompatibile accettata")
    codice_unione_post_ramo, simboli_unione_post_ramo = A64DaRI(
        ri_unione_post_ramo
    ).costruisci()
    talo_unione_post_ramo = tale.crea_talo(
        codice_unione_post_ramo, simboli_unione_post_ramo
    )
    macho_unione_post_ramo = tale.crea_macho(codice_unione_post_ramo)
    sorgente_riuso_post_unione = (
        VETTORE_RIUSO_LOCALE_CONTINUAZIONE_UNIONE_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_text(
            encoding="utf-8"
        )
    )
    procedure_riuso_post_unione = tale.analizza(sorgente_riuso_post_unione)
    tabella_riuso_post_unione = tale.verifica_tipi(procedure_riuso_post_unione)
    semantica_riuso_post_unione = tale0_centrale(procedure_riuso_post_unione)
    ri_riuso_post_unione = abbassa_ri(procedure_riuso_post_unione)
    valida_ri(ri_riuso_post_unione)
    rig1_riuso_post_unione = codifica_ri_binaria(ri_riuso_post_unione)
    blocchi_riuso_post_unione = ri_riuso_post_unione["procedure"][2]["blocchi"]
    if (
        [blocco["nome"] for blocco in blocchi_riuso_post_unione]
        != [
            "ingresso", "successo", "errore", "ripiego_vero",
            "ripiego_falso", "unione",
        ]
        or [
            [istruzione["operazione"] for istruzione in blocco["istruzioni"]]
            for blocco in blocchi_riuso_post_unione[2:]
        ]
        != [
            [
                "parametro_blocco", "parametro", "parametro", "somma",
                "confronta_uguale", "salta_se",
            ],
            ["somma", "salta_con"],
            ["salta_con"],
            ["parametro_blocco", "somma", "somma", "restituisci"],
        ]
        or blocchi_riuso_post_unione[3]["istruzioni"][1].get("argomenti")
        != ["%7"]
        or blocchi_riuso_post_unione[4]["istruzioni"][0].get("argomenti")
        != ["%5"]
        or blocchi_riuso_post_unione[5]["istruzioni"][1].get("operandi")
        != ["%8", "%4"]
        or blocchi_riuso_post_unione[5]["istruzioni"][2].get("operandi")
        != ["%8", "%9"]
        or tale.valuta(tabella_riuso_post_unione, "principale", ()) != 42
        or esegui_ri(ri_riuso_post_unione, "principale", ()) != 42
    ):
        raise AssertionError("il valore unito non raggiunge entrambi i calcoli successivi")
    varianti_riuso_post_unione = (
        (sorgente_riuso_post_unione.replace("errore(7)", "successo(24)"), 24),
        (
            sorgente_riuso_post_unione.replace(
                "gestisce(esito, 18, 2)", "gestisce(esito, 10, 10)"
            ),
            70,
        ),
    )
    for sorgente_variante, atteso in varianti_riuso_post_unione:
        procedure_variante = tale.analizza(sorgente_variante)
        tabella_variante = tale.verifica_tipi(procedure_variante)
        ri_variante = abbassa_ri(procedure_variante)
        valida_ri(ri_variante)
        if (
            tale.valuta(tabella_variante, "principale", ()) != atteso
            or esegui_ri(ri_variante, "principale", ()) != atteso
        ):
            raise AssertionError("la variante del riuso post-unione non discrimina l'uscita")
    casi_sorgente_riuso_post_unione = (
        ("base più incremento", "incremento più base"),
        ("incremento uguale base", "base uguale incremento"),
        ("incremento uguale base", "incremento uguale incremento"),
        ("parziale più incremento altrimenti", "base più incremento altrimenti"),
        ("altrimenti parziale.", "altrimenti incremento."),
        ("scelto più incremento", "incremento più scelto"),
        ("scelto più ripiego", "ripiego più scelto"),
        ("recupera(esito, totale)", "recupera(esito, ripiego)"),
    )
    for originale, sostituzione in casi_sorgente_riuso_post_unione:
        try:
            tale.verifica_tipi(
                tale.analizza(
                    sorgente_riuso_post_unione.replace(originale, sostituzione)
                )
            )
        except tale.Diagnosi:
            pass
        else:
            raise AssertionError("sorgente con riuso post-unione incompatibile accettato")
    casi_ri_riuso_post_unione: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri_riuso_post_unione)); copia["procedure"][2]["blocchi"][3]["istruzioni"][0]["operandi"][0] = "%8"; casi_ri_riuso_post_unione.append(copia)
    copia = json.loads(json.dumps(ri_riuso_post_unione)); copia["procedure"][2]["blocchi"][3]["istruzioni"][1]["argomenti"][0] = "%8"; casi_ri_riuso_post_unione.append(copia)
    copia = json.loads(json.dumps(ri_riuso_post_unione)); copia["procedure"][2]["blocchi"][4]["istruzioni"][0]["argomenti"][0] = "%7"; casi_ri_riuso_post_unione.append(copia)
    copia = json.loads(json.dumps(ri_riuso_post_unione)); copia["procedure"][2]["blocchi"][4]["istruzioni"][0]["argomenti"] = []; casi_ri_riuso_post_unione.append(copia)
    copia = json.loads(json.dumps(ri_riuso_post_unione)); copia["procedure"][2]["blocchi"][5]["istruzioni"][0]["destinazione"] = "%9"; casi_ri_riuso_post_unione.append(copia)
    copia = json.loads(json.dumps(ri_riuso_post_unione)); copia["procedure"][2]["blocchi"][5]["istruzioni"][1]["operandi"][0] = "%7"; casi_ri_riuso_post_unione.append(copia)
    copia = json.loads(json.dumps(ri_riuso_post_unione)); copia["procedure"][2]["blocchi"][5]["istruzioni"][2]["operandi"][1] = "%10"; casi_ri_riuso_post_unione.append(copia)
    copia = json.loads(json.dumps(ri_riuso_post_unione)); copia["procedure"][2]["blocchi"][5]["istruzioni"][3]["valore"] = "%11"; casi_ri_riuso_post_unione.append(copia)
    for indice, caso in enumerate(casi_ri_riuso_post_unione):
        try:
            valida_ri(caso)
        except ErroreRI:
            pass
        else:
            raise AssertionError(f"RI con riuso post-unione incompatibile {indice} accettata")
    codice_riuso_post_unione, simboli_riuso_post_unione = A64DaRI(
        ri_riuso_post_unione
    ).costruisci()
    talo_riuso_post_unione = tale.crea_talo(
        codice_riuso_post_unione, simboli_riuso_post_unione
    )
    macho_riuso_post_unione = tale.crea_macho(codice_riuso_post_unione)
    sorgente_due_componenti = (
        VETTORE_DUE_COMPONENTI_UNIONE_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_text(
            encoding="utf-8"
        )
    )
    procedure_due_componenti = tale.analizza(sorgente_due_componenti)
    tabella_due_componenti = tale.verifica_tipi(procedure_due_componenti)
    semantica_due_componenti = tale0_centrale(procedure_due_componenti)
    ri_due_componenti = abbassa_ri(procedure_due_componenti)
    valida_ri(ri_due_componenti)
    rig1_due_componenti = codifica_ri_binaria(ri_due_componenti)
    blocchi_due_componenti = ri_due_componenti["procedure"][2]["blocchi"]
    if (
        [blocco["nome"] for blocco in blocchi_due_componenti]
        != [
            "ingresso", "successo", "errore", "ripiego_vero",
            "ripiego_falso", "unione",
        ]
        or [
            [istruzione["operazione"] for istruzione in blocco["istruzioni"]]
            for blocco in blocchi_due_componenti[2:]
        ]
        != [
            [
                "parametro_blocco", "parametro", "parametro",
                "confronta_uguale", "salta_se",
            ],
            ["salta_con"],
            ["somma", "salta_con"],
            [
                "parametro_blocco", "parametro_blocco", "somma", "somma",
                "restituisci",
            ],
        ]
        or blocchi_due_componenti[3]["istruzioni"][0].get("argomenti")
        != ["%3", "%4"]
        or blocchi_due_componenti[4]["istruzioni"][1].get("argomenti")
        != ["%6", "%3"]
        or blocchi_due_componenti[5]["istruzioni"][0].get("indice") != 0
        or blocchi_due_componenti[5]["istruzioni"][1].get("indice") != 1
        or blocchi_due_componenti[5]["istruzioni"][2].get("operandi")
        != ["%7", "%8"]
        or blocchi_due_componenti[5]["istruzioni"][3].get("operandi")
        != ["%7", "%9"]
        or tale.valuta(tabella_due_componenti, "principale", ()) != 42
        or esegui_ri(ri_due_componenti, "principale", ()) != 42
    ):
        raise AssertionError(
            "le due componenti non attraversano la stessa unione tipata"
        )
    varianti_due_componenti = (
        (sorgente_due_componenti.replace("errore(7)", "successo(24)"), 24),
        (
            sorgente_due_componenti.replace(
                "gestisce(esito, 10, 6)", "gestisce(esito, 10, 10)"
            ),
            30,
        ),
    )
    for sorgente_variante, atteso in varianti_due_componenti:
        procedure_variante = tale.analizza(sorgente_variante)
        tabella_variante = tale.verifica_tipi(procedure_variante)
        ri_variante = abbassa_ri(procedure_variante)
        valida_ri(ri_variante)
        if (
            tale.valuta(tabella_variante, "principale", ()) != atteso
            or esegui_ri(ri_variante, "principale", ()) != atteso
        ):
            raise AssertionError(
                "la variante dell'unione a due componenti non discrimina l'uscita"
            )
    casi_sorgente_due_componenti = (
        (
            "sia scelto: Intero = se incremento uguale base",
            "sia scelto: Intero = se base uguale incremento",
        ),
        (
            "allora base altrimenti base più incremento",
            "allora incremento altrimenti base più incremento",
        ),
        (
            "altrimenti base più incremento.",
            "altrimenti incremento più base.",
        ),
        (
            "sia passo: Intero = se incremento uguale base",
            "sia passo: Intero = se base uguale incremento",
        ),
        (
            "allora incremento altrimenti base.",
            "allora base altrimenti base.",
        ),
        (
            "allora incremento altrimenti base.",
            "allora incremento altrimenti incremento.",
        ),
        ("scelto più passo", "passo più scelto"),
        ("recupera(esito, totale)", "recupera(esito, ripiego)"),
    )
    for originale, sostituzione in casi_sorgente_due_componenti:
        try:
            tale.verifica_tipi(
                tale.analizza(
                    sorgente_due_componenti.replace(originale, sostituzione, 1)
                )
            )
        except tale.Diagnosi:
            pass
        else:
            raise AssertionError(
                "sorgente con due componenti d'unione incompatibile accettato"
            )
    casi_ri_due_componenti: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri_due_componenti)); copia["procedure"][2]["blocchi"][3]["istruzioni"][0]["argomenti"] = ["%3"]; casi_ri_due_componenti.append(copia)
    copia = json.loads(json.dumps(ri_due_componenti)); copia["procedure"][2]["blocchi"][3]["istruzioni"][0]["argomenti"][1] = "%6"; casi_ri_due_componenti.append(copia)
    copia = json.loads(json.dumps(ri_due_componenti)); copia["procedure"][2]["blocchi"][4]["istruzioni"][1]["argomenti"].append("%4"); casi_ri_due_componenti.append(copia)
    copia = json.loads(json.dumps(ri_due_componenti)); copia["procedure"][2]["blocchi"][4]["istruzioni"][1]["argomenti"][1] = "%7"; casi_ri_due_componenti.append(copia)
    copia = json.loads(json.dumps(ri_due_componenti)); copia["procedure"][2]["blocchi"][5]["istruzioni"][1]["indice"] = 0; casi_ri_due_componenti.append(copia)
    copia = json.loads(json.dumps(ri_due_componenti)); copia["procedure"][2]["blocchi"][5]["istruzioni"][1]["destinazione"] = "%7"; casi_ri_due_componenti.append(copia)
    copia = json.loads(json.dumps(ri_due_componenti)); copia["procedure"][2]["blocchi"][5]["istruzioni"][2]["operandi"][1] = "%6"; casi_ri_due_componenti.append(copia)
    copia = json.loads(json.dumps(ri_due_componenti)); copia["procedure"][2]["blocchi"][5]["istruzioni"][4]["valore"] = "%12"; casi_ri_due_componenti.append(copia)
    for indice, caso in enumerate(casi_ri_due_componenti):
        try:
            valida_ri(caso)
        except ErroreRI:
            pass
        else:
            raise AssertionError(
                f"RI con due componenti d'unione incompatibile {indice} accettata"
            )
    codice_due_componenti, simboli_due_componenti = A64DaRI(
        ri_due_componenti
    ).costruisci()
    talo_due_componenti = tale.crea_talo(
        codice_due_componenti, simboli_due_componenti
    )
    macho_due_componenti = tale.crea_macho(codice_due_componenti)
    sorgente_risultato_composto_unione = (
        VETTORE_RISULTATO_COMPOSTO_ATTRAVERSO_UNIONE.read_text(encoding="utf-8")
    )
    procedure_risultato_composto_unione = tale.analizza(
        sorgente_risultato_composto_unione
    )
    tabella_risultato_composto_unione = tale.verifica_tipi(
        procedure_risultato_composto_unione
    )
    semantica_risultato_composto_unione = tale0_centrale(
        procedure_risultato_composto_unione
    )
    corpo_risultato_composto_unione = (
        semantica_risultato_composto_unione["modulo"]["dichiarazioni"][2]["corpo"]
    )
    if (
        corpo_risultato_composto_unione.get("forma") != "recupero_risultato"
        or corpo_risultato_composto_unione.get("risultato", {}).get("forma")
        != "alternativa"
        or corpo_risultato_composto_unione["risultato"].get("tipo")
        != "Risultato[Intero,Intero]"
        or corpo_risultato_composto_unione["risultato"]
        .get("quando_vero", {})
        .get("tipo")
        != "Risultato[Intero,Intero]"
        or corpo_risultato_composto_unione["risultato"]
        .get("quando_falso", {})
        .get("tipo")
        != "Risultato[Intero,Intero]"
    ):
        raise AssertionError("TALE-0 perde il tipo composto dell'alternativa")
    ri_risultato_composto_unione = abbassa_ri(
        procedure_risultato_composto_unione
    )
    valida_ri(ri_risultato_composto_unione)
    rig1_risultato_composto_unione = codifica_ri_binaria(
        ri_risultato_composto_unione
    )
    if (
        decodifica_ri_binaria(rig1_risultato_composto_unione)
        != ri_risultato_composto_unione
    ):
        raise AssertionError("round-trip RIG1 del risultato composto non canonico")
    blocchi_risultato_composto_unione = (
        ri_risultato_composto_unione["procedure"][2]["blocchi"]
    )
    if (
        [blocco["nome"] for blocco in blocchi_risultato_composto_unione]
        != [
            "ingresso", "caso_inoltra", "caso_successo", "unione",
            "successo", "errore",
        ]
        or [
            [istruzione["operazione"] for istruzione in blocco["istruzioni"]]
            for blocco in blocchi_risultato_composto_unione
        ]
        != [
            ["costante", "costante", "confronta_uguale", "salta_se"],
            ["chiama", "salta_con"],
            ["costante", "inietta_somma", "salta_con"],
            ["parametro_blocco", "salta_somma"],
            ["parametro_blocco", "restituisci"],
            ["parametro_blocco", "restituisci"],
        ]
        or blocchi_risultato_composto_unione[1]["istruzioni"][1].get("argomenti")
        != ["%3"]
        or blocchi_risultato_composto_unione[2]["istruzioni"][2].get("argomenti")
        != ["%5"]
        or blocchi_risultato_composto_unione[3]["istruzioni"][0].get("tipo")
        != "Somma[Intero,Intero]"
        or blocchi_risultato_composto_unione[3]["istruzioni"][0].get("indice")
        != 0
        or tale.valuta(tabella_risultato_composto_unione, "principale", ()) != 42
        or esegui_ri(ri_risultato_composto_unione, "principale", ()) != 42
    ):
        raise AssertionError("il risultato composto non attraversa l'unione tipata")
    varianti_risultato_composto_unione = (
        (
            sorgente_risultato_composto_unione.replace(
                "errore(7)", "successo(24)"
            ),
            24,
        ),
        (
            sorgente_risultato_composto_unione.replace(
                "42 uguale 0", "42 uguale 42"
            ),
            30,
        ),
    )
    macho_varianti_risultato_composto_unione: dict[int, bytes] = {}
    for sorgente_variante, atteso in varianti_risultato_composto_unione:
        procedure_variante = tale.analizza(sorgente_variante)
        tabella_variante = tale.verifica_tipi(procedure_variante)
        ri_variante = abbassa_ri(procedure_variante)
        valida_ri(ri_variante)
        if (
            tale.valuta(tabella_variante, "principale", ()) != atteso
            or esegui_ri(ri_variante, "principale", ()) != atteso
        ):
            raise AssertionError(
                "la variante del risultato composto non discrimina l'uscita"
            )
        codice_variante, _ = A64DaRI(ri_variante).costruisci()
        macho_varianti_risultato_composto_unione[atteso] = tale.crea_macho(
            codice_variante
        )
    casi_sorgente_risultato_composto_unione = (
        ("successo(30)", "30"),
        ("altrimenti inoltra()", "altrimenti 42"),
        (", 42).", ", errore(42))."),
        ("se 42 uguale 0", "se successo(42) uguale 0"),
        ("altrimenti inoltra()", "altrimenti inoltra(1)"),
        ("successo(30)", "successo(inoltra())"),
        (", 42).", ", 41)."),
        (
            "funzione inoltra() restituisce RisultatoIntero.",
            "funzione inoltra() restituisce Intero.",
        ),
    )
    for originale, sostituzione in casi_sorgente_risultato_composto_unione:
        try:
            procedure_ostili = tale.analizza(
                sorgente_risultato_composto_unione.replace(
                    originale, sostituzione, 1
                )
            )
            tale.verifica_tipi(procedure_ostili)
            abbassa_ri(procedure_ostili)
        except (tale.Diagnosi, ValueError):
            pass
        else:
            raise AssertionError("sorgente con risultato composto illecito accettato")
    casi_ri_risultato_composto_unione: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri_risultato_composto_unione)); copia["procedure"][2]["blocchi"][3]["istruzioni"][0]["tipo"] = "Intero"; casi_ri_risultato_composto_unione.append(copia)
    copia = json.loads(json.dumps(ri_risultato_composto_unione)); copia["procedure"][2]["blocchi"][3]["istruzioni"][0]["indice"] = 1; casi_ri_risultato_composto_unione.append(copia)
    copia = json.loads(json.dumps(ri_risultato_composto_unione)); copia["procedure"][2]["blocchi"][1]["istruzioni"][1]["argomenti"] = []; casi_ri_risultato_composto_unione.append(copia)
    copia = json.loads(json.dumps(ri_risultato_composto_unione)); copia["procedure"][2]["blocchi"][2]["istruzioni"][2]["argomenti"] = ["%4"]; casi_ri_risultato_composto_unione.append(copia)
    copia = json.loads(json.dumps(ri_risultato_composto_unione)); copia["procedure"][2]["blocchi"][3]["istruzioni"][0]["destinazione"] = "%5"; casi_ri_risultato_composto_unione.append(copia)
    copia = json.loads(json.dumps(ri_risultato_composto_unione)); copia["procedure"][2]["blocchi"][3]["istruzioni"][1]["valore"] = "%3"; casi_ri_risultato_composto_unione.append(copia)
    copia = json.loads(json.dumps(ri_risultato_composto_unione)); copia["procedure"][2]["blocchi"][4]["istruzioni"][0]["tipo"] = "Somma[Intero,Intero]"; casi_ri_risultato_composto_unione.append(copia)
    copia = json.loads(json.dumps(ri_risultato_composto_unione)); copia["procedure"][2]["blocchi"][5]["istruzioni"][1]["valore"] = "%7"; casi_ri_risultato_composto_unione.append(copia)
    for indice, caso in enumerate(casi_ri_risultato_composto_unione):
        try:
            valida_ri(caso)
        except ErroreRI:
            pass
        else:
            raise AssertionError(
                f"RI con risultato composto illecito {indice} accettata"
            )
    codice_risultato_composto_unione, simboli_risultato_composto_unione = (
        A64DaRI(ri_risultato_composto_unione).costruisci()
    )
    talo_risultato_composto_unione = tale.crea_talo(
        codice_risultato_composto_unione, simboli_risultato_composto_unione
    )
    macho_risultato_composto_unione = tale.crea_macho(
        codice_risultato_composto_unione
    )
    sorgente_due_risultati_locali = VETTORE_DUE_RISULTATI_LOCALI_COMPOSTI.read_text(
        encoding="utf-8"
    )
    procedure_due_risultati_locali = tale.analizza(sorgente_due_risultati_locali)
    tabella_due_risultati_locali = tale.verifica_tipi(
        procedure_due_risultati_locali
    )
    semantica_due_risultati_locali = tale0_centrale(
        procedure_due_risultati_locali
    )
    corpo_due_risultati_locali = semantica_due_risultati_locali[
        "modulo"
    ]["dichiarazioni"][2]["corpo"]
    if (
        corpo_due_risultati_locali.get("forma") != "legame"
        or corpo_due_risultati_locali.get("indice") != 0
        or corpo_due_risultati_locali.get("inizializzatore", {}).get("tipo")
        != "Risultato[Intero,Intero]"
        or corpo_due_risultati_locali.get("corpo", {}).get("forma") != "legame"
        or corpo_due_risultati_locali["corpo"].get("indice") != 1
        or corpo_due_risultati_locali["corpo"]
        .get("inizializzatore", {})
        .get("tipo")
        != "Risultato[Intero,Intero]"
        or corpo_due_risultati_locali["corpo"]
        .get("corpo", {})
        .get("ripiego", {})
        .get("forma")
        != "recupero_risultato"
    ):
        raise AssertionError("TALE-0 non conserva i due risultati locali distinti")
    ri_due_risultati_locali = abbassa_ri(procedure_due_risultati_locali)
    valida_ri(ri_due_risultati_locali)
    rig1_due_risultati_locali = codifica_ri_binaria(ri_due_risultati_locali)
    if decodifica_ri_binaria(rig1_due_risultati_locali) != ri_due_risultati_locali:
        raise AssertionError("round-trip RIG1 dei due risultati locali non canonico")
    blocchi_due_risultati_locali = ri_due_risultati_locali["procedure"][2][
        "blocchi"
    ]
    if (
        [blocco["nome"] for blocco in blocchi_due_risultati_locali]
        != [
            "ingresso", "successo_iniziale", "errore_iniziale",
            "successo_alternativo", "errore_alternativo",
        ]
        or [
            [istruzione["operazione"] for istruzione in blocco["istruzioni"]]
            for blocco in blocchi_due_risultati_locali
        ]
        != [
            ["chiama", "chiama", "salta_somma"],
            ["parametro_blocco", "restituisci"],
            ["parametro_blocco", "salta_somma"],
            ["parametro_blocco", "restituisci"],
            ["parametro_blocco", "costante", "restituisci"],
        ]
        or [
            istruzione.get("procedura")
            for istruzione in blocchi_due_risultati_locali[0]["istruzioni"][:2]
        ]
        != ["iniziale", "alternativo"]
        or blocchi_due_risultati_locali[0]["istruzioni"][2].get("valore")
        != "%0"
        or blocchi_due_risultati_locali[2]["istruzioni"][1].get("valore")
        != "%1"
        or tale.valuta(tabella_due_risultati_locali, "principale", ()) != 42
        or esegui_ri(ri_due_risultati_locali, "principale", ()) != 42
    ):
        raise AssertionError("i due risultati locali non conservano ordine e identità")
    varianti_due_risultati_locali = (
        (sorgente_due_risultati_locali.replace("errore(7)", "successo(30)"), 30),
        (sorgente_due_risultati_locali.replace("successo(42)", "errore(9)"), 24),
    )
    macho_varianti_due_risultati_locali: dict[int, bytes] = {}
    for sorgente_variante, atteso in varianti_due_risultati_locali:
        procedure_variante = tale.analizza(sorgente_variante)
        tabella_variante = tale.verifica_tipi(procedure_variante)
        ri_variante = abbassa_ri(procedure_variante)
        valida_ri(ri_variante)
        if (
            tale.valuta(tabella_variante, "principale", ()) != atteso
            or esegui_ri(ri_variante, "principale", ()) != atteso
        ):
            raise AssertionError("il recupero ordinato dei due risultati non discrimina")
        codice_variante, _ = A64DaRI(ri_variante).costruisci()
        macho_varianti_due_risultati_locali[atteso] = tale.crea_macho(
            codice_variante
        )
    ri_alias_risultati_locali = json.loads(json.dumps(ri_due_risultati_locali))
    ri_alias_risultati_locali["procedure"][2]["blocchi"][2]["istruzioni"][1][
        "valore"
    ] = "%0"
    valida_ri(ri_alias_risultati_locali)
    if esegui_ri(ri_alias_risultati_locali, "principale", ()) != 24:
        raise AssertionError("l'alias dei due risultati non discrimina il profilo")
    casi_sorgente_due_risultati_locali = (
        ("alternativo()", "iniziale()"),
        ("recupera(primo, recupera(secondo", "recupera(secondo, recupera(primo"),
        ("sia secondo: RisultatoIntero", "sia secondo: Intero"),
        ("recupera(primo, recupera(secondo, 24))", "recupera(primo, 24)"),
        (
            "restituisce recupera(primo, recupera(secondo, 24)).",
            "sia terzo: RisultatoIntero = alternativo().\n"
            "restituisce recupera(primo, recupera(secondo, 24)).",
        ),
    )
    for originale, sostituzione in casi_sorgente_due_risultati_locali:
        try:
            procedure_ostili = tale.analizza(
                sorgente_due_risultati_locali.replace(originale, sostituzione, 1)
            )
            tale.verifica_tipi(procedure_ostili)
            abbassa_ri(procedure_ostili)
        except (tale.Diagnosi, ValueError):
            pass
        else:
            raise AssertionError("sorgente con due risultati locali illecito accettato")
    casi_ri_due_risultati_locali: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri_due_risultati_locali)); copia["procedure"][2]["blocchi"][0]["istruzioni"][1]["tipo"] = "Intero"; casi_ri_due_risultati_locali.append(copia)
    copia = json.loads(json.dumps(ri_due_risultati_locali)); copia["procedure"][2]["blocchi"][0]["istruzioni"][1]["argomenti"] = ["%0"]; casi_ri_due_risultati_locali.append(copia)
    copia = json.loads(json.dumps(ri_due_risultati_locali)); copia["procedure"][2]["blocchi"][2]["istruzioni"][0]["indice"] = 1; casi_ri_due_risultati_locali.append(copia)
    copia = json.loads(json.dumps(ri_due_risultati_locali)); copia["procedure"][2]["blocchi"][2]["istruzioni"][1]["valore"] = "%3"; casi_ri_due_risultati_locali.append(copia)
    copia = json.loads(json.dumps(ri_due_risultati_locali)); copia["procedure"][2]["blocchi"][4]["istruzioni"][0]["tipo"] = "Somma[Intero,Intero]"; casi_ri_due_risultati_locali.append(copia)
    for indice, caso in enumerate(casi_ri_due_risultati_locali):
        try:
            valida_ri(caso)
        except ErroreRI:
            pass
        else:
            raise AssertionError(
                f"RI con due risultati locali illecita {indice} accettata"
            )
    codice_due_risultati_locali, simboli_due_risultati_locali = A64DaRI(
        ri_due_risultati_locali
    ).costruisci()
    talo_due_risultati_locali = tale.crea_talo(
        codice_due_risultati_locali, simboli_due_risultati_locali
    )
    macho_due_risultati_locali = tale.crea_macho(codice_due_risultati_locali)
    sorgente_inoltro_due_risultati = VETTORE_INOLTRO_DUE_RISULTATI_COMPOSTI.read_text(
        encoding="utf-8"
    )
    procedure_inoltro_due_risultati = tale.analizza(
        sorgente_inoltro_due_risultati
    )
    tabella_inoltro_due_risultati = tale.verifica_tipi(
        procedure_inoltro_due_risultati
    )
    semantica_inoltro_due_risultati = tale0_centrale(
        procedure_inoltro_due_risultati
    )
    dichiarazioni_inoltro_due_risultati = semantica_inoltro_due_risultati[
        "modulo"
    ]["dichiarazioni"]
    gestisce_inoltro_tale0 = dichiarazioni_inoltro_due_risultati[2]
    principale_inoltro_tale0 = dichiarazioni_inoltro_due_risultati[3]["corpo"]
    chiamata_inoltro_tale0 = principale_inoltro_tale0["corpo"]["corpo"]
    if (
        [parametro["tipo"] for parametro in gestisce_inoltro_tale0["parametri"]]
        != ["Risultato[Intero,Intero]", "Risultato[Intero,Intero]"]
        or gestisce_inoltro_tale0["corpo"].get("forma")
        != "recupero_risultato"
        or gestisce_inoltro_tale0["corpo"].get("ripiego", {}).get("forma")
        != "recupero_risultato"
        or principale_inoltro_tale0.get("forma") != "legame"
        or principale_inoltro_tale0.get("indice") != 0
        or principale_inoltro_tale0.get("corpo", {}).get("forma") != "legame"
        or principale_inoltro_tale0["corpo"].get("indice") != 1
        or chiamata_inoltro_tale0.get("forma") != "applicazione"
        or chiamata_inoltro_tale0.get("dichiarazione") != "gestisce"
        or [
            argomento.get("indice")
            for argomento in chiamata_inoltro_tale0.get("argomenti", [])
        ]
        != [0, 1]
    ):
        raise AssertionError("TALE-0 non conserva l'inoltro dei due risultati")
    ri_inoltro_due_risultati = abbassa_ri(procedure_inoltro_due_risultati)
    valida_ri(ri_inoltro_due_risultati)
    rig1_inoltro_due_risultati = codifica_ri_binaria(
        ri_inoltro_due_risultati
    )
    if (
        decodifica_ri_binaria(rig1_inoltro_due_risultati)
        != ri_inoltro_due_risultati
    ):
        raise AssertionError("round-trip RIG1 dell'inoltro composto non canonico")
    gestisce_inoltro_ri = ri_inoltro_due_risultati["procedure"][2]
    principale_inoltro_ri = ri_inoltro_due_risultati["procedure"][3]
    blocchi_gestisce_inoltro = gestisce_inoltro_ri["blocchi"]
    istruzioni_principale_inoltro = principale_inoltro_ri["blocchi"][0][
        "istruzioni"
    ]
    if (
        gestisce_inoltro_ri["parametri"]
        != ["Somma[Intero,Intero]", "Somma[Intero,Intero]"]
        or [blocco["nome"] for blocco in blocchi_gestisce_inoltro]
        != [
            "ingresso", "successo_iniziale", "errore_iniziale",
            "successo_alternativo", "errore_alternativo",
        ]
        or [
            [istruzione["operazione"] for istruzione in blocco["istruzioni"]]
            for blocco in blocchi_gestisce_inoltro
        ]
        != [
            ["parametro", "salta_somma"],
            ["parametro_blocco", "restituisci"],
            ["parametro_blocco", "parametro", "salta_somma"],
            ["parametro_blocco", "restituisci"],
            ["parametro_blocco", "costante", "restituisci"],
        ]
        or blocchi_gestisce_inoltro[0]["istruzioni"][0].get("indice") != 0
        or blocchi_gestisce_inoltro[2]["istruzioni"][1].get("indice") != 1
        or blocchi_gestisce_inoltro[0]["istruzioni"][1].get("valore") != "%0"
        or blocchi_gestisce_inoltro[2]["istruzioni"][2].get("valore") != "%3"
        or [
            istruzione.get("procedura")
            for istruzione in istruzioni_principale_inoltro[:3]
        ]
        != ["iniziale", "alternativo", "gestisce"]
        or istruzioni_principale_inoltro[2].get("argomenti") != ["%0", "%1"]
        or tale.valuta(tabella_inoltro_due_risultati, "principale", ()) != 42
        or esegui_ri(ri_inoltro_due_risultati, "principale", ()) != 42
    ):
        raise AssertionError("l'inoltro dei due risultati perde firma, ordine o identità")
    varianti_inoltro_due_risultati = (
        (sorgente_inoltro_due_risultati.replace("errore(7)", "successo(30)"), 30),
        (sorgente_inoltro_due_risultati.replace("successo(42)", "errore(9)"), 24),
    )
    macho_varianti_inoltro_due_risultati: dict[int, bytes] = {}
    for sorgente_variante, atteso in varianti_inoltro_due_risultati:
        procedure_variante = tale.analizza(sorgente_variante)
        tabella_variante = tale.verifica_tipi(procedure_variante)
        ri_variante = abbassa_ri(procedure_variante)
        valida_ri(ri_variante)
        if (
            tale.valuta(tabella_variante, "principale", ()) != atteso
            or esegui_ri(ri_variante, "principale", ()) != atteso
        ):
            raise AssertionError("l'inoltro composto non discrimina le varianti")
        codice_variante, _ = A64DaRI(ri_variante).costruisci()
        macho_varianti_inoltro_due_risultati[atteso] = tale.crea_macho(
            codice_variante
        )
    casi_sorgente_inoltro_due_risultati = (
        ("gestisce(primo, secondo)", "gestisce(secondo, primo)"),
        ("gestisce(primo, secondo)", "gestisce(primo, primo)"),
        ("secondo: RisultatoIntero) restituisce", "secondo: Intero) restituisce"),
        ("recupera(primo, recupera(secondo, 24))", "recupera(primo, recupera(primo, 24))"),
        ("recupera(primo, recupera(secondo, 24))", "recupera(primo, 24)"),
        ("gestisce(primo, secondo)", "gestisce(primo)"),
    )
    for originale, sostituzione in casi_sorgente_inoltro_due_risultati:
        try:
            procedure_ostili = tale.analizza(
                sorgente_inoltro_due_risultati.replace(
                    originale, sostituzione, 1
                )
            )
            tale.verifica_tipi(procedure_ostili)
            abbassa_ri(procedure_ostili)
        except (tale.Diagnosi, ValueError):
            pass
        else:
            raise AssertionError("sorgente con inoltro composto illecito accettato")
    casi_ri_inoltro_due_risultati: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri_inoltro_due_risultati)); copia["procedure"][2]["parametri"][1] = "Intero"; casi_ri_inoltro_due_risultati.append(copia)
    copia = json.loads(json.dumps(ri_inoltro_due_risultati)); copia["procedure"][2]["blocchi"][2]["istruzioni"][1]["indice"] = 2; casi_ri_inoltro_due_risultati.append(copia)
    copia = json.loads(json.dumps(ri_inoltro_due_risultati)); copia["procedure"][2]["blocchi"][2]["istruzioni"][1]["tipo"] = "Intero"; casi_ri_inoltro_due_risultati.append(copia)
    copia = json.loads(json.dumps(ri_inoltro_due_risultati)); copia["procedure"][2]["blocchi"][2]["istruzioni"][2]["valore"] = "%2"; casi_ri_inoltro_due_risultati.append(copia)
    copia = json.loads(json.dumps(ri_inoltro_due_risultati)); copia["procedure"][3]["blocchi"][0]["istruzioni"][2]["argomenti"] = ["%0", "%2"]; casi_ri_inoltro_due_risultati.append(copia)
    copia = json.loads(json.dumps(ri_inoltro_due_risultati)); copia["procedure"][3]["blocchi"][0]["istruzioni"][2]["argomenti"] = ["%0"]; casi_ri_inoltro_due_risultati.append(copia)
    for indice, caso in enumerate(casi_ri_inoltro_due_risultati):
        try:
            valida_ri(caso)
        except ErroreRI:
            pass
        else:
            raise AssertionError(
                f"RI con inoltro composto illecito {indice} accettata"
            )
    codice_inoltro_due_risultati, simboli_inoltro_due_risultati = A64DaRI(
        ri_inoltro_due_risultati
    ).costruisci()
    talo_inoltro_due_risultati = tale.crea_talo(
        codice_inoltro_due_risultati, simboli_inoltro_due_risultati
    )
    macho_inoltro_due_risultati = tale.crea_macho(
        codice_inoltro_due_risultati
    )
    sorgente_ripiego_inoltro = (
        VETTORE_RIPIEGO_SCALARE_INOLTRO_DUE_RISULTATI_COMPOSTI.read_text(
            encoding="utf-8"
        )
    )
    procedure_ripiego_inoltro = tale.analizza(sorgente_ripiego_inoltro)
    tabella_ripiego_inoltro = tale.verifica_tipi(procedure_ripiego_inoltro)
    semantica_ripiego_inoltro = tale0_centrale(procedure_ripiego_inoltro)
    dichiarazioni_ripiego_inoltro = semantica_ripiego_inoltro["modulo"][
        "dichiarazioni"
    ]
    chiamata_ripiego_tale0 = dichiarazioni_ripiego_inoltro[3]["corpo"][
        "corpo"
    ]["corpo"]
    if (
        [p["tipo"] for p in dichiarazioni_ripiego_inoltro[2]["parametri"]]
        != [
            "Risultato[Intero,Intero]", "Risultato[Intero,Intero]", "Intero",
        ]
        or chiamata_ripiego_tale0.get("firma", {}).get("parametri")
        != [
            "Risultato[Intero,Intero]", "Risultato[Intero,Intero]", "Intero",
        ]
        or [a.get("indice") for a in chiamata_ripiego_tale0["argomenti"][:2]]
        != [0, 1]
        or chiamata_ripiego_tale0["argomenti"][2].get("valore") != 24
    ):
        raise AssertionError("TALE-0 perde il ripiego scalare della chiamata")
    ri_ripiego_inoltro = abbassa_ri(procedure_ripiego_inoltro)
    valida_ri(ri_ripiego_inoltro)
    rig1_ripiego_inoltro = codifica_ri_binaria(ri_ripiego_inoltro)
    if decodifica_ri_binaria(rig1_ripiego_inoltro) != ri_ripiego_inoltro:
        raise AssertionError("round-trip RIG1 del quinto argomento non canonico")
    gestisce_ripiego_ri = ri_ripiego_inoltro["procedure"][2]
    istruzioni_ripiego_principale = ri_ripiego_inoltro["procedure"][3][
        "blocchi"
    ][0]["istruzioni"]
    if (
        gestisce_ripiego_ri["parametri"]
        != ["Somma[Intero,Intero]", "Somma[Intero,Intero]", "Intero"]
        or [i["operazione"] for i in gestisce_ripiego_ri["blocchi"][4]["istruzioni"]]
        != ["parametro_blocco", "parametro", "restituisci"]
        or gestisce_ripiego_ri["blocchi"][4]["istruzioni"][1].get("indice") != 2
        or [i["operazione"] for i in istruzioni_ripiego_principale]
        != ["chiama", "chiama", "costante", "chiama", "restituisci"]
        or istruzioni_ripiego_principale[3].get("argomenti")
        != ["%0", "%1", "%2"]
        or tale.valuta(tabella_ripiego_inoltro, "principale", ()) != 42
        or esegui_ri(ri_ripiego_inoltro, "principale", ()) != 42
    ):
        raise AssertionError("il ripiego scalare non attraversa il quinto slot ABI")
    varianti_ripiego_inoltro = (
        (sorgente_ripiego_inoltro.replace("errore(7)", "successo(30)"), 30),
        (sorgente_ripiego_inoltro.replace("successo(42)", "errore(9)"), 24),
        (
            sorgente_ripiego_inoltro.replace("successo(42)", "errore(9)")
            .replace("gestisce(primo, secondo, 24)", "gestisce(primo, secondo, 37)"),
            37,
        ),
    )
    macho_varianti_ripiego_inoltro: dict[int, bytes] = {}
    for sorgente_variante, atteso in varianti_ripiego_inoltro:
        procedure_variante = tale.analizza(sorgente_variante)
        tabella_variante = tale.verifica_tipi(procedure_variante)
        ri_variante = abbassa_ri(procedure_variante)
        valida_ri(ri_variante)
        if (
            tale.valuta(tabella_variante, "principale", ()) != atteso
            or esegui_ri(ri_variante, "principale", ()) != atteso
        ):
            raise AssertionError("il quinto argomento non discrimina il ripiego")
        codice_variante, _ = A64DaRI(ri_variante).costruisci()
        macho_varianti_ripiego_inoltro[atteso] = tale.crea_macho(codice_variante)
    casi_sorgente_ripiego_inoltro = (
        ("ripiego: Intero", "ripiego: RisultatoIntero"),
        ("recupera(secondo, ripiego)", "recupera(secondo, 24)"),
        ("gestisce(primo, secondo, 24)", "gestisce(primo, secondo)"),
        ("gestisce(primo, secondo, 24)", "gestisce(secondo, primo, 24)"),
        ("gestisce(primo, secondo, 24)", "gestisce(primo, secondo, errore(9))"),
    )
    for originale, sostituzione in casi_sorgente_ripiego_inoltro:
        try:
            procedure_ostili = tale.analizza(
                sorgente_ripiego_inoltro.replace(originale, sostituzione, 1)
            )
            tale.verifica_tipi(procedure_ostili)
            abbassa_ri(procedure_ostili)
        except (tale.Diagnosi, ValueError):
            pass
        else:
            raise AssertionError("sorgente con quinto argomento illecito accettato")
    casi_ri_ripiego_inoltro: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri_ripiego_inoltro)); copia["procedure"][2]["parametri"][2] = "Somma[Intero,Intero]"; casi_ri_ripiego_inoltro.append(copia)
    copia = json.loads(json.dumps(ri_ripiego_inoltro)); copia["procedure"][2]["blocchi"][4]["istruzioni"][1]["indice"] = 1; casi_ri_ripiego_inoltro.append(copia)
    copia = json.loads(json.dumps(ri_ripiego_inoltro)); copia["procedure"][3]["blocchi"][0]["istruzioni"][3]["argomenti"] = ["%0", "%1"]; casi_ri_ripiego_inoltro.append(copia)
    copia = json.loads(json.dumps(ri_ripiego_inoltro)); copia["procedure"][3]["blocchi"][0]["istruzioni"][3]["argomenti"] = ["%0", "%1", "%0"]; casi_ri_ripiego_inoltro.append(copia)
    for indice, caso in enumerate(casi_ri_ripiego_inoltro):
        try:
            valida_ri(caso)
        except ErroreRI:
            pass
        else:
            raise AssertionError(f"RI con quinto argomento illecito {indice} accettata")
    codice_ripiego_inoltro, simboli_ripiego_inoltro = A64DaRI(
        ri_ripiego_inoltro
    ).costruisci()
    talo_ripiego_inoltro = tale.crea_talo(
        codice_ripiego_inoltro, simboli_ripiego_inoltro
    )
    macho_ripiego_inoltro = tale.crea_macho(codice_ripiego_inoltro)
    sorgente_verifiche_parametriche = (
        VETTORE_VERIFICHE_PARAMETRICHE_RISULTATI_INOLTRATI.read_text(
            encoding="utf-8"
        )
    )
    procedure_verifiche_parametriche = tale.analizza(
        sorgente_verifiche_parametriche
    )
    tabella_verifiche_parametriche = tale.verifica_tipi(
        procedure_verifiche_parametriche
    )
    semantica_verifiche_parametriche = tale0_centrale(
        procedure_verifiche_parametriche
    )
    dichiarazioni_verifiche = semantica_verifiche_parametriche["modulo"][
        "dichiarazioni"
    ]
    if not all(
        dichiarazione.get("parametri") == [
            {"nome": "codice", "tipo": "Intero"}
        ]
        and dichiarazione.get("risultato")
        == "Risultato[Intero,Intero]"
        and dichiarazione.get("corpo", {}).get("forma") == "alternativa"
        and dichiarazione.get("corpo", {}).get("quando_vero", {}).get(
            "variante"
        ) == "successo"
        and dichiarazione.get("corpo", {}).get("quando_falso", {}).get(
            "variante"
        ) == "errore"
        for dichiarazione in dichiarazioni_verifiche[:2]
    ):
        raise AssertionError("TALE-0 perde le verifiche parametriche")
    ri_verifiche_parametriche = abbassa_ri(procedure_verifiche_parametriche)
    valida_ri(ri_verifiche_parametriche)
    rig1_verifiche_parametriche = codifica_ri_binaria(
        ri_verifiche_parametriche
    )
    if (
        decodifica_ri_binaria(rig1_verifiche_parametriche)
        != ri_verifiche_parametriche
    ):
        raise AssertionError("round-trip RIG1 delle verifiche non canonico")
    produttori_verifiche_ri = ri_verifiche_parametriche["procedure"][:2]
    principale_verifiche_ri = ri_verifiche_parametriche["procedure"][3]
    istruzioni_principale_verifiche = principale_verifiche_ri["blocchi"][0][
        "istruzioni"
    ]
    if (
        any(
            produttore.get("parametri") != ["Intero"]
            or produttore.get("risultato") != "Somma[Intero,Intero]"
            or [blocco["nome"] for blocco in produttore["blocchi"]]
            != ["ingresso", "caso_successo", "caso_errore", "unione"]
            or [
                [istruzione["operazione"] for istruzione in blocco["istruzioni"]]
                for blocco in produttore["blocchi"]
            ]
            != [
                ["parametro", "costante", "confronta_uguale", "salta_se"],
                ["costante", "inietta_somma", "salta_con"],
                ["inietta_somma", "salta_con"],
                ["parametro_blocco", "restituisci"],
            ]
            or produttore["blocchi"][2]["istruzioni"][0].get("operando")
            != "%0"
            or produttore["blocchi"][3]["istruzioni"][0].get("tipo")
            != "Somma[Intero,Intero]"
            for produttore in produttori_verifiche_ri
        )
        or [istruzione["operazione"] for istruzione in istruzioni_principale_verifiche]
        != [
            "costante", "chiama", "costante", "chiama", "costante",
            "chiama", "restituisci",
        ]
        or [
            istruzioni_principale_verifiche[indice].get("procedura")
            for indice in (1, 3, 5)
        ]
        != ["verificaSintassi", "verificaTipi", "gestisce"]
        or istruzioni_principale_verifiche[5].get("argomenti")
        != ["%1", "%3", "%4"]
        or tale.valuta(tabella_verifiche_parametriche, "principale", ()) != 42
        or esegui_ri(ri_verifiche_parametriche, "principale", ()) != 42
    ):
        raise AssertionError(
            "le verifiche parametriche perdono unione, chiamata o inoltro"
        )
    varianti_verifiche_parametriche = (
        (
            sorgente_verifiche_parametriche.replace(
                "verificaSintassi(7)", "verificaSintassi(0)", 1
            ),
            30,
        ),
        (
            sorgente_verifiche_parametriche.replace(
                "verificaTipi(0)", "verificaTipi(9)", 1
            ),
            24,
        ),
        (
            sorgente_verifiche_parametriche.replace(
                "verificaTipi(0)", "verificaTipi(9)", 1
            ).replace(
                "gestisce(primo, secondo, 24)",
                "gestisce(primo, secondo, 37)", 1,
            ),
            37,
        ),
    )
    macho_varianti_verifiche_parametriche: dict[int, bytes] = {}
    for sorgente_variante, atteso in varianti_verifiche_parametriche:
        procedure_variante = tale.analizza(sorgente_variante)
        tabella_variante = tale.verifica_tipi(procedure_variante)
        ri_variante = abbassa_ri(procedure_variante)
        valida_ri(ri_variante)
        if (
            tale.valuta(tabella_variante, "principale", ()) != atteso
            or esegui_ri(ri_variante, "principale", ()) != atteso
        ):
            raise AssertionError("le verifiche parametriche non discriminano")
        codice_variante, _ = A64DaRI(ri_variante).costruisci()
        macho_varianti_verifiche_parametriche[atteso] = tale.crea_macho(
            codice_variante
        )
    casi_sorgente_verifiche = (
        ("codice uguale 0", "codice uguale 1"),
        ("errore(codice)", "errore(9)"),
        ("successo(30)", "30"),
        ("verificaSintassi(7)", "verificaSintassi()"),
        ("verificaTipi(0)", "verificaTipi(0, 1)"),
        (
            "gestisce(primo, secondo, 24)",
            "gestisce(secondo, primo, 24)",
        ),
    )
    for originale, sostituzione in casi_sorgente_verifiche:
        try:
            procedure_ostili = tale.analizza(
                sorgente_verifiche_parametriche.replace(
                    originale, sostituzione, 1
                )
            )
            tale.verifica_tipi(procedure_ostili)
            abbassa_ri(procedure_ostili)
        except (tale.Diagnosi, ValueError):
            pass
        else:
            raise AssertionError("sorgente con verifiche parametriche illecito")
    casi_ri_verifiche: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri_verifiche_parametriche)); copia["procedure"][0]["parametri"] = []; casi_ri_verifiche.append(copia)
    copia = json.loads(json.dumps(ri_verifiche_parametriche)); copia["procedure"][0]["blocchi"][3]["istruzioni"][0]["tipo"] = "Intero"; casi_ri_verifiche.append(copia)
    copia = json.loads(json.dumps(ri_verifiche_parametriche)); copia["procedure"][0]["blocchi"][2]["istruzioni"][0]["operando"] = "%9"; casi_ri_verifiche.append(copia)
    copia = json.loads(json.dumps(ri_verifiche_parametriche)); copia["procedure"][3]["blocchi"][0]["istruzioni"][1]["argomenti"] = []; casi_ri_verifiche.append(copia)
    copia = json.loads(json.dumps(ri_verifiche_parametriche)); copia["procedure"][0]["blocchi"][0]["istruzioni"][0]["indice"] = 1; casi_ri_verifiche.append(copia)
    for indice, caso in enumerate(casi_ri_verifiche):
        try:
            valida_ri(caso)
        except ErroreRI:
            pass
        else:
            raise AssertionError(
                f"RI con verifiche parametriche illecita {indice} accettata"
            )
    codice_verifiche_parametriche, simboli_verifiche_parametriche = A64DaRI(
        ri_verifiche_parametriche
    ).costruisci()
    talo_verifiche_parametriche = tale.crea_talo(
        codice_verifiche_parametriche, simboli_verifiche_parametriche
    )
    macho_verifiche_parametriche = tale.crea_macho(
        codice_verifiche_parametriche
    )
    sorgente_verifiche_fase = (
        VETTORE_VERIFICHE_FASE_ATTESO_OSSERVATO_RISULTATI_INOLTRATI.read_text(
            encoding="utf-8"
        )
    )
    procedure_verifiche_fase = tale.analizza(sorgente_verifiche_fase)
    tabella_verifiche_fase = tale.verifica_tipi(procedure_verifiche_fase)
    semantica_verifiche_fase = tale0_centrale(procedure_verifiche_fase)
    dichiarazioni_verifiche_fase = semantica_verifiche_fase["modulo"][
        "dichiarazioni"
    ]
    if not all(
        dichiarazione.get("parametri") == [
            {"nome": "atteso", "tipo": "Intero"},
            {"nome": "osservato", "tipo": "Intero"},
        ]
        and dichiarazione.get("risultato") == "Risultato[Intero,Intero]"
        and dichiarazione.get("corpo", {}).get("condizione", {}).get(
            "operandi"
        ) == [
            {
                "forma": "riferimento", "tipo": "Intero",
                "categoria": "parametro", "indice": 1,
            },
            {
                "forma": "riferimento", "tipo": "Intero",
                "categoria": "parametro", "indice": 0,
            },
        ]
        and dichiarazione.get("corpo", {}).get("quando_falso", {}).get(
            "contenuto", {}
        ).get("indice") == 1
        for dichiarazione in dichiarazioni_verifiche_fase[:2]
    ):
        raise AssertionError("TALE-0 perde atteso, osservato o risultato di fase")
    ri_verifiche_fase = abbassa_ri(procedure_verifiche_fase)
    valida_ri(ri_verifiche_fase)
    rig1_verifiche_fase = codifica_ri_binaria(ri_verifiche_fase)
    if decodifica_ri_binaria(rig1_verifiche_fase) != ri_verifiche_fase:
        raise AssertionError("round-trip RIG1 delle verifiche di fase non canonico")
    produttori_verifiche_fase = ri_verifiche_fase["procedure"][:2]
    istruzioni_principale_verifiche_fase = ri_verifiche_fase["procedure"][3][
        "blocchi"
    ][0]["istruzioni"]
    if (
        any(
            produttore.get("parametri") != ["Intero", "Intero"]
            or [
                [istruzione["operazione"] for istruzione in blocco["istruzioni"]]
                for blocco in produttore["blocchi"]
            ]
            != [
                ["parametro", "parametro", "confronta_uguale", "salta_se"],
                ["costante", "inietta_somma", "salta_con"],
                ["inietta_somma", "salta_con"],
                ["parametro_blocco", "restituisci"],
            ]
            or produttore["blocchi"][0]["istruzioni"][1].get("indice") != 1
            or produttore["blocchi"][0]["istruzioni"][2].get("operandi")
            != ["%1", "%0"]
            or produttore["blocchi"][2]["istruzioni"][0].get("operando")
            != "%1"
            for produttore in produttori_verifiche_fase
        )
        or [
            istruzione["operazione"]
            for istruzione in istruzioni_principale_verifiche_fase
        ]
        != [
            "costante", "costante", "chiama", "costante", "costante",
            "chiama", "costante", "chiama", "restituisci",
        ]
        or [
            istruzioni_principale_verifiche_fase[indice].get("procedura")
            for indice in (2, 5, 7)
        ]
        != ["verificaSintassi", "verificaTipi", "gestisce"]
        or istruzioni_principale_verifiche_fase[2].get("argomenti")
        != ["%0", "%1"]
        or istruzioni_principale_verifiche_fase[5].get("argomenti")
        != ["%3", "%4"]
        or istruzioni_principale_verifiche_fase[7].get("argomenti")
        != ["%2", "%5", "%6"]
        or tale.valuta(tabella_verifiche_fase, "principale", ()) != 42
        or esegui_ri(ri_verifiche_fase, "principale", ()) != 42
    ):
        raise AssertionError(
            "le verifiche di fase perdono confronto, contenuto o inoltro"
        )
    varianti_verifiche_fase = (
        (
            sorgente_verifiche_fase.replace(
                "verificaSintassi(4, 7)", "verificaSintassi(4, 4)", 1
            ),
            30,
        ),
        (
            sorgente_verifiche_fase.replace(
                "verificaTipi(2, 2)", "verificaTipi(2, 9)", 1
            ),
            24,
        ),
        (
            sorgente_verifiche_fase.replace(
                "verificaTipi(2, 2)", "verificaTipi(2, 9)", 1
            ).replace(
                "gestisce(primo, secondo, 24)",
                "gestisce(primo, secondo, 37)", 1,
            ),
            37,
        ),
    )
    macho_varianti_verifiche_fase: dict[int, bytes] = {}
    for sorgente_variante, atteso in varianti_verifiche_fase:
        procedure_variante = tale.analizza(sorgente_variante)
        tabella_variante = tale.verifica_tipi(procedure_variante)
        ri_variante = abbassa_ri(procedure_variante)
        valida_ri(ri_variante)
        if (
            tale.valuta(tabella_variante, "principale", ()) != atteso
            or esegui_ri(ri_variante, "principale", ()) != atteso
        ):
            raise AssertionError("le verifiche di fase non discriminano")
        codice_variante, _ = A64DaRI(ri_variante).costruisci()
        macho_varianti_verifiche_fase[atteso] = tale.crea_macho(codice_variante)
    casi_sorgente_verifiche_fase = (
        ("osservato uguale atteso", "atteso uguale osservato"),
        ("errore(osservato)", "errore(atteso)"),
        ("atteso: Intero", "previsto: Intero"),
        ("verificaSintassi(4, 7)", "verificaSintassi(4)"),
        ("verificaTipi(2, 2)", "verificaTipi(2, 2, 2)"),
        ("osservato: Intero", "osservato: Logico"),
        (
            "gestisce(primo, secondo, 24)",
            "gestisce(secondo, primo, 24)",
        ),
    )
    for originale, sostituzione in casi_sorgente_verifiche_fase:
        try:
            procedure_ostili = tale.analizza(
                sorgente_verifiche_fase.replace(originale, sostituzione, 1)
            )
            tale.verifica_tipi(procedure_ostili)
            abbassa_ri(procedure_ostili)
        except (tale.Diagnosi, ValueError):
            pass
        else:
            raise AssertionError("sorgente con verifica di fase illecita accettato")
    casi_ri_verifiche_fase: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri_verifiche_fase)); copia["procedure"][0]["parametri"] = ["Intero"]; casi_ri_verifiche_fase.append(copia)
    copia = json.loads(json.dumps(ri_verifiche_fase)); copia["procedure"][0]["blocchi"][0]["istruzioni"][1]["indice"] = 2; casi_ri_verifiche_fase.append(copia)
    copia = json.loads(json.dumps(ri_verifiche_fase)); copia["procedure"][0]["blocchi"][0]["istruzioni"][2]["operandi"][0] = "%9"; casi_ri_verifiche_fase.append(copia)
    copia = json.loads(json.dumps(ri_verifiche_fase)); copia["procedure"][0]["blocchi"][2]["istruzioni"][0]["operando"] = "%9"; casi_ri_verifiche_fase.append(copia)
    copia = json.loads(json.dumps(ri_verifiche_fase)); copia["procedure"][3]["blocchi"][0]["istruzioni"][2]["argomenti"] = ["%0"]; casi_ri_verifiche_fase.append(copia)
    copia = json.loads(json.dumps(ri_verifiche_fase)); copia["procedure"][3]["blocchi"][0]["istruzioni"][7]["argomenti"] = ["%6", "%5", "%2"]; casi_ri_verifiche_fase.append(copia)
    for indice, caso in enumerate(casi_ri_verifiche_fase):
        try:
            valida_ri(caso)
        except ErroreRI:
            pass
        else:
            raise AssertionError(
                f"RI con verifica di fase illecita {indice} accettata"
            )
    codice_verifiche_fase, simboli_verifiche_fase = A64DaRI(
        ri_verifiche_fase
    ).costruisci()
    talo_verifiche_fase = tale.crea_talo(
        codice_verifiche_fase, simboli_verifiche_fase
    )
    macho_verifiche_fase = tale.crea_macho(codice_verifiche_fase)
    sorgente_osservazioni_fase = (
        VETTORE_OSSERVAZIONI_FASE_CALCOLATE_RISULTATI_INOLTRATI.read_text(
            encoding="utf-8"
        )
    )
    procedure_osservazioni_fase = tale.analizza(sorgente_osservazioni_fase)
    tabella_osservazioni_fase = tale.verifica_tipi(procedure_osservazioni_fase)
    semantica_osservazioni_fase = tale0_centrale(procedure_osservazioni_fase)
    dichiarazioni_osservazioni_fase = semantica_osservazioni_fase["modulo"][
        "dichiarazioni"
    ]
    corpo_principale_osservazioni = dichiarazioni_osservazioni_fase[-1]["corpo"]
    inizializzatori_osservazioni = (
        corpo_principale_osservazioni["inizializzatore"],
        corpo_principale_osservazioni["corpo"]["inizializzatore"],
    )
    if (
        [dichiarazione["nome"] for dichiarazione in dichiarazioni_osservazioni_fase]
        != [
            "osservaSintassi", "osservaTipi", "verificaSintassi",
            "verificaTipi", "gestisce", "principale",
        ]
        or [
            inizializzatore["argomenti"][1].get("dichiarazione")
            for inizializzatore in inizializzatori_osservazioni
        ]
        != ["osservaSintassi", "osservaTipi"]
        or any(
            inizializzatore["argomenti"][1].get("firma")
            != {"parametri": [], "risultato": "Intero"}
            or inizializzatore["argomenti"][1].get("argomenti") != []
            for inizializzatore in inizializzatori_osservazioni
        )
    ):
        raise AssertionError("TALE-0 perde le osservazioni di fase calcolate")
    ri_osservazioni_fase = abbassa_ri(procedure_osservazioni_fase)
    valida_ri(ri_osservazioni_fase)
    rig1_osservazioni_fase = codifica_ri_binaria(ri_osservazioni_fase)
    if decodifica_ri_binaria(rig1_osservazioni_fase) != ri_osservazioni_fase:
        raise AssertionError("round-trip RIG1 delle osservazioni di fase non canonico")
    istruzioni_principale_osservazioni = ri_osservazioni_fase["procedure"][5][
        "blocchi"
    ][0]["istruzioni"]
    if (
        [
            istruzione["operazione"]
            for istruzione in istruzioni_principale_osservazioni
        ]
        != [
            "costante", "chiama", "chiama", "costante", "chiama",
            "chiama", "costante", "chiama", "restituisci",
        ]
        or [
            istruzioni_principale_osservazioni[indice].get("procedura")
            for indice in (1, 2, 4, 5, 7)
        ]
        != [
            "osservaSintassi", "verificaSintassi", "osservaTipi",
            "verificaTipi", "gestisce",
        ]
        or istruzioni_principale_osservazioni[1].get("argomenti") != []
        or istruzioni_principale_osservazioni[2].get("argomenti")
        != ["%0", "%1"]
        or istruzioni_principale_osservazioni[4].get("argomenti") != []
        or istruzioni_principale_osservazioni[5].get("argomenti")
        != ["%3", "%4"]
        or istruzioni_principale_osservazioni[7].get("argomenti")
        != ["%2", "%5", "%6"]
        or tale.valuta(tabella_osservazioni_fase, "principale", ()) != 42
        or esegui_ri(ri_osservazioni_fase, "principale", ()) != 42
    ):
        raise AssertionError("le osservazioni di fase perdono ordine o inoltro")
    varianti_osservazioni_fase = (
        (
            sorgente_osservazioni_fase.replace(
                "restituisce 3 più 4.", "restituisce 2 più 2.", 1
            ),
            30,
        ),
        (
            sorgente_osservazioni_fase.replace(
                "restituisce 1 più 1.", "restituisce 2 più 2.", 1
            ),
            24,
        ),
        (
            sorgente_osservazioni_fase.replace(
                "restituisce 1 più 1.", "restituisce 2 più 2.", 1
            ).replace(
                "gestisce(primo, secondo, 24)",
                "gestisce(primo, secondo, 37)", 1,
            ),
            37,
        ),
    )
    macho_varianti_osservazioni_fase: dict[int, bytes] = {}
    for sorgente_variante, atteso in varianti_osservazioni_fase:
        procedure_variante = tale.analizza(sorgente_variante)
        tabella_variante = tale.verifica_tipi(procedure_variante)
        ri_variante = abbassa_ri(procedure_variante)
        valida_ri(ri_variante)
        if (
            tale.valuta(tabella_variante, "principale", ()) != atteso
            or esegui_ri(ri_variante, "principale", ()) != atteso
        ):
            raise AssertionError("le osservazioni calcolate non discriminano")
        codice_variante, _ = A64DaRI(ri_variante).costruisci()
        macho_varianti_osservazioni_fase[atteso] = tale.crea_macho(
            codice_variante
        )
    casi_sorgente_osservazioni_fase = (
        ("osservaSintassi()", "osservaTipi()"),
        ("osservaTipi()", "osservaSintassi()"),
        ("osservaSintassi()", "osservaSintassi(1)"),
        ("restituisce 3 più 4.", "restituisce osservaTipi()."),
        ("restituisce 1 più 1.", "restituisce 1 meno 2."),
        ("verificaSintassi(4, osservaSintassi())", "verificaSintassi(osservaSintassi(), 4)"),
        ("gestisce(primo, secondo, 24)", "gestisce(secondo, primo, 24)"),
    )
    for originale, sostituzione in casi_sorgente_osservazioni_fase:
        try:
            procedure_ostili = tale.analizza(
                sorgente_osservazioni_fase.replace(originale, sostituzione, 1)
            )
            tale.verifica_tipi(procedure_ostili)
            abbassa_ri(procedure_ostili)
        except (tale.Diagnosi, ValueError):
            pass
        else:
            raise AssertionError("osservazione di fase illecita accettata")
    casi_ri_osservazioni_fase: list[dict[str, Any]] = []
    copia = json.loads(json.dumps(ri_osservazioni_fase)); copia["procedure"][0]["parametri"] = ["Intero"]; casi_ri_osservazioni_fase.append(copia)
    copia = json.loads(json.dumps(ri_osservazioni_fase)); copia["procedure"][0]["blocchi"][0]["istruzioni"][2]["operandi"] = ["%0", "%9"]; casi_ri_osservazioni_fase.append(copia)
    copia = json.loads(json.dumps(ri_osservazioni_fase)); copia["procedure"][5]["blocchi"][0]["istruzioni"][1]["procedura"] = "verificaSintassi"; casi_ri_osservazioni_fase.append(copia)
    copia = json.loads(json.dumps(ri_osservazioni_fase)); copia["procedure"][5]["blocchi"][0]["istruzioni"][1]["argomenti"] = ["%0"]; casi_ri_osservazioni_fase.append(copia)
    copia = json.loads(json.dumps(ri_osservazioni_fase)); copia["procedure"][5]["blocchi"][0]["istruzioni"][2]["argomenti"] = ["%1"]; casi_ri_osservazioni_fase.append(copia)
    copia = json.loads(json.dumps(ri_osservazioni_fase)); copia["procedure"][5]["blocchi"][0]["istruzioni"][4]["procedura"] = "verificaTipi"; casi_ri_osservazioni_fase.append(copia)
    copia = json.loads(json.dumps(ri_osservazioni_fase)); copia["procedure"][5]["blocchi"][0]["istruzioni"][7]["argomenti"] = ["%2", "%5"]; casi_ri_osservazioni_fase.append(copia)
    for indice, caso in enumerate(casi_ri_osservazioni_fase):
        try:
            valida_ri(caso)
        except ErroreRI:
            pass
        else:
            raise AssertionError(
                f"RI con osservazione calcolata illecita {indice} accettata"
            )
    codice_osservazioni_fase, simboli_osservazioni_fase = A64DaRI(
        ri_osservazioni_fase
    ).costruisci()
    talo_osservazioni_fase = tale.crea_talo(
        codice_osservazioni_fase, simboli_osservazioni_fase
    )
    macho_osservazioni_fase = tale.crea_macho(codice_osservazioni_fase)
    ri_coppia = json.loads(VETTORE_COPPIA_RI.read_text(encoding="utf-8"))
    valida_ri(ri_coppia)
    prova_negativi_prodotto(ri_coppia)
    rig1_coppia = codifica_ri_binaria(ri_coppia)
    if decodifica_ri_binaria(rig1_coppia) != ri_coppia:
        raise AssertionError("round-trip RIG1 del prodotto binario non canonico")
    if esegui_ri(ri_coppia, "principale", ()) != 42:
        raise AssertionError("la RI con prodotto binario non calcola 42")
    codice_coppia, simboli_coppia = A64DaRI(ri_coppia).costruisci()
    talo_coppia = tale.crea_talo(codice_coppia, simboli_coppia)
    macho_coppia = tale.crea_macho(codice_coppia)
    ri_somma = json.loads(VETTORE_SOMMA_RI.read_text(encoding="utf-8"))
    valida_ri(ri_somma)
    prova_negativi_somma(ri_somma)
    rig1_somma = codifica_ri_binaria(ri_somma)
    if decodifica_ri_binaria(rig1_somma) != ri_somma:
        raise AssertionError("round-trip RIG1 della somma binaria non canonico")
    if esegui_ri(ri_somma, "principale", ()) != 42:
        raise AssertionError("la RI con somma binaria non calcola 42")
    codice_somma, simboli_somma = A64DaRI(ri_somma).costruisci()
    talo_somma = tale.crea_talo(codice_somma, simboli_somma)
    macho_somma = tale.crea_macho(codice_somma)
    if (
        serializza(semantica) != serializza(tale0_centrale(procedure))
        or serializza(ri) != serializza(abbassa_ri(procedure))
        or serializza(semantica_prodotto_sorgente) != serializza(tale0_centrale(procedure_prodotto_sorgente))
        or serializza(ri_prodotto_sorgente) != serializza(abbassa_ri(procedure_prodotto_sorgente))
        or serializza(semantica_prodotto_nominato) != serializza(tale0_centrale(procedure_prodotto_nominato))
        or serializza(ri_prodotto_nominato) != serializza(abbassa_ri(procedure_prodotto_nominato))
        or serializza(semantica_prodotto_riusato) != serializza(tale0_centrale(procedure_prodotto_riusato))
        or serializza(ri_prodotto_riusato) != serializza(abbassa_ri(procedure_prodotto_riusato))
        or serializza(semantica_prodotto_calcolato) != serializza(tale0_centrale(procedure_prodotto_calcolato))
        or serializza(ri_prodotto_calcolato) != serializza(abbassa_ri(procedure_prodotto_calcolato))
        or serializza(semantica_prodotto_con_legame) != serializza(tale0_centrale(procedure_prodotto_con_legame))
        or serializza(ri_prodotto_con_legame) != serializza(abbassa_ri(procedure_prodotto_con_legame))
        or serializza(semantica_prodotto_con_due_legami) != serializza(tale0_centrale(procedure_prodotto_con_due_legami))
        or serializza(ri_prodotto_con_due_legami) != serializza(abbassa_ri(procedure_prodotto_con_due_legami))
        or serializza(semantica_prodotto_con_parametro) != serializza(tale0_centrale(procedure_prodotto_con_parametro))
        or serializza(ri_prodotto_con_parametro) != serializza(abbassa_ri(procedure_prodotto_con_parametro))
        or serializza(semantica_prodotto_con_due_parametri) != serializza(tale0_centrale(procedure_prodotto_con_due_parametri))
        or serializza(ri_prodotto_con_due_parametri) != serializza(abbassa_ri(procedure_prodotto_con_due_parametri))
        or serializza(semantica_due_risultati_calcolati) != serializza(tale0_centrale(procedure_due_risultati_calcolati))
        or serializza(ri_due_risultati_calcolati) != serializza(abbassa_ri(procedure_due_risultati_calcolati))
        or serializza(semantica_due_risultati_calcolati_nominati) != serializza(tale0_centrale(procedure_due_risultati_calcolati_nominati))
        or serializza(ri_due_risultati_calcolati_nominati) != serializza(abbassa_ri(procedure_due_risultati_calcolati_nominati))
        or serializza(semantica_due_produttori_distinti) != serializza(tale0_centrale(procedure_due_produttori_distinti))
        or serializza(ri_due_produttori_distinti) != serializza(abbassa_ri(procedure_due_produttori_distinti))
        or serializza(semantica_riuso_risultato) != serializza(tale0_centrale(procedure_riuso_risultato))
        or serializza(ri_riuso_risultato) != serializza(abbassa_ri(procedure_riuso_risultato))
        or serializza(semantica_ricomposizione) != serializza(tale0_centrale(procedure_ricomposizione))
        or serializza(ri_ricomposizione) != serializza(abbassa_ri(procedure_ricomposizione))
        or serializza(semantica_ventaglio_condizionale) != serializza(tale0_centrale(procedure_ventaglio_condizionale))
        or serializza(ri_ventaglio_condizionale) != serializza(abbassa_ri(procedure_ventaglio_condizionale))
        or serializza(semantica_risultato) != serializza(tale0_centrale(procedure_risultato))
        or serializza(ri_risultato) != serializza(abbassa_ri(procedure_risultato))
        or serializza(semantica_risultato_locale) != serializza(tale0_centrale(procedure_risultato_locale))
        or serializza(ri_risultato_locale) != serializza(abbassa_ri(procedure_risultato_locale))
        or serializza(semantica_due_calcoli_ripiego) != serializza(tale0_centrale(procedure_due_calcoli_ripiego))
        or serializza(ri_due_calcoli_ripiego) != serializza(abbassa_ri(procedure_due_calcoli_ripiego))
        or serializza(semantica_riuso_locale_ripiego) != serializza(tale0_centrale(procedure_riuso_locale_ripiego))
        or serializza(ri_riuso_locale_ripiego) != serializza(abbassa_ri(procedure_riuso_locale_ripiego))
        or serializza(semantica_blocchi_dominati) != serializza(tale0_centrale(procedure_blocchi_dominati))
        or serializza(ri_blocchi_dominati) != serializza(abbassa_ri(procedure_blocchi_dominati))
        or serializza(semantica_unione_post_ramo) != serializza(tale0_centrale(procedure_unione_post_ramo))
        or serializza(ri_unione_post_ramo) != serializza(abbassa_ri(procedure_unione_post_ramo))
        or serializza(semantica_riuso_post_unione) != serializza(tale0_centrale(procedure_riuso_post_unione))
        or serializza(ri_riuso_post_unione) != serializza(abbassa_ri(procedure_riuso_post_unione))
        or serializza(semantica_due_componenti) != serializza(tale0_centrale(procedure_due_componenti))
        or serializza(ri_due_componenti) != serializza(abbassa_ri(procedure_due_componenti))
        or serializza(semantica_risultato_composto_unione) != serializza(tale0_centrale(procedure_risultato_composto_unione))
        or serializza(ri_risultato_composto_unione) != serializza(abbassa_ri(procedure_risultato_composto_unione))
        or rig1_risultato_composto_unione != codifica_ri_binaria(ri_risultato_composto_unione)
        or serializza(semantica_due_risultati_locali) != serializza(tale0_centrale(procedure_due_risultati_locali))
        or serializza(ri_due_risultati_locali) != serializza(abbassa_ri(procedure_due_risultati_locali))
        or rig1_due_risultati_locali != codifica_ri_binaria(ri_due_risultati_locali)
        or serializza(semantica_inoltro_due_risultati) != serializza(tale0_centrale(procedure_inoltro_due_risultati))
        or serializza(ri_inoltro_due_risultati) != serializza(abbassa_ri(procedure_inoltro_due_risultati))
        or rig1_inoltro_due_risultati != codifica_ri_binaria(ri_inoltro_due_risultati)
        or serializza(semantica_ripiego_inoltro) != serializza(tale0_centrale(procedure_ripiego_inoltro))
        or serializza(ri_ripiego_inoltro) != serializza(abbassa_ri(procedure_ripiego_inoltro))
        or rig1_ripiego_inoltro != codifica_ri_binaria(ri_ripiego_inoltro)
        or serializza(semantica_verifiche_parametriche) != serializza(tale0_centrale(procedure_verifiche_parametriche))
        or serializza(ri_verifiche_parametriche) != serializza(abbassa_ri(procedure_verifiche_parametriche))
        or rig1_verifiche_parametriche != codifica_ri_binaria(ri_verifiche_parametriche)
        or serializza(semantica_verifiche_fase) != serializza(tale0_centrale(procedure_verifiche_fase))
        or serializza(ri_verifiche_fase) != serializza(abbassa_ri(procedure_verifiche_fase))
        or rig1_verifiche_fase != codifica_ri_binaria(ri_verifiche_fase)
        or serializza(semantica_osservazioni_fase) != serializza(tale0_centrale(procedure_osservazioni_fase))
        or serializza(ri_osservazioni_fase) != serializza(abbassa_ri(procedure_osservazioni_fase))
        or rig1_osservazioni_fase != codifica_ri_binaria(ri_osservazioni_fase)
        or serializza(semantica_passaggio_compatto) != serializza(tale0_centrale(procedure_passaggio_compatto))
        or serializza(ri_passaggio_compatto) != serializza(abbassa_ri(procedure_passaggio_compatto))
        or rig1_passaggio_compatto != codifica_ri_binaria(ri_passaggio_compatto)
        or serializza(semantica_memoria_posseduta) != serializza(tale0_centrale(procedure_memoria_posseduta))
        or serializza(ri_memoria_posseduta) != serializza(abbassa_ri(procedure_memoria_posseduta))
        or rig1_memoria_posseduta != codifica_ri_binaria(ri_memoria_posseduta)
        or rig1_memoria_lunghezza != codifica_ri_binaria(ri_memoria_lunghezza)
    ):
        raise AssertionError("confine non deterministico")
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    (build / "nucleo-fibonacci-55.tale0.json").write_bytes(serializza(semantica))
    (build / "nucleo-fibonacci-55.rig1.json").write_bytes(serializza(ri))
    (build / "nucleo-fibonacci-55.rig1.bin").write_bytes(rig1)
    (build / "nucleo-fibonacci-55.codice.bin").write_bytes(codice)
    (build / "nucleo-fibonacci-55.talo").write_bytes(talo)
    pre = build / "nucleo-fibonacci-55.macho.pre"
    pre.write_bytes(macho); pre.chmod(0o755)
    (build / "nucleo-vettore-compatto-42.tale0.json").write_bytes(
        serializza(semantica_passaggio_compatto)
    )
    (build / "nucleo-vettore-compatto-42.rig1.json").write_bytes(
        serializza(ri_passaggio_compatto)
    )
    (build / "nucleo-vettore-compatto-42.rig1.bin").write_bytes(
        rig1_passaggio_compatto
    )
    (build / "nucleo-vettore-compatto-42.codice.bin").write_bytes(
        codice_passaggio_compatto
    )
    (build / "nucleo-vettore-compatto-42.talo").write_bytes(
        talo_passaggio_compatto
    )
    pre_passaggio_compatto = build / "nucleo-vettore-compatto-42.macho.pre"
    pre_passaggio_compatto.write_bytes(macho_passaggio_compatto)
    pre_passaggio_compatto.chmod(0o755)
    (build / "nucleo-memoria-posseduta-42.tale0.json").write_bytes(
        serializza(semantica_memoria_posseduta)
    )
    (build / "nucleo-memoria-posseduta-42.rig1.json").write_bytes(
        serializza(ri_memoria_posseduta)
    )
    (build / "nucleo-memoria-posseduta-42.rig1.bin").write_bytes(
        rig1_memoria_posseduta
    )
    (build / "nucleo-memoria-posseduta-42.codice.bin").write_bytes(
        codice_memoria_posseduta
    )
    (build / "nucleo-memoria-posseduta-42.talo").write_bytes(
        talo_memoria_posseduta
    )
    pre_memoria_posseduta = build / "nucleo-memoria-posseduta-42.macho.pre"
    pre_memoria_posseduta.write_bytes(macho_memoria_posseduta)
    pre_memoria_posseduta.chmod(0o755)
    (build / "nucleo-memoria-posseduta-lunghezza-42.rig1.bin").write_bytes(
        rig1_memoria_lunghezza
    )
    (build / "nucleo-fattoriale-120.tale0.json").write_bytes(serializza(semantica_prodotto))
    (build / "nucleo-fattoriale-120.rig1.json").write_bytes(serializza(ri_prodotto))
    (build / "nucleo-fattoriale-120.rig1.bin").write_bytes(rig1_prodotto)
    (build / "nucleo-fattoriale-120.codice.bin").write_bytes(codice_prodotto)
    (build / "nucleo-fattoriale-120.talo").write_bytes(talo_prodotto)
    pre_prodotto = build / "nucleo-fattoriale-120.macho.pre"
    pre_prodotto.write_bytes(macho_prodotto); pre_prodotto.chmod(0o755)
    (build / "nucleo-unione-42.tale0.json").write_bytes(serializza(semantica_unione))
    (build / "nucleo-unione-42.rig1.json").write_bytes(serializza(ri_unione))
    (build / "nucleo-unione-42.rig1.bin").write_bytes(rig1_unione)
    (build / "nucleo-unione-42.codice.bin").write_bytes(codice_unione)
    (build / "nucleo-unione-42.talo").write_bytes(talo_unione)
    pre_unione = build / "nucleo-unione-42.macho.pre"
    pre_unione.write_bytes(macho_unione); pre_unione.chmod(0o755)
    (build / "nucleo-prodotto-sorgente-42.tale0.json").write_bytes(serializza(semantica_prodotto_sorgente))
    (build / "nucleo-prodotto-sorgente-42.rig1.json").write_bytes(serializza(ri_prodotto_sorgente))
    (build / "nucleo-prodotto-sorgente-42.rig1.bin").write_bytes(rig1_prodotto_sorgente)
    (build / "nucleo-prodotto-sorgente-42.codice.bin").write_bytes(codice_prodotto_sorgente)
    (build / "nucleo-prodotto-sorgente-42.talo").write_bytes(talo_prodotto_sorgente)
    pre_prodotto_sorgente = build / "nucleo-prodotto-sorgente-42.macho.pre"
    pre_prodotto_sorgente.write_bytes(macho_prodotto_sorgente); pre_prodotto_sorgente.chmod(0o755)
    (build / "nucleo-prodotto-nominato-42.tale0.json").write_bytes(serializza(semantica_prodotto_nominato))
    (build / "nucleo-prodotto-nominato-42.rig1.json").write_bytes(serializza(ri_prodotto_nominato))
    (build / "nucleo-prodotto-nominato-42.rig1.bin").write_bytes(rig1_prodotto_nominato)
    (build / "nucleo-prodotto-nominato-42.codice.bin").write_bytes(codice_prodotto_nominato)
    (build / "nucleo-prodotto-nominato-42.talo").write_bytes(talo_prodotto_nominato)
    pre_prodotto_nominato = build / "nucleo-prodotto-nominato-42.macho.pre"
    pre_prodotto_nominato.write_bytes(macho_prodotto_nominato); pre_prodotto_nominato.chmod(0o755)
    (build / "nucleo-prodotto-riusato-42.tale0.json").write_bytes(serializza(semantica_prodotto_riusato))
    (build / "nucleo-prodotto-riusato-42.rig1.json").write_bytes(serializza(ri_prodotto_riusato))
    (build / "nucleo-prodotto-riusato-42.rig1.bin").write_bytes(rig1_prodotto_riusato)
    (build / "nucleo-prodotto-riusato-42.codice.bin").write_bytes(codice_prodotto_riusato)
    (build / "nucleo-prodotto-riusato-42.talo").write_bytes(talo_prodotto_riusato)
    pre_prodotto_riusato = build / "nucleo-prodotto-riusato-42.macho.pre"
    pre_prodotto_riusato.write_bytes(macho_prodotto_riusato); pre_prodotto_riusato.chmod(0o755)
    (build / "nucleo-prodotto-calcolato-42.tale0.json").write_bytes(serializza(semantica_prodotto_calcolato))
    (build / "nucleo-prodotto-calcolato-42.rig1.json").write_bytes(serializza(ri_prodotto_calcolato))
    (build / "nucleo-prodotto-calcolato-42.rig1.bin").write_bytes(rig1_prodotto_calcolato)
    (build / "nucleo-prodotto-calcolato-42.codice.bin").write_bytes(codice_prodotto_calcolato)
    (build / "nucleo-prodotto-calcolato-42.talo").write_bytes(talo_prodotto_calcolato)
    pre_prodotto_calcolato = build / "nucleo-prodotto-calcolato-42.macho.pre"
    pre_prodotto_calcolato.write_bytes(macho_prodotto_calcolato); pre_prodotto_calcolato.chmod(0o755)
    (build / "nucleo-prodotto-con-legame-42.tale0.json").write_bytes(serializza(semantica_prodotto_con_legame))
    (build / "nucleo-prodotto-con-legame-42.rig1.json").write_bytes(serializza(ri_prodotto_con_legame))
    (build / "nucleo-prodotto-con-legame-42.rig1.bin").write_bytes(rig1_prodotto_con_legame)
    (build / "nucleo-prodotto-con-legame-42.codice.bin").write_bytes(codice_prodotto_con_legame)
    (build / "nucleo-prodotto-con-legame-42.talo").write_bytes(talo_prodotto_con_legame)
    pre_prodotto_con_legame = build / "nucleo-prodotto-con-legame-42.macho.pre"
    pre_prodotto_con_legame.write_bytes(macho_prodotto_con_legame); pre_prodotto_con_legame.chmod(0o755)
    (build / "nucleo-prodotto-con-due-legami-42.tale0.json").write_bytes(serializza(semantica_prodotto_con_due_legami))
    (build / "nucleo-prodotto-con-due-legami-42.rig1.json").write_bytes(serializza(ri_prodotto_con_due_legami))
    (build / "nucleo-prodotto-con-due-legami-42.rig1.bin").write_bytes(rig1_prodotto_con_due_legami)
    (build / "nucleo-prodotto-con-due-legami-42.codice.bin").write_bytes(codice_prodotto_con_due_legami)
    (build / "nucleo-prodotto-con-due-legami-42.talo").write_bytes(talo_prodotto_con_due_legami)
    pre_prodotto_con_due_legami = build / "nucleo-prodotto-con-due-legami-42.macho.pre"
    pre_prodotto_con_due_legami.write_bytes(macho_prodotto_con_due_legami); pre_prodotto_con_due_legami.chmod(0o755)
    (build / "nucleo-prodotto-con-parametro-42.tale0.json").write_bytes(serializza(semantica_prodotto_con_parametro))
    (build / "nucleo-prodotto-con-parametro-42.rig1.json").write_bytes(serializza(ri_prodotto_con_parametro))
    (build / "nucleo-prodotto-con-parametro-42.rig1.bin").write_bytes(rig1_prodotto_con_parametro)
    (build / "nucleo-prodotto-con-parametro-42.codice.bin").write_bytes(codice_prodotto_con_parametro)
    (build / "nucleo-prodotto-con-parametro-42.talo").write_bytes(talo_prodotto_con_parametro)
    pre_prodotto_con_parametro = build / "nucleo-prodotto-con-parametro-42.macho.pre"
    pre_prodotto_con_parametro.write_bytes(macho_prodotto_con_parametro); pre_prodotto_con_parametro.chmod(0o755)
    (build / "nucleo-prodotto-con-due-parametri-42.tale0.json").write_bytes(serializza(semantica_prodotto_con_due_parametri))
    (build / "nucleo-prodotto-con-due-parametri-42.rig1.json").write_bytes(serializza(ri_prodotto_con_due_parametri))
    (build / "nucleo-prodotto-con-due-parametri-42.rig1.bin").write_bytes(rig1_prodotto_con_due_parametri)
    (build / "nucleo-prodotto-con-due-parametri-42.codice.bin").write_bytes(codice_prodotto_con_due_parametri)
    (build / "nucleo-prodotto-con-due-parametri-42.talo").write_bytes(talo_prodotto_con_due_parametri)
    pre_prodotto_con_due_parametri = build / "nucleo-prodotto-con-due-parametri-42.macho.pre"
    pre_prodotto_con_due_parametri.write_bytes(macho_prodotto_con_due_parametri); pre_prodotto_con_due_parametri.chmod(0o755)
    (build / "nucleo-prodotto-composto-42.tale0.json").write_bytes(serializza(semantica_prodotto_composto))
    (build / "nucleo-prodotto-composto-42.rig1.json").write_bytes(serializza(ri_prodotto_composto))
    (build / "nucleo-prodotto-composto-42.rig1.bin").write_bytes(rig1_prodotto_composto)
    (build / "nucleo-prodotto-composto-42.codice.bin").write_bytes(codice_prodotto_composto)
    (build / "nucleo-prodotto-composto-42.talo").write_bytes(talo_prodotto_composto)
    pre_prodotto_composto = build / "nucleo-prodotto-composto-42.macho.pre"
    pre_prodotto_composto.write_bytes(macho_prodotto_composto); pre_prodotto_composto.chmod(0o755)
    (build / "nucleo-prodotto-composto-nominato-42.tale0.json").write_bytes(serializza(semantica_prodotto_composto_nominato))
    (build / "nucleo-prodotto-composto-nominato-42.rig1.json").write_bytes(serializza(ri_prodotto_composto_nominato))
    (build / "nucleo-prodotto-composto-nominato-42.rig1.bin").write_bytes(rig1_prodotto_composto_nominato)
    (build / "nucleo-prodotto-composto-nominato-42.codice.bin").write_bytes(codice_prodotto_composto_nominato)
    (build / "nucleo-prodotto-composto-nominato-42.talo").write_bytes(talo_prodotto_composto_nominato)
    pre_prodotto_composto_nominato = build / "nucleo-prodotto-composto-nominato-42.macho.pre"
    pre_prodotto_composto_nominato.write_bytes(macho_prodotto_composto_nominato); pre_prodotto_composto_nominato.chmod(0o755)
    (build / "nucleo-due-risultati-calcolati-42.tale0.json").write_bytes(serializza(semantica_due_risultati_calcolati))
    (build / "nucleo-due-risultati-calcolati-42.rig1.json").write_bytes(serializza(ri_due_risultati_calcolati))
    (build / "nucleo-due-risultati-calcolati-42.rig1.bin").write_bytes(rig1_due_risultati_calcolati)
    (build / "nucleo-due-risultati-calcolati-42.codice.bin").write_bytes(codice_due_risultati_calcolati)
    (build / "nucleo-due-risultati-calcolati-42.talo").write_bytes(talo_due_risultati_calcolati)
    pre_due_risultati_calcolati = build / "nucleo-due-risultati-calcolati-42.macho.pre"
    pre_due_risultati_calcolati.write_bytes(macho_due_risultati_calcolati); pre_due_risultati_calcolati.chmod(0o755)
    (build / "nucleo-due-risultati-calcolati-nominati-42.tale0.json").write_bytes(serializza(semantica_due_risultati_calcolati_nominati))
    (build / "nucleo-due-risultati-calcolati-nominati-42.rig1.json").write_bytes(serializza(ri_due_risultati_calcolati_nominati))
    (build / "nucleo-due-risultati-calcolati-nominati-42.rig1.bin").write_bytes(rig1_due_risultati_calcolati_nominati)
    (build / "nucleo-due-risultati-calcolati-nominati-42.codice.bin").write_bytes(codice_due_risultati_calcolati_nominati)
    (build / "nucleo-due-risultati-calcolati-nominati-42.talo").write_bytes(talo_due_risultati_calcolati_nominati)
    pre_due_risultati_calcolati_nominati = build / "nucleo-due-risultati-calcolati-nominati-42.macho.pre"
    pre_due_risultati_calcolati_nominati.write_bytes(macho_due_risultati_calcolati_nominati); pre_due_risultati_calcolati_nominati.chmod(0o755)
    (build / "nucleo-due-produttori-distinti-42.tale0.json").write_bytes(serializza(semantica_due_produttori_distinti))
    (build / "nucleo-due-produttori-distinti-42.rig1.json").write_bytes(serializza(ri_due_produttori_distinti))
    (build / "nucleo-due-produttori-distinti-42.rig1.bin").write_bytes(rig1_due_produttori_distinti)
    (build / "nucleo-due-produttori-distinti-42.codice.bin").write_bytes(codice_due_produttori_distinti)
    (build / "nucleo-due-produttori-distinti-42.talo").write_bytes(talo_due_produttori_distinti)
    pre_due_produttori_distinti = build / "nucleo-due-produttori-distinti-42.macho.pre"
    pre_due_produttori_distinti.write_bytes(macho_due_produttori_distinti); pre_due_produttori_distinti.chmod(0o755)
    (build / "nucleo-riuso-risultato-42.tale0.json").write_bytes(serializza(semantica_riuso_risultato))
    (build / "nucleo-riuso-risultato-42.rig1.json").write_bytes(serializza(ri_riuso_risultato))
    (build / "nucleo-riuso-risultato-42.rig1.bin").write_bytes(rig1_riuso_risultato)
    (build / "nucleo-riuso-risultato-42.codice.bin").write_bytes(codice_riuso_risultato)
    (build / "nucleo-riuso-risultato-42.talo").write_bytes(talo_riuso_risultato)
    pre_riuso_risultato = build / "nucleo-riuso-risultato-42.macho.pre"
    pre_riuso_risultato.write_bytes(macho_riuso_risultato); pre_riuso_risultato.chmod(0o755)
    (build / "nucleo-ricomposizione-consumatori-42.tale0.json").write_bytes(serializza(semantica_ricomposizione))
    (build / "nucleo-ricomposizione-consumatori-42.rig1.json").write_bytes(serializza(ri_ricomposizione))
    (build / "nucleo-ricomposizione-consumatori-42.rig1.bin").write_bytes(rig1_ricomposizione)
    (build / "nucleo-ricomposizione-consumatori-42.codice.bin").write_bytes(codice_ricomposizione)
    (build / "nucleo-ricomposizione-consumatori-42.talo").write_bytes(talo_ricomposizione)
    pre_ricomposizione = build / "nucleo-ricomposizione-consumatori-42.macho.pre"
    pre_ricomposizione.write_bytes(macho_ricomposizione); pre_ricomposizione.chmod(0o755)
    (build / "nucleo-ventaglio-condizionale-42.tale0.json").write_bytes(serializza(semantica_ventaglio_condizionale))
    (build / "nucleo-ventaglio-condizionale-42.rig1.json").write_bytes(serializza(ri_ventaglio_condizionale))
    (build / "nucleo-ventaglio-condizionale-42.rig1.bin").write_bytes(rig1_ventaglio_condizionale)
    (build / "nucleo-ventaglio-condizionale-42.codice.bin").write_bytes(codice_ventaglio_condizionale)
    (build / "nucleo-ventaglio-condizionale-42.talo").write_bytes(talo_ventaglio_condizionale)
    pre_ventaglio_condizionale = build / "nucleo-ventaglio-condizionale-42.macho.pre"
    pre_ventaglio_condizionale.write_bytes(macho_ventaglio_condizionale); pre_ventaglio_condizionale.chmod(0o755)
    (build / "nucleo-risultato-errore-42.tale0.json").write_bytes(serializza(semantica_risultato))
    (build / "nucleo-risultato-errore-42.rig1.json").write_bytes(serializza(ri_risultato))
    (build / "nucleo-risultato-errore-42.rig1.bin").write_bytes(rig1_risultato)
    (build / "nucleo-risultato-errore-42.codice.bin").write_bytes(codice_risultato)
    (build / "nucleo-risultato-errore-42.talo").write_bytes(talo_risultato)
    pre_risultato = build / "nucleo-risultato-errore-42.macho.pre"
    pre_risultato.write_bytes(macho_risultato); pre_risultato.chmod(0o755)
    (build / "nucleo-risultato-locale-42.tale0.json").write_bytes(serializza(semantica_risultato_locale))
    (build / "nucleo-risultato-locale-42.rig1.json").write_bytes(serializza(ri_risultato_locale))
    (build / "nucleo-risultato-locale-42.rig1.bin").write_bytes(rig1_risultato_locale)
    (build / "nucleo-risultato-locale-42.codice.bin").write_bytes(codice_risultato_locale)
    (build / "nucleo-risultato-locale-42.talo").write_bytes(talo_risultato_locale)
    pre_risultato_locale = build / "nucleo-risultato-locale-42.macho.pre"
    pre_risultato_locale.write_bytes(macho_risultato_locale); pre_risultato_locale.chmod(0o755)
    (build / "nucleo-parametro-risultato-42.tale0.json").write_bytes(serializza(semantica_parametro_risultato))
    (build / "nucleo-parametro-risultato-42.rig1.json").write_bytes(serializza(ri_parametro_risultato))
    (build / "nucleo-parametro-risultato-42.rig1.bin").write_bytes(rig1_parametro_risultato)
    (build / "nucleo-parametro-risultato-42.codice.bin").write_bytes(codice_parametro_risultato)
    (build / "nucleo-parametro-risultato-42.talo").write_bytes(talo_parametro_risultato)
    pre_parametro_risultato = build / "nucleo-parametro-risultato-42.macho.pre"
    pre_parametro_risultato.write_bytes(macho_parametro_risultato); pre_parametro_risultato.chmod(0o755)
    (build / "nucleo-ripiego-parametro-42.tale0.json").write_bytes(serializza(semantica_ripiego_parametro))
    (build / "nucleo-ripiego-parametro-42.rig1.json").write_bytes(serializza(ri_ripiego_parametro))
    (build / "nucleo-ripiego-parametro-42.rig1.bin").write_bytes(rig1_ripiego_parametro)
    (build / "nucleo-ripiego-parametro-42.codice.bin").write_bytes(codice_ripiego_parametro)
    (build / "nucleo-ripiego-parametro-42.talo").write_bytes(talo_ripiego_parametro)
    pre_ripiego_parametro = build / "nucleo-ripiego-parametro-42.macho.pre"
    pre_ripiego_parametro.write_bytes(macho_ripiego_parametro); pre_ripiego_parametro.chmod(0o755)
    (build / "nucleo-ripiego-calcolato-42.tale0.json").write_bytes(serializza(semantica_ripiego_calcolato))
    (build / "nucleo-ripiego-calcolato-42.rig1.json").write_bytes(serializza(ri_ripiego_calcolato))
    (build / "nucleo-ripiego-calcolato-42.rig1.bin").write_bytes(rig1_ripiego_calcolato)
    (build / "nucleo-ripiego-calcolato-42.codice.bin").write_bytes(codice_ripiego_calcolato)
    (build / "nucleo-ripiego-calcolato-42.talo").write_bytes(talo_ripiego_calcolato)
    pre_ripiego_calcolato = build / "nucleo-ripiego-calcolato-42.macho.pre"
    pre_ripiego_calcolato.write_bytes(macho_ripiego_calcolato); pre_ripiego_calcolato.chmod(0o755)
    (build / "nucleo-ripiego-locale-calcolato-42.tale0.json").write_bytes(serializza(semantica_ripiego_locale_calcolato))
    (build / "nucleo-ripiego-locale-calcolato-42.rig1.json").write_bytes(serializza(ri_ripiego_locale_calcolato))
    (build / "nucleo-ripiego-locale-calcolato-42.rig1.bin").write_bytes(rig1_ripiego_locale_calcolato)
    (build / "nucleo-ripiego-locale-calcolato-42.codice.bin").write_bytes(codice_ripiego_locale_calcolato)
    (build / "nucleo-ripiego-locale-calcolato-42.talo").write_bytes(talo_ripiego_locale_calcolato)
    pre_ripiego_locale_calcolato = build / "nucleo-ripiego-locale-calcolato-42.macho.pre"
    pre_ripiego_locale_calcolato.write_bytes(macho_ripiego_locale_calcolato); pre_ripiego_locale_calcolato.chmod(0o755)
    (build / "nucleo-due-legami-ripiego-42.tale0.json").write_bytes(serializza(semantica_due_legami_ripiego))
    (build / "nucleo-due-legami-ripiego-42.rig1.json").write_bytes(serializza(ri_due_legami_ripiego))
    (build / "nucleo-due-legami-ripiego-42.rig1.bin").write_bytes(rig1_due_legami_ripiego)
    (build / "nucleo-due-legami-ripiego-42.codice.bin").write_bytes(codice_due_legami_ripiego)
    (build / "nucleo-due-legami-ripiego-42.talo").write_bytes(talo_due_legami_ripiego)
    pre_due_legami_ripiego = build / "nucleo-due-legami-ripiego-42.macho.pre"
    pre_due_legami_ripiego.write_bytes(macho_due_legami_ripiego); pre_due_legami_ripiego.chmod(0o755)
    (build / "nucleo-due-calcoli-ripiego-42.tale0.json").write_bytes(serializza(semantica_due_calcoli_ripiego))
    (build / "nucleo-due-calcoli-ripiego-42.rig1.json").write_bytes(serializza(ri_due_calcoli_ripiego))
    (build / "nucleo-due-calcoli-ripiego-42.rig1.bin").write_bytes(rig1_due_calcoli_ripiego)
    (build / "nucleo-due-calcoli-ripiego-42.codice.bin").write_bytes(codice_due_calcoli_ripiego)
    (build / "nucleo-due-calcoli-ripiego-42.talo").write_bytes(talo_due_calcoli_ripiego)
    pre_due_calcoli_ripiego = build / "nucleo-due-calcoli-ripiego-42.macho.pre"
    pre_due_calcoli_ripiego.write_bytes(macho_due_calcoli_ripiego); pre_due_calcoli_ripiego.chmod(0o755)
    (build / "nucleo-riuso-locale-ripiego-42.tale0.json").write_bytes(serializza(semantica_riuso_locale_ripiego))
    (build / "nucleo-riuso-locale-ripiego-42.rig1.json").write_bytes(serializza(ri_riuso_locale_ripiego))
    (build / "nucleo-riuso-locale-ripiego-42.rig1.bin").write_bytes(rig1_riuso_locale_ripiego)
    (build / "nucleo-riuso-locale-ripiego-42.codice.bin").write_bytes(codice_riuso_locale_ripiego)
    (build / "nucleo-riuso-locale-ripiego-42.talo").write_bytes(talo_riuso_locale_ripiego)
    pre_riuso_locale_ripiego = build / "nucleo-riuso-locale-ripiego-42.macho.pre"
    pre_riuso_locale_ripiego.write_bytes(macho_riuso_locale_ripiego); pre_riuso_locale_ripiego.chmod(0o755)
    (build / "nucleo-riuso-locale-blocchi-dominati-42.tale0.json").write_bytes(serializza(semantica_blocchi_dominati))
    (build / "nucleo-riuso-locale-blocchi-dominati-42.rig1.json").write_bytes(serializza(ri_blocchi_dominati))
    (build / "nucleo-riuso-locale-blocchi-dominati-42.rig1.bin").write_bytes(rig1_blocchi_dominati)
    (build / "nucleo-riuso-locale-blocchi-dominati-42.codice.bin").write_bytes(codice_blocchi_dominati)
    (build / "nucleo-riuso-locale-blocchi-dominati-42.talo").write_bytes(talo_blocchi_dominati)
    pre_blocchi_dominati = build / "nucleo-riuso-locale-blocchi-dominati-42.macho.pre"
    pre_blocchi_dominati.write_bytes(macho_blocchi_dominati); pre_blocchi_dominati.chmod(0o755)
    (build / "nucleo-unione-locale-post-ramo-42.tale0.json").write_bytes(serializza(semantica_unione_post_ramo))
    (build / "nucleo-unione-locale-post-ramo-42.rig1.json").write_bytes(serializza(ri_unione_post_ramo))
    (build / "nucleo-unione-locale-post-ramo-42.rig1.bin").write_bytes(rig1_unione_post_ramo)
    (build / "nucleo-unione-locale-post-ramo-42.codice.bin").write_bytes(codice_unione_post_ramo)
    (build / "nucleo-unione-locale-post-ramo-42.talo").write_bytes(talo_unione_post_ramo)
    pre_unione_post_ramo = build / "nucleo-unione-locale-post-ramo-42.macho.pre"
    pre_unione_post_ramo.write_bytes(macho_unione_post_ramo); pre_unione_post_ramo.chmod(0o755)
    (build / "nucleo-riuso-locale-continuazione-unione-42.tale0.json").write_bytes(serializza(semantica_riuso_post_unione))
    (build / "nucleo-riuso-locale-continuazione-unione-42.rig1.json").write_bytes(serializza(ri_riuso_post_unione))
    (build / "nucleo-riuso-locale-continuazione-unione-42.rig1.bin").write_bytes(rig1_riuso_post_unione)
    (build / "nucleo-riuso-locale-continuazione-unione-42.codice.bin").write_bytes(codice_riuso_post_unione)
    (build / "nucleo-riuso-locale-continuazione-unione-42.talo").write_bytes(talo_riuso_post_unione)
    pre_riuso_post_unione = build / "nucleo-riuso-locale-continuazione-unione-42.macho.pre"
    pre_riuso_post_unione.write_bytes(macho_riuso_post_unione); pre_riuso_post_unione.chmod(0o755)
    (build / "nucleo-due-componenti-unione-42.tale0.json").write_bytes(serializza(semantica_due_componenti))
    (build / "nucleo-due-componenti-unione-42.rig1.json").write_bytes(serializza(ri_due_componenti))
    (build / "nucleo-due-componenti-unione-42.rig1.bin").write_bytes(rig1_due_componenti)
    (build / "nucleo-due-componenti-unione-42.codice.bin").write_bytes(codice_due_componenti)
    (build / "nucleo-due-componenti-unione-42.talo").write_bytes(talo_due_componenti)
    pre_due_componenti = build / "nucleo-due-componenti-unione-42.macho.pre"
    pre_due_componenti.write_bytes(macho_due_componenti); pre_due_componenti.chmod(0o755)
    (build / "nucleo-risultato-composto-unione-42.tale0.json").write_bytes(serializza(semantica_risultato_composto_unione))
    (build / "nucleo-risultato-composto-unione-42.rig1.json").write_bytes(serializza(ri_risultato_composto_unione))
    (build / "nucleo-risultato-composto-unione-42.rig1.bin").write_bytes(rig1_risultato_composto_unione)
    (build / "nucleo-risultato-composto-unione-42.codice.bin").write_bytes(codice_risultato_composto_unione)
    (build / "nucleo-risultato-composto-unione-42.talo").write_bytes(talo_risultato_composto_unione)
    pre_risultato_composto_unione = build / "nucleo-risultato-composto-unione-42.macho.pre"
    pre_risultato_composto_unione.write_bytes(macho_risultato_composto_unione); pre_risultato_composto_unione.chmod(0o755)
    (build / "nucleo-due-risultati-locali-42.tale0.json").write_bytes(serializza(semantica_due_risultati_locali))
    (build / "nucleo-due-risultati-locali-42.rig1.json").write_bytes(serializza(ri_due_risultati_locali))
    (build / "nucleo-due-risultati-locali-42.rig1.bin").write_bytes(rig1_due_risultati_locali)
    (build / "nucleo-due-risultati-locali-42.codice.bin").write_bytes(codice_due_risultati_locali)
    (build / "nucleo-due-risultati-locali-42.talo").write_bytes(talo_due_risultati_locali)
    pre_due_risultati_locali = build / "nucleo-due-risultati-locali-42.macho.pre"
    pre_due_risultati_locali.write_bytes(macho_due_risultati_locali); pre_due_risultati_locali.chmod(0o755)
    (build / "nucleo-inoltro-due-risultati-42.tale0.json").write_bytes(serializza(semantica_inoltro_due_risultati))
    (build / "nucleo-inoltro-due-risultati-42.rig1.json").write_bytes(serializza(ri_inoltro_due_risultati))
    (build / "nucleo-inoltro-due-risultati-42.rig1.bin").write_bytes(rig1_inoltro_due_risultati)
    (build / "nucleo-inoltro-due-risultati-42.codice.bin").write_bytes(codice_inoltro_due_risultati)
    (build / "nucleo-inoltro-due-risultati-42.talo").write_bytes(talo_inoltro_due_risultati)
    pre_inoltro_due_risultati = build / "nucleo-inoltro-due-risultati-42.macho.pre"
    pre_inoltro_due_risultati.write_bytes(macho_inoltro_due_risultati); pre_inoltro_due_risultati.chmod(0o755)
    (build / "nucleo-ripiego-inoltro-due-risultati-42.tale0.json").write_bytes(serializza(semantica_ripiego_inoltro))
    (build / "nucleo-ripiego-inoltro-due-risultati-42.rig1.json").write_bytes(serializza(ri_ripiego_inoltro))
    (build / "nucleo-ripiego-inoltro-due-risultati-42.rig1.bin").write_bytes(rig1_ripiego_inoltro)
    (build / "nucleo-ripiego-inoltro-due-risultati-42.codice.bin").write_bytes(codice_ripiego_inoltro)
    (build / "nucleo-ripiego-inoltro-due-risultati-42.talo").write_bytes(talo_ripiego_inoltro)
    pre_ripiego_inoltro = build / "nucleo-ripiego-inoltro-due-risultati-42.macho.pre"
    pre_ripiego_inoltro.write_bytes(macho_ripiego_inoltro); pre_ripiego_inoltro.chmod(0o755)
    (build / "nucleo-verifiche-parametriche-42.tale0.json").write_bytes(serializza(semantica_verifiche_parametriche))
    (build / "nucleo-verifiche-parametriche-42.rig1.json").write_bytes(serializza(ri_verifiche_parametriche))
    (build / "nucleo-verifiche-parametriche-42.rig1.bin").write_bytes(rig1_verifiche_parametriche)
    (build / "nucleo-verifiche-parametriche-42.codice.bin").write_bytes(codice_verifiche_parametriche)
    (build / "nucleo-verifiche-parametriche-42.talo").write_bytes(talo_verifiche_parametriche)
    pre_verifiche_parametriche = build / "nucleo-verifiche-parametriche-42.macho.pre"
    pre_verifiche_parametriche.write_bytes(macho_verifiche_parametriche); pre_verifiche_parametriche.chmod(0o755)
    (build / "nucleo-verifiche-fase-42.tale0.json").write_bytes(serializza(semantica_verifiche_fase))
    (build / "nucleo-verifiche-fase-42.rig1.json").write_bytes(serializza(ri_verifiche_fase))
    (build / "nucleo-verifiche-fase-42.rig1.bin").write_bytes(rig1_verifiche_fase)
    (build / "nucleo-verifiche-fase-42.codice.bin").write_bytes(codice_verifiche_fase)
    (build / "nucleo-verifiche-fase-42.talo").write_bytes(talo_verifiche_fase)
    pre_verifiche_fase = build / "nucleo-verifiche-fase-42.macho.pre"
    pre_verifiche_fase.write_bytes(macho_verifiche_fase); pre_verifiche_fase.chmod(0o755)
    (build / "nucleo-osservazioni-fase-42.tale0.json").write_bytes(serializza(semantica_osservazioni_fase))
    (build / "nucleo-osservazioni-fase-42.rig1.json").write_bytes(serializza(ri_osservazioni_fase))
    (build / "nucleo-osservazioni-fase-42.rig1.bin").write_bytes(rig1_osservazioni_fase)
    (build / "nucleo-osservazioni-fase-42.codice.bin").write_bytes(codice_osservazioni_fase)
    (build / "nucleo-osservazioni-fase-42.talo").write_bytes(talo_osservazioni_fase)
    pre_osservazioni_fase = build / "nucleo-osservazioni-fase-42.macho.pre"
    pre_osservazioni_fase.write_bytes(macho_osservazioni_fase); pre_osservazioni_fase.chmod(0o755)
    (build / "nucleo-prodotto-binario-42.rig1.bin").write_bytes(rig1_coppia)
    (build / "nucleo-prodotto-binario-42.codice.bin").write_bytes(codice_coppia)
    (build / "nucleo-prodotto-binario-42.talo").write_bytes(talo_coppia)
    pre_coppia = build / "nucleo-prodotto-binario-42.macho.pre"
    pre_coppia.write_bytes(macho_coppia); pre_coppia.chmod(0o755)
    (build / "nucleo-somma-binaria-42.rig1.bin").write_bytes(rig1_somma)
    (build / "nucleo-somma-binaria-42.codice.bin").write_bytes(codice_somma)
    (build / "nucleo-somma-binaria-42.talo").write_bytes(talo_somma)
    pre_somma = build / "nucleo-somma-binaria-42.macho.pre"
    pre_somma.write_bytes(macho_somma); pre_somma.chmod(0o755)
    if opzioni.run:
        eseguibile = build / "nucleo-fibonacci-55.macho.run"
        eseguibile.write_bytes(macho); eseguibile.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile)], check=True, capture_output=True)
        uscita = subprocess.run([str(eseguibile)], check=False).returncode
        if uscita != 55: raise AssertionError(f"uscita nativa {uscita}, attesa 55")
        print("OK  TALE → TALE-0 → RI → AArch64 → TALO → Mach-O: uscita 55")
        eseguibile_passaggio_compatto = build / "nucleo-vettore-compatto-42.macho.run"
        eseguibile_passaggio_compatto.write_bytes(macho_passaggio_compatto)
        eseguibile_passaggio_compatto.chmod(0o755)
        subprocess.run(
            ["codesign", "-s", "-", "--force", str(eseguibile_passaggio_compatto)],
            check=True,
            capture_output=True,
        )
        uscita_passaggio_compatto = subprocess.run(
            [str(eseguibile_passaggio_compatto)], check=False
        ).returncode
        if uscita_passaggio_compatto != 42:
            raise AssertionError(
                f"uscita nativa {uscita_passaggio_compatto}, attesa 42"
            )
        print("OK  vettore compatto in X0 → parametro → accesso → Mach-O: uscita 42")
        for nome_eseguibile, immagine in (
            ("nucleo-memoria-posseduta-42.macho.run", macho_memoria_posseduta),
            ("nucleo-memoria-posseduta-lunghezza-42.macho.run", macho_memoria_lunghezza),
        ):
            eseguibile_memoria = build / nome_eseguibile
            eseguibile_memoria.write_bytes(immagine)
            eseguibile_memoria.chmod(0o755)
            subprocess.run(
                ["codesign", "-s", "-", "--force", str(eseguibile_memoria)],
                check=True, capture_output=True,
            )
            uscita_memoria = subprocess.run(
                [str(eseguibile_memoria)], check=False
            ).returncode
            if uscita_memoria != 42:
                raise AssertionError(
                    f"uscita nativa {uscita_memoria}, attesa 42"
                )
        print("OK  vettore posseduto nel frame → accesso/lunghezza → Mach-O: uscite 42/42")
        eseguibile_prodotto = build / "nucleo-fattoriale-120.macho.run"
        eseguibile_prodotto.write_bytes(macho_prodotto); eseguibile_prodotto.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_prodotto)], check=True, capture_output=True)
        uscita_prodotto = subprocess.run([str(eseguibile_prodotto)], check=False).returncode
        if uscita_prodotto != 120: raise AssertionError(f"uscita nativa {uscita_prodotto}, attesa 120")
        print("OK  prodotto ricorsivo → MUL AArch64 → Mach-O: uscita 120")
        eseguibile_unione = build / "nucleo-unione-42.macho.run"
        eseguibile_unione.write_bytes(macho_unione); eseguibile_unione.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_unione)], check=True, capture_output=True)
        uscita_unione = subprocess.run([str(eseguibile_unione)], check=False).returncode
        if uscita_unione != 42: raise AssertionError(f"uscita nativa {uscita_unione}, attesa 42")
        print("OK  valori fra blocchi → parametro di unione → Mach-O: uscita 42")
        eseguibile_prodotto_sorgente = build / "nucleo-prodotto-sorgente-42.macho.run"
        eseguibile_prodotto_sorgente.write_bytes(macho_prodotto_sorgente); eseguibile_prodotto_sorgente.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_prodotto_sorgente)], check=True, capture_output=True)
        uscita_prodotto_sorgente = subprocess.run([str(eseguibile_prodotto_sorgente)], check=False).returncode
        if uscita_prodotto_sorgente != 42: raise AssertionError(f"uscita nativa {uscita_prodotto_sorgente}, attesa 42")
        print("OK  coppia TALE → prodotto TALE-0/RIG1 → Mach-O: uscita 42")
        eseguibile_prodotto_nominato = build / "nucleo-prodotto-nominato-42.macho.run"
        eseguibile_prodotto_nominato.write_bytes(macho_prodotto_nominato); eseguibile_prodotto_nominato.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_prodotto_nominato)], check=True, capture_output=True)
        uscita_prodotto_nominato = subprocess.run([str(eseguibile_prodotto_nominato)], check=False).returncode
        if uscita_prodotto_nominato != 42: raise AssertionError(f"uscita nativa {uscita_prodotto_nominato}, attesa 42")
        print("OK  prodotto nominato TALE → prodotto TALE-0/RIG1 → Mach-O: uscita 42")
        eseguibile_prodotto_riusato = build / "nucleo-prodotto-riusato-42.macho.run"
        eseguibile_prodotto_riusato.write_bytes(macho_prodotto_riusato); eseguibile_prodotto_riusato.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_prodotto_riusato)], check=True, capture_output=True)
        uscita_prodotto_riusato = subprocess.run([str(eseguibile_prodotto_riusato)], check=False).returncode
        if uscita_prodotto_riusato != 42: raise AssertionError(f"uscita nativa {uscita_prodotto_riusato}, attesa 42")
        print("OK  prodotto riusato TALE → legame T0Z1 → unica costruzione RIG1 → Mach-O: uscita 42")
        eseguibile_prodotto_calcolato = build / "nucleo-prodotto-calcolato-42.macho.run"
        eseguibile_prodotto_calcolato.write_bytes(macho_prodotto_calcolato); eseguibile_prodotto_calcolato.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_prodotto_calcolato)], check=True, capture_output=True)
        uscita_prodotto_calcolato = subprocess.run([str(eseguibile_prodotto_calcolato)], check=False).returncode
        if uscita_prodotto_calcolato != 42: raise AssertionError(f"uscita nativa {uscita_prodotto_calcolato}, attesa 42")
        print("OK  componenti calcolate TALE → prodotto T0Z1/RIG1 → Mach-O: uscita 42")
        eseguibile_prodotto_con_legame = build / "nucleo-prodotto-con-legame-42.macho.run"
        eseguibile_prodotto_con_legame.write_bytes(macho_prodotto_con_legame); eseguibile_prodotto_con_legame.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_prodotto_con_legame)], check=True, capture_output=True)
        uscita_prodotto_con_legame = subprocess.run([str(eseguibile_prodotto_con_legame)], check=False).returncode
        if uscita_prodotto_con_legame != 42: raise AssertionError(f"uscita nativa {uscita_prodotto_con_legame}, attesa 42")
        print("OK  legame Intero → componenti condivise → prodotto RIG1 → Mach-O: uscita 42")
        eseguibile_prodotto_con_due_legami = build / "nucleo-prodotto-con-due-legami-42.macho.run"
        eseguibile_prodotto_con_due_legami.write_bytes(macho_prodotto_con_due_legami); eseguibile_prodotto_con_due_legami.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_prodotto_con_due_legami)], check=True, capture_output=True)
        uscita_prodotto_con_due_legami = subprocess.run([str(eseguibile_prodotto_con_due_legami)], check=False).returncode
        if uscita_prodotto_con_due_legami != 42: raise AssertionError(f"uscita nativa {uscita_prodotto_con_due_legami}, attesa 42")
        print("OK  due legami Intero dipendenti → prodotto RIG1 → Mach-O: uscita 42")
        eseguibile_prodotto_con_parametro = build / "nucleo-prodotto-con-parametro-42.macho.run"
        eseguibile_prodotto_con_parametro.write_bytes(macho_prodotto_con_parametro); eseguibile_prodotto_con_parametro.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_prodotto_con_parametro)], check=True, capture_output=True)
        uscita_prodotto_con_parametro = subprocess.run([str(eseguibile_prodotto_con_parametro)], check=False).returncode
        if uscita_prodotto_con_parametro != 42: raise AssertionError(f"uscita nativa {uscita_prodotto_con_parametro}, attesa 42")
        print("OK  parametro e legame Intero → prodotto RIG1 → Mach-O: uscita 42")
        eseguibile_prodotto_con_due_parametri = build / "nucleo-prodotto-con-due-parametri-42.macho.run"
        eseguibile_prodotto_con_due_parametri.write_bytes(macho_prodotto_con_due_parametri); eseguibile_prodotto_con_due_parametri.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_prodotto_con_due_parametri)], check=True, capture_output=True)
        uscita_prodotto_con_due_parametri = subprocess.run([str(eseguibile_prodotto_con_due_parametri)], check=False).returncode
        if uscita_prodotto_con_due_parametri != 42: raise AssertionError(f"uscita nativa {uscita_prodotto_con_due_parametri}, attesa 42")
        print("OK  due parametri e legame Intero → prodotto RIG1 → Mach-O: uscita 42")
        eseguibile_prodotto_composto = build / "nucleo-prodotto-composto-42.macho.run"
        eseguibile_prodotto_composto.write_bytes(macho_prodotto_composto); eseguibile_prodotto_composto.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_prodotto_composto)], check=True, capture_output=True)
        uscita_prodotto_composto = subprocess.run([str(eseguibile_prodotto_composto)], check=False).returncode
        if uscita_prodotto_composto != 42: raise AssertionError(f"uscita nativa {uscita_prodotto_composto}, attesa 42")
        print("OK  risultato calcolato → seconda chiamata → Mach-O: uscita 42")
        eseguibile_prodotto_composto_nominato = build / "nucleo-prodotto-composto-nominato-42.macho.run"
        eseguibile_prodotto_composto_nominato.write_bytes(macho_prodotto_composto_nominato); eseguibile_prodotto_composto_nominato.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_prodotto_composto_nominato)], check=True, capture_output=True)
        uscita_prodotto_composto_nominato = subprocess.run([str(eseguibile_prodotto_composto_nominato)], check=False).returncode
        if uscita_prodotto_composto_nominato != 42: raise AssertionError(f"uscita nativa {uscita_prodotto_composto_nominato}, attesa 42")
        print("OK  risultato composto → legame riusato → Mach-O: uscita 42")
        eseguibile_due_risultati_calcolati = build / "nucleo-due-risultati-calcolati-42.macho.run"
        eseguibile_due_risultati_calcolati.write_bytes(macho_due_risultati_calcolati); eseguibile_due_risultati_calcolati.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_due_risultati_calcolati)], check=True, capture_output=True)
        uscita_due_risultati_calcolati = subprocess.run([str(eseguibile_due_risultati_calcolati)], check=False).returncode
        if uscita_due_risultati_calcolati != 42: raise AssertionError(f"uscita nativa {uscita_due_risultati_calcolati}, attesa 42")
        print("OK  due risultati calcolati → chiamata binaria → Mach-O: uscita 42")
        eseguibile_due_risultati_calcolati_nominati = build / "nucleo-due-risultati-calcolati-nominati-42.macho.run"
        eseguibile_due_risultati_calcolati_nominati.write_bytes(macho_due_risultati_calcolati_nominati); eseguibile_due_risultati_calcolati_nominati.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_due_risultati_calcolati_nominati)], check=True, capture_output=True)
        uscita_due_risultati_calcolati_nominati = subprocess.run([str(eseguibile_due_risultati_calcolati_nominati)], check=False).returncode
        if uscita_due_risultati_calcolati_nominati != 42: raise AssertionError(f"uscita nativa {uscita_due_risultati_calcolati_nominati}, attesa 42")
        print("OK  due risultati calcolati nominati → chiamata binaria → Mach-O: uscita 42")
        eseguibile_due_produttori_distinti = build / "nucleo-due-produttori-distinti-42.macho.run"
        eseguibile_due_produttori_distinti.write_bytes(macho_due_produttori_distinti); eseguibile_due_produttori_distinti.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_due_produttori_distinti)], check=True, capture_output=True)
        uscita_due_produttori_distinti = subprocess.run([str(eseguibile_due_produttori_distinti)], check=False).returncode
        if uscita_due_produttori_distinti != 42: raise AssertionError(f"uscita nativa {uscita_due_produttori_distinti}, attesa 42")
        print("OK  due procedure produttrici distinte → chiamata binaria → Mach-O: uscita 42")
        eseguibile_riuso_risultato = build / "nucleo-riuso-risultato-42.macho.run"
        eseguibile_riuso_risultato.write_bytes(macho_riuso_risultato); eseguibile_riuso_risultato.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_riuso_risultato)], check=True, capture_output=True)
        uscita_riuso_risultato = subprocess.run([str(eseguibile_riuso_risultato)], check=False).returncode
        if uscita_riuso_risultato != 42: raise AssertionError(f"uscita nativa {uscita_riuso_risultato}, attesa 42")
        print("OK  risultato riusato fra procedure → Mach-O: uscita 42")
        eseguibile_ricomposizione = build / "nucleo-ricomposizione-consumatori-42.macho.run"
        eseguibile_ricomposizione.write_bytes(macho_ricomposizione); eseguibile_ricomposizione.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_ricomposizione)], check=True, capture_output=True)
        uscita_ricomposizione = subprocess.run([str(eseguibile_ricomposizione)], check=False).returncode
        if uscita_ricomposizione != 42: raise AssertionError(f"uscita nativa {uscita_ricomposizione}, attesa 42")
        print("OK  due consumatori distinti → ricomposizione → Mach-O: uscita 42")
        eseguibile_ventaglio_condizionale = build / "nucleo-ventaglio-condizionale-42.macho.run"
        eseguibile_ventaglio_condizionale.write_bytes(macho_ventaglio_condizionale); eseguibile_ventaglio_condizionale.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_ventaglio_condizionale)], check=True, capture_output=True)
        uscita_ventaglio_condizionale = subprocess.run([str(eseguibile_ventaglio_condizionale)], check=False).returncode
        if uscita_ventaglio_condizionale != 42: raise AssertionError(f"uscita nativa {uscita_ventaglio_condizionale}, attesa 42")
        print("OK  ventaglio condizionale → unione tipata → Mach-O: uscita 42")
        eseguibile_risultato = build / "nucleo-risultato-errore-42.macho.run"
        eseguibile_risultato.write_bytes(macho_risultato); eseguibile_risultato.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_risultato)], check=True, capture_output=True)
        uscita_risultato = subprocess.run([str(eseguibile_risultato)], check=False).returncode
        if uscita_risultato != 42: raise AssertionError(f"uscita nativa {uscita_risultato}, attesa 42")
        print("OK  risultato d'errore interprocedurale → recupero totale → Mach-O: uscita 42")
        eseguibile_risultato_locale = build / "nucleo-risultato-locale-42.macho.run"
        eseguibile_risultato_locale.write_bytes(macho_risultato_locale); eseguibile_risultato_locale.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_risultato_locale)], check=True, capture_output=True)
        uscita_risultato_locale = subprocess.run([str(eseguibile_risultato_locale)], check=False).returncode
        if uscita_risultato_locale != 42: raise AssertionError(f"uscita nativa {uscita_risultato_locale}, attesa 42")
        print("OK  risultato locale interprocedurale → recupero totale → Mach-O: uscita 42")
        eseguibile_parametro_risultato = build / "nucleo-parametro-risultato-42.macho.run"
        eseguibile_parametro_risultato.write_bytes(macho_parametro_risultato); eseguibile_parametro_risultato.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_parametro_risultato)], check=True, capture_output=True)
        uscita_parametro_risultato = subprocess.run([str(eseguibile_parametro_risultato)], check=False).returncode
        if uscita_parametro_risultato != 42: raise AssertionError(f"uscita nativa {uscita_parametro_risultato}, attesa 42")
        print("OK  parametro risultato interprocedurale → recupero totale → Mach-O: uscita 42")
        eseguibile_ripiego_parametro = build / "nucleo-ripiego-parametro-42.macho.run"
        eseguibile_ripiego_parametro.write_bytes(macho_ripiego_parametro); eseguibile_ripiego_parametro.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_ripiego_parametro)], check=True, capture_output=True)
        uscita_ripiego_parametro = subprocess.run([str(eseguibile_ripiego_parametro)], check=False).returncode
        if uscita_ripiego_parametro != 42: raise AssertionError(f"uscita nativa {uscita_ripiego_parametro}, attesa 42")
        print("OK  ripiego parametro interprocedurale → ABI mista → Mach-O: uscita 42")
        eseguibile_ripiego_calcolato = build / "nucleo-ripiego-calcolato-42.macho.run"
        eseguibile_ripiego_calcolato.write_bytes(macho_ripiego_calcolato); eseguibile_ripiego_calcolato.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_ripiego_calcolato)], check=True, capture_output=True)
        uscita_ripiego_calcolato = subprocess.run([str(eseguibile_ripiego_calcolato)], check=False).returncode
        if uscita_ripiego_calcolato != 42: raise AssertionError(f"uscita nativa {uscita_ripiego_calcolato}, attesa 42")
        print("OK  ripiego calcolato interprocedurale → ABI X0/X1/X2/X3 → Mach-O: uscita 42")
        eseguibile_ripiego_locale_calcolato = build / "nucleo-ripiego-locale-calcolato-42.macho.run"
        eseguibile_ripiego_locale_calcolato.write_bytes(macho_ripiego_locale_calcolato); eseguibile_ripiego_locale_calcolato.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_ripiego_locale_calcolato)], check=True, capture_output=True)
        uscita_ripiego_locale_calcolato = subprocess.run([str(eseguibile_ripiego_locale_calcolato)], check=False).returncode
        if uscita_ripiego_locale_calcolato != 42: raise AssertionError(f"uscita nativa {uscita_ripiego_locale_calcolato}, attesa 42")
        print("OK  ripiego locale calcolato → eliminazione del legame → Mach-O: uscita 42")
        eseguibile_due_legami_ripiego = build / "nucleo-due-legami-ripiego-42.macho.run"
        eseguibile_due_legami_ripiego.write_bytes(macho_due_legami_ripiego); eseguibile_due_legami_ripiego.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_due_legami_ripiego)], check=True, capture_output=True)
        uscita_due_legami_ripiego = subprocess.run([str(eseguibile_due_legami_ripiego)], check=False).returncode
        if uscita_due_legami_ripiego != 42: raise AssertionError(f"uscita nativa {uscita_due_legami_ripiego}, attesa 42")
        print("OK  due legami di ripiego → eliminazione dell'alias → Mach-O: uscita 42")
        eseguibile_due_calcoli_ripiego = build / "nucleo-due-calcoli-ripiego-42.macho.run"
        eseguibile_due_calcoli_ripiego.write_bytes(macho_due_calcoli_ripiego); eseguibile_due_calcoli_ripiego.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_due_calcoli_ripiego)], check=True, capture_output=True)
        uscita_due_calcoli_ripiego = subprocess.run([str(eseguibile_due_calcoli_ripiego)], check=False).returncode
        if uscita_due_calcoli_ripiego != 42: raise AssertionError(f"uscita nativa {uscita_due_calcoli_ripiego}, attesa 42")
        print("OK  due calcoli di ripiego → dipendenza locale reale → Mach-O: uscita 42")
        eseguibile_riuso_locale_ripiego = build / "nucleo-riuso-locale-ripiego-42.macho.run"
        eseguibile_riuso_locale_ripiego.write_bytes(macho_riuso_locale_ripiego); eseguibile_riuso_locale_ripiego.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_riuso_locale_ripiego)], check=True, capture_output=True)
        uscita_riuso_locale_ripiego = subprocess.run([str(eseguibile_riuso_locale_ripiego)], check=False).returncode
        if uscita_riuso_locale_ripiego != 42: raise AssertionError(f"uscita nativa {uscita_riuso_locale_ripiego}, attesa 42")
        print("OK  riuso locale nel ripiego → due consumatori reali → Mach-O: uscita 42")
        eseguibile_blocchi_dominati = build / "nucleo-riuso-locale-blocchi-dominati-42.macho.run"
        eseguibile_blocchi_dominati.write_bytes(macho_blocchi_dominati); eseguibile_blocchi_dominati.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_blocchi_dominati)], check=True, capture_output=True)
        uscita_blocchi_dominati = subprocess.run([str(eseguibile_blocchi_dominati)], check=False).returncode
        if uscita_blocchi_dominati != 42: raise AssertionError(f"uscita nativa {uscita_blocchi_dominati}, attesa 42")
        print("OK  riuso locale attraverso blocchi dominati → Mach-O: uscita 42")
        eseguibile_unione_post_ramo = build / "nucleo-unione-locale-post-ramo-42.macho.run"
        eseguibile_unione_post_ramo.write_bytes(macho_unione_post_ramo); eseguibile_unione_post_ramo.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_unione_post_ramo)], check=True, capture_output=True)
        uscita_unione_post_ramo = subprocess.run([str(eseguibile_unione_post_ramo)], check=False).returncode
        if uscita_unione_post_ramo != 42: raise AssertionError(f"uscita nativa {uscita_unione_post_ramo}, attesa 42")
        print("OK  unione locale post-ramo → consumo successivo → Mach-O: uscita 42")
        eseguibile_riuso_post_unione = build / "nucleo-riuso-locale-continuazione-unione-42.macho.run"
        eseguibile_riuso_post_unione.write_bytes(macho_riuso_post_unione); eseguibile_riuso_post_unione.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_riuso_post_unione)], check=True, capture_output=True)
        uscita_riuso_post_unione = subprocess.run([str(eseguibile_riuso_post_unione)], check=False).returncode
        if uscita_riuso_post_unione != 42: raise AssertionError(f"uscita nativa {uscita_riuso_post_unione}, attesa 42")
        print("OK  riuso locale nella continuazione dell'unione → Mach-O: uscita 42")
        eseguibile_due_componenti = build / "nucleo-due-componenti-unione-42.macho.run"
        eseguibile_due_componenti.write_bytes(macho_due_componenti); eseguibile_due_componenti.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_due_componenti)], check=True, capture_output=True)
        uscita_due_componenti = subprocess.run([str(eseguibile_due_componenti)], check=False).returncode
        if uscita_due_componenti != 42: raise AssertionError(f"uscita nativa {uscita_due_componenti}, attesa 42")
        print("OK  due componenti nella stessa unione → Mach-O: uscita 42")
        for atteso, immagine in (
            (42, macho_risultato_composto_unione),
            *sorted(macho_varianti_risultato_composto_unione.items()),
        ):
            eseguibile_risultato_composto_unione = (
                build / f"nucleo-risultato-composto-unione-{atteso}.macho.run"
            )
            eseguibile_risultato_composto_unione.write_bytes(immagine)
            eseguibile_risultato_composto_unione.chmod(0o755)
            subprocess.run(
                [
                    "codesign", "-s", "-", "--force",
                    str(eseguibile_risultato_composto_unione),
                ],
                check=True,
                capture_output=True,
            )
            uscita_risultato_composto_unione = subprocess.run(
                [str(eseguibile_risultato_composto_unione)], check=False
            ).returncode
            if uscita_risultato_composto_unione != atteso:
                raise AssertionError(
                    f"uscita nativa {uscita_risultato_composto_unione}, attesa {atteso}"
                )
        print("OK  risultato composto attraverso l'unione → Mach-O: uscite 42/24/30")
        for atteso, immagine in (
            (42, macho_due_risultati_locali),
            *macho_varianti_due_risultati_locali.items(),
        ):
            eseguibile_due_risultati_locali = (
                build / f"nucleo-due-risultati-locali-{atteso}.macho.run"
            )
            eseguibile_due_risultati_locali.write_bytes(immagine)
            eseguibile_due_risultati_locali.chmod(0o755)
            subprocess.run(
                [
                    "codesign", "-s", "-", "--force",
                    str(eseguibile_due_risultati_locali),
                ],
                check=True,
                capture_output=True,
            )
            uscita_due_risultati_locali = subprocess.run(
                [str(eseguibile_due_risultati_locali)], check=False
            ).returncode
            if uscita_due_risultati_locali != atteso:
                raise AssertionError(
                    f"uscita nativa {uscita_due_risultati_locali}, attesa {atteso}"
                )
        print("OK  due risultati locali composti → Mach-O: uscite 42/30/24")
        for atteso, immagine in (
            (42, macho_inoltro_due_risultati),
            *macho_varianti_inoltro_due_risultati.items(),
        ):
            eseguibile_inoltro_due_risultati = (
                build / f"nucleo-inoltro-due-risultati-{atteso}.macho.run"
            )
            eseguibile_inoltro_due_risultati.write_bytes(immagine)
            eseguibile_inoltro_due_risultati.chmod(0o755)
            subprocess.run(
                [
                    "codesign", "-s", "-", "--force",
                    str(eseguibile_inoltro_due_risultati),
                ],
                check=True,
                capture_output=True,
            )
            uscita_inoltro_due_risultati = subprocess.run(
                [str(eseguibile_inoltro_due_risultati)], check=False
            ).returncode
            if uscita_inoltro_due_risultati != atteso:
                raise AssertionError(
                    f"uscita nativa {uscita_inoltro_due_risultati}, attesa {atteso}"
                )
        print("OK  inoltro di due risultati composti → Mach-O: uscite 42/30/24")
        for atteso, immagine in (
            (42, macho_ripiego_inoltro),
            *macho_varianti_ripiego_inoltro.items(),
        ):
            eseguibile_ripiego_inoltro = (
                build / f"nucleo-ripiego-inoltro-due-risultati-{atteso}.macho.run"
            )
            eseguibile_ripiego_inoltro.write_bytes(immagine)
            eseguibile_ripiego_inoltro.chmod(0o755)
            subprocess.run(
                ["codesign", "-s", "-", "--force", str(eseguibile_ripiego_inoltro)],
                check=True, capture_output=True,
            )
            uscita_ripiego_inoltro = subprocess.run(
                [str(eseguibile_ripiego_inoltro)], check=False
            ).returncode
            if uscita_ripiego_inoltro != atteso:
                raise AssertionError(
                    f"uscita nativa {uscita_ripiego_inoltro}, attesa {atteso}"
                )
        print("OK  ripiego scalare con due risultati → Mach-O: uscite 42/30/24/37")
        for atteso, immagine in (
            (42, macho_verifiche_parametriche),
            *macho_varianti_verifiche_parametriche.items(),
        ):
            eseguibile_verifiche = (
                build / f"nucleo-verifiche-parametriche-{atteso}.macho.run"
            )
            eseguibile_verifiche.write_bytes(immagine)
            eseguibile_verifiche.chmod(0o755)
            subprocess.run(
                ["codesign", "-s", "-", "--force", str(eseguibile_verifiche)],
                check=True, capture_output=True,
            )
            uscita_verifiche = subprocess.run(
                [str(eseguibile_verifiche)], check=False
            ).returncode
            if uscita_verifiche != atteso:
                raise AssertionError(
                    f"uscita nativa {uscita_verifiche}, attesa {atteso}"
                )
        print("OK  verifiche parametriche → unioni composte → Mach-O: uscite 42/30/24/37")
        for atteso, immagine in (
            (42, macho_verifiche_fase),
            *macho_varianti_verifiche_fase.items(),
        ):
            eseguibile_verifiche_fase = (
                build / f"nucleo-verifiche-fase-{atteso}.macho.run"
            )
            eseguibile_verifiche_fase.write_bytes(immagine)
            eseguibile_verifiche_fase.chmod(0o755)
            subprocess.run(
                [
                    "codesign", "-s", "-", "--force",
                    str(eseguibile_verifiche_fase),
                ],
                check=True, capture_output=True,
            )
            uscita_verifiche_fase = subprocess.run(
                [str(eseguibile_verifiche_fase)], check=False
            ).returncode
            if uscita_verifiche_fase != atteso:
                raise AssertionError(
                    f"uscita nativa {uscita_verifiche_fase}, attesa {atteso}"
                )
        print("OK  verifiche di fase atteso/osservato → Mach-O: uscite 42/30/24/37")
        for atteso, immagine in (
            (42, macho_osservazioni_fase),
            *macho_varianti_osservazioni_fase.items(),
        ):
            eseguibile_osservazioni_fase = (
                build / f"nucleo-osservazioni-fase-{atteso}.macho.run"
            )
            eseguibile_osservazioni_fase.write_bytes(immagine)
            eseguibile_osservazioni_fase.chmod(0o755)
            subprocess.run(
                [
                    "codesign", "-s", "-", "--force",
                    str(eseguibile_osservazioni_fase),
                ],
                check=True, capture_output=True,
            )
            uscita_osservazioni_fase = subprocess.run(
                [str(eseguibile_osservazioni_fase)], check=False
            ).returncode
            if uscita_osservazioni_fase != atteso:
                raise AssertionError(
                    f"uscita nativa {uscita_osservazioni_fase}, attesa {atteso}"
                )
        print("OK  osservazioni di fase calcolate → Mach-O: uscite 42/30/24/37")
        eseguibile_coppia = build / "nucleo-prodotto-binario-42.macho.run"
        eseguibile_coppia.write_bytes(macho_coppia); eseguibile_coppia.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_coppia)], check=True, capture_output=True)
        uscita_coppia = subprocess.run([str(eseguibile_coppia)], check=False).returncode
        if uscita_coppia != 42: raise AssertionError(f"uscita nativa {uscita_coppia}, attesa 42")
        print("OK  prodotto binario RI → due proiezioni → Mach-O: uscita 42")
        eseguibile_somma = build / "nucleo-somma-binaria-42.macho.run"
        eseguibile_somma.write_bytes(macho_somma); eseguibile_somma.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile_somma)], check=True, capture_output=True)
        uscita_somma = subprocess.run([str(eseguibile_somma)], check=False).returncode
        if uscita_somma != 42: raise AssertionError(f"uscita nativa {uscita_somma}, attesa 42")
        print("OK  somma binaria RI → analisi totale → Mach-O: uscita 42")
    print(f"OK  TALE-0 centrale {len(serializza(semantica))} byte; RI generale {len(serializza(ri))} byte")
    print(f"OK  RIG1 binaria {len(rig1)} byte; round-trip canonico e 4 ingressi ostili rifiutati")
    print(f"OK  vettore compatto per valore → 42: RIG1 {len(rig1_passaggio_compatto)} byte, TALO {len(talo_passaggio_compatto)} byte, 5 RI ostili rifiutate")
    print(f"OK  vettore posseduto nel frame → 42: RIG1 {len(rig1_memoria_posseduta)} byte, TALO {len(talo_memoria_posseduta)} byte, 5 RI ostili rifiutate")
    print(f"OK  iterazione finita → 42/21: RIG1 {len(rig1_iterazione)} byte, TALO {len(talo_iterazione)} byte, quattro RI ostili rifiutate")
    print(f"OK  fattoriale(5) → 120: RIG1 {len(rig1_prodotto)} byte con prodotto reale")
    print(f"OK  selezione con unione → 42: RIG1 {len(rig1_unione)} byte con parametro di blocco")
    print(f"OK  coppia sorgente → prodotto binario: RIG1 {len(rig1_prodotto_sorgente)} byte, TALO {len(talo_prodotto_sorgente)} byte")
    print(f"OK  prodotto nominato → 42: RIG1 {len(rig1_prodotto_nominato)} byte, TALO {len(talo_prodotto_nominato)} byte")
    print(f"OK  prodotto riusato → 42: RIG1 {len(rig1_prodotto_riusato)} byte, TALO {len(talo_prodotto_riusato)} byte")
    print(f"OK  prodotto calcolato → 42: RIG1 {len(rig1_prodotto_calcolato)} byte, TALO {len(talo_prodotto_calcolato)} byte")
    print(f"OK  prodotto con legame → 42: RIG1 {len(rig1_prodotto_con_legame)} byte, TALO {len(talo_prodotto_con_legame)} byte")
    print(f"OK  prodotto con due legami → 42: RIG1 {len(rig1_prodotto_con_due_legami)} byte, TALO {len(talo_prodotto_con_due_legami)} byte")
    print(f"OK  prodotto con parametro → 42: RIG1 {len(rig1_prodotto_con_parametro)} byte, TALO {len(talo_prodotto_con_parametro)} byte")
    print(f"OK  prodotto con due parametri → 42: RIG1 {len(rig1_prodotto_con_due_parametri)} byte, TALO {len(talo_prodotto_con_due_parametri)} byte")
    print(f"OK  prodotto composto → 42: RIG1 {len(rig1_prodotto_composto)} byte, TALO {len(talo_prodotto_composto)} byte")
    print(f"OK  prodotto composto nominato → 42: RIG1 {len(rig1_prodotto_composto_nominato)} byte, TALO {len(talo_prodotto_composto_nominato)} byte")
    print(f"OK  due risultati calcolati → 42: RIG1 {len(rig1_due_risultati_calcolati)} byte, TALO {len(talo_due_risultati_calcolati)} byte")
    print(f"OK  due risultati calcolati nominati → 42: RIG1 {len(rig1_due_risultati_calcolati_nominati)} byte, TALO {len(talo_due_risultati_calcolati_nominati)} byte")
    print(f"OK  due produttori distinti → 42: RIG1 {len(rig1_due_produttori_distinti)} byte, TALO {len(talo_due_produttori_distinti)} byte")
    print(f"OK  riuso interprocedurale → 42: RIG1 {len(rig1_riuso_risultato)} byte, TALO {len(talo_riuso_risultato)} byte")
    print(f"OK  ricomposizione consumatori → 42: RIG1 {len(rig1_ricomposizione)} byte, TALO {len(talo_ricomposizione)} byte")
    print(f"OK  ventaglio condizionale → 42: RIG1 {len(rig1_ventaglio_condizionale)} byte, TALO {len(talo_ventaglio_condizionale)} byte")
    print(f"OK  risultato d'errore → 42/24: RIG1 {len(rig1_risultato)} byte, TALO {len(talo_risultato)} byte")
    print(f"OK  risultato locale → 42/24: RIG1 {len(rig1_risultato_locale)} byte, TALO {len(talo_risultato_locale)} byte")
    print(f"OK  parametro risultato → 42/24: RIG1 {len(rig1_parametro_risultato)} byte, TALO {len(talo_parametro_risultato)} byte")
    print(f"OK  ripiego parametro → 42/24/37: RIG1 {len(rig1_ripiego_parametro)} byte, TALO {len(talo_ripiego_parametro)} byte")
    print(f"OK  ripiego calcolato → 42/24/37: RIG1 {len(rig1_ripiego_calcolato)} byte, TALO {len(talo_ripiego_calcolato)} byte")
    print(f"OK  ripiego locale calcolato → 42/24/37: RIG1 {len(rig1_ripiego_locale_calcolato)} byte, TALO {len(talo_ripiego_locale_calcolato)} byte")
    print(f"OK  due legami di ripiego → 42/24/37: RIG1 {len(rig1_due_legami_ripiego)} byte, TALO {len(talo_due_legami_ripiego)} byte")
    print(f"OK  due calcoli di ripiego → 42/24/37: RIG1 {len(rig1_due_calcoli_ripiego)} byte, TALO {len(talo_due_calcoli_ripiego)} byte")
    print(f"OK  riuso locale nel ripiego → 42/24/37: RIG1 {len(rig1_riuso_locale_ripiego)} byte, TALO {len(talo_riuso_locale_ripiego)} byte")
    print(f"OK  riuso locale attraverso blocchi dominati → 42/24/37: RIG1 {len(rig1_blocchi_dominati)} byte, TALO {len(talo_blocchi_dominati)} byte")
    print(f"OK  unione locale post-ramo → 42/24/40: RIG1 {len(rig1_unione_post_ramo)} byte, TALO {len(talo_unione_post_ramo)} byte")
    print(f"OK  riuso locale nella continuazione dell'unione → 42/24/70: RIG1 {len(rig1_riuso_post_unione)} byte, TALO {len(talo_riuso_post_unione)} byte")
    print(f"OK  due componenti nella stessa unione → 42/24/30: RIG1 {len(rig1_due_componenti)} byte, TALO {len(talo_due_componenti)} byte")
    print(f"OK  risultato composto attraverso l'unione → 42/24/30: RIG1 {len(rig1_risultato_composto_unione)} byte, TALO {len(talo_risultato_composto_unione)} byte")
    print(f"OK  due risultati locali composti → 42/30/24: RIG1 {len(rig1_due_risultati_locali)} byte, TALO {len(talo_due_risultati_locali)} byte")
    print(f"OK  inoltro di due risultati composti → 42/30/24: RIG1 {len(rig1_inoltro_due_risultati)} byte, TALO {len(talo_inoltro_due_risultati)} byte")
    print(f"OK  ripiego scalare con due risultati → 42/30/24/37: RIG1 {len(rig1_ripiego_inoltro)} byte, TALO {len(talo_ripiego_inoltro)} byte")
    print(f"OK  verifiche parametriche inoltrate → 42/30/24/37: RIG1 {len(rig1_verifiche_parametriche)} byte, TALO {len(talo_verifiche_parametriche)} byte")
    print(f"OK  verifiche di fase atteso/osservato → 42/30/24/37: RIG1 {len(rig1_verifiche_fase)} byte, TALO {len(talo_verifiche_fase)} byte")
    print(f"OK  osservazioni di fase calcolate → 42/30/24/37: RIG1 {len(rig1_osservazioni_fase)} byte, TALO {len(talo_osservazioni_fase)} byte")
    print(f"OK  prodotto binario → 42: RIG1 {len(rig1_coppia)} byte, TALO {len(talo_coppia)} byte")
    print(f"OK  somma binaria → 42: RIG1 {len(rig1_somma)} byte, TALO {len(talo_somma)} byte")
    print("OK  8 RI generali storiche più l'iterazione finita, 10 sorgenti composte, 7 unioni, 3 prodotti, 5 prodotti nominati, 3 somme e oltre 190 risultati ostili rifiutati; artefatti deterministici")
    print("verifica-nucleo-semantico-tale OK (oracolo; non prodotto Seed)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

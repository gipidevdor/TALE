#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
# SPDX-License-Identifier: BSD-3-Clause
"""Oracolo del nucleo semantico, TALE-0 centrale e RI generale.

Non è un prodotto della catena ufficiale. Rende osservabile la separazione
TALE → TALE-0 → RI → AArch64 per le funzioni intere pure del primo profilo.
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


def serializza(documento: dict[str, Any]) -> bytes:
    return (json.dumps(documento, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def tale0_centrale(procedure: tuple[Any, ...]) -> dict[str, Any]:
    """Produce significato sorgente risolto, senza blocchi o dettagli macchina."""
    firme = {p.nome: ([x.tipo for x in p.parametri], p.tipo_risultato) for p in procedure}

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
        if isinstance(e, tale.Nome):
            nomi = [p.nome for p in parametri]
            if e.nome not in nomi:
                raise ValueError(f"riferimento non risolto: {e.nome}")
            indice = nomi.index(e.nome)
            return {"forma": "riferimento", "tipo": parametri[indice].tipo, "categoria": "parametro", "indice": indice}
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
                "quando_vero": espressione(e.valore_vero, parametri, prodotti_locali, prodotti_condivisi),
                "quando_falso": espressione(e.valore_falso, parametri, prodotti_locali, prodotti_condivisi),
                "tipo": "Intero",
            }
        if isinstance(e, tale.Elemento) and (
            isinstance(e.struttura, tale.Coppia)
            or (
                isinstance(e.struttura, tale.Nome)
                and e.struttura.nome in prodotti_locali
            )
        ):
            if not isinstance(e.indice, tale.Letterale) or e.indice.valore not in (0, 1):
                raise ValueError("il prodotto centrale richiede un indice letterale 0 o 1")
            if not isinstance(e.ripiego, tale.Letterale):
                raise ValueError("il prodotto centrale richiede un ripiego letterale")
            struttura = (
                e.struttura
                if isinstance(e.struttura, tale.Coppia)
                else prodotti_locali[e.struttura.nome]
            )
            if isinstance(e.struttura, tale.Nome) and e.struttura.nome in prodotti_condivisi:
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
        if isinstance(e, tale.Chiamata):
            return {
                "forma": "applicazione",
                "dichiarazione": e.nome,
                "firma": {"parametri": firme[e.nome][0], "risultato": firme[e.nome][1]},
                "argomenti": [
                    espressione(a, parametri, prodotti_locali, prodotti_condivisi) for a in e.argomenti
                ],
                "tipo": firme[e.nome][1],
            }
        raise ValueError(f"forma fuori dal nucleo: {type(e).__name__}")

    dichiarazioni: list[dict[str, Any]] = []
    for proc in procedure:
        prodotti_locali: dict[str, Any] = {}
        prodotti_condivisi: set[str] = set()
        if proc.locali:
            if (
                len(proc.locali) != 1
                or proc.locali[0].tipo != "Vettore"
                or not isinstance(proc.locali[0].inizializzatore, tale.Vettore)
                or len(proc.locali[0].inizializzatore.elementi) != 2
            ):
                raise ValueError("il nucleo ammette un solo prodotto locale binario")
            prodotti_locali[proc.locali[0].nome] = proc.locali[0].inizializzatore
            nome_locale = proc.locali[0].nome
            if accesso_locale(proc.corpo, nome_locale):
                pass
            elif (
                isinstance(proc.corpo, tale.Somma)
                and accesso_locale(proc.corpo.sinistro, nome_locale)
                and accesso_locale(proc.corpo.destro, nome_locale)
                and {proc.corpo.sinistro.indice.valore, proc.corpo.destro.indice.valore} == {0, 1}
            ):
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
                "tipo": proc.tipo_risultato,
            }
        else:
            assert proc.corpo is not None
            corpo = espressione(proc.corpo, proc.parametri, prodotti_locali, prodotti_condivisi)
            if prodotti_condivisi:
                inizializzatore = proc.locali[0].inizializzatore
                corpo = {
                    "forma": "legame", "tipo": proc.tipo_risultato, "indice": 0,
                    "inizializzatore": {
                        "forma": "prodotto", "tipo": "Prodotto[Intero,Intero]",
                        "componenti": [
                            espressione(inizializzatore.elementi[0], proc.parametri, prodotti_locali, set()),
                            espressione(inizializzatore.elementi[1], proc.parametri, prodotti_locali, set()),
                        ],
                    },
                    "corpo": corpo,
                }
        dichiarazioni.append({
            "forma": proc.categoria,
            "nome": proc.nome,
            "parametri": [{"nome": p.nome, "tipo": p.tipo} for p in proc.parametri],
            "risultato": proc.tipo_risultato,
            "effetti": [],
            "corpo": corpo,
        })
    return {"formato": "TALE-0-semantica-v1", "modulo": {"dichiarazioni": dichiarazioni}}


@dataclass
class CostruttoreRI:
    proc: Any
    prossimo: int = 0
    prodotti_locali: dict[str, Any] | None = None

    def nuovo(self) -> str:
        nome = f"%{self.prossimo}"
        self.prossimo += 1
        return nome

    def blocco(self, nome: str, radice: Any, terminale: dict[str, Any] | None = None) -> dict[str, Any]:
        istruzioni: list[dict[str, Any]] = []
        parametri: dict[str, str] = {}
        prodotti: dict[str, str] = {}

        def emetti(e: Any) -> str:
            if isinstance(e, tale.Letterale):
                destinazione = self.nuovo()
                istruzioni.append({"operazione": "costante", "destinazione": destinazione, "tipo": "Intero", "valore": e.valore})
                return destinazione
            if isinstance(e, tale.Nome):
                if e.nome not in parametri:
                    indice = [p.nome for p in self.proc.parametri].index(e.nome)
                    destinazione = self.nuovo()
                    istruzioni.append({"operazione": "parametro", "destinazione": destinazione, "tipo": self.proc.parametri[indice].tipo, "indice": indice})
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
            if isinstance(e, tale.Elemento) and (
                isinstance(e.struttura, tale.Coppia)
                or (
                    isinstance(e.struttura, tale.Nome)
                    and self.prodotti_locali is not None
                    and e.struttura.nome in self.prodotti_locali
                )
            ):
                if not isinstance(e.indice, tale.Letterale) or e.indice.valore not in (0, 1):
                    raise ValueError("il prodotto RIG1 richiede un indice letterale 0 o 1")
                if not isinstance(e.ripiego, tale.Letterale):
                    raise ValueError("il prodotto RIG1 richiede un ripiego letterale")
                struttura = (
                    e.struttura
                    if isinstance(e.struttura, tale.Coppia)
                    else self.prodotti_locali[e.struttura.nome]
                )
                nome_locale = e.struttura.nome if isinstance(e.struttura, tale.Nome) else None
                prodotto = prodotti.get(nome_locale) if nome_locale is not None else None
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
            if isinstance(e, tale.Chiamata):
                argomenti = [emetti(a) for a in e.argomenti]
                destinazione = self.nuovo()
                istruzioni.append({"operazione": "chiama", "destinazione": destinazione, "tipo": "Intero", "procedura": e.nome, "argomenti": argomenti})
                return destinazione
            raise ValueError(f"forma non abbassabile: {type(e).__name__}")

        valore = emetti(radice)
        if terminale is None:
            istruzioni.append({"operazione": "restituisci", "valore": valore})
        else:
            termine = dict(terminale)
            if termine["operazione"] == "salta_se":
                termine["condizione"] = valore
            elif termine["operazione"] == "salta_con":
                termine["argomenti"] = [valore]
            else:
                raise ValueError("terminale parametrico sconosciuto")
            istruzioni.append(termine)
        return {"nome": nome, "istruzioni": istruzioni}


def abbassa_ri(procedure: tuple[Any, ...]) -> dict[str, Any]:
    risultato: list[dict[str, Any]] = []
    for proc in procedure:
        if isinstance(proc.corpo, tale.Iterazione):
            raise ValueError("costrutto fuori dalla RI generale iniziale")
        prodotti_locali: dict[str, Any] = {}
        if proc.locali:
            if (
                len(proc.locali) != 1
                or proc.locali[0].tipo != "Vettore"
                or not isinstance(proc.locali[0].inizializzatore, tale.Vettore)
                or len(proc.locali[0].inizializzatore.elementi) != 2
            ):
                raise ValueError("la RI ammette un solo prodotto locale binario")
            prodotti_locali[proc.locali[0].nome] = proc.locali[0].inizializzatore
            nome_locale = proc.locali[0].nome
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
        costruttore = CostruttoreRI(proc, prodotti_locali=prodotti_locali)
        blocchi: list[dict[str, Any]] = []
        if isinstance(proc.corpo, (tale.Controllo, tale.Selezione)):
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
            blocchi.append({"nome": "unione", "istruzioni": [
                {"operazione": "parametro_blocco", "destinazione": parametro_unione, "tipo": "Intero", "indice": 0},
                {"operazione": "restituisci", "valore": parametro_unione},
            ]})
        else:
            assert proc.corpo is not None
            blocchi.append(costruttore.blocco("ingresso", proc.corpo))
        risultato.append({
            "nome": proc.nome,
            "categoria": proc.categoria,
            "parametri": [p.tipo for p in proc.parametri],
            "risultato": proc.tipo_risultato,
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
        if not isinstance(parametri, list) or any(t != "Intero" for t in parametri) or risultato != "Intero":
            fallisci("TALE-E-RI-TIPO-001", f"firma non ammessa: {nome}")
        if proc.get("effetti") != []:
            fallisci("TALE-E-RI-EFFETTO-001", f"effetti nel profilo puro: {nome}")
        if proc.get("categoria") not in ("funzione", "procedura"):
            fallisci("TALE-E-RI-EFFETTO-001", f"categoria fuori profilo: {nome}")
        firme[nome] = (parametri, risultato)
    if "principale" not in firme or firme["principale"][0]:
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
                if istruzione.get("indice") != len(firma) or istruzione.get("tipo") != "Intero":
                    fallisci("TALE-E-RI-BLOCCO-002", "firma di blocco non canonica")
                firma.append("Intero")
            if len(firma) > 1 or (blocco["nome"] == "ingresso" and firma):
                fallisci("TALE-E-RI-BLOCCO-002", "parametri di blocco fuori profilo")
            firme_blocchi[blocco["nome"]] = firma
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
            definiti: dict[str, tuple[str, tuple[Any, ...]]] = {}
            terminale = False
            parametri_blocco_consumati = 0
            for posizione, istruzione in enumerate(istruzioni):
                if terminale:
                    fallisci("TALE-E-RI-FLUSSO-001", "istruzione dopo il terminale")
                operazione = istruzione.get("operazione")
                destinazione = istruzione.get("destinazione")
                tipo = istruzione.get("tipo")
                origine: tuple[Any, ...] = (operazione,)
                if operazione == "parametro_blocco":
                    indice = istruzione.get("indice")
                    if posizione != parametri_blocco_consumati or indice != parametri_blocco_consumati or tipo != "Intero":
                        fallisci("TALE-E-RI-BLOCCO-002", "parametro di blocco fuori posizione")
                    parametri_blocco_consumati += 1
                    origine = (operazione, indice)
                elif operazione == "parametro":
                    indice = istruzione.get("indice")
                    if not isinstance(indice, int) or not 0 <= indice < len(proc["parametri"]) or tipo != proc["parametri"][indice]:
                        fallisci("TALE-E-RI-TIPO-001", "parametro illecito")
                    origine = (operazione, indice)
                elif operazione == "costante":
                    valore = istruzione.get("valore")
                    if tipo != "Intero" or not isinstance(valore, int) or not 0 <= valore <= 65535:
                        fallisci("TALE-E-RI-TIPO-001", "costante illecita")
                    origine = (operazione, valore)
                elif operazione in ("somma", "sottrai", "moltiplica", "confronta_uguale", "forma_prodotto"):
                    operandi = istruzione.get("operandi")
                    if not isinstance(operandi, list) or len(operandi) != 2 or any(o not in definiti or definiti[o][0] != "Intero" for o in operandi):
                        fallisci("TALE-E-RI-USO-001", f"operandi non definiti: {operazione}")
                    atteso = (
                        "Logico" if operazione == "confronta_uguale"
                        else "Prodotto[Intero,Intero]" if operazione == "forma_prodotto"
                        else "Intero"
                    )
                    if tipo != atteso:
                        fallisci("TALE-E-RI-TIPO-001", f"tipo errato: {operazione}")
                    origine = (operazione, *(definiti[o][1] for o in operandi))
                    if operazione == "sottrai":
                        sicura = blocco["nome"] in blocchi_sottrazione_sicura and origine[1:] == (("parametro", 0), ("costante", 1))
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
                    if any(a not in definiti or definiti[a][0] != t for a, t in zip(argomenti, firme[chiamata][0], strict=True)):
                        fallisci("TALE-E-RI-USO-001", "argomento non definito o incompatibile")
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


def codifica_ri_binaria(documento: dict[str, Any]) -> bytes:
    """Codifica canonica RIG1 proposta da PNT-0366 (Bozza)."""
    valida_ri(documento)
    procedure = documento["procedure"]
    indici_procedure = {p["nome"]: i for i, p in enumerate(procedure)}
    record_procedure = bytearray()
    tipi = {"Intero": 1, "Logico": 2, "Prodotto[Intero,Intero]": 3, "Somma[Intero,Intero]": 4}
    operazioni = {
        "parametro": 1, "costante": 2, "somma": 3, "sottrai": 4,
        "confronta_uguale": 5, "chiama": 6, "salta": 7,
        "salta_se": 8, "restituisci": 9, "moltiplica": 10,
        "parametro_blocco": 11, "salta_con": 12,
        "forma_prodotto": 13, "componente_prodotto": 14,
        "inietta_somma": 15, "salta_somma": 16,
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
                elif op in ("somma", "sottrai", "moltiplica", "confronta_uguale", "forma_prodotto"):
                    corpo += struct.pack("<HBHH", _valore_virtuale(istruzione["destinazione"]), tipi[istruzione["tipo"]], *(_valore_virtuale(v) for v in istruzione["operandi"]))
                elif op == "componente_prodotto":
                    corpo += struct.pack("<HBHB", _valore_virtuale(istruzione["destinazione"]), tipi[istruzione["tipo"]], _valore_virtuale(istruzione["operando"]), istruzione["indice"])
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
    def testo(self) -> str: return self.prendi(self.u16()).decode("utf-8")


def decodifica_ri_binaria(dati: bytes) -> dict[str, Any]:
    lettore = _LettoreRIG1(dati)
    if lettore.prendi(4) != b"RIG1":
        raise ValueError("firma RIG1 assente")
    quanti = lettore.u16()
    if lettore.u32() != len(dati) or quanti == 0:
        raise ValueError("dimensione o cardinalità RIG1 illecita")
    tipi = {1: "Intero", 2: "Logico", 3: "Prodotto[Intero,Intero]", 4: "Somma[Intero,Intero]"}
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
                elif op in (3, 4, 5, 10, 13):
                    i = {"operazione": {3: "somma", 4: "sottrai", 5: "confronta_uguale", 10: "moltiplica", 13: "forma_prodotto"}[op], "destinazione": f"%{lettore.u16()}", "tipo": tipi.get(lettore.u8()), "operandi": [f"%{lettore.u16()}", f"%{lettore.u16()}"]}
                elif op == 14:
                    i = {"operazione": "componente_prodotto", "destinazione": f"%{lettore.u16()}", "tipo": tipi.get(lettore.u8()), "operando": f"%{lettore.u16()}", "indice": lettore.u8()}
                elif op == 15:
                    i = {"operazione": "inietta_somma", "destinazione": f"%{lettore.u16()}", "tipo": tipi.get(lettore.u8()), "lato": lettore.u8(), "operando": f"%{lettore.u16()}"}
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


def esegui_ri(documento: dict[str, Any], nome: str, argomenti: tuple[int, ...]) -> int:
    tabella = {p["nome"]: p for p in documento["procedure"]}
    proc = tabella[nome]
    blocchi = {b["nome"]: b for b in proc["blocchi"]}
    corrente = "ingresso"
    argomenti_blocco: tuple[int, ...] = ()
    while True:
        valori: dict[str, int | bool | tuple[int, int]] = {}
        for istruzione in blocchi[corrente]["istruzioni"]:
            op = istruzione["operazione"]
            if op == "parametro_blocco": valori[istruzione["destinazione"]] = argomenti_blocco[istruzione["indice"]]
            elif op == "parametro": valori[istruzione["destinazione"]] = argomenti[istruzione["indice"]]
            elif op == "costante": valori[istruzione["destinazione"]] = istruzione["valore"]
            elif op == "somma": valori[istruzione["destinazione"]] = int(valori[istruzione["operandi"][0]]) + int(valori[istruzione["operandi"][1]])
            elif op == "moltiplica": valori[istruzione["destinazione"]] = int(valori[istruzione["operandi"][0]]) * int(valori[istruzione["operandi"][1]])
            elif op == "sottrai":
                a, b = (int(valori[x]) for x in istruzione["operandi"])
                if a < b: raise RuntimeError("sottopasso RI")
                valori[istruzione["destinazione"]] = a - b
            elif op == "confronta_uguale": valori[istruzione["destinazione"]] = valori[istruzione["operandi"][0]] == valori[istruzione["operandi"][1]]
            elif op == "forma_prodotto": valori[istruzione["destinazione"]] = tuple(int(valori[x]) for x in istruzione["operandi"])
            elif op == "componente_prodotto": valori[istruzione["destinazione"]] = valori[istruzione["operando"]][istruzione["indice"]]  # type: ignore[index]
            elif op == "inietta_somma": valori[istruzione["destinazione"]] = (istruzione["lato"], int(valori[istruzione["operando"]]))
            elif op == "chiama": valori[istruzione["destinazione"]] = esegui_ri(documento, istruzione["procedura"], tuple(int(valori[x]) for x in istruzione["argomenti"]))
            elif op == "salta_se":
                corrente = istruzione["vero"] if valori[istruzione["condizione"]] else istruzione["falso"]
                break
            elif op == "salta":
                argomenti_blocco = ()
                corrente = istruzione["blocco"]
                break
            elif op == "salta_con":
                argomenti_blocco = tuple(int(valori[x]) for x in istruzione["argomenti"])
                corrente = istruzione["blocco"]
                break
            elif op == "salta_somma":
                lato, contenuto = valori[istruzione["valore"]]  # type: ignore[misc]
                argomenti_blocco = (int(contenuto),)
                corrente = istruzione["sinistra"] if lato == 0 else istruzione["destra"]
                break
            elif op == "restituisci": return int(valori[istruzione["valore"]])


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

    def costruisci(self) -> tuple[bytes, dict[str, int]]:
        self.etichette["_inizio"] = 0
        self.chiamate.append((len(self.codice), "principale")); self.emetti(0x94000000)
        self.emetti(0xD2800030); self.emetti(0xD4001001)
        for proc in self.documento["procedure"]:
            if len(proc["parametri"]) > 8:
                raise RuntimeError("la parte posteriore AArch64 iniziale ammette al massimo otto parametri")
            self.etichette[proc["nome"]] = len(self.codice)
            destinazioni = [i["destinazione"] for b in proc["blocchi"] for i in b["istruzioni"] if "destinazione" in i]
            slot = {nome: indice for indice, nome in enumerate(destinazioni)}
            parametri_blocchi = {
                b["nome"]: [i["destinazione"] for i in b["istruzioni"] if i["operazione"] == "parametro_blocco"]
                for b in proc["blocchi"]
            }
            if len(slot) > 16:
                raise RuntimeError("oltre sedici valori virtuali nel profilo")
            base_parametri = len(slot)
            ha_composto = any(i.get("operazione") in ("forma_prodotto", "inietta_somma") for b in proc["blocchi"] for i in b["istruzioni"])
            if ha_composto and 2 * len(slot) + len(proc["parametri"]) > 15:
                raise RuntimeError("valore composto oltre la portata del frame nel profilo")
            base_componenti = base_parametri + len(proc["parametri"])
            frame = 16 * (len(slot) + len(proc["parametri"]) + (len(slot) if ha_composto else 0))
            self.emetti(0xA9BE7BFD); self.emetti(0xA90153F3); self.emetti(0x910003FD)
            self.emetti(0xAA0003F3)
            if frame: self.emetti(0xD10003FF | (frame << 10))
            for indice in range(len(proc["parametri"])):
                self.salva(indice, base_parametri + indice)
            for blocco in proc["blocchi"]:
                chiave = f"{proc['nome']}:{blocco['nome']}"
                self.etichette[chiave] = len(self.codice)
                for istruzione in blocco["istruzioni"]:
                    op = istruzione["operazione"]
                    if op == "parametro_blocco": pass
                    elif op == "parametro": self.carica(0, base_parametri + istruzione["indice"])
                    elif op == "costante": self.emetti(0xD2800000 | (istruzione["valore"] << 5))
                    elif op in ("somma", "sottrai", "moltiplica", "confronta_uguale"):
                        self.carica(1, slot[istruzione["operandi"][0]])
                        self.carica(0, slot[istruzione["operandi"][1]])
                        if op == "somma": self.emetti(0x8B000020)
                        elif op == "sottrai": self.emetti(0xCB000020)
                        elif op == "moltiplica": self.emetti(0x9B007C20)
                        else: self.emetti(0xEB00003F); self.emetti(0x9A9F17E0)
                    elif op == "forma_prodotto":
                        self.carica(0, slot[istruzione["operandi"][0]])
                        self.salva(0, slot[istruzione["destinazione"]])
                        self.carica(0, slot[istruzione["operandi"][1]])
                        self.salva(0, base_componenti + slot[istruzione["destinazione"]])
                    elif op == "componente_prodotto":
                        origine = slot[istruzione["operando"]]
                        self.carica(0, origine if istruzione["indice"] == 0 else base_componenti + origine)
                    elif op == "inietta_somma":
                        self.emetti(0xD2800000 | (istruzione["lato"] << 5))
                        self.salva(0, slot[istruzione["destinazione"]])
                        self.carica(0, slot[istruzione["operando"]])
                        self.salva(0, base_componenti + slot[istruzione["destinazione"]])
                    elif op == "chiama":
                        if len(istruzione["argomenti"]) > 8:
                            raise RuntimeError("chiamata AArch64 con più di otto argomenti")
                        for indice, argomento in enumerate(istruzione["argomenti"]):
                            self.carica(indice, slot[argomento])
                        self.chiamate.append((len(self.codice), istruzione["procedura"])); self.emetti(0x94000000)
                    elif op == "salta_se":
                        self.carica(0, slot[istruzione["condizione"]]); self.emetti(0xF100001F)
                        self.salti.append((len(self.codice), f"{proc['nome']}:{istruzione['vero']}", "ne")); self.emetti(0x54000001)
                        self.salti.append((len(self.codice), f"{proc['nome']}:{istruzione['falso']}", "b")); self.emetti(0x14000000)
                    elif op == "salta":
                        self.salti.append((len(self.codice), f"{proc['nome']}:{istruzione['blocco']}", "b")); self.emetti(0x14000000)
                    elif op == "salta_con":
                        for argomento, parametro in zip(istruzione["argomenti"], parametri_blocchi[istruzione["blocco"]], strict=True):
                            self.carica(0, slot[argomento]); self.salva(0, slot[parametro])
                        self.salti.append((len(self.codice), f"{proc['nome']}:{istruzione['blocco']}", "b")); self.emetti(0x14000000)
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
                        self.carica(0, slot[istruzione["valore"]]); self.emetti(0x910003BF)
                        self.emetti(0xA94153F3); self.emetti(0xA8C27BFD); self.emetti(0xD65F03C0)
                    if "destinazione" in istruzione and op not in ("parametro_blocco", "forma_prodotto", "inietta_somma"): self.salva(0, slot[istruzione["destinazione"]])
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
    print(f"OK  fattoriale(5) → 120: RIG1 {len(rig1_prodotto)} byte con prodotto reale")
    print(f"OK  selezione con unione → 42: RIG1 {len(rig1_unione)} byte con parametro di blocco")
    print(f"OK  coppia sorgente → prodotto binario: RIG1 {len(rig1_prodotto_sorgente)} byte, TALO {len(talo_prodotto_sorgente)} byte")
    print(f"OK  prodotto nominato → 42: RIG1 {len(rig1_prodotto_nominato)} byte, TALO {len(talo_prodotto_nominato)} byte")
    print(f"OK  prodotto riusato → 42: RIG1 {len(rig1_prodotto_riusato)} byte, TALO {len(talo_prodotto_riusato)} byte")
    print(f"OK  prodotto binario → 42: RIG1 {len(rig1_coppia)} byte, TALO {len(talo_coppia)} byte")
    print(f"OK  somma binaria → 42: RIG1 {len(rig1_somma)} byte, TALO {len(talo_somma)} byte")
    print("OK  7 RI generali, 4 sorgenti composte, 3 unioni, 3 prodotti, 5 prodotti nominati e 3 somme ostili rifiutati; artefatti deterministici")
    print("verifica-nucleo-semantico-tale OK (oracolo; non prodotto Seed)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

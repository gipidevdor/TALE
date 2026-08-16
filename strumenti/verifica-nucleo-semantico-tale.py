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

    def espressione(e: Any, parametri: tuple[Any, ...]) -> dict[str, Any]:
        if isinstance(e, tale.Letterale):
            return {"forma": "letterale", "tipo": "Intero", "valore": e.valore}
        if isinstance(e, tale.Nome):
            nomi = [p.nome for p in parametri]
            if e.nome not in nomi:
                raise ValueError(f"riferimento non risolto: {e.nome}")
            indice = nomi.index(e.nome)
            return {"forma": "riferimento", "tipo": parametri[indice].tipo, "categoria": "parametro", "indice": indice}
        if isinstance(e, (tale.Somma, tale.Sottrazione)):
            return {
                "forma": "operazione",
                "operatore": "somma" if isinstance(e, tale.Somma) else "sottrazione_controllata",
                "tipo": "Intero",
                "operandi": [espressione(e.sinistro, parametri), espressione(e.destro, parametri)],
            }
        if isinstance(e, tale.Selezione):
            return {
                "forma": "alternativa",
                "condizione": {
                    "forma": "uguaglianza",
                    "tipo": "Logico",
                    "operandi": [
                        espressione(e.confronto_sinistro, parametri),
                        espressione(e.confronto_destro, parametri),
                    ],
                },
                "quando_vero": espressione(e.valore_vero, parametri),
                "quando_falso": espressione(e.valore_falso, parametri),
                "tipo": "Intero",
            }
        if isinstance(e, tale.Chiamata):
            return {
                "forma": "applicazione",
                "dichiarazione": e.nome,
                "firma": {"parametri": firme[e.nome][0], "risultato": firme[e.nome][1]},
                "argomenti": [espressione(a, parametri) for a in e.argomenti],
                "tipo": firme[e.nome][1],
            }
        raise ValueError(f"forma fuori dal nucleo: {type(e).__name__}")

    dichiarazioni: list[dict[str, Any]] = []
    for proc in procedure:
        if proc.locali:
            raise ValueError("il nucleo iniziale non ammette legami locali")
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
                        espressione(proc.corpo.confronto_sinistro, proc.parametri),
                        espressione(proc.corpo.confronto_destro, proc.parametri),
                    ],
                },
                "quando_vero": espressione(proc.corpo.ramo_vero.risultato, proc.parametri),
                "quando_falso": espressione(proc.corpo.ramo_falso.risultato, proc.parametri),
                "tipo": proc.tipo_risultato,
            }
        else:
            assert proc.corpo is not None
            corpo = espressione(proc.corpo, proc.parametri)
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

    def nuovo(self) -> str:
        nome = f"%{self.prossimo}"
        self.prossimo += 1
        return nome

    def blocco(self, nome: str, radice: Any, terminale: dict[str, Any] | None = None) -> dict[str, Any]:
        istruzioni: list[dict[str, Any]] = []
        parametri: dict[str, str] = {}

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
            if isinstance(e, (tale.Somma, tale.Sottrazione)):
                sinistro, destro = emetti(e.sinistro), emetti(e.destro)
                destinazione = self.nuovo()
                istruzioni.append({
                    "operazione": "somma" if isinstance(e, tale.Somma) else "sottrai",
                    "destinazione": destinazione,
                    "tipo": "Intero",
                    "operandi": [sinistro, destro],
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
            termine["condizione"] = valore
            istruzioni.append(termine)
        return {"nome": nome, "istruzioni": istruzioni}


def abbassa_ri(procedure: tuple[Any, ...]) -> dict[str, Any]:
    risultato: list[dict[str, Any]] = []
    for proc in procedure:
        if proc.locali or isinstance(proc.corpo, tale.Iterazione):
            raise ValueError("costrutto fuori dalla RI generale iniziale")
        costruttore = CostruttoreRI(proc)
        blocchi: list[dict[str, Any]] = []
        if isinstance(proc.corpo, tale.Controllo):
            if proc.corpo.ramo_vero.locali or proc.corpo.ramo_falso.locali:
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

            sinistro = termine(proc.corpo.confronto_sinistro)
            destro = termine(proc.corpo.confronto_destro)
            condizione = costruttore.nuovo()
            ingresso_istruzioni.append({"operazione": "confronta_uguale", "destinazione": condizione, "tipo": "Logico", "operandi": [sinistro, destro]})
            ingresso_istruzioni.append({"operazione": "salta_se", "condizione": condizione, "vero": "caso_base", "falso": "caso_ricorsivo"})
            blocchi.append({"nome": "ingresso", "istruzioni": ingresso_istruzioni})
            blocchi.append(costruttore.blocco("caso_base", proc.corpo.ramo_vero.risultato))
            blocchi.append(costruttore.blocco("caso_ricorsivo", proc.corpo.ramo_falso.risultato))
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
        if proc.get("categoria") != "funzione":
            fallisci("TALE-E-RI-EFFETTO-001", f"dichiarazione non pura nel profilo: {nome}")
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
            for posizione, istruzione in enumerate(istruzioni):
                if terminale:
                    fallisci("TALE-E-RI-FLUSSO-001", "istruzione dopo il terminale")
                operazione = istruzione.get("operazione")
                destinazione = istruzione.get("destinazione")
                tipo = istruzione.get("tipo")
                origine: tuple[Any, ...] = (operazione,)
                if operazione == "parametro":
                    indice = istruzione.get("indice")
                    if not isinstance(indice, int) or not 0 <= indice < len(proc["parametri"]) or tipo != proc["parametri"][indice]:
                        fallisci("TALE-E-RI-TIPO-001", "parametro illecito")
                    origine = (operazione, indice)
                elif operazione == "costante":
                    valore = istruzione.get("valore")
                    if tipo != "Intero" or not isinstance(valore, int) or not 0 <= valore <= 65535:
                        fallisci("TALE-E-RI-TIPO-001", "costante illecita")
                    origine = (operazione, valore)
                elif operazione in ("somma", "sottrai", "confronta_uguale"):
                    operandi = istruzione.get("operandi")
                    if not isinstance(operandi, list) or len(operandi) != 2 or any(o not in definiti or definiti[o][0] != "Intero" for o in operandi):
                        fallisci("TALE-E-RI-USO-001", f"operandi non definiti: {operazione}")
                    atteso = "Logico" if operazione == "confronta_uguale" else "Intero"
                    if tipo != atteso:
                        fallisci("TALE-E-RI-TIPO-001", f"tipo errato: {operazione}")
                    origine = (operazione, *(definiti[o][1] for o in operandi))
                    if operazione == "sottrai":
                        sicura = blocco["nome"] in blocchi_sottrazione_sicura and origine[1:] == (("parametro", 0), ("costante", 1))
                        if not sicura:
                            fallisci("TALE-E-RI-SOTTRAZIONE-001", "sottrazione non provata")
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
                    if condizione not in definiti or definiti[condizione][0] != "Logico" or any(d not in successori for d in destinazioni):
                        fallisci("TALE-E-RI-FLUSSO-001", "salto condizionato illecito")
                    successori[blocco["nome"]] = destinazioni
                    terminale = True
                elif operazione == "salta":
                    bersaglio = istruzione.get("blocco")
                    if bersaglio not in successori:
                        fallisci("TALE-E-RI-FLUSSO-001", "salto illecito")
                    successori[blocco["nome"]] = [bersaglio]
                    terminale = True
                elif operazione == "restituisci":
                    valore = istruzione.get("valore")
                    if valore not in definiti or definiti[valore][0] != proc["risultato"]:
                        fallisci("TALE-E-RI-USO-001", "restituzione non definita o incompatibile")
                    terminale = True
                else:
                    fallisci("TALE-E-RI-OPERAZIONE-001", f"operazione sconosciuta: {operazione}")
                if not terminale:
                    if not isinstance(destinazione, str) or destinazione in definiti:
                        fallisci("TALE-E-RI-NOME-001", "valore virtuale assente o duplicato")
                    definiti[destinazione] = (tipo, origine)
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


def esegui_ri(documento: dict[str, Any], nome: str, argomenti: tuple[int, ...]) -> int:
    tabella = {p["nome"]: p for p in documento["procedure"]}
    proc = tabella[nome]
    blocchi = {b["nome"]: b for b in proc["blocchi"]}
    corrente = "ingresso"
    while True:
        valori: dict[str, int | bool] = {}
        for istruzione in blocchi[corrente]["istruzioni"]:
            op = istruzione["operazione"]
            if op == "parametro": valori[istruzione["destinazione"]] = argomenti[istruzione["indice"]]
            elif op == "costante": valori[istruzione["destinazione"]] = istruzione["valore"]
            elif op == "somma": valori[istruzione["destinazione"]] = int(valori[istruzione["operandi"][0]]) + int(valori[istruzione["operandi"][1]])
            elif op == "sottrai":
                a, b = (int(valori[x]) for x in istruzione["operandi"])
                if a < b: raise RuntimeError("sottopasso RI")
                valori[istruzione["destinazione"]] = a - b
            elif op == "confronta_uguale": valori[istruzione["destinazione"]] = valori[istruzione["operandi"][0]] == valori[istruzione["operandi"][1]]
            elif op == "chiama": valori[istruzione["destinazione"]] = esegui_ri(documento, istruzione["procedura"], tuple(int(valori[x]) for x in istruzione["argomenti"]))
            elif op == "salta_se":
                corrente = istruzione["vero"] if valori[istruzione["condizione"]] else istruzione["falso"]
                break
            elif op == "salta":
                corrente = istruzione["blocco"]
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
            if len(slot) > 16:
                raise RuntimeError("oltre sedici valori virtuali nel profilo")
            base_parametri = len(slot)
            frame = 16 * (len(slot) + len(proc["parametri"]))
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
                    if op == "parametro": self.carica(0, base_parametri + istruzione["indice"])
                    elif op == "costante": self.emetti(0xD2800000 | (istruzione["valore"] << 5))
                    elif op in ("somma", "sottrai", "confronta_uguale"):
                        self.carica(1, slot[istruzione["operandi"][0]])
                        self.carica(0, slot[istruzione["operandi"][1]])
                        if op == "somma": self.emetti(0x8B000020)
                        elif op == "sottrai": self.emetti(0xCB000020)
                        else: self.emetti(0xEB00003F); self.emetti(0x9A9F17E0)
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
                    elif op == "restituisci":
                        self.carica(0, slot[istruzione["valore"]]); self.emetti(0x910003BF)
                        self.emetti(0xA94153F3); self.emetti(0xA8C27BFD); self.emetti(0xD65F03C0)
                    if "destinazione" in istruzione: self.salva(0, slot[istruzione["destinazione"]])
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
    if esegui_ri(ri, "principale", ()) != 55:
        raise AssertionError("la RI non calcola fibonacci(10) = 55")
    prova_negativi(ri)
    codice, simboli = A64DaRI(ri).costruisci()
    talo = tale.crea_talo(codice, simboli)
    validatore = carica("talo_nucleo_semantico", ROOT / "strumenti" / "verifica-talo.py")
    if not validatore.valida_talo(talo).ok:
        raise AssertionError("TALO prodotto dalla RI non valido")
    parole = [int.from_bytes(codice[i:i + 4], "little") for i in range(0, len(codice), 4)]
    if 0xCB000020 not in parole or not any((p & 0xFC000000) == 0x94000000 and p & 0x02000000 for p in parole):
        raise AssertionError("SUB o chiamata all'indietro assente")
    macho = tale.crea_macho(codice)
    if serializza(semantica) != serializza(tale0_centrale(procedure)) or serializza(ri) != serializza(abbassa_ri(procedure)):
        raise AssertionError("confine non deterministico")
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    (build / "nucleo-fibonacci-55.tale0.json").write_bytes(serializza(semantica))
    (build / "nucleo-fibonacci-55.rig1.json").write_bytes(serializza(ri))
    (build / "nucleo-fibonacci-55.codice.bin").write_bytes(codice)
    (build / "nucleo-fibonacci-55.talo").write_bytes(talo)
    pre = build / "nucleo-fibonacci-55.macho.pre"
    pre.write_bytes(macho); pre.chmod(0o755)
    if opzioni.run:
        eseguibile = build / "nucleo-fibonacci-55.macho.run"
        eseguibile.write_bytes(macho); eseguibile.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile)], check=True, capture_output=True)
        uscita = subprocess.run([str(eseguibile)], check=False).returncode
        if uscita != 55: raise AssertionError(f"uscita nativa {uscita}, attesa 55")
        print("OK  TALE → TALE-0 → RI → AArch64 → TALO → Mach-O: uscita 55")
    print(f"OK  TALE-0 centrale {len(serializza(semantica))} byte; RI generale {len(serializza(ri))} byte")
    print("OK  5 RI ostili rifiutate; artefatti deterministici")
    print("verifica-nucleo-semantico-tale OK (oracolo; non prodotto Seed)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

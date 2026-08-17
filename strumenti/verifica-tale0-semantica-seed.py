#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Verifica T0Z1 prodotta dal componente TALE-Seed (PNT-0365/0372…0375 Bozze)."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "src" / "seed" / "talec-funzioni-frontend.seed"
INTERPRETE = ROOT / "strumenti" / "seed-interprete.py"
SEMANTICA = ROOT / "strumenti" / "verifica-nucleo-semantico-tale.py"
VETTORI = ROOT / "docs" / "normativa" / "vettori" / "funzioni"
VETTORI_SELEZIONE = ROOT / "docs" / "normativa" / "vettori" / "selezione"
VETTORI_DATI = ROOT / "docs" / "normativa" / "vettori" / "dati"
VETTORI_AGGREGATI = ROOT / "docs" / "normativa" / "vettori" / "aggregati"


def carica(nome: str, percorso: Path):
    specifica = importlib.util.spec_from_file_location(nome, percorso)
    assert specifica and specifica.loader
    modulo = importlib.util.module_from_spec(specifica)
    sys.modules[nome] = modulo
    specifica.loader.exec_module(modulo)
    return modulo


def u16(dati: bytes, posizione: int) -> int:
    if posizione + 2 > len(dati):
        raise ValueError("u16 troncato")
    return int.from_bytes(dati[posizione:posizione + 2], "little")


def u32(dati: bytes, posizione: int) -> int:
    if posizione + 4 > len(dati):
        raise ValueError("u32 troncato")
    return int.from_bytes(dati[posizione:posizione + 4], "little")


def segmento(dati: bytes, posizione: int, dimensione: int) -> tuple[bytes, int]:
    fine = posizione + dimensione
    if dimensione < 0 or fine > len(dati):
        raise ValueError("segmento oltre il documento")
    return dati[posizione:fine], fine


def tipo(dati: bytes, posizione: int) -> tuple[str, int]:
    tipi = {1: "Intero", 2: "Logico", 3: "Prodotto[Intero,Intero]"}
    if posizione >= len(dati) or dati[posizione] not in tipi:
        raise ValueError("tipo T0Z1 sconosciuto")
    return tipi[dati[posizione]], posizione + 1


def decodifica_espressione(dati: bytes, arita_procedura: int) -> dict[str, Any]:
    def nodo(posizione: int, limite: int, locali: frozenset[int] = frozenset()) -> tuple[dict[str, Any], int]:
        if posizione >= limite:
            raise ValueError("espressione assente")
        etichetta = dati[posizione]
        posizione += 1
        tipo_nodo, posizione = tipo(dati, posizione)
        if etichetta == 10:
            if tipo_nodo != "Intero":
                raise ValueError("tipo del letterale illecito")
            valore = u16(dati, posizione)
            return {"forma": "letterale", "tipo": tipo_nodo, "valore": valore}, posizione + 2
        if etichetta == 11:
            if tipo_nodo != "Intero" or posizione + 2 > limite or dati[posizione] != 1:
                raise ValueError("categoria di riferimento illecita")
            indice = dati[posizione + 1]
            if indice >= arita_procedura:
                raise ValueError("indice parametro fuori firma")
            return {"forma": "riferimento", "tipo": tipo_nodo, "categoria": "parametro", "indice": indice}, posizione + 2
        if etichetta == 19:
            if tipo_nodo != "Prodotto[Intero,Intero]" or posizione + 2 > limite or dati[posizione] != 2:
                raise ValueError("riferimento locale composto illecito")
            indice = dati[posizione + 1]
            if indice not in locali:
                raise ValueError("riferimento locale composto fuori ambito")
            return {"forma": "riferimento", "tipo": tipo_nodo, "categoria": "locale", "indice": indice}, posizione + 2
        if etichetta == 13:
            if tipo_nodo != "Intero" or posizione + 2 > limite or dati[posizione] not in (1, 2, 3) or dati[posizione + 1] != 2:
                raise ValueError("operazione T0Z1 illecita")
            operatore = {1: "somma", 2: "sottrazione_controllata", 3: "prodotto"}[dati[posizione]]
            posizione += 2
            operandi: list[dict[str, Any]] = []
            for _ in range(2):
                dimensione = u32(dati, posizione)
                posizione += 4
                fine = posizione + dimensione
                operando, consumato = nodo(posizione, fine, locali)
                if consumato != fine or fine > limite or operando.get("tipo") != "Intero":
                    raise ValueError("operando non canonico")
                operandi.append(operando)
                posizione = fine
            return {"forma": "operazione", "operatore": operatore, "tipo": tipo_nodo, "operandi": operandi}, posizione
        if etichetta == 14:
            if tipo_nodo != "Logico" or posizione >= limite or dati[posizione] != 2:
                raise ValueError("uguaglianza T0Z1 illecita")
            posizione += 1
            operandi: list[dict[str, Any]] = []
            for _ in range(2):
                dimensione = u32(dati, posizione)
                posizione += 4
                fine = posizione + dimensione
                operando, consumato = nodo(posizione, fine, locali)
                if consumato != fine or fine > limite or operando.get("tipo") != "Intero":
                    raise ValueError("operando di uguaglianza non canonico")
                operandi.append(operando)
                posizione = fine
            return {"forma": "uguaglianza", "tipo": tipo_nodo, "operandi": operandi}, posizione
        if etichetta == 15:
            if tipo_nodo != "Intero":
                raise ValueError("tipo dell'alternativa illecito")
            parti: list[dict[str, Any]] = []
            for _ in range(3):
                dimensione = u32(dati, posizione)
                posizione += 4
                fine = posizione + dimensione
                parte, consumato = nodo(posizione, fine, locali)
                if consumato != fine or fine > limite:
                    raise ValueError("parte di alternativa non canonica")
                parti.append(parte)
                posizione = fine
            if parti[0].get("tipo") != "Logico" or any(p.get("tipo") != tipo_nodo for p in parti[1:]):
                raise ValueError("tipi dell'alternativa incompatibili")
            return {
                "forma": "alternativa", "condizione": parti[0],
                "quando_vero": parti[1], "quando_falso": parti[2], "tipo": tipo_nodo,
            }, posizione
        if etichetta == 16:
            if tipo_nodo != "Prodotto[Intero,Intero]" or posizione >= limite or dati[posizione] != 2:
                raise ValueError("prodotto T0Z1 illecito")
            posizione += 1
            componenti: list[dict[str, Any]] = []
            for _ in range(2):
                dimensione = u32(dati, posizione)
                posizione += 4
                fine = posizione + dimensione
                componente, consumato = nodo(posizione, fine, locali)
                if consumato != fine or fine > limite or componente.get("tipo") != "Intero":
                    raise ValueError("componente di prodotto non canonica")
                componenti.append(componente)
                posizione = fine
            return {"forma": "prodotto", "tipo": tipo_nodo, "componenti": componenti}, posizione
        if etichetta == 17:
            if tipo_nodo != "Intero":
                raise ValueError("accesso totalizzato T0Z1 illecito")
            parti: list[dict[str, Any]] = []
            for _ in range(3):
                dimensione = u32(dati, posizione)
                posizione += 4
                fine = posizione + dimensione
                parte, consumato = nodo(posizione, fine, locali)
                if consumato != fine or fine > limite:
                    raise ValueError("parte dell'accesso totalizzato non canonica")
                parti.append(parte)
                posizione = fine
            if parti[0].get("tipo") != "Prodotto[Intero,Intero]" or any(p.get("tipo") != "Intero" for p in parti[1:]):
                raise ValueError("tipi dell'accesso totalizzato incompatibili")
            if parti[1].get("forma") != "letterale" or parti[1].get("valore") not in (0, 1) or parti[2].get("forma") != "letterale":
                raise ValueError("accesso al prodotto fuori dal profilo statico")
            return {
                "forma": "accesso_totalizzato", "struttura": parti[0],
                "indice": parti[1], "ripiego": parti[2], "tipo": tipo_nodo,
            }, posizione
        if etichetta == 18:
            if tipo_nodo != "Intero" or posizione + 2 > limite or dati[posizione] != 3:
                raise ValueError("legame composto T0Z1 illecito")
            indice = dati[posizione + 1]
            if indice in locali or indice != 0:
                raise ValueError("indice del legame composto illecito")
            posizione += 2
            dim_inizializzatore = u32(dati, posizione)
            posizione += 4
            fine_inizializzatore = posizione + dim_inizializzatore
            inizializzatore, consumato = nodo(posizione, fine_inizializzatore, locali)
            if consumato != fine_inizializzatore or fine_inizializzatore > limite or inizializzatore.get("forma") != "prodotto":
                raise ValueError("inizializzatore composto non canonico")
            posizione = fine_inizializzatore
            dim_corpo = u32(dati, posizione)
            posizione += 4
            fine_corpo = posizione + dim_corpo
            corpo, consumato = nodo(posizione, fine_corpo, locali | {indice})
            if consumato != fine_corpo or fine_corpo != limite or corpo.get("tipo") != tipo_nodo:
                raise ValueError("corpo del legame composto non canonico")
            return {
                "forma": "legame", "tipo": tipo_nodo, "indice": indice,
                "inizializzatore": inizializzatore, "corpo": corpo,
            }, fine_corpo
        if etichetta == 12:
            if tipo_nodo != "Intero":
                raise ValueError("tipo dell'applicazione illecito")
            indice = u16(dati, posizione)
            posizione += 2
            if posizione >= limite:
                raise ValueError("firma di applicazione troncata")
            arita = dati[posizione]
            posizione += 1
            if arita > 2:
                raise ValueError("arità fuori profilo")
            tipi_parametri: list[str] = []
            for _ in range(arita):
                t, posizione = tipo(dati, posizione)
                tipi_parametri.append(t)
            risultato, posizione = tipo(dati, posizione)
            if risultato != "Intero" or any(t != "Intero" for t in tipi_parametri):
                raise ValueError("firma dell'applicazione fuori profilo")
            if posizione >= limite or dati[posizione] != arita:
                raise ValueError("argomenti e firma divergono")
            posizione += 1
            argomenti: list[dict[str, Any]] = []
            for _ in range(arita):
                dimensione = u32(dati, posizione)
                posizione += 4
                fine = posizione + dimensione
                argomento, consumato = nodo(posizione, fine, locali)
                if consumato != fine or fine > limite or argomento.get("tipo") != tipi_parametri[len(argomenti)]:
                    raise ValueError("argomento non canonico")
                argomenti.append(argomento)
                posizione = fine
            return {
                "forma": "applicazione",
                "_indice": indice,
                "firma": {"parametri": tipi_parametri, "risultato": risultato},
                "argomenti": argomenti,
                "tipo": tipo_nodo,
            }, posizione
        raise ValueError(f"etichetta di espressione sconosciuta: {etichetta}")

    risultato, fine = nodo(0, len(dati))
    if fine != len(dati):
        raise ValueError("byte residui nell'espressione")
    return risultato


def decodifica(documento: bytes) -> dict[str, Any]:
    if len(documento) < 10 or documento[:4] != b"T0Z1":
        raise ValueError("firma T0Z1 assente")
    if u32(documento, 6) != len(documento):
        raise ValueError("dimensione T0Z1 incoerente")
    quanti = u16(documento, 4)
    posizione = 10
    dichiarazioni: list[dict[str, Any]] = []
    for _ in range(quanti):
        if posizione + 5 > len(documento) or documento[posizione] != 1:
            raise ValueError("record dichiarazione illecito")
        dimensione = u32(documento, posizione + 1)
        fine_record = posizione + dimensione
        if dimensione < 15 or fine_record > len(documento):
            raise ValueError("dimensione dichiarazione illecita")
        posizione += 5
        categoria = documento[posizione]
        posizione += 1
        if categoria not in (1, 2):
            raise ValueError("categoria dichiarazione illecita")
        nome_raw, posizione = segmento(documento, posizione + 2, u16(documento, posizione))
        nome = nome_raw.decode("utf-8")
        if posizione >= fine_record:
            raise ValueError("arità assente")
        arita = documento[posizione]
        posizione += 1
        parametri: list[dict[str, str]] = []
        for _ in range(arita):
            nome_parametro_raw, posizione = segmento(documento, posizione + 2, u16(documento, posizione))
            tipo_parametro, posizione = tipo(documento, posizione)
            parametri.append({"nome": nome_parametro_raw.decode("utf-8"), "tipo": tipo_parametro})
        risultato, posizione = tipo(documento, posizione)
        if risultato != "Intero" or any(p["tipo"] != "Intero" for p in parametri):
            raise ValueError("firma dichiarazione fuori profilo")
        if posizione >= fine_record or documento[posizione] != 0:
            raise ValueError("effetti fuori dal profilo puro")
        posizione += 1
        dimensione_corpo = u32(documento, posizione)
        posizione += 4
        corpo_raw, posizione = segmento(documento, posizione, dimensione_corpo)
        if posizione != fine_record:
            raise ValueError("byte residui nella dichiarazione")
        corpo = decodifica_espressione(corpo_raw, arita)
        if corpo.get("tipo") != risultato:
            raise ValueError("tipo del corpo diverso dal risultato")
        dichiarazioni.append({
            "forma": "funzione" if categoria == 1 else "procedura",
            "nome": nome,
            "parametri": parametri,
            "risultato": risultato,
            "effetti": [],
            "corpo": corpo,
        })
    if posizione != len(documento):
        raise ValueError("dichiarazioni o byte residui incoerenti")

    firme = {i: ([p["tipo"] for p in d["parametri"]], d["risultato"], d["nome"]) for i, d in enumerate(dichiarazioni)}

    def risolvi(espressione: dict[str, Any]) -> None:
        if espressione["forma"] == "applicazione":
            indice = espressione.pop("_indice")
            if indice not in firme:
                raise ValueError("indice dichiarazione fuori modulo")
            parametri, risultato, nome = firme[indice]
            if espressione["firma"] != {"parametri": parametri, "risultato": risultato}:
                raise ValueError("firma applicazione incompatibile")
            espressione["dichiarazione"] = nome
            for argomento in espressione["argomenti"]:
                risolvi(argomento)
        elif espressione["forma"] == "operazione":
            for operando in espressione["operandi"]:
                risolvi(operando)
        elif espressione["forma"] == "uguaglianza":
            for operando in espressione["operandi"]:
                risolvi(operando)
        elif espressione["forma"] == "alternativa":
            risolvi(espressione["condizione"])
            risolvi(espressione["quando_vero"])
            risolvi(espressione["quando_falso"])
        elif espressione["forma"] == "prodotto":
            for componente in espressione["componenti"]:
                risolvi(componente)
        elif espressione["forma"] == "accesso_totalizzato":
            risolvi(espressione["struttura"])
            risolvi(espressione["indice"])
            risolvi(espressione["ripiego"])
        elif espressione["forma"] == "legame":
            risolvi(espressione["inizializzatore"])
            risolvi(espressione["corpo"])

    for dichiarazione in dichiarazioni:
        risolvi(dichiarazione["corpo"])
    return {"formato": "TALE-0-semantica-v1", "modulo": {"dichiarazioni": dichiarazioni}}


def corpo_prima_dichiarazione(documento: bytes) -> int:
    posizione = 15
    posizione += 1
    posizione += 2 + u16(documento, posizione)
    arita = documento[posizione]
    posizione += 1
    for _ in range(arita):
        posizione += 2 + u16(documento, posizione) + 1
    posizione += 2
    return posizione + 4


def main() -> int:
    seed = carica("seed_tale0_semantica", INTERPRETE)
    semantica = carica("forma_tale0_semantica", SEMANTICA)
    interprete = seed.Interpreter(seed.load_seed(SEED))
    errori: list[str] = []
    forme: dict[str, tuple[bytes, bytes]] = {}
    ingressi = [(p, "TalecFunzioniFrontend", False) for p in sorted(VETTORI.glob("*.tale"))]
    ingressi += [
        (p, "TalecSelezioneFrontend", False)
        for p in sorted(VETTORI_SELEZIONE.glob("*.tale"))
        if p.name != "da-locale.tale"
    ]
    ingressi += [(p, "TalecFunzioniPureFrontend", True) for p in sorted(VETTORI.glob("*.tale"))]
    for percorso, parte_anteriore, pura in ingressi:
        sorgente = percorso.read_bytes()
        if pura:
            sorgente = sorgente.replace(b"procedura", b"funzione")
        esito = bytes(interprete.call(parte_anteriore, [list(sorgente), len(sorgente)]))
        if len(esito) < 12 or u32(esito, 4) != 0 or len(esito) != 12 + u32(esito, 8):
            errori.append(f"{percorso.name}: parte anteriore storica fallita")
            continue
        storica = esito[12:]
        prima = bytes(interprete.call("TalecTale0SemanticaDaT0", [list(storica), len(storica)]))
        seconda = bytes(interprete.call("TalecTale0SemanticaDaT0", [list(storica), len(storica)]))
        if prima != seconda or not prima:
            errori.append(f"{percorso.name}: produzione Seed assente o non deterministica")
            continue
        procedure = semantica.tale.analizza(sorgente.decode("utf-8"))
        semantica.tale.verifica_tipi(procedure)
        atteso = semantica.tale0_centrale(procedure)
        try:
            ottenuto = decodifica(prima)
        except ValueError as exc:
            errori.append(f"{percorso.name}: T0Z1 non valida: {exc}")
            continue
        if ottenuto != atteso:
            errori.append(f"{percorso.name}: T0Z1 diversa dalla forma semantica")
        if sorgente in prima:
            errori.append(f"{percorso.name}: sorgente ancora incorporato")
        profilo = "funzioni-pure" if pura else percorso.parent.name
        forme[f"{profilo}/{percorso.name}"] = (storica, prima)

    percorso_prodotto = VETTORI_DATI / "secondo.tale"
    sorgente_prodotto_centrale = percorso_prodotto.read_bytes()
    esito_prodotto_centrale = bytes(interprete.call(
        "TalecDatiFrontend",
        [list(sorgente_prodotto_centrale), len(sorgente_prodotto_centrale)],
    ))
    if len(esito_prodotto_centrale) < 12 or u32(esito_prodotto_centrale, 4) != 0:
        errori.append("prodotto-centrale: parte anteriore T0D1 fallita")
    else:
        storica_prodotto_centrale = esito_prodotto_centrale[12:]
        centrale_prodotto_centrale = bytes(interprete.call(
            "TalecTale0SemanticaDaT0",
            [list(storica_prodotto_centrale), len(storica_prodotto_centrale)],
        ))
        try:
            ottenuta_prodotto_centrale = decodifica(centrale_prodotto_centrale)
            procedure_prodotto_centrale = semantica.tale.analizza(
                sorgente_prodotto_centrale.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_prodotto_centrale)
            attesa_prodotto_centrale = semantica.tale0_centrale(
                procedure_prodotto_centrale
            )
            if ottenuta_prodotto_centrale != attesa_prodotto_centrale:
                errori.append("prodotto-centrale: T0Z1 diversa dalla forma semantica")
            forme["dati/secondo-prodotto-centrale.tale"] = (
                storica_prodotto_centrale,
                centrale_prodotto_centrale,
            )
        except ValueError as exc:
            errori.append(f"prodotto-centrale: produzione non valida: {exc}")

    sorgenti_prodotto_fuori_profilo = (
        (VETTORI_DATI / "visita-coppia.tale").read_bytes(),
        b"procedura principale() restituisce Intero. restituisce elemento(coppia(20, 22), 2, 0).",
        b"procedura principale() restituisce Intero. restituisce elemento(coppia(20, 22), 0, 1 pi\xc3\xb9 1).",
    )
    for indice, sorgente_fuori_profilo in enumerate(sorgenti_prodotto_fuori_profilo):
        esito_fuori_profilo = bytes(interprete.call(
            "TalecDatiFrontend",
            [list(sorgente_fuori_profilo), len(sorgente_fuori_profilo)],
        ))
        if len(esito_fuori_profilo) < 12 or u32(esito_fuori_profilo, 4) != 0:
            errori.append(f"prodotto-centrale-fuori-profilo-{indice}: T0D1 rifiutata prematuramente")
            continue
        storica_fuori_profilo = esito_fuori_profilo[12:]
        if interprete.call(
            "TalecTale0SemanticaDaT0",
            [list(storica_fuori_profilo), len(storica_fuori_profilo)],
        ) != []:
            errori.append(f"prodotto-centrale-fuori-profilo-{indice}: T0Z1 prodotta")

    percorso_prodotto_nominato = VETTORI_AGGREGATI / "accesso-diretto.tale"
    sorgente_prodotto_nominato = percorso_prodotto_nominato.read_bytes()
    esito_prodotto_nominato = bytes(interprete.call(
        "TalecAggregatiFrontend",
        [list(sorgente_prodotto_nominato), len(sorgente_prodotto_nominato)],
    ))
    if len(esito_prodotto_nominato) < 12 or u32(esito_prodotto_nominato, 4) != 0:
        errori.append("prodotto-nominato: parte anteriore T0A1 fallita")
    else:
        storica_prodotto_nominato = esito_prodotto_nominato[12:]
        centrale_prodotto_nominato = bytes(interprete.call(
            "TalecTale0SemanticaDaT0",
            [list(storica_prodotto_nominato), len(storica_prodotto_nominato)],
        ))
        try:
            ottenuta_prodotto_nominato = decodifica(centrale_prodotto_nominato)
            procedure_prodotto_nominato = semantica.tale.analizza(
                sorgente_prodotto_nominato.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_prodotto_nominato)
            attesa_prodotto_nominato = semantica.tale0_centrale(
                procedure_prodotto_nominato
            )
            if ottenuta_prodotto_nominato != attesa_prodotto_nominato:
                errori.append("prodotto-nominato: T0Z1 diversa dalla forma semantica")
            forme["aggregati/accesso-diretto-prodotto.tale"] = (
                storica_prodotto_nominato,
                centrale_prodotto_nominato,
            )
        except ValueError as exc:
            errori.append(f"prodotto-nominato: produzione non valida: {exc}")

    percorso_prodotto_riusato = VETTORI_AGGREGATI / "riuso-binario.tale"
    sorgente_prodotto_riusato = percorso_prodotto_riusato.read_bytes()
    esito_prodotto_riusato = bytes(interprete.call(
        "TalecAggregatiFrontend",
        [list(sorgente_prodotto_riusato), len(sorgente_prodotto_riusato)],
    ))
    if len(esito_prodotto_riusato) < 12 or u32(esito_prodotto_riusato, 4) != 0:
        errori.append("prodotto-riusato: parte anteriore T0A1 fallita")
    else:
        storica_prodotto_riusato = esito_prodotto_riusato[12:]
        centrale_prodotto_riusato = bytes(interprete.call(
            "TalecTale0SemanticaDaT0",
            [list(storica_prodotto_riusato), len(storica_prodotto_riusato)],
        ))
        esito_diretto = bytes(interprete.call(
            "TalecProdottoRiusatoDirettoFrontend",
            [list(sorgente_prodotto_riusato), len(sorgente_prodotto_riusato)],
        ))
        if len(esito_diretto) < 12 or u32(esito_diretto, 4) != 0:
            errori.append("prodotto-riusato: produzione T0Z1 diretta fallita")
        elif esito_diretto[12:] != centrale_prodotto_riusato:
            errori.append("prodotto-riusato: percorso diretto diverso dalla migrazione T0A1")
        try:
            ottenuta_prodotto_riusato = decodifica(centrale_prodotto_riusato)
            procedure_prodotto_riusato = semantica.tale.analizza(
                sorgente_prodotto_riusato.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_prodotto_riusato)
            attesa_prodotto_riusato = semantica.tale0_centrale(
                procedure_prodotto_riusato
            )
            if ottenuta_prodotto_riusato != attesa_prodotto_riusato:
                errori.append("prodotto-riusato: T0Z1 diversa dalla forma semantica")
            forme["aggregati/riuso-binario-prodotto.tale"] = (
                storica_prodotto_riusato,
                centrale_prodotto_riusato,
            )
        except ValueError as exc:
            errori.append(f"prodotto-riusato: produzione non valida: {exc}")

    sorgente_riuso_invertito = sorgente_prodotto_riusato.replace(
        b"elemento(dati, 0, 0) pi\xc3\xb9 elemento(dati, 1, 0)",
        b"elemento(dati, 1, 0) pi\xc3\xb9 elemento(dati, 0, 0)",
    )
    esito_riuso_invertito = bytes(interprete.call(
        "TalecAggregatiFrontend",
        [list(sorgente_riuso_invertito), len(sorgente_riuso_invertito)],
    ))
    if len(esito_riuso_invertito) < 12 or u32(esito_riuso_invertito, 4) != 0:
        errori.append("prodotto-riusato-invertito: parte anteriore T0A1 fallita")
    else:
        centrale_riuso_invertito = bytes(interprete.call(
            "TalecTale0SemanticaDaT0",
            [list(esito_riuso_invertito[12:]), len(esito_riuso_invertito) - 12],
        ))
        try:
            procedure_riuso_invertito = semantica.tale.analizza(
                sorgente_riuso_invertito.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_riuso_invertito)
            if decodifica(centrale_riuso_invertito) != semantica.tale0_centrale(procedure_riuso_invertito):
                errori.append("prodotto-riusato-invertito: T0Z1 diversa dalla forma semantica")
        except ValueError as exc:
            errori.append(f"prodotto-riusato-invertito: produzione non valida: {exc}")

    varianti_riuso_diretto = (
        b"procedura principale() restituisce Intero. sia coppia: Vettore = vettore(7, 35). restituisce elemento(coppia, 1, 9) pi\xc3\xb9 elemento(coppia, 0, 8).",
        b"; commento\nprocedura principale ( ) restituisce Intero .\n sia valori : Vettore = vettore ( 40 , 2 ) .\n restituisce elemento ( valori , 0 , 7 ) pi\xc3\xb9 elemento ( valori , 1 , 8 ) .\n",
    )
    for indice, sorgente_variante in enumerate(varianti_riuso_diretto):
        esito_variante = bytes(interprete.call(
            "TalecProdottoRiusatoDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if len(esito_variante) < 12 or u32(esito_variante, 4) != 0:
            errori.append(f"prodotto-riusato-diretto-variante-{indice}: rifiutata")
            continue
        try:
            procedure_variante = semantica.tale.analizza(
                sorgente_variante.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_variante)
            attesa_variante = semantica.tale0_centrale(procedure_variante)
            if decodifica(esito_variante[12:]) != attesa_variante:
                errori.append(
                    f"prodotto-riusato-diretto-variante-{indice}: semantica diversa"
                )
        except ValueError as exc:
            errori.append(
                f"prodotto-riusato-diretto-variante-{indice}: forma non valida: {exc}"
            )

    sorgenti_nominati_fuori_profilo = (
        b"procedura principale() restituisce Intero. sia dati: Vettore = vettore(42). restituisce elemento(dati, 0, 9).",
        b"procedura principale() restituisce Intero. sia dati: Vettore = vettore(7, 8, 42). restituisce elemento(dati, 2, 9).",
        b"procedura principale() restituisce Intero. sia dati: Vettore = vettore(7, 42). restituisce elemento(dati, 0 pi\xc3\xb9 1, 9).",
        b"procedura principale() restituisce Intero. sia dati: Vettore = vettore(7, 42). sia altro: Vettore = vettore(1, 2). restituisce elemento(dati, 1, 9).",
        b"procedura principale() restituisce Intero. sia dati: Vettore = vettore(7, 42). restituisce elemento(dati, 0, 0) pi\xc3\xb9 elemento(dati, 0, 0).",
    )
    for indice, sorgente_fuori_profilo in enumerate(sorgenti_nominati_fuori_profilo):
        esito_fuori_profilo = bytes(interprete.call(
            "TalecAggregatiFrontend",
            [list(sorgente_fuori_profilo), len(sorgente_fuori_profilo)],
        ))
        if len(esito_fuori_profilo) < 12 or u32(esito_fuori_profilo, 4) != 0:
            errori.append(f"prodotto-nominato-fuori-profilo-{indice}: T0A1 rifiutata prematuramente")
            continue
        storica_fuori_profilo = esito_fuori_profilo[12:]
        if interprete.call(
            "TalecTale0SemanticaDaT0",
            [list(storica_fuori_profilo), len(storica_fuori_profilo)],
        ) != []:
            errori.append(f"prodotto-nominato-fuori-profilo-{indice}: T0Z1 prodotta")
        esito_diretto_fuori_profilo = bytes(interprete.call(
            "TalecProdottoRiusatoDirettoFrontend",
            [list(sorgente_fuori_profilo), len(sorgente_fuori_profilo)],
        ))
        if len(esito_diretto_fuori_profilo) >= 12 and u32(esito_diretto_fuori_profilo, 4) == 0:
            errori.append(
                f"prodotto-riusato-diretto-fuori-profilo-{indice}: T0Z1 prodotta"
            )

    sorgente_sottrazione = (
        b"funzione principale() restituisce Intero.\n"
        b"  restituisce 43 meno 1.\n"
    )
    esito_sottrazione = bytes(interprete.call(
        "TalecFunzioniPureFrontend", [list(sorgente_sottrazione), len(sorgente_sottrazione)]
    ))
    if len(esito_sottrazione) < 12 or u32(esito_sottrazione, 4) != 0:
        errori.append("sottrazione-letterale: parte anteriore storica fallita")
    else:
        storica_sottrazione = esito_sottrazione[12:]
        centrale_sottrazione = bytes(interprete.call(
            "TalecTale0SemanticaDaT0", [list(storica_sottrazione), len(storica_sottrazione)]
        ))
        try:
            ottenuta_sottrazione = decodifica(centrale_sottrazione)
            procedure_sottrazione = semantica.tale.analizza(sorgente_sottrazione.decode("utf-8"))
            attesa_sottrazione = semantica.tale0_centrale(procedure_sottrazione)
            if ottenuta_sottrazione != attesa_sottrazione:
                errori.append("sottrazione-letterale: T0Z1 diversa dalla forma semantica")
            forme["funzioni-pure/sottrazione-letterale.tale"] = (storica_sottrazione, centrale_sottrazione)
        except ValueError as exc:
            errori.append(f"sottrazione-letterale: produzione non valida: {exc}")

    sorgente_prodotto = (
        b"funzione fattoriale(n: Intero) restituisce Intero.\n"
        b"restituisce se n uguale 0 allora 1 altrimenti n per fattoriale(n meno 1).\n"
        b"funzione principale() restituisce Intero.\n"
        b"restituisce fattoriale(5).\n"
    )
    esito_prodotto = bytes(interprete.call(
        "TalecFunzioniPureFrontend", [list(sorgente_prodotto), len(sorgente_prodotto)]
    ))
    if len(esito_prodotto) < 12 or u32(esito_prodotto, 4) != 0:
        errori.append("prodotto-ricorsivo: parte anteriore storica fallita")
    else:
        storica_prodotto = esito_prodotto[12:]
        centrale_prodotto = bytes(interprete.call(
            "TalecTale0SemanticaDaT0", [list(storica_prodotto), len(storica_prodotto)]
        ))
        try:
            ottenuta_prodotto = decodifica(centrale_prodotto)
            procedure_prodotto = semantica.tale.analizza(
                semantica.VETTORE_PRODOTTO.read_text(encoding="utf-8")
            )
            attesa_prodotto = semantica.tale0_centrale(procedure_prodotto)
            if ottenuta_prodotto != attesa_prodotto:
                errori.append("prodotto-ricorsivo: T0Z1 diversa dalla forma semantica")
            forme["funzioni-pure/fattoriale-5.tale"] = (
                storica_prodotto,
                centrale_prodotto,
            )
        except ValueError as exc:
            errori.append(f"prodotto-ricorsivo: produzione non valida: {exc}")

    sorgente_prodotto_fuori = (
        b"funzione principale() restituisce Intero.\n"
        b"restituisce 256 per 256.\n"
    )
    esito_prodotto_fuori = bytes(interprete.call(
        "TalecFunzioniPureFrontend",
        [list(sorgente_prodotto_fuori), len(sorgente_prodotto_fuori)],
    ))
    if len(esito_prodotto_fuori) >= 8 and u32(esito_prodotto_fuori, 4) == 0:
        errori.append("prodotto-fuori-u16: ingresso accettato")

    sorgente_alternativa_funzione = (
        b"funzione base(n: Intero) restituisce Intero.\n"
        b"  restituisce se n uguale 0 allora 42 altrimenti n.\n"
        b"funzione principale() restituisce Intero.\n"
        b"  restituisce base(0).\n"
    )
    esito_alternativa_funzione = bytes(interprete.call(
        "TalecFunzioniPureFrontend",
        [list(sorgente_alternativa_funzione), len(sorgente_alternativa_funzione)],
    ))
    if len(esito_alternativa_funzione) < 12 or u32(esito_alternativa_funzione, 4) != 0:
        errori.append("alternativa-funzionale: parte anteriore storica fallita")
    else:
        storica_alternativa_funzione = esito_alternativa_funzione[12:]
        centrale_alternativa_funzione = bytes(interprete.call(
            "TalecTale0SemanticaDaT0",
            [list(storica_alternativa_funzione), len(storica_alternativa_funzione)],
        ))
        try:
            ottenuta_alternativa_funzione = decodifica(centrale_alternativa_funzione)
            procedure_alternativa_funzione = semantica.tale.analizza(
                sorgente_alternativa_funzione.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_alternativa_funzione)
            attesa_alternativa_funzione = semantica.tale0_centrale(procedure_alternativa_funzione)
            if ottenuta_alternativa_funzione != attesa_alternativa_funzione:
                errori.append("alternativa-funzionale: T0Z1 diversa dalla forma semantica")
            forme["funzioni-pure/alternativa.tale"] = (
                storica_alternativa_funzione,
                centrale_alternativa_funzione,
            )
        except ValueError as exc:
            errori.append(f"alternativa-funzionale: produzione non valida: {exc}")

    for nome, sorgente_negativa in (
        ("sottopasso", b"funzione principale() restituisce Intero.\nrestituisce 1 meno 2.\n"),
        ("prova-assente", b"funzione f(n: Intero) restituisce Intero.\nrestituisce n meno 1.\nfunzione principale() restituisce Intero.\nrestituisce f(2).\n"),
        ("decremento-zero", b"funzione f(n: Intero) restituisce Intero.\nrestituisce se n uguale 0 allora 0 altrimenti f(n meno 0).\nfunzione principale() restituisce Intero.\nrestituisce f(2).\n"),
        ("arco-non-decrescente", b"funzione f(n: Intero) restituisce Intero.\nrestituisce se n uguale 0 allora 0 altrimenti f(n).\nfunzione principale() restituisce Intero.\nrestituisce f(2).\n"),
        ("ricorsione-nel-base", b"funzione f(n: Intero) restituisce Intero.\nrestituisce se n uguale 0 allora f(n meno 1) altrimenti 0.\nfunzione principale() restituisce Intero.\nrestituisce f(2).\n"),
        ("tre-destinazioni-ricorsive", b"funzione a(n: Intero) restituisce Intero.\nrestituisce se n uguale 0 allora 0 altrimenti b(n meno 1) pi" + bytes((195, 185)) + b" c(n meno 1) pi" + bytes((195, 185)) + b" d(n meno 1).\nfunzione b(n: Intero) restituisce Intero.\nrestituisce se n uguale 0 allora 0 altrimenti a(n meno 1).\nfunzione c(n: Intero) restituisce Intero.\nrestituisce se n uguale 0 allora 0 altrimenti a(n meno 1).\nfunzione d(n: Intero) restituisce Intero.\nrestituisce se n uguale 0 allora 0 altrimenti a(n meno 1).\nfunzione principale() restituisce Intero.\nrestituisce a(2).\n"),
        ("ramo-fuori-componente", b"funzione a(n: Intero) restituisce Intero.\nrestituisce se n uguale 0 allora 0 altrimenti b(n meno 1) pi" + bytes((195, 185)) + b" c(n meno 1).\nfunzione b(n: Intero) restituisce Intero.\nrestituisce se n uguale 0 allora 0 altrimenti a(n meno 1).\nfunzione c(n: Intero) restituisce Intero.\nrestituisce se n uguale 0 allora 0 altrimenti c(n meno 1).\nfunzione principale() restituisce Intero.\nrestituisce a(2).\n"),
        ("ciclo-mutuo-non-decrescente", b"funzione a(n: Intero) restituisce Intero.\nrestituisce se n uguale 0 allora 0 altrimenti b(n meno 1).\nfunzione b(n: Intero) restituisce Intero.\nrestituisce se n uguale 0 allora 0 altrimenti a(n).\nfunzione principale() restituisce Intero.\nrestituisce a(2).\n"),
        ("componente-di-tre-non-decrescente", b"funzione a(n: Intero) restituisce Intero.\nrestituisce se n uguale 0 allora 0 altrimenti b(n meno 1).\nfunzione b(n: Intero) restituisce Intero.\nrestituisce se n uguale 0 allora 0 altrimenti c(n meno 1).\nfunzione c(n: Intero) restituisce Intero.\nrestituisce se n uguale 0 allora 0 altrimenti a(n).\nfunzione principale() restituisce Intero.\nrestituisce a(3).\n"),
        ("catena-verso-altro-ciclo", b"funzione a(n: Intero) restituisce Intero.\nrestituisce se n uguale 0 allora 0 altrimenti b(n meno 1).\nfunzione b(n: Intero) restituisce Intero.\nrestituisce se n uguale 0 allora 0 altrimenti b(n meno 1).\nfunzione principale() restituisce Intero.\nrestituisce a(2).\n"),
    ):
        esito_negativo = bytes(interprete.call(
            "TalecFunzioniPureFrontend", [list(sorgente_negativa), len(sorgente_negativa)]
        ))
        if len(esito_negativo) >= 8 and u32(esito_negativo, 4) == 0:
            errori.append(f"profilo ricorsivo ostile {nome} accettato")

    sorgente_ricorsione = (
        b"funzione conto(n: Intero) restituisce Intero.\n"
        b"  restituisce se n uguale 0 allora 0 altrimenti conto(n meno 1).\n"
        b"funzione principale() restituisce Intero.\n"
        b"  restituisce conto(3).\n"
    )
    esito_ricorsione = bytes(interprete.call(
        "TalecFunzioniPureFrontend", [list(sorgente_ricorsione), len(sorgente_ricorsione)]
    ))
    if len(esito_ricorsione) < 12 or u32(esito_ricorsione, 4) != 0:
        errori.append("ricorsione-diretta: parte anteriore storica fallita")
    else:
        storica_ricorsione = esito_ricorsione[12:]
        centrale_ricorsione = bytes(interprete.call(
            "TalecTale0SemanticaDaT0", [list(storica_ricorsione), len(storica_ricorsione)]
        ))
        try:
            ottenuta_ricorsione = decodifica(centrale_ricorsione)
            procedure_ricorsione = semantica.tale.analizza(sorgente_ricorsione.decode("utf-8"))
            attesa_ricorsione = semantica.tale0_centrale(procedure_ricorsione)
            if ottenuta_ricorsione != attesa_ricorsione:
                errori.append("ricorsione-diretta: T0Z1 diversa dalla forma semantica")
            forme["funzioni-pure/ricorsione-diretta.tale"] = (
                storica_ricorsione,
                centrale_ricorsione,
            )
        except ValueError as exc:
            errori.append(f"ricorsione-diretta: produzione non valida: {exc}")

    sorgente_ricorsione_composta = (
        b"funzione conta(n: Intero) restituisce Intero.\n"
        b"  restituisce se n uguale 0 allora 0 altrimenti 1 pi" + bytes((195, 185)) + b" conta(n meno 1).\n"
        b"funzione principale() restituisce Intero.\n"
        b"  restituisce conta(3).\n"
    )
    esito_ricorsione_composta = bytes(interprete.call(
        "TalecFunzioniPureFrontend",
        [list(sorgente_ricorsione_composta), len(sorgente_ricorsione_composta)],
    ))
    if len(esito_ricorsione_composta) < 12 or u32(esito_ricorsione_composta, 4) != 0:
        errori.append("ricorsione-composta: parte anteriore storica fallita")
    else:
        storica_ricorsione_composta = esito_ricorsione_composta[12:]
        centrale_ricorsione_composta = bytes(interprete.call(
            "TalecTale0SemanticaDaT0",
            [list(storica_ricorsione_composta), len(storica_ricorsione_composta)],
        ))
        try:
            ottenuta_ricorsione_composta = decodifica(centrale_ricorsione_composta)
            procedure_ricorsione_composta = semantica.tale.analizza(
                sorgente_ricorsione_composta.decode("utf-8")
            )
            attesa_ricorsione_composta = semantica.tale0_centrale(procedure_ricorsione_composta)
            if ottenuta_ricorsione_composta != attesa_ricorsione_composta:
                errori.append("ricorsione-composta: T0Z1 diversa dalla forma semantica")
            forme["funzioni-pure/ricorsione-composta.tale"] = (
                storica_ricorsione_composta,
                centrale_ricorsione_composta,
            )
        except ValueError as exc:
            errori.append(f"ricorsione-composta: produzione non valida: {exc}")

    sorgente_ricorsione_catena = (
        b"funzione accumula(n: Intero) restituisce Intero.\n"
        b"  restituisce se n uguale 0 allora 0 altrimenti accumula(n meno 1) pi"
        + bytes((195, 185)) + b" 1 pi" + bytes((195, 185)) + b" 2.\n"
        b"funzione principale() restituisce Intero.\n"
        b"  restituisce accumula(3).\n"
    )
    esito_ricorsione_catena = bytes(interprete.call(
        "TalecFunzioniPureFrontend",
        [list(sorgente_ricorsione_catena), len(sorgente_ricorsione_catena)],
    ))
    if len(esito_ricorsione_catena) < 12 or u32(esito_ricorsione_catena, 4) != 0:
        errori.append("ricorsione-catena: parte anteriore storica fallita")
    else:
        storica_ricorsione_catena = esito_ricorsione_catena[12:]
        centrale_ricorsione_catena = bytes(interprete.call(
            "TalecTale0SemanticaDaT0",
            [list(storica_ricorsione_catena), len(storica_ricorsione_catena)],
        ))
        try:
            ottenuta_ricorsione_catena = decodifica(centrale_ricorsione_catena)
            procedure_ricorsione_catena = semantica.tale.analizza(
                sorgente_ricorsione_catena.decode("utf-8")
            )
            attesa_ricorsione_catena = semantica.tale0_centrale(procedure_ricorsione_catena)
            if ottenuta_ricorsione_catena != attesa_ricorsione_catena:
                errori.append("ricorsione-catena: T0Z1 diversa dalla forma semantica")
            forme["funzioni-pure/ricorsione-catena.tale"] = (
                storica_ricorsione_catena,
                centrale_ricorsione_catena,
            )
        except ValueError as exc:
            errori.append(f"ricorsione-catena: produzione non valida: {exc}")

    sorgente_ricorsione_ramificata = (
        b"funzione duplica(n: Intero) restituisce Intero.\n"
        b"  restituisce se n uguale 0 allora 1 altrimenti duplica(n meno 1) pi"
        + bytes((195, 185)) + b" duplica(n meno 1).\n"
        b"funzione principale() restituisce Intero.\n"
        b"  restituisce duplica(3).\n"
    )
    esito_ricorsione_ramificata = bytes(interprete.call(
        "TalecFunzioniPureFrontend",
        [list(sorgente_ricorsione_ramificata), len(sorgente_ricorsione_ramificata)],
    ))
    if len(esito_ricorsione_ramificata) < 12 or u32(esito_ricorsione_ramificata, 4) != 0:
        errori.append("ricorsione-ramificata: parte anteriore storica fallita")
    else:
        storica_ricorsione_ramificata = esito_ricorsione_ramificata[12:]
        centrale_ricorsione_ramificata = bytes(interprete.call(
            "TalecTale0SemanticaDaT0",
            [list(storica_ricorsione_ramificata), len(storica_ricorsione_ramificata)],
        ))
        try:
            ottenuta_ricorsione_ramificata = decodifica(centrale_ricorsione_ramificata)
            procedure_ricorsione_ramificata = semantica.tale.analizza(
                sorgente_ricorsione_ramificata.decode("utf-8")
            )
            attesa_ricorsione_ramificata = semantica.tale0_centrale(
                procedure_ricorsione_ramificata
            )
            if ottenuta_ricorsione_ramificata != attesa_ricorsione_ramificata:
                errori.append("ricorsione-ramificata: T0Z1 diversa dalla forma semantica")
            forme["funzioni-pure/ricorsione-ramificata.tale"] = (
                storica_ricorsione_ramificata,
                centrale_ricorsione_ramificata,
            )
        except ValueError as exc:
            errori.append(f"ricorsione-ramificata: produzione non valida: {exc}")

    sorgente_due_destinazioni = (
        b"funzione nodo(n: Intero) restituisce Intero.\n"
        b"  restituisce se n uguale 0 allora 0 altrimenti sinistra(n meno 1) pi"
        + bytes((195, 185)) + b" destra(n meno 1).\n"
        b"funzione sinistra(n: Intero) restituisce Intero.\n"
        b"  restituisce se n uguale 0 allora 1 altrimenti nodo(n meno 1).\n"
        b"funzione destra(n: Intero) restituisce Intero.\n"
        b"  restituisce se n uguale 0 allora 2 altrimenti nodo(n meno 1).\n"
        b"funzione principale() restituisce Intero.\n"
        b"  restituisce nodo(2).\n"
    )
    esito_due_destinazioni = bytes(interprete.call(
        "TalecFunzioniPureFrontend",
        [list(sorgente_due_destinazioni), len(sorgente_due_destinazioni)],
    ))
    if len(esito_due_destinazioni) < 12 or u32(esito_due_destinazioni, 4) != 0:
        errori.append("due-destinazioni: parte anteriore storica fallita")
    else:
        storica_due_destinazioni = esito_due_destinazioni[12:]
        centrale_due_destinazioni = bytes(interprete.call(
            "TalecTale0SemanticaDaT0",
            [list(storica_due_destinazioni), len(storica_due_destinazioni)],
        ))
        try:
            ottenuta_due_destinazioni = decodifica(centrale_due_destinazioni)
            procedure_due_destinazioni = semantica.tale.analizza(
                sorgente_due_destinazioni.decode("utf-8")
            )
            attesa_due_destinazioni = semantica.tale0_centrale(procedure_due_destinazioni)
            if ottenuta_due_destinazioni != attesa_due_destinazioni:
                errori.append("due-destinazioni: T0Z1 diversa dalla forma semantica")
            forme["funzioni-pure/due-destinazioni.tale"] = (
                storica_due_destinazioni,
                centrale_due_destinazioni,
            )
        except ValueError as exc:
            errori.append(f"due-destinazioni: produzione non valida: {exc}")

    sorgente_ricorsione_mutua = (
        b"funzione pari(n: Intero) restituisce Intero.\n"
        b"  restituisce se n uguale 0 allora 1 altrimenti dispari(n meno 1).\n"
        b"funzione dispari(n: Intero) restituisce Intero.\n"
        b"  restituisce se n uguale 0 allora 0 altrimenti pari(n meno 1).\n"
        b"funzione principale() restituisce Intero.\n"
        b"  restituisce pari(4).\n"
    )
    esito_ricorsione_mutua = bytes(interprete.call(
        "TalecFunzioniPureFrontend",
        [list(sorgente_ricorsione_mutua), len(sorgente_ricorsione_mutua)],
    ))
    if len(esito_ricorsione_mutua) < 12 or u32(esito_ricorsione_mutua, 4) != 0:
        errori.append("ricorsione-mutua: parte anteriore storica fallita")
    else:
        storica_ricorsione_mutua = esito_ricorsione_mutua[12:]
        centrale_ricorsione_mutua = bytes(interprete.call(
            "TalecTale0SemanticaDaT0",
            [list(storica_ricorsione_mutua), len(storica_ricorsione_mutua)],
        ))
        try:
            ottenuta_ricorsione_mutua = decodifica(centrale_ricorsione_mutua)
            procedure_ricorsione_mutua = semantica.tale.analizza(
                sorgente_ricorsione_mutua.decode("utf-8")
            )
            attesa_ricorsione_mutua = semantica.tale0_centrale(procedure_ricorsione_mutua)
            if ottenuta_ricorsione_mutua != attesa_ricorsione_mutua:
                errori.append("ricorsione-mutua: T0Z1 diversa dalla forma semantica")
            forme["funzioni-pure/ricorsione-mutua.tale"] = (
                storica_ricorsione_mutua,
                centrale_ricorsione_mutua,
            )
        except ValueError as exc:
            errori.append(f"ricorsione-mutua: produzione non valida: {exc}")

    sorgente_componente_ricorsiva = (
        b"funzione alfa(n: Intero) restituisce Intero.\n"
        b"  restituisce se n uguale 0 allora 0 altrimenti beta(n meno 1).\n"
        b"funzione beta(n: Intero) restituisce Intero.\n"
        b"  restituisce se n uguale 0 allora 1 altrimenti gamma(n meno 1).\n"
        b"funzione gamma(n: Intero) restituisce Intero.\n"
        b"  restituisce se n uguale 0 allora 2 altrimenti alfa(n meno 1).\n"
        b"funzione principale() restituisce Intero.\n"
        b"  restituisce alfa(3).\n"
    )
    esito_componente_ricorsiva = bytes(interprete.call(
        "TalecFunzioniPureFrontend",
        [list(sorgente_componente_ricorsiva), len(sorgente_componente_ricorsiva)],
    ))
    if len(esito_componente_ricorsiva) < 12 or u32(esito_componente_ricorsiva, 4) != 0:
        errori.append("componente-ricorsiva: parte anteriore storica fallita")
    else:
        storica_componente_ricorsiva = esito_componente_ricorsiva[12:]
        centrale_componente_ricorsiva = bytes(interprete.call(
            "TalecTale0SemanticaDaT0",
            [list(storica_componente_ricorsiva), len(storica_componente_ricorsiva)],
        ))
        try:
            ottenuta_componente_ricorsiva = decodifica(centrale_componente_ricorsiva)
            procedure_componente_ricorsiva = semantica.tale.analizza(
                sorgente_componente_ricorsiva.decode("utf-8")
            )
            attesa_componente_ricorsiva = semantica.tale0_centrale(
                procedure_componente_ricorsiva
            )
            if ottenuta_componente_ricorsiva != attesa_componente_ricorsiva:
                errori.append("componente-ricorsiva: T0Z1 diversa dalla forma semantica")
            forme["funzioni-pure/componente-ricorsiva.tale"] = (
                storica_componente_ricorsiva,
                centrale_componente_ricorsiva,
            )
        except ValueError as exc:
            errori.append(f"componente-ricorsiva: produzione non valida: {exc}")

    sorgente_chiamata_avanti = (
        b"funzione principale() restituisce Intero.\n"
        b"  restituisce valore().\n"
        b"funzione valore() restituisce Intero.\n"
        b"  restituisce 42.\n"
    )
    esito_chiamata_avanti = bytes(interprete.call(
        "TalecFunzioniPureFrontend", [list(sorgente_chiamata_avanti), len(sorgente_chiamata_avanti)]
    ))
    if len(esito_chiamata_avanti) < 12 or u32(esito_chiamata_avanti, 4) != 0:
        errori.append("chiamata-avanti-aciclica: parte anteriore storica fallita")
    else:
        storica_chiamata_avanti = esito_chiamata_avanti[12:]
        centrale_chiamata_avanti = bytes(interprete.call(
            "TalecTale0SemanticaDaT0", [list(storica_chiamata_avanti), len(storica_chiamata_avanti)]
        ))
        try:
            ottenuta_chiamata_avanti = decodifica(centrale_chiamata_avanti)
            procedure_chiamata_avanti = semantica.tale.analizza(sorgente_chiamata_avanti.decode("utf-8"))
            semantica.tale.verifica_tipi(procedure_chiamata_avanti)
            attesa_chiamata_avanti = semantica.tale0_centrale(procedure_chiamata_avanti)
            if ottenuta_chiamata_avanti != attesa_chiamata_avanti:
                errori.append("chiamata-avanti-aciclica: T0Z1 diversa dalla forma semantica")
            forme["funzioni-pure/chiamata-avanti.tale"] = (
                storica_chiamata_avanti,
                centrale_chiamata_avanti,
            )
        except ValueError as exc:
            errori.append(f"chiamata-avanti-aciclica: produzione non valida: {exc}")

    storica, _ = forme.get("funzioni/somma-42.tale", (b"", b""))
    storica_pura, canone = forme.get("funzioni-pure/somma-42.tale", (b"", b""))
    sorgente_procedura = (VETTORI / "somma-42.tale").read_bytes()
    esito_procedura_pura = bytes(interprete.call(
        "TalecFunzioniPureFrontend", [list(sorgente_procedura), len(sorgente_procedura)]
    ))
    if len(esito_procedura_pura) >= 8 and u32(esito_procedura_pura, 4) == 0:
        errori.append("dichiarazione procedura accettata dal frontend funzionale")
    if canone:
        casi_centrali: list[bytes] = []
        mutato = bytearray(canone); mutato[0] = 0; casi_centrali.append(bytes(mutato))
        casi_centrali.append(canone[:-1])
        mutato = bytearray(canone); mutato[corpo_prima_dichiarazione(canone)] = 255; casi_centrali.append(bytes(mutato))
        riferimento = next((i for i, b in enumerate(canone) if b == 11 and i > corpo_prima_dichiarazione(canone)), -1)
        if riferimento >= 0:
            mutato = bytearray(canone); mutato[riferimento + 3] = 255; casi_centrali.append(bytes(mutato))
        chiamata = canone.rfind(b"\x0c\x01")
        if chiamata >= 0:
            mutato = bytearray(canone); mutato[chiamata + 2:chiamata + 4] = b"\xff\xff"; casi_centrali.append(bytes(mutato))
        _, selezione_centrale = forme.get("selezione/vero.tale", (b"", b""))
        uguaglianza = selezione_centrale.find(b"\x0e\x02\x02")
        if uguaglianza >= 0:
            mutato = bytearray(selezione_centrale); mutato[uguaglianza + 1] = 1; casi_centrali.append(bytes(mutato))
        _, sottrazione_centrale = forme.get("funzioni-pure/sottrazione-letterale.tale", (b"", b""))
        operazione_sottrazione = sottrazione_centrale.find(b"\x0d\x01\x02\x02")
        if operazione_sottrazione >= 0:
            mutato = bytearray(sottrazione_centrale); mutato[operazione_sottrazione + 2] = 4; casi_centrali.append(bytes(mutato))
        _, prodotto_centrale = forme.get("dati/secondo-prodotto-centrale.tale", (b"", b""))
        if prodotto_centrale:
            mutato = bytearray(prodotto_centrale)
            mutato[15] = 3
            casi_centrali.append(bytes(mutato))

            accesso = corpo_prima_dichiarazione(prodotto_centrale)
            prodotto = accesso + 6
            mutato = bytearray(prodotto_centrale)
            mutato[prodotto + 2] = 1
            casi_centrali.append(bytes(mutato))

            fine_prodotto = prodotto + u32(prodotto_centrale, accesso + 2)
            indice = fine_prodotto + 4
            mutato = bytearray(prodotto_centrale)
            mutato[indice + 2:indice + 10] = (2).to_bytes(8, "little")
            casi_centrali.append(bytes(mutato))
        _, prodotto_riusato_centrale = forme.get("aggregati/riuso-binario-prodotto.tale", (b"", b""))
        if prodotto_riusato_centrale:
            legame = corpo_prima_dichiarazione(prodotto_riusato_centrale)
            mutato = bytearray(prodotto_riusato_centrale)
            mutato[legame + 3] = 1
            casi_centrali.append(bytes(mutato))
            mutato = bytearray(prodotto_riusato_centrale)
            mutato[legame + 48] = 1
            casi_centrali.append(bytes(mutato))
        for indice, caso in enumerate(casi_centrali):
            try:
                decodifica(caso)
            except ValueError:
                pass
            else:
                errori.append(f"T0Z1 ostile {indice} accettata")

        casi_prodotto = [storica[:-1]]
        mutato = bytearray(storica)
        corpo = 8 + u16(storica, 6) + 8 + 8
        mutato[corpo] = 255
        casi_prodotto.append(bytes(mutato))
        chiamata_storica = storica.rfind(b"\x0c")
        if chiamata_storica >= 0:
            mutato = bytearray(storica); mutato[chiamata_storica + 1:chiamata_storica + 5] = b"\x00\x00\x01\x00"
            casi_prodotto.append(bytes(mutato))
        for indice, caso in enumerate(casi_prodotto):
            if interprete.call("TalecTale0SemanticaDaT0", [list(caso), len(caso)]) != []:
                errori.append(f"ingresso T0F1 ostile {indice} accettato dal prodotto")

        selezione_storica, _ = forme.get("selezione/vero.tale", (b"", b""))
        if selezione_storica:
            mutato = bytearray(selezione_storica)
            mutato[2] = ord("F")
            if interprete.call("TalecTale0SemanticaDaT0", [list(mutato), len(mutato)]) != []:
                errori.append("tag di selezione accettati sotto firma T0F1")
        if storica_pura:
            mutato = bytearray(storica_pura)
            mutato[8 + u16(mutato, 6)] = 1
            if interprete.call("TalecTale0SemanticaDaT0", [list(mutato), len(mutato)]) != []:
                errori.append("procedura accettata sotto profilo funzionale T0K1")
        storica_sottrazione, _ = forme.get("funzioni-pure/sottrazione-letterale.tale", (b"", b""))
        if storica_sottrazione:
            mutato = bytearray(storica_sottrazione)
            mutato[2] = ord("F")
            mutato[8 + u16(mutato, 6)] = 1
            if interprete.call("TalecTale0SemanticaDaT0", [list(mutato), len(mutato)]) != []:
                errori.append("sottrazione controllata accettata fuori da T0K1")
        storica_alternativa, _ = forme.get("funzioni-pure/alternativa.tale", (b"", b""))
        if storica_alternativa:
            mutato = bytearray(storica_alternativa)
            mutato[2] = ord("F")
            mutato[8 + u16(mutato, 6)] = 1
            if interprete.call("TalecTale0SemanticaDaT0", [list(mutato), len(mutato)]) != []:
                errori.append("alternativa funzionale accettata sotto profilo T0F1")

    if errori:
        print("\n".join(f"FAIL: {e}" for e in errori), file=sys.stderr)
        return 1
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    (build / "tale0-semantica-prodotto.t0z1").write_bytes(canone)
    (build / "tale0-semantica-prodotto.json").write_text(
        json.dumps(decodifica(canone), ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"OK  prodotto Seed: {len(forme)} T0Z1 equivalenti alla TALE-0 centrale")
    print("OK  percorso diretto TALE → T0Z1: canone equivalente, due varianti accettate e cinque forme fuori profilo rifiutate")
    print("OK  32 ingressi sorgente/T0F1/T0S1/T0D1/T0A1/T0K1 ostili e 12 T0Z1 ostili rifiutati")
    print(f"OK  canone T0Z1 deterministico: {len(canone)} byte, sorgente escluso")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

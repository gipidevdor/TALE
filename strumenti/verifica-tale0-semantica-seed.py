#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Verifica T0Z1 prodotta dal componente TALE-Seed (PNT-0365/0372…0475 Bozze)."""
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
VETTORI_MEMORIA = ROOT / "docs" / "normativa" / "vettori" / "memoria-posseduta"
VETTORI_PRESTITI = ROOT / "docs" / "normativa" / "vettori" / "prestiti"
VETTORI_DOPPIO_PRESTITO = ROOT / "docs" / "normativa" / "vettori" / "doppio-prestito"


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
    tipi = {
        1: "Intero",
        2: "Logico",
        3: "Prodotto[Intero,Intero]",
        4: "Risultato[Intero,Intero]",
        5: "VettoreCompatto[Intero]",
        6: "VettorePosseduto[Intero;4]",
        7: "PrestitoImmutabile[VettorePosseduto[Intero;4]]",
    }
    if posizione >= len(dati) or dati[posizione] not in tipi:
        raise ValueError("tipo T0Z1 sconosciuto")
    return tipi[dati[posizione]], posizione + 1


def decodifica_espressione(dati: bytes, tipi_parametri_procedura: list[str]) -> dict[str, Any]:
    def nodo(posizione: int, limite: int, locali: dict[int, str] | None = None) -> tuple[dict[str, Any], int]:
        if locali is None:
            locali = {}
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
            if posizione + 2 > limite or dati[posizione] != 1:
                raise ValueError("categoria di riferimento illecita")
            indice = dati[posizione + 1]
            if (
                indice >= len(tipi_parametri_procedura)
                or tipi_parametri_procedura[indice] != tipo_nodo
            ):
                raise ValueError("indice parametro fuori firma")
            return {"forma": "riferimento", "tipo": tipo_nodo, "categoria": "parametro", "indice": indice}, posizione + 2
        if etichetta == 19:
            if posizione + 2 > limite or dati[posizione] != 2:
                raise ValueError("riferimento locale illecito")
            indice = dati[posizione + 1]
            if locali.get(indice) != tipo_nodo:
                raise ValueError("riferimento locale fuori ambito o incompatibile")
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
            if tipo_nodo not in ("Intero", "Risultato[Intero,Intero]"):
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
            indice_statico = parti[1].get("forma") == "letterale" and parti[1].get("valore") in (0, 1)
            indice_dinamico = parti[1].get("forma") == "riferimento" and parti[1].get("categoria") == "locale"
            if (not indice_statico and not indice_dinamico) or parti[2].get("forma") != "letterale":
                raise ValueError("accesso al prodotto fuori dal profilo")
            return {
                "forma": "accesso_totalizzato", "struttura": parti[0],
                "indice": parti[1], "ripiego": parti[2], "tipo": tipo_nodo,
            }, posizione
        if etichetta == 22:
            if tipo_nodo != "VettoreCompatto[Intero]" or posizione + 8 != limite:
                raise ValueError("vettore compatto T0Z1 illecito")
            descrittore = int.from_bytes(dati[posizione:posizione + 8], "little")
            lunghezza = (descrittore >> 48) & 0xFF
            if descrittore >= (1 << 56) or lunghezza not in (1, 2, 3):
                raise ValueError("descrittore di vettore compatto illecito")
            usati = (1 << (16 * lunghezza)) - 1
            if descrittore & ((1 << 48) - 1) & ~usati:
                raise ValueError("membri inutilizzati del vettore non nulli")
            return {
                "forma": "vettore_compatto", "tipo": tipo_nodo,
                "descrittore": descrittore,
            }, posizione + 8
        if etichetta == 23:
            if tipo_nodo != "Intero":
                raise ValueError("accesso al vettore compatto T0Z1 illecito")
            parti: list[dict[str, Any]] = []
            for _ in range(3):
                dimensione = u32(dati, posizione)
                posizione += 4
                fine = posizione + dimensione
                parte, consumato = nodo(posizione, fine, locali)
                if consumato != fine or fine > limite:
                    raise ValueError("parte dell'accesso al vettore non canonica")
                parti.append(parte)
                posizione = fine
            if parti[0].get("tipo") != "VettoreCompatto[Intero]" or any(p.get("tipo") != "Intero" for p in parti[1:]):
                raise ValueError("tipi dell'accesso al vettore incompatibili")
            if parti[1].get("forma") not in ("riferimento", "letterale") or parti[2].get("forma") != "letterale":
                raise ValueError("accesso al vettore fuori dal profilo")
            return {
                "forma": "accesso_vettore_totalizzato", "struttura": parti[0],
                "indice": parti[1], "ripiego": parti[2], "tipo": tipo_nodo,
            }, posizione
        if etichetta == 24:
            if tipo_nodo != "VettorePosseduto[Intero;4]" or posizione + 8 != limite:
                raise ValueError("vettore posseduto T0Z1 illecito")
            parola = int.from_bytes(dati[posizione:posizione + 8], "little")
            return {
                "forma": "vettore_posseduto", "tipo": tipo_nodo,
                "parola": parola,
            }, posizione + 8
        if etichetta == 25:
            if tipo_nodo != "Intero":
                raise ValueError("accesso al vettore posseduto T0Z1 illecito")
            parti: list[dict[str, Any]] = []
            for _ in range(3):
                dimensione = u32(dati, posizione)
                posizione += 4
                fine = posizione + dimensione
                parte, consumato = nodo(posizione, fine, locali)
                if consumato != fine or fine > limite:
                    raise ValueError("parte dell'accesso posseduto non canonica")
                parti.append(parte)
                posizione = fine
            proprietario = parti[0]
            if (
                proprietario.get("tipo") != "VettorePosseduto[Intero;4]"
                or proprietario.get("forma") != "riferimento"
                or proprietario.get("categoria") != "locale"
                or any(p.get("tipo") != "Intero" for p in parti[1:])
            ):
                raise ValueError("tipi dell'accesso posseduto incompatibili")
            if parti[1].get("forma") not in ("riferimento", "letterale") or parti[2].get("forma") != "letterale":
                raise ValueError("accesso al vettore posseduto fuori dal profilo")
            return {
                "forma": "accesso_vettore_posseduto_totalizzato",
                "struttura": proprietario,
                "indice": parti[1],
                "ripiego": parti[2],
                "tipo": tipo_nodo,
            }, posizione
        if etichetta == 26:
            if tipo_nodo != "Intero":
                raise ValueError("accesso al prestito T0Z1 illecito")
            parti: list[dict[str, Any]] = []
            for _ in range(3):
                dimensione = u32(dati, posizione)
                posizione += 4
                fine = posizione + dimensione
                parte, consumato = nodo(posizione, fine, locali)
                if consumato != fine or fine > limite:
                    raise ValueError("parte dell'accesso prestato non canonica")
                parti.append(parte)
                posizione = fine
            prestito = parti[0]
            if (
                prestito.get("tipo")
                != "PrestitoImmutabile[VettorePosseduto[Intero;4]]"
                or prestito.get("forma") != "riferimento"
                or prestito.get("categoria") != "parametro"
                or any(p.get("tipo") != "Intero" for p in parti[1:])
                or parti[2].get("forma") != "letterale"
            ):
                raise ValueError("tipi dell'accesso prestato incompatibili")
            return {
                "forma": "accesso_prestito_immutabile_totalizzato",
                "struttura": prestito,
                "indice": parti[1],
                "ripiego": parti[2],
                "tipo": tipo_nodo,
            }, posizione
        if etichetta == 18:
            if tipo_nodo not in (
                "Intero", "Risultato[Intero,Intero]"
            ) or posizione + 2 > limite:
                raise ValueError("legame T0Z1 illecito")
            tipo_inizializzatore, posizione = tipo(dati, posizione)
            if tipo_inizializzatore not in (
                "Intero", "Prodotto[Intero,Intero]", "Risultato[Intero,Intero]",
                "VettoreCompatto[Intero]", "VettorePosseduto[Intero;4]",
            ):
                raise ValueError("tipo dell'inizializzatore locale illecito")
            indice = dati[posizione]
            if indice in locali or indice != len(locali):
                raise ValueError("indice del legame illecito")
            posizione += 1
            dim_inizializzatore = u32(dati, posizione)
            posizione += 4
            fine_inizializzatore = posizione + dim_inizializzatore
            inizializzatore, consumato = nodo(posizione, fine_inizializzatore, locali)
            if consumato != fine_inizializzatore or fine_inizializzatore > limite or inizializzatore.get("tipo") != tipo_inizializzatore:
                raise ValueError("inizializzatore locale non canonico")
            if tipo_inizializzatore == "Prodotto[Intero,Intero]" and inizializzatore.get("forma") != "prodotto":
                raise ValueError("inizializzatore composto non canonico")
            if tipo_inizializzatore == "VettoreCompatto[Intero]" and inizializzatore.get("forma") != "vettore_compatto":
                raise ValueError("inizializzatore vettore non canonico")
            if tipo_inizializzatore == "VettorePosseduto[Intero;4]" and inizializzatore.get("forma") != "vettore_posseduto":
                raise ValueError("inizializzatore posseduto non canonico")
            posizione = fine_inizializzatore
            dim_corpo = u32(dati, posizione)
            posizione += 4
            fine_corpo = posizione + dim_corpo
            locali_corpo = dict(locali)
            locali_corpo[indice] = tipo_inizializzatore
            corpo, consumato = nodo(posizione, fine_corpo, locali_corpo)
            if consumato != fine_corpo or fine_corpo != limite or corpo.get("tipo") != tipo_nodo:
                raise ValueError("corpo del legame composto non canonico")
            return {
                "forma": "legame", "tipo": tipo_nodo, "indice": indice,
                "inizializzatore": inizializzatore, "corpo": corpo,
            }, fine_corpo
        if etichetta == 12:
            if tipo_nodo not in (
                "Intero", "Prodotto[Intero,Intero]", "Risultato[Intero,Intero]"
            ):
                raise ValueError("tipo dell'applicazione illecito")
            indice = u16(dati, posizione)
            posizione += 2
            if posizione >= limite:
                raise ValueError("firma di applicazione troncata")
            arita = dati[posizione]
            posizione += 1
            if arita > 3:
                raise ValueError("arità fuori profilo")
            tipi_parametri: list[str] = []
            for _ in range(arita):
                t, posizione = tipo(dati, posizione)
                tipi_parametri.append(t)
            risultato, posizione = tipo(dati, posizione)
            firma_parametro_risultato = tipi_parametri in (
                ["Risultato[Intero,Intero]"],
                ["Risultato[Intero,Intero]", "Intero"],
                ["Risultato[Intero,Intero]", "Intero", "Intero"],
                ["Risultato[Intero,Intero]", "Risultato[Intero,Intero]"],
                ["Risultato[Intero,Intero]", "Risultato[Intero,Intero]", "Intero"],
                ["Risultato[Intero,Intero]", "Risultato[Intero,Intero]", "Risultato[Intero,Intero]"],
            )
            firma_vettore_compatto = tipi_parametri == ["VettoreCompatto[Intero]"]
            firma_prestito = tipi_parametri in (
                ["PrestitoImmutabile[VettorePosseduto[Intero;4]]"],
                [
                    "PrestitoImmutabile[VettorePosseduto[Intero;4]]",
                    "PrestitoImmutabile[VettorePosseduto[Intero;4]]",
                ],
            )
            firma_prodotto = (
                (tipi_parametri == ["Intero"] and risultato == "Prodotto[Intero,Intero]")
                or (tipi_parametri == ["Prodotto[Intero,Intero]"] and risultato == "Intero")
                or (
                    tipi_parametri == ["Prodotto[Intero,Intero]"]
                    and risultato == "Risultato[Intero,Intero]"
                )
            )
            if (
                risultato != tipo_nodo
                or risultato not in (
                    "Intero", "Prodotto[Intero,Intero]", "Risultato[Intero,Intero]"
                )
                or (
                    any(t != "Intero" for t in tipi_parametri)
                    and not firma_parametro_risultato
                    and not firma_vettore_compatto
                    and not firma_prestito
                    and not firma_prodotto
                )
            ):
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
                tipo_atteso = tipi_parametri[len(argomenti)]
                if tipo_atteso == "PrestitoImmutabile[VettorePosseduto[Intero;4]]":
                    tipo_atteso = "VettorePosseduto[Intero;4]"
                if consumato != fine or fine > limite or argomento.get("tipo") != tipo_atteso:
                    raise ValueError("argomento non canonico")
                argomenti.append(argomento)
                posizione = fine
            if (
                len(tipi_parametri) == 2
                and firma_prestito
                and argomenti[0].get("categoria") == "locale"
                and argomenti[0].get("indice") == argomenti[1].get("indice")
            ):
                raise ValueError("proprietario prestato due volte")
            return {
                "forma": "applicazione",
                "_indice": indice,
                "firma": {"parametri": tipi_parametri, "risultato": risultato},
                "argomenti": argomenti,
                "tipo": tipo_nodo,
            }, posizione
        if etichetta == 20 and tipo_nodo == "Intero":
            if posizione + 2 > limite:
                raise ValueError("iterazione T0Z1 troncata")
            indice, accumulatore = dati[posizione], dati[posizione + 1]
            if indice != len(locali) or accumulatore != indice + 1:
                raise ValueError("locali dell'iterazione non canonici")
            posizione += 2
            parti: list[dict[str, Any]] = []
            for corrente in range(4):
                dimensione = u32(dati, posizione)
                posizione += 4
                fine = posizione + dimensione
                locali_parte = dict(locali)
                if corrente == 3:
                    locali_parte[indice] = "Intero"
                    locali_parte[accumulatore] = "Intero"
                parte, consumato = nodo(posizione, fine, locali_parte)
                if consumato != fine or fine > limite or parte.get("tipo") != "Intero":
                    raise ValueError("parte dell'iterazione non canonica")
                parti.append(parte)
                posizione = fine
            if posizione != limite:
                raise ValueError("byte residui nell'iterazione")
            return {
                "forma": "iterazione", "tipo": tipo_nodo,
                "indice_locale": indice, "accumulatore_locale": accumulatore,
                "inizio": parti[0], "limite": parti[1],
                "iniziale": parti[2], "corpo": parti[3],
            }, posizione
        if etichetta == 20:
            if tipo_nodo != "Risultato[Intero,Intero]" or posizione >= limite or dati[posizione] not in (0, 1):
                raise ValueError("costruzione di risultato illecita")
            variante = "successo" if dati[posizione] == 0 else "errore"
            posizione += 1
            dimensione = u32(dati, posizione)
            posizione += 4
            fine = posizione + dimensione
            contenuto, consumato = nodo(posizione, fine, locali)
            if consumato != fine or fine != limite or contenuto.get("tipo") != "Intero":
                raise ValueError("contenuto del risultato non canonico")
            return {
                "forma": "risultato", "variante": variante,
                "contenuto": contenuto, "tipo": tipo_nodo,
            }, fine
        if etichetta == 21:
            if tipo_nodo != "Intero":
                raise ValueError("recupero di risultato illecito")
            parti: list[dict[str, Any]] = []
            for _ in range(2):
                dimensione = u32(dati, posizione)
                posizione += 4
                fine = posizione + dimensione
                parte, consumato = nodo(posizione, fine, locali)
                if consumato != fine or fine > limite:
                    raise ValueError("parte del recupero non canonica")
                parti.append(parte)
                posizione = fine
            if posizione != limite or parti[0].get("tipo") != "Risultato[Intero,Intero]" or parti[1].get("tipo") != "Intero":
                raise ValueError("tipi del recupero incompatibili")
            return {
                "forma": "recupero_risultato", "risultato": parti[0],
                "ripiego": parti[1], "tipo": tipo_nodo,
            }, posizione
        raise ValueError(f"etichetta di espressione sconosciuta: {etichetta}")

    risultato, fine = nodo(0, len(dati), {})
    if fine != len(dati):
        raise ValueError("byte residui nell'espressione")
    return risultato


def contiene_legame_risultato(nodo: Any) -> bool:
    if isinstance(nodo, dict):
        if (
            nodo.get("forma") == "legame"
            and nodo.get("inizializzatore", {}).get("tipo")
            == "Risultato[Intero,Intero]"
        ):
            return True
        return any(contiene_legame_risultato(valore) for valore in nodo.values())
    if isinstance(nodo, list):
        return any(contiene_legame_risultato(valore) for valore in nodo)
    return False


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
        firma_parametro_risultato = (
            nome != "principale"
            and categoria == 1
            and risultato == "Intero"
            and [p["tipo"] for p in parametri] in (
                ["Risultato[Intero,Intero]"],
                ["Risultato[Intero,Intero]", "Intero"],
                ["Risultato[Intero,Intero]", "Intero", "Intero"],
                ["Risultato[Intero,Intero]", "Risultato[Intero,Intero]"],
                ["Risultato[Intero,Intero]", "Risultato[Intero,Intero]", "Intero"],
                ["Risultato[Intero,Intero]", "Risultato[Intero,Intero]", "Risultato[Intero,Intero]"],
            )
        )
        firma_produttore_risultato = (
            categoria == 1
            and risultato == "Risultato[Intero,Intero]"
            and [p["tipo"] for p in parametri]
            in (["Intero"], ["Intero", "Intero"])
            and nome != "principale"
        )
        firma_inoltro_risultato = (
            categoria == 1
            and nome == "inoltraDiagnostica"
            and risultato == "Risultato[Intero,Intero]"
            and parametri == [
                {"nome": "esito", "tipo": "Risultato[Intero,Intero]"}
            ]
        )
        firma_esito_prodotto = (
            categoria == 1
            and nome != "principale"
            and risultato == "Risultato[Intero,Intero]"
            and [p["tipo"] for p in parametri]
            == ["Prodotto[Intero,Intero]"]
        )
        firma_vettore_compatto = (
            categoria == 2
            and nome != "principale"
            and risultato == "Intero"
            and [p["tipo"] for p in parametri]
            == ["VettoreCompatto[Intero]"]
        )
        firma_prestito = (
            categoria == 2
            and nome != "principale"
            and risultato == "Intero"
            and [p["tipo"] for p in parametri]
            in (
                ["PrestitoImmutabile[VettorePosseduto[Intero;4]]"],
                [
                    "PrestitoImmutabile[VettorePosseduto[Intero;4]]",
                    "PrestitoImmutabile[VettorePosseduto[Intero;4]]",
                ],
            )
        )
        firma_prodotto = (
            categoria == 1
            and nome != "principale"
            and (
                (
                    [p["tipo"] for p in parametri] == ["Intero"]
                    and risultato == "Prodotto[Intero,Intero]"
                )
                or (
                    [p["tipo"] for p in parametri]
                    == ["Prodotto[Intero,Intero]"]
                    and risultato == "Intero"
                )
            )
        )
        if (
            risultato not in (
                "Intero", "Prodotto[Intero,Intero]", "Risultato[Intero,Intero]"
            )
            or (
                any(p["tipo"] != "Intero" for p in parametri)
                and not firma_parametro_risultato
                and not firma_vettore_compatto
                and not firma_prestito
                and not firma_prodotto
                and not firma_esito_prodotto
                and not firma_inoltro_risultato
            )
        ):
            raise ValueError("firma dichiarazione fuori profilo")
        if risultato == "Risultato[Intero,Intero]" and (
            categoria != 1
            or nome == "principale"
            or (
                parametri
                and not firma_produttore_risultato
                and not firma_esito_prodotto
                and not firma_inoltro_risultato
            )
        ):
            raise ValueError("firma risultato fuori profilo")
        if risultato == "Prodotto[Intero,Intero]" and not firma_prodotto:
            raise ValueError("firma prodotto fuori profilo")
        if posizione >= fine_record or documento[posizione] != 0:
            raise ValueError("effetti fuori dal profilo puro")
        posizione += 1
        dimensione_corpo = u32(documento, posizione)
        posizione += 4
        corpo_raw, posizione = segmento(documento, posizione, dimensione_corpo)
        if posizione != fine_record:
            raise ValueError("byte residui nella dichiarazione")
        corpo = decodifica_espressione(
            corpo_raw, [parametro["tipo"] for parametro in parametri]
        )
        if corpo.get("tipo") != risultato:
            raise ValueError("tipo del corpo diverso dal risultato")
        if firma_inoltro_risultato and corpo != {
            "forma": "riferimento",
            "tipo": "Risultato[Intero,Intero]",
            "categoria": "parametro",
            "indice": 0,
        }:
            raise ValueError("corpo dell'inoltratore risultato fuori profilo")
        if firma_produttore_risultato:
            condizione = corpo.get("condizione", {})
            vero = corpo.get("quando_vero", {})
            falso = corpo.get("quando_falso", {})
            riferimento0 = {
                "forma": "riferimento", "tipo": "Intero",
                "categoria": "parametro", "indice": 0,
            }
            riferimento1 = {
                "forma": "riferimento", "tipo": "Intero",
                "categoria": "parametro", "indice": 1,
            }
            unario = len(parametri) == 1
            operandi_attesi = (
                [riferimento0, {"forma": "letterale", "tipo": "Intero", "valore": 0}]
                if unario else [riferimento1, riferimento0]
            )
            if not (
                corpo.get("forma") == "alternativa"
                and condizione.get("forma") == "uguaglianza"
                and condizione.get("operandi") == operandi_attesi
                and vero.get("forma") == "risultato"
                and vero.get("variante") == "successo"
                and vero.get("contenuto", {}).get("forma") == "letterale"
                and falso == {
                    "forma": "risultato", "variante": "errore",
                    "contenuto": riferimento0 if unario else riferimento1,
                    "tipo": "Risultato[Intero,Intero]",
                }
            ):
                raise ValueError("corpo del produttore risultato fuori profilo")
        if firma_parametro_risultato:
            corpo_eliminatore = corpo
            legame_ripiego_calcolato = False
            due_parametri_composti = (
                [parametro["tipo"] for parametro in parametri] in (
                    ["Risultato[Intero,Intero]", "Risultato[Intero,Intero]"],
                    ["Risultato[Intero,Intero]", "Risultato[Intero,Intero]", "Intero"],
                    ["Risultato[Intero,Intero]", "Risultato[Intero,Intero]", "Risultato[Intero,Intero]"],
                )
            )
            if len(parametri) == 1:
                ripiego_atteso = {"forma": "letterale"}
            elif len(parametri) == 2:
                ripiego_atteso = {
                    "forma": "riferimento", "tipo": "Intero",
                    "categoria": "parametro", "indice": 1,
                }
            else:
                somma_attesa = {
                    "forma": "operazione", "operatore": "somma", "tipo": "Intero",
                    "operandi": [
                        {"forma": "riferimento", "tipo": "Intero", "categoria": "parametro", "indice": 1},
                        {"forma": "riferimento", "tipo": "Intero", "categoria": "parametro", "indice": 2},
                    ],
                }
                legame_ripiego_calcolato = (
                    corpo.get("forma") == "legame"
                    and corpo.get("indice") == 0
                    and corpo.get("inizializzatore") == somma_attesa
                    and corpo.get("corpo", {}).get("forma") == "recupero_risultato"
                    and corpo.get("corpo", {}).get("ripiego") == {
                        "forma": "riferimento", "tipo": "Intero",
                        "categoria": "locale", "indice": 0,
                    }
                )
                due_legami_ripiego_calcolato = (
                    corpo.get("forma") == "legame"
                    and corpo.get("indice") == 0
                    and corpo.get("inizializzatore") == somma_attesa
                    and corpo.get("corpo", {}).get("forma") == "legame"
                    and corpo.get("corpo", {}).get("indice") == 1
                    and corpo.get("corpo", {}).get("inizializzatore") == {
                        "forma": "riferimento", "tipo": "Intero",
                        "categoria": "locale", "indice": 0,
                    }
                    and corpo.get("corpo", {}).get("corpo", {}).get("forma")
                    == "recupero_risultato"
                    and corpo.get("corpo", {}).get("corpo", {}).get("ripiego") == {
                        "forma": "riferimento", "tipo": "Intero",
                        "categoria": "locale", "indice": 1,
                    }
                )
                due_calcoli_ripiego = (
                    corpo.get("forma") == "legame"
                    and corpo.get("indice") == 0
                    and corpo.get("inizializzatore") == somma_attesa
                    and corpo.get("corpo", {}).get("forma") == "legame"
                    and corpo.get("corpo", {}).get("indice") == 1
                    and corpo.get("corpo", {}).get("inizializzatore") == {
                        "forma": "operazione", "operatore": "somma", "tipo": "Intero",
                        "operandi": [
                            {"forma": "riferimento", "tipo": "Intero", "categoria": "locale", "indice": 0},
                            {"forma": "riferimento", "tipo": "Intero", "categoria": "parametro", "indice": 2},
                        ],
                    }
                    and corpo.get("corpo", {}).get("corpo", {}).get("forma")
                    == "recupero_risultato"
                    and corpo.get("corpo", {}).get("corpo", {}).get("ripiego") == {
                        "forma": "riferimento", "tipo": "Intero",
                        "categoria": "locale", "indice": 1,
                    }
                )
                riuso_locale_ripiego = (
                    corpo.get("forma") == "legame"
                    and corpo.get("indice") == 0
                    and corpo.get("inizializzatore") == somma_attesa
                    and corpo.get("corpo", {}).get("forma") == "legame"
                    and corpo.get("corpo", {}).get("indice") == 1
                    and corpo.get("corpo", {}).get("inizializzatore") == {
                        "forma": "operazione", "operatore": "somma", "tipo": "Intero",
                        "operandi": [
                            {"forma": "riferimento", "tipo": "Intero", "categoria": "locale", "indice": 0},
                            {"forma": "riferimento", "tipo": "Intero", "categoria": "parametro", "indice": 2},
                        ],
                    }
                    and corpo.get("corpo", {}).get("corpo", {}).get("forma") == "legame"
                    and corpo.get("corpo", {}).get("corpo", {}).get("indice") == 2
                    and corpo.get("corpo", {}).get("corpo", {}).get("inizializzatore") == {
                        "forma": "operazione", "operatore": "somma", "tipo": "Intero",
                        "operandi": [
                            {"forma": "riferimento", "tipo": "Intero", "categoria": "locale", "indice": 0},
                            {"forma": "riferimento", "tipo": "Intero", "categoria": "locale", "indice": 1},
                        ],
                    }
                    and corpo.get("corpo", {}).get("corpo", {}).get("corpo", {}).get("forma")
                    == "recupero_risultato"
                    and corpo.get("corpo", {}).get("corpo", {}).get("corpo", {}).get("ripiego") == {
                        "forma": "riferimento", "tipo": "Intero",
                        "categoria": "locale", "indice": 2,
                    }
                )
                riuso_blocchi_dominati = (
                    corpo.get("forma") == "legame"
                    and corpo.get("indice") == 0
                    and corpo.get("inizializzatore") == somma_attesa
                    and corpo.get("corpo", {}).get("forma") == "legame"
                    and corpo.get("corpo", {}).get("indice") == 1
                    and corpo.get("corpo", {}).get("inizializzatore") == {
                        "forma": "alternativa", "tipo": "Intero",
                        "condizione": {
                            "forma": "uguaglianza", "tipo": "Logico",
                            "operandi": [
                                {"forma": "riferimento", "tipo": "Intero", "categoria": "parametro", "indice": 2},
                                {"forma": "letterale", "tipo": "Intero", "valore": 2},
                            ],
                        },
                        "quando_vero": {
                            "forma": "operazione", "operatore": "somma", "tipo": "Intero",
                            "operandi": [
                                {"forma": "riferimento", "tipo": "Intero", "categoria": "locale", "indice": 0},
                                {"forma": "riferimento", "tipo": "Intero", "categoria": "parametro", "indice": 2},
                            ],
                        },
                        "quando_falso": {
                            "forma": "operazione", "operatore": "somma", "tipo": "Intero",
                            "operandi": [
                                {"forma": "riferimento", "tipo": "Intero", "categoria": "locale", "indice": 0},
                                {"forma": "riferimento", "tipo": "Intero", "categoria": "parametro", "indice": 1},
                            ],
                        },
                    }
                    and corpo.get("corpo", {}).get("corpo", {}).get("forma")
                    == "recupero_risultato"
                    and corpo.get("corpo", {}).get("corpo", {}).get("ripiego") == {
                        "forma": "riferimento", "tipo": "Intero",
                        "categoria": "locale", "indice": 1,
                    }
                )
                unione_post_ramo = (
                    corpo.get("forma") == "legame"
                    and corpo.get("indice") == 0
                    and corpo.get("inizializzatore") == somma_attesa
                    and corpo.get("corpo", {}).get("forma") == "legame"
                    and corpo.get("corpo", {}).get("indice") == 1
                    and corpo.get("corpo", {}).get("inizializzatore") == {
                        "forma": "alternativa", "tipo": "Intero",
                        "condizione": {
                            "forma": "uguaglianza", "tipo": "Logico",
                            "operandi": [
                                {"forma": "riferimento", "tipo": "Intero", "categoria": "parametro", "indice": 2},
                                {"forma": "riferimento", "tipo": "Intero", "categoria": "parametro", "indice": 1},
                            ],
                        },
                        "quando_vero": {
                            "forma": "operazione", "operatore": "somma", "tipo": "Intero",
                            "operandi": [
                                {"forma": "riferimento", "tipo": "Intero", "categoria": "locale", "indice": 0},
                                {"forma": "riferimento", "tipo": "Intero", "categoria": "parametro", "indice": 2},
                            ],
                        },
                        "quando_falso": {
                            "forma": "operazione", "operatore": "somma", "tipo": "Intero",
                            "operandi": [
                                {"forma": "riferimento", "tipo": "Intero", "categoria": "locale", "indice": 0},
                                {"forma": "riferimento", "tipo": "Intero", "categoria": "parametro", "indice": 1},
                            ],
                        },
                    }
                    and corpo.get("corpo", {}).get("corpo", {}).get("forma") == "legame"
                    and corpo.get("corpo", {}).get("corpo", {}).get("indice") == 2
                    and corpo.get("corpo", {}).get("corpo", {}).get("inizializzatore") == {
                        "forma": "operazione", "operatore": "somma", "tipo": "Intero",
                        "operandi": [
                            {"forma": "riferimento", "tipo": "Intero", "categoria": "locale", "indice": 1},
                            {"forma": "riferimento", "tipo": "Intero", "categoria": "parametro", "indice": 2},
                        ],
                    }
                    and corpo.get("corpo", {}).get("corpo", {}).get("corpo", {}).get("forma")
                    == "recupero_risultato"
                    and corpo.get("corpo", {}).get("corpo", {}).get("corpo", {}).get("ripiego") == {
                        "forma": "riferimento", "tipo": "Intero",
                        "categoria": "locale", "indice": 2,
                    }
                )
                riuso_post_unione = (
                    corpo.get("forma") == "legame"
                    and corpo.get("indice") == 0
                    and corpo.get("inizializzatore") == somma_attesa
                    and corpo.get("corpo", {}).get("forma") == "legame"
                    and corpo.get("corpo", {}).get("indice") == 1
                    and corpo.get("corpo", {}).get("inizializzatore") == {
                        "forma": "alternativa", "tipo": "Intero",
                        "condizione": {
                            "forma": "uguaglianza", "tipo": "Logico",
                            "operandi": [
                                {"forma": "riferimento", "tipo": "Intero", "categoria": "parametro", "indice": 2},
                                {"forma": "riferimento", "tipo": "Intero", "categoria": "parametro", "indice": 1},
                            ],
                        },
                        "quando_vero": {
                            "forma": "operazione", "operatore": "somma", "tipo": "Intero",
                            "operandi": [
                                {"forma": "riferimento", "tipo": "Intero", "categoria": "locale", "indice": 0},
                                {"forma": "riferimento", "tipo": "Intero", "categoria": "parametro", "indice": 2},
                            ],
                        },
                        "quando_falso": {
                            "forma": "riferimento", "tipo": "Intero",
                            "categoria": "locale", "indice": 0,
                        },
                    }
                    and corpo.get("corpo", {}).get("corpo", {}).get("forma") == "legame"
                    and corpo.get("corpo", {}).get("corpo", {}).get("indice") == 2
                    and corpo.get("corpo", {}).get("corpo", {}).get("inizializzatore") == {
                        "forma": "operazione", "operatore": "somma", "tipo": "Intero",
                        "operandi": [
                            {"forma": "riferimento", "tipo": "Intero", "categoria": "locale", "indice": 1},
                            {"forma": "riferimento", "tipo": "Intero", "categoria": "parametro", "indice": 2},
                        ],
                    }
                    and corpo.get("corpo", {}).get("corpo", {}).get("corpo", {}).get("forma") == "legame"
                    and corpo.get("corpo", {}).get("corpo", {}).get("corpo", {}).get("indice") == 3
                    and corpo.get("corpo", {}).get("corpo", {}).get("corpo", {}).get("inizializzatore") == {
                        "forma": "operazione", "operatore": "somma", "tipo": "Intero",
                        "operandi": [
                            {"forma": "riferimento", "tipo": "Intero", "categoria": "locale", "indice": 1},
                            {"forma": "riferimento", "tipo": "Intero", "categoria": "locale", "indice": 2},
                        ],
                    }
                    and corpo.get("corpo", {}).get("corpo", {}).get("corpo", {}).get("corpo", {}).get("forma")
                    == "recupero_risultato"
                    and corpo.get("corpo", {}).get("corpo", {}).get("corpo", {}).get("corpo", {}).get("ripiego") == {
                        "forma": "riferimento", "tipo": "Intero",
                        "categoria": "locale", "indice": 3,
                    }
                )
                condizione_due_componenti = {
                    "forma": "uguaglianza", "tipo": "Logico",
                    "operandi": [
                        {
                            "forma": "riferimento", "tipo": "Intero",
                            "categoria": "parametro", "indice": 2,
                        },
                        {
                            "forma": "riferimento", "tipo": "Intero",
                            "categoria": "parametro", "indice": 1,
                        },
                    ],
                }
                due_componenti_unione = (
                    corpo.get("forma") == "legame"
                    and corpo.get("indice") == 0
                    and corpo.get("inizializzatore") == {
                        "forma": "alternativa", "tipo": "Intero",
                        "condizione": condizione_due_componenti,
                        "quando_vero": {
                            "forma": "riferimento", "tipo": "Intero",
                            "categoria": "parametro", "indice": 1,
                        },
                        "quando_falso": {
                            "forma": "operazione", "operatore": "somma",
                            "tipo": "Intero",
                            "operandi": [
                                {
                                    "forma": "riferimento", "tipo": "Intero",
                                    "categoria": "parametro", "indice": 1,
                                },
                                {
                                    "forma": "riferimento", "tipo": "Intero",
                                    "categoria": "parametro", "indice": 2,
                                },
                            ],
                        },
                    }
                    and corpo.get("corpo", {}).get("forma") == "legame"
                    and corpo.get("corpo", {}).get("indice") == 1
                    and corpo.get("corpo", {}).get("inizializzatore") == {
                        "forma": "alternativa", "tipo": "Intero",
                        "condizione": condizione_due_componenti,
                        "quando_vero": {
                            "forma": "riferimento", "tipo": "Intero",
                            "categoria": "parametro", "indice": 2,
                        },
                        "quando_falso": {
                            "forma": "riferimento", "tipo": "Intero",
                            "categoria": "parametro", "indice": 1,
                        },
                    }
                    and corpo.get("corpo", {}).get("corpo", {}).get("forma")
                    == "legame"
                    and corpo.get("corpo", {}).get("corpo", {}).get("indice") == 2
                    and corpo.get("corpo", {}).get("corpo", {}).get(
                        "inizializzatore"
                    ) == {
                        "forma": "operazione", "operatore": "somma",
                        "tipo": "Intero",
                        "operandi": [
                            {
                                "forma": "riferimento", "tipo": "Intero",
                                "categoria": "locale", "indice": 0,
                            },
                            {
                                "forma": "riferimento", "tipo": "Intero",
                                "categoria": "locale", "indice": 1,
                            },
                        ],
                    }
                    and corpo.get("corpo", {}).get("corpo", {}).get(
                        "corpo", {}
                    ).get("forma") == "legame"
                    and corpo.get("corpo", {}).get("corpo", {}).get(
                        "corpo", {}
                    ).get("indice") == 3
                    and corpo.get("corpo", {}).get("corpo", {}).get(
                        "corpo", {}
                    ).get("inizializzatore") == {
                        "forma": "operazione", "operatore": "somma",
                        "tipo": "Intero",
                        "operandi": [
                            {
                                "forma": "riferimento", "tipo": "Intero",
                                "categoria": "locale", "indice": 0,
                            },
                            {
                                "forma": "riferimento", "tipo": "Intero",
                                "categoria": "locale", "indice": 2,
                            },
                        ],
                    }
                    and corpo.get("corpo", {}).get("corpo", {}).get(
                        "corpo", {}
                    ).get("corpo", {}).get("forma") == "recupero_risultato"
                    and corpo.get("corpo", {}).get("corpo", {}).get(
                        "corpo", {}
                    ).get("corpo", {}).get("ripiego") == {
                        "forma": "riferimento", "tipo": "Intero",
                        "categoria": "locale", "indice": 3,
                    }
                )
                if riuso_post_unione or due_componenti_unione:
                    corpo_eliminatore = corpo["corpo"]["corpo"]["corpo"]["corpo"]
                    ripiego_atteso = {
                        "forma": "riferimento", "tipo": "Intero",
                        "categoria": "locale", "indice": 3,
                    }
                elif riuso_locale_ripiego or unione_post_ramo:
                    corpo_eliminatore = corpo["corpo"]["corpo"]["corpo"]
                    ripiego_atteso = {
                        "forma": "riferimento", "tipo": "Intero",
                        "categoria": "locale", "indice": 2,
                    }
                elif (
                    due_legami_ripiego_calcolato
                    or due_calcoli_ripiego
                    or riuso_blocchi_dominati
                ):
                    corpo_eliminatore = corpo["corpo"]["corpo"]
                    ripiego_atteso = {
                        "forma": "riferimento", "tipo": "Intero",
                        "categoria": "locale", "indice": 1,
                    }
                elif legame_ripiego_calcolato:
                    corpo_eliminatore = corpo["corpo"]
                    ripiego_atteso = {
                        "forma": "riferimento", "tipo": "Intero",
                        "categoria": "locale", "indice": 0,
                    }
                else:
                    ripiego_atteso = somma_attesa
            ripiego_effettivo = corpo_eliminatore.get("ripiego", {})
            if due_parametri_composti:
                ripiego_secondo_valido = (
                    ripiego_effettivo.get("forma") == "recupero_risultato"
                    and ripiego_effettivo.get("risultato") == {
                        "forma": "riferimento",
                        "tipo": "Risultato[Intero,Intero]",
                        "categoria": "parametro", "indice": 1,
                    }
                )
                if len(parametri) == 3 and parametri[2]["tipo"] == "Risultato[Intero,Intero]":
                    ripiego_terzo = ripiego_effettivo.get("ripiego", {})
                    ripiego_valido = (
                        ripiego_secondo_valido
                        and ripiego_terzo.get("forma") == "recupero_risultato"
                        and ripiego_terzo.get("risultato") == {
                            "forma": "riferimento",
                            "tipo": "Risultato[Intero,Intero]",
                            "categoria": "parametro", "indice": 2,
                        }
                        and ripiego_terzo.get("ripiego", {}).get("forma")
                        == "letterale"
                    )
                else:
                    ripiego_valido = (
                        ripiego_secondo_valido
                        and (
                        (
                            len(parametri) == 2
                            and ripiego_effettivo.get("ripiego", {}).get("forma")
                            == "letterale"
                        )
                        or (
                            len(parametri) == 3
                            and ripiego_effettivo.get("ripiego") == {
                                "forma": "riferimento", "tipo": "Intero",
                                "categoria": "parametro", "indice": 2,
                            }
                        )
                    )
                    )
            else:
                ripiego_valido = (
                    ripiego_effettivo.get("forma") == "letterale"
                    if len(parametri) == 1
                    else ripiego_effettivo == ripiego_atteso
                )
            if not (
                corpo_eliminatore.get("forma") == "recupero_risultato"
                and corpo_eliminatore.get("risultato") == {
                    "forma": "riferimento", "tipo": "Risultato[Intero,Intero]",
                    "categoria": "parametro", "indice": 0,
                }
                and ripiego_valido
            ):
                raise ValueError("eliminatore di risultato fuori profilo")
        if contiene_legame_risultato(corpo):
            recupero = corpo.get("corpo", {})
            riferimento = recupero.get("risultato", {})
            inizializzatore_risultato = corpo.get("inizializzatore", {})
            secondo_legame = corpo.get("corpo", {})
            inizializzatore_secondo = secondo_legame.get("inizializzatore", {})
            recupero_doppio = secondo_legame.get("corpo", {})
            recupero_secondario = recupero_doppio.get("ripiego", {})

            def applicazione_produttrice(nodo: dict[str, Any]) -> bool:
                argomenti = nodo.get("argomenti", [])
                firma = nodo.get("firma", {})
                return (
                    nodo.get("forma") == "applicazione"
                    and (
                        (
                            argomenti == []
                            and firma.get("parametri") == []
                        )
                        or (
                            len(argomenti) == 1
                            and argomenti[0].get("forma") == "letterale"
                            and argomenti[0].get("tipo") == "Intero"
                            and firma.get("parametri") == ["Intero"]
                        )
                        or (
                            len(argomenti) == 2
                            and all(
                                argomento.get("forma") == "letterale"
                                and argomento.get("tipo") == "Intero"
                                for argomento in argomenti
                            )
                            and firma.get("parametri") == ["Intero", "Intero"]
                        )
                        or (
                            len(argomenti) == 2
                            and argomenti[0].get("forma") == "letterale"
                            and argomenti[0].get("tipo") == "Intero"
                            and argomenti[1].get("forma") == "applicazione"
                            and argomenti[1].get("tipo") == "Intero"
                            and (
                                (
                                    argomenti[1].get("firma") == {
                                        "parametri": [], "risultato": "Intero",
                                    }
                                    and not argomenti[1].get("argomenti", [])
                                )
                                or (
                                    argomenti[1].get("firma") == {
                                        "parametri": ["Intero"], "risultato": "Intero",
                                    }
                                    and len(argomenti[1].get("argomenti", [])) == 1
                                    and argomenti[1]["argomenti"][0].get("forma")
                                    == "letterale"
                                    and argomenti[1]["argomenti"][0].get("tipo")
                                    == "Intero"
                                )
                            )
                            and firma.get("parametri") == ["Intero", "Intero"]
                        )
                    )
                    and firma.get("risultato")
                    == "Risultato[Intero,Intero]"
                )

            primo_misura = corpo.get("corpo", {})
            secondo_misura = primo_misura.get("corpo", {})
            finale_misura = secondo_misura.get("corpo", {})
            inizializzatore_misura = corpo.get("inizializzatore", {})
            inizializzatore_primo_misura = primo_misura.get(
                "inizializzatore", {}
            )
            inizializzatore_secondo_misura = secondo_misura.get(
                "inizializzatore", {}
            )

            def osservazione_della_misura(
                nodo: dict[str, Any], indice_controllo: int,
                indice_osservatore: int,
                indice_misura: int = 0,
            ) -> bool:
                argomenti = nodo.get("argomenti", [])
                if (
                    nodo.get("forma") != "applicazione"
                    or nodo.get("_indice") != indice_controllo
                    or nodo.get("firma") != {
                        "parametri": ["Intero", "Intero"],
                        "risultato": "Risultato[Intero,Intero]",
                    }
                    or len(argomenti) != 2
                    or argomenti[0].get("forma") != "letterale"
                    or argomenti[0].get("tipo") != "Intero"
                ):
                    return False
                osservazione = argomenti[1]
                return (
                    osservazione.get("forma") == "applicazione"
                    and osservazione.get("_indice") == indice_osservatore
                    and osservazione.get("firma") == {
                        "parametri": ["Intero"], "risultato": "Intero",
                    }
                    and osservazione.get("argomenti") == [{
                        "forma": "riferimento", "tipo": "Intero",
                        "categoria": "locale", "indice": indice_misura,
                    }]
                )

            misura_locale_osservata = (
                nome == "principale"
                and risultato == "Intero"
                and arita == 0
                and corpo.get("indice") == 0
                and inizializzatore_misura.get("forma") == "operazione"
                and inizializzatore_misura.get("operatore") == "somma"
                and inizializzatore_misura.get("tipo") == "Intero"
                and len(inizializzatore_misura.get("operandi", [])) == 2
                and all(
                    operando.get("forma") == "letterale"
                    and operando.get("tipo") == "Intero"
                    for operando in inizializzatore_misura.get("operandi", [])
                )
                and primo_misura.get("forma") == "legame"
                and primo_misura.get("indice") == 1
                and inizializzatore_primo_misura.get("tipo")
                == "Risultato[Intero,Intero]"
                and osservazione_della_misura(
                    inizializzatore_primo_misura, 2, 0
                )
                and secondo_misura.get("forma") == "legame"
                and secondo_misura.get("indice") == 2
                and inizializzatore_secondo_misura.get("tipo")
                == "Risultato[Intero,Intero]"
                and osservazione_della_misura(
                    inizializzatore_secondo_misura, 3, 1
                )
                and finale_misura.get("forma") == "applicazione"
                and finale_misura.get("_indice") == 4
                and finale_misura.get("firma", {}).get("parametri") == [
                    "Risultato[Intero,Intero]",
                    "Risultato[Intero,Intero]",
                    "Intero",
                ]
                and finale_misura.get("firma", {}).get("risultato") == "Intero"
                and finale_misura.get("argomenti", [])[:2] == [
                    {
                        "forma": "riferimento",
                        "tipo": "Risultato[Intero,Intero]",
                        "categoria": "locale", "indice": 1,
                    },
                    {
                        "forma": "riferimento",
                        "tipo": "Risultato[Intero,Intero]",
                        "categoria": "locale", "indice": 2,
                    },
                ]
                and len(finale_misura.get("argomenti", [])) == 3
                and finale_misura["argomenti"][2].get("forma") == "letterale"
                and finale_misura["argomenti"][2].get("tipo") == "Intero"
            )

            def osservazione_coordinatrice(
                nodo: dict[str, Any], indice_controllo: int,
                indice_osservatore: int, atteso: dict[str, Any],
                osservato: dict[str, Any],
            ) -> bool:
                argomenti = nodo.get("argomenti", [])
                if (
                    nodo.get("forma") != "applicazione"
                    or nodo.get("_indice") != indice_controllo
                    or nodo.get("firma") != {
                        "parametri": ["Intero", "Intero"],
                        "risultato": "Risultato[Intero,Intero]",
                    }
                    or len(argomenti) != 2
                    or argomenti[0] != atteso
                ):
                    return False
                osservazione = argomenti[1]
                return (
                    osservazione.get("forma") == "applicazione"
                    and osservazione.get("_indice") == indice_osservatore
                    and osservazione.get("firma") == {
                        "parametri": ["Intero"], "risultato": "Intero",
                    }
                    and osservazione.get("argomenti") == [osservato]
                )

            riferimento_parametro_base = {
                "forma": "riferimento", "tipo": "Intero",
                "categoria": "parametro", "indice": 0,
            }
            riferimento_locale_misura = {
                "forma": "riferimento", "tipo": "Intero",
                "categoria": "locale", "indice": 0,
            }
            misura_parametro_coordinatrice = (
                nome != "principale"
                and risultato == "Intero"
                and arita == 1
                and parametri[0].get("tipo") == "Intero"
                and corpo.get("indice") == 0
                and inizializzatore_misura.get("forma") == "operazione"
                and inizializzatore_misura.get("operatore") == "somma"
                and inizializzatore_misura.get("tipo") == "Intero"
                and inizializzatore_misura.get("operandi") == [
                    riferimento_parametro_base, riferimento_parametro_base,
                ]
                and primo_misura.get("forma") == "legame"
                and primo_misura.get("indice") == 1
                and osservazione_coordinatrice(
                    inizializzatore_primo_misura, 2, 0,
                    riferimento_parametro_base, riferimento_locale_misura,
                )
                and secondo_misura.get("forma") == "legame"
                and secondo_misura.get("indice") == 2
                and osservazione_coordinatrice(
                    inizializzatore_secondo_misura, 3, 1,
                    riferimento_locale_misura, riferimento_locale_misura,
                )
                and finale_misura.get("forma") == "applicazione"
                and finale_misura.get("_indice") == 4
                and finale_misura.get("firma", {}).get("parametri") == [
                    "Risultato[Intero,Intero]",
                    "Risultato[Intero,Intero]",
                    "Intero",
                ]
                and finale_misura.get("firma", {}).get("risultato") == "Intero"
                and finale_misura.get("argomenti", [])[:2] == [
                    {
                        "forma": "riferimento",
                        "tipo": "Risultato[Intero,Intero]",
                        "categoria": "locale", "indice": 1,
                    },
                    {
                        "forma": "riferimento",
                        "tipo": "Risultato[Intero,Intero]",
                        "categoria": "locale", "indice": 2,
                    },
                ]
                and len(finale_misura.get("argomenti", [])) == 3
                and finale_misura["argomenti"][2].get("forma") == "letterale"
                and finale_misura["argomenti"][2].get("tipo") == "Intero"
            )

            primo_diretto = corpo
            secondo_diretto = primo_diretto.get("corpo", {})
            finale_diretto = secondo_diretto.get("corpo", {})
            sequenza_diretta_coordinatrice = (
                nome != "principale"
                and risultato == "Intero"
                and arita == 1
                and parametri[0].get("tipo") == "Intero"
                and primo_diretto.get("forma") == "legame"
                and primo_diretto.get("indice") == 0
                and osservazione_coordinatrice(
                    primo_diretto.get("inizializzatore", {}), 2, 0,
                    riferimento_parametro_base, riferimento_parametro_base,
                )
                and secondo_diretto.get("forma") == "legame"
                and secondo_diretto.get("indice") == 1
                and osservazione_coordinatrice(
                    secondo_diretto.get("inizializzatore", {}), 3, 1,
                    riferimento_parametro_base, riferimento_parametro_base,
                )
                and finale_diretto.get("forma") == "applicazione"
                and finale_diretto.get("_indice") == 4
                and finale_diretto.get("firma", {}).get("parametri") == [
                    "Risultato[Intero,Intero]",
                    "Risultato[Intero,Intero]",
                    "Intero",
                ]
                and finale_diretto.get("firma", {}).get("risultato") == "Intero"
                and finale_diretto.get("argomenti", [])[:2] == [
                    {
                        "forma": "riferimento",
                        "tipo": "Risultato[Intero,Intero]",
                        "categoria": "locale", "indice": 0,
                    },
                    {
                        "forma": "riferimento",
                        "tipo": "Risultato[Intero,Intero]",
                        "categoria": "locale", "indice": 1,
                    },
                ]
                and len(finale_diretto.get("argomenti", [])) == 3
                and finale_diretto["argomenti"][2].get("forma") == "letterale"
                and finale_diretto["argomenti"][2].get("tipo") == "Intero"
            )

            riferimento_parametro_prodotto = {
                "forma": "riferimento", "tipo": "Prodotto[Intero,Intero]",
                "categoria": "parametro", "indice": 0,
            }
            riferimento_locale_strutturato = {
                "forma": "riferimento", "tipo": "Intero",
                "categoria": "locale", "indice": 0,
            }
            misura_strutturata = corpo
            primo_strutturato = misura_strutturata.get("corpo", {})
            secondo_strutturato = primo_strutturato.get("corpo", {})
            finale_strutturato = secondo_strutturato.get("corpo", {})
            accesso_strutturato = misura_strutturata.get("inizializzatore", {})
            sequenza_strutturata_coordinatrice = (
                nome != "principale"
                and risultato == "Intero"
                and arita == 1
                and parametri[0].get("tipo") == "Prodotto[Intero,Intero]"
                and misura_strutturata.get("forma") == "legame"
                and misura_strutturata.get("indice") == 0
                and accesso_strutturato.get("forma") == "accesso_totalizzato"
                and accesso_strutturato.get("struttura")
                == riferimento_parametro_prodotto
                and accesso_strutturato.get("indice", {}).get("forma")
                == "letterale"
                and accesso_strutturato.get("indice", {}).get("valore") in (0, 1)
                and accesso_strutturato.get("ripiego", {}).get("forma")
                == "letterale"
                and primo_strutturato.get("forma") == "legame"
                and primo_strutturato.get("indice") == 1
                and osservazione_coordinatrice(
                    primo_strutturato.get("inizializzatore", {}), 2, 0,
                    riferimento_locale_strutturato,
                    riferimento_locale_strutturato,
                )
                and secondo_strutturato.get("forma") == "legame"
                and secondo_strutturato.get("indice") == 2
                and osservazione_coordinatrice(
                    secondo_strutturato.get("inizializzatore", {}), 3, 1,
                    riferimento_locale_strutturato,
                    riferimento_locale_strutturato,
                )
                and finale_strutturato.get("forma") == "applicazione"
                and finale_strutturato.get("_indice") == 4
                and finale_strutturato.get("firma", {}).get("parametri") == [
                    "Risultato[Intero,Intero]",
                    "Risultato[Intero,Intero]",
                    "Intero",
                ]
                and finale_strutturato.get("firma", {}).get("risultato")
                == "Intero"
                and finale_strutturato.get("argomenti", [])[:2] == [
                    {
                        "forma": "riferimento",
                        "tipo": "Risultato[Intero,Intero]",
                        "categoria": "locale", "indice": 1,
                    },
                    {
                        "forma": "riferimento",
                        "tipo": "Risultato[Intero,Intero]",
                        "categoria": "locale", "indice": 2,
                    },
                ]
                and len(finale_strutturato.get("argomenti", [])) == 3
                and finale_strutturato["argomenti"][2].get("forma")
                == "letterale"
                and finale_strutturato["argomenti"][2].get("tipo") == "Intero"
            )

            prima_componente = corpo
            seconda_componente = prima_componente.get("corpo", {})
            primo_due_componenti = seconda_componente.get("corpo", {})
            secondo_due_componenti = primo_due_componenti.get("corpo", {})
            finale_due_componenti = secondo_due_componenti.get("corpo", {})
            riferimento_locale_prima_componente = {
                "forma": "riferimento", "tipo": "Intero",
                "categoria": "locale", "indice": 0,
            }
            riferimento_locale_seconda_componente = {
                "forma": "riferimento", "tipo": "Intero",
                "categoria": "locale", "indice": 1,
            }

            def proiezione_componente(nodo: dict[str, Any], indice: int) -> bool:
                return (
                    nodo.get("forma") == "accesso_totalizzato"
                    and nodo.get("struttura") == riferimento_parametro_prodotto
                    and nodo.get("indice", {}).get("forma") == "letterale"
                    and nodo.get("indice", {}).get("tipo") == "Intero"
                    and nodo.get("indice", {}).get("valore") == indice
                    and nodo.get("ripiego", {}).get("forma") == "letterale"
                    and nodo.get("ripiego", {}).get("tipo") == "Intero"
                    and nodo.get("ripiego", {}).get("valore") == 0
                )

            sequenza_due_componenti_coordinatrice = (
                nome != "principale"
                and risultato == "Intero"
                and arita == 1
                and parametri[0].get("tipo") == "Prodotto[Intero,Intero]"
                and prima_componente.get("forma") == "legame"
                and prima_componente.get("indice") == 0
                and proiezione_componente(
                    prima_componente.get("inizializzatore", {}), 0,
                )
                and seconda_componente.get("forma") == "legame"
                and seconda_componente.get("indice") == 1
                and proiezione_componente(
                    seconda_componente.get("inizializzatore", {}), 1,
                )
                and primo_due_componenti.get("forma") == "legame"
                and primo_due_componenti.get("indice") == 2
                and osservazione_coordinatrice(
                    primo_due_componenti.get("inizializzatore", {}), 2, 0,
                    riferimento_locale_prima_componente,
                    riferimento_locale_prima_componente,
                )
                and secondo_due_componenti.get("forma") == "legame"
                and secondo_due_componenti.get("indice") == 3
                and osservazione_coordinatrice(
                    secondo_due_componenti.get("inizializzatore", {}), 3, 1,
                    riferimento_locale_seconda_componente,
                    riferimento_locale_seconda_componente,
                )
                and finale_due_componenti.get("forma") == "applicazione"
                and finale_due_componenti.get("_indice") == 4
                and finale_due_componenti.get("firma", {}).get("parametri") == [
                    "Risultato[Intero,Intero]",
                    "Risultato[Intero,Intero]",
                    "Intero",
                ]
                and finale_due_componenti.get("firma", {}).get("risultato")
                == "Intero"
                and finale_due_componenti.get("argomenti") == [
                    {
                        "forma": "riferimento",
                        "tipo": "Risultato[Intero,Intero]",
                        "categoria": "locale", "indice": 2,
                    },
                    {
                        "forma": "riferimento",
                        "tipo": "Risultato[Intero,Intero]",
                        "categoria": "locale", "indice": 3,
                    },
                    riferimento_locale_prima_componente,
                ]
            )
            sequenza_esito_diagnostico = (
                nome != "principale"
                and risultato == "Risultato[Intero,Intero]"
                and arita == 1
                and parametri[0].get("tipo") == "Prodotto[Intero,Intero]"
                and prima_componente.get("forma") == "legame"
                and prima_componente.get("indice") == 0
                and proiezione_componente(
                    prima_componente.get("inizializzatore", {}), 0,
                )
                and seconda_componente.get("forma") == "legame"
                and seconda_componente.get("indice") == 1
                and proiezione_componente(
                    seconda_componente.get("inizializzatore", {}), 1,
                )
                and primo_due_componenti.get("forma") == "legame"
                and primo_due_componenti.get("indice") == 2
                and osservazione_coordinatrice(
                    primo_due_componenti.get("inizializzatore", {}), 2, 0,
                    riferimento_locale_prima_componente,
                    riferimento_locale_prima_componente,
                )
                and secondo_due_componenti.get("forma") == "legame"
                and secondo_due_componenti.get("indice") == 3
                and osservazione_coordinatrice(
                    secondo_due_componenti.get("inizializzatore", {}), 3, 1,
                    riferimento_locale_seconda_componente,
                    riferimento_locale_seconda_componente,
                )
                and finale_due_componenti.get("forma") == "alternativa"
                and finale_due_componenti.get("tipo")
                == "Risultato[Intero,Intero]"
                and finale_due_componenti.get("condizione") == {
                    "forma": "uguaglianza", "tipo": "Logico",
                    "operandi": [
                        riferimento_locale_prima_componente,
                        riferimento_locale_seconda_componente,
                    ],
                }
                and finale_due_componenti.get("quando_vero") == {
                    "forma": "riferimento",
                    "tipo": "Risultato[Intero,Intero]",
                    "categoria": "locale", "indice": 2,
                }
                and finale_due_componenti.get("quando_falso") == {
                    "forma": "riferimento",
                    "tipo": "Risultato[Intero,Intero]",
                    "categoria": "locale", "indice": 3,
                }
            )

            misura_dipendente = corpo.get("corpo", {})
            primo_dipendente = misura_dipendente.get("corpo", {})
            secondo_dipendente = primo_dipendente.get("corpo", {})
            finale_dipendente = secondo_dipendente.get("corpo", {})
            inizializzatore_base = corpo.get("inizializzatore", {})
            inizializzatore_dipendente = misura_dipendente.get(
                "inizializzatore", {}
            )
            inizializzatore_primo_dipendente = primo_dipendente.get(
                "inizializzatore", {}
            )
            inizializzatore_secondo_dipendente = secondo_dipendente.get(
                "inizializzatore", {}
            )
            valore_base = inizializzatore_base.get("valore", 65536)
            misura_locale_dipendente_osservata = (
                nome == "principale"
                and risultato == "Intero"
                and arita == 0
                and corpo.get("indice") == 0
                and inizializzatore_base.get("forma") == "letterale"
                and inizializzatore_base.get("tipo") == "Intero"
                and isinstance(valore_base, int)
                and 0 <= valore_base <= 32767
                and misura_dipendente.get("forma") == "legame"
                and misura_dipendente.get("indice") == 1
                and inizializzatore_dipendente.get("forma") == "operazione"
                and inizializzatore_dipendente.get("operatore") == "somma"
                and inizializzatore_dipendente.get("tipo") == "Intero"
                and inizializzatore_dipendente.get("operandi") == [
                    {
                        "forma": "riferimento", "tipo": "Intero",
                        "categoria": "locale", "indice": 0,
                    },
                    {
                        "forma": "riferimento", "tipo": "Intero",
                        "categoria": "locale", "indice": 0,
                    },
                ]
                and primo_dipendente.get("forma") == "legame"
                and primo_dipendente.get("indice") == 2
                and inizializzatore_primo_dipendente.get("tipo")
                == "Risultato[Intero,Intero]"
                and osservazione_della_misura(
                    inizializzatore_primo_dipendente, 2, 0, 1
                )
                and inizializzatore_primo_dipendente.get(
                    "argomenti", [{}]
                )[0].get("valore") == valore_base
                and secondo_dipendente.get("forma") == "legame"
                and secondo_dipendente.get("indice") == 3
                and inizializzatore_secondo_dipendente.get("tipo")
                == "Risultato[Intero,Intero]"
                and osservazione_della_misura(
                    inizializzatore_secondo_dipendente, 3, 1, 1
                )
                and inizializzatore_secondo_dipendente.get(
                    "argomenti", [{}]
                )[0].get("valore") == valore_base * 2
                and finale_dipendente.get("forma") == "applicazione"
                and finale_dipendente.get("_indice") == 4
                and finale_dipendente.get("firma", {}).get("parametri") == [
                    "Risultato[Intero,Intero]",
                    "Risultato[Intero,Intero]",
                    "Intero",
                ]
                and finale_dipendente.get("firma", {}).get("risultato")
                == "Intero"
                and finale_dipendente.get("argomenti", [])[:2] == [
                    {
                        "forma": "riferimento",
                        "tipo": "Risultato[Intero,Intero]",
                        "categoria": "locale", "indice": 2,
                    },
                    {
                        "forma": "riferimento",
                        "tipo": "Risultato[Intero,Intero]",
                        "categoria": "locale", "indice": 3,
                    },
                ]
                and len(finale_dipendente.get("argomenti", [])) == 3
                and finale_dipendente["argomenti"][2].get("forma")
                == "letterale"
                and finale_dipendente["argomenti"][2].get("tipo") == "Intero"
            )

            due_risultati_locali = (
                nome == "principale"
                and risultato == "Intero"
                and arita == 0
                and corpo.get("indice") == 0
                and inizializzatore_risultato.get("tipo")
                == "Risultato[Intero,Intero]"
                and inizializzatore_risultato.get("forma") == "applicazione"
                and inizializzatore_risultato.get("argomenti") == []
                and inizializzatore_risultato.get("firma") == {
                    "parametri": [], "risultato": "Risultato[Intero,Intero]",
                }
                and secondo_legame.get("forma") == "legame"
                and secondo_legame.get("indice") == 1
                and inizializzatore_secondo.get("tipo")
                == "Risultato[Intero,Intero]"
                and inizializzatore_secondo.get("forma") == "applicazione"
                and inizializzatore_secondo.get("argomenti") == []
                and inizializzatore_secondo.get("firma") == {
                    "parametri": [], "risultato": "Risultato[Intero,Intero]",
                }
                and inizializzatore_risultato.get("_indice")
                != inizializzatore_secondo.get("_indice")
                and recupero_doppio.get("forma") == "recupero_risultato"
                and recupero_doppio.get("risultato") == {
                    "forma": "riferimento", "tipo": "Risultato[Intero,Intero]",
                    "categoria": "locale", "indice": 0,
                }
                and recupero_secondario.get("forma") == "recupero_risultato"
                and recupero_secondario.get("risultato") == {
                    "forma": "riferimento", "tipo": "Risultato[Intero,Intero]",
                    "categoria": "locale", "indice": 1,
                }
                and recupero_secondario.get("ripiego", {}).get("forma")
                == "letterale"
            )
            passaggio_due_risultati = (
                nome == "principale"
                and risultato == "Intero"
                and arita == 0
                and corpo.get("indice") == 0
                and inizializzatore_risultato.get("tipo")
                == "Risultato[Intero,Intero]"
                and applicazione_produttrice(inizializzatore_risultato)
                and secondo_legame.get("forma") == "legame"
                and secondo_legame.get("indice") == 1
                and inizializzatore_secondo.get("tipo")
                == "Risultato[Intero,Intero]"
                and applicazione_produttrice(inizializzatore_secondo)
                and len(inizializzatore_risultato.get("argomenti", []))
                == len(inizializzatore_secondo.get("argomenti", []))
                and [
                    argomento.get("forma")
                    for argomento in inizializzatore_risultato.get("argomenti", [])
                ]
                == [
                    argomento.get("forma")
                    for argomento in inizializzatore_secondo.get("argomenti", [])
                ]
                and (
                    len(inizializzatore_risultato.get("argomenti", [])) != 2
                    or inizializzatore_risultato["argomenti"][1].get("forma")
                    != "applicazione"
                    or inizializzatore_risultato["argomenti"][1].get("_indice")
                    != inizializzatore_secondo["argomenti"][1].get("_indice")
                )
                and inizializzatore_risultato.get("_indice")
                != inizializzatore_secondo.get("_indice")
                and recupero_doppio.get("forma") == "applicazione"
                and recupero_doppio.get("firma", {}).get("parametri") in (
                    ["Risultato[Intero,Intero]", "Risultato[Intero,Intero]"],
                    ["Risultato[Intero,Intero]", "Risultato[Intero,Intero]", "Intero"],
                    ["Risultato[Intero,Intero]", "Risultato[Intero,Intero]", "Risultato[Intero,Intero]"],
                )
                and recupero_doppio.get("firma", {}).get("risultato") == "Intero"
                and recupero_doppio.get("argomenti", [])[:2] == [
                    {
                        "forma": "riferimento",
                        "tipo": "Risultato[Intero,Intero]",
                        "categoria": "locale", "indice": 0,
                    },
                    {
                        "forma": "riferimento",
                        "tipo": "Risultato[Intero,Intero]",
                        "categoria": "locale", "indice": 1,
                    },
                ]
                and (
                    len(recupero_doppio.get("argomenti", [])) == 2
                    or (
                        len(recupero_doppio.get("argomenti", [])) == 3
                        and recupero_doppio["argomenti"][2].get("forma") == "letterale"
                        and recupero_doppio["argomenti"][2].get("tipo") == "Intero"
                    )
                )
            )
            recupero_locale = (
                nome == "principale"
                and risultato == "Intero"
                and arita == 0
                and corpo.get("indice") == 0
                and inizializzatore_risultato.get("tipo") == "Risultato[Intero,Intero]"
                and inizializzatore_risultato.get("forma") == "applicazione"
                and inizializzatore_risultato.get("argomenti") == []
                and inizializzatore_risultato.get("firma") == {
                    "parametri": [], "risultato": "Risultato[Intero,Intero]",
                }
                and recupero.get("forma") == "recupero_risultato"
                and riferimento == {
                    "forma": "riferimento", "tipo": "Risultato[Intero,Intero]",
                    "categoria": "locale", "indice": 0,
                }
                and recupero.get("ripiego", {}).get("forma") == "letterale"
            )
            passaggio_locale = (
                nome == "principale"
                and risultato == "Intero"
                and arita == 0
                and corpo.get("indice") == 0
                and inizializzatore_risultato.get("tipo") == "Risultato[Intero,Intero]"
                and inizializzatore_risultato.get("forma") == "applicazione"
                and inizializzatore_risultato.get("argomenti") == []
                and recupero.get("forma") == "applicazione"
                and recupero.get("firma", {}).get("parametri") in (
                    ["Risultato[Intero,Intero]"],
                    ["Risultato[Intero,Intero]", "Intero"],
                    ["Risultato[Intero,Intero]", "Intero", "Intero"],
                    ["Risultato[Intero,Intero]", "Risultato[Intero,Intero]"],
                    ["Risultato[Intero,Intero]", "Risultato[Intero,Intero]", "Intero"],
                    ["Risultato[Intero,Intero]", "Risultato[Intero,Intero]", "Risultato[Intero,Intero]"],
                )
                and recupero.get("firma", {}).get("risultato") == "Intero"
                and recupero.get("argomenti", [{}])[0] == {
                    "forma": "riferimento", "tipo": "Risultato[Intero,Intero]",
                    "categoria": "locale", "indice": 0,
                }
                and (
                    len(recupero.get("argomenti", [])) == 1
                    or all(
                        arg.get("forma") == "letterale" and arg.get("tipo") == "Intero"
                        for arg in recupero.get("argomenti", [])[1:]
                    )
                )
            )
            finale_legame_ripiego = corpo.get("corpo", {})
            argomenti_finali_legame_ripiego = finale_legame_ripiego.get(
                "argomenti", []
            )
            recupero_legame_ripiego = (
                argomenti_finali_legame_ripiego[2]
                if len(argomenti_finali_legame_ripiego) == 3
                else {}
            )
            inizializzatore_osservato_legame_ripiego = (
                inizializzatore_risultato.get("argomenti", [{}, {}])[1]
                if len(inizializzatore_risultato.get("argomenti", [])) == 2
                else {}
            )
            legame_ripiego_verificato = (
                nome == "principale"
                and risultato == "Intero"
                and arita == 0
                and corpo.get("indice") == 0
                and inizializzatore_risultato.get("forma") == "applicazione"
                and inizializzatore_risultato.get("_indice") == 3
                and inizializzatore_risultato.get("firma") == {
                    "parametri": ["Intero", "Intero"],
                    "risultato": "Risultato[Intero,Intero]",
                }
                and len(inizializzatore_risultato.get("argomenti", [])) == 2
                and inizializzatore_risultato["argomenti"][0].get("forma")
                == "letterale"
                and inizializzatore_risultato["argomenti"][0].get("tipo")
                == "Intero"
                and inizializzatore_risultato["argomenti"][0].get("valore") == 0
                and inizializzatore_osservato_legame_ripiego.get("forma")
                == "applicazione"
                and inizializzatore_osservato_legame_ripiego.get("_indice") == 1
                and inizializzatore_osservato_legame_ripiego.get("firma") == {
                    "parametri": ["Intero"], "risultato": "Intero",
                }
                and inizializzatore_osservato_legame_ripiego.get("argomenti")
                == [{"forma": "letterale", "tipo": "Intero", "valore": 1}]
                and finale_legame_ripiego.get("forma") == "applicazione"
                and finale_legame_ripiego.get("_indice") == 4
                and finale_legame_ripiego.get("firma") == {
                    "parametri": [
                        "Risultato[Intero,Intero]",
                        "Risultato[Intero,Intero]",
                        "Intero",
                    ],
                    "risultato": "Intero",
                }
                and len(argomenti_finali_legame_ripiego) == 3
                and recupero_legame_ripiego.get("forma")
                == "recupero_risultato"
                and recupero_legame_ripiego.get("risultato") == {
                    "forma": "riferimento",
                    "tipo": "Risultato[Intero,Intero]",
                    "categoria": "locale",
                    "indice": 0,
                }
                and recupero_legame_ripiego.get("ripiego") == {
                    "forma": "letterale", "tipo": "Intero", "valore": 1,
                }
            )
            finale_due_esiti = secondo_legame.get("corpo", {})
            argomenti_due_esiti = finale_due_esiti.get("argomenti", [])
            inizializzatore_osservato_secondo = (
                inizializzatore_secondo.get("argomenti", [{}, {}])[1]
                if len(inizializzatore_secondo.get("argomenti", [])) == 2
                else {}
            )
            inoltro_secondo = (
                argomenti_due_esiti[1]
                if len(argomenti_due_esiti) == 3
                else {}
            )
            recupero_primo = (
                argomenti_due_esiti[2]
                if len(argomenti_due_esiti) == 3
                else {}
            )
            due_esiti_locali_distinti = (
                nome == "principale"
                and risultato == "Intero"
                and arita == 0
                and corpo.get("indice") == 0
                and legame_ripiego_verificato is False
                and inizializzatore_risultato.get("forma") == "applicazione"
                and inizializzatore_risultato.get("_indice") == 3
                and inizializzatore_osservato_legame_ripiego.get("_indice") == 1
                and secondo_legame.get("forma") == "legame"
                and secondo_legame.get("indice") == 1
                and inizializzatore_secondo.get("forma") == "applicazione"
                and inizializzatore_secondo.get("_indice") == 2
                and inizializzatore_secondo.get("firma") == {
                    "parametri": ["Intero", "Intero"],
                    "risultato": "Risultato[Intero,Intero]",
                }
                and inizializzatore_secondo.get("argomenti", [{}])[0] == {
                    "forma": "letterale", "tipo": "Intero", "valore": 0,
                }
                and inizializzatore_osservato_secondo.get("forma")
                == "applicazione"
                and inizializzatore_osservato_secondo.get("_indice") == 0
                and inizializzatore_osservato_secondo.get("argomenti") == [
                    {"forma": "letterale", "tipo": "Intero", "valore": 1}
                ]
                and finale_due_esiti.get("forma") == "applicazione"
                and finale_due_esiti.get("_indice") == 4
                and finale_due_esiti.get("firma", {}).get("parametri") in (
                    [
                        "Risultato[Intero,Intero]",
                        "Risultato[Intero,Intero]",
                        "Intero",
                    ],
                    [
                        "Risultato[Intero,Intero]",
                        "Risultato[Intero,Intero]",
                        "Risultato[Intero,Intero]",
                    ],
                )
                and len(argomenti_due_esiti) == 3
                and inoltro_secondo.get("forma") == "applicazione"
                and inoltro_secondo.get("_indice") == 7
                and inoltro_secondo.get("argomenti") == [{
                    "forma": "riferimento",
                    "tipo": "Risultato[Intero,Intero]",
                    "categoria": "locale",
                    "indice": 1,
                }]
                and (
                    recupero_primo.get("forma") == "recupero_risultato"
                    and recupero_primo.get("risultato") == {
                        "forma": "riferimento",
                        "tipo": "Risultato[Intero,Intero]",
                        "categoria": "locale",
                        "indice": 0,
                    }
                    and recupero_primo.get("ripiego") == {
                        "forma": "letterale", "tipo": "Intero", "valore": 1,
                    }
                    or recupero_primo == {
                        "forma": "riferimento",
                        "tipo": "Risultato[Intero,Intero]",
                        "categoria": "locale",
                        "indice": 0,
                    }
                    and finale_due_esiti.get("firma", {}).get("parametri", [
                        None, None, None,
                    ])[2] == "Risultato[Intero,Intero]"
                )
            )
            if not (
                recupero_locale
                or passaggio_locale
                or due_risultati_locali
                or passaggio_due_risultati
                or misura_locale_osservata
                or misura_locale_dipendente_osservata
                or misura_parametro_coordinatrice
                or sequenza_diretta_coordinatrice
                or sequenza_strutturata_coordinatrice
                or sequenza_due_componenti_coordinatrice
                or sequenza_esito_diagnostico
                or legame_ripiego_verificato
                or due_esiti_locali_distinti
            ):
                raise ValueError("legame locale di risultato fuori profilo")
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
        elif espressione["forma"] in (
            "accesso_totalizzato", "accesso_vettore_totalizzato",
            "accesso_vettore_posseduto_totalizzato",
        ):
            risolvi(espressione["struttura"])
            risolvi(espressione["indice"])
            risolvi(espressione["ripiego"])
        elif espressione["forma"] == "legame":
            risolvi(espressione["inizializzatore"])
            risolvi(espressione["corpo"])
        elif espressione["forma"] == "risultato":
            risolvi(espressione["contenuto"])
        elif espressione["forma"] == "recupero_risultato":
            risolvi(espressione["risultato"])
            risolvi(espressione["ripiego"])

    for dichiarazione in dichiarazioni:
        risolvi(dichiarazione["corpo"])
    return {"formato": "TALE-0-semantica-v1", "modulo": {"dichiarazioni": dichiarazioni}}


def codifica_risultato_interprocedurale(documento: dict[str, Any]) -> bytes:
    """Codifica i profili T0Z1 chiusi PNT-0392…0475 (Bozze)."""
    dichiarazioni = documento["modulo"]["dichiarazioni"]
    indici = {d["nome"]: i for i, d in enumerate(dichiarazioni)}
    codici_tipo = {
        "Intero": 1,
        "Logico": 2,
        "Prodotto[Intero,Intero]": 3,
        "Risultato[Intero,Intero]": 4,
        "VettoreCompatto[Intero]": 5,
    }

    def segmento_codificato(dati: bytes) -> bytes:
        return len(dati).to_bytes(4, "little") + dati

    def espressione(nodo: dict[str, Any]) -> bytes:
        forma = nodo["forma"]
        tipo_nodo = codici_tipo[nodo["tipo"]]
        if forma == "letterale":
            return bytes((10, tipo_nodo)) + int(nodo["valore"]).to_bytes(2, "little")
        if forma == "vettore_compatto":
            return bytes((22, tipo_nodo)) + int(nodo["descrittore"]).to_bytes(8, "little")
        if forma == "prodotto":
            componenti = [espressione(c) for c in nodo["componenti"]]
            return bytes((16, tipo_nodo, len(componenti))) + b"".join(
                segmento_codificato(componente) for componente in componenti
            )
        if forma == "accesso_totalizzato":
            struttura = espressione(nodo["struttura"])
            indice = espressione(nodo["indice"])
            ripiego = espressione(nodo["ripiego"])
            return bytes((17, tipo_nodo)) + b"".join(
                segmento_codificato(parte) for parte in (struttura, indice, ripiego)
            )
        if forma == "accesso_vettore_totalizzato":
            struttura = espressione(nodo["struttura"])
            indice = espressione(nodo["indice"])
            ripiego = espressione(nodo["ripiego"])
            return bytes((23, tipo_nodo)) + b"".join(
                segmento_codificato(parte) for parte in (struttura, indice, ripiego)
            )
        if forma == "applicazione":
            firma = nodo["firma"]
            argomenti = [espressione(a) for a in nodo["argomenti"]]
            return (
                bytes((12, tipo_nodo))
                + indici[nodo["dichiarazione"]].to_bytes(2, "little")
                + bytes((len(firma["parametri"]),))
                + bytes(codici_tipo[t] for t in firma["parametri"])
                + bytes((codici_tipo[firma["risultato"]], len(argomenti)))
                + b"".join(segmento_codificato(a) for a in argomenti)
            )
        if forma == "riferimento":
            categoria = nodo["categoria"]
            if categoria == "parametro":
                return bytes((11, tipo_nodo, 1, int(nodo["indice"])))
            if categoria == "locale":
                return bytes((19, tipo_nodo, 2, int(nodo["indice"])))
            raise ValueError("categoria di riferimento fuori dal profilo risultato")
        if forma == "operazione" and nodo.get("operatore") in (
            "somma", "sottrazione_controllata", "prodotto",
        ):
            operandi = [espressione(o) for o in nodo["operandi"]]
            operatore = {
                "somma": 1,
                "sottrazione_controllata": 2,
                "prodotto": 3,
            }[nodo["operatore"]]
            return bytes((13, tipo_nodo, operatore, 2)) + b"".join(
                segmento_codificato(o) for o in operandi
            )
        if forma == "uguaglianza":
            operandi = [espressione(o) for o in nodo["operandi"]]
            return bytes((14, 2, 2)) + b"".join(
                segmento_codificato(o) for o in operandi
            )
        if forma == "alternativa":
            condizione = espressione(nodo["condizione"])
            vero = espressione(nodo["quando_vero"])
            falso = espressione(nodo["quando_falso"])
            return (
                bytes((15, tipo_nodo))
                + segmento_codificato(condizione)
                + segmento_codificato(vero)
                + segmento_codificato(falso)
            )
        if forma == "legame":
            inizializzatore = espressione(nodo["inizializzatore"])
            corpo = espressione(nodo["corpo"])
            tipo_inizializzatore = codici_tipo[nodo["inizializzatore"]["tipo"]]
            return (
                bytes((18, tipo_nodo, tipo_inizializzatore, int(nodo["indice"])))
                + segmento_codificato(inizializzatore)
                + segmento_codificato(corpo)
            )
        if forma == "risultato":
            contenuto = espressione(nodo["contenuto"])
            variante = 0 if nodo["variante"] == "successo" else 1
            return bytes((20, tipo_nodo, variante)) + segmento_codificato(contenuto)
        if forma == "recupero_risultato":
            risultato = espressione(nodo["risultato"])
            ripiego = espressione(nodo["ripiego"])
            return bytes((21, tipo_nodo)) + segmento_codificato(risultato) + segmento_codificato(ripiego)
        raise ValueError(f"forma fuori dai profili PNT-0392…0475: {forma}")

    record = bytearray()
    for dichiarazione in dichiarazioni:
        nome = dichiarazione["nome"].encode("utf-8")
        parametri = dichiarazione["parametri"]
        corpo = espressione(dichiarazione["corpo"])
        carico = bytearray((1 if dichiarazione["forma"] == "funzione" else 2,))
        carico += len(nome).to_bytes(2, "little") + nome + bytes((len(parametri),))
        for parametro in parametri:
            nome_parametro = parametro["nome"].encode("utf-8")
            carico += len(nome_parametro).to_bytes(2, "little") + nome_parametro
            carico.append(codici_tipo[parametro["tipo"]])
        carico += bytes((codici_tipo[dichiarazione["risultato"]], 0))
        carico += len(corpo).to_bytes(4, "little") + corpo
        record += bytes((1,)) + (len(carico) + 5).to_bytes(4, "little") + carico
    risultato = bytearray(b"T0Z1" + len(dichiarazioni).to_bytes(2, "little") + b"\x00\x00\x00\x00") + record
    risultato[6:10] = len(risultato).to_bytes(4, "little")
    if decodifica(bytes(risultato)) != documento:
        raise AssertionError("codifica T0Z1 PNT-0392…0475 non canonica")
    return bytes(risultato)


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

    for etichetta, nome_file, lunghezza in (
        ("unitario", "grafo-scalare-visita-vettore-unitario.tale", 1),
        ("binario", "grafo-scalare-visita-vettore-nominato.tale", 2),
        ("ternario", "grafo-scalare-visita-vettore-ternario.tale", 3),
    ):
        sorgente_vettore_iterato = (
            ROOT / "docs/normativa/vettori/nucleo-semantico" / nome_file
        ).read_bytes()
        esito_vettore_iterato = bytes(interprete.call(
            "TalecLegamiScalariDirettoFrontend",
            [list(sorgente_vettore_iterato), len(sorgente_vettore_iterato)],
        ))
        try:
            centrale_vettore_iterato = esito_vettore_iterato[12:]
            documento_vettore_iterato = decodifica(centrale_vettore_iterato)
            radice_vettore_iterato = documento_vettore_iterato["modulo"]["dichiarazioni"][0]["corpo"]
            accesso_vettore_iterato = radice_vettore_iterato["corpo"]["corpo"]
            if (
                len(centrale_vettore_iterato) != 115
                or radice_vettore_iterato["forma"] != "legame"
                or radice_vettore_iterato["inizializzatore"]["forma"] != "vettore_compatto"
                or (
                    radice_vettore_iterato["inizializzatore"]["descrittore"]
                    >> 48
                )
                != lunghezza
                or radice_vettore_iterato["corpo"]["forma"] != "iterazione"
                or accesso_vettore_iterato["forma"]
                != "accesso_vettore_totalizzato"
                or accesso_vettore_iterato["struttura"].get("indice") != 0
                or accesso_vettore_iterato["indice"].get("indice") != 1
            ):
                errori.append(f"vettore-iterato-{etichetta}: descrittore T0Z1 non conservato")
        except (IndexError, KeyError, ValueError):
            errori.append(f"vettore-iterato-{etichetta}: T0Z1 assente o non valida")

    sorgente_vettore_parametro = (
        ROOT / "docs/normativa/vettori/passaggio-aggregati/accesso-parametro.tale"
    ).read_bytes()
    esito_storico_vettore_parametro = bytes(interprete.call(
        "TalecPassaggioAggregatiFrontend",
        [list(sorgente_vettore_parametro), len(sorgente_vettore_parametro)],
    ))
    esito_comune_vettore_parametro = bytes(interprete.call(
        "TalecLegamiScalariDirettoFrontend",
        [list(sorgente_vettore_parametro), len(sorgente_vettore_parametro)],
    ))
    if (
        len(esito_storico_vettore_parametro) < 12
        or u32(esito_storico_vettore_parametro, 4) != 0
        or len(esito_comune_vettore_parametro) < 12
        or u32(esito_comune_vettore_parametro, 4) != 0
    ):
        errori.append("vettore-parametro: ingresso storico o comune fallito")
    else:
        storica_vettore_parametro = esito_storico_vettore_parametro[12:]
        centrale_vettore_parametro = esito_comune_vettore_parametro[12:]
        centrale_da_storica = bytes(interprete.call(
            "TalecTale0SemanticaDaT0",
            [list(storica_vettore_parametro), len(storica_vettore_parametro)],
        ))
        try:
            documento_vettore_parametro = decodifica(centrale_vettore_parametro)
            procedure_vettore_parametro = semantica.tale.analizza(
                sorgente_vettore_parametro.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_vettore_parametro)
            atteso_vettore_parametro = semantica.tale0_centrale(
                procedure_vettore_parametro
            )
            ultimo, principale = documento_vettore_parametro["modulo"]["dichiarazioni"]
            if (
                centrale_da_storica != centrale_vettore_parametro
                or documento_vettore_parametro != atteso_vettore_parametro
                or len(centrale_vettore_parametro) != 127
                or ultimo["parametri"]
                != [{"nome": "dati", "tipo": "VettoreCompatto[Intero]"}]
                or ultimo["corpo"]["forma"]
                != "accesso_vettore_totalizzato"
                or ultimo["corpo"]["struttura"].get("categoria") != "parametro"
                or principale["corpo"]["forma"] != "legame"
                or principale["corpo"]["inizializzatore"]["forma"]
                != "vettore_compatto"
                or principale["corpo"]["corpo"]["firma"]["parametri"]
                != ["VettoreCompatto[Intero]"]
            ):
                errori.append("vettore-parametro: T0Z1 comune diversa dal contratto")
            forme["passaggio-aggregati/accesso-parametro-compatto.tale"] = (
                storica_vettore_parametro,
                centrale_vettore_parametro,
            )
            for posizione, valore in ((31, 1), (116, 1)):
                mutata = bytearray(centrale_vettore_parametro)
                mutata[posizione] = valore
                if interprete.call(
                    "TalecRIG1DaT0Z", [list(mutata), len(mutata)]
                ) != []:
                    errori.append(
                        f"vettore-parametro: firma T0Z1 ostile {posizione} accettata"
                    )
        except (IndexError, KeyError, ValueError) as exc:
            errori.append(f"vettore-parametro: T0Z1 non valida: {exc}")

    for nome_memoria, dimensione_t0z, forma_corpo in (
        ("accesso-quarto.tale", 83, "accesso_vettore_posseduto_totalizzato"),
        ("lunghezza-frame.tale", 77, "operazione"),
    ):
        sorgente_memoria = (VETTORI_MEMORIA / nome_memoria).read_bytes()
        esito_storico_memoria = bytes(interprete.call(
            "TalecMemoriaFrontend", [list(sorgente_memoria), len(sorgente_memoria)]
        ))
        esito_comune_memoria = bytes(interprete.call(
            "TalecLegamiScalariDirettoFrontend",
            [list(sorgente_memoria), len(sorgente_memoria)],
        ))
        if (
            len(esito_storico_memoria) < 12
            or u32(esito_storico_memoria, 4) != 0
            or len(esito_comune_memoria) < 12
            or u32(esito_comune_memoria, 4) != 0
        ):
            errori.append(f"memoria-posseduta/{nome_memoria}: ingresso fallito")
            continue
        storica_memoria = esito_storico_memoria[12:]
        centrale_memoria = esito_comune_memoria[12:]
        centrale_da_storica_memoria = bytes(interprete.call(
            "TalecTale0SemanticaDaT0",
            [list(storica_memoria), len(storica_memoria)],
        ))
        try:
            documento_memoria = decodifica(centrale_memoria)
            procedure_memoria = semantica.tale.analizza(
                sorgente_memoria.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_memoria)
            atteso_memoria = semantica.tale0_centrale(procedure_memoria)
            radice_memoria = documento_memoria["modulo"]["dichiarazioni"][0]["corpo"]
            if (
                centrale_da_storica_memoria != centrale_memoria
                or documento_memoria != atteso_memoria
                or len(centrale_memoria) != dimensione_t0z
                or radice_memoria.get("forma") != "legame"
                or radice_memoria.get("inizializzatore", {}).get("forma")
                != "vettore_posseduto"
                or radice_memoria.get("inizializzatore", {}).get("tipo")
                != "VettorePosseduto[Intero;4]"
                or radice_memoria.get("corpo", {}).get("forma") != forma_corpo
            ):
                errori.append(
                    f"memoria-posseduta/{nome_memoria}: T0Z1 comune diversa dal contratto"
                )
            forme[f"memoria-posseduta/{nome_memoria}"] = (
                storica_memoria,
                centrale_memoria,
            )
        except (IndexError, KeyError, ValueError) as exc:
            errori.append(
                f"memoria-posseduta/{nome_memoria}: T0Z1 non valida: {exc}"
            )

    for nome_prestito, dimensione_t0z, forma_corpo, legami_attesi in (
        ("accesso-prestato.tale", 127, "accesso_prestito_immutabile_totalizzato", 1),
        ("lunghezza-prestata.tale", 121, "letterale", 1),
        ("due-proprietari.tale", 148, "accesso_prestito_immutabile_totalizzato", 2),
    ):
        sorgente_prestito = (VETTORI_PRESTITI / nome_prestito).read_bytes()
        esito_storico_prestito = bytes(interprete.call(
            "TalecPrestitiFrontend", [list(sorgente_prestito), len(sorgente_prestito)]
        ))
        esito_comune_prestito = bytes(interprete.call(
            "TalecLegamiScalariDirettoFrontend",
            [list(sorgente_prestito), len(sorgente_prestito)],
        ))
        if (
            len(esito_storico_prestito) < 12
            or u32(esito_storico_prestito, 4) != 0
            or len(esito_comune_prestito) < 12
            or u32(esito_comune_prestito, 4) != 0
        ):
            errori.append(f"prestiti/{nome_prestito}: ingresso fallito")
            continue
        storica_prestito = esito_storico_prestito[12:]
        centrale_prestito = esito_comune_prestito[12:]
        centrale_da_storica_prestito = bytes(interprete.call(
            "TalecTale0SemanticaDaT0",
            [list(storica_prestito), len(storica_prestito)],
        ))
        try:
            documento_prestito = decodifica(centrale_prestito)
            ausiliaria_prestito, principale_prestito = (
                documento_prestito["modulo"]["dichiarazioni"]
            )
            corpo_principale = principale_prestito["corpo"]
            legami = []
            while corpo_principale.get("forma") == "legame":
                legami.append(corpo_principale)
                corpo_principale = corpo_principale["corpo"]
            applicazione = corpo_principale
            if applicazione.get("forma") == "operazione":
                applicazione = applicazione.get("operandi", [{}])[0]
            if (
                centrale_da_storica_prestito != centrale_prestito
                or len(centrale_prestito) != dimensione_t0z
                or ausiliaria_prestito["parametri"] != [{
                    "nome": "dati",
                    "tipo": "PrestitoImmutabile[VettorePosseduto[Intero;4]]",
                }]
                or ausiliaria_prestito["corpo"].get("forma") != forma_corpo
                or len(legami) != legami_attesi
                or any(
                    legame.get("inizializzatore", {}).get("forma")
                    != "vettore_posseduto"
                    for legame in legami
                )
                or applicazione.get("forma") != "applicazione"
                or applicazione.get("firma", {}).get("parametri") != [
                    "PrestitoImmutabile[VettorePosseduto[Intero;4]]"
                ]
                or applicazione.get("argomenti", [{}])[0].get("tipo")
                != "VettorePosseduto[Intero;4]"
            ):
                errori.append(
                    f"prestiti/{nome_prestito}: T0Z1 comune diversa dal contratto"
                )
            forme[f"prestiti/{nome_prestito}"] = (
                storica_prestito,
                centrale_prestito,
            )
        except (IndexError, KeyError, ValueError) as exc:
            errori.append(f"prestiti/{nome_prestito}: T0Z1 non valida: {exc}")

    for nome_prestito, dimensione_t0z in (
        ("somma-estremi.tale", 215),
        ("ordine-argomenti.tale", 213),
    ):
        sorgente_prestito = (VETTORI_DOPPIO_PRESTITO / nome_prestito).read_bytes()
        esito_storico_prestito = bytes(interprete.call(
            "TalecDoppioPrestitoFrontend",
            [list(sorgente_prestito), len(sorgente_prestito)],
        ))
        esito_comune_prestito = bytes(interprete.call(
            "TalecLegamiScalariDirettoFrontend",
            [list(sorgente_prestito), len(sorgente_prestito)],
        ))
        if (
            len(esito_storico_prestito) < 12
            or u32(esito_storico_prestito, 4) != 0
            or len(esito_comune_prestito) < 12
            or u32(esito_comune_prestito, 4) != 0
        ):
            errori.append(f"doppio-prestito/{nome_prestito}: ingresso fallito")
            continue
        storica_prestito = esito_storico_prestito[12:]
        centrale_prestito = esito_comune_prestito[12:]
        centrale_da_storica = bytes(interprete.call(
            "TalecTale0SemanticaDaT0",
            [list(storica_prestito), len(storica_prestito)],
        ))
        try:
            documento_prestito = decodifica(centrale_prestito)
            procedure_prestito = semantica.tale.analizza(
                sorgente_prestito.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_prestito)
            atteso_prestito = semantica.tale0_centrale(procedure_prestito)
            ausiliaria, principale = documento_prestito["modulo"]["dichiarazioni"]
            corpo_principale = principale["corpo"]
            legami = []
            while corpo_principale.get("forma") == "legame":
                legami.append(corpo_principale)
                corpo_principale = corpo_principale["corpo"]
            applicazione = corpo_principale
            if applicazione.get("forma") == "operazione":
                applicazione = applicazione.get("operandi", [{}])[0]
            firma_doppia = [
                "PrestitoImmutabile[VettorePosseduto[Intero;4]]",
                "PrestitoImmutabile[VettorePosseduto[Intero;4]]",
            ]
            if (
                centrale_da_storica != centrale_prestito
                or len(centrale_prestito) != dimensione_t0z
                or documento_prestito != atteso_prestito
                or [p["tipo"] for p in ausiliaria["parametri"]] != firma_doppia
                or len(legami) != 2
                or any(
                    legame.get("inizializzatore", {}).get("forma")
                    != "vettore_posseduto"
                    for legame in legami
                )
                or applicazione.get("forma") != "applicazione"
                or applicazione.get("firma", {}).get("parametri") != firma_doppia
                or [
                    argomento.get("indice")
                    for argomento in applicazione.get("argomenti", [])
                ] != [0, 1]
            ):
                errori.append(
                    f"doppio-prestito/{nome_prestito}: T0Z1 comune diversa dal contratto"
                )
            forme[f"doppio-prestito/{nome_prestito}"] = (
                storica_prestito,
                centrale_prestito,
            )
        except (IndexError, KeyError, ValueError) as exc:
            errori.append(
                f"doppio-prestito/{nome_prestito}: T0Z1 non valida: {exc}"
            )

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
        esito_prodotto_centrale_diretto = bytes(interprete.call(
            "TalecProdottoIncorporatoDirettoFrontend",
            [list(sorgente_prodotto_centrale), len(sorgente_prodotto_centrale)],
        ))
        if len(esito_prodotto_centrale_diretto) < 12 or u32(esito_prodotto_centrale_diretto, 4) != 0:
            errori.append("prodotto-centrale: produzione T0Z1 diretta fallita")
        elif esito_prodotto_centrale_diretto[12:] != centrale_prodotto_centrale:
            errori.append("prodotto-centrale: percorso diretto diverso dalla migrazione T0D1")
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
        esito_diretto_fuori_profilo = bytes(interprete.call(
            "TalecProdottoIncorporatoDirettoFrontend",
            [list(sorgente_fuori_profilo), len(sorgente_fuori_profilo)],
        ))
        if len(esito_diretto_fuori_profilo) >= 12 and u32(esito_diretto_fuori_profilo, 4) == 0:
            errori.append(
                f"prodotto-centrale-diretto-fuori-profilo-{indice}: T0Z1 prodotta"
            )

    variante_incorporata_diretta = (
        b"; coppia incorporata\nprocedura principale ( ) restituisce Intero .\n"
        b" restituisce elemento ( coppia ( 5 , 41 ) , 0 , 9 ) .\n"
    )
    esito_variante_incorporata = bytes(interprete.call(
        "TalecProdottoIncorporatoDirettoFrontend",
        [list(variante_incorporata_diretta), len(variante_incorporata_diretta)],
    ))
    if len(esito_variante_incorporata) < 12 or u32(esito_variante_incorporata, 4) != 0:
        errori.append("prodotto-centrale-diretto-variante: rifiutata")
    else:
        try:
            procedure_variante_incorporata = semantica.tale.analizza(
                variante_incorporata_diretta.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_variante_incorporata)
            if decodifica(esito_variante_incorporata[12:]) != semantica.tale0_centrale(procedure_variante_incorporata):
                errori.append("prodotto-centrale-diretto-variante: semantica diversa")
        except ValueError as exc:
            errori.append(f"prodotto-centrale-diretto-variante: forma non valida: {exc}")

    sorgente_senza_principale = (
        b"procedura calcola() restituisce Intero. "
        b"restituisce elemento(coppia(20, 22), 0, 9)."
    )
    for ingresso in (
        "TalecProdottoIncorporatoDirettoFrontend",
        "TalecProdottoNominatoDirettoFrontend",
        "TalecProdottoRiusatoDirettoFrontend",
        "TalecProdottoCalcolatoDirettoFrontend",
        "TalecProdottoConLegameDirettoFrontend",
        "TalecProdottoConDueLegamiDirettoFrontend",
        "TalecProdottoConParametroDirettoFrontend",
        "TalecProdottoConDueParametriDirettoFrontend",
        "TalecProdottoCompostoDirettoFrontend",
        "TalecProdottoCompostoNominatoDirettoFrontend",
        "TalecDueRisultatiCalcolatiDirettoFrontend",
        "TalecDueRisultatiCalcolatiNominatiDirettoFrontend",
        "TalecDueProduttoriDistintiNominatiDirettoFrontend",
        "TalecRiusoRisultatoFraProcedureDirettoFrontend",
        "TalecRicomposizioneDueConsumatoriDirettoFrontend",
    ):
        esito_senza_principale = bytes(interprete.call(
            ingresso,
            [list(sorgente_senza_principale), len(sorgente_senza_principale)],
        ))
        if len(esito_senza_principale) >= 12 and u32(esito_senza_principale, 4) == 0:
            errori.append(f"{ingresso}: procedura principale assente accettata")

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
        esito_prodotto_nominato_diretto = bytes(interprete.call(
            "TalecProdottoNominatoDirettoFrontend",
            [list(sorgente_prodotto_nominato), len(sorgente_prodotto_nominato)],
        ))
        if len(esito_prodotto_nominato_diretto) < 12 or u32(esito_prodotto_nominato_diretto, 4) != 0:
            errori.append("prodotto-nominato: produzione T0Z1 diretta fallita")
        elif esito_prodotto_nominato_diretto[12:] != centrale_prodotto_nominato:
            errori.append("prodotto-nominato: percorso diretto diverso dalla migrazione T0A1")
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

    variante_nominata_diretta = (
        b"; prodotto monouso\nprocedura principale ( ) restituisce Intero .\n"
        b" sia coppia : Vettore = vettore ( 9 , 33 ) .\n"
        b" restituisce elemento ( coppia , 1 , 7 ) .\n"
    )
    esito_variante_nominata = bytes(interprete.call(
        "TalecProdottoNominatoDirettoFrontend",
        [list(variante_nominata_diretta), len(variante_nominata_diretta)],
    ))
    if len(esito_variante_nominata) < 12 or u32(esito_variante_nominata, 4) != 0:
        errori.append("prodotto-nominato-diretto-variante: rifiutata")
    else:
        try:
            procedure_variante_nominata = semantica.tale.analizza(
                variante_nominata_diretta.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_variante_nominata)
            if decodifica(esito_variante_nominata[12:]) != semantica.tale0_centrale(procedure_variante_nominata):
                errori.append("prodotto-nominato-diretto-variante: semantica diversa")
        except ValueError as exc:
            errori.append(f"prodotto-nominato-diretto-variante: forma non valida: {exc}")

    percorso_prodotto_calcolato = VETTORI_AGGREGATI / "calcolo-binario.tale"
    sorgente_prodotto_calcolato = percorso_prodotto_calcolato.read_bytes()
    esito_prodotto_calcolato = bytes(interprete.call(
        "TalecProdottoCalcolatoDirettoFrontend",
        [list(sorgente_prodotto_calcolato), len(sorgente_prodotto_calcolato)],
    ))
    if len(esito_prodotto_calcolato) < 12 or u32(esito_prodotto_calcolato, 4) != 0:
        errori.append("prodotto-calcolato: produzione T0Z1 diretta fallita")
    else:
        centrale_prodotto_calcolato = esito_prodotto_calcolato[12:]
        try:
            procedure_prodotto_calcolato = semantica.tale.analizza(
                sorgente_prodotto_calcolato.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_prodotto_calcolato)
            attesa_prodotto_calcolato = semantica.tale0_centrale(
                procedure_prodotto_calcolato
            )
            if decodifica(centrale_prodotto_calcolato) != attesa_prodotto_calcolato:
                errori.append("prodotto-calcolato: T0Z1 diversa dalla forma semantica")
            if sorgente_prodotto_calcolato in centrale_prodotto_calcolato:
                errori.append("prodotto-calcolato: sorgente ancora incorporato")
            forme["aggregati/calcolo-binario-prodotto.tale"] = (
                b"",
                centrale_prodotto_calcolato,
            )
        except ValueError as exc:
            errori.append(f"prodotto-calcolato: produzione non valida: {exc}")

    variante_calcolata = (
        b"; componenti calcolate\nprocedura principale ( ) restituisce Intero .\n"
        b" sia valori : Vettore = vettore ( 43 meno 1 , 5 per 4 ) .\n"
        b" restituisce elemento ( valori , 0 , 9 ) .\n"
    )
    esito_variante_calcolata = bytes(interprete.call(
        "TalecProdottoCalcolatoDirettoFrontend",
        [list(variante_calcolata), len(variante_calcolata)],
    ))
    if len(esito_variante_calcolata) < 12 or u32(esito_variante_calcolata, 4) != 0:
        errori.append("prodotto-calcolato-diretto-variante: rifiutata")
    else:
        try:
            procedure_variante_calcolata = semantica.tale.analizza(
                variante_calcolata.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_variante_calcolata)
            if decodifica(esito_variante_calcolata[12:]) != semantica.tale0_centrale(procedure_variante_calcolata):
                errori.append("prodotto-calcolato-diretto-variante: semantica diversa")
        except ValueError as exc:
            errori.append(f"prodotto-calcolato-diretto-variante: forma non valida: {exc}")

    sorgenti_calcolati_fuori_profilo = (
        b"procedura principale() restituisce Intero. sia dati: Vettore = vettore(40 pi\xc3\xb9 2). restituisce elemento(dati, 0, 0).",
        b"procedura principale() restituisce Intero. sia dati: Vettore = vettore(40 pi\xc3\xb9 2, 10 per 2, 1). restituisce elemento(dati, 0, 0).",
        b"procedura principale() restituisce Intero. sia base: Intero = 40. sia dati: Vettore = vettore(base pi\xc3\xb9 2, 10 per 2). restituisce elemento(dati, 0, 0).",
        b"procedura principale() restituisce Intero. sia dati: Vettore = vettore(40 pi\xc3\xb9 2, 10 per 2). restituisce elemento(dati, 0, 0) pi\xc3\xb9 elemento(dati, 1, 0).",
        b"procedura principale() restituisce Intero. sia dati: Vettore = vettore(40 pi\xc3\xb9 2, 10 per 2). restituisce elemento(dati, 0 pi\xc3\xb9 1, 0).",
    )
    for indice, sorgente_fuori_profilo in enumerate(sorgenti_calcolati_fuori_profilo):
        esito_fuori_profilo = bytes(interprete.call(
            "TalecProdottoCalcolatoDirettoFrontend",
            [list(sorgente_fuori_profilo), len(sorgente_fuori_profilo)],
        ))
        if len(esito_fuori_profilo) >= 12 and u32(esito_fuori_profilo, 4) == 0:
            errori.append(
                f"prodotto-calcolato-diretto-fuori-profilo-{indice}: T0Z1 prodotta"
            )

    percorso_prodotto_con_legame = VETTORI_AGGREGATI / "calcolo-con-legame.tale"
    sorgente_prodotto_con_legame = percorso_prodotto_con_legame.read_bytes()
    esito_prodotto_con_legame = bytes(interprete.call(
        "TalecProdottoConLegameDirettoFrontend",
        [list(sorgente_prodotto_con_legame), len(sorgente_prodotto_con_legame)],
    ))
    if len(esito_prodotto_con_legame) < 12 or u32(esito_prodotto_con_legame, 4) != 0:
        errori.append("prodotto-con-legame: produzione T0Z1 diretta fallita")
    else:
        centrale_prodotto_con_legame = esito_prodotto_con_legame[12:]
        try:
            procedure_prodotto_con_legame = semantica.tale.analizza(
                sorgente_prodotto_con_legame.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_prodotto_con_legame)
            attesa_prodotto_con_legame = semantica.tale0_centrale(
                procedure_prodotto_con_legame
            )
            if decodifica(centrale_prodotto_con_legame) != attesa_prodotto_con_legame:
                errori.append("prodotto-con-legame: T0Z1 diversa dalla forma semantica")
            if sorgente_prodotto_con_legame in centrale_prodotto_con_legame:
                errori.append("prodotto-con-legame: sorgente ancora incorporato")
            forme["aggregati/calcolo-con-legame-prodotto.tale"] = (
                b"",
                centrale_prodotto_con_legame,
            )
        except ValueError as exc:
            errori.append(f"prodotto-con-legame: produzione non valida: {exc}")

    variante_con_legame = (
        b"; legame scalare\nprocedura principale ( ) restituisce Intero .\n"
        b" sia valore : Intero = 10 pi\xc3\xb9 10 .\n"
        b" sia coppia : Vettore = vettore ( valore pi\xc3\xb9 22 , valore per 1 ) .\n"
        b" restituisce elemento ( coppia , 0 , 9 ) .\n"
    )
    esito_variante_con_legame = bytes(interprete.call(
        "TalecProdottoConLegameDirettoFrontend",
        [list(variante_con_legame), len(variante_con_legame)],
    ))
    if len(esito_variante_con_legame) < 12 or u32(esito_variante_con_legame, 4) != 0:
        errori.append("prodotto-con-legame-diretto-variante: rifiutata")
    else:
        try:
            procedure_variante_con_legame = semantica.tale.analizza(
                variante_con_legame.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_variante_con_legame)
            if decodifica(esito_variante_con_legame[12:]) != semantica.tale0_centrale(procedure_variante_con_legame):
                errori.append("prodotto-con-legame-diretto-variante: semantica diversa")
        except ValueError as exc:
            errori.append(f"prodotto-con-legame-diretto-variante: forma non valida: {exc}")

    sorgenti_con_legame_fuori_profilo = (
        b"procedura principale() restituisce Intero. sia base: Intero = 20. sia dati: Vettore = vettore(assente pi\xc3\xb9 22, base per 1). restituisce elemento(dati, 0, 0).",
        b"procedura principale() restituisce Intero. sia base: Vettore = vettore(1, 2). sia dati: Vettore = vettore(20 pi\xc3\xb9 22, 20 per 1). restituisce elemento(dati, 0, 0).",
        b"procedura principale() restituisce Intero. sia dati: Vettore = vettore(20 pi\xc3\xb9 22, 20 per 1). sia base: Intero = 20. restituisce elemento(dati, 0, 0).",
        b"procedura principale() restituisce Intero. sia base: Intero = 20. sia dati: Vettore = vettore(20 pi\xc3\xb9 22, 20 per 1). restituisce elemento(dati, 0, 0).",
        b"procedura principale() restituisce Intero. sia base: Intero = 20. sia dati: Vettore = vettore(base pi\xc3\xb9 22, base per 1). restituisce elemento(dati, 0 pi\xc3\xb9 1, 0).",
        b"procedura principale() restituisce Intero. sia base: Intero = 20. sia dati: Vettore = vettore(base pi\xc3\xb9 22, base per 1). restituisce elemento(dati, 0, 0) pi\xc3\xb9 elemento(dati, 1, 0).",
    )
    for indice, sorgente_fuori_profilo in enumerate(sorgenti_con_legame_fuori_profilo):
        esito_fuori_profilo = bytes(interprete.call(
            "TalecProdottoConLegameDirettoFrontend",
            [list(sorgente_fuori_profilo), len(sorgente_fuori_profilo)],
        ))
        if len(esito_fuori_profilo) >= 12 and u32(esito_fuori_profilo, 4) == 0:
            errori.append(
                f"prodotto-con-legame-diretto-fuori-profilo-{indice}: T0Z1 prodotta"
            )

    percorso_prodotto_con_due_legami = VETTORI_AGGREGATI / "calcolo-con-due-legami.tale"
    sorgente_prodotto_con_due_legami = percorso_prodotto_con_due_legami.read_bytes()
    esito_prodotto_con_due_legami = bytes(interprete.call(
        "TalecProdottoConDueLegamiDirettoFrontend",
        [list(sorgente_prodotto_con_due_legami), len(sorgente_prodotto_con_due_legami)],
    ))
    if len(esito_prodotto_con_due_legami) < 12 or u32(esito_prodotto_con_due_legami, 4) != 0:
        errori.append("prodotto-con-due-legami: produzione T0Z1 diretta fallita")
    else:
        centrale_prodotto_con_due_legami = esito_prodotto_con_due_legami[12:]
        try:
            procedure_prodotto_con_due_legami = semantica.tale.analizza(
                sorgente_prodotto_con_due_legami.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_prodotto_con_due_legami)
            attesa_prodotto_con_due_legami = semantica.tale0_centrale(
                procedure_prodotto_con_due_legami
            )
            if decodifica(centrale_prodotto_con_due_legami) != attesa_prodotto_con_due_legami:
                errori.append("prodotto-con-due-legami: T0Z1 diversa dalla forma semantica")
            if sorgente_prodotto_con_due_legami in centrale_prodotto_con_due_legami:
                errori.append("prodotto-con-due-legami: sorgente ancora incorporato")
            forme["aggregati/calcolo-con-due-legami-prodotto.tale"] = (
                b"", centrale_prodotto_con_due_legami,
            )
        except ValueError as exc:
            errori.append(f"prodotto-con-due-legami: produzione non valida: {exc}")

    variante_con_due_legami = (
        b"; due legami\nprocedura principale ( ) restituisce Intero .\n"
        b" sia primo : Intero = 10 pi\xc3\xb9 10 .\n"
        b" sia secondo : Intero = primo pi\xc3\xb9 2 .\n"
        b" sia coppia : Vettore = vettore ( primo pi\xc3\xb9 secondo , secondo per 1 ) .\n"
        b" restituisce elemento ( coppia , 0 , 9 ) .\n"
    )
    esito_variante_con_due_legami = bytes(interprete.call(
        "TalecProdottoConDueLegamiDirettoFrontend",
        [list(variante_con_due_legami), len(variante_con_due_legami)],
    ))
    if len(esito_variante_con_due_legami) < 12 or u32(esito_variante_con_due_legami, 4) != 0:
        errori.append("prodotto-con-due-legami-diretto-variante: rifiutata")
    else:
        try:
            procedure_variante_con_due_legami = semantica.tale.analizza(
                variante_con_due_legami.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_variante_con_due_legami)
            if decodifica(esito_variante_con_due_legami[12:]) != semantica.tale0_centrale(procedure_variante_con_due_legami):
                errori.append("prodotto-con-due-legami-diretto-variante: semantica diversa")
        except ValueError as exc:
            errori.append(f"prodotto-con-due-legami-diretto-variante: forma non valida: {exc}")

    sorgenti_con_due_legami_fuori_profilo = (
        b"procedura principale() restituisce Intero. sia base: Intero = 20. sia scarto: Intero = 22. sia dati: Vettore = vettore(base pi\xc3\xb9 scarto, scarto per 1). restituisce elemento(dati, 0, 0).",
        b"procedura principale() restituisce Intero. sia base: Intero = scarto. sia scarto: Intero = base pi\xc3\xb9 2. sia dati: Vettore = vettore(base pi\xc3\xb9 scarto, scarto per 1). restituisce elemento(dati, 0, 0).",
        b"procedura principale() restituisce Intero. sia base: Intero = 20. sia scarto: Intero = scarto pi\xc3\xb9 2. sia dati: Vettore = vettore(base pi\xc3\xb9 scarto, scarto per 1). restituisce elemento(dati, 0, 0).",
        b"procedura principale() restituisce Intero. sia base: Intero = 20. sia base: Intero = base pi\xc3\xb9 2. sia dati: Vettore = vettore(base pi\xc3\xb9 base, base per 1). restituisce elemento(dati, 0, 0).",
        b"procedura principale() restituisce Intero. sia base: Intero = 20. sia scarto: Intero = base pi\xc3\xb9 2. sia dati: Vettore = vettore(scarto pi\xc3\xb9 20, scarto per 1). restituisce elemento(dati, 0, 0).",
        b"procedura principale() restituisce Intero. sia base: Intero = 20. sia scarto: Intero = base pi\xc3\xb9 2. sia dati: Vettore = vettore(base pi\xc3\xb9 22, base per 1). restituisce elemento(dati, 0, 0).",
        b"procedura principale() restituisce Intero. sia base: Intero = 20. sia scarto: Intero = base pi\xc3\xb9 2. sia altro: Intero = scarto. sia dati: Vettore = vettore(base pi\xc3\xb9 scarto, scarto per 1). restituisce elemento(dati, 0, 0).",
        b"procedura principale() restituisce Intero. sia base: Intero = 20. sia dati: Vettore = vettore(base pi\xc3\xb9 22, base per 1). sia scarto: Intero = base pi\xc3\xb9 2. restituisce elemento(dati, 0, 0).",
        b"procedura principale() restituisce Intero. sia base: Intero = 20. sia scarto: Intero = base pi\xc3\xb9 2. sia dati: Vettore = vettore(base pi\xc3\xb9 scarto, scarto per 1). restituisce elemento(dati, 0 pi\xc3\xb9 1, 0).",
        b"procedura principale() restituisce Intero. sia base: Intero = 20. sia scarto: Intero = base pi\xc3\xb9 2. sia dati: Vettore = vettore(base pi\xc3\xb9 scarto, scarto per 1). restituisce elemento(dati, 0, 0) pi\xc3\xb9 elemento(dati, 1, 0).",
    )
    for indice, sorgente_fuori_profilo in enumerate(sorgenti_con_due_legami_fuori_profilo):
        esito_fuori_profilo = bytes(interprete.call(
            "TalecProdottoConDueLegamiDirettoFrontend",
            [list(sorgente_fuori_profilo), len(sorgente_fuori_profilo)],
        ))
        if len(esito_fuori_profilo) >= 12 and u32(esito_fuori_profilo, 4) == 0:
            errori.append(
                f"prodotto-con-due-legami-diretto-fuori-profilo-{indice}: T0Z1 prodotta"
            )

    percorso_prodotto_con_parametro = VETTORI_AGGREGATI / "calcolo-con-parametro.tale"
    sorgente_prodotto_con_parametro = percorso_prodotto_con_parametro.read_bytes()
    esito_prodotto_con_parametro = bytes(interprete.call(
        "TalecProdottoConParametroDirettoFrontend",
        [list(sorgente_prodotto_con_parametro), len(sorgente_prodotto_con_parametro)],
    ))
    if len(esito_prodotto_con_parametro) < 12 or u32(esito_prodotto_con_parametro, 4) != 0:
        errori.append("prodotto-con-parametro: produzione T0Z1 diretta fallita")
    else:
        centrale_prodotto_con_parametro = esito_prodotto_con_parametro[12:]
        incorporata_prodotto_con_parametro = bytes(interprete.call(
            "TalecTale0ProdottoConParametroDirettoCanone", []
        ))
        try:
            procedure_prodotto_con_parametro = semantica.tale.analizza(
                sorgente_prodotto_con_parametro.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_prodotto_con_parametro)
            attesa_prodotto_con_parametro = semantica.tale0_centrale(
                procedure_prodotto_con_parametro
            )
            if decodifica(centrale_prodotto_con_parametro) != attesa_prodotto_con_parametro:
                errori.append("prodotto-con-parametro: T0Z1 diversa dalla forma semantica")
            if incorporata_prodotto_con_parametro != centrale_prodotto_con_parametro:
                errori.append("prodotto-con-parametro: canone incorporato diverso")
            if sorgente_prodotto_con_parametro in centrale_prodotto_con_parametro:
                errori.append("prodotto-con-parametro: sorgente ancora incorporato")
            forme["aggregati/calcolo-con-parametro-prodotto.tale"] = (
                b"", centrale_prodotto_con_parametro,
            )
        except ValueError as exc:
            errori.append(f"prodotto-con-parametro: produzione non valida: {exc}")

    variante_con_parametro = (
        b"; parametro e legame\nprocedura combina ( ingresso : Intero ) restituisce Intero .\n"
        b" sia scarto : Intero = ingresso pi\xc3\xb9 2 .\n"
        b" sia coppia : Vettore = vettore ( ingresso pi\xc3\xb9 scarto , scarto ) .\n"
        b" restituisce elemento ( coppia , 0 , 9 ) .\n"
        b" procedura principale ( ) restituisce Intero .\n"
        b" restituisce combina ( 20 ) .\n"
    )
    esito_variante_con_parametro = bytes(interprete.call(
        "TalecProdottoConParametroDirettoFrontend",
        [list(variante_con_parametro), len(variante_con_parametro)],
    ))
    if len(esito_variante_con_parametro) < 12 or u32(esito_variante_con_parametro, 4) != 0:
        errori.append("prodotto-con-parametro-diretto-variante: rifiutata")
    else:
        try:
            procedure_variante_con_parametro = semantica.tale.analizza(
                variante_con_parametro.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_variante_con_parametro)
            if decodifica(esito_variante_con_parametro[12:]) != semantica.tale0_centrale(procedure_variante_con_parametro):
                errori.append("prodotto-con-parametro-diretto-variante: semantica diversa")
        except ValueError as exc:
            errori.append(f"prodotto-con-parametro-diretto-variante: forma non valida: {exc}")

    sorgenti_con_parametro_fuori_profilo = (
        sorgente_prodotto_con_parametro.replace(b"base pi\xc3\xb9 2", b"20 pi\xc3\xb9 2", 1),
        sorgente_prodotto_con_parametro.replace(b"base pi\xc3\xb9 scarto, scarto", b"scarto pi\xc3\xb9 0, scarto", 1),
        sorgente_prodotto_con_parametro.replace(b"base pi\xc3\xb9 scarto, scarto", b"base pi\xc3\xb9 2, base", 1),
        sorgente_prodotto_con_parametro.replace(b"calcola(20)", b"altra(20)", 1),
        sorgente_prodotto_con_parametro.replace(b"calcola(20)", b"calcola()", 1),
        sorgente_prodotto_con_parametro.replace(b"calcola(20)", b"calcola(20, 1)", 1),
        sorgente_prodotto_con_parametro.replace(b"principale()", b"principale(n: Intero)", 1),
        sorgente_prodotto_con_parametro.replace(b"calcola(base: Intero)", b"calcola(base: Intero, altro: Intero)", 1),
        sorgente_prodotto_con_parametro.replace(b"  sia dati:", b"  sia altro: Intero = scarto.\n  sia dati:", 1),
        sorgente_prodotto_con_parametro.replace(b"sia scarto: Intero", b"sia base: Intero", 1),
        sorgente_prodotto_con_parametro + b"procedura extra() restituisce Intero. restituisce 0.\n",
    )
    for indice, sorgente_fuori_profilo in enumerate(sorgenti_con_parametro_fuori_profilo):
        esito_fuori_profilo = bytes(interprete.call(
            "TalecProdottoConParametroDirettoFrontend",
            [list(sorgente_fuori_profilo), len(sorgente_fuori_profilo)],
        ))
        if len(esito_fuori_profilo) >= 12 and u32(esito_fuori_profilo, 4) == 0:
            errori.append(
                f"prodotto-con-parametro-diretto-fuori-profilo-{indice}: T0Z1 prodotta"
            )

    percorso_prodotto_con_due_parametri = VETTORI_AGGREGATI / "calcolo-con-due-parametri.tale"
    sorgente_prodotto_con_due_parametri = percorso_prodotto_con_due_parametri.read_bytes()
    esito_prodotto_con_due_parametri = bytes(interprete.call(
        "TalecProdottoConDueParametriDirettoFrontend",
        [list(sorgente_prodotto_con_due_parametri), len(sorgente_prodotto_con_due_parametri)],
    ))
    if len(esito_prodotto_con_due_parametri) < 12 or u32(esito_prodotto_con_due_parametri, 4) != 0:
        errori.append("prodotto-con-due-parametri: produzione T0Z1 diretta fallita")
    else:
        centrale_prodotto_con_due_parametri = esito_prodotto_con_due_parametri[12:]
        incorporata_prodotto_con_due_parametri = bytes(interprete.call(
            "TalecTale0ProdottoConDueParametriDirettoCanone", []
        ))
        try:
            procedure_prodotto_con_due_parametri = semantica.tale.analizza(
                sorgente_prodotto_con_due_parametri.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_prodotto_con_due_parametri)
            attesa_prodotto_con_due_parametri = semantica.tale0_centrale(
                procedure_prodotto_con_due_parametri
            )
            if decodifica(centrale_prodotto_con_due_parametri) != attesa_prodotto_con_due_parametri:
                errori.append("prodotto-con-due-parametri: T0Z1 diversa dalla forma semantica")
            if incorporata_prodotto_con_due_parametri != centrale_prodotto_con_due_parametri:
                errori.append("prodotto-con-due-parametri: canone incorporato diverso")
            if sorgente_prodotto_con_due_parametri in centrale_prodotto_con_due_parametri:
                errori.append("prodotto-con-due-parametri: sorgente ancora incorporato")
            forme["aggregati/calcolo-con-due-parametri-prodotto.tale"] = (
                b"", centrale_prodotto_con_due_parametri,
            )
        except ValueError as exc:
            errori.append(f"prodotto-con-due-parametri: produzione non valida: {exc}")

    variante_con_due_parametri = (
        b"; due parametri e legame\nprocedura combina ( sinistro : Intero , destro : Intero ) restituisce Intero .\n"
        b" sia totale : Intero = sinistro pi\xc3\xb9 destro .\n"
        b" sia coppia : Vettore = vettore ( totale pi\xc3\xb9 sinistro , destro ) .\n"
        b" restituisce elemento ( coppia , 0 , 9 ) .\n"
        b" procedura principale ( ) restituisce Intero .\n"
        b" restituisce combina ( 17 , 8 ) .\n"
    )
    esito_variante_con_due_parametri = bytes(interprete.call(
        "TalecProdottoConDueParametriDirettoFrontend",
        [list(variante_con_due_parametri), len(variante_con_due_parametri)],
    ))
    if len(esito_variante_con_due_parametri) < 12 or u32(esito_variante_con_due_parametri, 4) != 0:
        errori.append("prodotto-con-due-parametri-diretto-variante: rifiutata")
    else:
        try:
            procedure_variante_con_due_parametri = semantica.tale.analizza(
                variante_con_due_parametri.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_variante_con_due_parametri)
            if decodifica(esito_variante_con_due_parametri[12:]) != semantica.tale0_centrale(procedure_variante_con_due_parametri):
                errori.append("prodotto-con-due-parametri-diretto-variante: semantica diversa")
        except ValueError as exc:
            errori.append(f"prodotto-con-due-parametri-diretto-variante: forma non valida: {exc}")

    sorgenti_con_due_parametri_fuori_profilo = (
        sorgente_prodotto_con_due_parametri.replace(b"base pi\xc3\xb9 incremento", b"base pi\xc3\xb9 8", 1),
        sorgente_prodotto_con_due_parametri.replace(b"base pi\xc3\xb9 incremento", b"17 pi\xc3\xb9 incremento", 1),
        sorgente_prodotto_con_due_parametri.replace(b"totale pi\xc3\xb9 base, incremento", b"totale pi\xc3\xb9 0, incremento", 1),
        sorgente_prodotto_con_due_parametri.replace(b"calcola(17, 8)", b"altra(17, 8)", 1),
        sorgente_prodotto_con_due_parametri.replace(b"calcola(17, 8)", b"calcola()", 1),
        sorgente_prodotto_con_due_parametri.replace(b"calcola(17, 8)", b"calcola(17)", 1),
        sorgente_prodotto_con_due_parametri.replace(b"calcola(17, 8)", b"calcola(17, 8, 1)", 1),
        sorgente_prodotto_con_due_parametri.replace(b"incremento: Intero", b"base: Intero", 1),
        sorgente_prodotto_con_due_parametri.replace(b"incremento: Intero", b"incremento: Logico", 1),
        sorgente_prodotto_con_due_parametri.replace(b"  sia dati:", b"  sia altro: Intero = totale.\n  sia dati:", 1),
        sorgente_prodotto_con_due_parametri + b"procedura extra() restituisce Intero. restituisce 0.\n",
    )
    for indice, sorgente_fuori_profilo in enumerate(sorgenti_con_due_parametri_fuori_profilo):
        esito_fuori_profilo = bytes(interprete.call(
            "TalecProdottoConDueParametriDirettoFrontend",
            [list(sorgente_fuori_profilo), len(sorgente_fuori_profilo)],
        ))
        if len(esito_fuori_profilo) >= 12 and u32(esito_fuori_profilo, 4) == 0:
            errori.append(
                f"prodotto-con-due-parametri-diretto-fuori-profilo-{indice}: T0Z1 prodotta"
            )

    percorso_prodotto_composto = VETTORI_AGGREGATI / "calcolo-composto.tale"
    sorgente_prodotto_composto = percorso_prodotto_composto.read_bytes()
    esito_prodotto_composto = bytes(interprete.call(
        "TalecProdottoCompostoDirettoFrontend",
        [list(sorgente_prodotto_composto), len(sorgente_prodotto_composto)],
    ))
    if len(esito_prodotto_composto) < 12 or u32(esito_prodotto_composto, 4) != 0:
        errori.append("prodotto-composto: produzione T0Z1 diretta fallita")
    else:
        centrale_prodotto_composto = esito_prodotto_composto[12:]
        incorporata_prodotto_composto = bytes(interprete.call(
            "TalecTale0ProdottoCompostoDirettoCanone", []
        ))
        try:
            procedure_prodotto_composto = semantica.tale.analizza(
                sorgente_prodotto_composto.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_prodotto_composto)
            attesa_prodotto_composto = semantica.tale0_centrale(
                procedure_prodotto_composto
            )
            if decodifica(centrale_prodotto_composto) != attesa_prodotto_composto:
                errori.append("prodotto-composto: T0Z1 diversa dalla forma semantica")
            if incorporata_prodotto_composto != centrale_prodotto_composto:
                errori.append("prodotto-composto: canone incorporato diverso")
            if sorgente_prodotto_composto in centrale_prodotto_composto:
                errori.append("prodotto-composto: sorgente ancora incorporato")
            forme["aggregati/calcolo-composto-prodotto.tale"] = (
                b"", centrale_prodotto_composto,
            )
        except ValueError as exc:
            errori.append(f"prodotto-composto: produzione non valida: {exc}")

    variante_prodotto_composto = (
        b"; composizione di due chiamate\nprocedura combina ( sinistro : Intero , destro : Intero ) restituisce Intero .\n"
        b" sia totale : Intero = sinistro pi\xc3\xb9 destro .\n"
        b" sia coppia : Vettore = vettore ( totale pi\xc3\xb9 sinistro , destro ) .\n"
        b" restituisce elemento ( coppia , 0 , 9 ) .\n"
        b" procedura avanza ( ingresso : Intero ) restituisce Intero .\n"
        b" restituisce ingresso pi\xc3\xb9 1 .\n"
        b" procedura principale ( ) restituisce Intero .\n"
        b" restituisce avanza ( combina ( 17 , 7 ) ) .\n"
    )
    esito_variante_prodotto_composto = bytes(interprete.call(
        "TalecProdottoCompostoDirettoFrontend",
        [list(variante_prodotto_composto), len(variante_prodotto_composto)],
    ))
    if len(esito_variante_prodotto_composto) < 12 or u32(esito_variante_prodotto_composto, 4) != 0:
        errori.append("prodotto-composto-diretto-variante: rifiutata")
    else:
        try:
            procedure_variante_prodotto_composto = semantica.tale.analizza(
                variante_prodotto_composto.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_variante_prodotto_composto)
            if decodifica(esito_variante_prodotto_composto[12:]) != semantica.tale0_centrale(procedure_variante_prodotto_composto):
                errori.append("prodotto-composto-diretto-variante: semantica diversa")
        except ValueError as exc:
            errori.append(f"prodotto-composto-diretto-variante: forma non valida: {exc}")

    sorgenti_prodotto_composto_fuori_profilo = (
        sorgente_prodotto_composto.replace(b"valore pi\xc3\xb9 1", b"1 pi\xc3\xb9 1", 1),
        sorgente_prodotto_composto.replace(b"valore: Intero", b"valore: Intero, altro: Intero", 1),
        sorgente_prodotto_composto.replace(b"incrementa(valore", b"calcola(valore", 1),
        sorgente_prodotto_composto.replace(b"incrementa(valore", b"incrementa(incrementa", 1),
        sorgente_prodotto_composto.replace(b"incrementa(calcola", b"altra(calcola", 1),
        sorgente_prodotto_composto.replace(b"incrementa(calcola", b"incrementa(altra", 1),
        sorgente_prodotto_composto.replace(b"incrementa(calcola(17, 7))", b"calcola(17, 7)", 1),
        sorgente_prodotto_composto.replace(b"incrementa(calcola(17, 7))", b"incrementa(41)", 1),
        sorgente_prodotto_composto.replace(b"incrementa(calcola(17, 7))", b"incrementa(incrementa(calcola(17, 7)))", 1),
        sorgente_prodotto_composto.replace(b"restituisce valore pi\xc3\xb9 1", b"restituisce calcola(17, 7)", 1),
        sorgente_prodotto_composto.replace(b"procedura incrementa", b"procedura principale", 1),
        sorgente_prodotto_composto + b"procedura extra() restituisce Intero. restituisce 0.\n",
    )
    for indice, sorgente_fuori_profilo in enumerate(sorgenti_prodotto_composto_fuori_profilo):
        esito_fuori_profilo = bytes(interprete.call(
            "TalecProdottoCompostoDirettoFrontend",
            [list(sorgente_fuori_profilo), len(sorgente_fuori_profilo)],
        ))
        if len(esito_fuori_profilo) >= 12 and u32(esito_fuori_profilo, 4) == 0:
            errori.append(
                f"prodotto-composto-diretto-fuori-profilo-{indice}: T0Z1 prodotta"
            )

    percorso_prodotto_composto_nominato = (
        VETTORI_AGGREGATI / "calcolo-composto-nominato.tale"
    )
    sorgente_prodotto_composto_nominato = percorso_prodotto_composto_nominato.read_bytes()
    esito_prodotto_composto_nominato = bytes(interprete.call(
        "TalecProdottoCompostoNominatoDirettoFrontend",
        [list(sorgente_prodotto_composto_nominato), len(sorgente_prodotto_composto_nominato)],
    ))
    if (
        len(esito_prodotto_composto_nominato) < 12
        or u32(esito_prodotto_composto_nominato, 4) != 0
    ):
        errori.append("prodotto-composto-nominato: produzione T0Z1 diretta fallita")
    else:
        centrale_prodotto_composto_nominato = esito_prodotto_composto_nominato[12:]
        incorporata_prodotto_composto_nominato = bytes(interprete.call(
            "TalecTale0ProdottoCompostoNominatoDirettoCanone", []
        ))
        try:
            procedure_prodotto_composto_nominato = semantica.tale.analizza(
                sorgente_prodotto_composto_nominato.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_prodotto_composto_nominato)
            attesa_prodotto_composto_nominato = semantica.tale0_centrale(
                procedure_prodotto_composto_nominato
            )
            if decodifica(centrale_prodotto_composto_nominato) != attesa_prodotto_composto_nominato:
                errori.append("prodotto-composto-nominato: T0Z1 diversa dalla forma semantica")
            if incorporata_prodotto_composto_nominato != centrale_prodotto_composto_nominato:
                errori.append("prodotto-composto-nominato: canone incorporato diverso")
            if sorgente_prodotto_composto_nominato in centrale_prodotto_composto_nominato:
                errori.append("prodotto-composto-nominato: sorgente ancora incorporato")
            forme["aggregati/calcolo-composto-nominato-prodotto.tale"] = (
                b"", centrale_prodotto_composto_nominato,
            )
        except ValueError as exc:
            errori.append(f"prodotto-composto-nominato: produzione non valida: {exc}")

    variante_prodotto_composto_nominato = (
        sorgente_prodotto_composto_nominato
        .replace(b"risultato", b"uscita")
        .replace(b"calcola(8, 4)", b"calcola ( 7 , 5 )")
    )
    esito_variante_prodotto_composto_nominato = bytes(interprete.call(
        "TalecProdottoCompostoNominatoDirettoFrontend",
        [list(variante_prodotto_composto_nominato), len(variante_prodotto_composto_nominato)],
    ))
    if (
        len(esito_variante_prodotto_composto_nominato) < 12
        or u32(esito_variante_prodotto_composto_nominato, 4) != 0
    ):
        errori.append("prodotto-composto-nominato-diretto-variante: rifiutata")
    else:
        try:
            procedure_variante_prodotto_composto_nominato = semantica.tale.analizza(
                variante_prodotto_composto_nominato.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_variante_prodotto_composto_nominato)
            if (
                decodifica(esito_variante_prodotto_composto_nominato[12:])
                != semantica.tale0_centrale(procedure_variante_prodotto_composto_nominato)
            ):
                errori.append("prodotto-composto-nominato-diretto-variante: semantica diversa")
        except ValueError as exc:
            errori.append(
                f"prodotto-composto-nominato-diretto-variante: forma non valida: {exc}"
            )

    sorgenti_prodotto_composto_nominato_fuori_profilo = (
        sorgente_prodotto_composto_nominato.replace(b"risultato: Intero", b"risultato: Logico", 1),
        sorgente_prodotto_composto_nominato.replace(b"incrementa(calcola(8, 4))", b"calcola(8, 4)", 1),
        sorgente_prodotto_composto_nominato.replace(b"incrementa(calcola(8, 4))", b"incrementa(20)", 1),
        sorgente_prodotto_composto_nominato.replace(b"incrementa(calcola(8, 4))", b"incrementa(incrementa(calcola(8, 4)))", 1),
        sorgente_prodotto_composto_nominato.replace(b"risultato pi\xc3\xb9 risultato", b"risultato", 1),
        sorgente_prodotto_composto_nominato.replace(b"risultato pi\xc3\xb9 risultato", b"risultato pi\xc3\xb9 0", 1),
        sorgente_prodotto_composto_nominato.replace(b"risultato pi\xc3\xb9 risultato", b"incrementa(calcola(8, 4)) pi\xc3\xb9 risultato", 1),
        sorgente_prodotto_composto_nominato.replace(b"  restituisce risultato", b"  sia altro: Intero = risultato.\n  restituisce risultato", 1),
        sorgente_prodotto_composto_nominato.replace(b"sia risultato: Intero", b"sia calcola: Intero", 1),
        sorgente_prodotto_composto_nominato.replace(b"risultato pi\xc3\xb9 risultato", b"risultato pi\xc3\xb9 assente", 1),
        sorgente_prodotto_composto_nominato.replace(b"incrementa(calcola(8, 4))", b"altra(calcola(8, 4))", 1),
        sorgente_prodotto_composto_nominato + b"procedura extra() restituisce Intero. restituisce 0.\n",
    )
    for indice, sorgente_fuori_profilo in enumerate(
        sorgenti_prodotto_composto_nominato_fuori_profilo
    ):
        esito_fuori_profilo = bytes(interprete.call(
            "TalecProdottoCompostoNominatoDirettoFrontend",
            [list(sorgente_fuori_profilo), len(sorgente_fuori_profilo)],
        ))
        if len(esito_fuori_profilo) >= 12 and u32(esito_fuori_profilo, 4) == 0:
            errori.append(
                f"prodotto-composto-nominato-diretto-fuori-profilo-{indice}: T0Z1 prodotta"
            )

    percorso_due_risultati_calcolati = (
        VETTORI_AGGREGATI / "due-risultati-calcolati.tale"
    )
    sorgente_due_risultati_calcolati = percorso_due_risultati_calcolati.read_bytes()
    esito_due_risultati_calcolati = bytes(interprete.call(
        "TalecDueRisultatiCalcolatiDirettoFrontend",
        [list(sorgente_due_risultati_calcolati), len(sorgente_due_risultati_calcolati)],
    ))
    if (
        len(esito_due_risultati_calcolati) < 12
        or u32(esito_due_risultati_calcolati, 4) != 0
    ):
        errori.append("due-risultati-calcolati: produzione T0Z1 diretta fallita")
    else:
        centrale_due_risultati_calcolati = esito_due_risultati_calcolati[12:]
        incorporata_due_risultati_calcolati = bytes(interprete.call(
            "TalecTale0DueRisultatiCalcolatiDirettoCanone", []
        ))
        try:
            procedure_due_risultati_calcolati = semantica.tale.analizza(
                sorgente_due_risultati_calcolati.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_due_risultati_calcolati)
            attesa_due_risultati_calcolati = semantica.tale0_centrale(
                procedure_due_risultati_calcolati
            )
            if decodifica(centrale_due_risultati_calcolati) != attesa_due_risultati_calcolati:
                errori.append("due-risultati-calcolati: T0Z1 diversa dalla forma semantica")
            if incorporata_due_risultati_calcolati != centrale_due_risultati_calcolati:
                errori.append("due-risultati-calcolati: canone incorporato diverso")
            if sorgente_due_risultati_calcolati in centrale_due_risultati_calcolati:
                errori.append("due-risultati-calcolati: sorgente ancora incorporato")
            forme["aggregati/due-risultati-calcolati-prodotto.tale"] = (
                b"", centrale_due_risultati_calcolati,
            )
        except ValueError as exc:
            errori.append(f"due-risultati-calcolati: produzione non valida: {exc}")

    variante_due_risultati_calcolati = (
        sorgente_due_risultati_calcolati
        .replace(b"calcola", b"combina")
        .replace(b"incrementa", b"avanza")
        .replace(b"avanza(9)", b"avanza ( 8 )")
        .replace(b"avanza(21)", b"avanza ( 25 )")
    )
    esito_variante_due_risultati_calcolati = bytes(interprete.call(
        "TalecDueRisultatiCalcolatiDirettoFrontend",
        [list(variante_due_risultati_calcolati), len(variante_due_risultati_calcolati)],
    ))
    if (
        len(esito_variante_due_risultati_calcolati) < 12
        or u32(esito_variante_due_risultati_calcolati, 4) != 0
    ):
        errori.append("due-risultati-calcolati-diretto-variante: rifiutata")
    else:
        try:
            procedure_variante_due_risultati = semantica.tale.analizza(
                variante_due_risultati_calcolati.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_variante_due_risultati)
            if (
                decodifica(esito_variante_due_risultati_calcolati[12:])
                != semantica.tale0_centrale(procedure_variante_due_risultati)
            ):
                errori.append("due-risultati-calcolati-diretto-variante: semantica diversa")
        except ValueError as exc:
            errori.append(
                f"due-risultati-calcolati-diretto-variante: forma non valida: {exc}"
            )

    sorgenti_due_risultati_fuori_profilo = (
        sorgente_due_risultati_calcolati.replace(b"incrementa(9)", b"9", 1),
        sorgente_due_risultati_calcolati.replace(b"incrementa(21)", b"21", 1),
        sorgente_due_risultati_calcolati.replace(b"calcola(incrementa(9), incrementa(21))", b"calcola(9, 21)", 1),
        sorgente_due_risultati_calcolati.replace(b"calcola(incrementa(9), incrementa(21))", b"incrementa(incrementa(9))", 1),
        sorgente_due_risultati_calcolati.replace(b"incrementa(9)", b"altra(9)", 1),
        sorgente_due_risultati_calcolati.replace(b"incrementa(9)", b"incrementa(incrementa(9))", 1),
        sorgente_due_risultati_calcolati.replace(b"incrementa(9)", b"incrementa(9, 0)", 1),
        sorgente_due_risultati_calcolati.replace(b"incrementa(9)", b"incrementa(9 pi\xc3\xb9 0)", 1),
        sorgente_due_risultati_calcolati.replace(b"incrementa(21)", b"calcola(10, 1)", 1),
        sorgente_due_risultati_calcolati.replace(b"valore pi\xc3\xb9 1", b"1 pi\xc3\xb9 1", 1),
        sorgente_due_risultati_calcolati.replace(b", incrementa(21)", b"", 1),
        sorgente_due_risultati_calcolati + b"procedura extra() restituisce Intero. restituisce 0.\n",
    )
    for indice, sorgente_fuori_profilo in enumerate(
        sorgenti_due_risultati_fuori_profilo
    ):
        esito_fuori_profilo = bytes(interprete.call(
            "TalecDueRisultatiCalcolatiDirettoFrontend",
            [list(sorgente_fuori_profilo), len(sorgente_fuori_profilo)],
        ))
        if len(esito_fuori_profilo) >= 12 and u32(esito_fuori_profilo, 4) == 0:
            errori.append(
                f"due-risultati-calcolati-diretto-fuori-profilo-{indice}: T0Z1 prodotta"
            )

    percorso_due_risultati_calcolati_nominati = (
        VETTORI_AGGREGATI / "due-risultati-calcolati-nominati.tale"
    )
    sorgente_due_risultati_calcolati_nominati = (
        percorso_due_risultati_calcolati_nominati.read_bytes()
    )
    esito_due_risultati_calcolati_nominati = bytes(interprete.call(
        "TalecDueRisultatiCalcolatiNominatiDirettoFrontend",
        [
            list(sorgente_due_risultati_calcolati_nominati),
            len(sorgente_due_risultati_calcolati_nominati),
        ],
    ))
    if (
        len(esito_due_risultati_calcolati_nominati) < 12
        or u32(esito_due_risultati_calcolati_nominati, 4) != 0
    ):
        errori.append(
            "due-risultati-calcolati-nominati: produzione T0Z1 diretta fallita"
        )
    else:
        centrale_due_risultati_calcolati_nominati = (
            esito_due_risultati_calcolati_nominati[12:]
        )
        incorporata_due_risultati_calcolati_nominati = bytes(interprete.call(
            "TalecTale0DueRisultatiCalcolatiNominatiDirettoCanone", []
        ))
        try:
            procedure_due_risultati_calcolati_nominati = semantica.tale.analizza(
                sorgente_due_risultati_calcolati_nominati.decode("utf-8")
            )
            semantica.tale.verifica_tipi(
                procedure_due_risultati_calcolati_nominati
            )
            attesa_due_risultati_calcolati_nominati = semantica.tale0_centrale(
                procedure_due_risultati_calcolati_nominati
            )
            if (
                decodifica(centrale_due_risultati_calcolati_nominati)
                != attesa_due_risultati_calcolati_nominati
            ):
                errori.append(
                    "due-risultati-calcolati-nominati: T0Z1 diversa dalla forma semantica"
                )
            if (
                incorporata_due_risultati_calcolati_nominati
                != centrale_due_risultati_calcolati_nominati
            ):
                errori.append(
                    "due-risultati-calcolati-nominati: canone incorporato diverso"
                )
            if (
                sorgente_due_risultati_calcolati_nominati
                in centrale_due_risultati_calcolati_nominati
            ):
                errori.append(
                    "due-risultati-calcolati-nominati: sorgente ancora incorporato"
                )
            forme["aggregati/due-risultati-calcolati-nominati-prodotto.tale"] = (
                b"", centrale_due_risultati_calcolati_nominati,
            )
        except ValueError as exc:
            errori.append(
                f"due-risultati-calcolati-nominati: produzione non valida: {exc}"
            )

    variante_due_risultati_calcolati_nominati = (
        sorgente_due_risultati_calcolati_nominati
        .replace(b"calcola", b"combina")
        .replace(b"incrementa", b"avanza")
        .replace(b"primo", b"iniziale")
        .replace(b"secondo", b"finale")
        .replace(b"avanza(9)", b"avanza ( 8 )")
        .replace(b"avanza(21)", b"avanza ( 23 )")
    )
    esito_variante_due_risultati_calcolati_nominati = bytes(interprete.call(
        "TalecDueRisultatiCalcolatiNominatiDirettoFrontend",
        [
            list(variante_due_risultati_calcolati_nominati),
            len(variante_due_risultati_calcolati_nominati),
        ],
    ))
    if (
        len(esito_variante_due_risultati_calcolati_nominati) < 12
        or u32(esito_variante_due_risultati_calcolati_nominati, 4) != 0
    ):
        errori.append("due-risultati-calcolati-nominati-variante: rifiutata")
    else:
        try:
            procedure_variante_due_risultati_nominati = semantica.tale.analizza(
                variante_due_risultati_calcolati_nominati.decode("utf-8")
            )
            semantica.tale.verifica_tipi(
                procedure_variante_due_risultati_nominati
            )
            if (
                decodifica(esito_variante_due_risultati_calcolati_nominati[12:])
                != semantica.tale0_centrale(
                    procedure_variante_due_risultati_nominati
                )
            ):
                errori.append(
                    "due-risultati-calcolati-nominati-variante: semantica diversa"
                )
        except ValueError as exc:
            errori.append(
                f"due-risultati-calcolati-nominati-variante: forma non valida: {exc}"
            )

    prima_riga_legame = b"  sia primo: Intero = incrementa(9).\n"
    seconda_riga_legame = b"  sia secondo: Intero = incrementa(21).\n"
    sorgenti_due_risultati_nominati_fuori_profilo = (
        sorgente_due_risultati_calcolati_nominati.replace(prima_riga_legame, b"", 1),
        sorgente_due_risultati_calcolati_nominati.replace(seconda_riga_legame, b"", 1),
        sorgente_due_risultati_calcolati_nominati.replace(b"sia secondo:", b"sia primo:", 1),
        sorgente_due_risultati_calcolati_nominati.replace(b"primo: Intero", b"primo: Logico", 1),
        sorgente_due_risultati_calcolati_nominati.replace(b"incrementa(9)", b"9", 1),
        sorgente_due_risultati_calcolati_nominati.replace(b"incrementa(21)", b"21", 1),
        sorgente_due_risultati_calcolati_nominati.replace(b"incrementa(9)", b"altra(9)", 1),
        sorgente_due_risultati_calcolati_nominati.replace(b"incrementa(21)", b"incrementa(incrementa(21))", 1),
        sorgente_due_risultati_calcolati_nominati.replace(b"calcola(primo, secondo)", b"calcola(secondo, primo)", 1),
        sorgente_due_risultati_calcolati_nominati.replace(b"calcola(primo, secondo)", b"calcola(primo, primo)", 1),
        sorgente_due_risultati_calcolati_nominati.replace(b"calcola(primo, secondo)", b"calcola(primo, 22)", 1),
        sorgente_due_risultati_calcolati_nominati.replace(b"incrementa(21)", b"incrementa(primo)", 1),
        sorgente_due_risultati_calcolati_nominati.replace(
            b"  restituisce calcola(primo, secondo).",
            b"  sia terzo: Intero = incrementa(0).\n  restituisce calcola(primo, secondo).",
            1,
        ),
        sorgente_due_risultati_calcolati_nominati
        + b"procedura extra() restituisce Intero. restituisce 0.\n",
    )
    for indice, sorgente_fuori_profilo in enumerate(
        sorgenti_due_risultati_nominati_fuori_profilo
    ):
        esito_fuori_profilo = bytes(interprete.call(
            "TalecDueRisultatiCalcolatiNominatiDirettoFrontend",
            [list(sorgente_fuori_profilo), len(sorgente_fuori_profilo)],
        ))
        if len(esito_fuori_profilo) >= 12 and u32(esito_fuori_profilo, 4) == 0:
            errori.append(
                f"due-risultati-calcolati-nominati-fuori-profilo-{indice}: T0Z1 prodotta"
            )

    percorso_due_produttori_distinti = (
        VETTORI_AGGREGATI / "due-produttori-distinti-nominati.tale"
    )
    sorgente_due_produttori_distinti = percorso_due_produttori_distinti.read_bytes()
    esito_due_produttori_distinti = bytes(interprete.call(
        "TalecDueProduttoriDistintiNominatiDirettoFrontend",
        [list(sorgente_due_produttori_distinti), len(sorgente_due_produttori_distinti)],
    ))
    if (
        len(esito_due_produttori_distinti) < 12
        or u32(esito_due_produttori_distinti, 4) != 0
    ):
        errori.append("due-produttori-distinti: produzione T0Z1 diretta fallita")
    else:
        centrale_due_produttori_distinti = esito_due_produttori_distinti[12:]
        incorporata_due_produttori_distinti = bytes(interprete.call(
            "TalecTale0DueProduttoriDistintiNominatiDirettoCanone", []
        ))
        try:
            procedure_due_produttori_distinti = semantica.tale.analizza(
                sorgente_due_produttori_distinti.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_due_produttori_distinti)
            attesa_due_produttori_distinti = semantica.tale0_centrale(
                procedure_due_produttori_distinti
            )
            if decodifica(centrale_due_produttori_distinti) != attesa_due_produttori_distinti:
                errori.append("due-produttori-distinti: T0Z1 diversa dalla forma semantica")
            if incorporata_due_produttori_distinti != centrale_due_produttori_distinti:
                errori.append("due-produttori-distinti: canone incorporato diverso")
            if sorgente_due_produttori_distinti in centrale_due_produttori_distinti:
                errori.append("due-produttori-distinti: sorgente ancora incorporato")
            forme["aggregati/due-produttori-distinti-nominati-prodotto.tale"] = (
                b"", centrale_due_produttori_distinti,
            )
        except ValueError as exc:
            errori.append(f"due-produttori-distinti: produzione non valida: {exc}")

    variante_due_produttori_distinti = (
        sorgente_due_produttori_distinti
        .replace(b"calcola", b"combina")
        .replace(b"incrementa", b"avanza")
        .replace(b"raddoppia", b"duplica")
        .replace(b"valore", b"dato")
        .replace(b"primo", b"iniziale")
        .replace(b"secondo", b"finale")
        .replace(b"avanza(9)", b"avanza ( 8 )")
        .replace(b"duplica(11)", b"duplica ( 12 )")
    )
    esito_variante_due_produttori_distinti = bytes(interprete.call(
        "TalecDueProduttoriDistintiNominatiDirettoFrontend",
        [list(variante_due_produttori_distinti), len(variante_due_produttori_distinti)],
    ))
    if (
        len(esito_variante_due_produttori_distinti) < 12
        or u32(esito_variante_due_produttori_distinti, 4) != 0
    ):
        errori.append("due-produttori-distinti-variante: rifiutata")
    else:
        try:
            procedure_variante_due_produttori = semantica.tale.analizza(
                variante_due_produttori_distinti.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_variante_due_produttori)
            if (
                decodifica(esito_variante_due_produttori_distinti[12:])
                != semantica.tale0_centrale(procedure_variante_due_produttori)
            ):
                errori.append("due-produttori-distinti-variante: semantica diversa")
        except ValueError as exc:
            errori.append(f"due-produttori-distinti-variante: forma non valida: {exc}")

    prima_riga_produttori = b"  sia primo: Intero = incrementa(9).\n"
    seconda_riga_produttori = b"  sia secondo: Intero = raddoppia(11).\n"
    sorgenti_due_produttori_fuori_profilo = (
        sorgente_due_produttori_distinti.replace(prima_riga_produttori, b"", 1),
        sorgente_due_produttori_distinti.replace(seconda_riga_produttori, b"", 1),
        sorgente_due_produttori_distinti.replace(b"procedura raddoppia", b"procedura incrementa", 1),
        sorgente_due_produttori_distinti.replace(b"incrementa(9)", b"raddoppia(9)", 1),
        sorgente_due_produttori_distinti.replace(b"raddoppia(11)", b"incrementa(11)", 1),
        sorgente_due_produttori_distinti.replace(b"incrementa(9)", b"9", 1),
        sorgente_due_produttori_distinti.replace(b"raddoppia(11)", b"11", 1),
        sorgente_due_produttori_distinti.replace(b"raddoppia(11)", b"raddoppia(raddoppia(11))", 1),
        sorgente_due_produttori_distinti.replace(b"raddoppia(11)", b"raddoppia(primo)", 1),
        sorgente_due_produttori_distinti.replace(b"calcola(primo, secondo)", b"calcola(secondo, primo)", 1),
        sorgente_due_produttori_distinti.replace(b"calcola(primo, secondo)", b"calcola(primo, primo)", 1),
        sorgente_due_produttori_distinti.replace(b"valore per 2", b"valore pi\xc3\xb9 1", 1),
        sorgente_due_produttori_distinti.replace(b"valore per 2", b"2 per 2", 1),
        sorgente_due_produttori_distinti.replace(b"raddoppia(valore: Intero)", b"raddoppia(valore: Intero, altro: Intero)", 1),
        sorgente_due_produttori_distinti.replace(
            b"  restituisce calcola(primo, secondo).",
            b"  sia terzo: Intero = incrementa(0).\n  restituisce calcola(primo, secondo).",
            1,
        ),
        sorgente_due_produttori_distinti
        + b"procedura extra() restituisce Intero. restituisce 0.\n",
    )
    for indice, sorgente_fuori_profilo in enumerate(
        sorgenti_due_produttori_fuori_profilo
    ):
        esito_fuori_profilo = bytes(interprete.call(
            "TalecDueProduttoriDistintiNominatiDirettoFrontend",
            [list(sorgente_fuori_profilo), len(sorgente_fuori_profilo)],
        ))
        if len(esito_fuori_profilo) >= 12 and u32(esito_fuori_profilo, 4) == 0:
            errori.append(
                f"due-produttori-distinti-fuori-profilo-{indice}: T0Z1 prodotta"
            )

    percorso_riuso_risultato = (
        VETTORI_AGGREGATI / "riuso-risultato-fra-procedure.tale"
    )
    sorgente_riuso_risultato = percorso_riuso_risultato.read_bytes()
    esito_riuso_risultato = bytes(interprete.call(
        "TalecRiusoRisultatoFraProcedureDirettoFrontend",
        [list(sorgente_riuso_risultato), len(sorgente_riuso_risultato)],
    ))
    if len(esito_riuso_risultato) < 12 or u32(esito_riuso_risultato, 4) != 0:
        errori.append("riuso-risultato: produzione T0Z1 diretta fallita")
    else:
        centrale_riuso_risultato = esito_riuso_risultato[12:]
        incorporata_riuso_risultato = bytes(interprete.call(
            "TalecTale0RiusoRisultatoFraProcedureDirettoCanone", []
        ))
        try:
            procedure_riuso_risultato = semantica.tale.analizza(
                sorgente_riuso_risultato.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_riuso_risultato)
            attesa_riuso_risultato = semantica.tale0_centrale(
                procedure_riuso_risultato
            )
            if decodifica(centrale_riuso_risultato) != attesa_riuso_risultato:
                errori.append("riuso-risultato: T0Z1 diversa dalla forma semantica")
            if incorporata_riuso_risultato != centrale_riuso_risultato:
                errori.append("riuso-risultato: canone incorporato diverso")
            if sorgente_riuso_risultato in centrale_riuso_risultato:
                errori.append("riuso-risultato: sorgente ancora incorporato")
            forme["aggregati/riuso-risultato-fra-procedure-prodotto.tale"] = (
                b"", centrale_riuso_risultato,
            )
        except ValueError as exc:
            errori.append(f"riuso-risultato: produzione non valida: {exc}")

    variante_riuso_risultato = (
        sorgente_riuso_risultato
        .replace(b"calcola", b"combina")
        .replace(b"incrementa", b"prepara")
        .replace(b"aumenta", b"estendi")
        .replace(b"valore", b"dato")
        .replace(b"primo", b"origine")
        .replace(b"secondo", b"derivato")
        .replace(b"prepara(12)", b"prepara ( 12 )")
        .replace(b"estendi(origine)", b"estendi ( origine )")
    )
    esito_variante_riuso = bytes(interprete.call(
        "TalecRiusoRisultatoFraProcedureDirettoFrontend",
        [list(variante_riuso_risultato), len(variante_riuso_risultato)],
    ))
    if len(esito_variante_riuso) < 12 or u32(esito_variante_riuso, 4) != 0:
        errori.append("riuso-risultato-variante: rifiutata")
    else:
        try:
            procedure_variante_riuso = semantica.tale.analizza(
                variante_riuso_risultato.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_variante_riuso)
            if (
                decodifica(esito_variante_riuso[12:])
                != semantica.tale0_centrale(procedure_variante_riuso)
            ):
                errori.append("riuso-risultato-variante: semantica diversa")
        except ValueError as exc:
            errori.append(f"riuso-risultato-variante: forma non valida: {exc}")

    prima_riga_riuso = b"  sia primo: Intero = incrementa(12).\n"
    seconda_riga_riuso = b"  sia secondo: Intero = aumenta(primo).\n"
    sorgenti_riuso_fuori_profilo = (
        sorgente_riuso_risultato.replace(prima_riga_riuso, b"", 1),
        sorgente_riuso_risultato.replace(seconda_riga_riuso, b"", 1),
        sorgente_riuso_risultato.replace(b"procedura aumenta", b"procedura incrementa", 1),
        sorgente_riuso_risultato.replace(b"valore pi\xc3\xb9 3", b"valore pi\xc3\xb9 1", 1),
        sorgente_riuso_risultato.replace(b"aumenta(primo)", b"aumenta(13)", 1),
        sorgente_riuso_risultato.replace(b"aumenta(primo)", b"aumenta(secondo)", 1),
        sorgente_riuso_risultato.replace(b"aumenta(primo)", b"aumenta(ignoto)", 1),
        sorgente_riuso_risultato.replace(b"aumenta(primo)", b"aumenta(incrementa(12))", 1),
        sorgente_riuso_risultato.replace(b"aumenta(primo)", b"incrementa(primo)", 1),
        sorgente_riuso_risultato.replace(b"incrementa(12)", b"aumenta(12)", 1),
        sorgente_riuso_risultato.replace(b"incrementa(12)", b"12", 1),
        sorgente_riuso_risultato.replace(b"calcola(primo, secondo)", b"calcola(secondo, primo)", 1),
        sorgente_riuso_risultato.replace(b"calcola(primo, secondo)", b"calcola(primo, primo)", 1),
        sorgente_riuso_risultato.replace(b"calcola(primo, secondo)", b"calcola(secondo, secondo)", 1),
        sorgente_riuso_risultato.replace(b"valore pi\xc3\xb9 3", b"3 pi\xc3\xb9 3", 1),
        sorgente_riuso_risultato.replace(b"aumenta(valore: Intero)", b"aumenta(valore: Intero, altro: Intero)", 1),
        sorgente_riuso_risultato.replace(
            b"  restituisce calcola(primo, secondo).",
            b"  sia terzo: Intero = incrementa(primo).\n  restituisce calcola(primo, secondo).",
            1,
        ),
        sorgente_riuso_risultato
        + b"procedura extra() restituisce Intero. restituisce 0.\n",
    )
    for indice, sorgente_fuori_profilo in enumerate(
        sorgenti_riuso_fuori_profilo
    ):
        esito_fuori_profilo = bytes(interprete.call(
            "TalecRiusoRisultatoFraProcedureDirettoFrontend",
            [list(sorgente_fuori_profilo), len(sorgente_fuori_profilo)],
        ))
        if len(esito_fuori_profilo) >= 12 and u32(esito_fuori_profilo, 4) == 0:
            errori.append(f"riuso-risultato-fuori-profilo-{indice}: T0Z1 prodotta")

    percorso_ricomposizione = (
        VETTORI_AGGREGATI / "ricomposizione-due-consumatori.tale"
    )
    sorgente_ricomposizione = percorso_ricomposizione.read_bytes()
    esito_ricomposizione = bytes(interprete.call(
        "TalecRicomposizioneDueConsumatoriDirettoFrontend",
        [list(sorgente_ricomposizione), len(sorgente_ricomposizione)],
    ))
    if len(esito_ricomposizione) < 12 or u32(esito_ricomposizione, 4) != 0:
        errori.append("ricomposizione-consumatori: produzione T0Z1 diretta fallita")
    else:
        centrale_ricomposizione = esito_ricomposizione[12:]
        incorporata_ricomposizione = bytes(interprete.call(
            "TalecTale0RicomposizioneDueConsumatoriDirettoCanone", []
        ))
        try:
            procedure_ricomposizione = semantica.tale.analizza(
                sorgente_ricomposizione.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_ricomposizione)
            attesa_ricomposizione = semantica.tale0_centrale(
                procedure_ricomposizione
            )
            if decodifica(centrale_ricomposizione) != attesa_ricomposizione:
                errori.append("ricomposizione-consumatori: T0Z1 diversa dalla forma semantica")
            if incorporata_ricomposizione != centrale_ricomposizione:
                errori.append("ricomposizione-consumatori: canone incorporato diverso")
            if sorgente_ricomposizione in centrale_ricomposizione:
                errori.append("ricomposizione-consumatori: sorgente ancora incorporato")
            forme["aggregati/ricomposizione-due-consumatori-prodotto.tale"] = (
                b"", centrale_ricomposizione,
            )
        except ValueError as exc:
            errori.append(f"ricomposizione-consumatori: produzione non valida: {exc}")

    variante_ricomposizione = (
        sorgente_ricomposizione
        .replace(b"calcola", b"combina")
        .replace(b"incrementa", b"prepara")
        .replace(b"aumenta", b"estendi")
        .replace(b"raddoppia", b"duplica")
        .replace(b"valore", b"dato")
        .replace(b"origine", b"radice")
        .replace(b"primo", b"sinistro")
        .replace(b"secondo", b"destro")
        .replace(b"prepara(8)", b"prepara ( 8 )")
        .replace(b"estendi(radice)", b"estendi ( radice )")
        .replace(b"duplica(radice)", b"duplica ( radice )")
    )
    esito_variante_ricomposizione = bytes(interprete.call(
        "TalecRicomposizioneDueConsumatoriDirettoFrontend",
        [list(variante_ricomposizione), len(variante_ricomposizione)],
    ))
    if (
        len(esito_variante_ricomposizione) < 12
        or u32(esito_variante_ricomposizione, 4) != 0
    ):
        errori.append("ricomposizione-consumatori-variante: rifiutata")
    else:
        try:
            procedure_variante_ricomposizione = semantica.tale.analizza(
                variante_ricomposizione.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_variante_ricomposizione)
            if (
                decodifica(esito_variante_ricomposizione[12:])
                != semantica.tale0_centrale(procedure_variante_ricomposizione)
            ):
                errori.append("ricomposizione-consumatori-variante: semantica diversa")
        except ValueError as exc:
            errori.append(f"ricomposizione-consumatori-variante: forma non valida: {exc}")

    riga_origine = b"  sia origine: Intero = incrementa(8).\n"
    riga_primo = b"  sia primo: Intero = aumenta(origine).\n"
    riga_secondo = b"  sia secondo: Intero = raddoppia(origine).\n"
    sorgenti_ricomposizione_fuori_profilo = (
        sorgente_ricomposizione.replace(riga_origine, b"", 1),
        sorgente_ricomposizione.replace(riga_primo, b"", 1),
        sorgente_ricomposizione.replace(riga_secondo, b"", 1),
        sorgente_ricomposizione.replace(b"procedura raddoppia", b"procedura aumenta", 1),
        sorgente_ricomposizione.replace(b"valore per 2", b"valore pi\xc3\xb9 3", 1),
        sorgente_ricomposizione.replace(b"valore pi\xc3\xb9 3", b"valore pi\xc3\xb9 1", 1),
        sorgente_ricomposizione.replace(b"aumenta(origine)", b"aumenta(9)", 1),
        sorgente_ricomposizione.replace(b"raddoppia(origine)", b"raddoppia(9)", 1),
        sorgente_ricomposizione.replace(b"aumenta(origine)", b"aumenta(ignoto)", 1),
        sorgente_ricomposizione.replace(b"raddoppia(origine)", b"raddoppia(ignoto)", 1),
        sorgente_ricomposizione.replace(b"aumenta(origine)", b"aumenta(incrementa(8))", 1),
        sorgente_ricomposizione.replace(b"raddoppia(origine)", b"raddoppia(incrementa(8))", 1),
        sorgente_ricomposizione.replace(b"aumenta(origine)", b"raddoppia(origine)", 1),
        sorgente_ricomposizione.replace(b"raddoppia(origine)", b"aumenta(origine)", 1),
        sorgente_ricomposizione.replace(b"incrementa(8)", b"aumenta(8)", 1),
        sorgente_ricomposizione.replace(b"incrementa(8)", b"8", 1),
        sorgente_ricomposizione.replace(b"calcola(primo, secondo)", b"calcola(secondo, primo)", 1),
        sorgente_ricomposizione.replace(b"calcola(primo, secondo)", b"calcola(primo, primo)", 1),
        sorgente_ricomposizione.replace(b"calcola(primo, secondo)", b"calcola(secondo, secondo)", 1),
        sorgente_ricomposizione.replace(
            b"raddoppia(valore: Intero)",
            b"raddoppia(valore: Intero, altro: Intero)",
            1,
        ),
        sorgente_ricomposizione.replace(
            b"  restituisce calcola(primo, secondo).",
            b"  sia quarto: Intero = incrementa(origine).\n  restituisce calcola(primo, secondo).",
            1,
        ),
        sorgente_ricomposizione
        + b"procedura extra() restituisce Intero. restituisce 0.\n",
    )
    for indice, sorgente_fuori_profilo in enumerate(
        sorgenti_ricomposizione_fuori_profilo
    ):
        esito_fuori_profilo = bytes(interprete.call(
            "TalecRicomposizioneDueConsumatoriDirettoFrontend",
            [list(sorgente_fuori_profilo), len(sorgente_fuori_profilo)],
        ))
        if len(esito_fuori_profilo) >= 12 and u32(esito_fuori_profilo, 4) == 0:
            errori.append(
                f"ricomposizione-consumatori-fuori-profilo-{indice}: T0Z1 prodotta"
            )

    sorgente_ventaglio_condizionale = (
        semantica.VETTORE_VENTAGLIO_CONDIZIONALE_DUE_CONSUMATORI.read_bytes()
    )
    esito_storico_ventaglio = bytes(interprete.call(
        "TalecFunzioniPureFrontend",
        [list(sorgente_ventaglio_condizionale), len(sorgente_ventaglio_condizionale)],
    ))
    if len(esito_storico_ventaglio) < 12 or u32(esito_storico_ventaglio, 4) != 0:
        errori.append("ventaglio-condizionale: oracolo storico T0K1 fallito")
    else:
        storica_ventaglio_condizionale = esito_storico_ventaglio[12:]
        centrale_storica_ventaglio = bytes(interprete.call(
            "TalecTale0SemanticaDaT0",
            [list(storica_ventaglio_condizionale), len(storica_ventaglio_condizionale)],
        ))
        esito_diretto_ventaglio = bytes(interprete.call(
            "TalecVentaglioCondizionaleDueConsumatoriDirettoFrontend",
            [list(sorgente_ventaglio_condizionale), len(sorgente_ventaglio_condizionale)],
        ))
        if (
            len(esito_diretto_ventaglio) < 12
            or u32(esito_diretto_ventaglio, 4) != 0
            or u32(esito_diretto_ventaglio, 8) != len(esito_diretto_ventaglio) - 12
        ):
            errori.append("ventaglio-condizionale: parte anteriore monostadio fallita")
        else:
            centrale_ventaglio_condizionale = esito_diretto_ventaglio[12:]
            incorporata_ventaglio_condizionale = bytes(interprete.call(
                "TalecTale0VentaglioCondizionaleDueConsumatoriCanone", []
            ))
            try:
                procedure_ventaglio_condizionale = semantica.tale.analizza(
                    sorgente_ventaglio_condizionale.decode("utf-8")
                )
                semantica.tale.verifica_tipi(procedure_ventaglio_condizionale)
                attesa_ventaglio_condizionale = semantica.tale0_centrale(
                    procedure_ventaglio_condizionale
                )
                if centrale_storica_ventaglio != centrale_ventaglio_condizionale:
                    errori.append("ventaglio-condizionale: percorso diretto diverso dall'oracolo T0K1")
                if decodifica(centrale_ventaglio_condizionale) != attesa_ventaglio_condizionale:
                    errori.append("ventaglio-condizionale: T0Z1 diversa dalla forma semantica")
                if incorporata_ventaglio_condizionale != centrale_ventaglio_condizionale:
                    errori.append("ventaglio-condizionale: canone incorporato diverso")
                if sorgente_ventaglio_condizionale in centrale_ventaglio_condizionale:
                    errori.append("ventaglio-condizionale: sorgente ancora incorporato")
                forme["nucleo-semantico/ventaglio-condizionale-due-consumatori.tale"] = (
                    storica_ventaglio_condizionale,
                    centrale_ventaglio_condizionale,
                )
            except ValueError as exc:
                errori.append(f"ventaglio-condizionale: produzione non valida: {exc}")

    variante_vera_ventaglio = sorgente_ventaglio_condizionale.replace(
        b", 1).", b", 0)."
    )
    esito_variante_vera = bytes(interprete.call(
        "TalecVentaglioCondizionaleDueConsumatoriDirettoFrontend",
        [list(variante_vera_ventaglio), len(variante_vera_ventaglio)],
    ))
    if (
        len(esito_variante_vera) < 12
        or u32(esito_variante_vera, 4) != 0
        or u32(esito_variante_vera, 8) != len(esito_variante_vera) - 12
    ):
        errori.append("ventaglio-condizionale-vero: parte anteriore monostadio fallita")
    else:
        centrale_variante_vera = esito_variante_vera[12:]
        esito_storico_variante = bytes(interprete.call(
            "TalecFunzioniPureFrontend",
            [list(variante_vera_ventaglio), len(variante_vera_ventaglio)],
        ))
        if len(esito_storico_variante) < 12 or u32(esito_storico_variante, 4) != 0:
            errori.append("ventaglio-condizionale-vero: oracolo storico T0K1 fallito")
        else:
            centrale_storica_variante = bytes(interprete.call(
                "TalecTale0SemanticaDaT0",
                [list(esito_storico_variante[12:]), len(esito_storico_variante) - 12],
            ))
            if centrale_storica_variante != centrale_variante_vera:
                errori.append("ventaglio-condizionale-vero: percorso diretto diverso dall'oracolo T0K1")
        try:
            procedure_variante_vera = semantica.tale.analizza(
                variante_vera_ventaglio.decode("utf-8")
            )
            semantica.tale.verifica_tipi(procedure_variante_vera)
            if decodifica(centrale_variante_vera) != semantica.tale0_centrale(
                procedure_variante_vera
            ):
                errori.append("ventaglio-condizionale-vero: semantica diversa")
        except ValueError as exc:
            errori.append(f"ventaglio-condizionale-vero: forma non valida: {exc}")

    sorgenti_ventaglio_ostili = (
        sorgente_ventaglio_condizionale.replace(b"aumenta(valore)", b"ignota(valore)", 1),
        sorgente_ventaglio_condizionale.replace(b"aumenta(valore)", b"aumenta()", 1),
        sorgente_ventaglio_condizionale.replace(b"scegli(incrementa(20), 1)", b"scegli(incrementa(20))", 1),
        sorgente_ventaglio_condizionale.replace(b"scegli(incrementa(20), 1)", b"scegli(incrementa(20), 1, 0)", 1),
        sorgente_ventaglio_condizionale.replace(b"selettore uguale 0", b"ignoto uguale 0", 1),
        sorgente_ventaglio_condizionale.replace(b"aumenta(valore) altrimenti", b"selettore uguale 0 altrimenti", 1),
        sorgente_ventaglio_condizionale.replace(b" altrimenti raddoppia(valore)", b" raddoppia(valore)", 1),
        sorgente_ventaglio_condizionale.replace(b"raddoppia(valore)", b"raddoppia(valore, selettore)", 1),
    )
    for indice, sorgente_ostile in enumerate(sorgenti_ventaglio_ostili):
        esito_ostile = bytes(interprete.call(
            "TalecVentaglioCondizionaleDueConsumatoriDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(esito_ostile) >= 12 and u32(esito_ostile, 4) == 0:
            errori.append(f"ventaglio-condizionale-sorgente-ostile-{indice}: accettata")

    sorgente_risultato = (
        semantica.VETTORE_RISULTATO_ERRORE_INTERPROCEDURALE.read_bytes()
    )
    procedure_risultato = semantica.tale.analizza(
        sorgente_risultato.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_risultato)
    documento_risultato = semantica.tale0_centrale(procedure_risultato)
    risultato_risultato = bytes(interprete.call(
        "TalecRisultatoInterproceduraleDirettoFrontend",
        [list(sorgente_risultato), len(sorgente_risultato)],
    ))
    if (
        len(risultato_risultato) < 12
        or u32(risultato_risultato, 4) != 0
        or u32(risultato_risultato, 8) != len(risultato_risultato) - 12
    ):
        errori.append("risultato-interprocedurale: parte anteriore diretta fallita")
        centrale_risultato = b""
    else:
        centrale_risultato = risultato_risultato[12:]
        attesa_risultato = codifica_risultato_interprocedurale(documento_risultato)
        if centrale_risultato != attesa_risultato:
            errori.append("risultato-interprocedurale: T0Z1 diversa dall'oracolo")
        try:
            if decodifica(centrale_risultato) != documento_risultato:
                errori.append("risultato-interprocedurale: forma semantica diversa")
        except ValueError as exc:
            errori.append(f"risultato-interprocedurale: T0Z1 non valida: {exc}")
        if sorgente_risultato in centrale_risultato:
            errori.append("risultato-interprocedurale: sorgente ancora incorporato")
        forme[
            "nucleo-semantico/risultato-errore-interprocedurale.tale"
        ] = (centrale_risultato, centrale_risultato)

    sorgente_successo = sorgente_risultato.replace(
        b"errore(7)", b"successo(24)", 1
    )
    procedure_successo = semantica.tale.analizza(sorgente_successo.decode("utf-8"))
    semantica.tale.verifica_tipi(procedure_successo)
    documento_successo = semantica.tale0_centrale(procedure_successo)
    risultato_successo = bytes(interprete.call(
        "TalecRisultatoInterproceduraleDirettoFrontend",
        [list(sorgente_successo), len(sorgente_successo)],
    ))
    if (
        len(risultato_successo) < 12
        or u32(risultato_successo, 4) != 0
        or u32(risultato_successo, 8) != len(risultato_successo) - 12
    ):
        errori.append("risultato-interprocedurale-successo: parte anteriore fallita")
    else:
        centrale_successo = risultato_successo[12:]
        if centrale_successo != codifica_risultato_interprocedurale(
            documento_successo
        ):
            errori.append("risultato-interprocedurale-successo: T0Z1 diversa")
        if centrale_successo == centrale_risultato:
            errori.append("risultato-interprocedurale: le varianti collassano")

    sorgenti_risultato_ostili = (
        sorgente_risultato.replace(b"errore(7)", b"7", 1),
        sorgente_risultato.replace(b"errore(7)", b"errore()", 1),
        sorgente_risultato.replace(b"errore(7)", b"errore(7, 8)", 1),
        sorgente_risultato.replace(b"tenta().", b"ignota().", 1),
        sorgente_risultato.replace(
            b"recupera(inoltra(), 42)", b"recupera(inoltra())", 1
        ),
        sorgente_risultato.replace(
            b"recupera(inoltra(), 42)", b"inoltra()", 1
        ),
        sorgente_risultato.replace(
            b"principale() restituisce Intero",
            b"principale() restituisce RisultatoIntero",
            1,
        ),
        sorgente_risultato.replace(b"tenta()", b"tenta(n: Intero)", 1),
    )
    for indice, sorgente_ostile in enumerate(sorgenti_risultato_ostili):
        esito_ostile = bytes(interprete.call(
            "TalecRisultatoInterproceduraleDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(esito_ostile) >= 12 and u32(esito_ostile, 4) == 0:
            errori.append(f"risultato-interprocedurale-sorgente-ostile-{indice}: accettata")

    sorgente_risultato_locale = (
        semantica.VETTORE_RISULTATO_LOCALE_INTERPROCEDURALE.read_bytes()
    )
    procedure_risultato_locale = semantica.tale.analizza(
        sorgente_risultato_locale.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_risultato_locale)
    documento_risultato_locale = semantica.tale0_centrale(
        procedure_risultato_locale
    )
    risultato_risultato_locale = bytes(interprete.call(
        "TalecRisultatoLocaleDirettoFrontend",
        [list(sorgente_risultato_locale), len(sorgente_risultato_locale)],
    ))
    if (
        len(risultato_risultato_locale) < 12
        or u32(risultato_risultato_locale, 4) != 0
        or u32(risultato_risultato_locale, 8)
        != len(risultato_risultato_locale) - 12
    ):
        errori.append("risultato-locale: parte anteriore diretta fallita")
        centrale_risultato_locale = b""
    else:
        centrale_risultato_locale = risultato_risultato_locale[12:]
        attesa_risultato_locale = codifica_risultato_interprocedurale(
            documento_risultato_locale
        )
        if centrale_risultato_locale != attesa_risultato_locale:
            errori.append("risultato-locale: T0Z1 diversa dall'oracolo")
        try:
            if decodifica(centrale_risultato_locale) != documento_risultato_locale:
                errori.append("risultato-locale: forma semantica diversa")
        except ValueError as exc:
            errori.append(f"risultato-locale: T0Z1 non valida: {exc}")
        if sorgente_risultato_locale in centrale_risultato_locale:
            errori.append("risultato-locale: sorgente ancora incorporato")
        forme[
            "nucleo-semantico/risultato-locale-interprocedurale.tale"
        ] = (centrale_risultato_locale, centrale_risultato_locale)

    sorgente_risultato_locale_successo = sorgente_risultato_locale.replace(
        b"errore(7)", b"successo(24)", 1
    )
    procedure_risultato_locale_successo = semantica.tale.analizza(
        sorgente_risultato_locale_successo.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_risultato_locale_successo)
    documento_risultato_locale_successo = semantica.tale0_centrale(
        procedure_risultato_locale_successo
    )
    risultato_risultato_locale_successo = bytes(interprete.call(
        "TalecRisultatoLocaleDirettoFrontend",
        [
            list(sorgente_risultato_locale_successo),
            len(sorgente_risultato_locale_successo),
        ],
    ))
    if (
        len(risultato_risultato_locale_successo) < 12
        or u32(risultato_risultato_locale_successo, 4) != 0
    ):
        errori.append("risultato-locale-successo: parte anteriore fallita")
    else:
        centrale_risultato_locale_successo = risultato_risultato_locale_successo[12:]
        if centrale_risultato_locale_successo != codifica_risultato_interprocedurale(
            documento_risultato_locale_successo
        ):
            errori.append("risultato-locale-successo: T0Z1 diversa")
        if centrale_risultato_locale_successo == centrale_risultato_locale:
            errori.append("risultato-locale: le varianti collassano")

    sorgenti_risultato_locale_ostili = (
        sorgente_risultato_locale.replace(b"sia esito", b"esito", 1),
        sorgente_risultato_locale.replace(b": RisultatoIntero =", b": Intero =", 1),
        sorgente_risultato_locale.replace(b"sia esito", b"sia altro", 1),
        sorgente_risultato_locale.replace(b"= inoltra()", b"= 7", 1),
        sorgente_risultato_locale.replace(b"inoltra().\n  restituisce", b"inoltra()\n  restituisce", 1),
        sorgente_risultato_locale.replace(b"recupera(esito, 42)", b"recupera(inoltra(), 42)", 1),
        sorgente_risultato_locale.replace(b"recupera(esito, 42)", b"recupera(altro, 42)", 1),
        sorgente_risultato_locale.replace(
            b"sia esito: RisultatoIntero = inoltra().",
            b"sia esito: RisultatoIntero = inoltra(). sia altro: RisultatoIntero = inoltra().",
            1,
        ),
    )
    for indice, sorgente_ostile in enumerate(sorgenti_risultato_locale_ostili):
        esito_ostile = bytes(interprete.call(
            "TalecRisultatoLocaleDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(esito_ostile) >= 12 and u32(esito_ostile, 4) == 0:
            errori.append(f"risultato-locale-sorgente-ostile-{indice}: accettata")

    sorgente_parametro_risultato = (
        semantica.VETTORE_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_bytes()
    )
    procedure_parametro_risultato = semantica.tale.analizza(
        sorgente_parametro_risultato.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_parametro_risultato)
    documento_parametro_risultato = semantica.tale0_centrale(
        procedure_parametro_risultato
    )
    risultato_parametro_risultato = bytes(interprete.call(
        "TalecParametroRisultatoDirettoFrontend",
        [list(sorgente_parametro_risultato), len(sorgente_parametro_risultato)],
    ))
    if (
        len(risultato_parametro_risultato) < 12
        or u32(risultato_parametro_risultato, 4) != 0
        or u32(risultato_parametro_risultato, 8)
        != len(risultato_parametro_risultato) - 12
    ):
        errori.append("parametro-risultato: parte anteriore diretta fallita")
        centrale_parametro_risultato = b""
    else:
        centrale_parametro_risultato = risultato_parametro_risultato[12:]
        attesa_parametro_risultato = codifica_risultato_interprocedurale(
            documento_parametro_risultato
        )
        if (
            len(centrale_parametro_risultato) != 179
            or centrale_parametro_risultato != attesa_parametro_risultato
        ):
            errori.append("parametro-risultato: T0Z1 diversa dall'oracolo")
        try:
            if decodifica(centrale_parametro_risultato) != documento_parametro_risultato:
                errori.append("parametro-risultato: forma semantica diversa")
        except ValueError as exc:
            errori.append(f"parametro-risultato: T0Z1 non valida: {exc}")
        if sorgente_parametro_risultato in centrale_parametro_risultato:
            errori.append("parametro-risultato: sorgente ancora incorporato")
        forme[
            "nucleo-semantico/parametro-risultato-interprocedurale.tale"
        ] = (centrale_parametro_risultato, centrale_parametro_risultato)

    sorgente_parametro_risultato_successo = sorgente_parametro_risultato.replace(
        b"errore(7)", b"successo(24)", 1
    )
    procedure_parametro_risultato_successo = semantica.tale.analizza(
        sorgente_parametro_risultato_successo.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_parametro_risultato_successo)
    documento_parametro_risultato_successo = semantica.tale0_centrale(
        procedure_parametro_risultato_successo
    )
    risultato_parametro_risultato_successo = bytes(interprete.call(
        "TalecParametroRisultatoDirettoFrontend",
        [
            list(sorgente_parametro_risultato_successo),
            len(sorgente_parametro_risultato_successo),
        ],
    ))
    if (
        len(risultato_parametro_risultato_successo) < 12
        or u32(risultato_parametro_risultato_successo, 4) != 0
    ):
        errori.append("parametro-risultato-successo: parte anteriore fallita")
    else:
        centrale_parametro_risultato_successo = (
            risultato_parametro_risultato_successo[12:]
        )
        if centrale_parametro_risultato_successo != codifica_risultato_interprocedurale(
            documento_parametro_risultato_successo
        ):
            errori.append("parametro-risultato-successo: T0Z1 diversa")
        if centrale_parametro_risultato_successo == centrale_parametro_risultato:
            errori.append("parametro-risultato: le varianti collassano")

    sorgenti_parametro_risultato_ostili = (
        sorgente_parametro_risultato.replace(
            b"esito: RisultatoIntero", b"esito: Intero", 1
        ),
        sorgente_parametro_risultato.replace(
            b"esito: RisultatoIntero",
            b"esito: RisultatoIntero, altro: Intero",
            1,
        ),
        sorgente_parametro_risultato.replace(b"funzione gestisce", b"funzione tratta", 1),
        sorgente_parametro_risultato.replace(
            b"recupera(esito, 42)", b"recupera(inoltra(), 42)", 1
        ),
        sorgente_parametro_risultato.replace(
            b"gestisce(esito)", b"gestisce(inoltra())", 1
        ),
        sorgente_parametro_risultato.replace(
            b"gestisce(esito)", b"gestisce()", 1
        ),
        sorgente_parametro_risultato.replace(
            b"sia esito: RisultatoIntero", b"sia altro: RisultatoIntero", 1
        ),
        sorgente_parametro_risultato.replace(
            b"restituisce gestisce(esito).", b"restituisce inoltra().", 1
        ),
    )
    for indice, sorgente_ostile in enumerate(sorgenti_parametro_risultato_ostili):
        esito_ostile = bytes(interprete.call(
            "TalecParametroRisultatoDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(esito_ostile) >= 12 and u32(esito_ostile, 4) == 0:
            errori.append(f"parametro-risultato-sorgente-ostile-{indice}: accettata")

    sorgente_ripiego_parametro = (
        semantica.VETTORE_RIPIEGO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_bytes()
    )
    procedure_ripiego_parametro = semantica.tale.analizza(
        sorgente_ripiego_parametro.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_ripiego_parametro)
    documento_ripiego_parametro = semantica.tale0_centrale(
        procedure_ripiego_parametro
    )
    risultato_ripiego_parametro = bytes(interprete.call(
        "TalecRipiegoParametroRisultatoDirettoFrontend",
        [list(sorgente_ripiego_parametro), len(sorgente_ripiego_parametro)],
    ))
    if (
        len(risultato_ripiego_parametro) < 12
        or u32(risultato_ripiego_parametro, 4) != 0
        or u32(risultato_ripiego_parametro, 8)
        != len(risultato_ripiego_parametro) - 12
    ):
        errori.append("ripiego-parametro: parte anteriore diretta fallita")
        centrale_ripiego_parametro = b""
    else:
        centrale_ripiego_parametro = risultato_ripiego_parametro[12:]
        attesa_ripiego_parametro = codifica_risultato_interprocedurale(
            documento_ripiego_parametro
        )
        if (
            len(centrale_ripiego_parametro) != 198
            or centrale_ripiego_parametro != attesa_ripiego_parametro
        ):
            errori.append("ripiego-parametro: T0Z1 diversa dall'oracolo")
        try:
            if decodifica(centrale_ripiego_parametro) != documento_ripiego_parametro:
                errori.append("ripiego-parametro: forma semantica diversa")
        except ValueError as exc:
            errori.append(f"ripiego-parametro: T0Z1 non valida: {exc}")
        if sorgente_ripiego_parametro in centrale_ripiego_parametro:
            errori.append("ripiego-parametro: sorgente ancora incorporato")
        forme[
            "nucleo-semantico/ripiego-parametro-risultato-interprocedurale.tale"
        ] = (centrale_ripiego_parametro, centrale_ripiego_parametro)

    for etichetta, sorgente_variante, atteso in (
        (
            "successo",
            sorgente_ripiego_parametro.replace(b"errore(7)", b"successo(24)", 1),
            24,
        ),
        (
            "ripiego-37",
            sorgente_ripiego_parametro.replace(b"gestisce(esito, 42)", b"gestisce(esito, 37)", 1),
            37,
        ),
    ):
        procedure_variante = semantica.tale.analizza(sorgente_variante.decode("utf-8"))
        tabella_variante = semantica.tale.verifica_tipi(procedure_variante)
        documento_variante = semantica.tale0_centrale(procedure_variante)
        risultato_variante = bytes(interprete.call(
            "TalecRipiegoParametroRisultatoDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if (
            len(risultato_variante) < 12
            or u32(risultato_variante, 4) != 0
            or risultato_variante[12:]
            != codifica_risultato_interprocedurale(documento_variante)
            or semantica.tale.valuta(tabella_variante, "principale", ()) != atteso
        ):
            errori.append(f"ripiego-parametro-{etichetta}: variante non conservata")

    sorgenti_ripiego_parametro_ostili = (
        sorgente_ripiego_parametro.replace(
            b"esito: RisultatoIntero, ripiego: Intero",
            b"ripiego: Intero, esito: RisultatoIntero",
            1,
        ),
        sorgente_ripiego_parametro.replace(
            b"esito: RisultatoIntero, ripiego: Intero",
            b"esito: RisultatoIntero, ripiego: Intero, altro: Intero",
            1,
        ),
        sorgente_ripiego_parametro.replace(
            b"esito: RisultatoIntero, ripiego: Intero",
            b"esito: RisultatoIntero, altro: RisultatoIntero",
            1,
        ),
        sorgente_ripiego_parametro.replace(
            b"ripiego: Intero", b"ripiego: RisultatoIntero", 1
        ),
        sorgente_ripiego_parametro.replace(
            b"recupera(esito, ripiego)", b"recupera(esito, 42)", 1
        ),
        sorgente_ripiego_parametro.replace(
            b"recupera(esito, ripiego)", b"recupera(esito, assente)", 1
        ),
        sorgente_ripiego_parametro.replace(
            b"gestisce(esito, 42)", b"gestisce(esito)", 1
        ),
        sorgente_ripiego_parametro.replace(
            b"gestisce(esito, 42)", b"gestisce(42, esito)", 1
        ),
        sorgente_ripiego_parametro.replace(
            b"gestisce(esito, 42)", b"gestisce(esito, esito)", 1
        ),
        sorgente_ripiego_parametro.replace(
            b"funzione gestisce", b"funzione tratta", 1
        ),
        sorgente_ripiego_parametro.replace(
            b"sia esito: RisultatoIntero", b"sia altro: RisultatoIntero", 1
        ),
    )
    for indice, sorgente_ostile in enumerate(sorgenti_ripiego_parametro_ostili):
        esito_ostile = bytes(interprete.call(
            "TalecRipiegoParametroRisultatoDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(esito_ostile) >= 12 and u32(esito_ostile, 4) == 0:
            errori.append(f"ripiego-parametro-sorgente-ostile-{indice}: accettata")

    sorgente_ripiego_calcolato = (
        semantica.VETTORE_RIPIEGO_CALCOLATO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_bytes()
    )
    procedure_ripiego_calcolato = semantica.tale.analizza(
        sorgente_ripiego_calcolato.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_ripiego_calcolato)
    documento_ripiego_calcolato = semantica.tale0_centrale(
        procedure_ripiego_calcolato
    )
    risultato_ripiego_calcolato = bytes(interprete.call(
        "TalecRipiegoCalcolatoParametroRisultatoDirettoFrontend",
        [list(sorgente_ripiego_calcolato), len(sorgente_ripiego_calcolato)],
    ))
    if (
        len(risultato_ripiego_calcolato) < 12
        or u32(risultato_ripiego_calcolato, 4) != 0
    ):
        errori.append("ripiego-calcolato: parte anteriore diretta fallita")
        centrale_ripiego_calcolato = b""
    else:
        centrale_ripiego_calcolato = risultato_ripiego_calcolato[12:]
        attesa_ripiego_calcolato = codifica_risultato_interprocedurale(
            documento_ripiego_calcolato
        )
        if (
            len(centrale_ripiego_calcolato) != 233
            or centrale_ripiego_calcolato != attesa_ripiego_calcolato
            or decodifica(centrale_ripiego_calcolato) != documento_ripiego_calcolato
        ):
            errori.append("ripiego-calcolato: T0Z1 diversa dall'oracolo")
        forme[
            "nucleo-semantico/ripiego-calcolato-parametro-risultato-interprocedurale.tale"
        ] = (centrale_ripiego_calcolato, centrale_ripiego_calcolato)

    for etichetta, sorgente_variante, atteso in (
        ("successo", sorgente_ripiego_calcolato.replace(b"errore(7)", b"successo(24)", 1), 24),
        ("ripiego-37", sorgente_ripiego_calcolato.replace(b"gestisce(esito, 40, 2)", b"gestisce(esito, 35, 2)", 1), 37),
    ):
        procedure_variante = semantica.tale.analizza(sorgente_variante.decode("utf-8"))
        tabella_variante = semantica.tale.verifica_tipi(procedure_variante)
        documento_variante = semantica.tale0_centrale(procedure_variante)
        risultato_variante = bytes(interprete.call(
            "TalecRipiegoCalcolatoParametroRisultatoDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if (
            len(risultato_variante) < 12
            or u32(risultato_variante, 4) != 0
            or risultato_variante[12:] != codifica_risultato_interprocedurale(documento_variante)
            or semantica.tale.valuta(tabella_variante, "principale", ()) != atteso
        ):
            errori.append(f"ripiego-calcolato-{etichetta}: variante non conservata")

    sorgenti_ripiego_calcolato_ostili = (
        sorgente_ripiego_calcolato.replace(b"base pi\xc3\xb9 incremento", b"base meno incremento", 1),
        sorgente_ripiego_calcolato.replace(b"base pi\xc3\xb9 incremento", b"base pi\xc3\xb9 base", 1),
        sorgente_ripiego_calcolato.replace(b"base pi\xc3\xb9 incremento", b"incremento pi\xc3\xb9 incremento", 1),
        sorgente_ripiego_calcolato.replace(b", incremento: Intero", b"", 1),
        sorgente_ripiego_calcolato.replace(b"gestisce(esito, 40, 2)", b"gestisce(esito, 40)", 1),
        sorgente_ripiego_calcolato.replace(b"incremento: Intero", b"incremento: RisultatoIntero", 1),
        sorgente_ripiego_calcolato.replace(b"gestisce(esito, 40, 2)", b"gestisce(esito, 40, esito)", 1),
        sorgente_ripiego_calcolato.replace(b"funzione gestisce", b"funzione tratta", 1),
    )
    for indice, sorgente_ostile in enumerate(sorgenti_ripiego_calcolato_ostili):
        esito_ostile = bytes(interprete.call(
            "TalecRipiegoCalcolatoParametroRisultatoDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(esito_ostile) >= 12 and u32(esito_ostile, 4) == 0:
            errori.append(f"ripiego-calcolato-sorgente-ostile-{indice}: accettata")

    sorgente_ripiego_locale_calcolato = (
        semantica.VETTORE_RIPIEGO_LOCALE_CALCOLATO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_bytes()
    )
    procedure_ripiego_locale_calcolato = semantica.tale.analizza(
        sorgente_ripiego_locale_calcolato.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_ripiego_locale_calcolato)
    documento_ripiego_locale_calcolato = semantica.tale0_centrale(
        procedure_ripiego_locale_calcolato
    )
    risultato_ripiego_locale_calcolato = bytes(interprete.call(
        "TalecRipiegoLocaleCalcolatoParametroRisultatoDirettoFrontend",
        [list(sorgente_ripiego_locale_calcolato), len(sorgente_ripiego_locale_calcolato)],
    ))
    if (
        len(risultato_ripiego_locale_calcolato) < 12
        or u32(risultato_ripiego_locale_calcolato, 4) != 0
    ):
        errori.append("ripiego-locale-calcolato: parte anteriore diretta fallita")
        centrale_ripiego_locale_calcolato = b""
    else:
        centrale_ripiego_locale_calcolato = risultato_ripiego_locale_calcolato[12:]
        attesa_ripiego_locale_calcolato = codifica_risultato_interprocedurale(
            documento_ripiego_locale_calcolato
        )
        if (
            len(centrale_ripiego_locale_calcolato) != 249
            or centrale_ripiego_locale_calcolato != attesa_ripiego_locale_calcolato
            or decodifica(centrale_ripiego_locale_calcolato)
            != documento_ripiego_locale_calcolato
        ):
            errori.append("ripiego-locale-calcolato: T0Z1 diversa dall'oracolo")
        forme[
            "nucleo-semantico/ripiego-locale-calcolato-parametro-risultato-interprocedurale.tale"
        ] = (centrale_ripiego_locale_calcolato, centrale_ripiego_locale_calcolato)

    for etichetta, sorgente_variante, atteso in (
        (
            "successo",
            sorgente_ripiego_locale_calcolato.replace(b"errore(7)", b"successo(24)", 1),
            24,
        ),
        (
            "ripiego-37",
            sorgente_ripiego_locale_calcolato.replace(
                b"gestisce(esito, 40, 2)", b"gestisce(esito, 35, 2)", 1
            ),
            37,
        ),
    ):
        procedure_variante = semantica.tale.analizza(sorgente_variante.decode("utf-8"))
        tabella_variante = semantica.tale.verifica_tipi(procedure_variante)
        documento_variante = semantica.tale0_centrale(procedure_variante)
        risultato_variante = bytes(interprete.call(
            "TalecRipiegoLocaleCalcolatoParametroRisultatoDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if (
            len(risultato_variante) < 12
            or u32(risultato_variante, 4) != 0
            or risultato_variante[12:]
            != codifica_risultato_interprocedurale(documento_variante)
            or semantica.tale.valuta(tabella_variante, "principale", ()) != atteso
        ):
            errori.append(
                f"ripiego-locale-calcolato-{etichetta}: variante non conservata"
            )

    sorgenti_ripiego_locale_calcolato_ostili = (
        sorgente_ripiego_locale_calcolato.replace(
            b"  sia ripiego: Intero = base pi\xc3\xb9 incremento.\n", b"", 1
        ),
        sorgente_ripiego_locale_calcolato.replace(
            b"ripiego: Intero", b"ripiego: RisultatoIntero", 1
        ),
        sorgente_ripiego_locale_calcolato.replace(
            b"base pi\xc3\xb9 incremento", b"base pi\xc3\xb9 base", 1
        ),
        sorgente_ripiego_locale_calcolato.replace(
            b"base pi\xc3\xb9 incremento", b"42", 1
        ),
        sorgente_ripiego_locale_calcolato.replace(
            b"restituisce recupera(esito, ripiego).", b"restituisce base.", 1
        ),
        sorgente_ripiego_locale_calcolato.replace(
            b"restituisce recupera(esito, ripiego).",
            b"restituisce base pi\xc3\xb9 incremento.",
            1,
        ),
        sorgente_ripiego_locale_calcolato.replace(
            b"sia ripiego: Intero", b"sia altro: Intero", 1
        ),
        sorgente_ripiego_locale_calcolato.replace(
            b"  restituisce recupera(esito, ripiego).",
            b"  sia altro: Intero = base.\n  restituisce recupera(esito, ripiego).",
            1,
        ),
    )
    for indice, sorgente_ostile in enumerate(
        sorgenti_ripiego_locale_calcolato_ostili
    ):
        esito_ostile = bytes(interprete.call(
            "TalecRipiegoLocaleCalcolatoParametroRisultatoDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(esito_ostile) >= 12 and u32(esito_ostile, 4) == 0:
            errori.append(
                f"ripiego-locale-calcolato-sorgente-ostile-{indice}: accettata"
            )

    sorgente_due_legami_ripiego = (
        semantica.VETTORE_DUE_LEGAMI_RIPIEGO_CALCOLATO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_bytes()
    )
    procedure_due_legami_ripiego = semantica.tale.analizza(
        sorgente_due_legami_ripiego.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_due_legami_ripiego)
    documento_due_legami_ripiego = semantica.tale0_centrale(
        procedure_due_legami_ripiego
    )
    risultato_due_legami_ripiego = bytes(interprete.call(
        "TalecDueLegamiRipiegoCalcolatoParametroRisultatoDirettoFrontend",
        [list(sorgente_due_legami_ripiego), len(sorgente_due_legami_ripiego)],
    ))
    if (
        len(risultato_due_legami_ripiego) < 12
        or u32(risultato_due_legami_ripiego, 4) != 0
    ):
        errori.append("due-legami-ripiego: parte anteriore diretta fallita")
        centrale_due_legami_ripiego = b""
    else:
        centrale_due_legami_ripiego = risultato_due_legami_ripiego[12:]
        attesa_due_legami_ripiego = codifica_risultato_interprocedurale(
            documento_due_legami_ripiego
        )
        if (
            len(centrale_due_legami_ripiego) != 265
            or centrale_due_legami_ripiego != attesa_due_legami_ripiego
            or decodifica(centrale_due_legami_ripiego)
            != documento_due_legami_ripiego
        ):
            errori.append("due-legami-ripiego: T0Z1 diversa dall'oracolo")
        forme[
            "nucleo-semantico/due-legami-ripiego-calcolato-parametro-risultato-interprocedurale.tale"
        ] = (centrale_due_legami_ripiego, centrale_due_legami_ripiego)

    for etichetta, sorgente_variante, atteso in (
        (
            "successo",
            sorgente_due_legami_ripiego.replace(b"errore(7)", b"successo(24)", 1),
            24,
        ),
        (
            "ripiego-37",
            sorgente_due_legami_ripiego.replace(
                b"gestisce(esito, 40, 2)", b"gestisce(esito, 35, 2)", 1
            ),
            37,
        ),
    ):
        procedure_variante = semantica.tale.analizza(sorgente_variante.decode("utf-8"))
        tabella_variante = semantica.tale.verifica_tipi(procedure_variante)
        documento_variante = semantica.tale0_centrale(procedure_variante)
        risultato_variante = bytes(interprete.call(
            "TalecDueLegamiRipiegoCalcolatoParametroRisultatoDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if (
            len(risultato_variante) < 12
            or u32(risultato_variante, 4) != 0
            or risultato_variante[12:]
            != codifica_risultato_interprocedurale(documento_variante)
            or semantica.tale.valuta(tabella_variante, "principale", ()) != atteso
        ):
            errori.append(f"due-legami-ripiego-{etichetta}: variante non conservata")

    sorgenti_due_legami_ripiego_ostili = (
        sorgente_due_legami_ripiego.replace(
            b"  sia ripiego: Intero = parziale.\n", b"", 1
        ),
        sorgente_due_legami_ripiego.replace(
            b"ripiego: Intero", b"ripiego: RisultatoIntero", 1
        ),
        sorgente_due_legami_ripiego.replace(
            b"base pi\xc3\xb9 incremento", b"base pi\xc3\xb9 base", 1
        ),
        sorgente_due_legami_ripiego.replace(
            b"ripiego: Intero = parziale", b"ripiego: Intero = incremento", 1
        ),
        sorgente_due_legami_ripiego.replace(
            b"ripiego: Intero = parziale", b"ripiego: Intero = parziale pi\xc3\xb9 incremento", 1
        ),
        sorgente_due_legami_ripiego.replace(
            b"recupera(esito, ripiego)", b"recupera(esito, parziale)", 1
        ),
        sorgente_due_legami_ripiego.replace(
            b"sia ripiego: Intero", b"sia altro: Intero", 1
        ),
        sorgente_due_legami_ripiego.replace(
            b"  restituisce recupera(esito, ripiego).",
            b"  sia altro: Intero = ripiego.\n  restituisce recupera(esito, ripiego).",
            1,
        ),
    )
    for indice, sorgente_ostile in enumerate(sorgenti_due_legami_ripiego_ostili):
        esito_ostile = bytes(interprete.call(
            "TalecDueLegamiRipiegoCalcolatoParametroRisultatoDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(esito_ostile) >= 12 and u32(esito_ostile, 4) == 0:
            errori.append(f"due-legami-ripiego-sorgente-ostile-{indice}: accettata")

    sorgente_due_calcoli_ripiego = (
        semantica.VETTORE_DUE_CALCOLI_RIPIEGO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_bytes()
    )
    procedure_due_calcoli_ripiego = semantica.tale.analizza(
        sorgente_due_calcoli_ripiego.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_due_calcoli_ripiego)
    documento_due_calcoli_ripiego = semantica.tale0_centrale(
        procedure_due_calcoli_ripiego
    )
    risultato_due_calcoli_ripiego = bytes(interprete.call(
        "TalecDueCalcoliRipiegoParametroRisultatoDirettoFrontend",
        [list(sorgente_due_calcoli_ripiego), len(sorgente_due_calcoli_ripiego)],
    ))
    if (
        len(risultato_due_calcoli_ripiego) < 12
        or u32(risultato_due_calcoli_ripiego, 4) != 0
    ):
        errori.append("due-calcoli-ripiego: parte anteriore diretta fallita")
        centrale_due_calcoli_ripiego = b""
    else:
        centrale_due_calcoli_ripiego = risultato_due_calcoli_ripiego[12:]
        attesa_due_calcoli_ripiego = codifica_risultato_interprocedurale(
            documento_due_calcoli_ripiego
        )
        if (
            len(centrale_due_calcoli_ripiego) != 281
            or centrale_due_calcoli_ripiego != attesa_due_calcoli_ripiego
            or decodifica(centrale_due_calcoli_ripiego)
            != documento_due_calcoli_ripiego
        ):
            errori.append("due-calcoli-ripiego: T0Z1 diversa dall'oracolo")
        forme[
            "nucleo-semantico/due-calcoli-ripiego-parametro-risultato-interprocedurale.tale"
        ] = (centrale_due_calcoli_ripiego, centrale_due_calcoli_ripiego)

    for etichetta, sorgente_variante, atteso in (
        (
            "successo",
            sorgente_due_calcoli_ripiego.replace(b"errore(7)", b"successo(24)", 1),
            24,
        ),
        (
            "ripiego-37",
            sorgente_due_calcoli_ripiego.replace(
                b"gestisce(esito, 38, 2)", b"gestisce(esito, 33, 2)", 1
            ),
            37,
        ),
    ):
        procedure_variante = semantica.tale.analizza(sorgente_variante.decode("utf-8"))
        tabella_variante = semantica.tale.verifica_tipi(procedure_variante)
        documento_variante = semantica.tale0_centrale(procedure_variante)
        risultato_variante = bytes(interprete.call(
            "TalecDueCalcoliRipiegoParametroRisultatoDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if (
            len(risultato_variante) < 12
            or u32(risultato_variante, 4) != 0
            or risultato_variante[12:]
            != codifica_risultato_interprocedurale(documento_variante)
            or semantica.tale.valuta(tabella_variante, "principale", ()) != atteso
        ):
            errori.append(f"due-calcoli-ripiego-{etichetta}: variante non conservata")

    sorgenti_due_calcoli_ripiego_ostili = (
        sorgente_due_calcoli_ripiego.replace(
            b"base pi\xc3\xb9 incremento", b"base pi\xc3\xb9 base", 1
        ),
        sorgente_due_calcoli_ripiego.replace(
            b"parziale pi\xc3\xb9 incremento", b"parziale pi\xc3\xb9 base", 1
        ),
        sorgente_due_calcoli_ripiego.replace(
            b"parziale pi\xc3\xb9 incremento", b"parziale pi\xc3\xb9 parziale", 1
        ),
        sorgente_due_calcoli_ripiego.replace(
            b"parziale pi\xc3\xb9 incremento", b"incremento pi\xc3\xb9 parziale", 1
        ),
        sorgente_due_calcoli_ripiego.replace(
            b"ripiego: Intero", b"ripiego: RisultatoIntero", 1
        ),
        sorgente_due_calcoli_ripiego.replace(
            b"recupera(esito, ripiego)", b"recupera(esito, parziale)", 1
        ),
        sorgente_due_calcoli_ripiego.replace(
            b"sia ripiego: Intero", b"sia altro: Intero", 1
        ),
        sorgente_due_calcoli_ripiego.replace(
            b"sia parziale: Intero = base pi\xc3\xb9 incremento.",
            b"sia parziale: Intero = ripiego.",
            1,
        ),
        sorgente_due_calcoli_ripiego.replace(
            b"  restituisce recupera(esito, ripiego).",
            b"  sia altro: Intero = ripiego.\n  restituisce recupera(esito, ripiego).",
            1,
        ),
    )
    for indice, sorgente_ostile in enumerate(sorgenti_due_calcoli_ripiego_ostili):
        esito_ostile = bytes(interprete.call(
            "TalecDueCalcoliRipiegoParametroRisultatoDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(esito_ostile) >= 12 and u32(esito_ostile, 4) == 0:
            errori.append(f"due-calcoli-ripiego-sorgente-ostile-{indice}: accettata")

    if centrale_due_calcoli_ripiego:
        legame_parziale = centrale_due_calcoli_ripiego.find(b"\x12\x01\x01\x00")
        legame_ripiego = centrale_due_calcoli_ripiego.find(
            b"\x12\x01\x01\x01", legame_parziale + 1
        )
        prima_somma = centrale_due_calcoli_ripiego.find(b"\x0d\x01\x01\x02")
        seconda_somma = centrale_due_calcoli_ripiego.find(
            b"\x0d\x01\x01\x02", prima_somma + 1
        )
        riferimento_parziale = centrale_due_calcoli_ripiego.find(
            b"\x13\x01\x02\x00", seconda_somma
        )
        riferimento_ripiego = centrale_due_calcoli_ripiego.find(
            b"\x13\x01\x02\x01", riferimento_parziale + 1
        )
        chiamata = centrale_due_calcoli_ripiego.find(
            b"\x0c\x01\x02\x00\x03\x04\x01\x01\x01\x03"
        )
        posizioni = (
            legame_parziale, legame_ripiego, prima_somma, seconda_somma,
            riferimento_parziale, riferimento_ripiego, chiamata,
        )
        if min(posizioni) < 0:
            errori.append("due-calcoli-ripiego: struttura T0Z1 incompleta")
        else:
            casi_due_calcoli_t0z: list[bytes] = []
            mutato = bytearray(centrale_due_calcoli_ripiego); mutato[legame_parziale + 1] = 4; casi_due_calcoli_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_due_calcoli_ripiego); mutato[legame_parziale + 3] = 1; casi_due_calcoli_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_due_calcoli_ripiego); mutato[prima_somma + 2] = 2; casi_due_calcoli_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_due_calcoli_ripiego); mutato[legame_ripiego + 3] = 0; casi_due_calcoli_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_due_calcoli_ripiego); mutato[seconda_somma + 3] = 1; casi_due_calcoli_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_due_calcoli_ripiego); mutato[riferimento_parziale + 2] = 1; casi_due_calcoli_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_due_calcoli_ripiego); mutato[riferimento_ripiego + 3] = 2; casi_due_calcoli_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_due_calcoli_ripiego); mutato[chiamata + 4] = 2; casi_due_calcoli_t0z.append(bytes(mutato))
            for indice, caso in enumerate(casi_due_calcoli_t0z):
                if interprete.call(
                    "TalecRIG1DueCalcoliRipiegoParametroRisultatoDaT0Z",
                    [list(caso), len(caso)],
                ) != []:
                    errori.append(f"due-calcoli-ripiego-T0Z1-ostile-{indice}: accettata")

    sorgente_riuso_locale_ripiego = (
        semantica.VETTORE_RIUSO_LOCALE_RIPIEGO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_bytes()
    )
    procedure_riuso_locale_ripiego = semantica.tale.analizza(
        sorgente_riuso_locale_ripiego.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_riuso_locale_ripiego)
    documento_riuso_locale_ripiego = semantica.tale0_centrale(
        procedure_riuso_locale_ripiego
    )
    risultato_riuso_locale_ripiego = bytes(interprete.call(
        "TalecRiusoLocaleRipiegoParametroRisultatoDirettoFrontend",
        [list(sorgente_riuso_locale_ripiego), len(sorgente_riuso_locale_ripiego)],
    ))
    if (
        len(risultato_riuso_locale_ripiego) < 12
        or u32(risultato_riuso_locale_ripiego, 4) != 0
    ):
        errori.append("riuso-locale-ripiego: parte anteriore diretta fallita")
        centrale_riuso_locale_ripiego = b""
    else:
        centrale_riuso_locale_ripiego = risultato_riuso_locale_ripiego[12:]
        attesa_riuso_locale_ripiego = codifica_risultato_interprocedurale(
            documento_riuso_locale_ripiego
        )
        if (
            len(centrale_riuso_locale_ripiego) != 313
            or centrale_riuso_locale_ripiego != attesa_riuso_locale_ripiego
            or decodifica(centrale_riuso_locale_ripiego)
            != documento_riuso_locale_ripiego
        ):
            errori.append("riuso-locale-ripiego: T0Z1 diversa dall'oracolo")
        forme[
            "nucleo-semantico/riuso-locale-ripiego-parametro-risultato-interprocedurale.tale"
        ] = (centrale_riuso_locale_ripiego, centrale_riuso_locale_ripiego)

    for etichetta, sorgente_variante, atteso in (
        (
            "successo",
            sorgente_riuso_locale_ripiego.replace(b"errore(7)", b"successo(24)", 1),
            24,
        ),
        (
            "ripiego-37",
            sorgente_riuso_locale_ripiego.replace(
                b"gestisce(esito, 18, 2)", b"gestisce(esito, 17, 1)", 1
            ),
            37,
        ),
    ):
        procedure_variante = semantica.tale.analizza(sorgente_variante.decode("utf-8"))
        tabella_variante = semantica.tale.verifica_tipi(procedure_variante)
        documento_variante = semantica.tale0_centrale(procedure_variante)
        risultato_variante = bytes(interprete.call(
            "TalecRiusoLocaleRipiegoParametroRisultatoDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if (
            len(risultato_variante) < 12
            or u32(risultato_variante, 4) != 0
            or risultato_variante[12:]
            != codifica_risultato_interprocedurale(documento_variante)
            or semantica.tale.valuta(tabella_variante, "principale", ()) != atteso
        ):
            errori.append(f"riuso-locale-ripiego-{etichetta}: variante non conservata")

    sorgenti_riuso_locale_ripiego_ostili = (
        sorgente_riuso_locale_ripiego.replace(
            b"base pi\xc3\xb9 incremento", b"base pi\xc3\xb9 base", 1
        ),
        sorgente_riuso_locale_ripiego.replace(
            b"avanzato: Intero = parziale pi\xc3\xb9 incremento",
            b"avanzato: Intero = base pi\xc3\xb9 incremento", 1
        ),
        sorgente_riuso_locale_ripiego.replace(
            b"ripiego: Intero = parziale pi\xc3\xb9 avanzato",
            b"ripiego: Intero = avanzato pi\xc3\xb9 parziale", 1
        ),
        sorgente_riuso_locale_ripiego.replace(
            b"recupera(esito, ripiego)", b"recupera(esito, avanzato)", 1
        ),
        sorgente_riuso_locale_ripiego.replace(
            b"avanzato: Intero", b"avanzato: RisultatoIntero", 1
        ),
        sorgente_riuso_locale_ripiego.replace(
            b"sia ripiego: Intero", b"sia altro: Intero", 1
        ),
        sorgente_riuso_locale_ripiego.replace(
            b"  sia avanzato: Intero = parziale pi\xc3\xb9 incremento.\n", b"", 1
        ),
        sorgente_riuso_locale_ripiego.replace(
            b"  restituisce recupera(esito, ripiego).",
            b"  sia altro: Intero = ripiego.\n  restituisce recupera(esito, ripiego).",
            1,
        ),
    )
    for indice, sorgente_ostile in enumerate(sorgenti_riuso_locale_ripiego_ostili):
        esito_ostile = bytes(interprete.call(
            "TalecRiusoLocaleRipiegoParametroRisultatoDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(esito_ostile) >= 12 and u32(esito_ostile, 4) == 0:
            errori.append(f"riuso-locale-ripiego-sorgente-ostile-{indice}: accettata")

    if centrale_riuso_locale_ripiego:
        legame_parziale = centrale_riuso_locale_ripiego.find(b"\x12\x01\x01\x00")
        legame_avanzato = centrale_riuso_locale_ripiego.find(
            b"\x12\x01\x01\x01", legame_parziale + 1
        )
        legame_ripiego = centrale_riuso_locale_ripiego.find(
            b"\x12\x01\x01\x02", legame_avanzato + 1
        )
        prima_somma = centrale_riuso_locale_ripiego.find(b"\x0d\x01\x01\x02")
        seconda_somma = centrale_riuso_locale_ripiego.find(
            b"\x0d\x01\x01\x02", prima_somma + 1
        )
        terza_somma = centrale_riuso_locale_ripiego.find(
            b"\x0d\x01\x01\x02", seconda_somma + 1
        )
        riferimento_parziale = centrale_riuso_locale_ripiego.find(
            b"\x13\x01\x02\x00", terza_somma
        )
        riferimento_avanzato = centrale_riuso_locale_ripiego.find(
            b"\x13\x01\x02\x01", riferimento_parziale + 1
        )
        posizioni = (
            legame_parziale, legame_avanzato, legame_ripiego, prima_somma,
            seconda_somma, terza_somma, riferimento_parziale, riferimento_avanzato,
        )
        if min(posizioni) < 0:
            errori.append("riuso-locale-ripiego: struttura T0Z1 incompleta")
        else:
            casi_riuso_t0z: list[bytes] = []
            mutato = bytearray(centrale_riuso_locale_ripiego); mutato[legame_parziale + 3] = 1; casi_riuso_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_riuso_locale_ripiego); mutato[legame_avanzato + 3] = 2; casi_riuso_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_riuso_locale_ripiego); mutato[legame_ripiego + 3] = 1; casi_riuso_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_riuso_locale_ripiego); mutato[prima_somma + 2] = 2; casi_riuso_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_riuso_locale_ripiego); mutato[seconda_somma + 3] = 1; casi_riuso_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_riuso_locale_ripiego); mutato[terza_somma + 2] = 3; casi_riuso_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_riuso_locale_ripiego); mutato[riferimento_parziale + 3] = 1; casi_riuso_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_riuso_locale_ripiego); mutato[riferimento_avanzato + 3] = 0; casi_riuso_t0z.append(bytes(mutato))
            for indice, caso in enumerate(casi_riuso_t0z):
                if interprete.call(
                    "TalecRIG1RiusoLocaleRipiegoParametroRisultatoDaT0Z",
                    [list(caso), len(caso)],
                ) != []:
                    errori.append(f"riuso-locale-ripiego-T0Z1-ostile-{indice}: accettata")

    sorgente_blocchi_dominati = (
        semantica.VETTORE_RIUSO_LOCALE_BLOCCHI_DOMINATI_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_bytes()
    )
    procedure_blocchi_dominati = semantica.tale.analizza(
        sorgente_blocchi_dominati.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_blocchi_dominati)
    documento_blocchi_dominati = semantica.tale0_centrale(
        procedure_blocchi_dominati
    )
    risultato_blocchi_dominati = bytes(interprete.call(
        "TalecRiusoLocaleBlocchiDominatiParametroRisultatoDirettoFrontend",
        [list(sorgente_blocchi_dominati), len(sorgente_blocchi_dominati)],
    ))
    if (
        len(risultato_blocchi_dominati) < 12
        or u32(risultato_blocchi_dominati, 4) != 0
    ):
        errori.append("blocchi-dominati: parte anteriore diretta fallita")
        centrale_blocchi_dominati = b""
    else:
        centrale_blocchi_dominati = risultato_blocchi_dominati[12:]
        attesa_blocchi_dominati = codifica_risultato_interprocedurale(
            documento_blocchi_dominati
        )
        if (
            len(centrale_blocchi_dominati) != 334
            or centrale_blocchi_dominati != attesa_blocchi_dominati
            or decodifica(centrale_blocchi_dominati)
            != documento_blocchi_dominati
        ):
            errori.append("blocchi-dominati: T0Z1 diversa dall'oracolo")
        forme[
            "nucleo-semantico/riuso-locale-blocchi-dominati-parametro-risultato-interprocedurale.tale"
        ] = (centrale_blocchi_dominati, centrale_blocchi_dominati)

    for etichetta, sorgente_variante, atteso in (
        (
            "successo",
            sorgente_blocchi_dominati.replace(b"errore(7)", b"successo(24)", 1),
            24,
        ),
        (
            "ripiego-falso-37",
            sorgente_blocchi_dominati.replace(
                b"gestisce(esito, 38, 2)", b"gestisce(esito, 18, 1)", 1
            ),
            37,
        ),
    ):
        procedure_variante = semantica.tale.analizza(sorgente_variante.decode("utf-8"))
        tabella_variante = semantica.tale.verifica_tipi(procedure_variante)
        documento_variante = semantica.tale0_centrale(procedure_variante)
        risultato_variante = bytes(interprete.call(
            "TalecRiusoLocaleBlocchiDominatiParametroRisultatoDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if (
            len(risultato_variante) < 12
            or u32(risultato_variante, 4) != 0
            or risultato_variante[12:]
            != codifica_risultato_interprocedurale(documento_variante)
            or semantica.tale.valuta(tabella_variante, "principale", ()) != atteso
        ):
            errori.append(f"blocchi-dominati-{etichetta}: variante non conservata")

    sorgenti_blocchi_dominati_ostili = (
        sorgente_blocchi_dominati.replace(
            b"base pi\xc3\xb9 incremento", b"incremento pi\xc3\xb9 base", 1
        ),
        sorgente_blocchi_dominati.replace(
            b"incremento uguale 2", b"base uguale 2", 1
        ),
        sorgente_blocchi_dominati.replace(
            b"incremento uguale 2", b"incremento uguale 3", 1
        ),
        sorgente_blocchi_dominati.replace(
            b"parziale pi\xc3\xb9 incremento altrimenti",
            b"base pi\xc3\xb9 incremento altrimenti", 1,
        ),
        sorgente_blocchi_dominati.replace(
            b"altrimenti parziale pi\xc3\xb9 base",
            b"altrimenti parziale pi\xc3\xb9 incremento", 1,
        ),
        sorgente_blocchi_dominati.replace(
            b"altrimenti parziale pi\xc3\xb9 base",
            b"altrimenti base pi\xc3\xb9 parziale", 1,
        ),
        sorgente_blocchi_dominati.replace(
            b"recupera(esito, ripiego)", b"recupera(esito, parziale)", 1
        ),
        sorgente_blocchi_dominati.replace(
            b"ripiego: Intero", b"ripiego: RisultatoIntero", 1
        ),
    )
    for indice, sorgente_ostile in enumerate(sorgenti_blocchi_dominati_ostili):
        esito_ostile = bytes(interprete.call(
            "TalecRiusoLocaleBlocchiDominatiParametroRisultatoDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(esito_ostile) >= 12 and u32(esito_ostile, 4) == 0:
            errori.append(f"blocchi-dominati-sorgente-ostile-{indice}: accettata")

    if centrale_blocchi_dominati:
        legame_parziale = centrale_blocchi_dominati.find(b"\x12\x01\x01\x00")
        legame_ripiego = centrale_blocchi_dominati.find(
            b"\x12\x01\x01\x01", legame_parziale + 1
        )
        alternativa = centrale_blocchi_dominati.find(b"\x0f\x01", legame_ripiego)
        uguaglianza = centrale_blocchi_dominati.find(b"\x0e\x02\x02", alternativa)
        prima_somma_ramo = centrale_blocchi_dominati.find(
            b"\x0d\x01\x01\x02", alternativa
        )
        seconda_somma_ramo = centrale_blocchi_dominati.find(
            b"\x0d\x01\x01\x02", prima_somma_ramo + 1
        )
        riferimenti_parziale = [
            centrale_blocchi_dominati.find(
                b"\x13\x01\x02\x00", inizio
            )
            for inizio in (prima_somma_ramo, seconda_somma_ramo)
        ]
        posizioni = (
            legame_parziale, legame_ripiego, alternativa, uguaglianza,
            prima_somma_ramo, seconda_somma_ramo, *riferimenti_parziale,
        )
        if min(posizioni) < 0:
            errori.append("blocchi-dominati: struttura T0Z1 incompleta")
        else:
            casi_dominanza_t0z: list[bytes] = []
            mutato = bytearray(centrale_blocchi_dominati); mutato[legame_parziale + 3] = 1; casi_dominanza_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_blocchi_dominati); mutato[legame_ripiego + 3] = 0; casi_dominanza_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_blocchi_dominati); mutato[alternativa + 1] = 2; casi_dominanza_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_blocchi_dominati); mutato[uguaglianza + 1] = 1; casi_dominanza_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_blocchi_dominati); mutato[prima_somma_ramo + 2] = 2; casi_dominanza_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_blocchi_dominati); mutato[seconda_somma_ramo + 3] = 1; casi_dominanza_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_blocchi_dominati); mutato[riferimenti_parziale[0] + 3] = 1; casi_dominanza_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_blocchi_dominati); mutato[riferimenti_parziale[1] + 3] = 1; casi_dominanza_t0z.append(bytes(mutato))
            for indice, caso in enumerate(casi_dominanza_t0z):
                if interprete.call(
                    "TalecRIG1RiusoLocaleBlocchiDominatiParametroRisultatoDaT0Z",
                    [list(caso), len(caso)],
                ) != []:
                    errori.append(f"blocchi-dominati-T0Z1-ostile-{indice}: accettata")

    sorgente_unione_post_ramo = (
        semantica.VETTORE_UNIONE_LOCALE_POST_RAMO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_bytes()
    )
    procedure_unione_post_ramo = semantica.tale.analizza(
        sorgente_unione_post_ramo.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_unione_post_ramo)
    documento_unione_post_ramo = semantica.tale0_centrale(
        procedure_unione_post_ramo
    )
    risultato_unione_post_ramo = bytes(interprete.call(
        "TalecUnioneLocalePostRamoParametroRisultatoDirettoFrontend",
        [list(sorgente_unione_post_ramo), len(sorgente_unione_post_ramo)],
    ))
    if (
        len(risultato_unione_post_ramo) < 12
        or u32(risultato_unione_post_ramo, 4) != 0
    ):
        errori.append("unione-post-ramo: parte anteriore diretta fallita")
        centrale_unione_post_ramo = b""
    else:
        centrale_unione_post_ramo = risultato_unione_post_ramo[12:]
        attesa_unione_post_ramo = codifica_risultato_interprocedurale(
            documento_unione_post_ramo
        )
        if (
            len(centrale_unione_post_ramo) != 366
            or centrale_unione_post_ramo != attesa_unione_post_ramo
            or decodifica(centrale_unione_post_ramo) != documento_unione_post_ramo
        ):
            errori.append("unione-post-ramo: T0Z1 diversa dall'oracolo")
        forme[
            "nucleo-semantico/unione-locale-post-ramo-parametro-risultato-interprocedurale.tale"
        ] = (centrale_unione_post_ramo, centrale_unione_post_ramo)

    for etichetta, sorgente_variante, atteso in (
        (
            "successo",
            sorgente_unione_post_ramo.replace(b"errore(7)", b"successo(24)", 1),
            24,
        ),
        (
            "ramo-vero-40",
            sorgente_unione_post_ramo.replace(
                b"gestisce(esito, 19, 2)", b"gestisce(esito, 10, 10)", 1
            ),
            40,
        ),
    ):
        procedure_variante = semantica.tale.analizza(sorgente_variante.decode("utf-8"))
        tabella_variante = semantica.tale.verifica_tipi(procedure_variante)
        documento_variante = semantica.tale0_centrale(procedure_variante)
        risultato_variante = bytes(interprete.call(
            "TalecUnioneLocalePostRamoParametroRisultatoDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if (
            len(risultato_variante) < 12
            or u32(risultato_variante, 4) != 0
            or risultato_variante[12:]
            != codifica_risultato_interprocedurale(documento_variante)
            or semantica.tale.valuta(tabella_variante, "principale", ()) != atteso
        ):
            errori.append(f"unione-post-ramo-{etichetta}: variante non conservata")

    sorgenti_unione_post_ramo_ostili = (
        sorgente_unione_post_ramo.replace(
            b"base pi\xc3\xb9 incremento", b"incremento pi\xc3\xb9 base", 1
        ),
        sorgente_unione_post_ramo.replace(
            b"incremento uguale base", b"base uguale incremento", 1
        ),
        sorgente_unione_post_ramo.replace(
            b"incremento uguale base", b"incremento uguale incremento", 1
        ),
        sorgente_unione_post_ramo.replace(
            b"parziale pi\xc3\xb9 incremento altrimenti",
            b"base pi\xc3\xb9 incremento altrimenti", 1,
        ),
        sorgente_unione_post_ramo.replace(
            b"altrimenti parziale pi\xc3\xb9 base",
            b"altrimenti parziale pi\xc3\xb9 incremento", 1,
        ),
        sorgente_unione_post_ramo.replace(
            b"scelto pi\xc3\xb9 incremento", b"incremento pi\xc3\xb9 scelto", 1
        ),
        sorgente_unione_post_ramo.replace(
            b"scelto pi\xc3\xb9 incremento", b"parziale pi\xc3\xb9 incremento", 1
        ),
        sorgente_unione_post_ramo.replace(
            b"recupera(esito, ripiego)", b"recupera(esito, scelto)", 1
        ),
    )
    for indice, sorgente_ostile in enumerate(sorgenti_unione_post_ramo_ostili):
        esito_ostile = bytes(interprete.call(
            "TalecUnioneLocalePostRamoParametroRisultatoDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(esito_ostile) >= 12 and u32(esito_ostile, 4) == 0:
            errori.append(f"unione-post-ramo-sorgente-ostile-{indice}: accettata")

    if centrale_unione_post_ramo:
        legame_parziale = centrale_unione_post_ramo.find(b"\x12\x01\x01\x00")
        legame_scelto = centrale_unione_post_ramo.find(
            b"\x12\x01\x01\x01", legame_parziale + 1
        )
        legame_ripiego = centrale_unione_post_ramo.find(
            b"\x12\x01\x01\x02", legame_scelto + 1
        )
        alternativa = centrale_unione_post_ramo.find(b"\x0f\x01", legame_scelto)
        uguaglianza = centrale_unione_post_ramo.find(b"\x0e\x02\x02", alternativa)
        somma_post_ramo = centrale_unione_post_ramo.find(
            b"\x0d\x01\x01\x02", legame_ripiego
        )
        riferimento_scelto = centrale_unione_post_ramo.find(
            b"\x13\x01\x02\x01", somma_post_ramo
        )
        riferimento_ripiego = centrale_unione_post_ramo.find(
            b"\x13\x01\x02\x02", riferimento_scelto + 1
        )
        posizioni = (
            legame_parziale, legame_scelto, legame_ripiego, alternativa,
            uguaglianza, somma_post_ramo, riferimento_scelto,
            riferimento_ripiego,
        )
        if min(posizioni) < 0:
            errori.append("unione-post-ramo: struttura T0Z1 incompleta")
        else:
            casi_unione_post_ramo_t0z: list[bytes] = []
            mutato = bytearray(centrale_unione_post_ramo); mutato[legame_parziale + 3] = 1; casi_unione_post_ramo_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_unione_post_ramo); mutato[legame_scelto + 3] = 2; casi_unione_post_ramo_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_unione_post_ramo); mutato[legame_ripiego + 3] = 1; casi_unione_post_ramo_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_unione_post_ramo); mutato[alternativa + 1] = 2; casi_unione_post_ramo_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_unione_post_ramo); mutato[uguaglianza + 1] = 1; casi_unione_post_ramo_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_unione_post_ramo); mutato[somma_post_ramo + 2] = 2; casi_unione_post_ramo_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_unione_post_ramo); mutato[riferimento_scelto + 3] = 0; casi_unione_post_ramo_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_unione_post_ramo); mutato[riferimento_ripiego + 3] = 1; casi_unione_post_ramo_t0z.append(bytes(mutato))
            for indice, caso in enumerate(casi_unione_post_ramo_t0z):
                if interprete.call(
                    "TalecRIG1UnioneLocalePostRamoParametroRisultatoDaT0Z",
                    [list(caso), len(caso)],
                ) != []:
                    errori.append(f"unione-post-ramo-T0Z1-ostile-{indice}: accettata")

    sorgente_riuso_post_unione = (
        semantica.VETTORE_RIUSO_LOCALE_CONTINUAZIONE_UNIONE_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_bytes()
    )
    procedure_riuso_post_unione = semantica.tale.analizza(
        sorgente_riuso_post_unione.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_riuso_post_unione)
    documento_riuso_post_unione = semantica.tale0_centrale(
        procedure_riuso_post_unione
    )
    risultato_riuso_post_unione = bytes(interprete.call(
        "TalecUnioneLocalePostRamoParametroRisultatoDirettoFrontend",
        [list(sorgente_riuso_post_unione), len(sorgente_riuso_post_unione)],
    ))
    if (
        len(risultato_riuso_post_unione) < 12
        or u32(risultato_riuso_post_unione, 4) != 0
    ):
        errori.append("riuso-post-unione: parte anteriore diretta fallita")
        centrale_riuso_post_unione = b""
    else:
        centrale_riuso_post_unione = risultato_riuso_post_unione[12:]
        attesa_riuso_post_unione = codifica_risultato_interprocedurale(
            documento_riuso_post_unione
        )
        if (
            len(centrale_riuso_post_unione) != 382
            or centrale_riuso_post_unione != attesa_riuso_post_unione
            or decodifica(centrale_riuso_post_unione)
            != documento_riuso_post_unione
        ):
            errori.append("riuso-post-unione: T0Z1 diversa dall'oracolo")
        forme[
            "nucleo-semantico/riuso-locale-continuazione-unione-parametro-risultato-interprocedurale.tale"
        ] = (centrale_riuso_post_unione, centrale_riuso_post_unione)

    for etichetta, sorgente_variante, atteso in (
        (
            "successo",
            sorgente_riuso_post_unione.replace(b"errore(7)", b"successo(24)", 1),
            24,
        ),
        (
            "ramo-vero-70",
            sorgente_riuso_post_unione.replace(
                b"gestisce(esito, 18, 2)", b"gestisce(esito, 10, 10)", 1
            ),
            70,
        ),
    ):
        procedure_variante = semantica.tale.analizza(sorgente_variante.decode("utf-8"))
        tabella_variante = semantica.tale.verifica_tipi(procedure_variante)
        documento_variante = semantica.tale0_centrale(procedure_variante)
        risultato_variante = bytes(interprete.call(
            "TalecUnioneLocalePostRamoParametroRisultatoDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if (
            len(risultato_variante) < 12
            or u32(risultato_variante, 4) != 0
            or risultato_variante[12:]
            != codifica_risultato_interprocedurale(documento_variante)
            or semantica.tale.valuta(tabella_variante, "principale", ()) != atteso
        ):
            errori.append(f"riuso-post-unione-{etichetta}: variante non conservata")

    sorgenti_riuso_post_unione_ostili = (
        sorgente_riuso_post_unione.replace(
            b"base pi\xc3\xb9 incremento", b"incremento pi\xc3\xb9 base", 1
        ),
        sorgente_riuso_post_unione.replace(
            b"incremento uguale base", b"base uguale incremento", 1
        ),
        sorgente_riuso_post_unione.replace(
            b"incremento uguale base", b"incremento uguale incremento", 1
        ),
        sorgente_riuso_post_unione.replace(
            b"parziale pi\xc3\xb9 incremento altrimenti",
            b"base pi\xc3\xb9 incremento altrimenti", 1,
        ),
        sorgente_riuso_post_unione.replace(
            b"altrimenti parziale.", b"altrimenti incremento.", 1
        ),
        sorgente_riuso_post_unione.replace(
            b"scelto pi\xc3\xb9 incremento", b"incremento pi\xc3\xb9 scelto", 1
        ),
        sorgente_riuso_post_unione.replace(
            b"scelto pi\xc3\xb9 ripiego", b"ripiego pi\xc3\xb9 scelto", 1
        ),
        sorgente_riuso_post_unione.replace(
            b"recupera(esito, totale)", b"recupera(esito, ripiego)", 1
        ),
    )
    for indice, sorgente_ostile in enumerate(sorgenti_riuso_post_unione_ostili):
        esito_ostile = bytes(interprete.call(
            "TalecUnioneLocalePostRamoParametroRisultatoDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(esito_ostile) >= 12 and u32(esito_ostile, 4) == 0:
            errori.append(f"riuso-post-unione-sorgente-ostile-{indice}: accettata")

    if centrale_riuso_post_unione:
        legame_parziale = centrale_riuso_post_unione.find(b"\x12\x01\x01\x00")
        legame_scelto = centrale_riuso_post_unione.find(
            b"\x12\x01\x01\x01", legame_parziale + 1
        )
        legame_ripiego = centrale_riuso_post_unione.find(
            b"\x12\x01\x01\x02", legame_scelto + 1
        )
        legame_totale = centrale_riuso_post_unione.find(
            b"\x12\x01\x01\x03", legame_ripiego + 1
        )
        alternativa = centrale_riuso_post_unione.find(b"\x0f\x01", legame_scelto)
        uguaglianza = centrale_riuso_post_unione.find(b"\x0e\x02\x02", alternativa)
        riferimento_falso = centrale_riuso_post_unione.find(
            b"\x13\x01\x02\x00",
            centrale_riuso_post_unione.find(b"\x13\x01\x02\x00", alternativa) + 1,
        )
        somma_totale = centrale_riuso_post_unione.find(
            b"\x0d\x01\x01\x02", legame_totale
        )
        posizioni = (
            legame_parziale, legame_scelto, legame_ripiego, legame_totale,
            alternativa, uguaglianza, riferimento_falso, somma_totale,
        )
        if min(posizioni) < 0:
            errori.append("riuso-post-unione: struttura T0Z1 incompleta")
        else:
            casi_riuso_post_unione_t0z: list[bytes] = []
            mutato = bytearray(centrale_riuso_post_unione); mutato[legame_parziale + 3] = 1; casi_riuso_post_unione_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_riuso_post_unione); mutato[legame_scelto + 3] = 2; casi_riuso_post_unione_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_riuso_post_unione); mutato[legame_ripiego + 3] = 1; casi_riuso_post_unione_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_riuso_post_unione); mutato[legame_totale + 3] = 2; casi_riuso_post_unione_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_riuso_post_unione); mutato[alternativa + 1] = 2; casi_riuso_post_unione_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_riuso_post_unione); mutato[uguaglianza + 1] = 1; casi_riuso_post_unione_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_riuso_post_unione); mutato[riferimento_falso + 3] = 1; casi_riuso_post_unione_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_riuso_post_unione); mutato[somma_totale + 2] = 2; casi_riuso_post_unione_t0z.append(bytes(mutato))
            for indice, caso in enumerate(casi_riuso_post_unione_t0z):
                if interprete.call(
                    "TalecRIG1RiusoLocaleContinuazioneUnioneParametroRisultatoDaT0Z",
                    [list(caso), len(caso)],
                ) != []:
                    errori.append(f"riuso-post-unione-T0Z1-ostile-{indice}: accettata")

    sorgente_due_componenti = (
        semantica.VETTORE_DUE_COMPONENTI_UNIONE_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_bytes()
    )
    procedure_due_componenti = semantica.tale.analizza(
        sorgente_due_componenti.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_due_componenti)
    documento_due_componenti = semantica.tale0_centrale(
        procedure_due_componenti
    )
    risultato_due_componenti = bytes(interprete.call(
        "TalecDueComponentiUnioneParametroRisultatoDirettoFrontend",
        [list(sorgente_due_componenti), len(sorgente_due_componenti)],
    ))
    if (
        len(risultato_due_componenti) < 12
        or u32(risultato_due_componenti, 4) != 0
    ):
        errori.append("due-componenti-unione: parte anteriore diretta fallita")
        centrale_due_componenti = b""
    else:
        centrale_due_componenti = risultato_due_componenti[12:]
        attesa_due_componenti = codifica_risultato_interprocedurale(
            documento_due_componenti
        )
        if (
            len(centrale_due_componenti) != 403
            or centrale_due_componenti != attesa_due_componenti
            or decodifica(centrale_due_componenti) != documento_due_componenti
        ):
            errori.append("due-componenti-unione: T0Z1 diversa dall'oracolo")
        forme[
            "nucleo-semantico/due-componenti-unione-parametro-risultato-interprocedurale.tale"
        ] = (centrale_due_componenti, centrale_due_componenti)

    for etichetta, sorgente_variante, atteso in (
        (
            "successo",
            sorgente_due_componenti.replace(b"errore(7)", b"successo(24)", 1),
            24,
        ),
        (
            "ramo-vero-30",
            sorgente_due_componenti.replace(
                b"gestisce(esito, 10, 6)", b"gestisce(esito, 10, 10)", 1
            ),
            30,
        ),
    ):
        procedure_variante = semantica.tale.analizza(
            sorgente_variante.decode("utf-8")
        )
        tabella_variante = semantica.tale.verifica_tipi(procedure_variante)
        documento_variante = semantica.tale0_centrale(procedure_variante)
        risultato_variante = bytes(interprete.call(
            "TalecDueComponentiUnioneParametroRisultatoDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if (
            len(risultato_variante) < 12
            or u32(risultato_variante, 4) != 0
            or risultato_variante[12:]
            != codifica_risultato_interprocedurale(documento_variante)
            or semantica.tale.valuta(tabella_variante, "principale", ()) != atteso
        ):
            errori.append(
                f"due-componenti-unione-{etichetta}: variante non conservata"
            )

    sorgenti_due_componenti_ostili = (
        sorgente_due_componenti.replace(
            b"sia scelto: Intero = se incremento uguale base",
            b"sia scelto: Intero = se base uguale incremento", 1,
        ),
        sorgente_due_componenti.replace(
            b"allora base altrimenti base pi\xc3\xb9 incremento",
            b"allora incremento altrimenti base pi\xc3\xb9 incremento", 1,
        ),
        sorgente_due_componenti.replace(
            b"altrimenti base pi\xc3\xb9 incremento.",
            b"altrimenti incremento pi\xc3\xb9 base.", 1,
        ),
        sorgente_due_componenti.replace(
            b"sia passo: Intero = se incremento uguale base",
            b"sia passo: Intero = se base uguale incremento", 1,
        ),
        sorgente_due_componenti.replace(
            b"allora incremento altrimenti base.",
            b"allora base altrimenti base.", 1,
        ),
        sorgente_due_componenti.replace(
            b"allora incremento altrimenti base.",
            b"allora incremento altrimenti incremento.", 1,
        ),
        sorgente_due_componenti.replace(
            b"scelto pi\xc3\xb9 passo", b"passo pi\xc3\xb9 scelto", 1
        ),
        sorgente_due_componenti.replace(
            b"recupera(esito, totale)", b"recupera(esito, ripiego)", 1
        ),
    )
    for indice, sorgente_ostile in enumerate(sorgenti_due_componenti_ostili):
        esito_ostile = bytes(interprete.call(
            "TalecDueComponentiUnioneParametroRisultatoDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(esito_ostile) >= 12 and u32(esito_ostile, 4) == 0:
            errori.append(
                f"due-componenti-unione-sorgente-ostile-{indice}: accettata"
            )

    if centrale_due_componenti:
        legami_due_componenti = [
            centrale_due_componenti.find(marcatore)
            for marcatore in (
                b"\x12\x01\x01\x00", b"\x12\x01\x01\x01",
                b"\x12\x01\x01\x02", b"\x12\x01\x01\x03",
            )
        ]
        alternative_due_componenti = [
            centrale_due_componenti.find(
                b"\x0f\x01", legami_due_componenti[indice]
            )
            for indice in (0, 1)
        ]
        recupero_due_componenti = centrale_due_componenti.find(
            b"\x15\x01", legami_due_componenti[3]
        )
        posizioni = (
            *legami_due_componenti, *alternative_due_componenti,
            recupero_due_componenti,
        )
        if min(posizioni) < 0:
            errori.append("due-componenti-unione: struttura T0Z1 incompleta")
        else:
            casi_due_componenti_t0z: list[bytes] = []
            for indice, posizione in enumerate(legami_due_componenti):
                mutato = bytearray(centrale_due_componenti)
                mutato[posizione + 3] = (indice + 1) % 4
                casi_due_componenti_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_due_componenti); mutato[alternative_due_componenti[0] + 1] = 2; casi_due_componenti_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_due_componenti); mutato[alternative_due_componenti[1] + 1] = 2; casi_due_componenti_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_due_componenti); mutato[alternative_due_componenti[0] + 6] = 1; casi_due_componenti_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_due_componenti); mutato[recupero_due_componenti + 1] = 2; casi_due_componenti_t0z.append(bytes(mutato))
            for indice, caso in enumerate(casi_due_componenti_t0z):
                if interprete.call(
                    "TalecRIG1DueComponentiUnioneParametroRisultatoDaT0Z",
                    [list(caso), len(caso)],
                ) != []:
                    errori.append(
                        f"due-componenti-unione-T0Z1-ostile-{indice}: accettata"
                    )

    sorgente_risultato_composto_unione = (
        semantica.VETTORE_RISULTATO_COMPOSTO_ATTRAVERSO_UNIONE.read_bytes()
    )
    procedure_risultato_composto_unione = semantica.tale.analizza(
        sorgente_risultato_composto_unione.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_risultato_composto_unione)
    documento_risultato_composto_unione = semantica.tale0_centrale(
        procedure_risultato_composto_unione
    )
    risultato_risultato_composto_unione = bytes(interprete.call(
        "TalecRisultatoCompostoAttraversoUnioneDirettoFrontend",
        [
            list(sorgente_risultato_composto_unione),
            len(sorgente_risultato_composto_unione),
        ],
    ))
    if (
        len(risultato_risultato_composto_unione) < 12
        or u32(risultato_risultato_composto_unione, 4) != 0
    ):
        errori.append("risultato-composto-unione: parte anteriore diretta fallita")
        centrale_risultato_composto_unione = b""
    else:
        centrale_risultato_composto_unione = (
            risultato_risultato_composto_unione[12:]
        )
        attesa_risultato_composto_unione = codifica_risultato_interprocedurale(
            documento_risultato_composto_unione
        )
        if (
            len(centrale_risultato_composto_unione) != 160
            or centrale_risultato_composto_unione
            != attesa_risultato_composto_unione
            or decodifica(centrale_risultato_composto_unione)
            != documento_risultato_composto_unione
        ):
            errori.append("risultato-composto-unione: T0Z1 diversa dall'oracolo")
        forme[
            "nucleo-semantico/risultato-composto-attraverso-unione.tale"
        ] = (
            centrale_risultato_composto_unione,
            centrale_risultato_composto_unione,
        )

    varianti_risultato_composto_unione = (
        (
            "successo-24",
            sorgente_risultato_composto_unione.replace(
                b"errore(7)", b"successo(24)", 1
            ),
            24,
        ),
        (
            "ramo-vero-30",
            sorgente_risultato_composto_unione.replace(
                b"42 uguale 0", b"42 uguale 42", 1
            ),
            30,
        ),
        (
            "ripiego-dominante-41",
            sorgente_risultato_composto_unione.replace(b"42", b"41"),
            41,
        ),
    )
    for etichetta, sorgente_variante, atteso in varianti_risultato_composto_unione:
        procedure_variante = semantica.tale.analizza(
            sorgente_variante.decode("utf-8")
        )
        tabella_variante = semantica.tale.verifica_tipi(procedure_variante)
        documento_variante = semantica.tale0_centrale(procedure_variante)
        risultato_variante = bytes(interprete.call(
            "TalecRisultatoCompostoAttraversoUnioneDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if (
            len(risultato_variante) < 12
            or u32(risultato_variante, 4) != 0
            or risultato_variante[12:]
            != codifica_risultato_interprocedurale(documento_variante)
            or semantica.tale.valuta(tabella_variante, "principale", ())
            != atteso
        ):
            errori.append(
                f"risultato-composto-unione-{etichetta}: variante non conservata"
            )

    sorgenti_risultato_composto_unione_ostili = (
        sorgente_risultato_composto_unione.replace(
            b"successo(30)", b"errore(30)", 1
        ),
        sorgente_risultato_composto_unione.replace(
            b"altrimenti inoltra()", b"altrimenti tenta()", 1
        ),
        sorgente_risultato_composto_unione.replace(
            b"funzione principale", b"funzione avvio", 1
        ),
        sorgente_risultato_composto_unione.replace(
            b"principale() restituisce Intero",
            b"principale() restituisce RisultatoIntero", 1,
        ),
        sorgente_risultato_composto_unione.replace(
            b"recupera(se", b"successo(se", 1
        ),
        sorgente_risultato_composto_unione.replace(
            b" uguale ", b" diverso ", 1
        ),
        sorgente_risultato_composto_unione.replace(
            b"altrimenti inoltra()", b"altrimenti inoltra(1)", 1
        ),
        sorgente_risultato_composto_unione.replace(
            b", 42).", b", 41).", 1
        ),
    )
    for indice, sorgente_ostile in enumerate(
        sorgenti_risultato_composto_unione_ostili
    ):
        esito_ostile = bytes(interprete.call(
            "TalecRisultatoCompostoAttraversoUnioneDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(esito_ostile) >= 12 and u32(esito_ostile, 4) == 0:
            errori.append(
                f"risultato-composto-unione-sorgente-ostile-{indice}: accettata"
            )

    if centrale_risultato_composto_unione:
        alternativa_risultato_composto = (
            centrale_risultato_composto_unione.find(b"\x0f\x04")
        )
        uguaglianza_risultato_composto = (
            centrale_risultato_composto_unione.find(
                b"\x0e\x02\x02", alternativa_risultato_composto
            )
        )
        costruzione_risultato_composto = (
            centrale_risultato_composto_unione.find(
                b"\x14\x04\x00", alternativa_risultato_composto
            )
        )
        chiamata_risultato_composto = (
            centrale_risultato_composto_unione.find(
                b"\x0c\x04\x01\x00", alternativa_risultato_composto
            )
        )
        recupero_risultato_composto = (
            centrale_risultato_composto_unione.find(b"\x15\x01")
        )
        if min(
            alternativa_risultato_composto,
            uguaglianza_risultato_composto,
            costruzione_risultato_composto,
            chiamata_risultato_composto,
            recupero_risultato_composto,
        ) < 0:
            errori.append("risultato-composto-unione: struttura T0Z1 incompleta")
        else:
            casi_risultato_composto_t0z: list[bytes] = []
            mutato = bytearray(centrale_risultato_composto_unione); mutato[32] = 2; casi_risultato_composto_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_risultato_composto_unione); mutato[alternativa_risultato_composto + 1] = 1; casi_risultato_composto_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_risultato_composto_unione); mutato[uguaglianza_risultato_composto + 1] = 1; casi_risultato_composto_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_risultato_composto_unione); mutato[costruzione_risultato_composto + 2] = 1; casi_risultato_composto_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_risultato_composto_unione); mutato[chiamata_risultato_composto + 2:chiamata_risultato_composto + 4] = (0).to_bytes(2, "little"); casi_risultato_composto_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_risultato_composto_unione); mutato[recupero_risultato_composto + 2:recupero_risultato_composto + 6] = (52).to_bytes(4, "little"); casi_risultato_composto_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_risultato_composto_unione); mutato[-3] = 2; casi_risultato_composto_t0z.append(bytes(mutato))
            mutato = bytearray(centrale_risultato_composto_unione); mutato[6:10] = (159).to_bytes(4, "little"); casi_risultato_composto_t0z.append(bytes(mutato))
            for indice, caso in enumerate(casi_risultato_composto_t0z):
                if interprete.call(
                    "TalecRIG1RisultatoCompostoAttraversoUnioneDaT0Z",
                    [list(caso), len(caso)],
                ) != []:
                    errori.append(
                        f"risultato-composto-unione-T0Z1-ostile-{indice}: accettata"
                    )

    sorgente_due_risultati_locali = (
        semantica.VETTORE_DUE_RISULTATI_LOCALI_COMPOSTI.read_bytes()
    )
    procedure_due_risultati_locali = semantica.tale.analizza(
        sorgente_due_risultati_locali.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_due_risultati_locali)
    documento_due_risultati_locali = semantica.tale0_centrale(
        procedure_due_risultati_locali
    )
    risultato_due_risultati_locali = bytes(interprete.call(
        "TalecDueRisultatiLocaliCompostiDirettoFrontend",
        [list(sorgente_due_risultati_locali), len(sorgente_due_risultati_locali)],
    ))
    if (
        len(risultato_due_risultati_locali) < 12
        or u32(risultato_due_risultati_locali, 4) != 0
    ):
        errori.append("due-risultati-locali: parte anteriore diretta fallita")
        centrale_due_risultati_locali = b""
    else:
        centrale_due_risultati_locali = risultato_due_risultati_locali[12:]
        attesa_due_risultati_locali = codifica_risultato_interprocedurale(
            documento_due_risultati_locali
        )
        if (
            len(centrale_due_risultati_locali) != 176
            or centrale_due_risultati_locali != attesa_due_risultati_locali
            or decodifica(centrale_due_risultati_locali)
            != documento_due_risultati_locali
        ):
            errori.append("due-risultati-locali: T0Z1 diversa dall'oracolo")
        forme["nucleo-semantico/due-risultati-locali-composti.tale"] = (
            centrale_due_risultati_locali,
            centrale_due_risultati_locali,
        )

    varianti_due_risultati_locali = (
        (
            "iniziale-successo-30",
            sorgente_due_risultati_locali.replace(
                b"errore(7)", b"successo(30)", 1
            ),
            30,
        ),
        (
            "alternativo-errore-24",
            sorgente_due_risultati_locali.replace(
                b"successo(42)", b"errore(9)", 1
            ),
            24,
        ),
    )
    for etichetta, sorgente_variante, atteso in varianti_due_risultati_locali:
        procedure_variante = semantica.tale.analizza(
            sorgente_variante.decode("utf-8")
        )
        tabella_variante = semantica.tale.verifica_tipi(procedure_variante)
        documento_variante = semantica.tale0_centrale(procedure_variante)
        risultato_variante = bytes(interprete.call(
            "TalecDueRisultatiLocaliCompostiDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if (
            len(risultato_variante) < 12
            or u32(risultato_variante, 4) != 0
            or risultato_variante[12:]
            != codifica_risultato_interprocedurale(documento_variante)
            or semantica.tale.valuta(tabella_variante, "principale", ())
            != atteso
        ):
            errori.append(
                f"due-risultati-locali-{etichetta}: variante non conservata"
            )

    sorgenti_due_risultati_locali_ostili = (
        sorgente_due_risultati_locali.replace(
            b"funzione alternativo", b"funzione altro", 1
        ),
        sorgente_due_risultati_locali.replace(
            b"sia secondo: RisultatoIntero", b"sia secondo: Intero", 1
        ),
        sorgente_due_risultati_locali.replace(
            b"= alternativo()", b"= iniziale()", 1
        ),
        sorgente_due_risultati_locali.replace(
            b"recupera(primo, recupera(secondo",
            b"recupera(secondo, recupera(primo", 1,
        ),
        sorgente_due_risultati_locali.replace(
            b"recupera(secondo, 24)", b"recupera(secondo, iniziale())", 1
        ),
    )
    for indice, sorgente_ostile in enumerate(sorgenti_due_risultati_locali_ostili):
        esito_ostile = bytes(interprete.call(
            "TalecDueRisultatiLocaliCompostiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(esito_ostile) >= 12 and u32(esito_ostile, 4) == 0:
            errori.append(
                f"due-risultati-locali-sorgente-ostile-{indice}: accettata"
            )

    if centrale_due_risultati_locali:
        casi_due_risultati_locali_t0z: list[bytes] = []
        mutato = bytearray(centrale_due_risultati_locali); mutato[35] = 2; casi_due_risultati_locali_t0z.append(bytes(mutato))
        mutato = bytearray(centrale_due_risultati_locali); mutato[72] = 2; casi_due_risultati_locali_t0z.append(bytes(mutato))
        mutato = bytearray(centrale_due_risultati_locali); mutato[109] = 1; casi_due_risultati_locali_t0z.append(bytes(mutato))
        mutato = bytearray(centrale_due_risultati_locali); mutato[128] = 0; casi_due_risultati_locali_t0z.append(bytes(mutato))
        mutato = bytearray(centrale_due_risultati_locali); mutato[135:137] = (0).to_bytes(2, "little"); casi_due_risultati_locali_t0z.append(bytes(mutato))
        mutato = bytearray(centrale_due_risultati_locali); mutato[153] = 1; casi_due_risultati_locali_t0z.append(bytes(mutato))
        mutato = bytearray(centrale_due_risultati_locali); mutato[173] = 2; casi_due_risultati_locali_t0z.append(bytes(mutato))
        mutato = bytearray(centrale_due_risultati_locali); mutato[6:10] = (175).to_bytes(4, "little"); casi_due_risultati_locali_t0z.append(bytes(mutato))
        for indice, caso in enumerate(casi_due_risultati_locali_t0z):
            if interprete.call(
                "TalecRIG1DueRisultatiLocaliCompostiDaT0Z",
                [list(caso), len(caso)],
            ) != []:
                errori.append(
                    f"due-risultati-locali-T0Z1-ostile-{indice}: accettata"
                )

    sorgente_inoltro_due_risultati = (
        semantica.VETTORE_INOLTRO_DUE_RISULTATI_COMPOSTI.read_bytes()
    )
    procedure_inoltro_due_risultati = semantica.tale.analizza(
        sorgente_inoltro_due_risultati.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_inoltro_due_risultati)
    documento_inoltro_due_risultati = semantica.tale0_centrale(
        procedure_inoltro_due_risultati
    )
    risultato_inoltro_due_risultati = bytes(interprete.call(
        "TalecInoltroDueRisultatiCompostiDirettoFrontend",
        [list(sorgente_inoltro_due_risultati), len(sorgente_inoltro_due_risultati)],
    ))
    if (
        len(risultato_inoltro_due_risultati) < 12
        or u32(risultato_inoltro_due_risultati, 4) != 0
    ):
        errori.append("inoltro-due-risultati: parte anteriore diretta fallita")
        centrale_inoltro_due_risultati = b""
    else:
        centrale_inoltro_due_risultati = risultato_inoltro_due_risultati[12:]
        attesa_inoltro_due_risultati = codifica_risultato_interprocedurale(
            documento_inoltro_due_risultati
        )
        if (
            len(centrale_inoltro_due_risultati) != 242
            or centrale_inoltro_due_risultati != attesa_inoltro_due_risultati
            or decodifica(centrale_inoltro_due_risultati)
            != documento_inoltro_due_risultati
        ):
            errori.append("inoltro-due-risultati: T0Z1 diversa dall'oracolo")
        forme["nucleo-semantico/inoltro-due-risultati-composti.tale"] = (
            centrale_inoltro_due_risultati,
            centrale_inoltro_due_risultati,
        )

    varianti_inoltro_due_risultati = (
        (
            "iniziale-successo-30",
            sorgente_inoltro_due_risultati.replace(
                b"errore(7)", b"successo(30)", 1
            ),
            30,
        ),
        (
            "alternativo-errore-24",
            sorgente_inoltro_due_risultati.replace(
                b"successo(42)", b"errore(9)", 1
            ),
            24,
        ),
    )
    for etichetta, sorgente_variante, atteso in varianti_inoltro_due_risultati:
        procedure_variante = semantica.tale.analizza(
            sorgente_variante.decode("utf-8")
        )
        tabella_variante = semantica.tale.verifica_tipi(procedure_variante)
        documento_variante = semantica.tale0_centrale(procedure_variante)
        risultato_variante = bytes(interprete.call(
            "TalecInoltroDueRisultatiCompostiDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if (
            len(risultato_variante) < 12
            or u32(risultato_variante, 4) != 0
            or risultato_variante[12:]
            != codifica_risultato_interprocedurale(documento_variante)
            or semantica.tale.valuta(tabella_variante, "principale", ())
            != atteso
        ):
            errori.append(
                f"inoltro-due-risultati-{etichetta}: variante non conservata"
            )

    sorgenti_inoltro_due_risultati_ostili = (
        sorgente_inoltro_due_risultati.replace(
            b"funzione gestisce", b"funzione consuma", 1
        ),
        sorgente_inoltro_due_risultati.replace(
            b"secondo: RisultatoIntero", b"secondo: Intero", 1
        ),
        sorgente_inoltro_due_risultati.replace(
            b"recupera(primo, recupera(secondo",
            b"recupera(secondo, recupera(primo", 1,
        ),
        sorgente_inoltro_due_risultati.replace(
            b"gestisce(primo, secondo)", b"gestisce(secondo, primo)", 1
        ),
        sorgente_inoltro_due_risultati.replace(
            b"gestisce(primo, secondo)", b"gestisce(primo)", 1
        ),
        sorgente_inoltro_due_risultati.replace(
            b"sia secondo: RisultatoIntero = alternativo()",
            b"sia secondo: RisultatoIntero = iniziale()", 1,
        ),
    )
    for indice, sorgente_ostile in enumerate(sorgenti_inoltro_due_risultati_ostili):
        esito_ostile = bytes(interprete.call(
            "TalecInoltroDueRisultatiCompostiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(esito_ostile) >= 12 and u32(esito_ostile, 4) == 0:
            errori.append(
                f"inoltro-due-risultati-sorgente-ostile-{indice}: accettata"
            )

    if centrale_inoltro_due_risultati:
        casi_inoltro_due_risultati_t0z: list[bytes] = []
        mutato = bytearray(centrale_inoltro_due_risultati); mutato[35] = 2; casi_inoltro_due_risultati_t0z.append(bytes(mutato))
        mutato = bytearray(centrale_inoltro_due_risultati); mutato[72] = 2; casi_inoltro_due_risultati_t0z.append(bytes(mutato))
        mutato = bytearray(centrale_inoltro_due_risultati); mutato[97] = 1; casi_inoltro_due_risultati_t0z.append(bytes(mutato))
        mutato = bytearray(centrale_inoltro_due_risultati); mutato[104] = 1; casi_inoltro_due_risultati_t0z.append(bytes(mutato))
        mutato = bytearray(centrale_inoltro_due_risultati); mutato[114] = 1; casi_inoltro_due_risultati_t0z.append(bytes(mutato))
        mutato = bytearray(centrale_inoltro_due_risultati); mutato[129] = 1; casi_inoltro_due_risultati_t0z.append(bytes(mutato))
        mutato = bytearray(centrale_inoltro_due_risultati); mutato[223] = 1; casi_inoltro_due_risultati_t0z.append(bytes(mutato))
        mutato = bytearray(centrale_inoltro_due_risultati); mutato[240] = 1; casi_inoltro_due_risultati_t0z.append(bytes(mutato))
        for indice, caso in enumerate(casi_inoltro_due_risultati_t0z):
            if interprete.call(
                "TalecRIG1InoltroDueRisultatiCompostiDaT0Z",
                [list(caso), len(caso)],
            ) != []:
                errori.append(
                    f"inoltro-due-risultati-T0Z1-ostile-{indice}: accettata"
                )

    sorgente_ripiego_inoltro = (
        semantica.VETTORE_RIPIEGO_SCALARE_INOLTRO_DUE_RISULTATI_COMPOSTI
        .read_bytes()
    )
    procedure_ripiego_inoltro = semantica.tale.analizza(
        sorgente_ripiego_inoltro.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_ripiego_inoltro)
    documento_ripiego_inoltro = semantica.tale0_centrale(
        procedure_ripiego_inoltro
    )
    risultato_ripiego_inoltro = bytes(interprete.call(
        "TalecRipiegoScalareInoltroDueRisultatiCompostiDirettoFrontend",
        [list(sorgente_ripiego_inoltro), len(sorgente_ripiego_inoltro)],
    ))
    if len(risultato_ripiego_inoltro) < 12 or u32(
        risultato_ripiego_inoltro, 4
    ) != 0:
        errori.append("ripiego-inoltro-due-risultati: parte anteriore fallita")
        centrale_ripiego_inoltro = b""
    else:
        centrale_ripiego_inoltro = risultato_ripiego_inoltro[12:]
        attesa_ripiego_inoltro = codifica_risultato_interprocedurale(
            documento_ripiego_inoltro
        )
        if (
            len(centrale_ripiego_inoltro) != 261
            or centrale_ripiego_inoltro != attesa_ripiego_inoltro
            or decodifica(centrale_ripiego_inoltro) != documento_ripiego_inoltro
        ):
            errori.append("ripiego-inoltro-due-risultati: T0Z1 diversa dall'oracolo")
        forme[
            "nucleo-semantico/ripiego-scalare-inoltro-due-risultati-composti.tale"
        ] = (centrale_ripiego_inoltro, centrale_ripiego_inoltro)

    varianti_ripiego_inoltro = (
        ("primo-30", sorgente_ripiego_inoltro.replace(b"errore(7)", b"successo(30)", 1), 30),
        ("ripiego-24", sorgente_ripiego_inoltro.replace(b"successo(42)", b"errore(9)", 1), 24),
        (
            "ripiego-37",
            sorgente_ripiego_inoltro.replace(b"successo(42)", b"errore(9)", 1)
            .replace(b"gestisce(primo, secondo, 24)", b"gestisce(primo, secondo, 37)", 1),
            37,
        ),
    )
    for etichetta, sorgente_variante, atteso in varianti_ripiego_inoltro:
        procedure_variante = semantica.tale.analizza(sorgente_variante.decode("utf-8"))
        tabella_variante = semantica.tale.verifica_tipi(procedure_variante)
        documento_variante = semantica.tale0_centrale(procedure_variante)
        risultato_variante = bytes(interprete.call(
            "TalecRipiegoScalareInoltroDueRisultatiCompostiDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if (
            len(risultato_variante) < 12
            or u32(risultato_variante, 4) != 0
            or risultato_variante[12:]
            != codifica_risultato_interprocedurale(documento_variante)
            or semantica.tale.valuta(tabella_variante, "principale", ()) != atteso
        ):
            errori.append(f"ripiego-inoltro-due-risultati-{etichetta}: variante persa")

    sorgenti_ripiego_inoltro_ostili = (
        sorgente_ripiego_inoltro.replace(b"ripiego: Intero", b"ripiego: RisultatoIntero", 1),
        sorgente_ripiego_inoltro.replace(b"recupera(secondo, ripiego)", b"recupera(secondo, 24)", 1),
        sorgente_ripiego_inoltro.replace(b"gestisce(primo, secondo, 24)", b"gestisce(primo, secondo)", 1),
        sorgente_ripiego_inoltro.replace(b"gestisce(primo, secondo, 24)", b"gestisce(secondo, primo, 24)", 1),
        sorgente_ripiego_inoltro.replace(b"gestisce(primo, secondo, 24)", b"gestisce(primo, secondo, ripiego)", 1),
    )
    for indice, sorgente_ostile in enumerate(sorgenti_ripiego_inoltro_ostili):
        esito_ostile = bytes(interprete.call(
            "TalecRipiegoScalareInoltroDueRisultatiCompostiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(esito_ostile) >= 12 and u32(esito_ostile, 4) == 0:
            errori.append(f"ripiego-inoltro-sorgente-ostile-{indice}: accettata")

    if centrale_ripiego_inoltro:
        casi_ripiego_inoltro_t0z: list[bytes] = []
        for posizione, valore in ((35, 2), (72, 2), (97, 2), (105, 1), (115, 1), (125, 4), (234, 4), (236, 2)):
            mutato = bytearray(centrale_ripiego_inoltro)
            mutato[posizione] = valore
            casi_ripiego_inoltro_t0z.append(bytes(mutato))
        for indice, caso in enumerate(casi_ripiego_inoltro_t0z):
            if interprete.call(
                "TalecRIG1RipiegoScalareInoltroDueRisultatiCompostiDaT0Z",
                [list(caso), len(caso)],
            ) != []:
                errori.append(f"ripiego-inoltro-T0Z1-ostile-{indice}: accettata")

    sorgente_verifiche_parametriche = (
        semantica.VETTORE_VERIFICHE_PARAMETRICHE_RISULTATI_INOLTRATI.read_bytes()
    )
    procedure_verifiche_parametriche = semantica.tale.analizza(
        sorgente_verifiche_parametriche.decode("utf-8")
    )
    tabella_verifiche_parametriche = semantica.tale.verifica_tipi(
        procedure_verifiche_parametriche
    )
    documento_verifiche_parametriche = semantica.tale0_centrale(
        procedure_verifiche_parametriche
    )
    risultato_verifiche_parametriche = bytes(interprete.call(
        "TalecVerificheParametricheRisultatiInoltratiDirettoFrontend",
        [list(sorgente_verifiche_parametriche), len(sorgente_verifiche_parametriche)],
    ))
    if (
        len(risultato_verifiche_parametriche) < 12
        or u32(risultato_verifiche_parametriche, 4) != 0
    ):
        errori.append("verifiche-parametriche: parte anteriore fallita")
        centrale_verifiche_parametriche = b""
    else:
        centrale_verifiche_parametriche = risultato_verifiche_parametriche[12:]
        attesa_verifiche_parametriche = codifica_risultato_interprocedurale(
            documento_verifiche_parametriche
        )
        if (
            len(centrale_verifiche_parametriche) != 394
            or centrale_verifiche_parametriche != attesa_verifiche_parametriche
            or decodifica(centrale_verifiche_parametriche)
            != documento_verifiche_parametriche
            or semantica.tale.valuta(
                tabella_verifiche_parametriche, "principale", ()
            ) != 42
        ):
            errori.append("verifiche-parametriche: T0Z1 diversa dall'oracolo")
        forme[
            "nucleo-semantico/verifiche-parametriche-risultati-inoltrati.tale"
        ] = (centrale_verifiche_parametriche, centrale_verifiche_parametriche)

    varianti_verifiche_parametriche = (
        (
            "prima-successo-30",
            sorgente_verifiche_parametriche.replace(
                b"verificaSintassi(7)", b"verificaSintassi(0)", 1
            ),
            30,
        ),
        (
            "entrambe-errore-24",
            sorgente_verifiche_parametriche.replace(
                b"verificaTipi(0)", b"verificaTipi(9)", 1
            ),
            24,
        ),
        (
            "entrambe-errore-37",
            sorgente_verifiche_parametriche.replace(
                b"verificaTipi(0)", b"verificaTipi(9)", 1
            ).replace(
                b"gestisce(primo, secondo, 24)",
                b"gestisce(primo, secondo, 37)",
                1,
            ),
            37,
        ),
    )
    for etichetta, sorgente_variante, atteso in varianti_verifiche_parametriche:
        procedure_variante = semantica.tale.analizza(sorgente_variante.decode("utf-8"))
        tabella_variante = semantica.tale.verifica_tipi(procedure_variante)
        documento_variante = semantica.tale0_centrale(procedure_variante)
        risultato_variante = bytes(interprete.call(
            "TalecVerificheParametricheRisultatiInoltratiDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if (
            len(risultato_variante) < 12
            or u32(risultato_variante, 4) != 0
            or risultato_variante[12:]
            != codifica_risultato_interprocedurale(documento_variante)
            or semantica.tale.valuta(tabella_variante, "principale", ()) != atteso
        ):
            errori.append(f"verifiche-parametriche-{etichetta}: variante persa")

    sorgenti_verifiche_parametriche_ostili = (
        sorgente_verifiche_parametriche.replace(
            b"codice uguale 0", b"codice uguale 1", 1
        ),
        sorgente_verifiche_parametriche.replace(b"successo(30)", b"successo(31)", 1),
        sorgente_verifiche_parametriche.replace(b"errore(codice)", b"errore(0)", 1),
        sorgente_verifiche_parametriche.replace(
            b"verificaTipi(codice: Intero)", b"verificaTipi(codice: Logico)", 1
        ),
        sorgente_verifiche_parametriche.replace(
            b"verificaSintassi(7)", b"verificaTipi(7)", 1
        ),
        sorgente_verifiche_parametriche.replace(
            b"gestisce(primo, secondo, 24)", b"gestisce(secondo, primo, 24)", 1
        ),
    )
    for indice, sorgente_ostile in enumerate(sorgenti_verifiche_parametriche_ostili):
        esito_ostile = bytes(interprete.call(
            "TalecVerificheParametricheRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(esito_ostile) >= 12 and u32(esito_ostile, 4) == 0:
            errori.append(f"verifiche-parametriche-sorgente-ostile-{indice}: accettata")

    if centrale_verifiche_parametriche:
        casi_verifiche_parametriche_t0z: list[bytes] = []
        for posizione, valore in (
            (29, 2), (36, 1), (71, 1), (88, 31),
            (97, 2), (162, 1), (179, 43), (369, 2),
        ):
            mutato = bytearray(centrale_verifiche_parametriche)
            mutato[posizione] = valore
            casi_verifiche_parametriche_t0z.append(bytes(mutato))
        for indice, caso in enumerate(casi_verifiche_parametriche_t0z):
            if interprete.call(
                "TalecRIG1VerificheParametricheRisultatiInoltratiDaT0Z",
                [list(caso), len(caso)],
            ) != []:
                errori.append(f"verifiche-parametriche-T0Z1-ostile-{indice}: accettata")

    sorgente_verifiche_fase = (
        semantica.VETTORE_VERIFICHE_FASE_ATTESO_OSSERVATO_RISULTATI_INOLTRATI.read_bytes()
    )
    procedure_verifiche_fase = semantica.tale.analizza(
        sorgente_verifiche_fase.decode("utf-8")
    )
    tabella_verifiche_fase = semantica.tale.verifica_tipi(procedure_verifiche_fase)
    documento_verifiche_fase = semantica.tale0_centrale(procedure_verifiche_fase)
    risultato_verifiche_fase = bytes(interprete.call(
        "TalecVerificheFaseAttesoOsservatoRisultatiInoltratiDirettoFrontend",
        [list(sorgente_verifiche_fase), len(sorgente_verifiche_fase)],
    ))
    if (
        len(risultato_verifiche_fase) < 12
        or u32(risultato_verifiche_fase, 4) != 0
    ):
        errori.append("verifiche-fase: parte anteriore fallita")
        centrale_verifiche_fase = b""
    else:
        centrale_verifiche_fase = risultato_verifiche_fase[12:]
        attesa_verifiche_fase = codifica_risultato_interprocedurale(
            documento_verifiche_fase
        )
        if (
            len(centrale_verifiche_fase) != 436
            or centrale_verifiche_fase != attesa_verifiche_fase
            or decodifica(centrale_verifiche_fase) != documento_verifiche_fase
            or semantica.tale.valuta(
                tabella_verifiche_fase, "principale", ()
            ) != 42
        ):
            errori.append("verifiche-fase: T0Z1 diversa dall'oracolo")
        forme[
            "nucleo-semantico/verifiche-fase-atteso-osservato-risultati-inoltrati.tale"
        ] = (centrale_verifiche_fase, centrale_verifiche_fase)

    varianti_verifiche_fase = (
        (
            "prima-successo-30",
            sorgente_verifiche_fase.replace(
                b"verificaSintassi(4, 7)", b"verificaSintassi(4, 4)", 1
            ),
            30,
        ),
        (
            "entrambe-errore-24",
            sorgente_verifiche_fase.replace(
                b"verificaTipi(2, 2)", b"verificaTipi(2, 9)", 1
            ),
            24,
        ),
        (
            "entrambe-errore-37",
            sorgente_verifiche_fase.replace(
                b"verificaTipi(2, 2)", b"verificaTipi(2, 9)", 1
            ).replace(
                b"gestisce(primo, secondo, 24)",
                b"gestisce(primo, secondo, 37)", 1,
            ),
            37,
        ),
    )
    for etichetta, sorgente_variante, atteso in varianti_verifiche_fase:
        procedure_variante = semantica.tale.analizza(sorgente_variante.decode("utf-8"))
        tabella_variante = semantica.tale.verifica_tipi(procedure_variante)
        documento_variante = semantica.tale0_centrale(procedure_variante)
        risultato_variante = bytes(interprete.call(
            "TalecVerificheFaseAttesoOsservatoRisultatiInoltratiDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if (
            len(risultato_variante) < 12
            or u32(risultato_variante, 4) != 0
            or risultato_variante[12:]
            != codifica_risultato_interprocedurale(documento_variante)
            or semantica.tale.valuta(tabella_variante, "principale", ()) != atteso
        ):
            errori.append(f"verifiche-fase-{etichetta}: variante persa")

    sorgenti_verifiche_fase_ostili = (
        sorgente_verifiche_fase.replace(
            b"osservato uguale atteso", b"atteso uguale osservato", 1
        ),
        sorgente_verifiche_fase.replace(
            b"errore(osservato)", b"errore(atteso)", 1
        ),
        sorgente_verifiche_fase.replace(
            b"atteso: Intero", b"previsto: Intero", 1
        ),
        sorgente_verifiche_fase.replace(
            b"osservato: Intero", b"osservato: Logico", 1
        ),
        sorgente_verifiche_fase.replace(
            b"verificaSintassi(4, 7)", b"verificaSintassi(4)", 1
        ),
        sorgente_verifiche_fase.replace(
            b"verificaTipi(2, 2)", b"verificaTipi(2, 2, 2)", 1
        ),
        sorgente_verifiche_fase.replace(
            b"gestisce(primo, secondo, 24)", b"gestisce(secondo, primo, 24)", 1
        ),
    )
    for indice, sorgente_ostile in enumerate(sorgenti_verifiche_fase_ostili):
        esito_ostile = bytes(interprete.call(
            "TalecVerificheFaseAttesoOsservatoRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(esito_ostile) >= 12 and u32(esito_ostile, 4) == 0:
            errori.append(f"verifiche-fase-sorgente-ostile-{indice}: accettata")

    if centrale_verifiche_fase:
        casi_verifiche_fase_t0z: list[bytes] = []
        for posizione, valore in (
            (34, 1), (43, 2), (55, 2), (58, 2), (89, 31),
            (137, 1), (146, 2), (158, 2), (362, 3), (405, 2),
        ):
            mutato = bytearray(centrale_verifiche_fase)
            mutato[posizione] = valore
            casi_verifiche_fase_t0z.append(bytes(mutato))
        for indice, caso in enumerate(casi_verifiche_fase_t0z):
            if interprete.call(
                "TalecRIG1VerificheFaseAttesoOsservatoRisultatiInoltratiDaT0Z",
                [list(caso), len(caso)],
            ) != []:
                errori.append(f"verifiche-fase-T0Z1-ostile-{indice}: accettata")

    sorgente_osservazioni_fase = (
        semantica.VETTORE_OSSERVAZIONI_FASE_CALCOLATE_RISULTATI_INOLTRATI.read_bytes()
    )
    procedure_osservazioni_fase = semantica.tale.analizza(
        sorgente_osservazioni_fase.decode("utf-8")
    )
    tabella_osservazioni_fase = semantica.tale.verifica_tipi(
        procedure_osservazioni_fase
    )
    documento_osservazioni_fase = semantica.tale0_centrale(
        procedure_osservazioni_fase
    )
    risultato_osservazioni_fase = bytes(interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_osservazioni_fase), len(sorgente_osservazioni_fase)],
    ))
    if (
        len(risultato_osservazioni_fase) < 12
        or u32(risultato_osservazioni_fase, 4) != 0
    ):
        errori.append("osservazioni-fase: parte anteriore fallita")
        centrale_osservazioni_fase = b""
    else:
        centrale_osservazioni_fase = risultato_osservazioni_fase[12:]
        attesa_osservazioni_fase = codifica_risultato_interprocedurale(
            documento_osservazioni_fase
        )
        if (
            len(centrale_osservazioni_fase) != 538
            or centrale_osservazioni_fase != attesa_osservazioni_fase
            or decodifica(centrale_osservazioni_fase) != documento_osservazioni_fase
            or semantica.tale.valuta(
                tabella_osservazioni_fase, "principale", ()
            ) != 42
        ):
            errori.append("osservazioni-fase: T0Z1 diversa dall'oracolo")
        forme[
            "nucleo-semantico/osservazioni-fase-calcolate-risultati-inoltrati.tale"
        ] = (centrale_osservazioni_fase, centrale_osservazioni_fase)

    varianti_osservazioni_fase = (
        (
            "prima-successo-30",
            sorgente_osservazioni_fase.replace(
                b"restituisce 3 pi\xc3\xb9 4.", b"restituisce 2 pi\xc3\xb9 2.", 1
            ),
            30,
        ),
        (
            "entrambe-errore-24",
            sorgente_osservazioni_fase.replace(
                b"restituisce 1 pi\xc3\xb9 1.", b"restituisce 2 pi\xc3\xb9 2.", 1
            ),
            24,
        ),
        (
            "entrambe-errore-37",
            sorgente_osservazioni_fase.replace(
                b"restituisce 1 pi\xc3\xb9 1.", b"restituisce 2 pi\xc3\xb9 2.", 1
            ).replace(
                b"gestisce(primo, secondo, 24)",
                b"gestisce(primo, secondo, 37)", 1,
            ),
            37,
        ),
    )
    for etichetta, sorgente_variante, atteso in varianti_osservazioni_fase:
        procedure_variante = semantica.tale.analizza(sorgente_variante.decode("utf-8"))
        tabella_variante = semantica.tale.verifica_tipi(procedure_variante)
        documento_variante = semantica.tale0_centrale(procedure_variante)
        risultato_variante = bytes(interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if (
            len(risultato_variante) < 12
            or u32(risultato_variante, 4) != 0
            or risultato_variante[12:]
            != codifica_risultato_interprocedurale(documento_variante)
            or semantica.tale.valuta(tabella_variante, "principale", ()) != atteso
        ):
            errori.append(f"osservazioni-fase-{etichetta}: variante persa")

    for etichetta, percorso, dimensione_attesa in (
        (
            "espressioni-aritmetiche",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-espressioni-aritmetiche.tale",
            567,
        ),
        (
            "legami-locali",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-legami-locali.tale",
            599,
        ),
        (
            "due-legami-dipendenti",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-due-legami-dipendenti.tale",
            647,
        ),
        (
            "parametriche",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-parametriche.tale",
            679,
        ),
        (
            "misure-calcolate",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-misure-calcolate.tale",
            679,
        ),
        (
            "misura-locale",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-misura-locale.tale",
            711,
        ),
        (
            "misura-dipendente",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-misura-dipendente.tale",
            727,
        ),
        (
            "misura-parametro-chiamante",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-misura-parametro-chiamante.tale",
            757,
        ),
        (
            "coordinatrice-nominale",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-coordinatrice-nominale.tale",
            769,
        ),
        (
            "coordinatrice-diretta",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-coordinatrice-diretta.tale",
            740,
        ),
        (
            "coordinatrice-ingresso-strutturato",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-coordinatrice-ingresso-strutturato.tale",
            768,
        ),
        (
            "coordinatrice-ingresso-prodotto",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-coordinatrice-ingresso-prodotto.tale",
            780,
        ),
        (
            "coordinatrice-selezione-nominale",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-coordinatrice-selezione-nominale.tale",
            780,
        ),
        (
            "fase-produttrice-distinta",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-produttrice-distinta.tale",
            837,
        ),
        (
            "fase-uscita-strutturata",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-uscita-strutturata.tale",
            894,
        ),
        (
            "fase-due-componenti",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-due-componenti.tale",
            931,
        ),
        (
            "fase-esito-diagnostico",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-esito-diagnostico.tale",
            953,
        ),
        (
            "fase-totalizzatore-distinto",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-totalizzatore-distinto.tale",
            976,
        ),
        (
            "fase-carico-diagnostico-calcolato",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-carico-diagnostico-calcolato.tale",
            988,
        ),
        (
            "fase-ripiego-finale-calcolato",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-ripiego-finale-calcolato.tale",
            1000,
        ),
        (
            "fase-esito-secondario-verificato",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-esito-secondario-verificato.tale",
            1014,
        ),
        (
            "fase-ripiego-verificato",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-ripiego-verificato.tale",
            1049,
        ),
        (
            "fase-legame-ripiego-verificato",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-legame-ripiego-verificato.tale",
            1065,
        ),
        (
            "fase-riuso-risultato-locale",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-riuso-risultato-locale.tale",
            1032,
        ),
        (
            "fase-inoltro-risultato-locale",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-inoltro-risultato-locale.tale",
            1089,
        ),
        (
            "fase-due-risultati-locali",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-due-risultati-locali.tale",
            1138,
        ),
        (
            "fase-politica-risultati",
            ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-politica-risultati.tale",
            1136,
        ),
    ):
        sorgente_estesa = percorso.read_bytes()
        procedure_estese = semantica.tale.analizza(sorgente_estesa.decode("utf-8"))
        tabella_estesa = semantica.tale.verifica_tipi(procedure_estese)
        documento_esteso = semantica.tale0_centrale(procedure_estese)
        risultato_esteso = bytes(interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_estesa), len(sorgente_estesa)],
        ))
        if (
            len(risultato_esteso) < 12
            or u32(risultato_esteso, 4) != 0
            or len(risultato_esteso[12:]) != dimensione_attesa
            or risultato_esteso[12:]
            != codifica_risultato_interprocedurale(documento_esteso)
            or decodifica(risultato_esteso[12:]) != documento_esteso
            or semantica.tale.valuta(tabella_estesa, "principale", ()) != 42
        ):
            errori.append(f"osservazioni-fase-{etichetta}: T0Z1 diversa dall'oracolo")

    sorgente_due_componenti = (
        ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-due-componenti.tale"
    ).read_bytes()
    for indice, sorgente_ostile in enumerate((
        sorgente_due_componenti.replace(
            b"elemento(ingressoFase, 0, 0).\nsia baseTipi: Intero = elemento(ingressoFase, 1, 0)",
            b"elemento(ingressoFase, 1, 0).\nsia baseTipi: Intero = elemento(ingressoFase, 0, 0)",
            1,
        ),
        sorgente_due_componenti.replace(
            b"baseTipi: Intero = elemento(ingressoFase, 1, 0)",
            b"baseTipi: Intero = elemento(ingressoFase, 0, 0)",
            1,
        ),
        sorgente_due_componenti.replace(
            b"controllaTipi(baseTipi, sondaTipi(baseTipi))",
            b"controllaTipi(baseSintassi, sondaTipi(baseSintassi))",
            1,
        ),
        sorgente_due_componenti.replace(
            b"combina(esitoSintassi, esitoTipi, baseSintassi)",
            b"combina(esitoSintassi, esitoTipi, baseTipi)",
            1,
        ),
    )):
        risultato_ostile = bytes(interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(risultato_ostile) >= 12 and u32(risultato_ostile, 4) == 0:
            errori.append(f"fase-due-componenti-sorgente-ostile-{indice}: accettata")
    risultato_due_componenti = bytes(interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_due_componenti), len(sorgente_due_componenti)],
    ))
    centrale_due_componenti = risultato_due_componenti[12:]
    fase_due_componenti = 10
    for _ in range(5):
        fase_due_componenti += u32(
            centrale_due_componenti, fase_due_componenti + 1
        )
    coordinatrice_due_componenti = fase_due_componenti + u32(
        centrale_due_componenti, fase_due_componenti + 1
    )
    nome_coordinatrice_due_componenti_n = u16(
        centrale_due_componenti, coordinatrice_due_componenti + 6
    )
    nome_parametro_due_componenti_n = u16(
        centrale_due_componenti,
        coordinatrice_due_componenti + 9 + nome_coordinatrice_due_componenti_n,
    )
    corpo_due_componenti = (
        coordinatrice_due_componenti
        + 18
        + nome_coordinatrice_due_componenti_n
        + nome_parametro_due_componenti_n
    )
    for indice, posizione in enumerate((
        corpo_due_componenti + 24,
        corpo_due_componenti + 62,
    )):
        mutato = bytearray(centrale_due_componenti)
        mutato[posizione] = 1 - mutato[posizione]
        if interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(mutato), len(mutato)],
        ) != 0:
            errori.append(f"fase-due-componenti-T0Z1-ostile-{indice}: accettata")

    sorgente_esito_diagnostico = (
        ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-esito-diagnostico.tale"
    ).read_bytes()
    for indice, sorgente_ostile in enumerate((
        sorgente_esito_diagnostico.replace(
            b"coordinaDiagnostica(ingressoFase: Vettore) restituisce RisultatoIntero",
            b"coordinaDiagnostica(ingressoFase: Vettore) restituisce Intero",
            1,
        ),
        sorgente_esito_diagnostico.replace(
            b"baseSintassi uguale baseTipi allora esitoSintassi altrimenti esitoTipi",
            b"baseTipi uguale baseSintassi allora esitoSintassi altrimenti esitoTipi",
            1,
        ),
        sorgente_esito_diagnostico.replace(
            b"allora esitoSintassi altrimenti esitoTipi",
            b"allora esitoTipi altrimenti esitoSintassi",
            1,
        ),
        sorgente_esito_diagnostico.replace(
            b"coordinaDiagnostica(preparaFase(elemento(sequenza(1, 2), 0, 0))), 0",
            b"coordinaDiagnostica(preparaFase(elemento(sequenza(1, 2), 0, 0))), 1",
            1,
        ),
    )):
        risultato_ostile = bytes(interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(risultato_ostile) >= 12 and u32(risultato_ostile, 4) == 0:
            errori.append(f"fase-esito-diagnostico-sorgente-ostile-{indice}: accettata")
    risultato_esito_diagnostico = bytes(interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_esito_diagnostico), len(sorgente_esito_diagnostico)],
    ))
    centrale_esito_diagnostico = risultato_esito_diagnostico[12:]
    fase_esito_diagnostico = 10
    for _ in range(5):
        fase_esito_diagnostico += u32(
            centrale_esito_diagnostico, fase_esito_diagnostico + 1
        )
    coordinatrice_esito_diagnostico = fase_esito_diagnostico + u32(
        centrale_esito_diagnostico, fase_esito_diagnostico + 1
    )
    nome_coordinatrice_esito_diagnostico_n = u16(
        centrale_esito_diagnostico, coordinatrice_esito_diagnostico + 6
    )
    firma_coordinatrice_esito_diagnostico = (
        coordinatrice_esito_diagnostico
        + 8
        + nome_coordinatrice_esito_diagnostico_n
    )
    nome_parametro_esito_diagnostico_n = u16(
        centrale_esito_diagnostico,
        firma_coordinatrice_esito_diagnostico + 1,
    )
    corpo_esito_diagnostico = (
        firma_coordinatrice_esito_diagnostico
        + 10
        + nome_parametro_esito_diagnostico_n
    )
    for indice, (posizione, valore) in enumerate((
        (
            firma_coordinatrice_esito_diagnostico
            + 4
            + nome_parametro_esito_diagnostico_n,
            1,
        ),
        (corpo_esito_diagnostico + 24, 1),
    )):
        mutato = bytearray(centrale_esito_diagnostico)
        mutato[posizione] = valore
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "TalecRIG1ParteAnterioreDaT0Z", [list(mutato), len(mutato)]
            ) != []
        ):
            errori.append(f"fase-esito-diagnostico-T0Z1-ostile-{indice}: accettata")

    sorgente_totalizzatore = (
        ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-totalizzatore-distinto.tale"
    ).read_bytes()
    for indice, sorgente_ostile in enumerate((
        sorgente_totalizzatore.replace(
            b"combina(coordinaDiagnostica", b"recupera(coordinaDiagnostica", 1
        ),
        sorgente_totalizzatore.replace(
            b"errore(0), 0", b"successo(0), 0", 1
        ),
        sorgente_totalizzatore.replace(b"errore(0), 0", b"errore(1), 0", 1),
        sorgente_totalizzatore.replace(b"errore(0), 0", b"errore(0), 1", 1),
    )):
        risultato_ostile = bytes(interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(risultato_ostile) >= 12 and u32(risultato_ostile, 4) == 0:
            errori.append(
                f"fase-totalizzatore-distinto-sorgente-ostile-{indice}: accettata"
            )
    risultato_totalizzatore = bytes(interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_totalizzatore), len(sorgente_totalizzatore)],
    ))
    centrale_totalizzatore = risultato_totalizzatore[12:]
    principale_totalizzatore = len(centrale_totalizzatore) - 118
    corpo_principale_totalizzatore = principale_totalizzatore + 25
    for indice, (posizione, valore) in enumerate((
        (corpo_principale_totalizzatore + 2, 3),
        (corpo_principale_totalizzatore + 76, 0),
    )):
        mutato = bytearray(centrale_totalizzatore)
        mutato[posizione] = valore
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "TalecRIG1ParteAnterioreDaT0Z", [list(mutato), len(mutato)]
            ) != []
        ):
            errori.append(
                f"fase-totalizzatore-distinto-T0Z1-ostile-{indice}: accettata"
            )

    sorgente_carico_diagnostico = (
        ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-carico-diagnostico-calcolato.tale"
    ).read_bytes()
    for indice, sorgente_ostile in enumerate((
        sorgente_carico_diagnostico.replace(
            b"combina(coordinaDiagnostica", b"recupera(coordinaDiagnostica", 1
        ),
        sorgente_carico_diagnostico.replace(
            b"errore(sondaSintassi(1))", b"successo(sondaSintassi(1))", 1
        ),
        sorgente_carico_diagnostico.replace(
            b"errore(sondaSintassi(1))", b"errore(sondaTipi(1))", 1
        ),
        sorgente_carico_diagnostico.replace(
            b"errore(sondaSintassi(1))", b"errore(sondaSintassi(0))", 1
        ),
    )):
        risultato_ostile = bytes(interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(risultato_ostile) >= 12 and u32(risultato_ostile, 4) == 0:
            errori.append(
                f"fase-carico-diagnostico-calcolato-sorgente-ostile-{indice}: accettata"
            )
    risultato_carico_diagnostico = bytes(interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_carico_diagnostico), len(sorgente_carico_diagnostico)],
    ))
    centrale_carico_diagnostico = risultato_carico_diagnostico[12:]
    principale_carico_diagnostico = len(centrale_carico_diagnostico) - 130
    corpo_principale_carico_diagnostico = principale_carico_diagnostico + 25
    for indice, (posizione, valore) in enumerate((
        (corpo_principale_carico_diagnostico + 83, 1),
        (corpo_principale_carico_diagnostico + 95, 0),
    )):
        mutato = bytearray(centrale_carico_diagnostico)
        mutato[posizione] = valore
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "TalecRIG1ParteAnterioreDaT0Z", [list(mutato), len(mutato)]
            ) != []
        ):
            errori.append(
                f"fase-carico-diagnostico-calcolato-T0Z1-ostile-{indice}: accettata"
            )

    sorgente_ripiego_finale = (
        ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-ripiego-finale-calcolato.tale"
    ).read_bytes()
    for indice, sorgente_ostile in enumerate((
        sorgente_ripiego_finale.replace(
            b"sondaTipi(1)).", b"sondaSintassi(1)).", 1
        ),
        sorgente_ripiego_finale.replace(
            b"sondaTipi(1)).", b"sondaTipi(0)).", 1
        ),
        sorgente_ripiego_finale.replace(
            b"sondaTipi(1)).", b"sondaTipi(1, 1)).", 1
        ),
        sorgente_ripiego_finale.replace(
            b"sondaTipi(1)).", b"sondaTipi(1) pi\xc3\xb9 0).", 1
        ),
    )):
        risultato_ostile = bytes(interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(risultato_ostile) >= 12 and u32(risultato_ostile, 4) == 0:
            errori.append(
                f"fase-ripiego-finale-calcolato-sorgente-ostile-{indice}: accettata"
            )
    risultato_ripiego_finale = bytes(interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_ripiego_finale), len(sorgente_ripiego_finale)],
    ))
    centrale_ripiego_finale = risultato_ripiego_finale[12:]
    principale_ripiego_finale = len(centrale_ripiego_finale) - 142
    corpo_principale_ripiego_finale = principale_ripiego_finale + 25
    for indice, (posizione, valore) in enumerate((
        (corpo_principale_ripiego_finale + 103, 0),
        (corpo_principale_ripiego_finale + 115, 0),
    )):
        mutato = bytearray(centrale_ripiego_finale)
        mutato[posizione] = valore
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "TalecRIG1ParteAnterioreDaT0Z", [list(mutato), len(mutato)]
            ) != []
        ):
            errori.append(
                f"fase-ripiego-finale-calcolato-T0Z1-ostile-{indice}: accettata"
            )

    sorgente_esito_secondario = (
        ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-esito-secondario-verificato.tale"
    ).read_bytes()
    for indice, sorgente_ostile in enumerate((
        sorgente_esito_secondario.replace(
            b"controllaSintassi(0, sondaSintassi(1))",
            b"controllaTipi(0, sondaSintassi(1))",
            1,
        ),
        sorgente_esito_secondario.replace(
            b"controllaSintassi(0, sondaSintassi(1))",
            b"controllaSintassi(1, sondaSintassi(1))",
            1,
        ),
        sorgente_esito_secondario.replace(
            b"controllaSintassi(0, sondaSintassi(1))",
            b"controllaSintassi(0, sondaTipi(1))",
            1,
        ),
        sorgente_esito_secondario.replace(
            b"controllaSintassi(0, sondaSintassi(1))",
            b"controllaSintassi(0, sondaSintassi(1), 0)",
            1,
        ),
    )):
        risultato_ostile = bytes(interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(risultato_ostile) >= 12 and u32(risultato_ostile, 4) == 0:
            errori.append(
                f"fase-esito-secondario-verificato-sorgente-ostile-{indice}: accettata"
            )
    risultato_esito_secondario = bytes(interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_esito_secondario), len(sorgente_esito_secondario)],
    ))
    centrale_esito_secondario = risultato_esito_secondario[12:]
    principale_esito_secondario = len(centrale_esito_secondario) - 156
    corpo_principale_esito_secondario = principale_esito_secondario + 25
    for indice, (posizione, valore) in enumerate((
        (corpo_principale_esito_secondario + 76, 3),
        (corpo_principale_esito_secondario + 89, 1),
        (corpo_principale_esito_secondario + 97, 1),
    )):
        mutato = bytearray(centrale_esito_secondario)
        mutato[posizione:posizione + 2] = valore.to_bytes(2, "little")
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "TalecRIG1ParteAnterioreDaT0Z", [list(mutato), len(mutato)]
            ) != []
        ):
            errori.append(
                f"fase-esito-secondario-verificato-T0Z1-ostile-{indice}: accettata"
            )

    sorgente_ripiego_verificato = (
        ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-ripiego-verificato.tale"
    ).read_bytes()
    for indice, sorgente_ostile in enumerate((
        sorgente_ripiego_verificato.replace(
            b"controllaTipi(0, sondaTipi(1))",
            b"controllaSintassi(0, sondaTipi(1))",
            1,
        ),
        sorgente_ripiego_verificato.replace(
            b"controllaTipi(0, sondaTipi(1))",
            b"controllaTipi(1, sondaTipi(1))",
            1,
        ),
        sorgente_ripiego_verificato.replace(
            b"controllaTipi(0, sondaTipi(1))",
            b"controllaTipi(0, sondaSintassi(1))",
            1,
        ),
        sorgente_ripiego_verificato.replace(
            b"recupera(controllaTipi(0, sondaTipi(1)), 1)",
            b"recupera(controllaTipi(0, sondaTipi(1)), 0)",
            1,
        ),
    )):
        risultato_ostile = bytes(interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(risultato_ostile) >= 12 and u32(risultato_ostile, 4) == 0:
            errori.append(
                f"fase-ripiego-verificato-sorgente-ostile-{indice}: accettata"
            )
    risultato_ripiego_verificato = bytes(interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_ripiego_verificato), len(sorgente_ripiego_verificato)],
    ))
    centrale_ripiego_verificato = risultato_ripiego_verificato[12:]
    principale_ripiego_verificato = len(centrale_ripiego_verificato) - 191
    corpo_principale_ripiego_verificato = principale_ripiego_verificato + 25
    for indice, (posizione, valore) in enumerate((
        (corpo_principale_ripiego_verificato + 115, 20),
        (corpo_principale_ripiego_verificato + 123, 2),
        (corpo_principale_ripiego_verificato + 144, 0),
        (corpo_principale_ripiego_verificato + 164, 0),
    )):
        mutato = bytearray(centrale_ripiego_verificato)
        mutato[posizione:posizione + 2] = valore.to_bytes(2, "little")
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "TalecRIG1ParteAnterioreDaT0Z", [list(mutato), len(mutato)]
            ) != []
        ):
            errori.append(
                f"fase-ripiego-verificato-T0Z1-ostile-{indice}: accettata"
            )

    sorgente_legame_ripiego_verificato = (
        ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-legame-ripiego-verificato.tale"
    ).read_bytes()
    for indice, sorgente_ostile in enumerate((
        sorgente_legame_ripiego_verificato.replace(
            b"sia r: RisultatoIntero", b"sia r: Intero", 1
        ),
        sorgente_legame_ripiego_verificato.replace(
            b"controllaTipi(0, sondaTipi(1))",
            b"controllaSintassi(0, sondaTipi(1))", 1,
        ),
        sorgente_legame_ripiego_verificato.replace(
            b"recupera(r, 1)", b"recupera(x, 1)", 1
        ),
        sorgente_legame_ripiego_verificato.replace(
            b"recupera(r, 1)", b"recupera(r, 0)", 1
        ),
    )):
        risultato_ostile = bytes(interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(risultato_ostile) >= 12 and u32(risultato_ostile, 4) == 0:
            errori.append(
                f"fase-legame-ripiego-verificato-sorgente-ostile-{indice}: accettata"
            )
    risultato_legame_ripiego_verificato = bytes(interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [
            list(sorgente_legame_ripiego_verificato),
            len(sorgente_legame_ripiego_verificato),
        ],
    ))
    centrale_legame_ripiego_verificato = risultato_legame_ripiego_verificato[12:]
    principale_legame_ripiego_verificato = (
        len(centrale_legame_ripiego_verificato) - 207
    )
    corpo_principale_legame_ripiego_verificato = (
        principale_legame_ripiego_verificato + 25
    )
    for indice, (posizione, valore) in enumerate((
        (corpo_principale_legame_ripiego_verificato + 2, 1),
        (corpo_principale_legame_ripiego_verificato + 3, 1),
        (corpo_principale_legame_ripiego_verificato + 171, 1),
        (corpo_principale_legame_ripiego_verificato + 173, 1),
    )):
        mutato = bytearray(centrale_legame_ripiego_verificato)
        mutato[posizione] = valore
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "TalecRIG1ParteAnterioreDaT0Z", [list(mutato), len(mutato)]
            ) != []
        ):
            errori.append(
                f"fase-legame-ripiego-verificato-T0Z1-ostile-{indice}: accettata"
            )

    sorgente_riuso_risultato_locale = (
        ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-riuso-risultato-locale.tale"
    ).read_bytes()
    for indice, sorgente_ostile in enumerate((
        sorgente_riuso_risultato_locale.replace(
            b"sia r: RisultatoIntero", b"sia r: Intero", 1
        ),
        sorgente_riuso_risultato_locale.replace(b"), r, recupera", b"), x, recupera", 1),
        sorgente_riuso_risultato_locale.replace(b"recupera(r, 1)", b"recupera(x, 1)", 1),
        sorgente_riuso_risultato_locale.replace(b"recupera(r, 1)", b"recupera(r, 0)", 1),
    )):
        risultato_ostile = bytes(interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(risultato_ostile) >= 12 and u32(risultato_ostile, 4) == 0:
            errori.append(
                f"fase-riuso-risultato-locale-sorgente-ostile-{indice}: accettata"
            )
    risultato_riuso_risultato_locale = bytes(interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_riuso_risultato_locale), len(sorgente_riuso_risultato_locale)],
    ))
    centrale_riuso_risultato_locale = risultato_riuso_risultato_locale[12:]
    corpo_principale_riuso = len(centrale_riuso_risultato_locale) - 174 + 25
    for indice, posizione in enumerate((
        corpo_principale_riuso + 126,
        corpo_principale_riuso + 140,
    )):
        mutato = bytearray(centrale_riuso_risultato_locale)
        mutato[posizione] = 1
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "TalecRIG1ParteAnterioreDaT0Z", [list(mutato), len(mutato)]
            ) != []
        ):
            errori.append(
                f"fase-riuso-risultato-locale-T0Z1-ostile-{indice}: accettata"
            )

    sorgente_inoltro_risultato_locale = (
        ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-inoltro-risultato-locale.tale"
    ).read_bytes()
    for indice, sorgente_ostile in enumerate((
        sorgente_inoltro_risultato_locale.replace(
            b"inoltraDiagnostica", b"inoltraDiagnostico", 1
        ),
        sorgente_inoltro_risultato_locale.replace(
            b"esito: RisultatoIntero", b"dato: RisultatoIntero", 1
        ),
        sorgente_inoltro_risultato_locale.replace(
            b"esito: RisultatoIntero", b"esito: Intero", 1
        ),
        sorgente_inoltro_risultato_locale.replace(
            b") restituisce RisultatoIntero.\nrestituisce esito.",
            b") restituisce Intero.\nrestituisce esito.",
            1,
        ),
        sorgente_inoltro_risultato_locale.replace(
            b"restituisce esito.", b"restituisce altro.", 1
        ),
        sorgente_inoltro_risultato_locale.replace(
            b"inoltraDiagnostica(r)", b"inoltraDiagnostico(r)", 1
        ),
        sorgente_inoltro_risultato_locale.replace(
            b"inoltraDiagnostica(r)", b"inoltraDiagnostica(x)", 1
        ),
    )):
        risultato_ostile = bytes(interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(risultato_ostile) >= 12 and u32(risultato_ostile, 4) == 0:
            errori.append(
                f"fase-inoltro-risultato-locale-sorgente-ostile-{indice}: accettata"
            )
    risultato_inoltro_risultato_locale = bytes(interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [
            list(sorgente_inoltro_risultato_locale),
            len(sorgente_inoltro_risultato_locale),
        ],
    ))
    centrale_inoltro_risultato_locale = risultato_inoltro_risultato_locale[12:]
    for indice, posizione in enumerate((863, 866, 892, 893, 900, 902, 1053, 1066)):
        mutato = bytearray(centrale_inoltro_risultato_locale)
        mutato[posizione] = 1 if mutato[posizione] != 1 else 2
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "TalecRIG1ParteAnterioreDaT0Z", [list(mutato), len(mutato)]
            ) != []
        ):
            errori.append(
                f"fase-inoltro-risultato-locale-T0Z1-ostile-{indice}: accettata"
            )

    casi_sorgente_osservazioni_fase = (
        (b"osservaSintassi()", b"osservaTipi()"),
        (b"osservaTipi()", b"osservaSintassi()"),
        (b"osservaSintassi()", b"osservaSintassi(1)"),
        (
            b"restituisce 3 pi\xc3\xb9 4.",
            b"restituisce osservaTipi().",
        ),
        (
            b"restituisce 1 pi\xc3\xb9 1.",
            b"restituisce 1 meno 2.",
        ),
        (
            b"verificaSintassi(4, osservaSintassi())",
            b"verificaSintassi(osservaSintassi(), 4)",
        ),
        (
            b"gestisce(primo, secondo, 24)",
            b"gestisce(secondo, primo, 24)",
        ),
    )
    for indice, (originale, sostituzione) in enumerate(
        casi_sorgente_osservazioni_fase
    ):
        sorgente_ostile = sorgente_osservazioni_fase.replace(
            originale, sostituzione, 1
        )
        esito_ostile = bytes(interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(esito_ostile) >= 12 and u32(esito_ostile, 4) == 0:
            errori.append(f"osservazioni-fase-sorgente-ostile-{indice}: accettata")

    if centrale_osservazioni_fase:
        casi_osservazioni_fase_t0z: list[bytes] = []
        for posizione, valore in (
            (4, 5), (15, 2), (33, 1), (34, 4), (40, 10), (65, 2),
            (79, 1), (80, 4), (86, 10), (111, 2), (206, 2), (409, 1),
        ):
            mutato = bytearray(centrale_osservazioni_fase)
            mutato[posizione] = valore
            casi_osservazioni_fase_t0z.append(bytes(mutato))
        for indice, caso in enumerate(casi_osservazioni_fase_t0z):
            if interprete.call(
                "TalecRIG1OsservazioniFaseCalcolateRisultatiInoltratiDaT0Z",
                [list(caso), len(caso)],
            ) != []:
                errori.append(
                    f"osservazioni-fase-T0Z1-ostile-{indice}: accettata"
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
        esito_nominato_diretto_fuori_profilo = bytes(interprete.call(
            "TalecProdottoNominatoDirettoFrontend",
            [list(sorgente_fuori_profilo), len(sorgente_fuori_profilo)],
        ))
        if len(esito_nominato_diretto_fuori_profilo) >= 12 and u32(esito_nominato_diretto_fuori_profilo, 4) == 0:
            errori.append(
                f"prodotto-nominato-diretto-fuori-profilo-{indice}: T0Z1 prodotta"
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
        _, prodotto_con_legame_centrale = forme.get("aggregati/calcolo-con-legame-prodotto.tale", (b"", b""))
        if prodotto_con_legame_centrale:
            legame = corpo_prima_dichiarazione(prodotto_con_legame_centrale)
            mutato = bytearray(prodotto_con_legame_centrale)
            mutato[legame + 2] = 3
            casi_centrali.append(bytes(mutato))
            riferimento_locale = prodotto_con_legame_centrale.find(b"\x13\x01\x02\x00", legame)
            if riferimento_locale >= 0:
                mutato = bytearray(prodotto_con_legame_centrale)
                mutato[riferimento_locale + 1] = 3
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(prodotto_con_legame_centrale)
                mutato[riferimento_locale + 3] = 1
                casi_centrali.append(bytes(mutato))
        _, prodotto_con_due_legami_centrale = forme.get("aggregati/calcolo-con-due-legami-prodotto.tale", (b"", b""))
        if prodotto_con_due_legami_centrale:
            legame0 = corpo_prima_dichiarazione(prodotto_con_due_legami_centrale)
            dim_iniziale0 = u32(prodotto_con_due_legami_centrale, legame0 + 4)
            legame1 = legame0 + 12 + dim_iniziale0
            mutato = bytearray(prodotto_con_due_legami_centrale)
            mutato[legame0 + 3] = 1
            casi_centrali.append(bytes(mutato))
            mutato = bytearray(prodotto_con_due_legami_centrale)
            mutato[legame1 + 3] = 0
            casi_centrali.append(bytes(mutato))
            riferimento_secondo = prodotto_con_due_legami_centrale.find(
                b"\x13\x01\x02\x00", legame1 + 8
            )
            if riferimento_secondo >= 0:
                mutato = bytearray(prodotto_con_due_legami_centrale)
                mutato[riferimento_secondo + 3] = 1
                casi_centrali.append(bytes(mutato))
            riferimento_corpo = prodotto_con_due_legami_centrale.find(
                b"\x13\x01\x02\x01", legame1 + 8
            )
            if riferimento_corpo >= 0:
                mutato = bytearray(prodotto_con_due_legami_centrale)
                mutato[riferimento_corpo + 3] = 2
                casi_centrali.append(bytes(mutato))
        _, prodotto_con_parametro_centrale = forme.get("aggregati/calcolo-con-parametro-prodotto.tale", (b"", b""))
        if prodotto_con_parametro_centrale:
            carico = 15
            nome_n = u16(prodotto_con_parametro_centrale, carico + 1)
            arita = carico + 3 + nome_n
            mutato = bytearray(prodotto_con_parametro_centrale)
            mutato[arita] = 0
            casi_centrali.append(bytes(mutato))
            riferimento_parametro = prodotto_con_parametro_centrale.find(b"\x0b\x01\x01\x00")
            if riferimento_parametro >= 0:
                mutato = bytearray(prodotto_con_parametro_centrale)
                mutato[riferimento_parametro + 3] = 1
                casi_centrali.append(bytes(mutato))
            riferimento_locale = prodotto_con_parametro_centrale.find(b"\x13\x01\x02\x00")
            if riferimento_locale >= 0:
                mutato = bytearray(prodotto_con_parametro_centrale)
                mutato[riferimento_locale + 3] = 1
                casi_centrali.append(bytes(mutato))
            chiamata = prodotto_con_parametro_centrale.find(b"\x0c\x01\x00\x00\x01\x01\x01\x01")
            if chiamata >= 0:
                mutato = bytearray(prodotto_con_parametro_centrale)
                mutato[chiamata + 2:chiamata + 4] = (1).to_bytes(2, "little")
                casi_centrali.append(bytes(mutato))
        _, prodotto_con_due_parametri_centrale = forme.get("aggregati/calcolo-con-due-parametri-prodotto.tale", (b"", b""))
        if prodotto_con_due_parametri_centrale:
            carico = 15
            nome_n = u16(prodotto_con_due_parametri_centrale, carico + 1)
            arita = carico + 3 + nome_n
            mutato = bytearray(prodotto_con_due_parametri_centrale)
            mutato[arita] = 1
            casi_centrali.append(bytes(mutato))
            parametro0 = arita + 1
            parametro1 = parametro0 + 3 + u16(prodotto_con_due_parametri_centrale, parametro0)
            tipo_parametro1 = parametro1 + 2 + u16(prodotto_con_due_parametri_centrale, parametro1)
            mutato = bytearray(prodotto_con_due_parametri_centrale)
            mutato[tipo_parametro1] = 2
            casi_centrali.append(bytes(mutato))
            riferimento_parametro1 = prodotto_con_due_parametri_centrale.find(b"\x0b\x01\x01\x01")
            if riferimento_parametro1 >= 0:
                mutato = bytearray(prodotto_con_due_parametri_centrale)
                mutato[riferimento_parametro1 + 3] = 2
                casi_centrali.append(bytes(mutato))
            riferimento_locale = prodotto_con_due_parametri_centrale.find(b"\x13\x01\x02\x00")
            if riferimento_locale >= 0:
                mutato = bytearray(prodotto_con_due_parametri_centrale)
                mutato[riferimento_locale + 3] = 1
                casi_centrali.append(bytes(mutato))
            chiamata = prodotto_con_due_parametri_centrale.find(b"\x0c\x01\x00\x00\x02\x01\x01\x01\x02")
            if chiamata >= 0:
                mutato = bytearray(prodotto_con_due_parametri_centrale)
                mutato[chiamata + 8] = 1
                casi_centrali.append(bytes(mutato))
        _, prodotto_composto_centrale = forme.get("aggregati/calcolo-composto-prodotto.tale", (b"", b""))
        if prodotto_composto_centrale:
            chiamata_esterna = prodotto_composto_centrale.find(b"\x0c\x01\x01\x00\x01\x01\x01\x01")
            chiamata_interna = prodotto_composto_centrale.find(b"\x0c\x01\x00\x00\x02\x01\x01\x01\x02")
            if chiamata_esterna >= 0:
                mutato = bytearray(prodotto_composto_centrale)
                mutato[chiamata_esterna + 2:chiamata_esterna + 4] = (2).to_bytes(2, "little")
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(prodotto_composto_centrale)
                mutato[chiamata_esterna + 4] = 2
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(prodotto_composto_centrale)
                mutato[chiamata_esterna + 8:chiamata_esterna + 12] = (256).to_bytes(4, "little")
                casi_centrali.append(bytes(mutato))
            if chiamata_interna >= 0:
                mutato = bytearray(prodotto_composto_centrale)
                mutato[chiamata_interna + 2:chiamata_interna + 4] = (1).to_bytes(2, "little")
                casi_centrali.append(bytes(mutato))
        _, prodotto_composto_nominato_centrale = forme.get(
            "aggregati/calcolo-composto-nominato-prodotto.tale", (b"", b"")
        )
        if prodotto_composto_nominato_centrale:
            legame = prodotto_composto_nominato_centrale.rfind(b"\x12\x01\x01\x00")
            riferimenti = [
                i for i in range(len(prodotto_composto_nominato_centrale) - 3)
                if i > legame
                and prodotto_composto_nominato_centrale[i:i + 4] == b"\x13\x01\x02\x00"
            ]
            if legame >= 0:
                mutato = bytearray(prodotto_composto_nominato_centrale)
                mutato[legame + 3] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(prodotto_composto_nominato_centrale)
                mutato[legame + 4:legame + 8] = (38).to_bytes(4, "little")
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(prodotto_composto_nominato_centrale)
                mutato[legame + 45:legame + 49] = (21).to_bytes(4, "little")
                casi_centrali.append(bytes(mutato))
            if len(riferimenti) == 2:
                mutato = bytearray(prodotto_composto_nominato_centrale)
                mutato[riferimenti[0] + 2] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(prodotto_composto_nominato_centrale)
                mutato[riferimenti[1] + 3] = 1
                casi_centrali.append(bytes(mutato))
        _, due_risultati_calcolati_centrale = forme.get(
            "aggregati/due-risultati-calcolati-prodotto.tale", (b"", b"")
        )
        if due_risultati_calcolati_centrale:
            chiamata_esterna = due_risultati_calcolati_centrale.rfind(
                b"\x0c\x01\x00\x00\x02\x01\x01\x01\x02"
            )
            chiamate_interne = [
                i for i in range(len(due_risultati_calcolati_centrale) - 7)
                if due_risultati_calcolati_centrale[i:i + 8]
                == b"\x0c\x01\x01\x00\x01\x01\x01\x01"
            ]
            if chiamata_esterna >= 0:
                mutato = bytearray(due_risultati_calcolati_centrale)
                mutato[chiamata_esterna + 2:chiamata_esterna + 4] = (2).to_bytes(2, "little")
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(due_risultati_calcolati_centrale)
                mutato[chiamata_esterna + 4] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(due_risultati_calcolati_centrale)
                mutato[chiamata_esterna + 9:chiamata_esterna + 13] = (17).to_bytes(4, "little")
                casi_centrali.append(bytes(mutato))
            if len(chiamate_interne) == 2:
                mutato = bytearray(due_risultati_calcolati_centrale)
                mutato[chiamate_interne[0] + 2:chiamate_interne[0] + 4] = (0).to_bytes(2, "little")
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(due_risultati_calcolati_centrale)
                mutato[chiamate_interne[1] + 4] = 2
                casi_centrali.append(bytes(mutato))
        _, due_risultati_calcolati_nominati_centrale = forme.get(
            "aggregati/due-risultati-calcolati-nominati-prodotto.tale", (b"", b"")
        )
        if due_risultati_calcolati_nominati_centrale:
            legame0 = due_risultati_calcolati_nominati_centrale.rfind(
                b"\x12\x01\x01\x00"
            )
            legame1 = due_risultati_calcolati_nominati_centrale.rfind(
                b"\x12\x01\x01\x01"
            )
            riferimenti = [
                i
                for i in range(len(due_risultati_calcolati_nominati_centrale) - 3)
                if i > legame1
                and due_risultati_calcolati_nominati_centrale[i:i + 3]
                == b"\x13\x01\x02"
            ]
            if legame0 >= 0:
                mutato = bytearray(due_risultati_calcolati_nominati_centrale)
                mutato[legame0 + 3] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(due_risultati_calcolati_nominati_centrale)
                mutato[legame0 + 4:legame0 + 8] = (17).to_bytes(4, "little")
                casi_centrali.append(bytes(mutato))
            if legame1 >= 0:
                mutato = bytearray(due_risultati_calcolati_nominati_centrale)
                mutato[legame1 + 3] = 0
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(due_risultati_calcolati_nominati_centrale)
                mutato[legame1 + 24:legame1 + 28] = (26).to_bytes(4, "little")
                casi_centrali.append(bytes(mutato))
            if len(riferimenti) == 2:
                mutato = bytearray(due_risultati_calcolati_nominati_centrale)
                mutato[riferimenti[0] + 3] = 2
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(due_risultati_calcolati_nominati_centrale)
                mutato[riferimenti[1] + 2] = 1
                casi_centrali.append(bytes(mutato))
            else:
                errori.append(
                    "due-risultati-calcolati-nominati: riferimenti locali non individuati"
                )
        _, due_produttori_distinti_centrale = forme.get(
            "aggregati/due-produttori-distinti-nominati-prodotto.tale", (b"", b"")
        )
        if due_produttori_distinti_centrale:
            legame0 = due_produttori_distinti_centrale.rfind(b"\x12\x01\x01\x00")
            legame1 = due_produttori_distinti_centrale.rfind(b"\x12\x01\x01\x01")
            chiamata_produttore1 = due_produttori_distinti_centrale.rfind(
                b"\x0c\x01\x02\x00\x01\x01\x01\x01"
            )
            riferimenti = [
                i for i in range(len(due_produttori_distinti_centrale) - 3)
                if i > legame1
                and due_produttori_distinti_centrale[i:i + 3] == b"\x13\x01\x02"
            ]
            if legame0 >= 0:
                mutato = bytearray(due_produttori_distinti_centrale)
                mutato[legame0 + 3] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(due_produttori_distinti_centrale)
                mutato[legame0 + 4:legame0 + 8] = (17).to_bytes(4, "little")
                casi_centrali.append(bytes(mutato))
            if legame1 >= 0:
                mutato = bytearray(due_produttori_distinti_centrale)
                mutato[legame1 + 3] = 0
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(due_produttori_distinti_centrale)
                mutato[legame1 + 24:legame1 + 28] = (26).to_bytes(4, "little")
                casi_centrali.append(bytes(mutato))
            if chiamata_produttore1 >= 0:
                mutato = bytearray(due_produttori_distinti_centrale)
                mutato[chiamata_produttore1 + 2:chiamata_produttore1 + 4] = (4).to_bytes(2, "little")
                casi_centrali.append(bytes(mutato))
            else:
                errori.append("due-produttori-distinti: seconda chiamata non individuata")
            if len(riferimenti) == 2:
                mutato = bytearray(due_produttori_distinti_centrale)
                mutato[riferimenti[0] + 3] = 2
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(due_produttori_distinti_centrale)
                mutato[riferimenti[1] + 2] = 1
                casi_centrali.append(bytes(mutato))
            else:
                errori.append("due-produttori-distinti: riferimenti locali non individuati")
        _, riuso_risultato_centrale = forme.get(
            "aggregati/riuso-risultato-fra-procedure-prodotto.tale", (b"", b"")
        )
        if riuso_risultato_centrale:
            legame0 = riuso_risultato_centrale.rfind(b"\x12\x01\x01\x00")
            legame1 = riuso_risultato_centrale.rfind(b"\x12\x01\x01\x01")
            chiamata_produttore1 = riuso_risultato_centrale.rfind(
                b"\x0c\x01\x02\x00\x01\x01\x01\x01"
            )
            riferimenti = [
                i for i in range(len(riuso_risultato_centrale) - 3)
                if i > legame1
                and riuso_risultato_centrale[i:i + 3] == b"\x13\x01\x02"
            ]
            if legame0 >= 0:
                mutato = bytearray(riuso_risultato_centrale)
                mutato[legame0 + 3] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(riuso_risultato_centrale)
                mutato[legame0 + 4:legame0 + 8] = (17).to_bytes(4, "little")
                casi_centrali.append(bytes(mutato))
            if legame1 >= 0:
                mutato = bytearray(riuso_risultato_centrale)
                mutato[legame1 + 3] = 0
                casi_centrali.append(bytes(mutato))
            if chiamata_produttore1 >= 0:
                mutato = bytearray(riuso_risultato_centrale)
                mutato[chiamata_produttore1 + 2:chiamata_produttore1 + 4] = (
                    4
                ).to_bytes(2, "little")
                casi_centrali.append(bytes(mutato))
            else:
                errori.append("riuso-risultato: seconda chiamata non individuata")
            if len(riferimenti) == 3:
                mutato = bytearray(riuso_risultato_centrale)
                mutato[riferimenti[0] + 3] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(riuso_risultato_centrale)
                mutato[riferimenti[1] + 3] = 2
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(riuso_risultato_centrale)
                mutato[riferimenti[2] + 2] = 1
                casi_centrali.append(bytes(mutato))
            else:
                errori.append("riuso-risultato: riferimenti locali non individuati")
        _, ricomposizione_centrale = forme.get(
            "aggregati/ricomposizione-due-consumatori-prodotto.tale", (b"", b"")
        )
        if ricomposizione_centrale:
            legame0 = ricomposizione_centrale.rfind(b"\x12\x01\x01\x00")
            legame1 = ricomposizione_centrale.rfind(b"\x12\x01\x01\x01")
            legame2 = ricomposizione_centrale.rfind(b"\x12\x01\x01\x02")
            chiamata_consumatore0 = ricomposizione_centrale.rfind(
                b"\x0c\x01\x02\x00\x01\x01\x01\x01"
            )
            chiamata_consumatore1 = ricomposizione_centrale.rfind(
                b"\x0c\x01\x03\x00\x01\x01\x01\x01"
            )
            riferimenti = [
                i for i in range(len(ricomposizione_centrale) - 3)
                if i > legame0
                and ricomposizione_centrale[i:i + 3] == b"\x13\x01\x02"
            ]
            if legame0 >= 0:
                mutato = bytearray(ricomposizione_centrale)
                mutato[legame0 + 3] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ricomposizione_centrale)
                mutato[legame0 + 4:legame0 + 8] = (17).to_bytes(4, "little")
                casi_centrali.append(bytes(mutato))
            if legame1 >= 0:
                mutato = bytearray(ricomposizione_centrale)
                mutato[legame1 + 3] = 0
                casi_centrali.append(bytes(mutato))
            if legame2 >= 0:
                mutato = bytearray(ricomposizione_centrale)
                mutato[legame2 + 3] = 1
                casi_centrali.append(bytes(mutato))
            for chiamata in (chiamata_consumatore0, chiamata_consumatore1):
                if chiamata >= 0:
                    mutato = bytearray(ricomposizione_centrale)
                    mutato[chiamata + 2:chiamata + 4] = (5).to_bytes(2, "little")
                    casi_centrali.append(bytes(mutato))
                else:
                    errori.append("ricomposizione-consumatori: chiamata non individuata")
            if len(riferimenti) == 4:
                mutato = bytearray(ricomposizione_centrale)
                mutato[riferimenti[0] + 3] = 3
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ricomposizione_centrale)
                mutato[riferimenti[3] + 2] = 1
                casi_centrali.append(bytes(mutato))
            else:
                errori.append("ricomposizione-consumatori: riferimenti locali non individuati")
        _, ventaglio_condizionale_centrale = forme.get(
            "nucleo-semantico/ventaglio-condizionale-due-consumatori.tale",
            (b"", b""),
        )
        if ventaglio_condizionale_centrale:
            alternativa = ventaglio_condizionale_centrale.find(b"\x0f\x01")
            if alternativa >= 0:
                dim_condizione = u32(ventaglio_condizionale_centrale, alternativa + 2)
                posizione_vero_n = alternativa + 6 + dim_condizione
                dim_vero = u32(ventaglio_condizionale_centrale, posizione_vero_n)
                inizio_vero = posizione_vero_n + 4
                posizione_falso_n = inizio_vero + dim_vero
                dim_falso = u32(ventaglio_condizionale_centrale, posizione_falso_n)
                inizio_falso = posizione_falso_n + 4
                chiamata_vera = ventaglio_condizionale_centrale.find(
                    b"\x0c\x01", inizio_vero, posizione_falso_n
                )
                chiamata_falsa = ventaglio_condizionale_centrale.find(
                    b"\x0c\x01", inizio_falso, inizio_falso + dim_falso
                )
                mutato = bytearray(ventaglio_condizionale_centrale)
                mutato[alternativa + 1] = 2
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ventaglio_condizionale_centrale)
                mutato[alternativa + 2:alternativa + 6] = (dim_condizione + 1).to_bytes(4, "little")
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ventaglio_condizionale_centrale)
                mutato[posizione_vero_n:posizione_vero_n + 4] = (dim_vero - 1).to_bytes(4, "little")
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ventaglio_condizionale_centrale)
                mutato[posizione_falso_n:posizione_falso_n + 4] = (dim_falso + 1).to_bytes(4, "little")
                casi_centrali.append(bytes(mutato))
                if chiamata_vera >= 0 and chiamata_falsa >= 0:
                    mutato = bytearray(ventaglio_condizionale_centrale)
                    mutato[chiamata_vera + 2:chiamata_vera + 4] = (5).to_bytes(2, "little")
                    casi_centrali.append(bytes(mutato))
                    mutato = bytearray(ventaglio_condizionale_centrale)
                    mutato[chiamata_falsa + 2:chiamata_falsa + 4] = (5).to_bytes(2, "little")
                    casi_centrali.append(bytes(mutato))
                    riferimento_vero = ventaglio_condizionale_centrale.find(
                        b"\x0b\x01\x01\x00", chiamata_vera, posizione_falso_n
                    )
                    if riferimento_vero >= 0:
                        mutato = bytearray(ventaglio_condizionale_centrale)
                        mutato[riferimento_vero + 3] = 2
                        casi_centrali.append(bytes(mutato))
                    else:
                        errori.append("ventaglio-condizionale: riferimento vero non individuato")
                    mutato = bytearray(ventaglio_condizionale_centrale)
                    mutato[chiamata_falsa + 4] = 3
                    casi_centrali.append(bytes(mutato))
                else:
                    errori.append("ventaglio-condizionale: chiamate non individuate")
            else:
                errori.append("ventaglio-condizionale: alternativa non individuata")
        _, risultato_centrale = forme.get(
            "nucleo-semantico/risultato-errore-interprocedurale.tale",
            (b"", b""),
        )
        if risultato_centrale:
            costruzione = risultato_centrale.find(b"\x14\x04")
            recupero = risultato_centrale.find(b"\x15\x01")
            chiamate_risultato = [
                posizione
                for posizione in range(len(risultato_centrale) - 1)
                if risultato_centrale[posizione:posizione + 2] == b"\x0c\x04"
            ]
            if costruzione < 0 or recupero < 0 or len(chiamate_risultato) != 2:
                errori.append("risultato-interprocedurale: struttura T0Z1 incompleta")
            else:
                mutato = bytearray(risultato_centrale)
                mutato[costruzione + 1] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(risultato_centrale)
                mutato[costruzione + 2] = 2
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(risultato_centrale)
                mutato[costruzione + 3:costruzione + 7] = (5).to_bytes(4, "little")
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(risultato_centrale)
                mutato[costruzione + 8] = 2
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(risultato_centrale)
                mutato[24] = 1
                casi_centrali.append(bytes(mutato))
                for chiamata_risultato in chiamate_risultato:
                    mutato = bytearray(risultato_centrale)
                    mutato[chiamata_risultato + 1] = 1
                    casi_centrali.append(bytes(mutato))
                mutato = bytearray(risultato_centrale)
                mutato[recupero + 1] = 4
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(risultato_centrale)
                dimensione_risultato = u32(risultato_centrale, recupero + 2)
                mutato[recupero + 2:recupero + 6] = (
                    dimensione_risultato + 1
                ).to_bytes(4, "little")
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(risultato_centrale)
                mutato[-3] = 2
                casi_centrali.append(bytes(mutato))
        _, risultato_locale_centrale = forme.get(
            "nucleo-semantico/risultato-locale-interprocedurale.tale",
            (b"", b""),
        )
        if risultato_locale_centrale:
            legame_risultato = risultato_locale_centrale.find(b"\x12\x01\x04\x00")
            riferimento_risultato = risultato_locale_centrale.find(
                b"\x13\x04\x02\x00", legame_risultato
            )
            if legame_risultato < 0 or riferimento_risultato < 0:
                errori.append("risultato-locale: legame o riferimento non individuato")
            else:
                mutato = bytearray(risultato_locale_centrale)
                mutato[legame_risultato + 1] = 4
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(risultato_locale_centrale)
                mutato[legame_risultato + 2] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(risultato_locale_centrale)
                mutato[legame_risultato + 3] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(risultato_locale_centrale)
                mutato[legame_risultato + 4:legame_risultato + 8] = (8).to_bytes(4, "little")
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(risultato_locale_centrale)
                mutato[legame_risultato + 15:legame_risultato + 19] = (19).to_bytes(4, "little")
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(risultato_locale_centrale)
                mutato[riferimento_risultato + 1] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(risultato_locale_centrale)
                mutato[riferimento_risultato + 2] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(risultato_locale_centrale)
                mutato[riferimento_risultato + 3] = 1
                casi_centrali.append(bytes(mutato))
        _, parametro_risultato_centrale = forme.get(
            "nucleo-semantico/parametro-risultato-interprocedurale.tale",
            (b"", b""),
        )
        if parametro_risultato_centrale:
            riferimento_parametro = parametro_risultato_centrale.find(
                b"\x0b\x04\x01\x00"
            )
            chiamata_parametro = parametro_risultato_centrale.find(
                b"\x0c\x01\x02\x00\x01\x04\x01\x01"
            )
            riferimento_locale_parametro = parametro_risultato_centrale.find(
                b"\x13\x04\x02\x00", chiamata_parametro
            )
            if (
                riferimento_parametro < 0
                or chiamata_parametro < 0
                or riferimento_locale_parametro < 0
            ):
                errori.append("parametro-risultato: riferimenti T0Z1 non individuati")
            else:
                mutato = bytearray(parametro_risultato_centrale)
                mutato[94] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(parametro_risultato_centrale)
                mutato[riferimento_parametro + 1] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(parametro_risultato_centrale)
                mutato[riferimento_parametro + 2] = 2
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(parametro_risultato_centrale)
                mutato[chiamata_parametro + 5] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(parametro_risultato_centrale)
                mutato[riferimento_locale_parametro + 2] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(parametro_risultato_centrale)
                mutato[riferimento_locale_parametro + 3] = 1
                casi_centrali.append(bytes(mutato))
        _, ripiego_parametro_centrale = forme.get(
            "nucleo-semantico/ripiego-parametro-risultato-interprocedurale.tale",
            (b"", b""),
        )
        if ripiego_parametro_centrale:
            riferimento_esito = ripiego_parametro_centrale.find(b"\x0b\x04\x01\x00")
            riferimento_ripiego = ripiego_parametro_centrale.find(b"\x0b\x01\x01\x01")
            chiamata_mista = ripiego_parametro_centrale.find(
                b"\x0c\x01\x02\x00\x02\x04\x01\x01\x02"
            )
            riferimento_locale = ripiego_parametro_centrale.find(
                b"\x13\x04\x02\x00", chiamata_mista
            )
            if min(
                riferimento_esito, riferimento_ripiego, chiamata_mista,
                riferimento_locale,
            ) < 0:
                errori.append("ripiego-parametro: riferimenti T0Z1 non individuati")
            else:
                mutato = bytearray(ripiego_parametro_centrale)
                mutato[104] = 4
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ripiego_parametro_centrale)
                mutato[riferimento_esito + 1] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ripiego_parametro_centrale)
                mutato[riferimento_ripiego + 3] = 0
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ripiego_parametro_centrale)
                mutato[chiamata_mista + 4] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ripiego_parametro_centrale)
                mutato[chiamata_mista + 6] = 4
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ripiego_parametro_centrale)
                mutato[riferimento_locale + 2] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ripiego_parametro_centrale)
                mutato[-3] = 4
                casi_centrali.append(bytes(mutato))
        _, ripiego_calcolato_centrale = forme.get(
            "nucleo-semantico/ripiego-calcolato-parametro-risultato-interprocedurale.tale",
            (b"", b""),
        )
        if ripiego_calcolato_centrale:
            parametro_incremento = ripiego_calcolato_centrale.find(
                b"\x0a\x00incremento\x01"
            )
            riferimento_esito = ripiego_calcolato_centrale.find(b"\x0b\x04\x01\x00")
            riferimento_base = ripiego_calcolato_centrale.find(b"\x0b\x01\x01\x01")
            riferimento_incremento = ripiego_calcolato_centrale.find(b"\x0b\x01\x01\x02")
            somma_ripiego = ripiego_calcolato_centrale.find(b"\x0d\x01\x01\x02")
            chiamata_calcolata = ripiego_calcolato_centrale.find(
                b"\x0c\x01\x02\x00\x03\x04\x01\x01\x01\x03"
            )
            riferimento_locale = ripiego_calcolato_centrale.find(
                b"\x13\x04\x02\x00", chiamata_calcolata
            )
            if min(
                parametro_incremento, riferimento_esito, riferimento_base,
                riferimento_incremento,
                somma_ripiego, chiamata_calcolata, riferimento_locale,
            ) < 0:
                errori.append("ripiego-calcolato: riferimenti T0Z1 non individuati")
            else:
                mutato = bytearray(ripiego_calcolato_centrale)
                mutato[parametro_incremento + 12] = 4
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ripiego_calcolato_centrale)
                mutato[riferimento_base + 3] = 0
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ripiego_calcolato_centrale)
                mutato[riferimento_incremento + 3] = 3
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ripiego_calcolato_centrale)
                mutato[somma_ripiego + 2] = 2
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ripiego_calcolato_centrale)
                mutato[chiamata_calcolata + 4] = 2
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ripiego_calcolato_centrale)
                mutato[chiamata_calcolata + 7] = 4
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ripiego_calcolato_centrale)
                mutato[riferimento_locale + 2] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ripiego_calcolato_centrale)
                mutato[-3] = 4
                casi_centrali.append(bytes(mutato))
        _, ripiego_locale_calcolato_centrale = forme.get(
            "nucleo-semantico/ripiego-locale-calcolato-parametro-risultato-interprocedurale.tale",
            (b"", b""),
        )
        if ripiego_locale_calcolato_centrale:
            parametro_incremento = ripiego_locale_calcolato_centrale.find(
                b"\x0a\x00incremento\x01"
            )
            legame_ripiego = ripiego_locale_calcolato_centrale.find(
                b"\x12\x01\x01\x00"
            )
            riferimento_base = ripiego_locale_calcolato_centrale.find(
                b"\x0b\x01\x01\x01", legame_ripiego
            )
            riferimento_incremento = ripiego_locale_calcolato_centrale.find(
                b"\x0b\x01\x01\x02", legame_ripiego
            )
            somma_ripiego = ripiego_locale_calcolato_centrale.find(
                b"\x0d\x01\x01\x02", legame_ripiego
            )
            riferimento_ripiego = ripiego_locale_calcolato_centrale.find(
                b"\x13\x01\x02\x00", legame_ripiego
            )
            chiamata_calcolata = ripiego_locale_calcolato_centrale.find(
                b"\x0c\x01\x02\x00\x03\x04\x01\x01\x01\x03"
            )
            if min(
                parametro_incremento,
                legame_ripiego,
                riferimento_base,
                riferimento_incremento,
                somma_ripiego,
                riferimento_ripiego,
                chiamata_calcolata,
            ) < 0:
                errori.append(
                    "ripiego-locale-calcolato: riferimenti T0Z1 non individuati"
                )
            else:
                mutato = bytearray(ripiego_locale_calcolato_centrale)
                mutato[parametro_incremento + 12] = 4
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ripiego_locale_calcolato_centrale)
                mutato[legame_ripiego + 1] = 4
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ripiego_locale_calcolato_centrale)
                mutato[legame_ripiego + 3] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ripiego_locale_calcolato_centrale)
                mutato[somma_ripiego + 2] = 2
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ripiego_locale_calcolato_centrale)
                mutato[riferimento_base + 3] = 0
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ripiego_locale_calcolato_centrale)
                mutato[riferimento_incremento + 3] = 3
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ripiego_locale_calcolato_centrale)
                mutato[riferimento_ripiego + 2] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(ripiego_locale_calcolato_centrale)
                mutato[chiamata_calcolata + 4] = 2
                casi_centrali.append(bytes(mutato))
        _, due_legami_ripiego_centrale = forme.get(
            "nucleo-semantico/due-legami-ripiego-calcolato-parametro-risultato-interprocedurale.tale",
            (b"", b""),
        )
        if due_legami_ripiego_centrale:
            parametro_incremento = due_legami_ripiego_centrale.find(
                b"\x0a\x00incremento\x01"
            )
            legame_parziale = due_legami_ripiego_centrale.find(
                b"\x12\x01\x01\x00"
            )
            legame_ripiego = due_legami_ripiego_centrale.find(
                b"\x12\x01\x01\x01", legame_parziale + 1
            )
            riferimento_parziale = due_legami_ripiego_centrale.find(
                b"\x13\x01\x02\x00", legame_ripiego
            )
            riferimento_ripiego = due_legami_ripiego_centrale.find(
                b"\x13\x01\x02\x01", riferimento_parziale + 1
            )
            somma_parziale = due_legami_ripiego_centrale.find(
                b"\x0d\x01\x01\x02", legame_parziale
            )
            chiamata_calcolata = due_legami_ripiego_centrale.find(
                b"\x0c\x01\x02\x00\x03\x04\x01\x01\x01\x03"
            )
            if min(
                parametro_incremento,
                legame_parziale,
                legame_ripiego,
                riferimento_parziale,
                riferimento_ripiego,
                somma_parziale,
                chiamata_calcolata,
            ) < 0:
                errori.append("due-legami-ripiego: riferimenti T0Z1 non individuati")
            else:
                mutato = bytearray(due_legami_ripiego_centrale)
                mutato[parametro_incremento + 12] = 4
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(due_legami_ripiego_centrale)
                mutato[legame_parziale + 1] = 4
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(due_legami_ripiego_centrale)
                mutato[legame_parziale + 3] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(due_legami_ripiego_centrale)
                mutato[legame_ripiego + 3] = 0
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(due_legami_ripiego_centrale)
                mutato[riferimento_parziale + 2] = 1
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(due_legami_ripiego_centrale)
                mutato[riferimento_ripiego + 3] = 2
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(due_legami_ripiego_centrale)
                mutato[somma_parziale + 2] = 2
                casi_centrali.append(bytes(mutato))
                mutato = bytearray(due_legami_ripiego_centrale)
                mutato[chiamata_calcolata + 4] = 2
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
    (build / "tale0-vettore-compatto-parametro-42.t0z1").write_bytes(
        centrale_vettore_parametro
    )
    (build / "tale0-vettore-compatto-parametro-42.json").write_text(
        json.dumps(
            decodifica(centrale_vettore_parametro),
            ensure_ascii=False,
            sort_keys=True,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )
    print(f"OK  prodotto Seed: {len(forme)} T0Z1 equivalenti alla TALE-0 centrale")
    print("OK  percorsi TALE → T0Z1: cinquantasette prodotti diretti e sessantaquattro varianti dirette; T0K1 resta solo oracolo storico del ventaglio condizionale")
    print("OK  389 controlli sorgente/T0F1/T0S1/T0D1/T0A1/T0K1 ostili e 264 T0Z1 ostili rifiutati")
    print(f"OK  riferimento T0Z1 deterministico: {len(canone)} byte, sorgente escluso")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

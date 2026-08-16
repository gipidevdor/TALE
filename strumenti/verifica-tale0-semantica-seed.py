#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Verifica T0Z1 prodotta dal componente TALE-Seed (PNT-0365 Bozza)."""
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
    tipi = {1: "Intero", 2: "Logico"}
    if posizione >= len(dati) or dati[posizione] not in tipi:
        raise ValueError("tipo T0Z1 sconosciuto")
    return tipi[dati[posizione]], posizione + 1


def decodifica_espressione(dati: bytes, arita_procedura: int) -> dict[str, Any]:
    def nodo(posizione: int, limite: int) -> tuple[dict[str, Any], int]:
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
        if etichetta == 13:
            if tipo_nodo != "Intero" or posizione + 2 > limite or dati[posizione] not in (1, 2) or dati[posizione + 1] != 2:
                raise ValueError("operazione T0Z1 illecita")
            operatore = {1: "somma", 2: "sottrazione_controllata"}[dati[posizione]]
            posizione += 2
            operandi: list[dict[str, Any]] = []
            for _ in range(2):
                dimensione = u32(dati, posizione)
                posizione += 4
                fine = posizione + dimensione
                operando, consumato = nodo(posizione, fine)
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
                operando, consumato = nodo(posizione, fine)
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
                parte, consumato = nodo(posizione, fine)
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
                argomento, consumato = nodo(posizione, fine)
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
        ("doppio-arco", b"funzione f(n: Intero) restituisce Intero.\nrestituisce se n uguale 0 allora 0 altrimenti f(n meno 1) pi" + bytes((195, 185)) + b" f(n meno 1).\nfunzione principale() restituisce Intero.\nrestituisce f(2).\n"),
        ("ciclo-mutuo-non-decrescente", b"funzione a(n: Intero) restituisce Intero.\nrestituisce se n uguale 0 allora 0 altrimenti b(n meno 1).\nfunzione b(n: Intero) restituisce Intero.\nrestituisce se n uguale 0 allora 0 altrimenti a(n).\nfunzione principale() restituisce Intero.\nrestituisce a(2).\n"),
        ("componente-di-tre", b"funzione a(n: Intero) restituisce Intero.\nrestituisce se n uguale 0 allora 0 altrimenti b(n meno 1).\nfunzione b(n: Intero) restituisce Intero.\nrestituisce se n uguale 0 allora 0 altrimenti c(n meno 1).\nfunzione c(n: Intero) restituisce Intero.\nrestituisce se n uguale 0 allora 0 altrimenti a(n meno 1).\nfunzione principale() restituisce Intero.\nrestituisce a(3).\n"),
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
            mutato = bytearray(sottrazione_centrale); mutato[operazione_sottrazione + 2] = 3; casi_centrali.append(bytes(mutato))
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
    print("OK  16 ingressi sorgente/T0F1/T0S1/T0K1 ostili e 7 T0Z1 ostili rifiutati")
    print(f"OK  canone T0Z1 deterministico: {len(canone)} byte, sorgente escluso")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

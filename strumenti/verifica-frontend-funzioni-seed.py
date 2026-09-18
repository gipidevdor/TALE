#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Verifica il frontend Seed canonico PNT-0318…0328 (Accettate).

Confronta la TALE-0 prodotta dal componente Seed con l'albero dell'oracolo,
non soltanto l'esito accetta/rifiuta. Le diagnostiche sono lette dal formato
prodotto TFD1 e confrontate con il manifesto normativo.
"""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "src/seed/talec-funzioni-frontend.seed"
INTERPRETE = ROOT / "strumenti/seed-interprete.py"
ORACOLO = ROOT / "strumenti/verifica-funzioni-tale.py"
BACKEND = ROOT / "src/seed/talec-funzioni.seed"
VALIDATORE_TALO = ROOT / "strumenti/verifica-talo.py"
VETTORI = ROOT / "docs/normativa/vettori/funzioni"
VETTORI_VARIABILI = ROOT / "docs/normativa/vettori/variabili"
VETTORI_SELEZIONE = ROOT / "docs/normativa/vettori/selezione"
VETTORI_CONTROLLO = ROOT / "docs/normativa/vettori/controllo"
VETTORI_ITERAZIONE = ROOT / "docs/normativa/vettori/iterazione"
VETTORI_DATI = ROOT / "docs/normativa/vettori/dati"
VETTORI_AGGREGATI = ROOT / "docs/normativa/vettori/aggregati"
VETTORI_PASSAGGIO = ROOT / "docs/normativa/vettori/passaggio-aggregati"
VETTORI_MEMORIA = ROOT / "docs/normativa/vettori/memoria-posseduta"
VETTORI_PRESTITI = ROOT / "docs/normativa/vettori/prestiti"
VETTORI_DOPPIO_PRESTITO = ROOT / "docs/normativa/vettori/doppio-prestito"


def carica(nome: str, path: Path):
    spec = importlib.util.spec_from_file_location(nome, path)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def u16(blob: bytes, i: int) -> int:
    return int.from_bytes(blob[i:i + 2], "little")


def u32(blob: bytes, i: int) -> int:
    return int.from_bytes(blob[i:i + 4], "little")


def nome(sorgente: bytes, i: int, f: int) -> str:
    return sorgente[i:f].decode("ascii")


def decodifica_tale0(sorgente: bytes, forma: bytes) -> dict:
    if forma[:4] not in (b"T0F1", b"T0V1", b"T0S1", b"T0C1", b"T0I1", b"T0D1", b"T0A1", b"T0P1", b"T0M1", b"T0R1", b"T0B1"):
        raise ValueError("firma TALE-0 canonica assente")
    dati = forma[:4] == b"T0D1"
    passaggio = forma[:4] == b"T0P1"
    memoria = forma[:4] == b"T0M1"
    doppio_prestito = forma[:4] == b"T0B1"
    prestiti = forma[:4] in (b"T0R1", b"T0B1")
    aggregati = forma[:4] in (b"T0A1", b"T0P1", b"T0M1", b"T0R1", b"T0B1")
    variabili = forma[:4] in (b"T0V1", b"T0S1", b"T0C1", b"T0I1", b"T0D1", b"T0A1", b"T0P1", b"T0M1", b"T0R1", b"T0B1")
    selezione = forma[:4] in (b"T0S1", b"T0C1", b"T0I1", b"T0D1", b"T0A1", b"T0P1", b"T0M1", b"T0R1", b"T0B1")
    controllo = forma[:4] == b"T0C1"
    iterazione = forma[:4] in (b"T0I1", b"T0D1", b"T0A1", b"T0P1", b"T0M1", b"T0R1", b"T0B1")
    attese = u16(forma, 4)
    dim_sorgente = u16(forma, 6)
    if forma[8:8 + dim_sorgente] != sorgente:
        raise ValueError("tabella di provenienza TALE-0 diversa dal sorgente")
    q = 8 + dim_sorgente
    procedure: list[dict] = []
    while q < len(forma):
        if forma[q] != 1:
            raise ValueError(f"tag procedura non valido a {q}")
        dim = u16(forma, q + 1)
        fine = q + dim
        if dim < 10 or fine > len(forma) or forma[fine - 2:fine] != b"\x0e\x02":
            raise ValueError(f"record procedura non valido a {q}")
        proc_nome = nome(sorgente, u16(forma, q + 3), u16(forma, q + 5))
        arita_raw = forma[q + 7]
        tipo_parametro = ("PrestitoVettore" if prestiti else "Vettore") if arita_raw & 0x80 else "Intero"
        arita = arita_raw & 0x7F
        p = q + 8
        parametri: list[dict] = []
        nomi_parametri: list[str] = []
        for _ in range(arita):
            n = nome(sorgente, u16(forma, p), u16(forma, p + 2))
            nomi_parametri.append(n)
            parametri.append({"nome": n, "tipo": tipo_parametro})
            p += 4
        pila: list[dict] = []
        locali: list[str] = []
        tipi_locali: list[str] = []
        legami: list[dict] = []
        controllo_doc: dict | None = None
        iterazione_doc: dict | None = None
        while p < fine - 2:
            tag = forma[p]
            if tag == 10:
                pila.append({"forma": "letterale", "tipo": "Intero", "valore": u16(forma, p + 1)})
                p += 3
            elif tag == 11:
                indice = forma[p + 1]
                tipo = "Vettore" if parametri[indice]["tipo"] == "PrestitoVettore" else parametri[indice]["tipo"]
                pila.append({"forma": "parametro", "tipo": tipo, "nome": nomi_parametri[indice]})
                p += 2
            elif tag == 12:
                destinazione = nome(sorgente, u16(forma, p + 1), u16(forma, p + 3))
                quanti = forma[p + 5]
                if len(pila) < quanti:
                    raise ValueError("pila TALE-0 insufficiente per chiamata")
                argomenti = pila[-quanti:] if quanti else []
                if quanti:
                    del pila[-quanti:]
                pila.append({"forma": "chiamata", "tipo": "Intero", "procedura": destinazione, "argomenti": argomenti})
                p += 6
            elif tag == 25:
                destinazione = nome(sorgente, u16(forma, p + 1), u16(forma, p + 3))
                quanti = forma[p + 5]
                tipo_atteso = "PrestitoVettore" if prestiti else "Vettore"
                quanti_attesi = 2 if doppio_prestito else 1
                if quanti != quanti_attesi or len(pila) < quanti or any(arg.get("tipo") != tipo_atteso for arg in pila[-quanti:]):
                    raise ValueError("chiamata vettore T0P1 incoerente")
                argomenti = pila[-quanti:]
                del pila[-quanti:]
                pila.append({"forma": "chiamata", "tipo": "Intero", "procedura": destinazione, "argomenti": argomenti})
                p += 6
            elif tag == 13:
                destro = pila.pop()
                sinistro = pila.pop()
                pila.append({"forma": "somma", "tipo": "Intero", "operandi": [sinistro, destro]})
                p += 1
            elif tag == 15:
                if not variabili or len(pila) != 1:
                    raise ValueError("definizione locale fuori profilo o pila incoerente")
                nome_locale = nome(sorgente, u16(forma, p + 1), u16(forma, p + 3))
                indice = forma[p + 5]
                if indice != len(locali):
                    raise ValueError("indice di definizione locale non sequenziale")
                inizializzatore = pila.pop()
                legami.append({
                    "forma": "legame_locale",
                    "nome": nome_locale,
                    "tipo": inizializzatore["tipo"],
                    "inizializzatore": inizializzatore,
                })
                locali.append(nome_locale)
                tipi_locali.append(inizializzatore["tipo"])
                p += 6
            elif tag == 16:
                indice = forma[p + 1]
                if not variabili or indice >= len(locali):
                    raise ValueError("riferimento locale non valido")
                pila.append({"forma": "locale", "tipo": tipi_locali[indice], "nome": locali[indice]})
                p += 2
            elif tag == 17:
                if not selezione or len(pila) < 2:
                    raise ValueError("uguaglianza fuori profilo o pila insufficiente")
                destro = pila.pop()
                sinistro = pila.pop()
                pila.append({"forma": "uguaglianza", "operandi": [sinistro, destro]})
                p += 1
            elif tag == 18:
                if not selezione or len(pila) < 3:
                    raise ValueError("selezione fuori profilo o pila insufficiente")
                falso = pila.pop()
                vero = pila.pop()
                condizione = pila.pop()
                pila.append({"forma": "selezione", "tipo": "Intero", "condizione": condizione, "allora": vero, "altrimenti": falso})
                p += 1
            elif tag == 21:
                if not dati or len(pila) < 4:
                    raise ValueError("accesso totalizzato fuori profilo o pila insufficiente")
                ripiego, indice, secondo, primo = pila.pop(), pila.pop(), pila.pop(), pila.pop()
                coppia = {"forma": "coppia", "tipo": "Coppia[Intero]", "elementi": [primo, secondo]}
                pila.append({"forma": "accesso_totalizzato", "tipo": "Intero", "struttura": coppia, "indice": indice, "ripiego": ripiego})
                p += 1
            elif tag == 22:
                if not aggregati:
                    raise ValueError("descrittore aggregato fuori profilo")
                descrittore = int.from_bytes(forma[p + 1:p + 9], "little")
                lunghezza = (descrittore >> 48) & 0xFF
                elementi = [{"forma": "letterale", "tipo": "Intero", "valore": (descrittore >> (16 * i)) & 0xFFFF} for i in range(lunghezza)]
                pila.append({"forma": "vettore", "tipo": "Vettore", "elementi": elementi})
                p += 9
            elif tag == 26:
                if not (memoria or prestiti):
                    raise ValueError("vettore posseduto fuori profilo")
                parola = int.from_bytes(forma[p + 1:p + 9], "little")
                elementi = [{"forma": "letterale", "tipo": "Intero", "valore": (parola >> (16 * i)) & 0xFFFF} for i in range(4)]
                pila.append({"forma": "vettore", "tipo": "Vettore", "elementi": elementi, "rappresentazione": "frame-posseduto"})
                p += 9
            elif tag == 29:
                indice = forma[p + 1]
                if not prestiti or indice >= len(locali) or tipi_locali[indice] != "Vettore":
                    raise ValueError("prestito locale non valido")
                struttura = {"forma": "locale", "tipo": "Vettore", "nome": locali[indice]}
                pila.append({"forma": "prestito_immutabile", "tipo": "PrestitoVettore", "struttura": struttura})
                p += 2
            elif tag in (23, 27):
                struttura = pila.pop()
                pila.append({"forma": "lunghezza", "tipo": "Intero", "struttura": struttura})
                p += 1
            elif tag in (24, 28, 31):
                ripiego, indice, struttura = pila.pop(), pila.pop(), pila.pop()
                pila.append({"forma": "accesso_totalizzato", "tipo": "Intero", "struttura": struttura, "indice": indice, "ripiego": ripiego})
                p += 1
            elif tag == 19:
                if not controllo or len(pila) != 1 or pila[0].get("forma") != "uguaglianza":
                    raise ValueError("controllo fuori profilo o condizione incoerente")
                dim_vero = u16(forma, p + 1)
                dim_falso = u16(forma, p + 3)
                inizio_vero = p + 7
                fine_vero = inizio_vero + dim_vero
                fine_falso = fine_vero + dim_falso
                if fine_falso > fine - 2:
                    raise ValueError("rami T0C1 oltre il record")

                def decodifica_ramo(ri: int, rf: int, attesi_locali: int) -> dict:
                    rp = ri
                    rpila: list[dict] = []
                    rlocali = list(locali)
                    rlegami: list[dict] = []
                    while rp < rf:
                        rtag = forma[rp]
                        if rtag == 10:
                            rpila.append({"forma": "letterale", "tipo": "Intero", "valore": u16(forma, rp + 1)})
                            rp += 3
                        elif rtag == 11:
                            indice = forma[rp + 1]
                            rpila.append({"forma": "parametro", "tipo": parametri[indice]["tipo"], "nome": nomi_parametri[indice]})
                            rp += 2
                        elif rtag == 12:
                            destinazione = nome(sorgente, u16(forma, rp + 1), u16(forma, rp + 3))
                            quanti = forma[rp + 5]
                            args = rpila[-quanti:] if quanti else []
                            if quanti: del rpila[-quanti:]
                            rpila.append({"forma": "chiamata", "tipo": "Intero", "procedura": destinazione, "argomenti": args})
                            rp += 6
                        elif rtag == 13:
                            destro, sinistro = rpila.pop(), rpila.pop()
                            rpila.append({"forma": "somma", "tipo": "Intero", "operandi": [sinistro, destro]})
                            rp += 1
                        elif rtag == 15:
                            indice = forma[rp + 5]
                            if len(rpila) != 1 or indice != len(rlocali):
                                raise ValueError("definizione locale di ramo incoerente")
                            nlocale = nome(sorgente, u16(forma, rp + 1), u16(forma, rp + 3))
                            rlegami.append({"forma": "legame_locale", "nome": nlocale, "tipo": "Intero", "inizializzatore": rpila.pop()})
                            rlocali.append(nlocale)
                            rp += 6
                        elif rtag == 16:
                            indice = forma[rp + 1]
                            if indice >= len(rlocali): raise ValueError("locale di ramo fuori ambito")
                            rpila.append({"forma": "locale", "tipo": "Intero", "nome": rlocali[indice]})
                            rp += 2
                        elif rtag == 17:
                            destro, sinistro = rpila.pop(), rpila.pop()
                            rpila.append({"forma": "uguaglianza", "operandi": [sinistro, destro]})
                            rp += 1
                        elif rtag == 18:
                            falso, vero, condizione = rpila.pop(), rpila.pop(), rpila.pop()
                            rpila.append({"forma": "selezione", "tipo": "Intero", "condizione": condizione, "allora": vero, "altrimenti": falso})
                            rp += 1
                        else:
                            raise ValueError(f"tag di ramo {rtag} non valido")
                    if rp != rf or len(rpila) != 1 or len(rlegami) != attesi_locali:
                        raise ValueError("flusso o conteggio del ramo incoerente")
                    return {"forma": "blocco", "legami": rlegami, "restituzione": {"forma": "restituzione", "espressione": rpila[0]}}

                controllo_doc = {
                    "forma": "controllo",
                    "condizione": pila.pop(),
                    "allora": decodifica_ramo(inizio_vero, fine_vero, forma[p + 5]),
                    "altrimenti": decodifica_ramo(fine_vero, fine_falso, forma[p + 6]),
                }
                pila.append({"forma": "risultato_controllo"})
                p = fine_falso
            elif tag == 20:
                if not iterazione or len(pila) != 3:
                    raise ValueError("iterazione fuori profilo o ingressi incoerenti")
                dim_corpo = u16(forma, p + 1)
                indice_locale = forma[p + 3]
                accumulatore_locale = forma[p + 4]
                if indice_locale != len(locali) or accumulatore_locale != len(locali) + 1:
                    raise ValueError("indici T0I1 incoerenti")
                nome_indice = nome(sorgente, u16(forma, p + 5), u16(forma, p + 7))
                nome_accumulatore = nome(sorgente, u16(forma, p + 9), u16(forma, p + 11))
                bp = p + 13
                bf = bp + dim_corpo
                if bf > fine - 2:
                    raise ValueError("corpo T0I1 oltre il record")
                bpila: list[dict] = []
                bloc_locali = list(locali) + [nome_indice, nome_accumulatore]
                bloc_tipi = list(tipi_locali) + ["Intero", "Intero"]
                while bp < bf:
                    btag = forma[bp]
                    if btag == 10:
                        bpila.append({"forma": "letterale", "tipo": "Intero", "valore": u16(forma, bp + 1)})
                        bp += 3
                    elif btag == 11:
                        indice = forma[bp + 1]
                        bpila.append({"forma": "parametro", "tipo": parametri[indice]["tipo"], "nome": nomi_parametri[indice]})
                        bp += 2
                    elif btag == 12:
                        destinazione = nome(sorgente, u16(forma, bp + 1), u16(forma, bp + 3))
                        quanti = forma[bp + 5]
                        args = bpila[-quanti:] if quanti else []
                        if quanti: del bpila[-quanti:]
                        bpila.append({"forma": "chiamata", "tipo": "Intero", "procedura": destinazione, "argomenti": args})
                        bp += 6
                    elif btag == 13:
                        destro, sinistro = bpila.pop(), bpila.pop()
                        bpila.append({"forma": "somma", "tipo": "Intero", "operandi": [sinistro, destro]})
                        bp += 1
                    elif btag == 16:
                        indice = forma[bp + 1]
                        if indice >= len(bloc_locali): raise ValueError("locale T0I1 fuori ambito")
                        bpila.append({"forma": "locale", "tipo": bloc_tipi[indice], "nome": bloc_locali[indice]})
                        bp += 2
                    elif btag == 17:
                        destro, sinistro = bpila.pop(), bpila.pop()
                        bpila.append({"forma": "uguaglianza", "operandi": [sinistro, destro]})
                        bp += 1
                    elif btag == 18:
                        falso, vero, condizione = bpila.pop(), bpila.pop(), bpila.pop()
                        bpila.append({"forma": "selezione", "tipo": "Intero", "condizione": condizione, "allora": vero, "altrimenti": falso})
                        bp += 1
                    elif btag == 21:
                        if not dati or len(bpila) < 4:
                            raise ValueError("accesso T0D1 nel ciclo incoerente")
                        ripiego, indice, secondo, primo = bpila.pop(), bpila.pop(), bpila.pop(), bpila.pop()
                        coppia = {"forma": "coppia", "tipo": "Coppia[Intero]", "elementi": [primo, secondo]}
                        bpila.append({"forma": "accesso_totalizzato", "tipo": "Intero", "struttura": coppia, "indice": indice, "ripiego": ripiego})
                        bp += 1
                    elif btag == 23:
                        struttura = bpila.pop()
                        bpila.append({"forma": "lunghezza", "tipo": "Intero", "struttura": struttura})
                        bp += 1
                    elif btag == 24:
                        ripiego, indice, struttura = bpila.pop(), bpila.pop(), bpila.pop()
                        bpila.append({"forma": "accesso_totalizzato", "tipo": "Intero", "struttura": struttura, "indice": indice, "ripiego": ripiego})
                        bp += 1
                    else:
                        raise ValueError(f"tag corpo T0I1 {btag} non valido")
                if bp != bf or len(bpila) != 1:
                    raise ValueError("corpo T0I1 incoerente")
                iniziale = pila.pop()
                limite = pila.pop()
                inizio = pila.pop()
                iterazione_doc = {
                    "forma": "iterazione",
                    "intervallo": {"inizio": inizio, "limite": limite},
                    "indice": {"nome": nome_indice, "tipo": "Intero"},
                    "accumulatore": {"nome": nome_accumulatore, "tipo": "Intero", "iniziale": iniziale},
                    "prosegue": bpila[0],
                }
                pila.append({"forma": "risultato_iterazione"})
                p = bf
            else:
                raise ValueError(f"tag espressione {tag} non valido")
        if len(pila) != 1:
            raise ValueError("TALE-0 non produce una sola espressione")
        if controllo_doc is not None:
            corpo = {"forma": "sequenza", "legami": legami, "controllo": controllo_doc}
        elif iterazione_doc is not None:
            corpo = {"forma": "sequenza", "legami": legami, "iterazione": iterazione_doc}
        else:
            corpo = {"forma": "restituzione", "espressione": pila[0]}
        if variabili and controllo_doc is None and iterazione_doc is None:
            corpo = {"forma": "sequenza", "legami": legami, "restituzione": corpo}
        procedure.append({
            "nome": proc_nome,
            "parametri": parametri,
            "risultato": "Intero",
            "corpo": corpo,
        })
        q = fine
    if len(procedure) != attese or q != len(forma):
        raise ValueError("conteggio/dimensione TALE-0 incoerenti")
    formato = "TALE-0-doppio-prestito-v1" if doppio_prestito else ("TALE-0-prestito-immutabile-v1" if prestiti else ("TALE-0-memoria-posseduta-v1" if memoria else ("TALE-0-passaggio-aggregati-v1" if passaggio else ("TALE-0-aggregati-v1" if aggregati else ("TALE-0-dati-v1" if dati else ("TALE-0-iterazione-v1" if iterazione else ("TALE-0-controllo-v1" if controllo else ("TALE-0-selezione-v1" if selezione else ("TALE-0-variabili-v1" if variabili else "TALE-0-funzioni-v1")))))))))
    return {"formato": formato, "procedure": procedure}


def leggi_manifesto(path: Path) -> dict[str, str]:
    casi: dict[str, str] = {}
    corrente: str | None = None
    for raw in path.read_text().splitlines():
        riga = raw.strip()
        if riga.startswith("- file:"):
            corrente = riga.split(":", 1)[1].strip()
        elif riga.startswith("errore:") and corrente:
            casi[corrente] = riga.split(":", 1)[1].strip()
            corrente = None
    return casi


def main() -> int:
    si = carica("seed_frontend_interprete", INTERPRETE)
    oracle = carica("seed_frontend_oracolo", ORACOLO)
    interprete = si.Interpreter(si.load_seed(SEED))
    programma_completo = si.load_seed(SEED)
    programma_completo.routines.update(si.load_seed(BACKEND).routines)
    prodotto = si.Interpreter(programma_completo)
    validatore_talo = carica("seed_frontend_talo", VALIDATORE_TALO)
    eseguibili = 0
    talo_canone: bytes | None = None
    errori: list[str] = []
    positivi = [(p, "TalecFunzioniFrontend") for p in sorted(VETTORI.glob("*.tale"))]
    positivi += [(p, "TalecVariabiliFrontend") for p in sorted(VETTORI_VARIABILI.glob("*.tale"))]
    positivi += [(p, "TalecSelezioneFrontend") for p in sorted(VETTORI_SELEZIONE.glob("*.tale"))]
    positivi += [(p, "TalecControlloFrontend") for p in sorted(VETTORI_CONTROLLO.glob("*.tale"))]
    positivi += [(p, "TalecIterazioneFrontend") for p in sorted(VETTORI_ITERAZIONE.glob("*.tale"))]
    positivi += [(p, "TalecDatiFrontend") for p in sorted(VETTORI_DATI.glob("*.tale"))]
    positivi += [
        (p, "TalecAggregatiFrontend")
        for p in sorted(VETTORI_AGGREGATI.glob("*.tale"))
        if p.name not in {
            "calcolo-binario.tale", "calcolo-con-legame.tale",
            "calcolo-con-due-legami.tale", "calcolo-con-parametro.tale",
            "calcolo-con-due-parametri.tale", "calcolo-composto.tale",
            "calcolo-composto-nominato.tale", "due-risultati-calcolati.tale",
            "due-risultati-calcolati-nominati.tale",
            "due-produttori-distinti-nominati.tale",
            "riuso-risultato-fra-procedure.tale",
            "ricomposizione-due-consumatori.tale",
        }
    ]
    positivi += [(p, "TalecPassaggioAggregatiFrontend") for p in sorted(VETTORI_PASSAGGIO.glob("*.tale"))]
    positivi += [(p, "TalecMemoriaFrontend") for p in sorted(VETTORI_MEMORIA.glob("*.tale"))]
    positivi += [(p, "TalecPrestitiFrontend") for p in sorted(VETTORI_PRESTITI.glob("*.tale"))]
    positivi += [(p, "TalecDoppioPrestitoFrontend") for p in sorted(VETTORI_DOPPIO_PRESTITO.glob("*.tale"))]
    forma_variabili: bytes | None = None
    forma_selezione: bytes | None = None
    forma_controllo: bytes | None = None
    forma_iterazione: bytes | None = None
    forma_dati: bytes | None = None
    forma_aggregati: bytes | None = None
    forma_passaggio: bytes | None = None
    forma_memoria: bytes | None = None
    forma_prestiti: bytes | None = None
    forma_doppio_prestito: bytes | None = None
    for path, ingresso_frontend in positivi:
        sorgente = path.read_bytes()
        args = [list(sorgente), len(sorgente)]
        primo = bytes(interprete.call(ingresso_frontend, args))
        secondo = bytes(interprete.call(ingresso_frontend, args))
        if primo != secondo:
            errori.append(f"{path.name}: emissione Seed non deterministica")
            continue
        codice = u32(primo, 4)
        dim = u32(primo, 8)
        if codice or len(primo) != 12 + dim:
            errori.append(f"{path.name}: esito Seed errato {codice}")
            continue
        ottenuto = decodifica_tale0(sorgente, primo[12:])
        procedure = oracle.analizza(sorgente.decode())
        oracle.verifica_tipi(procedure)
        atteso = json.loads(oracle.forma_ir(procedure))
        if ottenuto != atteso:
            errori.append(f"{path.name}: TALE-0 Seed diversa dall'oracolo")
            continue
        forma = list(primo[12:])
        if ingresso_frontend == "TalecVariabiliFrontend" and forma_variabili is None:
            forma_variabili = bytes(forma)
        if ingresso_frontend == "TalecSelezioneFrontend" and forma_selezione is None:
            forma_selezione = bytes(forma)
        if ingresso_frontend == "TalecControlloFrontend" and forma_controllo is None:
            forma_controllo = bytes(forma)
        if ingresso_frontend == "TalecIterazioneFrontend" and forma_iterazione is None:
            forma_iterazione = bytes(forma)
        if ingresso_frontend == "TalecDatiFrontend" and forma_dati is None:
            forma_dati = bytes(forma)
        if ingresso_frontend == "TalecAggregatiFrontend" and forma_aggregati is None:
            forma_aggregati = bytes(forma)
        if ingresso_frontend == "TalecPassaggioAggregatiFrontend" and forma_passaggio is None:
            forma_passaggio = bytes(forma)
        if ingresso_frontend == "TalecMemoriaFrontend" and forma_memoria is None:
            forma_memoria = bytes(forma)
        if ingresso_frontend == "TalecPrestitiFrontend" and forma_prestiti is None:
            forma_prestiti = bytes(forma)
        if ingresso_frontend == "TalecDoppioPrestitoFrontend" and forma_doppio_prestito is None:
            forma_doppio_prestito = bytes(forma)
        codice = bytes(prodotto.call("TalecFunzioniCodiceTale0", [forma, dim]))
        talo = bytes(prodotto.call("TalecFunzioniTaloTale0", [forma, dim]))
        if not validatore_talo.valida_talo(talo).ok:
            errori.append(f"{path.name}: TALO prodotto Seed non valido")
            continue
        if path.name == "somma-42.tale":
            talo_canone = talo
        macho1 = bytes(prodotto.call("TaleldFunzioniForma", [list(talo), len(talo)]))
        macho2 = bytes(prodotto.call("TaleldFunzioniForma", [list(talo), len(talo)]))
        if macho1 != macho2 or len(macho1) != 20480:
            errori.append(f"{path.name}: Mach-O Seed non deterministico/non valido")
            continue
        parole = [int.from_bytes(codice[i:i + 4], "little") for i in range(0, len(codice), 4)]
        if not any((p & 0xFC000000) == 0x94000000 for p in parole) or 0xD65F03C0 not in parole:
            errori.append(f"{path.name}: BL/RET non osservabili nel codice prodotto")
            continue
        if ingresso_frontend == "TalecVariabiliFrontend":
            if not any((p & 0xFFE00FFF) == 0xF84003A0 for p in parole):
                errori.append(f"{path.name}: LDUR locale non osservabile")
                continue
            if 0x910003BF not in parole:
                errori.append(f"{path.name}: ripristino SP da X29 non osservabile")
                continue
        if ingresso_frontend == "TalecSelezioneFrontend":
            if 0x9A9F17E0 not in parole or 0x9A801040 not in parole:
                errori.append(f"{path.name}: CSET/CSEL non osservabili")
                continue
        if ingresso_frontend == "TalecControlloFrontend":
            if not any((p & 0xFF000010) == 0x54000000 for p in parole) or not any((p & 0xFC000000) == 0x14000000 for p in parole):
                errori.append(f"{path.name}: salto condizionale/B non osservabili")
                continue
        if ingresso_frontend == "TalecIterazioneFrontend":
            if not any((p & 0xFF00001F) == 0x54000002 for p in parole):
                errori.append(f"{path.name}: B.HS non osservabile")
                continue
            if not any((p & 0xFC000000) == 0x14000000 and (p & 0x02000000) for p in parole):
                errori.append(f"{path.name}: arco all'indietro non osservabile")
                continue
        if ingresso_frontend == "TalecDatiFrontend":
            if 0x9A830023 not in parole or 0x9A830000 not in parole:
                errori.append(f"{path.name}: CSEL dell'accesso totalizzato non osservabili")
                continue
        if ingresso_frontend == "TalecAggregatiFrontend":
            if path.name == "lunghezza.tale":
                if 0xD370FC00 not in parole:
                    errori.append(f"{path.name}: estrazione della lunghezza non osservabile")
                    continue
            elif 0xD370FC03 not in parole or 0x9A802040 not in parole:
                errori.append(f"{path.name}: estrazione/CSEL del vettore non osservabili")
                continue
        if ingresso_frontend == "TalecPassaggioAggregatiFrontend":
            if 0xAA1303E0 not in parole or not any((p & 0xFC000000) == 0x94000000 for p in parole):
                errori.append(f"{path.name}: passaggio X19→X0/BL non osservabile")
                continue
            if path.name != "lunghezza-parametro.tale" and 0xD370FC03 not in parole:
                errori.append(f"{path.name}: accesso al descrittore passato non osservabile")
                continue
        if ingresso_frontend == "TalecPrestitiFrontend":
            if not any((p & 0xFFC003FF) == 0xD10003A0 for p in parole):
                errori.append(f"{path.name}: indirizzo del locale posseduto non osservabile")
                continue
            if path.name != "lunghezza-prestata.tale" and 0xF9400000 not in parole:
                errori.append(f"{path.name}: lettura indiretta del prestito non osservabile")
                continue
        if ingresso_frontend == "TalecDoppioPrestitoFrontend":
            if 0xAA0103F4 not in parole:
                errori.append(f"{path.name}: secondo prestito X1→X20 non osservabile")
                continue
            if 0xAA1403E0 not in parole or parole.count(0xF9400000) < 2:
                errori.append(f"{path.name}: due letture indirette dei prestiti non osservabili")
                continue
        if f"{os.uname().sysname}-{os.uname().machine}" in ("Darwin-arm64", "Darwin-aarch64"):
            exe = ROOT / "build" / f"frontend-seed-{path.stem}"
            exe.parent.mkdir(exist_ok=True)
            exe.write_bytes(macho1)
            exe.chmod(0o755)
            subprocess.run(["codesign", "-s", "-", "--force", str(exe)], check=True, capture_output=True)
            if subprocess.run([str(exe)], check=False).returncode != 42:
                errori.append(f"{path.name}: Mach-O prodotto non termina 42")
                continue
            eseguibili += 1

    if talo_canone is None:
        errori.append("somma-42.tale: TALO canone non prodotto")
    else:
        if prodotto.call("TaleldFunzioniForma", [list(talo_canone[:64]), 64]) != []:
            errori.append("linker Seed generale accetta un TALO troncato")
        for posizione in (24, 48, 128, len(talo_canone) - 1):
            corrotto = bytearray(talo_canone)
            corrotto[posizione] ^= 1
            if prodotto.call("TaleldFunzioniForma", [list(corrotto), len(corrotto)]) != []:
                errori.append(f"linker Seed generale accetta corruzione TALO a {posizione}")

    if forma_variabili is None:
        errori.append("nessuna T0V1 prodotta")
    else:
        if prodotto.call("TalecFunzioniTaloTale0", [list(forma_variabili[:-1]), len(forma_variabili) - 1]) != []:
            errori.append("backend Seed accetta una T0V1 troncata")
        firma_corrotto = bytearray(forma_variabili)
        firma_corrotto[2] = ord("X")
        if prodotto.call("TalecFunzioniTaloTale0", [list(firma_corrotto), len(firma_corrotto)]) != []:
            errori.append("backend Seed accetta una firma TALE-0 sconosciuta")

    if forma_selezione is None:
        errori.append("nessuna T0S1 prodotta")
    else:
        if prodotto.call("TalecFunzioniTaloTale0", [list(forma_selezione[:-1]), len(forma_selezione) - 1]) != []:
            errori.append("backend Seed accetta una T0S1 troncata")
        tag_corrotto = bytearray(forma_selezione)
        tag_corrotto[-3] = 99
        if prodotto.call("TalecFunzioniTaloTale0", [list(tag_corrotto), len(tag_corrotto)]) != []:
            errori.append("backend Seed accetta un tag T0S1 sconosciuto")

    if forma_controllo is None:
        errori.append("nessuna T0C1 prodotta")
    else:
        if prodotto.call("TalecFunzioniTaloTale0", [list(forma_controllo[:-1]), len(forma_controllo) - 1]) != []:
            errori.append("backend Seed accetta una T0C1 troncata")
        tag = forma_controllo.index(19, 8 + u16(forma_controllo, 6))
        dimensione_corrotta = bytearray(forma_controllo)
        dimensione_corrotta[tag + 1:tag + 3] = b"\xff\xff"
        if prodotto.call("TalecFunzioniTaloTale0", [list(dimensione_corrotta), len(dimensione_corrotta)]) != []:
            errori.append("backend Seed accetta dimensioni T0C1 ostili")

    if forma_iterazione is None:
        errori.append("nessuna T0I1 prodotta")
    else:
        if prodotto.call("TalecFunzioniTaloTale0", [list(forma_iterazione[:-1]), len(forma_iterazione) - 1]) != []:
            errori.append("backend Seed accetta una T0I1 troncata")
        tag = forma_iterazione.index(20, 8 + u16(forma_iterazione, 6))
        dimensione_corrotta = bytearray(forma_iterazione)
        dimensione_corrotta[tag + 1:tag + 3] = b"\xff\xff"
        if prodotto.call("TalecFunzioniTaloTale0", [list(dimensione_corrotta), len(dimensione_corrotta)]) != []:
            errori.append("backend Seed accetta dimensione T0I1 ostile")
        indice_corrotto = bytearray(forma_iterazione)
        indice_corrotto[tag + 3] = 15
        if prodotto.call("TalecFunzioniTaloTale0", [list(indice_corrotto), len(indice_corrotto)]) != []:
            errori.append("backend Seed accetta indice T0I1 ostile")

    if forma_dati is None:
        errori.append("nessuna T0D1 prodotta")
    else:
        if prodotto.call("TalecFunzioniTaloTale0", [list(forma_dati[:-1]), len(forma_dati) - 1]) != []:
            errori.append("backend Seed accetta una T0D1 troncata")
        tag = forma_dati.index(21, 8 + u16(forma_dati, 6))
        tag_corrotto = bytearray(forma_dati)
        tag_corrotto[tag] = 99
        if prodotto.call("TalecFunzioniTaloTale0", [list(tag_corrotto), len(tag_corrotto)]) != []:
            errori.append("backend Seed accetta un tag T0D1 ostile")

    if forma_aggregati is None:
        errori.append("nessuna T0A1 prodotta")
    else:
        if prodotto.call("TalecFunzioniTaloTale0", [list(forma_aggregati[:-1]), len(forma_aggregati) - 1]) != []:
            errori.append("backend Seed accetta una T0A1 troncata")
        tag = forma_aggregati.index(22, 8 + u16(forma_aggregati, 6))
        descrittore_corrotto = bytearray(forma_aggregati)
        descrittore_corrotto[tag + 7] = 0
        if prodotto.call("TalecFunzioniTaloTale0", [list(descrittore_corrotto), len(descrittore_corrotto)]) != []:
            errori.append("backend Seed accetta una lunghezza T0A1 ostile")

    if forma_passaggio is None:
        errori.append("nessuna T0P1 prodotta")
    else:
        if prodotto.call("TalecFunzioniTaloTale0", [list(forma_passaggio[:-1]), len(forma_passaggio) - 1]) != []:
            errori.append("backend Seed accetta una T0P1 troncata")
        inizio = 8 + u16(forma_passaggio, 6)
        firma_tipata = bytearray(forma_passaggio)
        firma_tipata[inizio + 7] &= 0x7F
        if prodotto.call("TalecFunzioniTaloTale0", [list(firma_tipata), len(firma_tipata)]) != []:
            errori.append("backend Seed accetta una firma vettore T0P1 degradata a scalare")
        tag = forma_passaggio.index(25, inizio)
        chiamata_scalare = bytearray(forma_passaggio)
        chiamata_scalare[tag] = 12
        if prodotto.call("TalecFunzioniTaloTale0", [list(chiamata_scalare), len(chiamata_scalare)]) != []:
            errori.append("backend Seed accetta una chiamata T0P1 con tag scalare")

    if forma_memoria is None:
        errori.append("nessuna T0M1 prodotta")
    else:
        if prodotto.call("TalecFunzioniTaloTale0", [list(forma_memoria[:-1]), len(forma_memoria) - 1]) != []:
            errori.append("backend Seed accetta una T0M1 troncata")
        inizio = 8 + u16(forma_memoria, 6)
        tag = forma_memoria.index(26, inizio)
        tag_compatto = bytearray(forma_memoria)
        tag_compatto[tag] = 22
        if prodotto.call("TalecFunzioniTaloTale0", [list(tag_compatto), len(tag_compatto)]) != []:
            errori.append("backend Seed accetta un descrittore compatto nel profilo T0M1")

    if forma_prestiti is None:
        errori.append("nessuna T0R1 prodotta")
    else:
        if prodotto.call("TalecFunzioniTaloTale0", [list(forma_prestiti[:-1]), len(forma_prestiti) - 1]) != []:
            errori.append("backend Seed accetta una T0R1 troncata")
        inizio = 8 + u16(forma_prestiti, 6)
        tag_prestito = forma_prestiti.index(29, inizio)
        riferimento_ostile = bytearray(forma_prestiti)
        riferimento_ostile[tag_prestito + 1] = 255
        if prodotto.call("TalecFunzioniTaloTale0", [list(riferimento_ostile), len(riferimento_ostile)]) != []:
            errori.append("backend Seed accetta un prestito T0R1 verso un locale inesistente")
        tag_accesso = forma_prestiti.index(31, inizio)
        accesso_diretto = bytearray(forma_prestiti)
        accesso_diretto[tag_accesso] = 28
        if prodotto.call("TalecFunzioniTaloTale0", [list(accesso_diretto), len(accesso_diretto)]) != []:
            errori.append("backend Seed accetta un accesso diretto nel profilo T0R1")

    if forma_doppio_prestito is None:
        errori.append("nessuna T0B1 prodotta")
    else:
        if prodotto.call("TalecFunzioniTaloTale0", [list(forma_doppio_prestito[:-1]), len(forma_doppio_prestito) - 1]) != []:
            errori.append("backend Seed accetta una T0B1 troncata")
        inizio = 8 + u16(forma_doppio_prestito, 6)
        tag_chiamata = forma_doppio_prestito.index(25, inizio)
        duplicato = bytearray(forma_doppio_prestito)
        duplicato[tag_chiamata - 1] = duplicato[tag_chiamata - 3]
        if prodotto.call("TalecFunzioniTaloTale0", [list(duplicato), len(duplicato)]) != []:
            errori.append("backend Seed accetta due prestiti T0B1 dello stesso proprietario")
        chiamata_scalare = bytearray(forma_doppio_prestito)
        chiamata_scalare[tag_chiamata] = 12
        if prodotto.call("TalecFunzioniTaloTale0", [list(chiamata_scalare), len(chiamata_scalare)]) != []:
            errori.append("backend Seed accetta una chiamata scalare nel profilo T0B1")

    # Sonda non normativa: dimostra che la catena non incorpora 42 né 20/22.
    sonda = (VETTORI / "somma-42.tale").read_bytes().replace(b"20, 22", b"19, 24")
    analisi_sonda = bytes(prodotto.call("TalecFunzioniFrontend", [list(sonda), len(sonda)]))
    dim_sonda = u32(analisi_sonda, 8)
    forma_sonda = list(analisi_sonda[12:])
    talo_sonda = bytes(prodotto.call("TalecFunzioniTaloTale0", [forma_sonda, dim_sonda]))
    macho_sonda = bytes(prodotto.call("TaleldFunzioniForma", [list(talo_sonda), len(talo_sonda)]))
    if f"{os.uname().sysname}-{os.uname().machine}" in ("Darwin-arm64", "Darwin-aarch64"):
        exe_sonda = ROOT / "build" / "frontend-seed-sonda-43"
        exe_sonda.write_bytes(macho_sonda)
        exe_sonda.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(exe_sonda)], check=True, capture_output=True)
        if subprocess.run([str(exe_sonda)], check=False).returncode != 43:
            errori.append("sonda 19+24 non termina 43")

    sonda_variabili = (VETTORI_VARIABILI / "un-locale.tale").read_bytes().replace(b"40 pi", b"39 pi")
    analisi_var = bytes(prodotto.call("TalecVariabiliFrontend", [list(sonda_variabili), len(sonda_variabili)]))
    dim_var = u32(analisi_var, 8)
    talo_var = bytes(prodotto.call("TalecFunzioniTaloTale0", [list(analisi_var[12:]), dim_var]))
    macho_var = bytes(prodotto.call("TaleldFunzioniForma", [list(talo_var), len(talo_var)]))
    if f"{os.uname().sysname}-{os.uname().machine}" in ("Darwin-arm64", "Darwin-aarch64"):
        exe_var = ROOT / "build" / "frontend-seed-sonda-locale-41"
        exe_var.write_bytes(macho_var)
        exe_var.chmod(0o755)
        subprocess.run(["codesign", "-s", "-", "--force", str(exe_var)], check=True, capture_output=True)
        if subprocess.run([str(exe_var)], check=False).returncode != 41:
            errori.append("sonda locale 39+2 non termina 41")

    manifesti = [
        (VETTORI / "negativi", "DiagnosticaFunzioniFrontend"),
        (VETTORI_VARIABILI / "negativi", "DiagnosticaVariabiliFrontend"),
        (VETTORI_SELEZIONE / "negativi", "DiagnosticaSelezioneFrontend"),
        (VETTORI_CONTROLLO / "negativi", "DiagnosticaControlloFrontend"),
        (VETTORI_ITERAZIONE / "negativi", "DiagnosticaIterazioneFrontend"),
        (VETTORI_DATI / "negativi", "DiagnosticaDatiFrontend"),
        (VETTORI_AGGREGATI / "negativi", "DiagnosticaAggregatiFrontend"),
        (VETTORI_PASSAGGIO / "negativi", "DiagnosticaPassaggioAggregatiFrontend"),
        (VETTORI_MEMORIA / "negativi", "DiagnosticaMemoriaFrontend"),
        (VETTORI_PRESTITI / "negativi", "DiagnosticaPrestitiFrontend"),
        (VETTORI_DOPPIO_PRESTITO / "negativi", "DiagnosticaDoppioPrestitoFrontend"),
    ]
    quanti_negativi = 0
    for negativi, ingresso_diagnostica in manifesti:
        manifesto = leggi_manifesto(negativi / "manifesto.yml")
        quanti_negativi += len(manifesto)
        for file, atteso in manifesto.items():
            sorgente = (negativi / file).read_bytes()
            diag = bytes(
                interprete.call(ingresso_diagnostica, [list(sorgente), len(sorgente)])
            )
            if diag[:4] != b"TFD1" or len(diag) < 18:
                errori.append(f"{file}: diagnostica TFD1 assente")
                continue
            dim_codice = u16(diag, 4)
            if len(diag) != 6 + dim_codice + 12:
                errori.append(f"{file}: dimensione diagnostica incoerente")
                continue
            codice = diag[6:6 + dim_codice].decode("ascii")
            pos, riga, colonna = (
                u32(diag, 6 + dim_codice + x) for x in (0, 4, 8)
            )
            prefisso = sorgente[:pos].decode("utf-8")
            riga_attesa = prefisso.count("\n") + 1
            colonna_attesa = len(prefisso.rsplit("\n", 1)[-1]) + 1
            if codice != atteso or (riga, colonna) != (riga_attesa, colonna_attesa):
                errori.append(
                    f"{file}: {codice}@{riga}:{colonna}, "
                    f"atteso {atteso}@{riga_attesa}:{colonna_attesa}"
                )
    if errori:
        for errore in errori:
            print(f"FAIL {errore}", file=sys.stderr)
        return 1
    print(f"OK  frontend Seed: {len(positivi)} TALE-0 equivalenti all'oracolo")
    print(f"OK  backend Seed: {len(positivi)} TALO/Mach-O deterministici; eseguiti={eseguibili}")
    print("OK  sonde prodotto non costanti: 19 + 24 → 43; locale 39 + 2 → 41")
    print(f"OK  frontend Seed: {quanti_negativi} diagnostiche TFD1 con riga/colonna")
    print("verifica-frontend-funzioni-seed OK (prodotto Seed; PNT-0318…0328 Accettate)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

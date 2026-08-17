#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Verifica la catena Seed RIG1 (PNT-0366…0375 Bozze)."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "src" / "seed" / "talec-funzioni-frontend.seed"
BACKEND = ROOT / "src" / "seed" / "talec-funzioni.seed"
INTERPRETE = ROOT / "strumenti" / "seed-interprete.py"
SEMANTICA = ROOT / "strumenti" / "verifica-nucleo-semantico-tale.py"

SORGENTE_SEED = """funzione fibonacci(n: Intero) restituisce Intero.
restituisce se n uguale 0 allora 0 altrimenti successivo(n meno 1).
funzione successivo(n: Intero) restituisce Intero.
restituisce se n uguale 0 allora 1 altrimenti fibonacci(n meno 1) più successivo(n meno 1).
funzione somma(a: Intero, b: Intero) restituisce Intero.
restituisce a più b.
funzione principale() restituisce Intero.
restituisce somma(fibonacci(10), 0).
"""

SORGENTE_PRODOTTO = """funzione fattoriale(n: Intero) restituisce Intero.
restituisce se n uguale 0 allora 1 altrimenti n per fattoriale(n meno 1).
funzione principale() restituisce Intero.
restituisce fattoriale(5).
"""

SORGENTE_UNIONE = """funzione seleziona(n: Intero) restituisce Intero.
restituisce se n uguale 0 allora 41 altrimenti 1.
funzione principale() restituisce Intero.
restituisce seleziona(0) più seleziona(1).
"""


def carica(nome: str, percorso: Path):
    specifica = importlib.util.spec_from_file_location(nome, percorso)
    assert specifica and specifica.loader
    modulo = importlib.util.module_from_spec(specifica)
    sys.modules[nome] = modulo
    specifica.loader.exec_module(modulo)
    return modulo


def u16(dati: bytes, posizione: int) -> int:
    return int.from_bytes(dati[posizione:posizione + 2], "little")


def u32(dati: bytes, posizione: int) -> int:
    return int.from_bytes(dati[posizione:posizione + 4], "little")


def verifica_diagnostica(
    dati: bytes, stadio: int, categoria: int, codice: bytes, limite: int
) -> None:
    if dati[:6] != b"TRG1" + bytes((stadio, categoria)):
        raise AssertionError("intestazione diagnostica TRG1 errata")
    lunghezza = int.from_bytes(dati[6:8], "little")
    if lunghezza != len(codice) or dati[8:8 + lunghezza] != codice:
        raise AssertionError("codice diagnostico TRG1 errato")
    if len(dati) != 12 + lunghezza:
        raise AssertionError("dimensione diagnostica TRG1 errata")
    posizione = int.from_bytes(dati[-4:], "little")
    if posizione > limite:
        raise AssertionError("posizione diagnostica TRG1 fuori ingresso")


def prima_radice(t0z: bytes) -> int:
    p = 10
    nome_n = int.from_bytes(t0z[p + 6:p + 8], "little")
    q = p + 8 + nome_n
    arita = t0z[q]
    q += 1
    for _ in range(arita):
        parametro_n = int.from_bytes(t0z[q:q + 2], "little")
        q += 3 + parametro_n
    return q + 6


def struttura_rig1(rig1: bytes) -> tuple[list[int], list[int], int]:
    procedure: list[int] = []
    blocchi: list[int] = []
    prima_istruzione = 0
    p = 10
    for _ in range(int.from_bytes(rig1[4:6], "little")):
        procedure.append(p)
        fine = p + u32(rig1, p + 1)
        q = p + 5
        nome_n = int.from_bytes(rig1[q:q + 2], "little")
        q += 2 + nome_n
        arita = rig1[q + 1]
        blocchi_n = int.from_bytes(rig1[q + 4 + arita:q + 6 + arita], "little")
        q += 6 + arita
        for _ in range(blocchi_n):
            blocchi.append(q)
            nome_blocco_n = int.from_bytes(rig1[q + 5:q + 7], "little")
            if not prima_istruzione:
                prima_istruzione = q + 9 + nome_blocco_n
            q += u32(rig1, q + 1)
        if q != fine:
            raise AssertionError("fixture RIG1 non scandibile")
        p = fine
    return procedure, blocchi, prima_istruzione


def istruzioni_rig1(rig1: bytes, blocchi: list[int]) -> list[int]:
    risultato: list[int] = []
    for blocco in blocchi:
        nome_n = int.from_bytes(rig1[blocco + 5:blocco + 7], "little")
        quanti = int.from_bytes(
            rig1[blocco + 7 + nome_n:blocco + 9 + nome_n], "little"
        )
        p = blocco + 9 + nome_n
        for _ in range(quanti):
            risultato.append(p)
            codice = rig1[p]
            passi = {1: 5, 2: 6, 3: 8, 4: 8, 5: 8, 7: 3, 8: 7, 9: 3, 10: 8, 11: 5, 13: 8, 14: 7, 15: 7, 16: 7}
            if codice == 6:
                p += 7 + 2 * rig1[p + 6]
            elif codice == 12:
                p += 4 + 2 * rig1[p + 3]
            else:
                p += passi[codice]
    return risultato


def main() -> int:
    seed = carica("seed_rig1", INTERPRETE)
    semantica = carica("semantica_rig1", SEMANTICA)
    programma = seed.load_seed(SEED)
    posteriore = seed.load_seed(BACKEND)
    duplicati = set(programma.routines) & set(posteriore.routines)
    if duplicati:
        raise AssertionError(f"procedure Seed duplicate: {sorted(duplicati)}")
    programma.routines.update(posteriore.routines)
    interprete = seed.Interpreter(programma)

    sorgente = SORGENTE_SEED.encode("utf-8")
    esito = bytes(interprete.call("TalecFunzioniPureFrontend", [list(sorgente), len(sorgente)]))
    if len(esito) < 12 or u32(esito, 4) != 0:
        raise AssertionError("la parte anteriore Seed non produce il canone funzionale")
    storica = esito[12:]
    t0z = bytes(interprete.call("TalecTale0SemanticaDaT0", [list(storica), len(storica)]))
    ottenuta = bytes(interprete.call("TalecRIG1DaT0Z", [list(t0z), len(t0z)]))
    ripetuta = bytes(interprete.call("TalecRIG1DaT0Z", [list(t0z), len(t0z)]))
    incorporata = bytes(interprete.call("TalecRIG1Canone", []))

    procedure = semantica.tale.analizza(semantica.VETTORE.read_text(encoding="utf-8"))
    attesa = semantica.codifica_ri_binaria(semantica.abbassa_ri(procedure))
    if ottenuta != attesa or ripetuta != attesa or incorporata != attesa:
        raise AssertionError("RIG1 Seed diversa dalla codifica canonica dell'oracolo")
    documento = semantica.decodifica_ri_binaria(ottenuta)
    if semantica.esegui_ri(documento, "principale", ()) != 55:
        raise AssertionError("la RIG1 prodotta da Seed non calcola Fibonacci 55")
    codice_atteso, simboli_attesi = semantica.A64DaRI(documento).costruisci()
    talo_atteso = semantica.tale.crea_talo(codice_atteso, simboli_attesi)
    talo = bytes(interprete.call("TalecRIG1BackendDiagnostico", [list(ottenuta), len(ottenuta)]))
    if talo != talo_atteso:
        raise AssertionError("parte posteriore RIG1 Seed diversa dall'oracolo AArch64/TALO")
    macho_atteso = semantica.tale.crea_macho(codice_atteso)
    macho = bytes(interprete.call("TaleldRIG1TaloDiagnostico", [list(talo), len(talo)]))
    if macho != macho_atteso:
        raise AssertionError("collegatore Seed del TALO RIG1 diverso dall'oracolo Mach-O")

    sorgente_prodotto = SORGENTE_PRODOTTO.encode("utf-8")
    esito_prodotto = bytes(
        interprete.call(
            "TalecFunzioniPureFrontend",
            [list(sorgente_prodotto), len(sorgente_prodotto)],
        )
    )
    if len(esito_prodotto) < 12 or u32(esito_prodotto, 4) != 0:
        raise AssertionError("la parte anteriore Seed rifiuta il fattoriale")
    storica_prodotto = esito_prodotto[12:]
    t0z_prodotto = bytes(
        interprete.call(
            "TalecTale0SemanticaDaT0",
            [list(storica_prodotto), len(storica_prodotto)],
        )
    )
    rig1_prodotto = bytes(
        interprete.call(
            "TalecRIG1DaT0Z", [list(t0z_prodotto), len(t0z_prodotto)]
        )
    )
    procedure_prodotto = semantica.tale.analizza(
        semantica.VETTORE_PRODOTTO.read_text(encoding="utf-8")
    )
    rig1_prodotto_attesa = semantica.codifica_ri_binaria(
        semantica.abbassa_ri(procedure_prodotto)
    )
    if rig1_prodotto != rig1_prodotto_attesa:
        raise AssertionError("RIG1 Seed del fattoriale diversa dall'oracolo")
    documento_prodotto = semantica.decodifica_ri_binaria(rig1_prodotto)
    if semantica.esegui_ri(documento_prodotto, "principale", ()) != 120:
        raise AssertionError("la RIG1 Seed non calcola fattoriale(5) = 120")
    codice_prodotto, simboli_prodotto = semantica.A64DaRI(
        documento_prodotto
    ).costruisci()
    talo_prodotto_atteso = semantica.tale.crea_talo(
        codice_prodotto, simboli_prodotto
    )
    talo_prodotto = bytes(
        interprete.call(
            "TalecRIG1BackendDiagnostico",
            [list(rig1_prodotto), len(rig1_prodotto)],
        )
    )
    if talo_prodotto != talo_prodotto_atteso:
        raise AssertionError("TALO Seed del fattoriale diverso dall'oracolo")
    macho_prodotto = bytes(
        interprete.call(
            "TaleldRIG1TaloDiagnostico",
            [list(talo_prodotto), len(talo_prodotto)],
        )
    )
    if macho_prodotto != semantica.tale.crea_macho(codice_prodotto):
        raise AssertionError("Mach-O Seed del fattoriale diverso dall'oracolo")

    sorgente_unione = SORGENTE_UNIONE.encode("utf-8")
    esito_unione = bytes(interprete.call(
        "TalecFunzioniPureFrontend", [list(sorgente_unione), len(sorgente_unione)]
    ))
    if len(esito_unione) < 12 or u32(esito_unione, 4) != 0:
        raise AssertionError("la parte anteriore Seed rifiuta la selezione con unione")
    storica_unione = esito_unione[12:]
    t0z_unione = bytes(interprete.call(
        "TalecTale0SemanticaDaT0", [list(storica_unione), len(storica_unione)]
    ))
    rig1_unione = bytes(interprete.call(
        "TalecRIG1DaT0Z", [list(t0z_unione), len(t0z_unione)]
    ))
    procedure_unione = semantica.tale.analizza(SORGENTE_UNIONE)
    rig1_unione_attesa = semantica.codifica_ri_binaria(
        semantica.abbassa_ri(procedure_unione)
    )
    if rig1_unione != rig1_unione_attesa:
        raise AssertionError("RIG1 Seed dell'unione diversa dall'oracolo")
    documento_unione = semantica.decodifica_ri_binaria(rig1_unione)
    if semantica.esegui_ri(documento_unione, "principale", ()) != 42:
        raise AssertionError("la RIG1 Seed con parametro di blocco non calcola 42")
    codice_unione, simboli_unione = semantica.A64DaRI(documento_unione).costruisci()
    talo_unione_atteso = semantica.tale.crea_talo(codice_unione, simboli_unione)
    talo_unione = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico", [list(rig1_unione), len(rig1_unione)]
    ))
    if talo_unione != talo_unione_atteso:
        raise AssertionError("TALO Seed dell'unione diverso dall'oracolo")
    macho_unione = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico", [list(talo_unione), len(talo_unione)]
    ))
    if macho_unione != semantica.tale.crea_macho(codice_unione):
        raise AssertionError("Mach-O Seed dell'unione diverso dall'oracolo")

    sorgente_prodotto_centrale = semantica.VETTORE_PRODOTTO_SEED.read_bytes()
    esito_prodotto_centrale = bytes(interprete.call(
        "TalecDatiFrontend",
        [list(sorgente_prodotto_centrale), len(sorgente_prodotto_centrale)],
    ))
    if len(esito_prodotto_centrale) < 12 or u32(esito_prodotto_centrale, 4) != 0:
        raise AssertionError("la parte anteriore Seed rifiuta la coppia centrale")
    storica_prodotto_centrale = esito_prodotto_centrale[12:]
    t0z_prodotto_centrale = bytes(interprete.call(
        "TalecTale0SemanticaDaT0",
        [list(storica_prodotto_centrale), len(storica_prodotto_centrale)],
    ))
    rig1_prodotto_sorgente = bytes(interprete.call(
        "TalecRIG1DaT0Z",
        [list(t0z_prodotto_centrale), len(t0z_prodotto_centrale)],
    ))
    procedure_prodotto_sorgente = semantica.tale.analizza(
        sorgente_prodotto_centrale.decode("utf-8")
    )
    ri_prodotto_sorgente = semantica.abbassa_ri(procedure_prodotto_sorgente)
    rig1_prodotto_sorgente_attesa = semantica.codifica_ri_binaria(
        ri_prodotto_sorgente
    )
    if rig1_prodotto_sorgente != rig1_prodotto_sorgente_attesa:
        raise AssertionError("RIG1 Seed del prodotto centrale diversa dall'oracolo")
    if semantica.decodifica_ri_binaria(rig1_prodotto_sorgente) != ri_prodotto_sorgente:
        raise AssertionError("round-trip RIG1 della procedura centrale non canonico")
    if interprete.call(
        "ValidaRIG1Semantica",
        [list(rig1_prodotto_sorgente), len(rig1_prodotto_sorgente)],
    ) != 1:
        raise AssertionError("il validatore Seed rifiuta il prodotto derivato dal sorgente")
    codice_prodotto_sorgente, simboli_prodotto_sorgente = semantica.A64DaRI(
        ri_prodotto_sorgente
    ).costruisci()
    talo_prodotto_sorgente_atteso = semantica.tale.crea_talo(
        codice_prodotto_sorgente, simboli_prodotto_sorgente
    )
    talo_prodotto_sorgente = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_prodotto_sorgente), len(rig1_prodotto_sorgente)],
    ))
    if talo_prodotto_sorgente != talo_prodotto_sorgente_atteso:
        raise AssertionError("TALO Seed del prodotto sorgente diverso dall'oracolo")
    macho_prodotto_sorgente = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_prodotto_sorgente), len(talo_prodotto_sorgente)],
    ))
    if macho_prodotto_sorgente != semantica.tale.crea_macho(codice_prodotto_sorgente):
        raise AssertionError("Mach-O Seed del prodotto sorgente diverso dall'oracolo")

    sorgente_prodotto_nominato = semantica.VETTORE_PRODOTTO_NOMINATO.read_bytes()
    esito_prodotto_nominato = bytes(interprete.call(
        "TalecAggregatiFrontend",
        [list(sorgente_prodotto_nominato), len(sorgente_prodotto_nominato)],
    ))
    if len(esito_prodotto_nominato) < 12 or u32(esito_prodotto_nominato, 4) != 0:
        raise AssertionError("la parte anteriore Seed rifiuta il prodotto nominato")
    storica_prodotto_nominato = esito_prodotto_nominato[12:]
    t0z_prodotto_nominato = bytes(interprete.call(
        "TalecTale0SemanticaDaT0",
        [list(storica_prodotto_nominato), len(storica_prodotto_nominato)],
    ))
    rig1_prodotto_nominato = bytes(interprete.call(
        "TalecRIG1DaT0Z",
        [list(t0z_prodotto_nominato), len(t0z_prodotto_nominato)],
    ))
    procedure_prodotto_nominato = semantica.tale.analizza(
        sorgente_prodotto_nominato.decode("utf-8")
    )
    ri_prodotto_nominato = semantica.abbassa_ri(procedure_prodotto_nominato)
    rig1_prodotto_nominato_attesa = semantica.codifica_ri_binaria(
        ri_prodotto_nominato
    )
    if rig1_prodotto_nominato != rig1_prodotto_nominato_attesa:
        raise AssertionError("RIG1 Seed del prodotto nominato diversa dall'oracolo")
    if interprete.call(
        "ValidaRIG1Semantica",
        [list(rig1_prodotto_nominato), len(rig1_prodotto_nominato)],
    ) != 1:
        raise AssertionError("il validatore Seed rifiuta il prodotto nominato")
    codice_prodotto_nominato, simboli_prodotto_nominato = semantica.A64DaRI(
        ri_prodotto_nominato
    ).costruisci()
    talo_prodotto_nominato_atteso = semantica.tale.crea_talo(
        codice_prodotto_nominato, simboli_prodotto_nominato
    )
    talo_prodotto_nominato = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_prodotto_nominato), len(rig1_prodotto_nominato)],
    ))
    if talo_prodotto_nominato != talo_prodotto_nominato_atteso:
        raise AssertionError("TALO Seed del prodotto nominato diverso dall'oracolo")
    macho_prodotto_nominato = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_prodotto_nominato), len(talo_prodotto_nominato)],
    ))
    if macho_prodotto_nominato != semantica.tale.crea_macho(codice_prodotto_nominato):
        raise AssertionError("Mach-O Seed del prodotto nominato diverso dall'oracolo")

    sorgente_prodotto_riusato = semantica.VETTORE_PRODOTTO_RIUSATO.read_bytes()
    esito_prodotto_riusato = bytes(interprete.call(
        "TalecAggregatiFrontend",
        [list(sorgente_prodotto_riusato), len(sorgente_prodotto_riusato)],
    ))
    if len(esito_prodotto_riusato) < 12 or u32(esito_prodotto_riusato, 4) != 0:
        raise AssertionError("la parte anteriore Seed rifiuta il prodotto riusato")
    storica_prodotto_riusato = esito_prodotto_riusato[12:]
    t0z_prodotto_riusato = bytes(interprete.call(
        "TalecTale0SemanticaDaT0",
        [list(storica_prodotto_riusato), len(storica_prodotto_riusato)],
    ))
    esito_prodotto_riusato_diretto = bytes(interprete.call(
        "TalecProdottoRiusatoDirettoFrontend",
        [list(sorgente_prodotto_riusato), len(sorgente_prodotto_riusato)],
    ))
    if len(esito_prodotto_riusato_diretto) < 12 or u32(esito_prodotto_riusato_diretto, 4) != 0:
        raise AssertionError("la parte anteriore Seed diretta rifiuta il prodotto riusato")
    t0z_prodotto_riusato_diretto = esito_prodotto_riusato_diretto[12:]
    if t0z_prodotto_riusato_diretto != t0z_prodotto_riusato:
        raise AssertionError("T0Z1 diretta del prodotto riusato diversa dalla migrazione")
    rig1_prodotto_riusato = bytes(interprete.call(
        "TalecRIG1DaT0Z",
        [list(t0z_prodotto_riusato_diretto), len(t0z_prodotto_riusato_diretto)],
    ))
    rig1_prodotto_riusato_canone = bytes(interprete.call(
        "TalecRIG1ProdottoRiusatoCanone", []
    ))
    procedure_prodotto_riusato = semantica.tale.analizza(
        sorgente_prodotto_riusato.decode("utf-8")
    )
    ri_prodotto_riusato = semantica.abbassa_ri(procedure_prodotto_riusato)
    rig1_prodotto_riusato_attesa = semantica.codifica_ri_binaria(
        ri_prodotto_riusato
    )
    if (
        rig1_prodotto_riusato != rig1_prodotto_riusato_attesa
        or rig1_prodotto_riusato_canone != rig1_prodotto_riusato_attesa
    ):
        raise AssertionError("RIG1 Seed del prodotto riusato diversa dall'oracolo")
    if interprete.call(
        "ValidaRIG1Semantica",
        [list(rig1_prodotto_riusato), len(rig1_prodotto_riusato)],
    ) != 1:
        raise AssertionError("il validatore Seed rifiuta il prodotto riusato")
    codice_prodotto_riusato, simboli_prodotto_riusato = semantica.A64DaRI(
        ri_prodotto_riusato
    ).costruisci()
    talo_prodotto_riusato_atteso = semantica.tale.crea_talo(
        codice_prodotto_riusato, simboli_prodotto_riusato
    )
    talo_prodotto_riusato = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_prodotto_riusato), len(rig1_prodotto_riusato)],
    ))
    if talo_prodotto_riusato != talo_prodotto_riusato_atteso:
        raise AssertionError("TALO Seed del prodotto riusato diverso dall'oracolo")
    macho_prodotto_riusato = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_prodotto_riusato), len(talo_prodotto_riusato)],
    ))
    if macho_prodotto_riusato != semantica.tale.crea_macho(codice_prodotto_riusato):
        raise AssertionError("Mach-O Seed del prodotto riusato diverso dall'oracolo")

    ri_coppia = semantica.json.loads(
        semantica.VETTORE_COPPIA_RI.read_text(encoding="utf-8")
    )
    rig1_coppia = semantica.codifica_ri_binaria(ri_coppia)
    if interprete.call("ValidaRIG1Semantica", [list(rig1_coppia), len(rig1_coppia)]) != 1:
        raise AssertionError("il validatore Seed rifiuta il prodotto binario")
    if semantica.esegui_ri(ri_coppia, "principale", ()) != 42:
        raise AssertionError("la RIG1 del prodotto binario non calcola 42")
    codice_coppia, simboli_coppia = semantica.A64DaRI(ri_coppia).costruisci()
    talo_coppia_atteso = semantica.tale.crea_talo(codice_coppia, simboli_coppia)
    talo_coppia = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico", [list(rig1_coppia), len(rig1_coppia)]
    ))
    if talo_coppia != talo_coppia_atteso:
        raise AssertionError("TALO Seed del prodotto binario diverso dall'oracolo")
    macho_coppia = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico", [list(talo_coppia), len(talo_coppia)]
    ))
    if macho_coppia != semantica.tale.crea_macho(codice_coppia):
        raise AssertionError("Mach-O Seed del prodotto binario diverso dall'oracolo")

    ri_somma = semantica.json.loads(
        semantica.VETTORE_SOMMA_RI.read_text(encoding="utf-8")
    )
    rig1_somma = semantica.codifica_ri_binaria(ri_somma)
    if interprete.call("ValidaRIG1Semantica", [list(rig1_somma), len(rig1_somma)]) != 1:
        raise AssertionError("il validatore Seed rifiuta la somma binaria")
    if semantica.esegui_ri(ri_somma, "principale", ()) != 42:
        raise AssertionError("la RIG1 della somma binaria non calcola 42")
    codice_somma, simboli_somma = semantica.A64DaRI(ri_somma).costruisci()
    talo_somma_atteso = semantica.tale.crea_talo(codice_somma, simboli_somma)
    talo_somma = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico", [list(rig1_somma), len(rig1_somma)]
    ))
    if talo_somma != talo_somma_atteso:
        raise AssertionError("TALO Seed della somma binaria diverso dall'oracolo")
    macho_somma = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico", [list(talo_somma), len(talo_somma)]
    ))
    if macho_somma != semantica.tale.crea_macho(codice_somma):
        raise AssertionError("Mach-O Seed della somma binaria diverso dall'oracolo")

    casi_talo: list[bytes] = []
    mutato = bytearray(talo); mutato[0] = ord("X"); casi_talo.append(bytes(mutato))
    casi_talo.append(talo[:-1])
    mutato = bytearray(talo); mutato[16:24] = (len(talo) + 1).to_bytes(8, "little"); casi_talo.append(bytes(mutato))
    mutato = bytearray(talo); mutato[24] ^= 1; casi_talo.append(bytes(mutato))
    mutato = bytearray(talo); mutato[48:56] = (int.from_bytes(talo[48:56], "little") + 1).to_bytes(8, "little"); casi_talo.append(bytes(mutato))
    for indice, caso in enumerate(casi_talo):
        if interprete.call("TaleldRIG1Talo", [list(caso), len(caso)]) != []:
            raise AssertionError(f"TALO ostile {indice} raggiunge l'emissione Mach-O")
        diagnostica = bytes(
            interprete.call("TaleldRIG1TaloDiagnostico", [list(caso), len(caso)])
        )
        verifica_diagnostica(
            diagnostica,
            2,
            1,
            b"TALE-E-TALELD-TALO-FORMATO-001",
            len(caso),
        )

    casi = []
    mutato = bytearray(t0z); mutato[0] = ord("X"); casi.append(bytes(mutato))
    casi.append(t0z[:-1])
    mutato = bytearray(t0z); mutato[6:10] = (len(t0z) + 1).to_bytes(4, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z); mutato[15] = 3; casi.append(bytes(mutato))
    mutato = bytearray(t0z); mutato[prima_radice(t0z)] = 99; casi.append(bytes(mutato))
    for indice, caso in enumerate(casi):
        if interprete.call("TalecRIG1DaT0Z", [list(caso), len(caso)]) != []:
            raise AssertionError(f"T0Z1 ostile {indice} accettata dall'abbassatore RIG1")

    procedure_rig, blocchi_rig, istruzione = struttura_rig1(ottenuta)
    casi_rig: list[bytes] = []
    mutato = bytearray(ottenuta); mutato[0] = ord("X"); casi_rig.append(bytes(mutato))
    casi_rig.append(ottenuta[:-1])
    mutato = bytearray(ottenuta); mutato[6:10] = (len(ottenuta) + 1).to_bytes(4, "little"); casi_rig.append(bytes(mutato))
    mutato = bytearray(ottenuta); mutato[procedure_rig[0]] = 2; casi_rig.append(bytes(mutato))
    categoria_prima = procedure_rig[0] + 7 + u16(ottenuta, procedure_rig[0] + 5)
    mutato = bytearray(ottenuta); mutato[categoria_prima] = 3; casi_rig.append(bytes(mutato))
    mutato = bytearray(ottenuta); mutato[blocchi_rig[0]] = 1; casi_rig.append(bytes(mutato))
    mutato = bytearray(ottenuta); mutato[istruzione] = 99; casi_rig.append(bytes(mutato))
    mutato = bytearray(ottenuta); mutato[istruzione] = 11; casi_rig.append(bytes(mutato))
    mutato = bytearray(ottenuta); mutato[istruzione + 1:istruzione + 3] = (1).to_bytes(2, "little"); casi_rig.append(bytes(mutato))
    mutato = bytearray(ottenuta); mutato[istruzione + 3] = 2; casi_rig.append(bytes(mutato))
    mutato = bytearray(ottenuta); mutato[istruzione + 15:istruzione + 17] = (99).to_bytes(2, "little"); casi_rig.append(bytes(mutato))
    mutato = bytearray(ottenuta); mutato[istruzione - 2:istruzione] = (3).to_bytes(2, "little"); casi_rig.append(bytes(mutato))
    mutato = bytearray(ottenuta); mutato[istruzione + 22:istruzione + 24] = (9).to_bytes(2, "little"); casi_rig.append(bytes(mutato))
    ultimo_nome = procedure_rig[-1] + 7
    mutato = bytearray(ottenuta); mutato[ultimo_nome] = ord("x"); casi_rig.append(bytes(mutato))
    for indice, caso in enumerate(casi_rig):
        if interprete.call("ValidaRIG1Strutturale", [list(caso), len(caso)]) != 0:
            raise AssertionError(f"RIG1 ostile {indice} accettata dal validatore Seed")
        if interprete.call("TalecRIG1Backend", [list(caso), len(caso)]) != []:
            raise AssertionError(f"RIG1 strutturalmente ostile {indice} raggiunge il backend")
        diagnostica = bytes(
            interprete.call("TalecRIG1BackendDiagnostico", [list(caso), len(caso)])
        )
        verifica_diagnostica(
            diagnostica,
            1,
            1,
            b"TALE-E-TALEC-RIG1-FORMATO-001",
            len(caso),
        )
    if interprete.call("ValidaRIG1Strutturale", [list(ottenuta), len(ottenuta)]) != 1:
        raise AssertionError("RIG1 canonica rifiutata dal validatore Seed")

    posizioni_istruzioni = istruzioni_rig1(ottenuta, blocchi_rig)
    prima_chiamata = next(p for p in posizioni_istruzioni if ottenuta[p] == 6)
    primo_salto = next(p for p in posizioni_istruzioni if ottenuta[p] == 8)
    prima_costante = next(p for p in posizioni_istruzioni if ottenuta[p] == 2)
    casi_semantici: list[bytes] = []
    mutato = bytearray(ottenuta)
    mutato[procedure_rig[1] + 7:procedure_rig[1] + 17] = ottenuta[
        procedure_rig[-1] + 7:procedure_rig[-1] + 17
    ]
    casi_semantici.append(bytes(mutato))
    mutato = bytearray(ottenuta); mutato[prima_chiamata + 4:prima_chiamata + 6] = (2).to_bytes(2, "little"); casi_semantici.append(bytes(mutato))
    mutato = bytearray(ottenuta); mutato[primo_salto + 3:primo_salto + 7] = (2).to_bytes(2, "little") * 2; casi_semantici.append(bytes(mutato))
    mutato = bytearray(ottenuta); mutato[prima_costante + 4:prima_costante + 6] = (1).to_bytes(2, "little"); casi_semantici.append(bytes(mutato))
    _, blocchi_somma_semantica, _ = struttura_rig1(rig1_somma)
    terminale_somma = next(p for p in istruzioni_rig1(rig1_somma, blocchi_somma_semantica) if rig1_somma[p] == 16)
    mutato = bytearray(rig1_somma); mutato[terminale_somma + 5:terminale_somma + 7] = mutato[terminale_somma + 3:terminale_somma + 5]; casi_semantici.append(bytes(mutato))
    for indice, caso in enumerate(casi_semantici):
        if interprete.call("ValidaRIG1Strutturale", [list(caso), len(caso)]) != 1:
            raise AssertionError(f"caso semantico {indice} respinto prematuramente")
        if interprete.call("ValidaRIG1Semantica", [list(caso), len(caso)]) != 0:
            raise AssertionError(f"RIG1 semanticamente ostile {indice} accettata")
        if interprete.call("TalecRIG1Backend", [list(caso), len(caso)]) != []:
            raise AssertionError(f"RIG1 semanticamente ostile {indice} raggiunge il backend")
        diagnostica = bytes(
            interprete.call("TalecRIG1BackendDiagnostico", [list(caso), len(caso)])
        )
        verifica_diagnostica(
            diagnostica,
            1,
            2,
            b"TALE-E-TALEC-RIG1-SEMANTICA-001",
            len(caso),
        )
    _, blocchi_unione, _ = struttura_rig1(rig1_unione)
    posizioni_unione = istruzioni_rig1(rig1_unione, blocchi_unione)
    primo_arco_parametrico = next(p for p in posizioni_unione if rig1_unione[p] == 12)
    unione_ostile = bytearray(rig1_unione)
    unione_ostile[primo_arco_parametrico + 1:primo_arco_parametrico + 3] = (1).to_bytes(2, "little")
    if interprete.call("ValidaRIG1Strutturale", [list(unione_ostile), len(unione_ostile)]) != 1:
        raise AssertionError("arco parametrico ostile respinto prima della semantica")
    if interprete.call("ValidaRIG1Semantica", [list(unione_ostile), len(unione_ostile)]) != 0:
        raise AssertionError("arco parametrico verso blocco senza firma accettato")
    if interprete.call("ValidaRIG1Semantica", [list(ottenuta), len(ottenuta)]) != 1:
        raise AssertionError("RIG1 canonica rifiutata dal validatore semantico Seed")
    _, blocchi_coppia, _ = struttura_rig1(rig1_coppia)
    posizioni_coppia = istruzioni_rig1(rig1_coppia, blocchi_coppia)
    prima_proiezione = next(p for p in posizioni_coppia if rig1_coppia[p] == 14)
    prodotto_ostile = bytearray(rig1_coppia)
    prodotto_ostile[prima_proiezione + 6] = 2
    if interprete.call("ValidaRIG1Strutturale", [list(prodotto_ostile), len(prodotto_ostile)]) != 0:
        raise AssertionError("indice di prodotto fuori dominio accettato")
    _, blocchi_somma, _ = struttura_rig1(rig1_somma)
    posizioni_somma = istruzioni_rig1(rig1_somma, blocchi_somma)
    prima_iniezione = next(p for p in posizioni_somma if rig1_somma[p] == 15)
    somma_ostile = bytearray(rig1_somma)
    somma_ostile[prima_iniezione + 4] = 2
    if interprete.call("ValidaRIG1Strutturale", [list(somma_ostile), len(somma_ostile)]) != 0:
        raise AssertionError("discriminante di somma fuori dominio accettato")

    casi_risorse: list[bytes] = []
    troppi_valori = semantica.json.loads(semantica.json.dumps(documento))
    istruzioni = troppi_valori["procedure"][-1]["blocchi"][0]["istruzioni"]
    terminale = istruzioni.pop()
    for valore in range(4, 17):
        istruzioni.append(
            {"operazione": "costante", "destinazione": f"%{valore}", "tipo": "Intero", "valore": valore}
        )
    istruzioni.append(terminale)
    casi_risorse.append(semantica.codifica_ri_binaria(troppi_valori))
    prodotto_troppo_esteso = semantica.json.loads(semantica.json.dumps(ri_coppia))
    istruzioni_prodotto = prodotto_troppo_esteso["procedure"][0]["blocchi"][0]["istruzioni"]
    terminale_prodotto = istruzioni_prodotto.pop()
    istruzioni_prodotto.extend((
        {"operazione": "costante", "destinazione": "%6", "tipo": "Intero", "valore": 1},
        {"operazione": "costante", "destinazione": "%7", "tipo": "Intero", "valore": 1},
    ))
    istruzioni_prodotto.append(terminale_prodotto)
    casi_risorse.append(semantica.codifica_ri_binaria(prodotto_troppo_esteso))
    nome_riservato = semantica.json.loads(semantica.json.dumps(documento))
    nome_riservato["procedure"][2]["nome"] = "_inizio"
    for procedura in nome_riservato["procedure"]:
        for blocco in procedura["blocchi"]:
            for istruzione in blocco["istruzioni"]:
                if istruzione.get("procedura") == "somma":
                    istruzione["procedura"] = "_inizio"
    casi_risorse.append(semantica.codifica_ri_binaria(nome_riservato))
    nome_nullo = semantica.json.loads(semantica.json.dumps(documento))
    nome_nullo["procedure"][2]["nome"] = "somma\u0000"
    for procedura in nome_nullo["procedure"]:
        for blocco in procedura["blocchi"]:
            for istruzione in blocco["istruzioni"]:
                if istruzione.get("procedura") == "somma":
                    istruzione["procedura"] = "somma\u0000"
    casi_risorse.append(semantica.codifica_ri_binaria(nome_nullo))
    for indice, caso in enumerate(casi_risorse):
        if interprete.call("ValidaRIG1Semantica", [list(caso), len(caso)]) != 1:
            raise AssertionError(f"caso risorsa {indice} non è semanticamente RIG1")
        if interprete.call("TalecRIG1Backend", [list(caso), len(caso)]) != []:
            raise AssertionError(f"limite di risorsa RIG1 {indice} non applicato")
        diagnostica = bytes(
            interprete.call("TalecRIG1BackendDiagnostico", [list(caso), len(caso)])
        )
        verifica_diagnostica(
            diagnostica,
            1,
            3,
            b"TALE-E-TALEC-RIG1-RISORSE-001",
            len(caso),
        )

    print(f"OK  prodotto Seed T0Z1 → RIG1: {len(ottenuta)} byte identici all'oracolo")
    print("OK  round-trip RI, Fibonacci 55 e determinismo byte per byte")
    print(
        f"OK  prodotto Seed: fattoriale(5) → 120, RIG1 {len(rig1_prodotto)} byte, "
        f"TALO {len(talo_prodotto)} byte con MUL reale"
    )
    print(
        f"OK  valori fra blocchi Seed: uscita 42, RIG1 {len(rig1_unione)} byte, "
        f"TALO {len(talo_unione)} byte con unione esplicita"
    )
    print(
        f"OK  prodotto binario Seed: uscita 42, RIG1 {len(rig1_coppia)} byte, "
        f"TALO {len(talo_coppia)} byte con due proiezioni"
    )
    print(
        f"OK  parte anteriore Seed: coppia TALE → T0D1 {len(storica_prodotto_centrale)} byte "
        f"→ T0Z1 {len(t0z_prodotto_centrale)} byte → RIG1 {len(rig1_prodotto_sorgente)} byte"
    )
    print(
        f"OK  prodotto centrale Seed: TALO {len(talo_prodotto_sorgente)} byte "
        "e Mach-O byte-identici all'oracolo"
    )
    print(
        f"OK  prodotto nominato Seed: T0A1 {len(storica_prodotto_nominato)} byte "
        f"→ T0Z1 {len(t0z_prodotto_nominato)} byte → RIG1 {len(rig1_prodotto_nominato)} byte "
        f"→ TALO {len(talo_prodotto_nominato)} byte"
    )
    print(
        f"OK  prodotto riusato Seed: TALE → T0Z1 diretta {len(t0z_prodotto_riusato_diretto)} byte "
        f"(equivalente a T0A1 {len(storica_prodotto_riusato)} byte migrata) → RIG1 {len(rig1_prodotto_riusato)} byte "
        f"→ TALO {len(talo_prodotto_riusato)} byte con una costruzione e due proiezioni"
    )
    print(
        f"OK  somma binaria Seed: uscita 42, RIG1 {len(rig1_somma)} byte, "
        f"TALO {len(talo_somma)} byte con analisi totale"
    )
    print(f"OK  {len(casi)} ingressi T0Z1 ostili rifiutati")
    print(f"OK  validatore Seed: RIG1 canonica accettata e {len(casi_rig)} corruzioni rifiutate")
    print(f"OK  semantica RIG1: {len(casi_semantici) + 1} casi ostili rifiutati, incluse unione e somma incompatibili")
    print(
        f"OK  parte posteriore Seed: AArch64/TALO byte-identico ({len(talo)} byte), "
        f"{len(casi_risorse)} limiti di risorsa applicati"
    )
    print(
        f"OK  collegatore Seed separato: Mach-O pre-firma byte-identico "
        f"({len(macho)} byte), {len(casi_talo)} TALO ostili diagnosticati TRG1"
    )
    print("OK  diagnostica TRG1: forma, semantica e risorse RIG1 classificate e posizionate")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

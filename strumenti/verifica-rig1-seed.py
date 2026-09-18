#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Verifica la catena Seed RIG1 (PNT-0366…0426 Bozze)."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "src" / "seed" / "talec-funzioni-frontend.seed"
BACKEND = ROOT / "src" / "seed" / "talec-funzioni.seed"
INTERPRETE = ROOT / "strumenti" / "seed-interprete.py"
SEMANTICA = ROOT / "strumenti" / "verifica-nucleo-semantico-tale.py"
TALE0_SEMANTICA = ROOT / "strumenti" / "verifica-tale0-semantica-seed.py"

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


def verifica_ambiente_locale_parametrico(interprete) -> None:
    """Prova che parametri e locali usino ambienti distinti nella trasformazione."""
    parametro = bytes((11, 1, 1, 0))
    locale = bytes((19, 1, 2, 0))
    somma = (
        bytes((13, 1, 1, 2))
        + len(locale).to_bytes(4, "little")
        + locale
        + len(parametro).to_bytes(4, "little")
        + parametro
    )
    legame = (
        bytes((18, 1, 1, 0))
        + len(parametro).to_bytes(4, "little")
        + parametro
        + len(somma).to_bytes(4, "little")
        + somma
    )
    risultato = bytes(
        interprete.call(
            "AbbassaEspressioneRIG0",
            [list(legame), len(legame), 0, len(legame), 1, 0, 0, 0, [0, 0]],
        )
    )
    codice_atteso = bytes((1, 0, 0, 1, 0, 3, 1, 0, 1, 0, 0, 0, 0))
    if u32(risultato, 4) != 0:
        raise AssertionError("il legame parametrico interno viene rifiutato")
    if (
        u16(risultato, 8) != 2
        or u16(risultato, 10) != 1
        or u16(risultato, 12) != 1
        or u16(risultato, 14) != 0
        or u16(risultato, 16) != 2
        or u32(risultato, 18) != len(codice_atteso)
        or risultato[22:22 + len(codice_atteso)] != codice_atteso
        or risultato[22 + len(codice_atteso):] != b"\x00\x00"
    ):
        raise AssertionError(
            "cache parametro, ambiente locale o ripristino lessicale incoerenti"
        )
    locale_fuori_ambito = bytes(
        interprete.call(
            "AbbassaEspressioneRIG0",
            [list(locale), len(locale), 0, len(locale), 1, 0, 0, 0, [0, 0]],
        )
    )
    if u32(locale_fuori_ambito, 4) == 0:
        raise AssertionError("un riferimento locale fuori ambito viene accettato")
    indice_non_contiguo = bytearray(legame)
    indice_non_contiguo[3] = 1
    risultato_non_contiguo = bytes(
        interprete.call(
            "AbbassaEspressioneRIG0",
            [
                list(indice_non_contiguo),
                len(indice_non_contiguo),
                0,
                len(indice_non_contiguo),
                1,
                0,
                0,
                0,
                [0, 0],
            ],
        )
    )
    if u32(risultato_non_contiguo, 4) == 0:
        raise AssertionError("un indice locale non contiguo viene accettato")


def main() -> int:
    seed = carica("seed_rig1", INTERPRETE)
    semantica = carica("semantica_rig1", SEMANTICA)
    tale0_semantica = carica("tale0_semantica_rig1", TALE0_SEMANTICA)
    programma = seed.load_seed(SEED)
    posteriore = seed.load_seed(BACKEND)
    duplicati = set(programma.routines) & set(posteriore.routines)
    if duplicati:
        raise AssertionError(f"procedure Seed duplicate: {sorted(duplicati)}")
    programma.routines.update(posteriore.routines)
    interprete = seed.Interpreter(programma)
    verifica_ambiente_locale_parametrico(interprete)

    sorgente = SORGENTE_SEED.encode("utf-8")
    esito = bytes(interprete.call("TalecFunzioniPureFrontend", [list(sorgente), len(sorgente)]))
    if len(esito) < 12 or u32(esito, 4) != 0:
        raise AssertionError("la parte anteriore Seed non produce il riferimento funzionale")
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
    esito_prodotto_centrale_diretto = bytes(interprete.call(
        "TalecProdottoIncorporatoDirettoFrontend",
        [list(sorgente_prodotto_centrale), len(sorgente_prodotto_centrale)],
    ))
    if len(esito_prodotto_centrale_diretto) < 12 or u32(esito_prodotto_centrale_diretto, 4) != 0:
        raise AssertionError("la parte anteriore Seed diretta rifiuta la coppia incorporata")
    t0z_prodotto_centrale_diretto = esito_prodotto_centrale_diretto[12:]
    if t0z_prodotto_centrale_diretto != t0z_prodotto_centrale:
        raise AssertionError("T0Z1 diretta della coppia incorporata diversa dalla migrazione")
    rig1_prodotto_sorgente = bytes(interprete.call(
        "TalecRIG1DaT0Z",
        [list(t0z_prodotto_centrale_diretto), len(t0z_prodotto_centrale_diretto)],
    ))
    rig1_prodotto_sorgente_canone = bytes(interprete.call(
        "TalecRIG1ProdottoCentraleCanone", []
    ))
    procedure_prodotto_sorgente = semantica.tale.analizza(
        sorgente_prodotto_centrale.decode("utf-8")
    )
    ri_prodotto_sorgente = semantica.abbassa_ri(procedure_prodotto_sorgente)
    rig1_prodotto_sorgente_attesa = semantica.codifica_ri_binaria(
        ri_prodotto_sorgente
    )
    if (
        rig1_prodotto_sorgente != rig1_prodotto_sorgente_attesa
        or rig1_prodotto_sorgente_canone != rig1_prodotto_sorgente_attesa
    ):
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
    esito_prodotto_nominato_diretto = bytes(interprete.call(
        "TalecProdottoNominatoDirettoFrontend",
        [list(sorgente_prodotto_nominato), len(sorgente_prodotto_nominato)],
    ))
    if len(esito_prodotto_nominato_diretto) < 12 or u32(esito_prodotto_nominato_diretto, 4) != 0:
        raise AssertionError("la parte anteriore Seed diretta rifiuta il prodotto nominato")
    t0z_prodotto_nominato_diretto = esito_prodotto_nominato_diretto[12:]
    if t0z_prodotto_nominato_diretto != t0z_prodotto_nominato:
        raise AssertionError("T0Z1 diretta del prodotto nominato diversa dalla migrazione")
    rig1_prodotto_nominato = bytes(interprete.call(
        "TalecRIG1DaT0Z",
        [list(t0z_prodotto_nominato_diretto), len(t0z_prodotto_nominato_diretto)],
    ))
    rig1_prodotto_nominato_canone = bytes(interprete.call(
        "TalecRIG1ProdottoNominatoCanone", []
    ))
    procedure_prodotto_nominato = semantica.tale.analizza(
        sorgente_prodotto_nominato.decode("utf-8")
    )
    ri_prodotto_nominato = semantica.abbassa_ri(procedure_prodotto_nominato)
    rig1_prodotto_nominato_attesa = semantica.codifica_ri_binaria(
        ri_prodotto_nominato
    )
    if (
        rig1_prodotto_nominato != rig1_prodotto_nominato_attesa
        or rig1_prodotto_nominato_canone != rig1_prodotto_nominato_attesa
    ):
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

    sorgente_prodotto_calcolato = semantica.VETTORE_PRODOTTO_CALCOLATO.read_bytes()
    esito_prodotto_calcolato = bytes(interprete.call(
        "TalecProdottoCalcolatoDirettoFrontend",
        [list(sorgente_prodotto_calcolato), len(sorgente_prodotto_calcolato)],
    ))
    if len(esito_prodotto_calcolato) < 12 or u32(esito_prodotto_calcolato, 4) != 0:
        raise AssertionError("la parte anteriore Seed rifiuta il prodotto calcolato")
    t0z_prodotto_calcolato = esito_prodotto_calcolato[12:]
    rig1_prodotto_calcolato = bytes(interprete.call(
        "TalecRIG1DaT0Z",
        [list(t0z_prodotto_calcolato), len(t0z_prodotto_calcolato)],
    ))
    rig1_prodotto_calcolato_canone = bytes(interprete.call(
        "TalecRIG1ProdottoCalcolatoCanone", []
    ))
    procedure_prodotto_calcolato = semantica.tale.analizza(
        sorgente_prodotto_calcolato.decode("utf-8")
    )
    ri_prodotto_calcolato = semantica.abbassa_ri(procedure_prodotto_calcolato)
    rig1_prodotto_calcolato_attesa = semantica.codifica_ri_binaria(
        ri_prodotto_calcolato
    )
    if (
        rig1_prodotto_calcolato != rig1_prodotto_calcolato_attesa
        or rig1_prodotto_calcolato_canone != rig1_prodotto_calcolato_attesa
    ):
        raise AssertionError("RIG1 Seed del prodotto calcolato diversa dall'oracolo")
    if interprete.call(
        "ValidaRIG1Semantica",
        [list(rig1_prodotto_calcolato), len(rig1_prodotto_calcolato)],
    ) != 1:
        raise AssertionError("il validatore Seed rifiuta il prodotto calcolato")
    codice_prodotto_calcolato, simboli_prodotto_calcolato = semantica.A64DaRI(
        ri_prodotto_calcolato
    ).costruisci()
    talo_prodotto_calcolato_atteso = semantica.tale.crea_talo(
        codice_prodotto_calcolato, simboli_prodotto_calcolato
    )
    talo_prodotto_calcolato = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_prodotto_calcolato), len(rig1_prodotto_calcolato)],
    ))
    if talo_prodotto_calcolato != talo_prodotto_calcolato_atteso:
        raise AssertionError("TALO Seed del prodotto calcolato diverso dall'oracolo")
    macho_prodotto_calcolato = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_prodotto_calcolato), len(talo_prodotto_calcolato)],
    ))
    if macho_prodotto_calcolato != semantica.tale.crea_macho(codice_prodotto_calcolato):
        raise AssertionError("Mach-O Seed del prodotto calcolato diverso dall'oracolo")

    sorgente_prodotto_con_legame = semantica.VETTORE_PRODOTTO_CON_LEGAME.read_bytes()
    esito_prodotto_con_legame = bytes(interprete.call(
        "TalecProdottoConLegameDirettoFrontend",
        [list(sorgente_prodotto_con_legame), len(sorgente_prodotto_con_legame)],
    ))
    if len(esito_prodotto_con_legame) < 12 or u32(esito_prodotto_con_legame, 4) != 0:
        raise AssertionError("la parte anteriore Seed rifiuta il prodotto con legame")
    t0z_prodotto_con_legame = esito_prodotto_con_legame[12:]
    rig1_prodotto_con_legame = bytes(interprete.call(
        "TalecRIG1DaT0Z",
        [list(t0z_prodotto_con_legame), len(t0z_prodotto_con_legame)],
    ))
    rig1_prodotto_con_legame_canone = bytes(interprete.call(
        "TalecRIG1ProdottoConLegameCanone", []
    ))
    procedure_prodotto_con_legame = semantica.tale.analizza(
        sorgente_prodotto_con_legame.decode("utf-8")
    )
    ri_prodotto_con_legame = semantica.abbassa_ri(procedure_prodotto_con_legame)
    rig1_prodotto_con_legame_attesa = semantica.codifica_ri_binaria(
        ri_prodotto_con_legame
    )
    if (
        rig1_prodotto_con_legame != rig1_prodotto_con_legame_attesa
        or rig1_prodotto_con_legame_canone != rig1_prodotto_con_legame_attesa
    ):
        raise AssertionError("RIG1 Seed del prodotto con legame diversa dall'oracolo")
    if interprete.call(
        "ValidaRIG1Semantica",
        [list(rig1_prodotto_con_legame), len(rig1_prodotto_con_legame)],
    ) != 1:
        raise AssertionError("il validatore Seed rifiuta il prodotto con legame")
    codice_prodotto_con_legame, simboli_prodotto_con_legame = semantica.A64DaRI(
        ri_prodotto_con_legame
    ).costruisci()
    talo_prodotto_con_legame_atteso = semantica.tale.crea_talo(
        codice_prodotto_con_legame, simboli_prodotto_con_legame
    )
    talo_prodotto_con_legame = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_prodotto_con_legame), len(rig1_prodotto_con_legame)],
    ))
    if talo_prodotto_con_legame != talo_prodotto_con_legame_atteso:
        raise AssertionError("TALO Seed del prodotto con legame diverso dall'oracolo")
    macho_prodotto_con_legame = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_prodotto_con_legame), len(talo_prodotto_con_legame)],
    ))
    if macho_prodotto_con_legame != semantica.tale.crea_macho(codice_prodotto_con_legame):
        raise AssertionError("Mach-O Seed del prodotto con legame diverso dall'oracolo")

    sorgente_prodotto_con_due_legami = semantica.VETTORE_PRODOTTO_CON_DUE_LEGAMI.read_bytes()
    esito_prodotto_con_due_legami = bytes(interprete.call(
        "TalecProdottoConDueLegamiDirettoFrontend",
        [list(sorgente_prodotto_con_due_legami), len(sorgente_prodotto_con_due_legami)],
    ))
    if len(esito_prodotto_con_due_legami) < 12 or u32(esito_prodotto_con_due_legami, 4) != 0:
        raise AssertionError("la parte anteriore Seed rifiuta il prodotto con due legami")
    t0z_prodotto_con_due_legami = esito_prodotto_con_due_legami[12:]
    rig1_prodotto_con_due_legami = bytes(interprete.call(
        "TalecRIG1DaT0Z",
        [list(t0z_prodotto_con_due_legami), len(t0z_prodotto_con_due_legami)],
    ))
    rig1_prodotto_con_due_legami_canone = bytes(interprete.call(
        "TalecRIG1ProdottoConDueLegamiCanone", []
    ))
    procedure_prodotto_con_due_legami = semantica.tale.analizza(
        sorgente_prodotto_con_due_legami.decode("utf-8")
    )
    ri_prodotto_con_due_legami = semantica.abbassa_ri(procedure_prodotto_con_due_legami)
    rig1_prodotto_con_due_legami_attesa = semantica.codifica_ri_binaria(
        ri_prodotto_con_due_legami
    )
    if (
        rig1_prodotto_con_due_legami != rig1_prodotto_con_due_legami_attesa
        or rig1_prodotto_con_due_legami_canone != rig1_prodotto_con_due_legami_attesa
    ):
        raise AssertionError("RIG1 Seed del prodotto con due legami diversa dall'oracolo")
    if interprete.call(
        "ValidaRIG1Semantica",
        [list(rig1_prodotto_con_due_legami), len(rig1_prodotto_con_due_legami)],
    ) != 1:
        raise AssertionError("il validatore Seed rifiuta il prodotto con due legami")
    codice_prodotto_con_due_legami, simboli_prodotto_con_due_legami = semantica.A64DaRI(
        ri_prodotto_con_due_legami
    ).costruisci()
    talo_prodotto_con_due_legami_atteso = semantica.tale.crea_talo(
        codice_prodotto_con_due_legami, simboli_prodotto_con_due_legami
    )
    talo_prodotto_con_due_legami = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_prodotto_con_due_legami), len(rig1_prodotto_con_due_legami)],
    ))
    if talo_prodotto_con_due_legami != talo_prodotto_con_due_legami_atteso:
        raise AssertionError("TALO Seed del prodotto con due legami diverso dall'oracolo")
    macho_prodotto_con_due_legami = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_prodotto_con_due_legami), len(talo_prodotto_con_due_legami)],
    ))
    if macho_prodotto_con_due_legami != semantica.tale.crea_macho(codice_prodotto_con_due_legami):
        raise AssertionError("Mach-O Seed del prodotto con due legami diverso dall'oracolo")

    sorgente_prodotto_con_parametro = semantica.VETTORE_PRODOTTO_CON_PARAMETRO.read_bytes()
    esito_prodotto_con_parametro = bytes(interprete.call(
        "TalecProdottoConParametroDirettoFrontend",
        [list(sorgente_prodotto_con_parametro), len(sorgente_prodotto_con_parametro)],
    ))
    if len(esito_prodotto_con_parametro) < 12 or u32(esito_prodotto_con_parametro, 4) != 0:
        raise AssertionError("la parte anteriore Seed rifiuta il prodotto parametrico")
    t0z_prodotto_con_parametro = esito_prodotto_con_parametro[12:]
    t0z_prodotto_con_parametro_canone = bytes(interprete.call(
        "TalecTale0ProdottoConParametroDirettoCanone", []
    ))
    if t0z_prodotto_con_parametro != t0z_prodotto_con_parametro_canone:
        raise AssertionError("T0Z1 parametrica incorporata diversa dal percorso diretto")
    rig1_prodotto_con_parametro = bytes(interprete.call(
        "TalecRIG1DaT0Z",
        [list(t0z_prodotto_con_parametro), len(t0z_prodotto_con_parametro)],
    ))
    rig1_prodotto_con_parametro_canone = bytes(interprete.call(
        "TalecRIG1ProdottoConParametroCanone", []
    ))
    procedure_prodotto_con_parametro = semantica.tale.analizza(
        sorgente_prodotto_con_parametro.decode("utf-8")
    )
    ri_prodotto_con_parametro = semantica.abbassa_ri(procedure_prodotto_con_parametro)
    rig1_prodotto_con_parametro_attesa = semantica.codifica_ri_binaria(
        ri_prodotto_con_parametro
    )
    if (
        rig1_prodotto_con_parametro != rig1_prodotto_con_parametro_attesa
        or rig1_prodotto_con_parametro_canone != rig1_prodotto_con_parametro_attesa
    ):
        raise AssertionError("RIG1 Seed del prodotto parametrico diversa dall'oracolo")
    if semantica.esegui_ri(ri_prodotto_con_parametro, "principale", ()) != 42:
        raise AssertionError("la RIG1 parametrica non calcola 42")
    if interprete.call(
        "ValidaRIG1Semantica",
        [list(rig1_prodotto_con_parametro), len(rig1_prodotto_con_parametro)],
    ) != 1:
        raise AssertionError("il validatore Seed rifiuta il prodotto parametrico")
    codice_prodotto_con_parametro, simboli_prodotto_con_parametro = semantica.A64DaRI(
        ri_prodotto_con_parametro
    ).costruisci()
    talo_prodotto_con_parametro_atteso = semantica.tale.crea_talo(
        codice_prodotto_con_parametro, simboli_prodotto_con_parametro
    )
    talo_prodotto_con_parametro = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_prodotto_con_parametro), len(rig1_prodotto_con_parametro)],
    ))
    if talo_prodotto_con_parametro != talo_prodotto_con_parametro_atteso:
        raise AssertionError("TALO Seed del prodotto parametrico diverso dall'oracolo")
    macho_prodotto_con_parametro = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_prodotto_con_parametro), len(talo_prodotto_con_parametro)],
    ))
    if macho_prodotto_con_parametro != semantica.tale.crea_macho(codice_prodotto_con_parametro):
        raise AssertionError("Mach-O Seed del prodotto parametrico diverso dall'oracolo")

    sorgente_prodotto_con_due_parametri = semantica.VETTORE_PRODOTTO_CON_DUE_PARAMETRI.read_bytes()
    esito_prodotto_con_due_parametri = bytes(interprete.call(
        "TalecProdottoConDueParametriDirettoFrontend",
        [list(sorgente_prodotto_con_due_parametri), len(sorgente_prodotto_con_due_parametri)],
    ))
    if len(esito_prodotto_con_due_parametri) < 12 or u32(esito_prodotto_con_due_parametri, 4) != 0:
        raise AssertionError("la parte anteriore Seed rifiuta il prodotto con due parametri")
    t0z_prodotto_con_due_parametri = esito_prodotto_con_due_parametri[12:]
    t0z_prodotto_con_due_parametri_canone = bytes(interprete.call(
        "TalecTale0ProdottoConDueParametriDirettoCanone", []
    ))
    if t0z_prodotto_con_due_parametri != t0z_prodotto_con_due_parametri_canone:
        raise AssertionError("T0Z1 a due parametri incorporata diversa dal percorso diretto")
    rig1_prodotto_con_due_parametri = bytes(interprete.call(
        "TalecRIG1DaT0Z",
        [list(t0z_prodotto_con_due_parametri), len(t0z_prodotto_con_due_parametri)],
    ))
    rig1_prodotto_con_due_parametri_canone = bytes(interprete.call(
        "TalecRIG1ProdottoConDueParametriCanone", []
    ))
    procedure_prodotto_con_due_parametri = semantica.tale.analizza(
        sorgente_prodotto_con_due_parametri.decode("utf-8")
    )
    ri_prodotto_con_due_parametri = semantica.abbassa_ri(procedure_prodotto_con_due_parametri)
    rig1_prodotto_con_due_parametri_attesa = semantica.codifica_ri_binaria(
        ri_prodotto_con_due_parametri
    )
    if (
        rig1_prodotto_con_due_parametri != rig1_prodotto_con_due_parametri_attesa
        or rig1_prodotto_con_due_parametri_canone != rig1_prodotto_con_due_parametri_attesa
    ):
        raise AssertionError("RIG1 Seed del prodotto con due parametri diversa dall'oracolo")
    if semantica.esegui_ri(ri_prodotto_con_due_parametri, "principale", ()) != 42:
        raise AssertionError("la RIG1 con due parametri non calcola 42")
    if interprete.call(
        "ValidaRIG1Semantica",
        [list(rig1_prodotto_con_due_parametri), len(rig1_prodotto_con_due_parametri)],
    ) != 1:
        raise AssertionError("il validatore Seed rifiuta il prodotto con due parametri")
    codice_prodotto_con_due_parametri, simboli_prodotto_con_due_parametri = semantica.A64DaRI(
        ri_prodotto_con_due_parametri
    ).costruisci()
    talo_prodotto_con_due_parametri_atteso = semantica.tale.crea_talo(
        codice_prodotto_con_due_parametri, simboli_prodotto_con_due_parametri
    )
    talo_prodotto_con_due_parametri = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_prodotto_con_due_parametri), len(rig1_prodotto_con_due_parametri)],
    ))
    if talo_prodotto_con_due_parametri != talo_prodotto_con_due_parametri_atteso:
        raise AssertionError("TALO Seed del prodotto con due parametri diverso dall'oracolo")
    macho_prodotto_con_due_parametri = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_prodotto_con_due_parametri), len(talo_prodotto_con_due_parametri)],
    ))
    if macho_prodotto_con_due_parametri != semantica.tale.crea_macho(codice_prodotto_con_due_parametri):
        raise AssertionError("Mach-O Seed del prodotto con due parametri diverso dall'oracolo")

    sorgente_prodotto_composto = semantica.VETTORE_PRODOTTO_COMPOSTO.read_bytes()
    esito_prodotto_composto = bytes(interprete.call(
        "TalecProdottoCompostoDirettoFrontend",
        [list(sorgente_prodotto_composto), len(sorgente_prodotto_composto)],
    ))
    if len(esito_prodotto_composto) < 12 or u32(esito_prodotto_composto, 4) != 0:
        raise AssertionError("la parte anteriore Seed rifiuta il prodotto composto")
    t0z_prodotto_composto = esito_prodotto_composto[12:]
    t0z_prodotto_composto_canone = bytes(interprete.call(
        "TalecTale0ProdottoCompostoDirettoCanone", []
    ))
    if t0z_prodotto_composto != t0z_prodotto_composto_canone:
        raise AssertionError("T0Z1 composta incorporata diversa dal percorso diretto")
    rig1_prodotto_composto = bytes(interprete.call(
        "TalecRIG1DaT0Z",
        [list(t0z_prodotto_composto), len(t0z_prodotto_composto)],
    ))
    rig1_prodotto_composto_canone = bytes(interprete.call(
        "TalecRIG1ProdottoCompostoCanone", []
    ))
    procedure_prodotto_composto = semantica.tale.analizza(
        sorgente_prodotto_composto.decode("utf-8")
    )
    ri_prodotto_composto = semantica.abbassa_ri(procedure_prodotto_composto)
    rig1_prodotto_composto_attesa = semantica.codifica_ri_binaria(
        ri_prodotto_composto
    )
    if (
        rig1_prodotto_composto != rig1_prodotto_composto_attesa
        or rig1_prodotto_composto_canone != rig1_prodotto_composto_attesa
    ):
        raise AssertionError("RIG1 Seed del prodotto composto diversa dall'oracolo")
    istruzioni_principale_composto = ri_prodotto_composto["procedure"][2]["blocchi"][0]["istruzioni"]
    if (
        [istruzione["operazione"] for istruzione in istruzioni_principale_composto]
        != ["costante", "costante", "chiama", "chiama", "restituisci"]
        or istruzioni_principale_composto[3].get("argomenti")
        != [istruzioni_principale_composto[2].get("destinazione")]
    ):
        raise AssertionError("la RIG1 composta non conserva il risultato fra le chiamate")
    if semantica.esegui_ri(ri_prodotto_composto, "principale", ()) != 42:
        raise AssertionError("la RIG1 composta non calcola 42")
    if interprete.call(
        "ValidaRIG1Semantica",
        [list(rig1_prodotto_composto), len(rig1_prodotto_composto)],
    ) != 1:
        raise AssertionError("il validatore Seed rifiuta il prodotto composto")
    codice_prodotto_composto, simboli_prodotto_composto = semantica.A64DaRI(
        ri_prodotto_composto
    ).costruisci()
    talo_prodotto_composto_atteso = semantica.tale.crea_talo(
        codice_prodotto_composto, simboli_prodotto_composto
    )
    talo_prodotto_composto = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_prodotto_composto), len(rig1_prodotto_composto)],
    ))
    if talo_prodotto_composto != talo_prodotto_composto_atteso:
        raise AssertionError("TALO Seed del prodotto composto diverso dall'oracolo")
    macho_prodotto_composto = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_prodotto_composto), len(talo_prodotto_composto)],
    ))
    if macho_prodotto_composto != semantica.tale.crea_macho(codice_prodotto_composto):
        raise AssertionError("Mach-O Seed del prodotto composto diverso dall'oracolo")

    sorgente_prodotto_composto_nominato = (
        semantica.VETTORE_PRODOTTO_COMPOSTO_NOMINATO.read_bytes()
    )
    esito_prodotto_composto_nominato = bytes(interprete.call(
        "TalecProdottoCompostoNominatoDirettoFrontend",
        [list(sorgente_prodotto_composto_nominato), len(sorgente_prodotto_composto_nominato)],
    ))
    if (
        len(esito_prodotto_composto_nominato) < 12
        or u32(esito_prodotto_composto_nominato, 4) != 0
    ):
        raise AssertionError("la parte anteriore Seed rifiuta il prodotto composto nominato")
    t0z_prodotto_composto_nominato = esito_prodotto_composto_nominato[12:]
    t0z_prodotto_composto_nominato_canone = bytes(interprete.call(
        "TalecTale0ProdottoCompostoNominatoDirettoCanone", []
    ))
    if t0z_prodotto_composto_nominato != t0z_prodotto_composto_nominato_canone:
        raise AssertionError("T0Z1 composta nominata incorporata diversa dal percorso diretto")
    rig1_prodotto_composto_nominato = bytes(interprete.call(
        "TalecRIG1DaT0Z",
        [list(t0z_prodotto_composto_nominato), len(t0z_prodotto_composto_nominato)],
    ))
    rig1_prodotto_composto_nominato_canone = bytes(interprete.call(
        "TalecRIG1ProdottoCompostoNominatoCanone", []
    ))
    procedure_prodotto_composto_nominato = semantica.tale.analizza(
        sorgente_prodotto_composto_nominato.decode("utf-8")
    )
    ri_prodotto_composto_nominato = semantica.abbassa_ri(
        procedure_prodotto_composto_nominato
    )
    rig1_prodotto_composto_nominato_attesa = semantica.codifica_ri_binaria(
        ri_prodotto_composto_nominato
    )
    if (
        rig1_prodotto_composto_nominato != rig1_prodotto_composto_nominato_attesa
        or rig1_prodotto_composto_nominato_canone
        != rig1_prodotto_composto_nominato_attesa
    ):
        raise AssertionError("RIG1 Seed del prodotto composto nominato diversa dall'oracolo")
    istruzioni_principale_composto_nominato = (
        ri_prodotto_composto_nominato["procedure"][2]["blocchi"][0]["istruzioni"]
    )
    if (
        [istruzione["operazione"] for istruzione in istruzioni_principale_composto_nominato]
        != ["costante", "costante", "chiama", "chiama", "somma", "restituisci"]
        or istruzioni_principale_composto_nominato[3].get("argomenti") != ["%2"]
        or istruzioni_principale_composto_nominato[4].get("operandi") != ["%3", "%3"]
    ):
        raise AssertionError("la RIG1 composta nominata duplica o perde il valore legato")
    if semantica.esegui_ri(ri_prodotto_composto_nominato, "principale", ()) != 42:
        raise AssertionError("la RIG1 composta nominata non calcola 42")
    if interprete.call(
        "ValidaRIG1Semantica",
        [list(rig1_prodotto_composto_nominato), len(rig1_prodotto_composto_nominato)],
    ) != 1:
        raise AssertionError("il validatore Seed rifiuta il prodotto composto nominato")
    codice_prodotto_composto_nominato, simboli_prodotto_composto_nominato = (
        semantica.A64DaRI(ri_prodotto_composto_nominato).costruisci()
    )
    talo_prodotto_composto_nominato_atteso = semantica.tale.crea_talo(
        codice_prodotto_composto_nominato, simboli_prodotto_composto_nominato
    )
    talo_prodotto_composto_nominato = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_prodotto_composto_nominato), len(rig1_prodotto_composto_nominato)],
    ))
    if talo_prodotto_composto_nominato != talo_prodotto_composto_nominato_atteso:
        raise AssertionError("TALO Seed del prodotto composto nominato diverso dall'oracolo")
    macho_prodotto_composto_nominato = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_prodotto_composto_nominato), len(talo_prodotto_composto_nominato)],
    ))
    if macho_prodotto_composto_nominato != semantica.tale.crea_macho(
        codice_prodotto_composto_nominato
    ):
        raise AssertionError("Mach-O Seed del prodotto composto nominato diverso dall'oracolo")

    sorgente_due_risultati_calcolati = (
        semantica.VETTORE_DUE_RISULTATI_CALCOLATI.read_bytes()
    )
    esito_due_risultati_calcolati = bytes(interprete.call(
        "TalecDueRisultatiCalcolatiDirettoFrontend",
        [list(sorgente_due_risultati_calcolati), len(sorgente_due_risultati_calcolati)],
    ))
    if (
        len(esito_due_risultati_calcolati) < 12
        or u32(esito_due_risultati_calcolati, 4) != 0
    ):
        raise AssertionError("la parte anteriore Seed rifiuta i due risultati calcolati")
    t0z_due_risultati_calcolati = esito_due_risultati_calcolati[12:]
    t0z_due_risultati_calcolati_canone = bytes(interprete.call(
        "TalecTale0DueRisultatiCalcolatiDirettoCanone", []
    ))
    if t0z_due_risultati_calcolati != t0z_due_risultati_calcolati_canone:
        raise AssertionError("T0Z1 dei due risultati incorporata diversa dal percorso diretto")
    rig1_due_risultati_calcolati = bytes(interprete.call(
        "TalecRIG1DaT0Z",
        [list(t0z_due_risultati_calcolati), len(t0z_due_risultati_calcolati)],
    ))
    rig1_due_risultati_calcolati_canone = bytes(interprete.call(
        "TalecRIG1DueRisultatiCalcolatiCanone", []
    ))
    procedure_due_risultati_calcolati = semantica.tale.analizza(
        sorgente_due_risultati_calcolati.decode("utf-8")
    )
    ri_due_risultati_calcolati = semantica.abbassa_ri(
        procedure_due_risultati_calcolati
    )
    rig1_due_risultati_calcolati_attesa = semantica.codifica_ri_binaria(
        ri_due_risultati_calcolati
    )
    if (
        rig1_due_risultati_calcolati != rig1_due_risultati_calcolati_attesa
        or rig1_due_risultati_calcolati_canone != rig1_due_risultati_calcolati_attesa
    ):
        raise AssertionError("RIG1 Seed dei due risultati calcolati diversa dall'oracolo")
    istruzioni_due_risultati = (
        ri_due_risultati_calcolati["procedure"][2]["blocchi"][0]["istruzioni"]
    )
    if (
        [istruzione["operazione"] for istruzione in istruzioni_due_risultati]
        != ["costante", "chiama", "costante", "chiama", "chiama", "restituisci"]
        or istruzioni_due_risultati[1].get("argomenti") != ["%0"]
        or istruzioni_due_risultati[3].get("argomenti") != ["%2"]
        or istruzioni_due_risultati[4].get("argomenti") != ["%1", "%3"]
    ):
        raise AssertionError("la RIG1 Seed confonde i due risultati calcolati")
    if semantica.esegui_ri(ri_due_risultati_calcolati, "principale", ()) != 42:
        raise AssertionError("la RIG1 dei due risultati calcolati non produce 42")
    if interprete.call(
        "ValidaRIG1Semantica",
        [list(rig1_due_risultati_calcolati), len(rig1_due_risultati_calcolati)],
    ) != 1:
        raise AssertionError("il validatore Seed rifiuta i due risultati calcolati")
    codice_due_risultati_calcolati, simboli_due_risultati_calcolati = (
        semantica.A64DaRI(ri_due_risultati_calcolati).costruisci()
    )
    talo_due_risultati_calcolati_atteso = semantica.tale.crea_talo(
        codice_due_risultati_calcolati, simboli_due_risultati_calcolati
    )
    talo_due_risultati_calcolati = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_due_risultati_calcolati), len(rig1_due_risultati_calcolati)],
    ))
    if talo_due_risultati_calcolati != talo_due_risultati_calcolati_atteso:
        raise AssertionError("TALO Seed dei due risultati calcolati diverso dall'oracolo")
    macho_due_risultati_calcolati = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_due_risultati_calcolati), len(talo_due_risultati_calcolati)],
    ))
    if macho_due_risultati_calcolati != semantica.tale.crea_macho(
        codice_due_risultati_calcolati
    ):
        raise AssertionError("Mach-O Seed dei due risultati calcolati diverso dall'oracolo")

    sorgente_due_risultati_calcolati_nominati = (
        semantica.VETTORE_DUE_RISULTATI_CALCOLATI_NOMINATI.read_bytes()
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
        raise AssertionError(
            "la parte anteriore Seed rifiuta i due risultati calcolati nominati"
        )
    t0z_due_risultati_calcolati_nominati = (
        esito_due_risultati_calcolati_nominati[12:]
    )
    t0z_due_risultati_calcolati_nominati_canone = bytes(interprete.call(
        "TalecTale0DueRisultatiCalcolatiNominatiDirettoCanone", []
    ))
    if (
        t0z_due_risultati_calcolati_nominati
        != t0z_due_risultati_calcolati_nominati_canone
    ):
        raise AssertionError(
            "T0Z1 dei due risultati nominati incorporata diversa dal percorso diretto"
        )
    rig1_due_risultati_calcolati_nominati = bytes(interprete.call(
        "TalecRIG1DaT0Z",
        [
            list(t0z_due_risultati_calcolati_nominati),
            len(t0z_due_risultati_calcolati_nominati),
        ],
    ))
    rig1_due_risultati_calcolati_nominati_canone = bytes(interprete.call(
        "TalecRIG1DueRisultatiCalcolatiNominatiCanone", []
    ))
    procedure_due_risultati_calcolati_nominati = semantica.tale.analizza(
        sorgente_due_risultati_calcolati_nominati.decode("utf-8")
    )
    ri_due_risultati_calcolati_nominati = semantica.abbassa_ri(
        procedure_due_risultati_calcolati_nominati
    )
    rig1_due_risultati_calcolati_nominati_attesa = semantica.codifica_ri_binaria(
        ri_due_risultati_calcolati_nominati
    )
    if (
        rig1_due_risultati_calcolati_nominati
        != rig1_due_risultati_calcolati_nominati_attesa
        or rig1_due_risultati_calcolati_nominati_canone
        != rig1_due_risultati_calcolati_nominati_attesa
        or rig1_due_risultati_calcolati_nominati != rig1_due_risultati_calcolati
    ):
        raise AssertionError(
            "RIG1 Seed dei due risultati calcolati nominati diversa dall'oracolo"
        )
    istruzioni_due_risultati_nominati = (
        ri_due_risultati_calcolati_nominati["procedure"][2]["blocchi"][0]["istruzioni"]
    )
    if (
        [istruzione["operazione"] for istruzione in istruzioni_due_risultati_nominati]
        != ["costante", "chiama", "costante", "chiama", "chiama", "restituisci"]
        or istruzioni_due_risultati_nominati[1].get("argomenti") != ["%0"]
        or istruzioni_due_risultati_nominati[3].get("argomenti") != ["%2"]
        or istruzioni_due_risultati_nominati[4].get("argomenti") != ["%1", "%3"]
    ):
        raise AssertionError(
            "la RIG1 Seed confonde i due risultati calcolati nominati"
        )
    if (
        semantica.esegui_ri(
            ri_due_risultati_calcolati_nominati, "principale", ()
        )
        != 42
    ):
        raise AssertionError("la RIG1 dei due risultati nominati non produce 42")
    if interprete.call(
        "ValidaRIG1Semantica",
        [
            list(rig1_due_risultati_calcolati_nominati),
            len(rig1_due_risultati_calcolati_nominati),
        ],
    ) != 1:
        raise AssertionError("il validatore Seed rifiuta i due risultati nominati")
    (
        codice_due_risultati_calcolati_nominati,
        simboli_due_risultati_calcolati_nominati,
    ) = semantica.A64DaRI(ri_due_risultati_calcolati_nominati).costruisci()
    talo_due_risultati_calcolati_nominati_atteso = semantica.tale.crea_talo(
        codice_due_risultati_calcolati_nominati,
        simboli_due_risultati_calcolati_nominati,
    )
    talo_due_risultati_calcolati_nominati = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [
            list(rig1_due_risultati_calcolati_nominati),
            len(rig1_due_risultati_calcolati_nominati),
        ],
    ))
    if (
        talo_due_risultati_calcolati_nominati
        != talo_due_risultati_calcolati_nominati_atteso
    ):
        raise AssertionError(
            "TALO Seed dei due risultati calcolati nominati diverso dall'oracolo"
        )
    macho_due_risultati_calcolati_nominati = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [
            list(talo_due_risultati_calcolati_nominati),
            len(talo_due_risultati_calcolati_nominati),
        ],
    ))
    if macho_due_risultati_calcolati_nominati != semantica.tale.crea_macho(
        codice_due_risultati_calcolati_nominati
    ):
        raise AssertionError(
            "Mach-O Seed dei due risultati calcolati nominati diverso dall'oracolo"
        )

    sorgente_due_produttori_distinti = (
        semantica.VETTORE_DUE_PRODUTTORI_DISTINTI.read_bytes()
    )
    esito_due_produttori_distinti = bytes(interprete.call(
        "TalecDueProduttoriDistintiNominatiDirettoFrontend",
        [list(sorgente_due_produttori_distinti), len(sorgente_due_produttori_distinti)],
    ))
    if (
        len(esito_due_produttori_distinti) < 12
        or u32(esito_due_produttori_distinti, 4) != 0
    ):
        raise AssertionError("la parte anteriore Seed rifiuta i due produttori distinti")
    t0z_due_produttori_distinti = esito_due_produttori_distinti[12:]
    t0z_due_produttori_distinti_canone = bytes(interprete.call(
        "TalecTale0DueProduttoriDistintiNominatiDirettoCanone", []
    ))
    if t0z_due_produttori_distinti != t0z_due_produttori_distinti_canone:
        raise AssertionError("T0Z1 dei due produttori incorporata diversa dal percorso diretto")
    rig1_due_produttori_distinti = bytes(interprete.call(
        "TalecRIG1DaT0Z",
        [list(t0z_due_produttori_distinti), len(t0z_due_produttori_distinti)],
    ))
    rig1_due_produttori_distinti_canone = bytes(interprete.call(
        "TalecRIG1DueProduttoriDistintiNominatiCanone", []
    ))
    procedure_due_produttori_distinti = semantica.tale.analizza(
        sorgente_due_produttori_distinti.decode("utf-8")
    )
    ri_due_produttori_distinti = semantica.abbassa_ri(
        procedure_due_produttori_distinti
    )
    rig1_due_produttori_distinti_attesa = semantica.codifica_ri_binaria(
        ri_due_produttori_distinti
    )
    if (
        rig1_due_produttori_distinti != rig1_due_produttori_distinti_attesa
        or rig1_due_produttori_distinti_canone != rig1_due_produttori_distinti_attesa
    ):
        raise AssertionError("RIG1 Seed dei due produttori distinta dall'oracolo")
    istruzioni_due_produttori = (
        ri_due_produttori_distinti["procedure"][3]["blocchi"][0]["istruzioni"]
    )
    if (
        [istruzione["operazione"] for istruzione in istruzioni_due_produttori]
        != ["costante", "chiama", "costante", "chiama", "chiama", "restituisci"]
        or istruzioni_due_produttori[1].get("procedura") != "incrementa"
        or istruzioni_due_produttori[1].get("argomenti") != ["%0"]
        or istruzioni_due_produttori[3].get("procedura") != "raddoppia"
        or istruzioni_due_produttori[3].get("argomenti") != ["%2"]
        or istruzioni_due_produttori[4].get("procedura") != "calcola"
        or istruzioni_due_produttori[4].get("argomenti") != ["%1", "%3"]
    ):
        raise AssertionError("la RIG1 Seed perde la provenienza dei due produttori")
    if semantica.esegui_ri(ri_due_produttori_distinti, "principale", ()) != 42:
        raise AssertionError("la RIG1 dei due produttori distinti non produce 42")
    if interprete.call(
        "ValidaRIG1Semantica",
        [list(rig1_due_produttori_distinti), len(rig1_due_produttori_distinti)],
    ) != 1:
        raise AssertionError("il validatore Seed rifiuta i due produttori distinti")
    codice_due_produttori_distinti, simboli_due_produttori_distinti = (
        semantica.A64DaRI(ri_due_produttori_distinti).costruisci()
    )
    talo_due_produttori_distinti_atteso = semantica.tale.crea_talo(
        codice_due_produttori_distinti, simboli_due_produttori_distinti
    )
    talo_due_produttori_distinti = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_due_produttori_distinti), len(rig1_due_produttori_distinti)],
    ))
    if talo_due_produttori_distinti != talo_due_produttori_distinti_atteso:
        raise AssertionError("TALO Seed dei due produttori diverso dall'oracolo")
    macho_due_produttori_distinti = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_due_produttori_distinti), len(talo_due_produttori_distinti)],
    ))
    if macho_due_produttori_distinti != semantica.tale.crea_macho(
        codice_due_produttori_distinti
    ):
        raise AssertionError("Mach-O Seed dei due produttori diverso dall'oracolo")

    sorgente_riuso_risultato = semantica.VETTORE_RIUSO_RISULTATO.read_bytes()
    esito_riuso_risultato = bytes(interprete.call(
        "TalecRiusoRisultatoFraProcedureDirettoFrontend",
        [list(sorgente_riuso_risultato), len(sorgente_riuso_risultato)],
    ))
    if len(esito_riuso_risultato) < 12 or u32(esito_riuso_risultato, 4) != 0:
        raise AssertionError("la parte anteriore Seed rifiuta il riuso interprocedurale")
    t0z_riuso_risultato = esito_riuso_risultato[12:]
    t0z_riuso_risultato_canone = bytes(interprete.call(
        "TalecTale0RiusoRisultatoFraProcedureDirettoCanone", []
    ))
    if t0z_riuso_risultato != t0z_riuso_risultato_canone:
        raise AssertionError("T0Z1 del riuso incorporata diversa dal percorso diretto")
    rig1_riuso_risultato = bytes(interprete.call(
        "TalecRIG1DaT0Z", [list(t0z_riuso_risultato), len(t0z_riuso_risultato)]
    ))
    rig1_riuso_risultato_canone = bytes(interprete.call(
        "TalecRIG1RiusoRisultatoFraProcedureCanone", []
    ))
    procedure_riuso_risultato = semantica.tale.analizza(
        sorgente_riuso_risultato.decode("utf-8")
    )
    ri_riuso_risultato = semantica.abbassa_ri(procedure_riuso_risultato)
    rig1_riuso_risultato_attesa = semantica.codifica_ri_binaria(
        ri_riuso_risultato
    )
    if (
        rig1_riuso_risultato != rig1_riuso_risultato_attesa
        or rig1_riuso_risultato_canone != rig1_riuso_risultato_attesa
    ):
        raise AssertionError("RIG1 Seed del riuso interprocedurale diversa dall'oracolo")
    istruzioni_riuso_risultato = (
        ri_riuso_risultato["procedure"][3]["blocchi"][0]["istruzioni"]
    )
    if (
        [istruzione["operazione"] for istruzione in istruzioni_riuso_risultato]
        != ["costante", "chiama", "chiama", "chiama", "restituisci"]
        or istruzioni_riuso_risultato[1].get("procedura") != "incrementa"
        or istruzioni_riuso_risultato[1].get("argomenti") != ["%0"]
        or istruzioni_riuso_risultato[2].get("procedura") != "aumenta"
        or istruzioni_riuso_risultato[2].get("argomenti") != ["%1"]
        or istruzioni_riuso_risultato[3].get("procedura") != "calcola"
        or istruzioni_riuso_risultato[3].get("argomenti") != ["%1", "%2"]
    ):
        raise AssertionError("la RIG1 Seed perde il ventaglio del primo risultato")
    if semantica.esegui_ri(ri_riuso_risultato, "principale", ()) != 42:
        raise AssertionError("la RIG1 del riuso interprocedurale non produce 42")
    if interprete.call(
        "ValidaRIG1Semantica",
        [list(rig1_riuso_risultato), len(rig1_riuso_risultato)],
    ) != 1:
        raise AssertionError("il validatore Seed rifiuta il riuso interprocedurale")
    codice_riuso_risultato, simboli_riuso_risultato = (
        semantica.A64DaRI(ri_riuso_risultato).costruisci()
    )
    talo_riuso_risultato_atteso = semantica.tale.crea_talo(
        codice_riuso_risultato, simboli_riuso_risultato
    )
    talo_riuso_risultato = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_riuso_risultato), len(rig1_riuso_risultato)],
    ))
    if talo_riuso_risultato != talo_riuso_risultato_atteso:
        raise AssertionError("TALO Seed del riuso interprocedurale diverso dall'oracolo")
    macho_riuso_risultato = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_riuso_risultato), len(talo_riuso_risultato)],
    ))
    if macho_riuso_risultato != semantica.tale.crea_macho(codice_riuso_risultato):
        raise AssertionError("Mach-O Seed del riuso interprocedurale diverso dall'oracolo")

    sorgente_ricomposizione = (
        semantica.VETTORE_RICOMPOSIZIONE_DUE_CONSUMATORI.read_bytes()
    )
    esito_ricomposizione = bytes(interprete.call(
        "TalecRicomposizioneDueConsumatoriDirettoFrontend",
        [list(sorgente_ricomposizione), len(sorgente_ricomposizione)],
    ))
    if len(esito_ricomposizione) < 12 or u32(esito_ricomposizione, 4) != 0:
        raise AssertionError("la parte anteriore Seed rifiuta i due consumatori")
    t0z_ricomposizione = esito_ricomposizione[12:]
    t0z_ricomposizione_canone = bytes(interprete.call(
        "TalecTale0RicomposizioneDueConsumatoriDirettoCanone", []
    ))
    if t0z_ricomposizione != t0z_ricomposizione_canone:
        raise AssertionError("T0Z1 della ricomposizione incorporata diversa")
    rig1_ricomposizione = bytes(interprete.call(
        "TalecRIG1DaT0Z", [list(t0z_ricomposizione), len(t0z_ricomposizione)]
    ))
    rig1_ricomposizione_canone = bytes(interprete.call(
        "TalecRIG1RicomposizioneDueConsumatoriCanone", []
    ))
    procedure_ricomposizione = semantica.tale.analizza(
        sorgente_ricomposizione.decode("utf-8")
    )
    ri_ricomposizione = semantica.abbassa_ri(procedure_ricomposizione)
    rig1_ricomposizione_attesa = semantica.codifica_ri_binaria(
        ri_ricomposizione
    )
    if (
        rig1_ricomposizione != rig1_ricomposizione_attesa
        or rig1_ricomposizione_canone != rig1_ricomposizione_attesa
    ):
        raise AssertionError("RIG1 Seed della ricomposizione diversa dall'oracolo")
    istruzioni_ricomposizione = (
        ri_ricomposizione["procedure"][4]["blocchi"][0]["istruzioni"]
    )
    if (
        [istruzione["operazione"] for istruzione in istruzioni_ricomposizione]
        != ["costante", "chiama", "chiama", "chiama", "chiama", "restituisci"]
        or istruzioni_ricomposizione[1].get("procedura") != "incrementa"
        or istruzioni_ricomposizione[1].get("argomenti") != ["%0"]
        or istruzioni_ricomposizione[2].get("procedura") != "aumenta"
        or istruzioni_ricomposizione[2].get("argomenti") != ["%1"]
        or istruzioni_ricomposizione[3].get("procedura") != "raddoppia"
        or istruzioni_ricomposizione[3].get("argomenti") != ["%1"]
        or istruzioni_ricomposizione[4].get("procedura") != "calcola"
        or istruzioni_ricomposizione[4].get("argomenti") != ["%2", "%3"]
    ):
        raise AssertionError("la RIG1 Seed perde il diamante dei due consumatori")
    if semantica.esegui_ri(ri_ricomposizione, "principale", ()) != 42:
        raise AssertionError("la RIG1 della ricomposizione non produce 42")
    if interprete.call(
        "ValidaRIG1Semantica",
        [list(rig1_ricomposizione), len(rig1_ricomposizione)],
    ) != 1:
        raise AssertionError("il validatore Seed rifiuta la ricomposizione")
    codice_ricomposizione, simboli_ricomposizione = (
        semantica.A64DaRI(ri_ricomposizione).costruisci()
    )
    talo_ricomposizione_atteso = semantica.tale.crea_talo(
        codice_ricomposizione, simboli_ricomposizione
    )
    talo_ricomposizione = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_ricomposizione), len(rig1_ricomposizione)],
    ))
    if talo_ricomposizione != talo_ricomposizione_atteso:
        raise AssertionError("TALO Seed della ricomposizione diverso dall'oracolo")
    macho_ricomposizione = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_ricomposizione), len(talo_ricomposizione)],
    ))
    if macho_ricomposizione != semantica.tale.crea_macho(codice_ricomposizione):
        raise AssertionError("Mach-O Seed della ricomposizione diverso dall'oracolo")

    sorgente_ventaglio_condizionale = (
        semantica.VETTORE_VENTAGLIO_CONDIZIONALE_DUE_CONSUMATORI.read_bytes()
    )
    esito_diretto_ventaglio = bytes(interprete.call(
        "TalecVentaglioCondizionaleDueConsumatoriDirettoFrontend",
        [list(sorgente_ventaglio_condizionale), len(sorgente_ventaglio_condizionale)],
    ))
    if (
        len(esito_diretto_ventaglio) < 12
        or u32(esito_diretto_ventaglio, 4) != 0
        or u32(esito_diretto_ventaglio, 8) != len(esito_diretto_ventaglio) - 12
    ):
        raise AssertionError("la parte anteriore Seed monostadio rifiuta il ventaglio condizionale")
    t0z_ventaglio_condizionale = esito_diretto_ventaglio[12:]
    esito_storico_ventaglio = bytes(interprete.call(
        "TalecFunzioniPureFrontend",
        [list(sorgente_ventaglio_condizionale), len(sorgente_ventaglio_condizionale)],
    ))
    if len(esito_storico_ventaglio) < 12 or u32(esito_storico_ventaglio, 4) != 0:
        raise AssertionError("l'oracolo storico Seed rifiuta il ventaglio condizionale")
    t0k1_ventaglio_condizionale = esito_storico_ventaglio[12:]
    t0z_storica_ventaglio_condizionale = bytes(interprete.call(
        "TalecTale0SemanticaDaT0",
        [list(t0k1_ventaglio_condizionale), len(t0k1_ventaglio_condizionale)],
    ))
    t0z_ventaglio_condizionale_canone = bytes(interprete.call(
        "TalecTale0VentaglioCondizionaleDueConsumatoriCanone", []
    ))
    if (
        t0z_ventaglio_condizionale != t0z_storica_ventaglio_condizionale
        or t0z_ventaglio_condizionale != t0z_ventaglio_condizionale_canone
    ):
        raise AssertionError("T0Z1 monostadio del ventaglio condizionale diversa dagli oracoli")
    rig1_ventaglio_condizionale = bytes(interprete.call(
        "TalecRIG1DaT0Z",
        [list(t0z_ventaglio_condizionale), len(t0z_ventaglio_condizionale)],
    ))
    rig1_ventaglio_condizionale_canone = bytes(interprete.call(
        "TalecRIG1VentaglioCondizionaleDueConsumatoriCanone", []
    ))
    procedure_ventaglio_condizionale = semantica.tale.analizza(
        sorgente_ventaglio_condizionale.decode("utf-8")
    )
    ri_ventaglio_condizionale = semantica.abbassa_ri(
        procedure_ventaglio_condizionale
    )
    rig1_ventaglio_condizionale_attesa = semantica.codifica_ri_binaria(
        ri_ventaglio_condizionale
    )
    if (
        rig1_ventaglio_condizionale != rig1_ventaglio_condizionale_attesa
        or rig1_ventaglio_condizionale_canone != rig1_ventaglio_condizionale_attesa
    ):
        raise AssertionError("RIG1 Seed del ventaglio condizionale diversa dall'oracolo")
    blocchi_scegli = ri_ventaglio_condizionale["procedure"][3]["blocchi"]
    if (
        [blocco["nome"] for blocco in blocchi_scegli]
        != ["ingresso", "caso_base", "caso_ricorsivo", "unione"]
        or blocchi_scegli[1]["istruzioni"][0].get("indice") != 0
        or blocchi_scegli[2]["istruzioni"][0].get("indice") != 0
        or blocchi_scegli[1]["istruzioni"][1].get("procedura") != "aumenta"
        or blocchi_scegli[2]["istruzioni"][1].get("procedura") != "raddoppia"
        or [i["operazione"] for i in blocchi_scegli[3]["istruzioni"]]
        != ["parametro_blocco", "restituisci"]
    ):
        raise AssertionError("la RIG1 Seed perde i rami del ventaglio condizionale")
    if semantica.esegui_ri(ri_ventaglio_condizionale, "principale", ()) != 42:
        raise AssertionError("la RIG1 del ventaglio condizionale non produce 42")
    if interprete.call(
        "ValidaRIG1Semantica",
        [list(rig1_ventaglio_condizionale), len(rig1_ventaglio_condizionale)],
    ) != 1:
        raise AssertionError("il validatore Seed rifiuta il ventaglio condizionale")
    codice_ventaglio_condizionale, simboli_ventaglio_condizionale = (
        semantica.A64DaRI(ri_ventaglio_condizionale).costruisci()
    )
    talo_ventaglio_condizionale_atteso = semantica.tale.crea_talo(
        codice_ventaglio_condizionale, simboli_ventaglio_condizionale
    )
    talo_ventaglio_condizionale = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_ventaglio_condizionale), len(rig1_ventaglio_condizionale)],
    ))
    if talo_ventaglio_condizionale != talo_ventaglio_condizionale_atteso:
        raise AssertionError("TALO Seed del ventaglio condizionale diverso dall'oracolo")
    macho_ventaglio_condizionale = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_ventaglio_condizionale), len(talo_ventaglio_condizionale)],
    ))
    if macho_ventaglio_condizionale != semantica.tale.crea_macho(
        codice_ventaglio_condizionale
    ):
        raise AssertionError("Mach-O Seed del ventaglio condizionale diverso dall'oracolo")

    sorgente_risultato = (
        semantica.VETTORE_RISULTATO_ERRORE_INTERPROCEDURALE.read_bytes()
    )
    procedure_risultato = semantica.tale.analizza(
        sorgente_risultato.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_risultato)
    documento_tale0_risultato = semantica.tale0_centrale(procedure_risultato)
    t0z_risultato_attesa = tale0_semantica.codifica_risultato_interprocedurale(
        documento_tale0_risultato
    )
    esito_diretto_risultato = bytes(interprete.call(
        "TalecRisultatoInterproceduraleDirettoFrontend",
        [list(sorgente_risultato), len(sorgente_risultato)],
    ))
    if (
        len(esito_diretto_risultato) < 12
        or u32(esito_diretto_risultato, 4) != 0
        or u32(esito_diretto_risultato, 8)
        != len(esito_diretto_risultato) - 12
    ):
        raise AssertionError("la parte anteriore Seed rifiuta il risultato interprocedurale")
    t0z_risultato = esito_diretto_risultato[12:]
    if t0z_risultato != t0z_risultato_attesa:
        raise AssertionError("T0Z1 Seed del risultato diversa dall'oracolo")
    rig1_risultato = bytes(interprete.call(
        "TalecRIG1RisultatoInterproceduraleDaT0Z",
        [list(t0z_risultato), len(t0z_risultato)],
    ))
    ri_risultato = semantica.abbassa_ri(procedure_risultato)
    rig1_risultato_attesa = semantica.codifica_ri_binaria(ri_risultato)
    if rig1_risultato != rig1_risultato_attesa:
        raise AssertionError("RIG1 Seed del risultato diversa dall'oracolo")
    if (
        interprete.call(
            "ValidaRIG1Strutturale",
            [list(rig1_risultato), len(rig1_risultato)],
        )
        != 1
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_risultato), len(rig1_risultato)],
        )
        != 1
    ):
        raise AssertionError("i validatori Seed rifiutano il risultato interprocedurale")
    principale_risultato = ri_risultato["procedure"][2]
    blocco_ingresso_risultato = principale_risultato["blocchi"][0]
    if (
        [p["risultato"] for p in ri_risultato["procedure"]]
        != ["Somma[Intero,Intero]", "Somma[Intero,Intero]", "Intero"]
        or [i["operazione"] for i in blocco_ingresso_risultato["istruzioni"]]
        != ["chiama", "salta_somma"]
        or blocco_ingresso_risultato["istruzioni"][0]["procedura"] != "inoltra"
        or [b["nome"] for b in principale_risultato["blocchi"]]
        != ["ingresso", "successo", "errore"]
    ):
        raise AssertionError("la RIG1 perde firma, inoltro o analisi totale del risultato")
    if semantica.esegui_ri(ri_risultato, "principale", ()) != 42:
        raise AssertionError("la RIG1 del risultato d'errore non produce 42")
    codice_risultato, simboli_risultato = semantica.A64DaRI(
        ri_risultato
    ).costruisci()
    talo_risultato_atteso = semantica.tale.crea_talo(
        codice_risultato, simboli_risultato
    )
    talo_risultato = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_risultato), len(rig1_risultato)],
    ))
    if talo_risultato != talo_risultato_atteso:
        raise AssertionError("TALO Seed del risultato diverso dall'oracolo")
    macho_risultato = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_risultato), len(talo_risultato)],
    ))
    if macho_risultato != semantica.tale.crea_macho(codice_risultato):
        raise AssertionError("Mach-O Seed del risultato diverso dall'oracolo")

    sorgente_successo = sorgente_risultato.replace(
        b"errore(7)", b"successo(24)", 1
    )
    procedure_successo = semantica.tale.analizza(sorgente_successo.decode("utf-8"))
    semantica.tale.verifica_tipi(procedure_successo)
    esito_diretto_successo = bytes(interprete.call(
        "TalecRisultatoInterproceduraleDirettoFrontend",
        [list(sorgente_successo), len(sorgente_successo)],
    ))
    if (
        len(esito_diretto_successo) < 12
        or u32(esito_diretto_successo, 4) != 0
        or u32(esito_diretto_successo, 8)
        != len(esito_diretto_successo) - 12
    ):
        raise AssertionError("la parte anteriore Seed rifiuta la variante successo")
    t0z_successo = esito_diretto_successo[12:]
    documento_tale0_successo = semantica.tale0_centrale(procedure_successo)
    if t0z_successo != tale0_semantica.codifica_risultato_interprocedurale(
        documento_tale0_successo
    ):
        raise AssertionError("T0Z1 Seed della variante successo diversa dall'oracolo")
    rig1_successo = bytes(interprete.call(
        "TalecRIG1RisultatoInterproceduraleDaT0Z",
        [list(t0z_successo), len(t0z_successo)],
    ))
    ri_successo = semantica.abbassa_ri(procedure_successo)
    if (
        rig1_successo != semantica.codifica_ri_binaria(ri_successo)
        or semantica.esegui_ri(ri_successo, "principale", ()) != 24
    ):
        raise AssertionError("la variante successo non conserva contenuto e semantica")
    codice_successo, simboli_successo = semantica.A64DaRI(ri_successo).costruisci()
    talo_successo_atteso = semantica.tale.crea_talo(
        codice_successo, simboli_successo
    )
    talo_successo = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico", [list(rig1_successo), len(rig1_successo)]
    ))
    if talo_successo != talo_successo_atteso:
        raise AssertionError("TALO Seed della variante successo diverso dall'oracolo")

    sorgente_risultato_locale = (
        semantica.VETTORE_RISULTATO_LOCALE_INTERPROCEDURALE.read_bytes()
    )
    procedure_risultato_locale = semantica.tale.analizza(
        sorgente_risultato_locale.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_risultato_locale)
    documento_tale0_risultato_locale = semantica.tale0_centrale(
        procedure_risultato_locale
    )
    t0z_risultato_locale_attesa = (
        tale0_semantica.codifica_risultato_interprocedurale(
            documento_tale0_risultato_locale
        )
    )
    esito_diretto_risultato_locale = bytes(interprete.call(
        "TalecRisultatoLocaleDirettoFrontend",
        [list(sorgente_risultato_locale), len(sorgente_risultato_locale)],
    ))
    if (
        len(esito_diretto_risultato_locale) < 12
        or u32(esito_diretto_risultato_locale, 4) != 0
        or u32(esito_diretto_risultato_locale, 8)
        != len(esito_diretto_risultato_locale) - 12
    ):
        raise AssertionError("la parte anteriore Seed rifiuta il risultato locale")
    t0z_risultato_locale = esito_diretto_risultato_locale[12:]
    if t0z_risultato_locale != t0z_risultato_locale_attesa:
        raise AssertionError("T0Z1 Seed del risultato locale diversa dall'oracolo")
    rig1_risultato_locale = bytes(interprete.call(
        "TalecRIG1RisultatoLocaleDaT0Z",
        [list(t0z_risultato_locale), len(t0z_risultato_locale)],
    ))
    ri_risultato_locale = semantica.abbassa_ri(procedure_risultato_locale)
    if (
        rig1_risultato_locale != semantica.codifica_ri_binaria(ri_risultato_locale)
        or rig1_risultato_locale != rig1_risultato
        or semantica.esegui_ri(ri_risultato_locale, "principale", ()) != 42
    ):
        raise AssertionError("il legame locale non viene eliminato nella RIG1 canonica")
    if (
        interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_risultato_locale), len(rig1_risultato_locale)],
        )
        != 1
    ):
        raise AssertionError("il validatore Seed rifiuta il risultato locale")
    talo_risultato_locale = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_risultato_locale), len(rig1_risultato_locale)],
    ))
    macho_risultato_locale = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_risultato_locale), len(talo_risultato_locale)],
    ))
    if (
        talo_risultato_locale != talo_risultato
        or macho_risultato_locale != macho_risultato
    ):
        raise AssertionError("il risultato locale altera ABI o prodotto nativo")

    sorgente_risultato_locale_successo = sorgente_risultato_locale.replace(
        b"errore(7)", b"successo(24)", 1
    )
    procedure_risultato_locale_successo = semantica.tale.analizza(
        sorgente_risultato_locale_successo.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_risultato_locale_successo)
    esito_diretto_risultato_locale_successo = bytes(interprete.call(
        "TalecRisultatoLocaleDirettoFrontend",
        [
            list(sorgente_risultato_locale_successo),
            len(sorgente_risultato_locale_successo),
        ],
    ))
    if (
        len(esito_diretto_risultato_locale_successo) < 12
        or u32(esito_diretto_risultato_locale_successo, 4) != 0
    ):
        raise AssertionError("la parte anteriore Seed rifiuta il risultato locale di successo")
    t0z_risultato_locale_successo = esito_diretto_risultato_locale_successo[12:]
    rig1_risultato_locale_successo = bytes(interprete.call(
        "TalecRIG1RisultatoLocaleDaT0Z",
        [
            list(t0z_risultato_locale_successo),
            len(t0z_risultato_locale_successo),
        ],
    ))
    ri_risultato_locale_successo = semantica.abbassa_ri(
        procedure_risultato_locale_successo
    )
    if (
        rig1_risultato_locale_successo != rig1_successo
        or semantica.esegui_ri(
            ri_risultato_locale_successo, "principale", ()
        ) != 24
    ):
        raise AssertionError("il risultato locale di successo non conserva 24")

    legame_risultato_locale = t0z_risultato_locale.find(b"\x12\x01\x04\x00")
    riferimento_risultato_locale = t0z_risultato_locale.find(
        b"\x13\x04\x02\x00", legame_risultato_locale
    )
    if legame_risultato_locale < 0 or riferimento_risultato_locale < 0:
        raise AssertionError("legame o riferimento risultato assente dalla T0Z1")
    casi_risultato_locale_t0z: list[bytes] = []
    mutato = bytearray(t0z_risultato_locale); mutato[legame_risultato_locale + 1] = 4; casi_risultato_locale_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_risultato_locale); mutato[legame_risultato_locale + 2] = 1; casi_risultato_locale_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_risultato_locale); mutato[legame_risultato_locale + 3] = 1; casi_risultato_locale_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_risultato_locale); mutato[legame_risultato_locale + 4:legame_risultato_locale + 8] = (8).to_bytes(4, "little"); casi_risultato_locale_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_risultato_locale); mutato[riferimento_risultato_locale + 1] = 1; casi_risultato_locale_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_risultato_locale); mutato[riferimento_risultato_locale + 2] = 1; casi_risultato_locale_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_risultato_locale); mutato[riferimento_risultato_locale + 3] = 1; casi_risultato_locale_t0z.append(bytes(mutato))
    for indice, caso in enumerate(casi_risultato_locale_t0z):
        if interprete.call(
            "TalecRIG1RisultatoLocaleDaT0Z", [list(caso), len(caso)]
        ) != []:
            raise AssertionError(f"T0Z1 risultato locale ostile {indice} accettata")

    sorgente_parametro_risultato = (
        semantica.VETTORE_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_bytes()
    )
    procedure_parametro_risultato = semantica.tale.analizza(
        sorgente_parametro_risultato.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_parametro_risultato)
    documento_tale0_parametro_risultato = semantica.tale0_centrale(
        procedure_parametro_risultato
    )
    t0z_parametro_risultato_attesa = (
        tale0_semantica.codifica_risultato_interprocedurale(
            documento_tale0_parametro_risultato
        )
    )
    esito_diretto_parametro_risultato = bytes(interprete.call(
        "TalecParametroRisultatoDirettoFrontend",
        [list(sorgente_parametro_risultato), len(sorgente_parametro_risultato)],
    ))
    if (
        len(esito_diretto_parametro_risultato) < 12
        or u32(esito_diretto_parametro_risultato, 4) != 0
        or u32(esito_diretto_parametro_risultato, 8)
        != len(esito_diretto_parametro_risultato) - 12
    ):
        raise AssertionError("la parte anteriore Seed rifiuta il parametro risultato")
    t0z_parametro_risultato = esito_diretto_parametro_risultato[12:]
    if (
        len(t0z_parametro_risultato) != 179
        or t0z_parametro_risultato != t0z_parametro_risultato_attesa
    ):
        raise AssertionError("T0Z1 Seed del parametro risultato diversa dall'oracolo")
    rig1_parametro_risultato = bytes(interprete.call(
        "TalecRIG1ParametroRisultatoDaT0Z",
        [list(t0z_parametro_risultato), len(t0z_parametro_risultato)],
    ))
    ri_parametro_risultato = semantica.abbassa_ri(procedure_parametro_risultato)
    if (
        len(rig1_parametro_risultato) != 272
        or rig1_parametro_risultato
        != semantica.codifica_ri_binaria(ri_parametro_risultato)
        or semantica.esegui_ri(ri_parametro_risultato, "principale", ()) != 42
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_parametro_risultato), len(rig1_parametro_risultato)],
        ) != 1
    ):
        raise AssertionError("il parametro risultato Seed non conserva tipo e semantica")
    codice_parametro_risultato, simboli_parametro_risultato = (
        semantica.A64DaRI(ri_parametro_risultato).costruisci()
    )
    talo_parametro_risultato_atteso = semantica.tale.crea_talo(
        codice_parametro_risultato, simboli_parametro_risultato
    )
    talo_parametro_risultato = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_parametro_risultato), len(rig1_parametro_risultato)],
    ))
    macho_parametro_risultato = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_parametro_risultato), len(talo_parametro_risultato)],
    ))
    if (
        len(codice_parametro_risultato) != 324
        or talo_parametro_risultato != talo_parametro_risultato_atteso
        or macho_parametro_risultato
        != semantica.tale.crea_macho(codice_parametro_risultato)
    ):
        raise AssertionError("ABI composta Seed del parametro risultato diversa dall'oracolo")

    sorgente_parametro_risultato_successo = sorgente_parametro_risultato.replace(
        b"errore(7)", b"successo(24)", 1
    )
    procedure_parametro_risultato_successo = semantica.tale.analizza(
        sorgente_parametro_risultato_successo.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_parametro_risultato_successo)
    esito_diretto_parametro_risultato_successo = bytes(interprete.call(
        "TalecParametroRisultatoDirettoFrontend",
        [
            list(sorgente_parametro_risultato_successo),
            len(sorgente_parametro_risultato_successo),
        ],
    ))
    if (
        len(esito_diretto_parametro_risultato_successo) < 12
        or u32(esito_diretto_parametro_risultato_successo, 4) != 0
    ):
        raise AssertionError("la parte anteriore Seed rifiuta il parametro risultato di successo")
    t0z_parametro_risultato_successo = (
        esito_diretto_parametro_risultato_successo[12:]
    )
    rig1_parametro_risultato_successo = bytes(interprete.call(
        "TalecRIG1ParametroRisultatoDaT0Z",
        [
            list(t0z_parametro_risultato_successo),
            len(t0z_parametro_risultato_successo),
        ],
    ))
    ri_parametro_risultato_successo = semantica.abbassa_ri(
        procedure_parametro_risultato_successo
    )
    if (
        rig1_parametro_risultato_successo
        != semantica.codifica_ri_binaria(ri_parametro_risultato_successo)
        or semantica.esegui_ri(
            ri_parametro_risultato_successo, "principale", ()
        ) != 24
    ):
        raise AssertionError("il parametro risultato di successo non conserva 24")

    riferimento_parametro_risultato = t0z_parametro_risultato.find(
        b"\x0b\x04\x01\x00"
    )
    chiamata_parametro_risultato = t0z_parametro_risultato.find(
        b"\x0c\x01\x02\x00\x01\x04\x01\x01"
    )
    if riferimento_parametro_risultato < 0 or chiamata_parametro_risultato < 0:
        raise AssertionError("riferimento o chiamata composta assente dalla T0Z1")
    casi_parametro_risultato_t0z: list[bytes] = []
    mutato = bytearray(t0z_parametro_risultato); mutato[94] = 1; casi_parametro_risultato_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_parametro_risultato); mutato[riferimento_parametro_risultato + 1] = 1; casi_parametro_risultato_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_parametro_risultato); mutato[riferimento_parametro_risultato + 2] = 2; casi_parametro_risultato_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_parametro_risultato); mutato[chiamata_parametro_risultato + 5] = 1; casi_parametro_risultato_t0z.append(bytes(mutato))
    for indice, caso in enumerate(casi_parametro_risultato_t0z):
        if interprete.call(
            "TalecRIG1ParametroRisultatoDaT0Z", [list(caso), len(caso)]
        ) != []:
            raise AssertionError(f"T0Z1 parametro risultato ostile {indice} accettata")

    procedure_rig_parametro, blocchi_rig_parametro, _ = struttura_rig1(
        rig1_parametro_risultato
    )
    gestisce_rig = procedure_rig_parametro[2]
    firma_gestisce_rig = gestisce_rig + 7 + u16(
        rig1_parametro_risultato, gestisce_rig + 5
    )
    istruzione_parametro_rig = (
        blocchi_rig_parametro[2] + 9
        + u16(rig1_parametro_risultato, blocchi_rig_parametro[2] + 5)
    )
    casi_parametro_risultato_rig: list[bytes] = []
    mutato = bytearray(rig1_parametro_risultato); mutato[firma_gestisce_rig + 2] = 1; casi_parametro_risultato_rig.append(bytes(mutato))
    mutato = bytearray(rig1_parametro_risultato); mutato[istruzione_parametro_rig + 3] = 1; casi_parametro_risultato_rig.append(bytes(mutato))
    mutato = bytearray(rig1_parametro_risultato); mutato[istruzione_parametro_rig + 4] = 1; casi_parametro_risultato_rig.append(bytes(mutato))
    for indice, caso in enumerate(casi_parametro_risultato_rig):
        if interprete.call("ValidaRIG1Semantica", [list(caso), len(caso)]) != 0:
            raise AssertionError(f"RIG1 parametro risultato ostile {indice} accettata")

    sorgente_ripiego_parametro = (
        semantica.VETTORE_RIPIEGO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_bytes()
    )
    procedure_ripiego_parametro = semantica.tale.analizza(
        sorgente_ripiego_parametro.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_ripiego_parametro)
    documento_tale0_ripiego_parametro = semantica.tale0_centrale(
        procedure_ripiego_parametro
    )
    t0z_ripiego_parametro_attesa = (
        tale0_semantica.codifica_risultato_interprocedurale(
            documento_tale0_ripiego_parametro
        )
    )
    esito_diretto_ripiego_parametro = bytes(interprete.call(
        "TalecRipiegoParametroRisultatoDirettoFrontend",
        [list(sorgente_ripiego_parametro), len(sorgente_ripiego_parametro)],
    ))
    if (
        len(esito_diretto_ripiego_parametro) < 12
        or u32(esito_diretto_ripiego_parametro, 4) != 0
    ):
        raise AssertionError("la parte anteriore Seed rifiuta il ripiego parametro")
    t0z_ripiego_parametro = esito_diretto_ripiego_parametro[12:]
    if (
        len(t0z_ripiego_parametro) != 198
        or t0z_ripiego_parametro != t0z_ripiego_parametro_attesa
    ):
        raise AssertionError("T0Z1 Seed del ripiego parametro diversa dall'oracolo")
    rig1_ripiego_parametro = bytes(interprete.call(
        "TalecRIG1RipiegoParametroRisultatoDaT0Z",
        [list(t0z_ripiego_parametro), len(t0z_ripiego_parametro)],
    ))
    ri_ripiego_parametro = semantica.abbassa_ri(procedure_ripiego_parametro)
    if (
        len(rig1_ripiego_parametro) != 280
        or rig1_ripiego_parametro
        != semantica.codifica_ri_binaria(ri_ripiego_parametro)
        or semantica.esegui_ri(ri_ripiego_parametro, "principale", ()) != 42
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_ripiego_parametro), len(rig1_ripiego_parametro)],
        ) != 1
    ):
        raise AssertionError("il ripiego parametro Seed non conserva tipo e semantica")
    codice_ripiego_parametro, simboli_ripiego_parametro = (
        semantica.A64DaRI(ri_ripiego_parametro).costruisci()
    )
    talo_ripiego_parametro_atteso = semantica.tale.crea_talo(
        codice_ripiego_parametro, simboli_ripiego_parametro
    )
    talo_ripiego_parametro = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_ripiego_parametro), len(rig1_ripiego_parametro)],
    ))
    macho_ripiego_parametro = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_ripiego_parametro), len(talo_ripiego_parametro)],
    ))
    if (
        len(codice_ripiego_parametro) != 340
        or talo_ripiego_parametro != talo_ripiego_parametro_atteso
        or macho_ripiego_parametro
        != semantica.tale.crea_macho(codice_ripiego_parametro)
    ):
        raise AssertionError("ABI mista Seed del ripiego parametro diversa dall'oracolo")

    for etichetta, sorgente_variante, atteso in (
        (
            "successo",
            sorgente_ripiego_parametro.replace(b"errore(7)", b"successo(24)", 1),
            24,
        ),
        (
            "ripiego-37",
            sorgente_ripiego_parametro.replace(
                b"gestisce(esito, 42)", b"gestisce(esito, 37)", 1
            ),
            37,
        ),
    ):
        procedure_variante = semantica.tale.analizza(sorgente_variante.decode("utf-8"))
        semantica.tale.verifica_tipi(procedure_variante)
        esito_variante = bytes(interprete.call(
            "TalecRipiegoParametroRisultatoDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if len(esito_variante) < 12 or u32(esito_variante, 4) != 0:
            raise AssertionError(f"la parte anteriore rifiuta {etichetta}")
        t0z_variante = esito_variante[12:]
        rig1_variante = bytes(interprete.call(
            "TalecRIG1RipiegoParametroRisultatoDaT0Z",
            [list(t0z_variante), len(t0z_variante)],
        ))
        ri_variante = semantica.abbassa_ri(procedure_variante)
        if (
            rig1_variante != semantica.codifica_ri_binaria(ri_variante)
            or semantica.esegui_ri(ri_variante, "principale", ()) != atteso
        ):
            raise AssertionError(f"il ripiego parametro {etichetta} non conserva {atteso}")

    riferimento_esito_ripiego = t0z_ripiego_parametro.find(b"\x0b\x04\x01\x00")
    riferimento_ripiego = t0z_ripiego_parametro.find(b"\x0b\x01\x01\x01")
    chiamata_ripiego = t0z_ripiego_parametro.find(
        b"\x0c\x01\x02\x00\x02\x04\x01\x01\x02"
    )
    if min(riferimento_esito_ripiego, riferimento_ripiego, chiamata_ripiego) < 0:
        raise AssertionError("riferimenti o chiamata mista assenti dalla T0Z1")
    casi_ripiego_parametro_t0z: list[bytes] = []
    mutato = bytearray(t0z_ripiego_parametro); mutato[104] = 4; casi_ripiego_parametro_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_ripiego_parametro); mutato[riferimento_esito_ripiego + 1] = 1; casi_ripiego_parametro_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_ripiego_parametro); mutato[riferimento_ripiego + 3] = 0; casi_ripiego_parametro_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_ripiego_parametro); mutato[chiamata_ripiego + 4] = 1; casi_ripiego_parametro_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_ripiego_parametro); mutato[chiamata_ripiego + 6] = 4; casi_ripiego_parametro_t0z.append(bytes(mutato))
    for indice, caso in enumerate(casi_ripiego_parametro_t0z):
        if interprete.call(
            "TalecRIG1RipiegoParametroRisultatoDaT0Z", [list(caso), len(caso)]
        ) != []:
            raise AssertionError(f"T0Z1 ripiego parametro ostile {indice} accettata")

    procedure_rig_ripiego, blocchi_rig_ripiego, _ = struttura_rig1(
        rig1_ripiego_parametro
    )
    gestisce_rig_ripiego = procedure_rig_ripiego[2]
    firma_gestisce_ripiego = gestisce_rig_ripiego + 7 + u16(
        rig1_ripiego_parametro, gestisce_rig_ripiego + 5
    )
    blocco_errore_ripiego = blocchi_rig_ripiego[4]
    parametro_ripiego_rig = (
        blocco_errore_ripiego + 9
        + u16(rig1_ripiego_parametro, blocco_errore_ripiego + 5)
        + 5
    )
    casi_ripiego_parametro_rig: list[bytes] = []
    mutato = bytearray(rig1_ripiego_parametro); mutato[firma_gestisce_ripiego + 2] = 1; casi_ripiego_parametro_rig.append(bytes(mutato))
    mutato = bytearray(rig1_ripiego_parametro); mutato[firma_gestisce_ripiego + 3] = 4; casi_ripiego_parametro_rig.append(bytes(mutato))
    mutato = bytearray(rig1_ripiego_parametro); mutato[parametro_ripiego_rig + 3] = 4; casi_ripiego_parametro_rig.append(bytes(mutato))
    mutato = bytearray(rig1_ripiego_parametro); mutato[parametro_ripiego_rig + 4] = 0; casi_ripiego_parametro_rig.append(bytes(mutato))
    for indice, caso in enumerate(casi_ripiego_parametro_rig):
        if interprete.call("ValidaRIG1Semantica", [list(caso), len(caso)]) != 0:
            raise AssertionError(f"RIG1 ripiego parametro ostile {indice} accettata")

    sorgente_ripiego_calcolato = (
        semantica.VETTORE_RIPIEGO_CALCOLATO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_bytes()
    )
    procedure_ripiego_calcolato = semantica.tale.analizza(
        sorgente_ripiego_calcolato.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_ripiego_calcolato)
    documento_tale0_ripiego_calcolato = semantica.tale0_centrale(
        procedure_ripiego_calcolato
    )
    t0z_ripiego_calcolato_attesa = (
        tale0_semantica.codifica_risultato_interprocedurale(
            documento_tale0_ripiego_calcolato
        )
    )
    esito_diretto_ripiego_calcolato = bytes(interprete.call(
        "TalecRipiegoCalcolatoParametroRisultatoDirettoFrontend",
        [list(sorgente_ripiego_calcolato), len(sorgente_ripiego_calcolato)],
    ))
    if (
        len(esito_diretto_ripiego_calcolato) < 12
        or u32(esito_diretto_ripiego_calcolato, 4) != 0
    ):
        raise AssertionError("la parte anteriore Seed rifiuta il ripiego calcolato")
    t0z_ripiego_calcolato = esito_diretto_ripiego_calcolato[12:]
    if (
        len(t0z_ripiego_calcolato) != 233
        or t0z_ripiego_calcolato != t0z_ripiego_calcolato_attesa
    ):
        raise AssertionError("T0Z1 Seed del ripiego calcolato diversa dall'oracolo")
    rig1_ripiego_calcolato = bytes(interprete.call(
        "TalecRIG1RipiegoCalcolatoParametroRisultatoDaT0Z",
        [list(t0z_ripiego_calcolato), len(t0z_ripiego_calcolato)],
    ))
    ri_ripiego_calcolato = semantica.abbassa_ri(procedure_ripiego_calcolato)
    if (
        len(rig1_ripiego_calcolato) != 302
        or rig1_ripiego_calcolato
        != semantica.codifica_ri_binaria(ri_ripiego_calcolato)
        or semantica.esegui_ri(ri_ripiego_calcolato, "principale", ()) != 42
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_ripiego_calcolato), len(rig1_ripiego_calcolato)],
        ) != 1
    ):
        raise AssertionError("il ripiego calcolato Seed non conserva tipo e semantica")
    codice_ripiego_calcolato, simboli_ripiego_calcolato = (
        semantica.A64DaRI(ri_ripiego_calcolato).costruisci()
    )
    talo_ripiego_calcolato_atteso = semantica.tale.crea_talo(
        codice_ripiego_calcolato, simboli_ripiego_calcolato
    )
    talo_ripiego_calcolato = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_ripiego_calcolato), len(rig1_ripiego_calcolato)],
    ))
    macho_ripiego_calcolato = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_ripiego_calcolato), len(talo_ripiego_calcolato)],
    ))
    if (
        len(codice_ripiego_calcolato) != 380
        or len(talo_ripiego_calcolato) != 675
        or talo_ripiego_calcolato != talo_ripiego_calcolato_atteso
        or macho_ripiego_calcolato
        != semantica.tale.crea_macho(codice_ripiego_calcolato)
    ):
        raise AssertionError("ABI Seed del ripiego calcolato diversa dall'oracolo")

    for etichetta, sorgente_variante, atteso in (
        (
            "successo",
            sorgente_ripiego_calcolato.replace(b"errore(7)", b"successo(24)", 1),
            24,
        ),
        (
            "ripiego-37",
            sorgente_ripiego_calcolato.replace(
                b"gestisce(esito, 40, 2)", b"gestisce(esito, 35, 2)", 1
            ),
            37,
        ),
    ):
        procedure_variante = semantica.tale.analizza(sorgente_variante.decode("utf-8"))
        semantica.tale.verifica_tipi(procedure_variante)
        esito_variante = bytes(interprete.call(
            "TalecRipiegoCalcolatoParametroRisultatoDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if len(esito_variante) < 12 or u32(esito_variante, 4) != 0:
            raise AssertionError(f"la parte anteriore rifiuta {etichetta}")
        t0z_variante = esito_variante[12:]
        rig1_variante = bytes(interprete.call(
            "TalecRIG1RipiegoCalcolatoParametroRisultatoDaT0Z",
            [list(t0z_variante), len(t0z_variante)],
        ))
        ri_variante = semantica.abbassa_ri(procedure_variante)
        codice_variante, simboli_variante = semantica.A64DaRI(ri_variante).costruisci()
        talo_variante = bytes(interprete.call(
            "TalecRIG1BackendDiagnostico",
            [list(rig1_variante), len(rig1_variante)],
        ))
        if (
            t0z_variante
            != tale0_semantica.codifica_risultato_interprocedurale(
                semantica.tale0_centrale(procedure_variante)
            )
            or rig1_variante != semantica.codifica_ri_binaria(ri_variante)
            or semantica.esegui_ri(ri_variante, "principale", ()) != atteso
            or talo_variante != semantica.tale.crea_talo(codice_variante, simboli_variante)
        ):
            raise AssertionError(f"il ripiego calcolato {etichetta} non conserva {atteso}")

    parametro_incremento = t0z_ripiego_calcolato.find(b"\x0a\x00incremento\x01")
    riferimento_base_calcolato = t0z_ripiego_calcolato.find(b"\x0b\x01\x01\x01")
    riferimento_incremento_calcolato = t0z_ripiego_calcolato.find(b"\x0b\x01\x01\x02")
    somma_ripiego_calcolato = t0z_ripiego_calcolato.find(b"\x0d\x01\x01\x02")
    chiamata_ripiego_calcolato = t0z_ripiego_calcolato.find(
        b"\x0c\x01\x02\x00\x03\x04\x01\x01\x01\x03"
    )
    if min(
        parametro_incremento, riferimento_base_calcolato,
        riferimento_incremento_calcolato, somma_ripiego_calcolato,
        chiamata_ripiego_calcolato,
    ) < 0:
        raise AssertionError("struttura del ripiego calcolato assente dalla T0Z1")
    casi_ripiego_calcolato_t0z: list[bytes] = []
    mutato = bytearray(t0z_ripiego_calcolato); mutato[parametro_incremento + 12] = 4; casi_ripiego_calcolato_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_ripiego_calcolato); mutato[riferimento_base_calcolato + 3] = 0; casi_ripiego_calcolato_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_ripiego_calcolato); mutato[riferimento_incremento_calcolato + 3] = 3; casi_ripiego_calcolato_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_ripiego_calcolato); mutato[somma_ripiego_calcolato + 2] = 2; casi_ripiego_calcolato_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_ripiego_calcolato); mutato[chiamata_ripiego_calcolato + 4] = 2; casi_ripiego_calcolato_t0z.append(bytes(mutato))
    for indice, caso in enumerate(casi_ripiego_calcolato_t0z):
        if interprete.call(
            "TalecRIG1RipiegoCalcolatoParametroRisultatoDaT0Z",
            [list(caso), len(caso)],
        ) != []:
            raise AssertionError(f"T0Z1 ripiego calcolato ostile {indice} accettata")

    procedure_rig_calcolato, blocchi_rig_calcolato, _ = struttura_rig1(
        rig1_ripiego_calcolato
    )
    gestisce_rig_calcolato = procedure_rig_calcolato[2]
    firma_gestisce_calcolato = gestisce_rig_calcolato + 7 + u16(
        rig1_ripiego_calcolato, gestisce_rig_calcolato + 5
    )
    blocco_errore_calcolato = blocchi_rig_calcolato[4]
    prima_istruzione_errore = (
        blocco_errore_calcolato + 9
        + u16(rig1_ripiego_calcolato, blocco_errore_calcolato + 5)
    )
    parametro_base_rig = prima_istruzione_errore + 5
    parametro_incremento_rig = parametro_base_rig + 5
    somma_ripiego_rig = parametro_incremento_rig + 5
    restituzione_ripiego_rig = somma_ripiego_rig + 9
    casi_ripiego_calcolato_rig: list[bytes] = []
    mutato = bytearray(rig1_ripiego_calcolato); mutato[firma_gestisce_calcolato + 3] = 4; casi_ripiego_calcolato_rig.append(bytes(mutato))
    mutato = bytearray(rig1_ripiego_calcolato); mutato[parametro_base_rig + 4] = 0; casi_ripiego_calcolato_rig.append(bytes(mutato))
    mutato = bytearray(rig1_ripiego_calcolato); mutato[parametro_incremento_rig + 3] = 4; casi_ripiego_calcolato_rig.append(bytes(mutato))
    mutato = bytearray(rig1_ripiego_calcolato); mutato[somma_ripiego_rig + 4:somma_ripiego_rig + 6] = (9).to_bytes(2, "little"); casi_ripiego_calcolato_rig.append(bytes(mutato))
    mutato = bytearray(rig1_ripiego_calcolato); mutato[restituzione_ripiego_rig + 1:restituzione_ripiego_rig + 3] = (9).to_bytes(2, "little"); casi_ripiego_calcolato_rig.append(bytes(mutato))
    for indice, caso in enumerate(casi_ripiego_calcolato_rig):
        if interprete.call("ValidaRIG1Semantica", [list(caso), len(caso)]) != 0:
            raise AssertionError(f"RIG1 ripiego calcolato ostile {indice} accettata")

    sorgente_ripiego_locale_calcolato = (
        semantica.VETTORE_RIPIEGO_LOCALE_CALCOLATO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_bytes()
    )
    procedure_ripiego_locale_calcolato = semantica.tale.analizza(
        sorgente_ripiego_locale_calcolato.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_ripiego_locale_calcolato)
    documento_tale0_ripiego_locale_calcolato = semantica.tale0_centrale(
        procedure_ripiego_locale_calcolato
    )
    t0z_ripiego_locale_calcolato_attesa = (
        tale0_semantica.codifica_risultato_interprocedurale(
            documento_tale0_ripiego_locale_calcolato
        )
    )
    esito_diretto_ripiego_locale_calcolato = bytes(interprete.call(
        "TalecRipiegoLocaleCalcolatoParametroRisultatoDirettoFrontend",
        [
            list(sorgente_ripiego_locale_calcolato),
            len(sorgente_ripiego_locale_calcolato),
        ],
    ))
    if (
        len(esito_diretto_ripiego_locale_calcolato) < 12
        or u32(esito_diretto_ripiego_locale_calcolato, 4) != 0
    ):
        raise AssertionError(
            "la parte anteriore Seed rifiuta il ripiego locale calcolato"
        )
    t0z_ripiego_locale_calcolato = esito_diretto_ripiego_locale_calcolato[12:]
    if (
        len(t0z_ripiego_locale_calcolato) != 249
        or t0z_ripiego_locale_calcolato
        != t0z_ripiego_locale_calcolato_attesa
    ):
        raise AssertionError(
            "T0Z1 Seed del ripiego locale calcolato diversa dall'oracolo"
        )
    rig1_ripiego_locale_calcolato = bytes(interprete.call(
        "TalecRIG1RipiegoLocaleCalcolatoParametroRisultatoDaT0Z",
        [list(t0z_ripiego_locale_calcolato), len(t0z_ripiego_locale_calcolato)],
    ))
    ri_ripiego_locale_calcolato = semantica.abbassa_ri(
        procedure_ripiego_locale_calcolato
    )
    if (
        len(rig1_ripiego_locale_calcolato) != 302
        or rig1_ripiego_locale_calcolato
        != semantica.codifica_ri_binaria(ri_ripiego_locale_calcolato)
        or rig1_ripiego_locale_calcolato != rig1_ripiego_calcolato
        or semantica.esegui_ri(
            ri_ripiego_locale_calcolato, "principale", ()
        ) != 42
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_ripiego_locale_calcolato), len(rig1_ripiego_locale_calcolato)],
        ) != 1
    ):
        raise AssertionError(
            "il ripiego locale calcolato Seed non conserva tipo e semantica"
        )
    codice_ripiego_locale_calcolato, simboli_ripiego_locale_calcolato = (
        semantica.A64DaRI(ri_ripiego_locale_calcolato).costruisci()
    )
    talo_ripiego_locale_calcolato = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_ripiego_locale_calcolato), len(rig1_ripiego_locale_calcolato)],
    ))
    macho_ripiego_locale_calcolato = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_ripiego_locale_calcolato), len(talo_ripiego_locale_calcolato)],
    ))
    if (
        len(codice_ripiego_locale_calcolato) != 380
        or codice_ripiego_locale_calcolato != codice_ripiego_calcolato
        or len(talo_ripiego_locale_calcolato) != 675
        or talo_ripiego_locale_calcolato != talo_ripiego_calcolato
        or talo_ripiego_locale_calcolato
        != semantica.tale.crea_talo(
            codice_ripiego_locale_calcolato, simboli_ripiego_locale_calcolato
        )
        or macho_ripiego_locale_calcolato != macho_ripiego_calcolato
        or macho_ripiego_locale_calcolato
        != semantica.tale.crea_macho(codice_ripiego_locale_calcolato)
    ):
        raise AssertionError(
            "ABI Seed del ripiego locale calcolato diversa dall'oracolo"
        )

    for etichetta, sorgente_variante, atteso in (
        (
            "successo",
            sorgente_ripiego_locale_calcolato.replace(
                b"errore(7)", b"successo(24)", 1
            ),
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
        procedure_variante = semantica.tale.analizza(
            sorgente_variante.decode("utf-8")
        )
        semantica.tale.verifica_tipi(procedure_variante)
        esito_variante = bytes(interprete.call(
            "TalecRipiegoLocaleCalcolatoParametroRisultatoDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if len(esito_variante) < 12 or u32(esito_variante, 4) != 0:
            raise AssertionError(
                f"la parte anteriore locale rifiuta {etichetta}"
            )
        t0z_variante = esito_variante[12:]
        rig1_variante = bytes(interprete.call(
            "TalecRIG1RipiegoLocaleCalcolatoParametroRisultatoDaT0Z",
            [list(t0z_variante), len(t0z_variante)],
        ))
        ri_variante = semantica.abbassa_ri(procedure_variante)
        codice_variante, simboli_variante = semantica.A64DaRI(
            ri_variante
        ).costruisci()
        talo_variante = bytes(interprete.call(
            "TalecRIG1BackendDiagnostico",
            [list(rig1_variante), len(rig1_variante)],
        ))
        if (
            t0z_variante
            != tale0_semantica.codifica_risultato_interprocedurale(
                semantica.tale0_centrale(procedure_variante)
            )
            or rig1_variante != semantica.codifica_ri_binaria(ri_variante)
            or semantica.esegui_ri(ri_variante, "principale", ()) != atteso
            or talo_variante
            != semantica.tale.crea_talo(codice_variante, simboli_variante)
        ):
            raise AssertionError(
                f"il ripiego locale calcolato {etichetta} non conserva {atteso}"
            )

    legame_ripiego_locale = t0z_ripiego_locale_calcolato.find(
        b"\x12\x01\x01\x00"
    )
    somma_ripiego_locale = t0z_ripiego_locale_calcolato.find(
        b"\x0d\x01\x01\x02", legame_ripiego_locale
    )
    riferimento_ripiego_locale = t0z_ripiego_locale_calcolato.find(
        b"\x13\x01\x02\x00", legame_ripiego_locale
    )
    chiamata_ripiego_locale = t0z_ripiego_locale_calcolato.find(
        b"\x0c\x01\x02\x00\x03\x04\x01\x01\x01\x03"
    )
    if min(
        legame_ripiego_locale,
        somma_ripiego_locale,
        riferimento_ripiego_locale,
        chiamata_ripiego_locale,
    ) < 0:
        raise AssertionError(
            "struttura del ripiego locale calcolato assente dalla T0Z1"
        )
    casi_ripiego_locale_calcolato_t0z: list[bytes] = []
    mutato = bytearray(t0z_ripiego_locale_calcolato); mutato[legame_ripiego_locale + 1] = 4; casi_ripiego_locale_calcolato_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_ripiego_locale_calcolato); mutato[legame_ripiego_locale + 3] = 1; casi_ripiego_locale_calcolato_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_ripiego_locale_calcolato); mutato[somma_ripiego_locale + 2] = 2; casi_ripiego_locale_calcolato_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_ripiego_locale_calcolato); mutato[riferimento_ripiego_locale + 2] = 1; casi_ripiego_locale_calcolato_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_ripiego_locale_calcolato); mutato[chiamata_ripiego_locale + 4] = 2; casi_ripiego_locale_calcolato_t0z.append(bytes(mutato))
    for indice, caso in enumerate(casi_ripiego_locale_calcolato_t0z):
        if interprete.call(
            "TalecRIG1RipiegoLocaleCalcolatoParametroRisultatoDaT0Z",
            [list(caso), len(caso)],
        ) != []:
            raise AssertionError(
                f"T0Z1 ripiego locale calcolato ostile {indice} accettata"
            )

    casi_ripiego_locale_calcolato_rig: list[bytes] = []
    mutato = bytearray(rig1_ripiego_locale_calcolato); mutato[firma_gestisce_calcolato + 3] = 4; casi_ripiego_locale_calcolato_rig.append(bytes(mutato))
    mutato = bytearray(rig1_ripiego_locale_calcolato); mutato[parametro_base_rig + 4] = 0; casi_ripiego_locale_calcolato_rig.append(bytes(mutato))
    mutato = bytearray(rig1_ripiego_locale_calcolato); mutato[parametro_incremento_rig + 3] = 4; casi_ripiego_locale_calcolato_rig.append(bytes(mutato))
    mutato = bytearray(rig1_ripiego_locale_calcolato); mutato[somma_ripiego_rig + 4:somma_ripiego_rig + 6] = (9).to_bytes(2, "little"); casi_ripiego_locale_calcolato_rig.append(bytes(mutato))
    mutato = bytearray(rig1_ripiego_locale_calcolato); mutato[restituzione_ripiego_rig + 1:restituzione_ripiego_rig + 3] = (9).to_bytes(2, "little"); casi_ripiego_locale_calcolato_rig.append(bytes(mutato))
    for indice, caso in enumerate(casi_ripiego_locale_calcolato_rig):
        if interprete.call("ValidaRIG1Semantica", [list(caso), len(caso)]) != 0:
            raise AssertionError(
                f"RIG1 ripiego locale calcolato ostile {indice} accettata"
            )

    sorgente_due_legami_ripiego = (
        semantica.VETTORE_DUE_LEGAMI_RIPIEGO_CALCOLATO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_bytes()
    )
    procedure_due_legami_ripiego = semantica.tale.analizza(
        sorgente_due_legami_ripiego.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_due_legami_ripiego)
    t0z_due_legami_ripiego_attesa = tale0_semantica.codifica_risultato_interprocedurale(
        semantica.tale0_centrale(procedure_due_legami_ripiego)
    )
    esito_diretto_due_legami_ripiego = bytes(interprete.call(
        "TalecDueLegamiRipiegoCalcolatoParametroRisultatoDirettoFrontend",
        [list(sorgente_due_legami_ripiego), len(sorgente_due_legami_ripiego)],
    ))
    if (
        len(esito_diretto_due_legami_ripiego) < 12
        or u32(esito_diretto_due_legami_ripiego, 4) != 0
    ):
        raise AssertionError("la parte anteriore Seed rifiuta i due legami di ripiego")
    t0z_due_legami_ripiego = esito_diretto_due_legami_ripiego[12:]
    if (
        len(t0z_due_legami_ripiego) != 265
        or t0z_due_legami_ripiego != t0z_due_legami_ripiego_attesa
    ):
        raise AssertionError("T0Z1 Seed dei due legami diversa dall'oracolo")
    rig1_due_legami_ripiego = bytes(interprete.call(
        "TalecRIG1DueLegamiRipiegoCalcolatoParametroRisultatoDaT0Z",
        [list(t0z_due_legami_ripiego), len(t0z_due_legami_ripiego)],
    ))
    ri_due_legami_ripiego = semantica.abbassa_ri(procedure_due_legami_ripiego)
    if (
        len(rig1_due_legami_ripiego) != 302
        or rig1_due_legami_ripiego != semantica.codifica_ri_binaria(ri_due_legami_ripiego)
        or rig1_due_legami_ripiego != rig1_ripiego_locale_calcolato
        or semantica.esegui_ri(ri_due_legami_ripiego, "principale", ()) != 42
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_due_legami_ripiego), len(rig1_due_legami_ripiego)],
        ) != 1
    ):
        raise AssertionError("i due legami Seed non conservano tipo e semantica")
    codice_due_legami_ripiego, simboli_due_legami_ripiego = (
        semantica.A64DaRI(ri_due_legami_ripiego).costruisci()
    )
    talo_due_legami_ripiego = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_due_legami_ripiego), len(rig1_due_legami_ripiego)],
    ))
    macho_due_legami_ripiego = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_due_legami_ripiego), len(talo_due_legami_ripiego)],
    ))
    if (
        codice_due_legami_ripiego != codice_ripiego_locale_calcolato
        or talo_due_legami_ripiego != talo_ripiego_locale_calcolato
        or talo_due_legami_ripiego != semantica.tale.crea_talo(
            codice_due_legami_ripiego, simboli_due_legami_ripiego
        )
        or macho_due_legami_ripiego != macho_ripiego_locale_calcolato
        or macho_due_legami_ripiego != semantica.tale.crea_macho(codice_due_legami_ripiego)
    ):
        raise AssertionError("ABI Seed dei due legami diversa dall'oracolo")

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
        semantica.tale.verifica_tipi(procedure_variante)
        esito_variante = bytes(interprete.call(
            "TalecDueLegamiRipiegoCalcolatoParametroRisultatoDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if len(esito_variante) < 12 or u32(esito_variante, 4) != 0:
            raise AssertionError(f"la parte anteriore dei due legami rifiuta {etichetta}")
        t0z_variante = esito_variante[12:]
        rig1_variante = bytes(interprete.call(
            "TalecRIG1DueLegamiRipiegoCalcolatoParametroRisultatoDaT0Z",
            [list(t0z_variante), len(t0z_variante)],
        ))
        ri_variante = semantica.abbassa_ri(procedure_variante)
        codice_variante, simboli_variante = semantica.A64DaRI(ri_variante).costruisci()
        talo_variante = bytes(interprete.call(
            "TalecRIG1BackendDiagnostico", [list(rig1_variante), len(rig1_variante)]
        ))
        if (
            t0z_variante != tale0_semantica.codifica_risultato_interprocedurale(
                semantica.tale0_centrale(procedure_variante)
            )
            or rig1_variante != semantica.codifica_ri_binaria(ri_variante)
            or semantica.esegui_ri(ri_variante, "principale", ()) != atteso
            or talo_variante != semantica.tale.crea_talo(codice_variante, simboli_variante)
        ):
            raise AssertionError(f"i due legami {etichetta} non conservano {atteso}")

    legame_parziale = t0z_due_legami_ripiego.find(b"\x12\x01\x01\x00")
    legame_ripiego_due = t0z_due_legami_ripiego.find(
        b"\x12\x01\x01\x01", legame_parziale + 1
    )
    riferimento_parziale = t0z_due_legami_ripiego.find(
        b"\x13\x01\x02\x00", legame_ripiego_due
    )
    riferimento_ripiego_due = t0z_due_legami_ripiego.find(
        b"\x13\x01\x02\x01", riferimento_parziale + 1
    )
    chiamata_due = t0z_due_legami_ripiego.find(
        b"\x0c\x01\x02\x00\x03\x04\x01\x01\x01\x03"
    )
    if min(legame_parziale, legame_ripiego_due, riferimento_parziale, riferimento_ripiego_due, chiamata_due) < 0:
        raise AssertionError("struttura dei due legami assente dalla T0Z1")
    casi_due_legami_t0z: list[bytes] = []
    mutato = bytearray(t0z_due_legami_ripiego); mutato[legame_parziale + 1] = 4; casi_due_legami_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_due_legami_ripiego); mutato[legame_parziale + 3] = 1; casi_due_legami_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_due_legami_ripiego); mutato[legame_ripiego_due + 3] = 0; casi_due_legami_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_due_legami_ripiego); mutato[riferimento_parziale + 2] = 1; casi_due_legami_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_due_legami_ripiego); mutato[chiamata_due + 4] = 2; casi_due_legami_t0z.append(bytes(mutato))
    for indice, caso in enumerate(casi_due_legami_t0z):
        if interprete.call(
            "TalecRIG1DueLegamiRipiegoCalcolatoParametroRisultatoDaT0Z",
            [list(caso), len(caso)],
        ) != []:
            raise AssertionError(f"T0Z1 due legami ostile {indice} accettata")

    casi_due_legami_rig: list[bytes] = []
    mutato = bytearray(rig1_due_legami_ripiego); mutato[firma_gestisce_calcolato + 3] = 4; casi_due_legami_rig.append(bytes(mutato))
    mutato = bytearray(rig1_due_legami_ripiego); mutato[parametro_base_rig + 4] = 0; casi_due_legami_rig.append(bytes(mutato))
    mutato = bytearray(rig1_due_legami_ripiego); mutato[parametro_incremento_rig + 3] = 4; casi_due_legami_rig.append(bytes(mutato))
    mutato = bytearray(rig1_due_legami_ripiego); mutato[somma_ripiego_rig + 4:somma_ripiego_rig + 6] = (9).to_bytes(2, "little"); casi_due_legami_rig.append(bytes(mutato))
    mutato = bytearray(rig1_due_legami_ripiego); mutato[restituzione_ripiego_rig + 1:restituzione_ripiego_rig + 3] = (9).to_bytes(2, "little"); casi_due_legami_rig.append(bytes(mutato))
    for indice, caso in enumerate(casi_due_legami_rig):
        if interprete.call("ValidaRIG1Semantica", [list(caso), len(caso)]) != 0:
            raise AssertionError(f"RIG1 due legami ostile {indice} accettata")

    sorgente_due_calcoli_ripiego = (
        semantica.VETTORE_DUE_CALCOLI_RIPIEGO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_bytes()
    )
    procedure_due_calcoli_ripiego = semantica.tale.analizza(
        sorgente_due_calcoli_ripiego.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_due_calcoli_ripiego)
    t0z_due_calcoli_ripiego_attesa = tale0_semantica.codifica_risultato_interprocedurale(
        semantica.tale0_centrale(procedure_due_calcoli_ripiego)
    )
    esito_diretto_due_calcoli_ripiego = bytes(interprete.call(
        "TalecDueCalcoliRipiegoParametroRisultatoDirettoFrontend",
        [list(sorgente_due_calcoli_ripiego), len(sorgente_due_calcoli_ripiego)],
    ))
    if (
        len(esito_diretto_due_calcoli_ripiego) < 12
        or u32(esito_diretto_due_calcoli_ripiego, 4) != 0
    ):
        raise AssertionError("la parte anteriore Seed rifiuta i due calcoli di ripiego")
    t0z_due_calcoli_ripiego = esito_diretto_due_calcoli_ripiego[12:]
    if (
        len(t0z_due_calcoli_ripiego) != 281
        or t0z_due_calcoli_ripiego != t0z_due_calcoli_ripiego_attesa
    ):
        raise AssertionError("T0Z1 Seed dei due calcoli diversa dall'oracolo")
    rig1_due_calcoli_ripiego = bytes(interprete.call(
        "TalecRIG1DueCalcoliRipiegoParametroRisultatoDaT0Z",
        [list(t0z_due_calcoli_ripiego), len(t0z_due_calcoli_ripiego)],
    ))
    ri_due_calcoli_ripiego = semantica.abbassa_ri(procedure_due_calcoli_ripiego)
    if (
        len(rig1_due_calcoli_ripiego) != 310
        or rig1_due_calcoli_ripiego != semantica.codifica_ri_binaria(ri_due_calcoli_ripiego)
        or semantica.esegui_ri(ri_due_calcoli_ripiego, "principale", ()) != 42
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_due_calcoli_ripiego), len(rig1_due_calcoli_ripiego)],
        ) != 1
    ):
        raise AssertionError("i due calcoli Seed non conservano tipo e semantica")
    codice_due_calcoli_ripiego, simboli_due_calcoli_ripiego = (
        semantica.A64DaRI(ri_due_calcoli_ripiego).costruisci()
    )
    talo_due_calcoli_ripiego = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_due_calcoli_ripiego), len(rig1_due_calcoli_ripiego)],
    ))
    macho_due_calcoli_ripiego = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_due_calcoli_ripiego), len(talo_due_calcoli_ripiego)],
    ))
    if (
        len(codice_due_calcoli_ripiego) != 396
        or len(talo_due_calcoli_ripiego) != 691
        or talo_due_calcoli_ripiego != semantica.tale.crea_talo(
            codice_due_calcoli_ripiego, simboli_due_calcoli_ripiego
        )
        or macho_due_calcoli_ripiego != semantica.tale.crea_macho(
            codice_due_calcoli_ripiego
        )
    ):
        raise AssertionError("ABI Seed dei due calcoli diversa dall'oracolo")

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
        semantica.tale.verifica_tipi(procedure_variante)
        esito_variante = bytes(interprete.call(
            "TalecDueCalcoliRipiegoParametroRisultatoDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if len(esito_variante) < 12 or u32(esito_variante, 4) != 0:
            raise AssertionError(f"la parte anteriore dei due calcoli rifiuta {etichetta}")
        t0z_variante = esito_variante[12:]
        rig1_variante = bytes(interprete.call(
            "TalecRIG1DueCalcoliRipiegoParametroRisultatoDaT0Z",
            [list(t0z_variante), len(t0z_variante)],
        ))
        ri_variante = semantica.abbassa_ri(procedure_variante)
        codice_variante, simboli_variante = semantica.A64DaRI(ri_variante).costruisci()
        talo_variante = bytes(interprete.call(
            "TalecRIG1BackendDiagnostico", [list(rig1_variante), len(rig1_variante)]
        ))
        if (
            t0z_variante != tale0_semantica.codifica_risultato_interprocedurale(
                semantica.tale0_centrale(procedure_variante)
            )
            or rig1_variante != semantica.codifica_ri_binaria(ri_variante)
            or semantica.esegui_ri(ri_variante, "principale", ()) != atteso
            or talo_variante != semantica.tale.crea_talo(codice_variante, simboli_variante)
        ):
            raise AssertionError(f"i due calcoli {etichetta} non conservano {atteso}")

    legame_parziale_due_calcoli = t0z_due_calcoli_ripiego.find(b"\x12\x01\x01\x00")
    legame_ripiego_due_calcoli = t0z_due_calcoli_ripiego.find(
        b"\x12\x01\x01\x01", legame_parziale_due_calcoli + 1
    )
    prima_somma_t0z_due_calcoli = t0z_due_calcoli_ripiego.find(b"\x0d\x01\x01\x02")
    seconda_somma_t0z_due_calcoli = t0z_due_calcoli_ripiego.find(
        b"\x0d\x01\x01\x02", prima_somma_t0z_due_calcoli + 1
    )
    riferimento_parziale_due_calcoli = t0z_due_calcoli_ripiego.find(
        b"\x13\x01\x02\x00", seconda_somma_t0z_due_calcoli
    )
    chiamata_due_calcoli = t0z_due_calcoli_ripiego.find(
        b"\x0c\x01\x02\x00\x03\x04\x01\x01\x01\x03"
    )
    if min(
        legame_parziale_due_calcoli, legame_ripiego_due_calcoli,
        prima_somma_t0z_due_calcoli, seconda_somma_t0z_due_calcoli,
        riferimento_parziale_due_calcoli, chiamata_due_calcoli,
    ) < 0:
        raise AssertionError("struttura dei due calcoli assente dalla T0Z1")
    casi_due_calcoli_t0z: list[bytes] = []
    mutato = bytearray(t0z_due_calcoli_ripiego); mutato[legame_parziale_due_calcoli + 1] = 4; casi_due_calcoli_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_due_calcoli_ripiego); mutato[legame_ripiego_due_calcoli + 3] = 0; casi_due_calcoli_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_due_calcoli_ripiego); mutato[prima_somma_t0z_due_calcoli + 2] = 2; casi_due_calcoli_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_due_calcoli_ripiego); mutato[seconda_somma_t0z_due_calcoli + 3] = 1; casi_due_calcoli_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_due_calcoli_ripiego); mutato[riferimento_parziale_due_calcoli + 2] = 1; casi_due_calcoli_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_due_calcoli_ripiego); mutato[chiamata_due_calcoli + 4] = 2; casi_due_calcoli_t0z.append(bytes(mutato))
    for indice, caso in enumerate(casi_due_calcoli_t0z):
        if interprete.call(
            "TalecRIG1DueCalcoliRipiegoParametroRisultatoDaT0Z",
            [list(caso), len(caso)],
        ) != []:
            raise AssertionError(f"T0Z1 due calcoli ostile {indice} accettata")

    prima_somma_rig_due_calcoli = rig1_due_calcoli_ripiego.find(
        b"\x03\x05\x00\x01\x03\x00\x04\x00"
    )
    seconda_somma_rig_due_calcoli = rig1_due_calcoli_ripiego.find(
        b"\x03\x06\x00\x01\x05\x00\x04\x00"
    )
    restituzione_rig_due_calcoli = rig1_due_calcoli_ripiego.find(
        b"\x09\x06\x00", seconda_somma_rig_due_calcoli
    )
    if min(prima_somma_rig_due_calcoli, seconda_somma_rig_due_calcoli, restituzione_rig_due_calcoli) < 0:
        raise AssertionError("due somme dipendenti assenti dalla RIG1")
    casi_due_calcoli_rig: list[bytes] = []
    mutato = bytearray(rig1_due_calcoli_ripiego); mutato[firma_gestisce_calcolato + 3] = 4; casi_due_calcoli_rig.append(bytes(mutato))
    mutato = bytearray(rig1_due_calcoli_ripiego); mutato[parametro_incremento_rig + 3] = 4; casi_due_calcoli_rig.append(bytes(mutato))
    mutato = bytearray(rig1_due_calcoli_ripiego); mutato[prima_somma_rig_due_calcoli + 4:prima_somma_rig_due_calcoli + 6] = (9).to_bytes(2, "little"); casi_due_calcoli_rig.append(bytes(mutato))
    mutato = bytearray(rig1_due_calcoli_ripiego); mutato[seconda_somma_rig_due_calcoli + 4:seconda_somma_rig_due_calcoli + 6] = (9).to_bytes(2, "little"); casi_due_calcoli_rig.append(bytes(mutato))
    mutato = bytearray(rig1_due_calcoli_ripiego); mutato[seconda_somma_rig_due_calcoli + 1:seconda_somma_rig_due_calcoli + 3] = (5).to_bytes(2, "little"); casi_due_calcoli_rig.append(bytes(mutato))
    mutato = bytearray(rig1_due_calcoli_ripiego); mutato[restituzione_rig_due_calcoli + 1:restituzione_rig_due_calcoli + 3] = (9).to_bytes(2, "little"); casi_due_calcoli_rig.append(bytes(mutato))
    for indice, caso in enumerate(casi_due_calcoli_rig):
        if interprete.call("ValidaRIG1Semantica", [list(caso), len(caso)]) != 0:
            raise AssertionError(f"RIG1 due calcoli ostile {indice} accettata")

    sorgente_riuso_locale_ripiego = (
        semantica.VETTORE_RIUSO_LOCALE_RIPIEGO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_bytes()
    )
    procedure_riuso_locale_ripiego = semantica.tale.analizza(
        sorgente_riuso_locale_ripiego.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_riuso_locale_ripiego)
    t0z_riuso_locale_ripiego_attesa = tale0_semantica.codifica_risultato_interprocedurale(
        semantica.tale0_centrale(procedure_riuso_locale_ripiego)
    )
    esito_diretto_riuso_locale_ripiego = bytes(interprete.call(
        "TalecRiusoLocaleRipiegoParametroRisultatoDirettoFrontend",
        [list(sorgente_riuso_locale_ripiego), len(sorgente_riuso_locale_ripiego)],
    ))
    if (
        len(esito_diretto_riuso_locale_ripiego) < 12
        or u32(esito_diretto_riuso_locale_ripiego, 4) != 0
    ):
        raise AssertionError("la parte anteriore Seed rifiuta il riuso locale")
    t0z_riuso_locale_ripiego = esito_diretto_riuso_locale_ripiego[12:]
    if (
        len(t0z_riuso_locale_ripiego) != 313
        or t0z_riuso_locale_ripiego != t0z_riuso_locale_ripiego_attesa
    ):
        raise AssertionError("T0Z1 Seed del riuso locale diversa dall'oracolo")
    rig1_riuso_locale_ripiego = bytes(interprete.call(
        "TalecRIG1RiusoLocaleRipiegoParametroRisultatoDaT0Z",
        [list(t0z_riuso_locale_ripiego), len(t0z_riuso_locale_ripiego)],
    ))
    ri_riuso_locale_ripiego = semantica.abbassa_ri(procedure_riuso_locale_ripiego)
    if (
        len(rig1_riuso_locale_ripiego) != 318
        or rig1_riuso_locale_ripiego != semantica.codifica_ri_binaria(ri_riuso_locale_ripiego)
        or semantica.esegui_ri(ri_riuso_locale_ripiego, "principale", ()) != 42
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_riuso_locale_ripiego), len(rig1_riuso_locale_ripiego)],
        ) != 1
    ):
        raise AssertionError("il riuso locale Seed non conserva tipo e semantica")
    codice_riuso_locale_ripiego, simboli_riuso_locale_ripiego = (
        semantica.A64DaRI(ri_riuso_locale_ripiego).costruisci()
    )
    talo_riuso_locale_ripiego = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_riuso_locale_ripiego), len(rig1_riuso_locale_ripiego)],
    ))
    macho_riuso_locale_ripiego = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_riuso_locale_ripiego), len(talo_riuso_locale_ripiego)],
    ))
    if (
        len(codice_riuso_locale_ripiego) != 412
        or len(talo_riuso_locale_ripiego) != 707
        or talo_riuso_locale_ripiego != semantica.tale.crea_talo(
            codice_riuso_locale_ripiego, simboli_riuso_locale_ripiego
        )
        or macho_riuso_locale_ripiego != semantica.tale.crea_macho(
            codice_riuso_locale_ripiego
        )
    ):
        raise AssertionError("ABI Seed del riuso locale diversa dall'oracolo")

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
        semantica.tale.verifica_tipi(procedure_variante)
        esito_variante = bytes(interprete.call(
            "TalecRiusoLocaleRipiegoParametroRisultatoDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if len(esito_variante) < 12 or u32(esito_variante, 4) != 0:
            raise AssertionError(f"la parte anteriore del riuso locale rifiuta {etichetta}")
        t0z_variante = esito_variante[12:]
        rig1_variante = bytes(interprete.call(
            "TalecRIG1RiusoLocaleRipiegoParametroRisultatoDaT0Z",
            [list(t0z_variante), len(t0z_variante)],
        ))
        ri_variante = semantica.abbassa_ri(procedure_variante)
        codice_variante, simboli_variante = semantica.A64DaRI(ri_variante).costruisci()
        talo_variante = bytes(interprete.call(
            "TalecRIG1BackendDiagnostico", [list(rig1_variante), len(rig1_variante)]
        ))
        if (
            t0z_variante != tale0_semantica.codifica_risultato_interprocedurale(
                semantica.tale0_centrale(procedure_variante)
            )
            or rig1_variante != semantica.codifica_ri_binaria(ri_variante)
            or semantica.esegui_ri(ri_variante, "principale", ()) != atteso
            or talo_variante != semantica.tale.crea_talo(codice_variante, simboli_variante)
        ):
            raise AssertionError(f"il riuso locale {etichetta} non conserva {atteso}")

    legame_parziale_riuso = t0z_riuso_locale_ripiego.find(b"\x12\x01\x01\x00")
    legame_avanzato_riuso = t0z_riuso_locale_ripiego.find(
        b"\x12\x01\x01\x01", legame_parziale_riuso + 1
    )
    legame_ripiego_riuso = t0z_riuso_locale_ripiego.find(
        b"\x12\x01\x01\x02", legame_avanzato_riuso + 1
    )
    prima_somma_t0z_riuso = t0z_riuso_locale_ripiego.find(b"\x0d\x01\x01\x02")
    seconda_somma_t0z_riuso = t0z_riuso_locale_ripiego.find(
        b"\x0d\x01\x01\x02", prima_somma_t0z_riuso + 1
    )
    terza_somma_t0z_riuso = t0z_riuso_locale_ripiego.find(
        b"\x0d\x01\x01\x02", seconda_somma_t0z_riuso + 1
    )
    if min(
        legame_parziale_riuso, legame_avanzato_riuso, legame_ripiego_riuso,
        prima_somma_t0z_riuso, seconda_somma_t0z_riuso, terza_somma_t0z_riuso,
    ) < 0:
        raise AssertionError("diamante locale assente dalla T0Z1")
    casi_riuso_t0z: list[bytes] = []
    mutato = bytearray(t0z_riuso_locale_ripiego); mutato[legame_parziale_riuso + 3] = 1; casi_riuso_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_riuso_locale_ripiego); mutato[legame_avanzato_riuso + 3] = 2; casi_riuso_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_riuso_locale_ripiego); mutato[legame_ripiego_riuso + 3] = 1; casi_riuso_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_riuso_locale_ripiego); mutato[prima_somma_t0z_riuso + 2] = 2; casi_riuso_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_riuso_locale_ripiego); mutato[seconda_somma_t0z_riuso + 3] = 1; casi_riuso_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_riuso_locale_ripiego); mutato[terza_somma_t0z_riuso + 2] = 3; casi_riuso_t0z.append(bytes(mutato))
    for indice, caso in enumerate(casi_riuso_t0z):
        if interprete.call(
            "TalecRIG1RiusoLocaleRipiegoParametroRisultatoDaT0Z",
            [list(caso), len(caso)],
        ) != []:
            raise AssertionError(f"T0Z1 riuso locale ostile {indice} accettata")

    prima_somma_rig_riuso = rig1_riuso_locale_ripiego.find(
        b"\x03\x05\x00\x01\x03\x00\x04\x00"
    )
    seconda_somma_rig_riuso = rig1_riuso_locale_ripiego.find(
        b"\x03\x06\x00\x01\x05\x00\x04\x00"
    )
    terza_somma_rig_riuso = rig1_riuso_locale_ripiego.find(
        b"\x03\x07\x00\x01\x05\x00\x06\x00"
    )
    restituzione_rig_riuso = rig1_riuso_locale_ripiego.find(
        b"\x09\x07\x00", terza_somma_rig_riuso
    )
    if min(
        prima_somma_rig_riuso, seconda_somma_rig_riuso,
        terza_somma_rig_riuso, restituzione_rig_riuso,
    ) < 0:
        raise AssertionError("tre somme con riuso assenti dalla RIG1")
    casi_riuso_rig: list[bytes] = []
    mutato = bytearray(rig1_riuso_locale_ripiego); mutato[prima_somma_rig_riuso + 4:prima_somma_rig_riuso + 6] = (9).to_bytes(2, "little"); casi_riuso_rig.append(bytes(mutato))
    mutato = bytearray(rig1_riuso_locale_ripiego); mutato[seconda_somma_rig_riuso + 4:seconda_somma_rig_riuso + 6] = (9).to_bytes(2, "little"); casi_riuso_rig.append(bytes(mutato))
    mutato = bytearray(rig1_riuso_locale_ripiego); mutato[terza_somma_rig_riuso + 4:terza_somma_rig_riuso + 6] = (9).to_bytes(2, "little"); casi_riuso_rig.append(bytes(mutato))
    mutato = bytearray(rig1_riuso_locale_ripiego); mutato[terza_somma_rig_riuso + 6:terza_somma_rig_riuso + 8] = (9).to_bytes(2, "little"); casi_riuso_rig.append(bytes(mutato))
    mutato = bytearray(rig1_riuso_locale_ripiego); mutato[terza_somma_rig_riuso + 1:terza_somma_rig_riuso + 3] = (6).to_bytes(2, "little"); casi_riuso_rig.append(bytes(mutato))
    mutato = bytearray(rig1_riuso_locale_ripiego); mutato[restituzione_rig_riuso + 1:restituzione_rig_riuso + 3] = (9).to_bytes(2, "little"); casi_riuso_rig.append(bytes(mutato))
    for indice, caso in enumerate(casi_riuso_rig):
        if interprete.call("ValidaRIG1Semantica", [list(caso), len(caso)]) != 0:
            raise AssertionError(f"RIG1 riuso locale ostile {indice} accettata")

    sorgente_blocchi_dominati = (
        semantica.VETTORE_RIUSO_LOCALE_BLOCCHI_DOMINATI_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_bytes()
    )
    procedure_blocchi_dominati = semantica.tale.analizza(
        sorgente_blocchi_dominati.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_blocchi_dominati)
    t0z_blocchi_dominati_attesa = tale0_semantica.codifica_risultato_interprocedurale(
        semantica.tale0_centrale(procedure_blocchi_dominati)
    )
    esito_diretto_blocchi_dominati = bytes(interprete.call(
        "TalecRiusoLocaleBlocchiDominatiParametroRisultatoDirettoFrontend",
        [list(sorgente_blocchi_dominati), len(sorgente_blocchi_dominati)],
    ))
    if (
        len(esito_diretto_blocchi_dominati) < 12
        or u32(esito_diretto_blocchi_dominati, 4) != 0
    ):
        raise AssertionError("la parte anteriore Seed rifiuta i blocchi dominati")
    t0z_blocchi_dominati = esito_diretto_blocchi_dominati[12:]
    if (
        len(t0z_blocchi_dominati) != 334
        or t0z_blocchi_dominati != t0z_blocchi_dominati_attesa
    ):
        raise AssertionError("T0Z1 Seed dei blocchi dominati diversa dall'oracolo")
    rig1_blocchi_dominati = bytes(interprete.call(
        "TalecRIG1RiusoLocaleBlocchiDominatiParametroRisultatoDaT0Z",
        [list(t0z_blocchi_dominati), len(t0z_blocchi_dominati)],
    ))
    ri_blocchi_dominati = semantica.abbassa_ri(procedure_blocchi_dominati)
    if (
        len(rig1_blocchi_dominati) != 385
        or rig1_blocchi_dominati != semantica.codifica_ri_binaria(ri_blocchi_dominati)
        or semantica.esegui_ri(ri_blocchi_dominati, "principale", ()) != 42
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_blocchi_dominati), len(rig1_blocchi_dominati)],
        ) != 1
    ):
        raise AssertionError("i blocchi dominati Seed non conservano tipo e semantica")
    codice_blocchi_dominati, simboli_blocchi_dominati = (
        semantica.A64DaRI(ri_blocchi_dominati).costruisci()
    )
    talo_blocchi_dominati = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_blocchi_dominati), len(rig1_blocchi_dominati)],
    ))
    macho_blocchi_dominati = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_blocchi_dominati), len(talo_blocchi_dominati)],
    ))
    if (
        len(codice_blocchi_dominati) != 476
        or len(talo_blocchi_dominati) != 771
        or talo_blocchi_dominati != semantica.tale.crea_talo(
            codice_blocchi_dominati, simboli_blocchi_dominati
        )
        or macho_blocchi_dominati != semantica.tale.crea_macho(
            codice_blocchi_dominati
        )
    ):
        raise AssertionError("ABI Seed dei blocchi dominati diversa dall'oracolo")

    for etichetta, sorgente_variante, atteso in (
        (
            "successo",
            sorgente_blocchi_dominati.replace(b"errore(7)", b"successo(24)", 1),
            24,
        ),
        (
            "ramo-falso-37",
            sorgente_blocchi_dominati.replace(
                b"gestisce(esito, 38, 2)", b"gestisce(esito, 18, 1)", 1
            ),
            37,
        ),
    ):
        procedure_variante = semantica.tale.analizza(sorgente_variante.decode("utf-8"))
        semantica.tale.verifica_tipi(procedure_variante)
        esito_variante = bytes(interprete.call(
            "TalecRiusoLocaleBlocchiDominatiParametroRisultatoDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if len(esito_variante) < 12 or u32(esito_variante, 4) != 0:
            raise AssertionError(f"la parte anteriore dei blocchi dominati rifiuta {etichetta}")
        t0z_variante = esito_variante[12:]
        rig1_variante = bytes(interprete.call(
            "TalecRIG1RiusoLocaleBlocchiDominatiParametroRisultatoDaT0Z",
            [list(t0z_variante), len(t0z_variante)],
        ))
        ri_variante = semantica.abbassa_ri(procedure_variante)
        codice_variante, simboli_variante = semantica.A64DaRI(ri_variante).costruisci()
        talo_variante = bytes(interprete.call(
            "TalecRIG1BackendDiagnostico", [list(rig1_variante), len(rig1_variante)]
        ))
        if (
            t0z_variante != tale0_semantica.codifica_risultato_interprocedurale(
                semantica.tale0_centrale(procedure_variante)
            )
            or rig1_variante != semantica.codifica_ri_binaria(ri_variante)
            or semantica.esegui_ri(ri_variante, "principale", ()) != atteso
            or talo_variante != semantica.tale.crea_talo(codice_variante, simboli_variante)
        ):
            raise AssertionError(f"i blocchi dominati {etichetta} non conservano {atteso}")

    legame_parziale_dominato = t0z_blocchi_dominati.find(b"\x12\x01\x01\x00")
    legame_ripiego_dominato = t0z_blocchi_dominati.find(
        b"\x12\x01\x01\x01", legame_parziale_dominato + 1
    )
    alternativa_dominata = t0z_blocchi_dominati.find(
        b"\x0f\x01", legame_ripiego_dominato
    )
    uguaglianza_dominata = t0z_blocchi_dominati.find(
        b"\x0e\x02\x02", alternativa_dominata
    )
    somma_vera_t0z = t0z_blocchi_dominati.find(
        b"\x0d\x01\x01\x02", alternativa_dominata
    )
    somma_falsa_t0z = t0z_blocchi_dominati.find(
        b"\x0d\x01\x01\x02", somma_vera_t0z + 1
    )
    riferimenti_dominanti = [
        t0z_blocchi_dominati.find(b"\x13\x01\x02\x00", inizio)
        for inizio in (somma_vera_t0z, somma_falsa_t0z)
    ]
    if min(
        legame_parziale_dominato, legame_ripiego_dominato,
        alternativa_dominata, uguaglianza_dominata,
        somma_vera_t0z, somma_falsa_t0z, *riferimenti_dominanti,
    ) < 0:
        raise AssertionError("struttura dominata assente dalla T0Z1")
    casi_blocchi_dominati_t0z: list[bytes] = []
    mutato = bytearray(t0z_blocchi_dominati); mutato[legame_parziale_dominato + 3] = 1; casi_blocchi_dominati_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_blocchi_dominati); mutato[legame_ripiego_dominato + 3] = 0; casi_blocchi_dominati_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_blocchi_dominati); mutato[alternativa_dominata + 1] = 2; casi_blocchi_dominati_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_blocchi_dominati); mutato[uguaglianza_dominata + 1] = 1; casi_blocchi_dominati_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_blocchi_dominati); mutato[somma_vera_t0z + 2] = 2; casi_blocchi_dominati_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_blocchi_dominati); mutato[somma_falsa_t0z + 3] = 1; casi_blocchi_dominati_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_blocchi_dominati); mutato[riferimenti_dominanti[0] + 3] = 1; casi_blocchi_dominati_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_blocchi_dominati); mutato[riferimenti_dominanti[1] + 3] = 1; casi_blocchi_dominati_t0z.append(bytes(mutato))
    for indice, caso in enumerate(casi_blocchi_dominati_t0z):
        if interprete.call(
            "TalecRIG1RiusoLocaleBlocchiDominatiParametroRisultatoDaT0Z",
            [list(caso), len(caso)],
        ) != []:
            raise AssertionError(f"T0Z1 blocchi dominati ostile {indice} accettata")

    somma_errore_rig = rig1_blocchi_dominati.find(
        b"\x03\x05\x00\x01\x03\x00\x04\x00"
    )
    salto_condizionale_rig = rig1_blocchi_dominati.find(
        b"\x08\x07\x00\x03\x00\x04\x00"
    )
    somma_vera_rig = rig1_blocchi_dominati.find(
        b"\x03\x08\x00\x01\x05\x00\x04\x00"
    )
    somma_falsa_rig = rig1_blocchi_dominati.find(
        b"\x03\x09\x00\x01\x05\x00\x03\x00"
    )
    if min(
        somma_errore_rig, salto_condizionale_rig,
        somma_vera_rig, somma_falsa_rig,
    ) < 0:
        raise AssertionError("struttura dominata assente dalla RIG1")
    casi_blocchi_dominati_rig: list[bytes] = []
    mutato = bytearray(rig1_blocchi_dominati); mutato[somma_vera_rig + 4:somma_vera_rig + 6] = (9).to_bytes(2, "little"); casi_blocchi_dominati_rig.append(bytes(mutato))
    mutato = bytearray(rig1_blocchi_dominati); mutato[somma_falsa_rig + 4:somma_falsa_rig + 6] = (8).to_bytes(2, "little"); casi_blocchi_dominati_rig.append(bytes(mutato))
    mutato = bytearray(rig1_blocchi_dominati); mutato[somma_errore_rig + 4:somma_errore_rig + 6] = (8).to_bytes(2, "little"); casi_blocchi_dominati_rig.append(bytes(mutato))
    mutato = bytearray(rig1_blocchi_dominati); mutato[salto_condizionale_rig + 1:salto_condizionale_rig + 3] = (5).to_bytes(2, "little"); casi_blocchi_dominati_rig.append(bytes(mutato))
    mutato = bytearray(rig1_blocchi_dominati); mutato[somma_vera_rig + 1:somma_vera_rig + 3] = (9).to_bytes(2, "little"); casi_blocchi_dominati_rig.append(bytes(mutato))
    mutato = bytearray(rig1_blocchi_dominati); mutato[somma_falsa_rig + 1:somma_falsa_rig + 3] = (8).to_bytes(2, "little"); casi_blocchi_dominati_rig.append(bytes(mutato))
    for indice, caso in enumerate(casi_blocchi_dominati_rig):
        if interprete.call("ValidaRIG1Semantica", [list(caso), len(caso)]) != 0:
            raise AssertionError(f"RIG1 dominanza ostile {indice} accettata")

    sorgente_unione_post_ramo = (
        semantica.VETTORE_UNIONE_LOCALE_POST_RAMO_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_bytes()
    )
    procedure_unione_post_ramo = semantica.tale.analizza(
        sorgente_unione_post_ramo.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_unione_post_ramo)
    t0z_unione_post_ramo_attesa = tale0_semantica.codifica_risultato_interprocedurale(
        semantica.tale0_centrale(procedure_unione_post_ramo)
    )
    esito_unione_post_ramo = bytes(interprete.call(
        "TalecUnioneLocalePostRamoParametroRisultatoDirettoFrontend",
        [list(sorgente_unione_post_ramo), len(sorgente_unione_post_ramo)],
    ))
    if len(esito_unione_post_ramo) < 12 or u32(esito_unione_post_ramo, 4) != 0:
        raise AssertionError("la parte anteriore Seed rifiuta l'unione post-ramo")
    t0z_unione_post_ramo = esito_unione_post_ramo[12:]
    if (
        len(t0z_unione_post_ramo) != 366
        or t0z_unione_post_ramo != t0z_unione_post_ramo_attesa
    ):
        raise AssertionError("T0Z1 Seed dell'unione post-ramo diversa dall'oracolo")
    rig1_unione_post_ramo = bytes(interprete.call(
        "TalecRIG1UnioneLocalePostRamoParametroRisultatoDaT0Z",
        [list(t0z_unione_post_ramo), len(t0z_unione_post_ramo)],
    ))
    ri_unione_post_ramo = semantica.abbassa_ri(procedure_unione_post_ramo)
    if (
        len(rig1_unione_post_ramo) != 416
        or rig1_unione_post_ramo != semantica.codifica_ri_binaria(ri_unione_post_ramo)
        or semantica.esegui_ri(ri_unione_post_ramo, "principale", ()) != 42
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_unione_post_ramo), len(rig1_unione_post_ramo)],
        ) != 1
    ):
        raise AssertionError("l'unione post-ramo Seed non conserva tipo e semantica")
    codice_unione_post_ramo, simboli_unione_post_ramo = (
        semantica.A64DaRI(ri_unione_post_ramo).costruisci()
    )
    talo_unione_post_ramo = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_unione_post_ramo), len(rig1_unione_post_ramo)],
    ))
    macho_unione_post_ramo = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_unione_post_ramo), len(talo_unione_post_ramo)],
    ))
    if (
        len(codice_unione_post_ramo) != 488
        or len(talo_unione_post_ramo) != 779
        or talo_unione_post_ramo != semantica.tale.crea_talo(
            codice_unione_post_ramo, simboli_unione_post_ramo
        )
        or macho_unione_post_ramo != semantica.tale.crea_macho(
            codice_unione_post_ramo
        )
    ):
        raise AssertionError("ABI Seed dell'unione post-ramo diversa dall'oracolo")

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
        semantica.tale.verifica_tipi(procedure_variante)
        esito_variante = bytes(interprete.call(
            "TalecUnioneLocalePostRamoParametroRisultatoDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if len(esito_variante) < 12 or u32(esito_variante, 4) != 0:
            raise AssertionError(f"la parte anteriore dell'unione rifiuta {etichetta}")
        t0z_variante = esito_variante[12:]
        rig1_variante = bytes(interprete.call(
            "TalecRIG1UnioneLocalePostRamoParametroRisultatoDaT0Z",
            [list(t0z_variante), len(t0z_variante)],
        ))
        ri_variante = semantica.abbassa_ri(procedure_variante)
        codice_variante, simboli_variante = semantica.A64DaRI(ri_variante).costruisci()
        talo_variante = bytes(interprete.call(
            "TalecRIG1BackendDiagnostico", [list(rig1_variante), len(rig1_variante)]
        ))
        if (
            t0z_variante != tale0_semantica.codifica_risultato_interprocedurale(
                semantica.tale0_centrale(procedure_variante)
            )
            or rig1_variante != semantica.codifica_ri_binaria(ri_variante)
            or semantica.esegui_ri(ri_variante, "principale", ()) != atteso
            or talo_variante != semantica.tale.crea_talo(codice_variante, simboli_variante)
        ):
            raise AssertionError(f"l'unione post-ramo {etichetta} non conserva {atteso}")

    legami_unione = [
        t0z_unione_post_ramo.find(marcatore)
        for marcatore in (
            b"\x12\x01\x01\x00", b"\x12\x01\x01\x01", b"\x12\x01\x01\x02",
        )
    ]
    alternativa_unione = t0z_unione_post_ramo.find(b"\x0f\x01", legami_unione[1])
    somma_post_unione_t0z = t0z_unione_post_ramo.find(
        b"\x0d\x01\x01\x02", legami_unione[2]
    )
    riferimento_scelto_t0z = t0z_unione_post_ramo.find(
        b"\x13\x01\x02\x01", somma_post_unione_t0z
    )
    if min(*legami_unione, alternativa_unione, somma_post_unione_t0z, riferimento_scelto_t0z) < 0:
        raise AssertionError("struttura dell'unione assente dalla T0Z1")
    casi_unione_post_ramo_t0z: list[bytes] = []
    mutato = bytearray(t0z_unione_post_ramo); mutato[legami_unione[0] + 3] = 1; casi_unione_post_ramo_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_unione_post_ramo); mutato[legami_unione[1] + 3] = 2; casi_unione_post_ramo_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_unione_post_ramo); mutato[legami_unione[2] + 3] = 1; casi_unione_post_ramo_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_unione_post_ramo); mutato[alternativa_unione + 1] = 2; casi_unione_post_ramo_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_unione_post_ramo); mutato[somma_post_unione_t0z + 2] = 2; casi_unione_post_ramo_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_unione_post_ramo); mutato[riferimento_scelto_t0z + 3] = 0; casi_unione_post_ramo_t0z.append(bytes(mutato))
    for indice, caso in enumerate(casi_unione_post_ramo_t0z):
        if interprete.call(
            "TalecRIG1UnioneLocalePostRamoParametroRisultatoDaT0Z",
            [list(caso), len(caso)],
        ) != []:
            raise AssertionError(f"T0Z1 unione post-ramo ostile {indice} accettata")

    somma_vera_unione_rig = rig1_unione_post_ramo.find(
        b"\x03\x07\x00\x01\x05\x00\x04\x00"
    )
    salto_vero_unione_rig = rig1_unione_post_ramo.find(
        b"\x0c\x05\x00\x01\x07\x00"
    )
    somma_falsa_unione_rig = rig1_unione_post_ramo.find(
        b"\x03\x08\x00\x01\x05\x00\x03\x00"
    )
    salto_falso_unione_rig = rig1_unione_post_ramo.find(
        b"\x0c\x05\x00\x01\x08\x00"
    )
    parametro_unione_rig = rig1_unione_post_ramo.find(b"\x0b\x09\x00\x01\x00")
    somma_post_unione_rig = rig1_unione_post_ramo.find(
        b"\x03\x0a\x00\x01\x09\x00\x04\x00"
    )
    if min(
        somma_vera_unione_rig, salto_vero_unione_rig,
        somma_falsa_unione_rig, salto_falso_unione_rig,
        parametro_unione_rig, somma_post_unione_rig,
    ) < 0:
        raise AssertionError("struttura dell'unione assente dalla RIG1")
    casi_unione_post_ramo_rig: list[bytes] = []
    mutato = bytearray(rig1_unione_post_ramo); mutato[somma_vera_unione_rig + 4:somma_vera_unione_rig + 6] = (8).to_bytes(2, "little"); casi_unione_post_ramo_rig.append(bytes(mutato))
    mutato = bytearray(rig1_unione_post_ramo); mutato[somma_falsa_unione_rig + 4:somma_falsa_unione_rig + 6] = (7).to_bytes(2, "little"); casi_unione_post_ramo_rig.append(bytes(mutato))
    mutato = bytearray(rig1_unione_post_ramo); mutato[salto_vero_unione_rig + 4:salto_vero_unione_rig + 6] = (8).to_bytes(2, "little"); casi_unione_post_ramo_rig.append(bytes(mutato))
    mutato = bytearray(rig1_unione_post_ramo); mutato[salto_falso_unione_rig + 4:salto_falso_unione_rig + 6] = (7).to_bytes(2, "little"); casi_unione_post_ramo_rig.append(bytes(mutato))
    mutato = bytearray(rig1_unione_post_ramo); mutato[parametro_unione_rig + 1:parametro_unione_rig + 3] = (8).to_bytes(2, "little"); casi_unione_post_ramo_rig.append(bytes(mutato))
    mutato = bytearray(rig1_unione_post_ramo); mutato[somma_post_unione_rig + 4:somma_post_unione_rig + 6] = (7).to_bytes(2, "little"); casi_unione_post_ramo_rig.append(bytes(mutato))
    mutato = bytearray(rig1_unione_post_ramo); mutato[somma_post_unione_rig + 6:somma_post_unione_rig + 8] = (8).to_bytes(2, "little"); casi_unione_post_ramo_rig.append(bytes(mutato))
    mutato = bytearray(rig1_unione_post_ramo); mutato[salto_falso_unione_rig + 1:salto_falso_unione_rig + 3] = (3).to_bytes(2, "little"); casi_unione_post_ramo_rig.append(bytes(mutato))
    for indice, caso in enumerate(casi_unione_post_ramo_rig):
        if interprete.call("ValidaRIG1Semantica", [list(caso), len(caso)]) != 0:
            raise AssertionError(f"RIG1 unione post-ramo ostile {indice} accettata")

    sorgente_riuso_post_unione = (
        semantica.VETTORE_RIUSO_LOCALE_CONTINUAZIONE_UNIONE_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_bytes()
    )
    procedure_riuso_post_unione = semantica.tale.analizza(
        sorgente_riuso_post_unione.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_riuso_post_unione)
    t0z_riuso_post_unione_attesa = tale0_semantica.codifica_risultato_interprocedurale(
        semantica.tale0_centrale(procedure_riuso_post_unione)
    )
    esito_riuso_post_unione = bytes(interprete.call(
        "TalecUnioneLocalePostRamoParametroRisultatoDirettoFrontend",
        [list(sorgente_riuso_post_unione), len(sorgente_riuso_post_unione)],
    ))
    if len(esito_riuso_post_unione) < 12 or u32(esito_riuso_post_unione, 4) != 0:
        raise AssertionError("la parte anteriore Seed rifiuta il riuso post-unione")
    t0z_riuso_post_unione = esito_riuso_post_unione[12:]
    if (
        len(t0z_riuso_post_unione) != 382
        or t0z_riuso_post_unione != t0z_riuso_post_unione_attesa
    ):
        raise AssertionError("T0Z1 Seed del riuso post-unione diversa dall'oracolo")
    rig1_riuso_post_unione = bytes(interprete.call(
        "TalecRIG1RiusoLocaleContinuazioneUnioneParametroRisultatoDaT0Z",
        [list(t0z_riuso_post_unione), len(t0z_riuso_post_unione)],
    ))
    ri_riuso_post_unione = semantica.abbassa_ri(procedure_riuso_post_unione)
    if (
        len(rig1_riuso_post_unione) != 416
        or rig1_riuso_post_unione != semantica.codifica_ri_binaria(ri_riuso_post_unione)
        or semantica.esegui_ri(ri_riuso_post_unione, "principale", ()) != 42
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_riuso_post_unione), len(rig1_riuso_post_unione)],
        ) != 1
    ):
        raise AssertionError("il riuso post-unione Seed non conserva tipo e semantica")
    codice_riuso_post_unione, simboli_riuso_post_unione = (
        semantica.A64DaRI(ri_riuso_post_unione).costruisci()
    )
    talo_riuso_post_unione = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_riuso_post_unione), len(rig1_riuso_post_unione)],
    ))
    macho_riuso_post_unione = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_riuso_post_unione), len(talo_riuso_post_unione)],
    ))
    if (
        len(codice_riuso_post_unione) != 488
        or len(talo_riuso_post_unione) != 779
        or talo_riuso_post_unione != semantica.tale.crea_talo(
            codice_riuso_post_unione, simboli_riuso_post_unione
        )
        or macho_riuso_post_unione != semantica.tale.crea_macho(
            codice_riuso_post_unione
        )
    ):
        raise AssertionError("ABI Seed del riuso post-unione diversa dall'oracolo")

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
        semantica.tale.verifica_tipi(procedure_variante)
        esito_variante = bytes(interprete.call(
            "TalecUnioneLocalePostRamoParametroRisultatoDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if len(esito_variante) < 12 or u32(esito_variante, 4) != 0:
            raise AssertionError(f"la parte anteriore del riuso rifiuta {etichetta}")
        t0z_variante = esito_variante[12:]
        rig1_variante = bytes(interprete.call(
            "TalecRIG1RiusoLocaleContinuazioneUnioneParametroRisultatoDaT0Z",
            [list(t0z_variante), len(t0z_variante)],
        ))
        ri_variante = semantica.abbassa_ri(procedure_variante)
        codice_variante, simboli_variante = semantica.A64DaRI(ri_variante).costruisci()
        talo_variante = bytes(interprete.call(
            "TalecRIG1BackendDiagnostico", [list(rig1_variante), len(rig1_variante)]
        ))
        if (
            t0z_variante != tale0_semantica.codifica_risultato_interprocedurale(
                semantica.tale0_centrale(procedure_variante)
            )
            or rig1_variante != semantica.codifica_ri_binaria(ri_variante)
            or semantica.esegui_ri(ri_variante, "principale", ()) != atteso
            or talo_variante != semantica.tale.crea_talo(codice_variante, simboli_variante)
        ):
            raise AssertionError(f"il riuso post-unione {etichetta} non conserva {atteso}")

    legami_riuso_post_unione = [
        t0z_riuso_post_unione.find(marcatore)
        for marcatore in (
            b"\x12\x01\x01\x00", b"\x12\x01\x01\x01",
            b"\x12\x01\x01\x02", b"\x12\x01\x01\x03",
        )
    ]
    alternativa_riuso = t0z_riuso_post_unione.find(
        b"\x0f\x01", legami_riuso_post_unione[1]
    )
    somma_totale_t0z = t0z_riuso_post_unione.find(
        b"\x0d\x01\x01\x02", legami_riuso_post_unione[3]
    )
    if min(*legami_riuso_post_unione, alternativa_riuso, somma_totale_t0z) < 0:
        raise AssertionError("struttura del riuso post-unione assente dalla T0Z1")
    casi_riuso_post_unione_t0z: list[bytes] = []
    mutato = bytearray(t0z_riuso_post_unione); mutato[legami_riuso_post_unione[0] + 3] = 1; casi_riuso_post_unione_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_riuso_post_unione); mutato[legami_riuso_post_unione[1] + 3] = 2; casi_riuso_post_unione_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_riuso_post_unione); mutato[legami_riuso_post_unione[2] + 3] = 1; casi_riuso_post_unione_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_riuso_post_unione); mutato[legami_riuso_post_unione[3] + 3] = 2; casi_riuso_post_unione_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_riuso_post_unione); mutato[alternativa_riuso + 1] = 2; casi_riuso_post_unione_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_riuso_post_unione); mutato[somma_totale_t0z + 2] = 2; casi_riuso_post_unione_t0z.append(bytes(mutato))
    for indice, caso in enumerate(casi_riuso_post_unione_t0z):
        if interprete.call(
            "TalecRIG1RiusoLocaleContinuazioneUnioneParametroRisultatoDaT0Z",
            [list(caso), len(caso)],
        ) != []:
            raise AssertionError(f"T0Z1 riuso post-unione ostile {indice} accettata")

    somma_vera_riuso_rig = rig1_riuso_post_unione.find(
        b"\x03\x07\x00\x01\x05\x00\x04\x00"
    )
    salto_vero_riuso_rig = rig1_riuso_post_unione.find(
        b"\x0c\x05\x00\x01\x07\x00"
    )
    salto_falso_riuso_rig = rig1_riuso_post_unione.find(
        b"\x0c\x05\x00\x01\x05\x00"
    )
    parametro_riuso_rig = rig1_riuso_post_unione.find(b"\x0b\x08\x00\x01\x00")
    somma_ripiego_riuso_rig = rig1_riuso_post_unione.find(
        b"\x03\x09\x00\x01\x08\x00\x04\x00"
    )
    somma_totale_riuso_rig = rig1_riuso_post_unione.find(
        b"\x03\x0a\x00\x01\x08\x00\x09\x00"
    )
    ritorno_riuso_rig = rig1_riuso_post_unione.find(
        b"\x09\x0a\x00", somma_totale_riuso_rig
    )
    if min(
        somma_vera_riuso_rig, salto_vero_riuso_rig, salto_falso_riuso_rig,
        parametro_riuso_rig, somma_ripiego_riuso_rig,
        somma_totale_riuso_rig, ritorno_riuso_rig,
    ) < 0:
        raise AssertionError("struttura del riuso post-unione assente dalla RIG1")
    casi_riuso_post_unione_rig: list[bytes] = []
    mutato = bytearray(rig1_riuso_post_unione); mutato[somma_vera_riuso_rig + 4:somma_vera_riuso_rig + 6] = (8).to_bytes(2, "little"); casi_riuso_post_unione_rig.append(bytes(mutato))
    mutato = bytearray(rig1_riuso_post_unione); mutato[salto_vero_riuso_rig + 4:salto_vero_riuso_rig + 6] = (8).to_bytes(2, "little"); casi_riuso_post_unione_rig.append(bytes(mutato))
    mutato = bytearray(rig1_riuso_post_unione); mutato[salto_falso_riuso_rig + 1:salto_falso_riuso_rig + 3] = (3).to_bytes(2, "little"); casi_riuso_post_unione_rig.append(bytes(mutato))
    mutato = bytearray(rig1_riuso_post_unione); mutato[salto_falso_riuso_rig + 4:salto_falso_riuso_rig + 6] = (7).to_bytes(2, "little"); casi_riuso_post_unione_rig.append(bytes(mutato))
    mutato = bytearray(rig1_riuso_post_unione); mutato[parametro_riuso_rig + 1:parametro_riuso_rig + 3] = (9).to_bytes(2, "little"); casi_riuso_post_unione_rig.append(bytes(mutato))
    mutato = bytearray(rig1_riuso_post_unione); mutato[somma_ripiego_riuso_rig + 1:somma_ripiego_riuso_rig + 3] = (10).to_bytes(2, "little"); casi_riuso_post_unione_rig.append(bytes(mutato))
    mutato = bytearray(rig1_riuso_post_unione); mutato[somma_totale_riuso_rig + 6:somma_totale_riuso_rig + 8] = (10).to_bytes(2, "little"); casi_riuso_post_unione_rig.append(bytes(mutato))
    mutato = bytearray(rig1_riuso_post_unione); mutato[ritorno_riuso_rig + 1:ritorno_riuso_rig + 3] = (11).to_bytes(2, "little"); casi_riuso_post_unione_rig.append(bytes(mutato))
    for indice, caso in enumerate(casi_riuso_post_unione_rig):
        if interprete.call("ValidaRIG1Semantica", [list(caso), len(caso)]) != 0:
            raise AssertionError(f"RIG1 riuso post-unione ostile {indice} accettata")

    sorgente_due_componenti = (
        semantica.VETTORE_DUE_COMPONENTI_UNIONE_PARAMETRO_RISULTATO_INTERPROCEDURALE.read_bytes()
    )
    procedure_due_componenti = semantica.tale.analizza(
        sorgente_due_componenti.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_due_componenti)
    t0z_due_componenti_attesa = tale0_semantica.codifica_risultato_interprocedurale(
        semantica.tale0_centrale(procedure_due_componenti)
    )
    esito_due_componenti = bytes(interprete.call(
        "TalecDueComponentiUnioneParametroRisultatoDirettoFrontend",
        [list(sorgente_due_componenti), len(sorgente_due_componenti)],
    ))
    if len(esito_due_componenti) < 12 or u32(esito_due_componenti, 4) != 0:
        raise AssertionError("la parte anteriore Seed rifiuta le due componenti")
    t0z_due_componenti = esito_due_componenti[12:]
    if (
        len(t0z_due_componenti) != 403
        or t0z_due_componenti != t0z_due_componenti_attesa
    ):
        raise AssertionError("T0Z1 Seed delle due componenti diversa dall'oracolo")
    rig1_due_componenti = bytes(interprete.call(
        "TalecRIG1DueComponentiUnioneParametroRisultatoDaT0Z",
        [list(t0z_due_componenti), len(t0z_due_componenti)],
    ))
    ri_due_componenti = semantica.abbassa_ri(procedure_due_componenti)
    if (
        len(rig1_due_componenti) != 417
        or rig1_due_componenti != semantica.codifica_ri_binaria(
            ri_due_componenti
        )
        or semantica.esegui_ri(ri_due_componenti, "principale", ()) != 42
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_due_componenti), len(rig1_due_componenti)],
        ) != 1
    ):
        raise AssertionError(
            "le due componenti Seed non conservano firma di blocco e semantica"
        )
    codice_due_componenti, simboli_due_componenti = (
        semantica.A64DaRI(ri_due_componenti).costruisci()
    )
    talo_due_componenti = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_due_componenti), len(rig1_due_componenti)],
    ))
    macho_due_componenti = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_due_componenti), len(talo_due_componenti)],
    ))
    if (
        len(codice_due_componenti) != 488
        or len(talo_due_componenti) != 779
        or talo_due_componenti != semantica.tale.crea_talo(
            codice_due_componenti, simboli_due_componenti
        )
        or macho_due_componenti != semantica.tale.crea_macho(
            codice_due_componenti
        )
    ):
        raise AssertionError(
            "ABI Seed delle due componenti diversa dall'oracolo"
        )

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
        semantica.tale.verifica_tipi(procedure_variante)
        esito_variante = bytes(interprete.call(
            "TalecDueComponentiUnioneParametroRisultatoDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if len(esito_variante) < 12 or u32(esito_variante, 4) != 0:
            raise AssertionError(
                f"la parte anteriore delle due componenti rifiuta {etichetta}"
            )
        t0z_variante = esito_variante[12:]
        rig1_variante = bytes(interprete.call(
            "TalecRIG1DueComponentiUnioneParametroRisultatoDaT0Z",
            [list(t0z_variante), len(t0z_variante)],
        ))
        ri_variante = semantica.abbassa_ri(procedure_variante)
        codice_variante, simboli_variante = (
            semantica.A64DaRI(ri_variante).costruisci()
        )
        talo_variante = bytes(interprete.call(
            "TalecRIG1BackendDiagnostico",
            [list(rig1_variante), len(rig1_variante)],
        ))
        if (
            t0z_variante != tale0_semantica.codifica_risultato_interprocedurale(
                semantica.tale0_centrale(procedure_variante)
            )
            or rig1_variante != semantica.codifica_ri_binaria(ri_variante)
            or semantica.esegui_ri(ri_variante, "principale", ()) != atteso
            or talo_variante != semantica.tale.crea_talo(
                codice_variante, simboli_variante
            )
        ):
            raise AssertionError(
                f"le due componenti {etichetta} non conservano {atteso}"
            )

    legami_due_componenti = [
        t0z_due_componenti.find(marcatore)
        for marcatore in (
            b"\x12\x01\x01\x00", b"\x12\x01\x01\x01",
            b"\x12\x01\x01\x02", b"\x12\x01\x01\x03",
        )
    ]
    alternative_due_componenti = [
        t0z_due_componenti.find(b"\x0f\x01", legami_due_componenti[indice])
        for indice in (0, 1)
    ]
    if min(*legami_due_componenti, *alternative_due_componenti) < 0:
        raise AssertionError(
            "struttura delle due componenti assente dalla T0Z1"
        )
    casi_due_componenti_t0z: list[bytes] = []
    for indice, posizione in enumerate(legami_due_componenti[:4]):
        mutato = bytearray(t0z_due_componenti)
        mutato[posizione + 3] = (indice + 1) % 4
        casi_due_componenti_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_due_componenti); mutato[alternative_due_componenti[0] + 1] = 2; casi_due_componenti_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_due_componenti); mutato[alternative_due_componenti[1] + 1] = 2; casi_due_componenti_t0z.append(bytes(mutato))
    for indice, caso in enumerate(casi_due_componenti_t0z):
        if interprete.call(
            "TalecRIG1DueComponentiUnioneParametroRisultatoDaT0Z",
            [list(caso), len(caso)],
        ) != []:
            raise AssertionError(
                f"T0Z1 a due componenti ostile {indice} accettata"
            )

    salto_vero_due_componenti = rig1_due_componenti.find(
        b"\x0c\x05\x00\x02\x03\x00\x04\x00"
    )
    salto_falso_due_componenti = rig1_due_componenti.find(
        b"\x0c\x05\x00\x02\x06\x00\x03\x00"
    )
    parametro_scelto_due_componenti = rig1_due_componenti.find(
        b"\x0b\x07\x00\x01\x00"
    )
    parametro_passo_due_componenti = rig1_due_componenti.find(
        b"\x0b\x08\x00\x01\x01"
    )
    somma_ripiego_due_componenti = rig1_due_componenti.find(
        b"\x03\x09\x00\x01\x07\x00\x08\x00"
    )
    ritorno_due_componenti = rig1_due_componenti.find(
        b"\x09\x0a\x00", somma_ripiego_due_componenti
    )
    if min(
        salto_vero_due_componenti, salto_falso_due_componenti,
        parametro_scelto_due_componenti, parametro_passo_due_componenti,
        somma_ripiego_due_componenti, ritorno_due_componenti,
    ) < 0:
        raise AssertionError(
            "struttura delle due componenti assente dalla RIG1"
        )
    casi_due_componenti_rig: list[bytes] = []
    mutato = bytearray(rig1_due_componenti); mutato[salto_vero_due_componenti + 3] = 1; casi_due_componenti_rig.append(bytes(mutato))
    mutato = bytearray(rig1_due_componenti); mutato[salto_vero_due_componenti + 6:salto_vero_due_componenti + 8] = (6).to_bytes(2, "little"); casi_due_componenti_rig.append(bytes(mutato))
    mutato = bytearray(rig1_due_componenti); mutato[salto_falso_due_componenti + 3] = 3; casi_due_componenti_rig.append(bytes(mutato))
    mutato = bytearray(rig1_due_componenti); mutato[salto_falso_due_componenti + 6:salto_falso_due_componenti + 8] = (7).to_bytes(2, "little"); casi_due_componenti_rig.append(bytes(mutato))
    mutato = bytearray(rig1_due_componenti); mutato[parametro_passo_due_componenti + 4] = 0; casi_due_componenti_rig.append(bytes(mutato))
    mutato = bytearray(rig1_due_componenti); mutato[parametro_passo_due_componenti + 1:parametro_passo_due_componenti + 3] = (7).to_bytes(2, "little"); casi_due_componenti_rig.append(bytes(mutato))
    mutato = bytearray(rig1_due_componenti); mutato[somma_ripiego_due_componenti + 6:somma_ripiego_due_componenti + 8] = (6).to_bytes(2, "little"); casi_due_componenti_rig.append(bytes(mutato))
    mutato = bytearray(rig1_due_componenti); mutato[ritorno_due_componenti + 1:ritorno_due_componenti + 3] = (12).to_bytes(2, "little"); casi_due_componenti_rig.append(bytes(mutato))
    for indice, caso in enumerate(casi_due_componenti_rig):
        if interprete.call(
            "ValidaRIG1Semantica", [list(caso), len(caso)]
        ) != 0:
            raise AssertionError(
                f"RIG1 a due componenti ostile {indice} accettata"
            )

    sorgente_risultato_composto_unione = (
        semantica.VETTORE_RISULTATO_COMPOSTO_ATTRAVERSO_UNIONE.read_bytes()
    )
    procedure_risultato_composto_unione = semantica.tale.analizza(
        sorgente_risultato_composto_unione.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_risultato_composto_unione)
    t0z_risultato_composto_unione_attesa = (
        tale0_semantica.codifica_risultato_interprocedurale(
            semantica.tale0_centrale(procedure_risultato_composto_unione)
        )
    )
    esito_risultato_composto_unione = bytes(interprete.call(
        "TalecRisultatoCompostoAttraversoUnioneDirettoFrontend",
        [
            list(sorgente_risultato_composto_unione),
            len(sorgente_risultato_composto_unione),
        ],
    ))
    if (
        len(esito_risultato_composto_unione) < 12
        or u32(esito_risultato_composto_unione, 4) != 0
    ):
        raise AssertionError("la parte anteriore Seed rifiuta il risultato composto")
    t0z_risultato_composto_unione = esito_risultato_composto_unione[12:]
    if (
        len(t0z_risultato_composto_unione) != 160
        or t0z_risultato_composto_unione
        != t0z_risultato_composto_unione_attesa
    ):
        raise AssertionError("T0Z1 Seed del risultato composto diversa dall'oracolo")
    rig1_risultato_composto_unione = bytes(interprete.call(
        "TalecRIG1RisultatoCompostoAttraversoUnioneDaT0Z",
        [
            list(t0z_risultato_composto_unione),
            len(t0z_risultato_composto_unione),
        ],
    ))
    ri_risultato_composto_unione = semantica.abbassa_ri(
        procedure_risultato_composto_unione
    )
    if (
        len(rig1_risultato_composto_unione) != 325
        or rig1_risultato_composto_unione
        != semantica.codifica_ri_binaria(ri_risultato_composto_unione)
        or semantica.esegui_ri(
            ri_risultato_composto_unione, "principale", ()
        )
        != 42
        or interprete.call(
            "ValidaRIG1Semantica",
            [
                list(rig1_risultato_composto_unione),
                len(rig1_risultato_composto_unione),
            ],
        )
        != 1
    ):
        raise AssertionError(
            "il risultato composto Seed non conserva il parametro di blocco"
        )
    codice_risultato_composto_unione, simboli_risultato_composto_unione = (
        semantica.A64DaRI(ri_risultato_composto_unione).costruisci()
    )
    talo_risultato_composto_unione = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [
            list(rig1_risultato_composto_unione),
            len(rig1_risultato_composto_unione),
        ],
    ))
    macho_risultato_composto_unione = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [
            list(talo_risultato_composto_unione),
            len(talo_risultato_composto_unione),
        ],
    ))
    if (
        len(codice_risultato_composto_unione) != 352
        or len(talo_risultato_composto_unione) != 610
        or talo_risultato_composto_unione
        != semantica.tale.crea_talo(
            codice_risultato_composto_unione,
            simboli_risultato_composto_unione,
        )
        or macho_risultato_composto_unione
        != semantica.tale.crea_macho(codice_risultato_composto_unione)
    ):
        raise AssertionError(
            "trasferimento composto Seed diverso dall'oracolo AArch64/TALO"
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
        semantica.tale.verifica_tipi(procedure_variante)
        esito_variante = bytes(interprete.call(
            "TalecRisultatoCompostoAttraversoUnioneDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if len(esito_variante) < 12 or u32(esito_variante, 4) != 0:
            raise AssertionError(
                f"la parte anteriore del risultato composto rifiuta {etichetta}"
            )
        t0z_variante = esito_variante[12:]
        rig1_variante = bytes(interprete.call(
            "TalecRIG1RisultatoCompostoAttraversoUnioneDaT0Z",
            [list(t0z_variante), len(t0z_variante)],
        ))
        ri_variante = semantica.abbassa_ri(procedure_variante)
        codice_variante, simboli_variante = (
            semantica.A64DaRI(ri_variante).costruisci()
        )
        talo_variante = bytes(interprete.call(
            "TalecRIG1BackendDiagnostico",
            [list(rig1_variante), len(rig1_variante)],
        ))
        if (
            t0z_variante
            != tale0_semantica.codifica_risultato_interprocedurale(
                semantica.tale0_centrale(procedure_variante)
            )
            or rig1_variante != semantica.codifica_ri_binaria(ri_variante)
            or semantica.esegui_ri(ri_variante, "principale", ()) != atteso
            or talo_variante
            != semantica.tale.crea_talo(codice_variante, simboli_variante)
        ):
            raise AssertionError(
                f"il risultato composto {etichetta} non conserva {atteso}"
            )

    alternativa_risultato_composto = t0z_risultato_composto_unione.find(
        b"\x0f\x04"
    )
    uguaglianza_risultato_composto = t0z_risultato_composto_unione.find(
        b"\x0e\x02\x02", alternativa_risultato_composto
    )
    costruzione_risultato_composto = t0z_risultato_composto_unione.find(
        b"\x14\x04\x00", alternativa_risultato_composto
    )
    chiamata_risultato_composto = t0z_risultato_composto_unione.find(
        b"\x0c\x04\x01\x00", alternativa_risultato_composto
    )
    recupero_risultato_composto = t0z_risultato_composto_unione.find(
        b"\x15\x01"
    )
    if min(
        alternativa_risultato_composto,
        uguaglianza_risultato_composto,
        costruzione_risultato_composto,
        chiamata_risultato_composto,
        recupero_risultato_composto,
    ) < 0:
        raise AssertionError("struttura del risultato composto assente dalla T0Z1")
    casi_risultato_composto_t0z: list[bytes] = []
    mutato = bytearray(t0z_risultato_composto_unione); mutato[32] = 2; casi_risultato_composto_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_risultato_composto_unione); mutato[alternativa_risultato_composto + 1] = 1; casi_risultato_composto_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_risultato_composto_unione); mutato[uguaglianza_risultato_composto + 1] = 1; casi_risultato_composto_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_risultato_composto_unione); mutato[costruzione_risultato_composto + 2] = 1; casi_risultato_composto_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_risultato_composto_unione); mutato[chiamata_risultato_composto + 2:chiamata_risultato_composto + 4] = (0).to_bytes(2, "little"); casi_risultato_composto_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_risultato_composto_unione); mutato[recupero_risultato_composto + 2:recupero_risultato_composto + 6] = (52).to_bytes(4, "little"); casi_risultato_composto_t0z.append(bytes(mutato))
    for indice, caso in enumerate(casi_risultato_composto_t0z):
        if interprete.call(
            "TalecRIG1RisultatoCompostoAttraversoUnioneDaT0Z",
            [list(caso), len(caso)],
        ) != []:
            raise AssertionError(
                f"T0Z1 con risultato composto ostile {indice} accettata"
            )

    salto_inoltra_risultato_composto = rig1_risultato_composto_unione.find(
        b"\x0c\x03\x00\x01\x03\x00"
    )
    salto_successo_risultato_composto = rig1_risultato_composto_unione.find(
        b"\x0c\x03\x00\x01\x05\x00"
    )
    parametro_unione_risultato_composto = rig1_risultato_composto_unione.find(
        b"\x0b\x06\x00\x04\x00"
    )
    analisi_risultato_composto = rig1_risultato_composto_unione.find(
        b"\x10\x06\x00\x04\x00\x05\x00"
    )
    parametro_successo_risultato_composto = rig1_risultato_composto_unione.find(
        b"\x0b\x07\x00\x01\x00"
    )
    ritorno_errore_risultato_composto = rig1_risultato_composto_unione.rfind(
        b"\x09\x00\x00"
    )
    if min(
        salto_inoltra_risultato_composto,
        salto_successo_risultato_composto,
        parametro_unione_risultato_composto,
        analisi_risultato_composto,
        parametro_successo_risultato_composto,
        ritorno_errore_risultato_composto,
    ) < 0:
        raise AssertionError("struttura del risultato composto assente dalla RIG1")
    casi_risultato_composto_rig: list[bytes] = []
    mutato = bytearray(rig1_risultato_composto_unione); mutato[salto_inoltra_risultato_composto + 3] = 0; casi_risultato_composto_rig.append(bytes(mutato))
    mutato = bytearray(rig1_risultato_composto_unione); mutato[salto_inoltra_risultato_composto + 4:salto_inoltra_risultato_composto + 6] = (4).to_bytes(2, "little"); casi_risultato_composto_rig.append(bytes(mutato))
    mutato = bytearray(rig1_risultato_composto_unione); mutato[salto_successo_risultato_composto + 4:salto_successo_risultato_composto + 6] = (4).to_bytes(2, "little"); casi_risultato_composto_rig.append(bytes(mutato))
    mutato = bytearray(rig1_risultato_composto_unione); mutato[parametro_unione_risultato_composto + 3] = 1; casi_risultato_composto_rig.append(bytes(mutato))
    mutato = bytearray(rig1_risultato_composto_unione); mutato[parametro_unione_risultato_composto + 4] = 1; casi_risultato_composto_rig.append(bytes(mutato))
    mutato = bytearray(rig1_risultato_composto_unione); mutato[analisi_risultato_composto + 1:analisi_risultato_composto + 3] = (3).to_bytes(2, "little"); casi_risultato_composto_rig.append(bytes(mutato))
    mutato = bytearray(rig1_risultato_composto_unione); mutato[parametro_successo_risultato_composto + 3] = 4; casi_risultato_composto_rig.append(bytes(mutato))
    mutato = bytearray(rig1_risultato_composto_unione); mutato[ritorno_errore_risultato_composto + 1:ritorno_errore_risultato_composto + 3] = (7).to_bytes(2, "little"); casi_risultato_composto_rig.append(bytes(mutato))
    for indice, caso in enumerate(casi_risultato_composto_rig):
        if interprete.call(
            "ValidaRIG1Semantica", [list(caso), len(caso)]
        ) != 0:
            raise AssertionError(
                f"RIG1 con risultato composto ostile {indice} accettata"
            )

    sorgente_due_risultati_locali = (
        semantica.VETTORE_DUE_RISULTATI_LOCALI_COMPOSTI.read_bytes()
    )
    procedure_due_risultati_locali = semantica.tale.analizza(
        sorgente_due_risultati_locali.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_due_risultati_locali)
    t0z_due_risultati_locali_attesa = (
        tale0_semantica.codifica_risultato_interprocedurale(
            semantica.tale0_centrale(procedure_due_risultati_locali)
        )
    )
    esito_due_risultati_locali = bytes(interprete.call(
        "TalecDueRisultatiLocaliCompostiDirettoFrontend",
        [list(sorgente_due_risultati_locali), len(sorgente_due_risultati_locali)],
    ))
    if (
        len(esito_due_risultati_locali) < 12
        or u32(esito_due_risultati_locali, 4) != 0
    ):
        raise AssertionError("la parte anteriore Seed rifiuta i due risultati locali")
    t0z_due_risultati_locali = esito_due_risultati_locali[12:]
    if (
        len(t0z_due_risultati_locali) != 176
        or t0z_due_risultati_locali != t0z_due_risultati_locali_attesa
    ):
        raise AssertionError("T0Z1 Seed dei due risultati locali diversa dall'oracolo")
    rig1_due_risultati_locali = bytes(interprete.call(
        "TalecRIG1DueRisultatiLocaliCompostiDaT0Z",
        [list(t0z_due_risultati_locali), len(t0z_due_risultati_locali)],
    ))
    ri_due_risultati_locali = semantica.abbassa_ri(
        procedure_due_risultati_locali
    )
    if (
        len(rig1_due_risultati_locali) != 330
        or rig1_due_risultati_locali
        != semantica.codifica_ri_binaria(ri_due_risultati_locali)
        or semantica.esegui_ri(ri_due_risultati_locali, "principale", ()) != 42
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_due_risultati_locali), len(rig1_due_risultati_locali)],
        )
        != 1
    ):
        raise AssertionError("i due risultati locali Seed perdono ordine o identità")
    codice_due_risultati_locali, simboli_due_risultati_locali = (
        semantica.A64DaRI(ri_due_risultati_locali).costruisci()
    )
    talo_due_risultati_locali = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_due_risultati_locali), len(rig1_due_risultati_locali)],
    ))
    macho_due_risultati_locali = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_due_risultati_locali), len(talo_due_risultati_locali)],
    ))
    if (
        len(codice_due_risultati_locali) != 316
        or len(talo_due_risultati_locali) != 585
        or talo_due_risultati_locali
        != semantica.tale.crea_talo(
            codice_due_risultati_locali, simboli_due_risultati_locali
        )
        or macho_due_risultati_locali
        != semantica.tale.crea_macho(codice_due_risultati_locali)
    ):
        raise AssertionError("catena Seed dei due risultati locali diversa dall'oracolo")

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
        semantica.tale.verifica_tipi(procedure_variante)
        esito_variante = bytes(interprete.call(
            "TalecDueRisultatiLocaliCompostiDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if len(esito_variante) < 12 or u32(esito_variante, 4) != 0:
            raise AssertionError(f"la parte anteriore rifiuta {etichetta}")
        t0z_variante = esito_variante[12:]
        rig1_variante = bytes(interprete.call(
            "TalecRIG1DueRisultatiLocaliCompostiDaT0Z",
            [list(t0z_variante), len(t0z_variante)],
        ))
        ri_variante = semantica.abbassa_ri(procedure_variante)
        codice_variante, simboli_variante = (
            semantica.A64DaRI(ri_variante).costruisci()
        )
        talo_variante = bytes(interprete.call(
            "TalecRIG1BackendDiagnostico",
            [list(rig1_variante), len(rig1_variante)],
        ))
        if (
            t0z_variante
            != tale0_semantica.codifica_risultato_interprocedurale(
                semantica.tale0_centrale(procedure_variante)
            )
            or rig1_variante != semantica.codifica_ri_binaria(ri_variante)
            or semantica.esegui_ri(ri_variante, "principale", ()) != atteso
            or talo_variante
            != semantica.tale.crea_talo(codice_variante, simboli_variante)
        ):
            raise AssertionError(
                f"la variante {etichetta} non conserva l'uscita {atteso}"
            )

    casi_due_risultati_locali_t0z: list[bytes] = []
    mutato = bytearray(t0z_due_risultati_locali); mutato[35] = 2; casi_due_risultati_locali_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_due_risultati_locali); mutato[72] = 2; casi_due_risultati_locali_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_due_risultati_locali); mutato[128] = 0; casi_due_risultati_locali_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_due_risultati_locali); mutato[153] = 1; casi_due_risultati_locali_t0z.append(bytes(mutato))
    for indice, caso in enumerate(casi_due_risultati_locali_t0z):
        if interprete.call(
            "TalecRIG1DueRisultatiLocaliCompostiDaT0Z",
            [list(caso), len(caso)],
        ) != []:
            raise AssertionError(
                f"T0Z1 con due risultati locali ostile {indice} accettata"
            )

    prima_chiamata_due_risultati = rig1_due_risultati_locali.find(
        b"\x06\x00\x00\x04\x00\x00\x00"
    )
    seconda_chiamata_due_risultati = rig1_due_risultati_locali.find(
        b"\x06\x01\x00\x04\x01\x00\x00"
    )
    seconda_analisi_due_risultati = rig1_due_risultati_locali.find(
        b"\x10\x01\x00\x03\x00\x04\x00"
    )
    parametro_errore_due_risultati = rig1_due_risultati_locali.find(
        b"\x0b\x03\x00\x01\x00"
    )
    if min(
        prima_chiamata_due_risultati,
        seconda_chiamata_due_risultati,
        seconda_analisi_due_risultati,
        parametro_errore_due_risultati,
    ) < 0:
        raise AssertionError("struttura dei due risultati locali assente dalla RIG1")
    casi_due_risultati_locali_rig: list[bytes] = []
    mutato = bytearray(rig1_due_risultati_locali); mutato[58] = 2; casi_due_risultati_locali_rig.append(bytes(mutato))
    mutato = bytearray(rig1_due_risultati_locali); mutato[seconda_chiamata_due_risultati + 3] = 1; casi_due_risultati_locali_rig.append(bytes(mutato))
    mutato = bytearray(rig1_due_risultati_locali); mutato[seconda_analisi_due_risultati + 1:seconda_analisi_due_risultati + 3] = (3).to_bytes(2, "little"); casi_due_risultati_locali_rig.append(bytes(mutato))
    mutato = bytearray(rig1_due_risultati_locali); mutato[parametro_errore_due_risultati + 4] = 1; casi_due_risultati_locali_rig.append(bytes(mutato))
    for indice, caso in enumerate(casi_due_risultati_locali_rig):
        if interprete.call(
            "ValidaRIG1Semantica", [list(caso), len(caso)]
        ) != 0:
            raise AssertionError(
                f"RIG1 con due risultati locali ostile {indice} accettata"
            )

    sorgente_inoltro_due_risultati = (
        semantica.VETTORE_INOLTRO_DUE_RISULTATI_COMPOSTI.read_bytes()
    )
    procedure_inoltro_due_risultati = semantica.tale.analizza(
        sorgente_inoltro_due_risultati.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_inoltro_due_risultati)
    t0z_inoltro_due_risultati_attesa = (
        tale0_semantica.codifica_risultato_interprocedurale(
            semantica.tale0_centrale(procedure_inoltro_due_risultati)
        )
    )
    esito_inoltro_due_risultati = bytes(interprete.call(
        "TalecInoltroDueRisultatiCompostiDirettoFrontend",
        [list(sorgente_inoltro_due_risultati), len(sorgente_inoltro_due_risultati)],
    ))
    if (
        len(esito_inoltro_due_risultati) < 12
        or u32(esito_inoltro_due_risultati, 4) != 0
    ):
        raise AssertionError("la parte anteriore Seed rifiuta l'inoltro dei due risultati")
    t0z_inoltro_due_risultati = esito_inoltro_due_risultati[12:]
    if (
        len(t0z_inoltro_due_risultati) != 242
        or t0z_inoltro_due_risultati != t0z_inoltro_due_risultati_attesa
    ):
        raise AssertionError("T0Z1 Seed dell'inoltro dei due risultati diversa dall'oracolo")
    rig1_inoltro_due_risultati = bytes(interprete.call(
        "TalecRIG1InoltroDueRisultatiCompostiDaT0Z",
        [list(t0z_inoltro_due_risultati), len(t0z_inoltro_due_risultati)],
    ))
    rig1_inoltro_due_risultati_comune = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z_inoltro_due_risultati), len(t0z_inoltro_due_risultati)],
    ))
    ri_inoltro_due_risultati = semantica.abbassa_ri(
        procedure_inoltro_due_risultati
    )
    if (
        len(rig1_inoltro_due_risultati) != 394
        or rig1_inoltro_due_risultati_comune != rig1_inoltro_due_risultati
        or rig1_inoltro_due_risultati
        != semantica.codifica_ri_binaria(ri_inoltro_due_risultati)
        or semantica.esegui_ri(ri_inoltro_due_risultati, "principale", ()) != 42
        or interprete.call(
            "ValidaRIG1Strutturale",
            [list(rig1_inoltro_due_risultati), len(rig1_inoltro_due_risultati)],
        )
        != 1
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_inoltro_due_risultati), len(rig1_inoltro_due_risultati)],
        )
        != 1
    ):
        raise AssertionError("l'inoltro Seed perde uno dei due risultati composti")
    codice_inoltro_due_risultati, simboli_inoltro_due_risultati = (
        semantica.A64DaRI(ri_inoltro_due_risultati).costruisci()
    )
    talo_inoltro_due_risultati = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_inoltro_due_risultati), len(rig1_inoltro_due_risultati)],
    ))
    macho_inoltro_due_risultati = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_inoltro_due_risultati), len(talo_inoltro_due_risultati)],
    ))
    if (
        len(codice_inoltro_due_risultati) != 428
        or len(talo_inoltro_due_risultati) != 730
        or talo_inoltro_due_risultati
        != semantica.tale.crea_talo(
            codice_inoltro_due_risultati, simboli_inoltro_due_risultati
        )
        or macho_inoltro_due_risultati
        != semantica.tale.crea_macho(codice_inoltro_due_risultati)
    ):
        raise AssertionError("catena Seed dell'inoltro diversa dall'oracolo")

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
        semantica.tale.verifica_tipi(procedure_variante)
        esito_variante = bytes(interprete.call(
            "TalecInoltroDueRisultatiCompostiDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        if len(esito_variante) < 12 or u32(esito_variante, 4) != 0:
            raise AssertionError(f"la parte anteriore dell'inoltro rifiuta {etichetta}")
        t0z_variante = esito_variante[12:]
        rig1_variante = bytes(interprete.call(
            "TalecRIG1InoltroDueRisultatiCompostiDaT0Z",
            [list(t0z_variante), len(t0z_variante)],
        ))
        ri_variante = semantica.abbassa_ri(procedure_variante)
        codice_variante, simboli_variante = (
            semantica.A64DaRI(ri_variante).costruisci()
        )
        talo_variante = bytes(interprete.call(
            "TalecRIG1BackendDiagnostico",
            [list(rig1_variante), len(rig1_variante)],
        ))
        if (
            t0z_variante
            != tale0_semantica.codifica_risultato_interprocedurale(
                semantica.tale0_centrale(procedure_variante)
            )
            or rig1_variante != semantica.codifica_ri_binaria(ri_variante)
            or semantica.esegui_ri(ri_variante, "principale", ()) != atteso
            or talo_variante
            != semantica.tale.crea_talo(codice_variante, simboli_variante)
        ):
            raise AssertionError(
                f"l'inoltro {etichetta} non conserva l'uscita {atteso}"
            )

    casi_inoltro_due_risultati_t0z: list[bytes] = []
    mutato = bytearray(t0z_inoltro_due_risultati); mutato[35] = 2; casi_inoltro_due_risultati_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_inoltro_due_risultati); mutato[72] = 2; casi_inoltro_due_risultati_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_inoltro_due_risultati); mutato[97] = 1; casi_inoltro_due_risultati_t0z.append(bytes(mutato))
    mutato = bytearray(t0z_inoltro_due_risultati); mutato[223] = 1; casi_inoltro_due_risultati_t0z.append(bytes(mutato))
    for indice, caso in enumerate(casi_inoltro_due_risultati_t0z):
        if interprete.call(
            "TalecRIG1InoltroDueRisultatiCompostiDaT0Z",
            [list(caso), len(caso)],
        ) != []:
            raise AssertionError(
                f"T0Z1 con inoltro di due risultati ostile {indice} accettata"
            )
        if interprete.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(caso), len(caso)],
        ) != []:
            raise AssertionError(
                f"dispatcher comune accetta l'inoltro T0Z1 ostile {indice}"
            )

    parametro_secondo_inoltro = rig1_inoltro_due_risultati.find(
        b"\x01\x03\x00\x04\x01"
    )
    chiamata_gestisce_inoltro = rig1_inoltro_due_risultati.find(
        b"\x06\x02\x00\x01\x02\x00\x02\x00\x00\x01\x00"
    )
    if min(parametro_secondo_inoltro, chiamata_gestisce_inoltro) < 0:
        raise AssertionError("struttura dell'inoltro dei due risultati assente dalla RIG1")
    casi_inoltro_due_risultati_rig: list[bytes] = []
    mutato = bytearray(rig1_inoltro_due_risultati); mutato[58] = 2; casi_inoltro_due_risultati_rig.append(bytes(mutato))
    mutato = bytearray(rig1_inoltro_due_risultati); mutato[137] = 1; casi_inoltro_due_risultati_rig.append(bytes(mutato))
    mutato = bytearray(rig1_inoltro_due_risultati); mutato[parametro_secondo_inoltro + 4] = 2; casi_inoltro_due_risultati_rig.append(bytes(mutato))
    mutato = bytearray(rig1_inoltro_due_risultati); mutato[chiamata_gestisce_inoltro + 5] = 3; casi_inoltro_due_risultati_rig.append(bytes(mutato))
    for indice, caso in enumerate(casi_inoltro_due_risultati_rig):
        if interprete.call(
            "ValidaRIG1Semantica", [list(caso), len(caso)]
        ) != 0:
            raise AssertionError(
                f"RIG1 con inoltro di due risultati ostile {indice} accettata"
            )

    sorgente_ripiego_inoltro = (
        semantica.VETTORE_RIPIEGO_SCALARE_INOLTRO_DUE_RISULTATI_COMPOSTI
        .read_bytes()
    )
    procedure_ripiego_inoltro = semantica.tale.analizza(
        sorgente_ripiego_inoltro.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_ripiego_inoltro)
    t0z_ripiego_inoltro_attesa = (
        tale0_semantica.codifica_risultato_interprocedurale(
            semantica.tale0_centrale(procedure_ripiego_inoltro)
        )
    )
    esito_ripiego_inoltro = bytes(interprete.call(
        "TalecRipiegoScalareInoltroDueRisultatiCompostiDirettoFrontend",
        [list(sorgente_ripiego_inoltro), len(sorgente_ripiego_inoltro)],
    ))
    if len(esito_ripiego_inoltro) < 12 or u32(esito_ripiego_inoltro, 4) != 0:
        raise AssertionError("la parte anteriore Seed rifiuta il quinto argomento")
    t0z_ripiego_inoltro = esito_ripiego_inoltro[12:]
    rig1_ripiego_inoltro = bytes(interprete.call(
        "TalecRIG1RipiegoScalareInoltroDueRisultatiCompostiDaT0Z",
        [list(t0z_ripiego_inoltro), len(t0z_ripiego_inoltro)],
    ))
    rig1_ripiego_inoltro_comune = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z_ripiego_inoltro), len(t0z_ripiego_inoltro)],
    ))
    ri_ripiego_inoltro = semantica.abbassa_ri(procedure_ripiego_inoltro)
    if (
        len(t0z_ripiego_inoltro) != 261
        or t0z_ripiego_inoltro != t0z_ripiego_inoltro_attesa
        or len(rig1_ripiego_inoltro) != 402
        or rig1_ripiego_inoltro_comune != rig1_ripiego_inoltro
        or rig1_ripiego_inoltro != semantica.codifica_ri_binaria(ri_ripiego_inoltro)
        or semantica.esegui_ri(ri_ripiego_inoltro, "principale", ()) != 42
        or interprete.call("ValidaRIG1Strutturale", [list(rig1_ripiego_inoltro), len(rig1_ripiego_inoltro)]) != 1
        or interprete.call("ValidaRIG1Semantica", [list(rig1_ripiego_inoltro), len(rig1_ripiego_inoltro)]) != 1
    ):
        raise AssertionError("la catena Seed perde il quinto argomento scalare")
    codice_ripiego_inoltro, simboli_ripiego_inoltro = (
        semantica.A64DaRI(ri_ripiego_inoltro).costruisci()
    )
    talo_ripiego_inoltro = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_ripiego_inoltro), len(rig1_ripiego_inoltro)],
    ))
    macho_ripiego_inoltro = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_ripiego_inoltro), len(talo_ripiego_inoltro)],
    ))
    if (
        len(codice_ripiego_inoltro) != 444
        or len(talo_ripiego_inoltro) != 746
        or talo_ripiego_inoltro != semantica.tale.crea_talo(
            codice_ripiego_inoltro, simboli_ripiego_inoltro
        )
        or macho_ripiego_inoltro != semantica.tale.crea_macho(
            codice_ripiego_inoltro
        )
    ):
        raise AssertionError("TALO o Mach-O del quinto argomento diverge dall'oracolo")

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
        semantica.tale.verifica_tipi(procedure_variante)
        esito_variante = bytes(interprete.call(
            "TalecRipiegoScalareInoltroDueRisultatiCompostiDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        t0z_variante = esito_variante[12:]
        rig1_variante = bytes(interprete.call(
            "TalecRIG1RipiegoScalareInoltroDueRisultatiCompostiDaT0Z",
            [list(t0z_variante), len(t0z_variante)],
        ))
        ri_variante = semantica.abbassa_ri(procedure_variante)
        codice_variante, simboli_variante = semantica.A64DaRI(ri_variante).costruisci()
        talo_variante = bytes(interprete.call(
            "TalecRIG1BackendDiagnostico", [list(rig1_variante), len(rig1_variante)]
        ))
        if (
            u32(esito_variante, 4) != 0
            or rig1_variante != semantica.codifica_ri_binaria(ri_variante)
            or semantica.esegui_ri(ri_variante, "principale", ()) != atteso
            or talo_variante != semantica.tale.crea_talo(codice_variante, simboli_variante)
        ):
            raise AssertionError(f"la variante {etichetta} perde l'uscita {atteso}")

    casi_ripiego_inoltro_t0z: list[bytes] = []
    for posizione, valore in ((35, 2), (97, 2), (125, 4), (234, 4), (236, 2)):
        mutato = bytearray(t0z_ripiego_inoltro); mutato[posizione] = valore
        casi_ripiego_inoltro_t0z.append(bytes(mutato))
    for indice, caso in enumerate(casi_ripiego_inoltro_t0z):
        if interprete.call(
            "TalecRIG1RipiegoScalareInoltroDueRisultatiCompostiDaT0Z",
            [list(caso), len(caso)],
        ) != []:
            raise AssertionError(f"T0Z1 con quinto argomento ostile {indice} accettata")
        if interprete.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(caso), len(caso)],
        ) != []:
            raise AssertionError(
                f"dispatcher comune accetta il quinto argomento T0Z1 ostile {indice}"
            )
    casi_ripiego_inoltro_rig: list[bytes] = []
    for posizione, valore in ((58, 2), (137, 2), (140, 4), (392, 2)):
        mutato = bytearray(rig1_ripiego_inoltro); mutato[posizione] = valore
        casi_ripiego_inoltro_rig.append(bytes(mutato))
    for indice, caso in enumerate(casi_ripiego_inoltro_rig):
        if interprete.call("ValidaRIG1Semantica", [list(caso), len(caso)]) != 0:
            raise AssertionError(f"RIG1 con quinto argomento ostile {indice} accettata")

    sorgente_verifiche_parametriche = (
        semantica.VETTORE_VERIFICHE_PARAMETRICHE_RISULTATI_INOLTRATI.read_bytes()
    )
    procedure_verifiche_parametriche = semantica.tale.analizza(
        sorgente_verifiche_parametriche.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_verifiche_parametriche)
    t0z_verifiche_parametriche_attesa = (
        tale0_semantica.codifica_risultato_interprocedurale(
            semantica.tale0_centrale(procedure_verifiche_parametriche)
        )
    )
    esito_verifiche_parametriche = bytes(interprete.call(
        "TalecVerificheParametricheRisultatiInoltratiDirettoFrontend",
        [list(sorgente_verifiche_parametriche), len(sorgente_verifiche_parametriche)],
    ))
    if (
        len(esito_verifiche_parametriche) < 12
        or u32(esito_verifiche_parametriche, 4) != 0
    ):
        raise AssertionError("la parte anteriore Seed rifiuta le verifiche parametriche")
    t0z_verifiche_parametriche = esito_verifiche_parametriche[12:]
    rig1_verifiche_parametriche = bytes(interprete.call(
        "TalecRIG1VerificheParametricheRisultatiInoltratiDaT0Z",
        [list(t0z_verifiche_parametriche), len(t0z_verifiche_parametriche)],
    ))
    rig1_verifiche_parametriche_comune = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z_verifiche_parametriche), len(t0z_verifiche_parametriche)],
    ))
    ri_verifiche_parametriche = semantica.abbassa_ri(
        procedure_verifiche_parametriche
    )
    if (
        len(t0z_verifiche_parametriche) != 394
        or t0z_verifiche_parametriche != t0z_verifiche_parametriche_attesa
        or len(rig1_verifiche_parametriche) != 643
        or rig1_verifiche_parametriche_comune != rig1_verifiche_parametriche
        or rig1_verifiche_parametriche
        != semantica.codifica_ri_binaria(ri_verifiche_parametriche)
        or semantica.esegui_ri(
            ri_verifiche_parametriche, "principale", ()
        ) != 42
        or interprete.call(
            "ValidaRIG1Strutturale",
            [list(rig1_verifiche_parametriche), len(rig1_verifiche_parametriche)],
        ) != 1
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_verifiche_parametriche), len(rig1_verifiche_parametriche)],
        ) != 1
    ):
        raise AssertionError("la catena Seed perde le verifiche parametriche")
    codice_verifiche_parametriche, simboli_verifiche_parametriche = (
        semantica.A64DaRI(ri_verifiche_parametriche).costruisci()
    )
    talo_verifiche_parametriche = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_verifiche_parametriche), len(rig1_verifiche_parametriche)],
    ))
    macho_verifiche_parametriche = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_verifiche_parametriche), len(talo_verifiche_parametriche)],
    ))
    if (
        len(codice_verifiche_parametriche) != 692
        or len(talo_verifiche_parametriche) != 1003
        or talo_verifiche_parametriche
        != semantica.tale.crea_talo(
            codice_verifiche_parametriche, simboli_verifiche_parametriche
        )
        or macho_verifiche_parametriche
        != semantica.tale.crea_macho(codice_verifiche_parametriche)
    ):
        raise AssertionError("TALO o Mach-O delle verifiche parametriche diverge")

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
        semantica.tale.verifica_tipi(procedure_variante)
        esito_variante = bytes(interprete.call(
            "TalecVerificheParametricheRisultatiInoltratiDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        t0z_variante = esito_variante[12:]
        rig1_variante = bytes(interprete.call(
            "TalecRIG1VerificheParametricheRisultatiInoltratiDaT0Z",
            [list(t0z_variante), len(t0z_variante)],
        ))
        ri_variante = semantica.abbassa_ri(procedure_variante)
        codice_variante, simboli_variante = semantica.A64DaRI(ri_variante).costruisci()
        talo_variante = bytes(interprete.call(
            "TalecRIG1BackendDiagnostico", [list(rig1_variante), len(rig1_variante)]
        ))
        if (
            u32(esito_variante, 4) != 0
            or rig1_variante != semantica.codifica_ri_binaria(ri_variante)
            or semantica.esegui_ri(ri_variante, "principale", ()) != atteso
            or talo_variante
            != semantica.tale.crea_talo(codice_variante, simboli_variante)
        ):
            raise AssertionError(
                f"la variante parametrica {etichetta} perde l'uscita {atteso}"
            )

    casi_verifiche_parametriche_t0z: list[bytes] = []
    for posizione, valore in (
        (29, 2), (36, 1), (71, 1), (88, 31),
        (97, 2), (162, 1), (179, 43), (369, 2),
    ):
        mutato = bytearray(t0z_verifiche_parametriche)
        mutato[posizione] = valore
        casi_verifiche_parametriche_t0z.append(bytes(mutato))
    for indice, caso in enumerate(casi_verifiche_parametriche_t0z):
        if interprete.call(
            "TalecRIG1VerificheParametricheRisultatiInoltratiDaT0Z",
            [list(caso), len(caso)],
        ) != []:
            raise AssertionError(f"T0Z1 parametrica ostile {indice} accettata")
        if interprete.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(caso), len(caso)],
        ) != []:
            raise AssertionError(
                f"dispatcher comune accetta la T0Z1 parametrica ostile {indice}"
            )

    casi_verifiche_parametriche_rig: list[bytes] = []
    for posizione, valore in (
        (36, 1), (81, 1), (121, 0), (397, 1), (600, 1),
    ):
        mutato = bytearray(rig1_verifiche_parametriche)
        mutato[posizione] = valore
        casi_verifiche_parametriche_rig.append(bytes(mutato))
    for indice, caso in enumerate(casi_verifiche_parametriche_rig):
        if interprete.call(
            "ValidaRIG1Semantica", [list(caso), len(caso)]
        ) != 0:
            raise AssertionError(f"RIG1 parametrica ostile {indice} accettata")

    sorgente_verifiche_fase = (
        semantica.VETTORE_VERIFICHE_FASE_ATTESO_OSSERVATO_RISULTATI_INOLTRATI.read_bytes()
    )
    procedure_verifiche_fase = semantica.tale.analizza(
        sorgente_verifiche_fase.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_verifiche_fase)
    t0z_verifiche_fase_attesa = tale0_semantica.codifica_risultato_interprocedurale(
        semantica.tale0_centrale(procedure_verifiche_fase)
    )
    esito_verifiche_fase = bytes(interprete.call(
        "TalecVerificheFaseAttesoOsservatoRisultatiInoltratiDirettoFrontend",
        [list(sorgente_verifiche_fase), len(sorgente_verifiche_fase)],
    ))
    if len(esito_verifiche_fase) < 12 or u32(esito_verifiche_fase, 4) != 0:
        raise AssertionError("la parte anteriore Seed rifiuta le verifiche di fase")
    t0z_verifiche_fase = esito_verifiche_fase[12:]
    rig1_verifiche_fase = bytes(interprete.call(
        "TalecRIG1VerificheFaseAttesoOsservatoRisultatiInoltratiDaT0Z",
        [list(t0z_verifiche_fase), len(t0z_verifiche_fase)],
    ))
    rig1_verifiche_fase_comune = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z_verifiche_fase), len(t0z_verifiche_fase)],
    ))
    ri_verifiche_fase = semantica.abbassa_ri(procedure_verifiche_fase)
    if (
        len(t0z_verifiche_fase) != 436
        or t0z_verifiche_fase != t0z_verifiche_fase_attesa
        or len(rig1_verifiche_fase) != 659
        or rig1_verifiche_fase_comune != rig1_verifiche_fase
        or rig1_verifiche_fase != semantica.codifica_ri_binaria(ri_verifiche_fase)
        or semantica.esegui_ri(ri_verifiche_fase, "principale", ()) != 42
        or interprete.call(
            "ValidaRIG1Strutturale", [list(rig1_verifiche_fase), len(rig1_verifiche_fase)]
        ) != 1
        or interprete.call(
            "ValidaRIG1Semantica", [list(rig1_verifiche_fase), len(rig1_verifiche_fase)]
        ) != 1
    ):
        raise AssertionError("la catena Seed perde le verifiche di fase")
    codice_verifiche_fase, simboli_verifiche_fase = (
        semantica.A64DaRI(ri_verifiche_fase).costruisci()
    )
    talo_verifiche_fase = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_verifiche_fase), len(rig1_verifiche_fase)],
    ))
    macho_verifiche_fase = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_verifiche_fase), len(talo_verifiche_fase)],
    ))
    if (
        len(codice_verifiche_fase) != 724
        or len(talo_verifiche_fase) != 1035
        or talo_verifiche_fase
        != semantica.tale.crea_talo(codice_verifiche_fase, simboli_verifiche_fase)
        or macho_verifiche_fase
        != semantica.tale.crea_macho(codice_verifiche_fase)
    ):
        raise AssertionError("TALO o Mach-O delle verifiche di fase diverge")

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
        semantica.tale.verifica_tipi(procedure_variante)
        esito_variante = bytes(interprete.call(
            "TalecVerificheFaseAttesoOsservatoRisultatiInoltratiDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        t0z_variante = esito_variante[12:]
        rig1_variante = bytes(interprete.call(
            "TalecRIG1VerificheFaseAttesoOsservatoRisultatiInoltratiDaT0Z",
            [list(t0z_variante), len(t0z_variante)],
        ))
        ri_variante = semantica.abbassa_ri(procedure_variante)
        codice_variante, simboli_variante = semantica.A64DaRI(ri_variante).costruisci()
        talo_variante = bytes(interprete.call(
            "TalecRIG1BackendDiagnostico", [list(rig1_variante), len(rig1_variante)]
        ))
        if (
            u32(esito_variante, 4) != 0
            or rig1_variante != semantica.codifica_ri_binaria(ri_variante)
            or semantica.esegui_ri(ri_variante, "principale", ()) != atteso
            or talo_variante != semantica.tale.crea_talo(codice_variante, simboli_variante)
        ):
            raise AssertionError(
                f"la variante di fase {etichetta} perde l'uscita {atteso}"
            )

    casi_verifiche_fase_t0z: list[bytes] = []
    for posizione, valore in (
        (34, 1), (43, 2), (55, 2), (58, 2), (89, 31),
        (137, 1), (146, 2), (158, 2), (362, 3), (405, 2),
    ):
        mutato = bytearray(t0z_verifiche_fase)
        mutato[posizione] = valore
        casi_verifiche_fase_t0z.append(bytes(mutato))
    for indice, caso in enumerate(casi_verifiche_fase_t0z):
        if interprete.call(
            "TalecRIG1VerificheFaseAttesoOsservatoRisultatiInoltratiDaT0Z",
            [list(caso), len(caso)],
        ) != []:
            raise AssertionError(f"T0Z1 di fase ostile {indice} accettata")
        if interprete.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(caso), len(caso)],
        ) != []:
            raise AssertionError(
                f"dispatcher comune accetta la T0Z1 di fase ostile {indice}"
            )

    casi_verifiche_fase_rig: list[bytes] = []
    for posizione, valore in (
        (34, 1), (36, 2), (37, 1), (67, 2), (72, 9), (147, 9),
    ):
        mutato = bytearray(rig1_verifiche_fase)
        mutato[posizione] = valore
        casi_verifiche_fase_rig.append(bytes(mutato))
    for indice, caso in enumerate(casi_verifiche_fase_rig):
        if interprete.call(
            "ValidaRIG1Semantica", [list(caso), len(caso)]
        ) != 0:
            raise AssertionError(f"RIG1 di fase ostile {indice} accettata")

    sorgente_osservazioni_fase = (
        semantica.VETTORE_OSSERVAZIONI_FASE_CALCOLATE_RISULTATI_INOLTRATI.read_bytes()
    )
    procedure_osservazioni_fase = semantica.tale.analizza(
        sorgente_osservazioni_fase.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_osservazioni_fase)
    t0z_osservazioni_fase_attesa = tale0_semantica.codifica_risultato_interprocedurale(
        semantica.tale0_centrale(procedure_osservazioni_fase)
    )
    esito_osservazioni_fase = bytes(interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_osservazioni_fase), len(sorgente_osservazioni_fase)],
    ))
    if len(esito_osservazioni_fase) < 12 or u32(esito_osservazioni_fase, 4) != 0:
        raise AssertionError("la parte anteriore Seed rifiuta le osservazioni di fase")
    t0z_osservazioni_fase = esito_osservazioni_fase[12:]
    rig1_osservazioni_fase = bytes(interprete.call(
        "TalecRIG1OsservazioniFaseCalcolateRisultatiInoltratiDaT0Z",
        [list(t0z_osservazioni_fase), len(t0z_osservazioni_fase)],
    ))
    ri_osservazioni_fase = semantica.abbassa_ri(procedure_osservazioni_fase)
    if (
        len(t0z_osservazioni_fase) != 538
        or t0z_osservazioni_fase != t0z_osservazioni_fase_attesa
        or len(rig1_osservazioni_fase) != 793
        or rig1_osservazioni_fase != semantica.codifica_ri_binaria(
            ri_osservazioni_fase
        )
        or semantica.esegui_ri(ri_osservazioni_fase, "principale", ()) != 42
        or interprete.call(
            "ValidaRIG1Strutturale",
            [list(rig1_osservazioni_fase), len(rig1_osservazioni_fase)],
        ) != 1
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_osservazioni_fase), len(rig1_osservazioni_fase)],
        ) != 1
    ):
        raise AssertionError("la catena Seed perde le osservazioni di fase")
    codice_osservazioni_fase, simboli_osservazioni_fase = (
        semantica.A64DaRI(ri_osservazioni_fase).costruisci()
    )
    talo_osservazioni_fase = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_osservazioni_fase), len(rig1_osservazioni_fase)],
    ))
    macho_osservazioni_fase = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico",
        [list(talo_osservazioni_fase), len(talo_osservazioni_fase)],
    ))
    if (
        len(codice_osservazioni_fase) != 868
        or len(talo_osservazioni_fase) != 1255
        or talo_osservazioni_fase
        != semantica.tale.crea_talo(
            codice_osservazioni_fase, simboli_osservazioni_fase
        )
        or macho_osservazioni_fase
        != semantica.tale.crea_macho(codice_osservazioni_fase)
    ):
        raise AssertionError("TALO o Mach-O delle osservazioni di fase diverge")

    sorgente_osservazioni_nomi = (
        ROOT / "docs" / "normativa" / "vettori" / "nucleo-semantico"
        / "osservazioni-fase-nomi-parametrici.tale"
    ).read_bytes()
    procedure_osservazioni_nomi = semantica.tale.analizza(
        sorgente_osservazioni_nomi.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_osservazioni_nomi)
    t0z_osservazioni_nomi_attesa = tale0_semantica.codifica_risultato_interprocedurale(
        semantica.tale0_centrale(procedure_osservazioni_nomi)
    )
    esito_osservazioni_nomi = bytes(interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_osservazioni_nomi), len(sorgente_osservazioni_nomi)],
    ))
    t0z_osservazioni_nomi = esito_osservazioni_nomi[12:]
    rig1_osservazioni_nomi = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z_osservazioni_nomi), len(t0z_osservazioni_nomi)],
    ))
    ri_osservazioni_nomi = semantica.abbassa_ri(procedure_osservazioni_nomi)
    if (
        u32(esito_osservazioni_nomi, 4) != 0
        or len(t0z_osservazioni_nomi) != 534
        or t0z_osservazioni_nomi != t0z_osservazioni_nomi_attesa
        or len(rig1_osservazioni_nomi) != 789
        or rig1_osservazioni_nomi != semantica.codifica_ri_binaria(
            ri_osservazioni_nomi
        )
        or b"sondaSintassi" not in t0z_osservazioni_nomi
        or b"sondaTipi" not in t0z_osservazioni_nomi
        or b"sondaSintassi" not in rig1_osservazioni_nomi
        or b"sondaTipi" not in rig1_osservazioni_nomi
        or semantica.esegui_ri(ri_osservazioni_nomi, "principale", ()) != 42
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_osservazioni_nomi), len(rig1_osservazioni_nomi)],
        ) != 1
    ):
        raise AssertionError("i nomi parametrici delle osservazioni divergono")
    for etichetta, sorgente_ostile, errore_atteso in (
        (
            "riferimento-ignoto",
            sorgente_osservazioni_nomi.replace(
                b"4, sondaSintassi()", b"4, assente()", 1
            ),
            1103,
        ),
        (
            "dichiarazione-duplicata",
            sorgente_osservazioni_nomi.replace(
                b"funzione sondaTipi()", b"funzione sondaSintassi()", 1
            ),
            1104,
        ),
    ):
        esito_ostile = bytes(interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        ))
        if len(esito_ostile) < 12 or u32(esito_ostile, 4) != errore_atteso:
            raise AssertionError(
                f"osservazioni nominali {etichetta}: diagnostica inattesa"
            )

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
        semantica.tale.verifica_tipi(procedure_variante)
        esito_variante = bytes(interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_variante), len(sorgente_variante)],
        ))
        t0z_variante = esito_variante[12:]
        rig1_variante = bytes(interprete.call(
            "TalecRIG1OsservazioniFaseCalcolateRisultatiInoltratiDaT0Z",
            [list(t0z_variante), len(t0z_variante)],
        ))
        ri_variante = semantica.abbassa_ri(procedure_variante)
        codice_variante, simboli_variante = semantica.A64DaRI(
            ri_variante
        ).costruisci()
        talo_variante = bytes(interprete.call(
            "TalecRIG1BackendDiagnostico", [list(rig1_variante), len(rig1_variante)]
        ))
        if (
            u32(esito_variante, 4) != 0
            or rig1_variante != semantica.codifica_ri_binaria(ri_variante)
            or semantica.esegui_ri(ri_variante, "principale", ()) != atteso
            or talo_variante
            != semantica.tale.crea_talo(codice_variante, simboli_variante)
        ):
            raise AssertionError(
                f"la variante delle osservazioni {etichetta} perde l'uscita {atteso}"
            )

    casi_osservazioni_fase_t0z: list[bytes] = []
    for posizione, valore in (
        (4, 5), (15, 2), (33, 1), (34, 4), (40, 10), (65, 2),
        (79, 1), (80, 4), (86, 10), (111, 2), (206, 2), (409, 1),
    ):
        mutato = bytearray(t0z_osservazioni_fase)
        mutato[posizione] = valore
        casi_osservazioni_fase_t0z.append(bytes(mutato))
    for indice, caso in enumerate(casi_osservazioni_fase_t0z):
        if interprete.call(
            "TalecRIG1OsservazioniFaseCalcolateRisultatiInoltratiDaT0Z",
            [list(caso), len(caso)],
        ) != []:
            raise AssertionError(f"T0Z1 con osservazioni ostile {indice} accettata")

    casi_osservazioni_fase_rig: list[bytes] = []
    for posizione, valore in (
        (4, 5), (32, 2), (33, 1), (34, 4), (36, 2), (55, 255), (73, 9),
    ):
        mutato = bytearray(rig1_osservazioni_fase)
        mutato[posizione] = valore
        casi_osservazioni_fase_rig.append(bytes(mutato))
    for indice, caso in enumerate(casi_osservazioni_fase_rig):
        if interprete.call(
            "ValidaRIG1Semantica", [list(caso), len(caso)]
        ) != 0:
            raise AssertionError(f"RIG1 con osservazioni ostile {indice} accettata")

    rig1_memoria_per_sorgente: dict[str, bytes] = {}
    for nome_memoria, dimensione_rig1 in (
        ("accesso-quarto.tale", 81),
        ("lunghezza-frame.tale", 85),
    ):
        sorgente_memoria = (
            ROOT / "docs" / "normativa" / "vettori" / "memoria-posseduta"
            / nome_memoria
        ).read_bytes()
        procedure_memoria = semantica.tale.analizza(
            sorgente_memoria.decode("utf-8")
        )
        semantica.tale.verifica_tipi(procedure_memoria)
        ri_memoria = semantica.abbassa_ri(procedure_memoria)
        esito_memoria = bytes(interprete.call(
            "TalecLegamiScalariDirettoFrontend",
            [list(sorgente_memoria), len(sorgente_memoria)],
        ))
        if len(esito_memoria) < 12 or u32(esito_memoria, 4) != 0:
            raise AssertionError(
                f"la parte anteriore comune rifiuta {nome_memoria}"
            )
        t0z_memoria = esito_memoria[12:]
        rig1_memoria = bytes(interprete.call(
            "TalecRIG1DaT0Z", [list(t0z_memoria), len(t0z_memoria)]
        ))
        rig1_memoria_attesa = semantica.codifica_ri_binaria(ri_memoria)
        if (
            len(rig1_memoria) != dimensione_rig1
            or rig1_memoria != rig1_memoria_attesa
            or semantica.esegui_ri(ri_memoria, "principale", ()) != 42
            or interprete.call(
                "ValidaRIG1Strutturale", [list(rig1_memoria), len(rig1_memoria)]
            ) != 1
            or interprete.call(
                "ValidaRIG1Semantica", [list(rig1_memoria), len(rig1_memoria)]
            ) != 1
        ):
            raise AssertionError(
                f"la RIG1 Seed del vettore posseduto diverge: {nome_memoria}"
            )
        codice_memoria, simboli_memoria = semantica.A64DaRI(
            ri_memoria
        ).costruisci()
        talo_memoria = bytes(interprete.call(
            "TalecRIG1BackendDiagnostico",
            [list(rig1_memoria), len(rig1_memoria)],
        ))
        macho_memoria = bytes(interprete.call(
            "TaleldRIG1TaloDiagnostico",
            [list(talo_memoria), len(talo_memoria)],
        ))
        if (
            talo_memoria
            != semantica.tale.crea_talo(codice_memoria, simboli_memoria)
            or macho_memoria != semantica.tale.crea_macho(codice_memoria)
        ):
            raise AssertionError(
                f"TALO o Mach-O del vettore posseduto diverge: {nome_memoria}"
            )
        rig1_memoria_per_sorgente[nome_memoria] = rig1_memoria

    rig1_memoria = rig1_memoria_per_sorgente["accesso-quarto.tale"]
    posizione_inizializza = rig1_memoria.find(b"\x17\x00\x00\x06")
    posizione_indice = rig1_memoria.find(b"\x02\x01\x00\x01\x03\x00")
    posizione_accesso = rig1_memoria.find(b"\x18\x02\x00\x01")
    if min(posizione_inizializza, posizione_indice, posizione_accesso) < 0:
        raise AssertionError("operazioni possedute assenti dalla RIG1")
    casi_memoria_ostili: list[bytes] = []
    mutato = bytearray(rig1_memoria)
    mutato[posizione_inizializza + 3] = 5
    casi_memoria_ostili.append(bytes(mutato))
    casi_memoria_ostili.append(rig1_memoria[:-1])
    mutato = bytearray(rig1_memoria)
    mutato[posizione_accesso + 4:posizione_accesso + 6] = (99).to_bytes(2, "little")
    casi_memoria_ostili.append(bytes(mutato))
    mutato = bytearray(rig1_memoria)
    mutato[posizione_indice + 3] = 2
    casi_memoria_ostili.append(bytes(mutato))
    mutato = bytearray(rig1_memoria)
    chiamata_illegale = bytes((6, 2, 0, 1, 0, 0, 1, 0, 0))
    mutato[posizione_accesso:posizione_accesso + 10] = chiamata_illegale
    for posizione_dimensione in (6, 11, 34):
        dimensione = int.from_bytes(mutato[posizione_dimensione:posizione_dimensione + 4], "little")
        mutato[posizione_dimensione:posizione_dimensione + 4] = (dimensione - 1).to_bytes(4, "little")
    casi_memoria_ostili.append(bytes(mutato))
    for indice, caso in enumerate(casi_memoria_ostili):
        if interprete.call(
            "ValidaRIG1Semantica", [list(caso), len(caso)]
        ) != 0:
            raise AssertionError(f"RIG1 posseduta ostile {indice} accettata")
        diagnostica = bytes(interprete.call(
            "TalecRIG1BackendDiagnostico", [list(caso), len(caso)]
        ))
        if not diagnostica.startswith(b"TRG1"):
            raise AssertionError(
                f"backend Seed non diagnostica la RIG1 posseduta ostile {indice}"
            )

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
    legame_intero = prima_radice(t0z_prodotto_con_legame)
    mutato = bytearray(t0z_prodotto_con_legame); mutato[legame_intero + 2] = 3; casi.append(bytes(mutato))
    riferimento_intero = t0z_prodotto_con_legame.find(b"\x13\x01\x02\x00", legame_intero)
    if riferimento_intero < 0:
        raise AssertionError("riferimento locale Intero assente dalla T0Z1 di riferimento")
    mutato = bytearray(t0z_prodotto_con_legame); mutato[riferimento_intero + 1] = 3; casi.append(bytes(mutato))
    mutato = bytearray(t0z_prodotto_con_legame); mutato[riferimento_intero + 3] = 1; casi.append(bytes(mutato))
    legame0 = prima_radice(t0z_prodotto_con_due_legami)
    dim_iniziale0 = u32(t0z_prodotto_con_due_legami, legame0 + 4)
    legame1 = legame0 + 12 + dim_iniziale0
    mutato = bytearray(t0z_prodotto_con_due_legami); mutato[legame0 + 3] = 1; casi.append(bytes(mutato))
    mutato = bytearray(t0z_prodotto_con_due_legami); mutato[legame1 + 3] = 0; casi.append(bytes(mutato))
    riferimento_secondo = t0z_prodotto_con_due_legami.find(b"\x13\x01\x02\x00", legame1 + 8)
    if riferimento_secondo < 0:
        raise AssertionError("riferimento al primo legame assente dalla T0Z1 di riferimento")
    mutato = bytearray(t0z_prodotto_con_due_legami); mutato[riferimento_secondo + 3] = 1; casi.append(bytes(mutato))
    riferimento_corpo = t0z_prodotto_con_due_legami.find(b"\x13\x01\x02\x01", legame1 + 8)
    if riferimento_corpo < 0:
        raise AssertionError("riferimento al secondo legame assente dalla T0Z1 di riferimento")
    mutato = bytearray(t0z_prodotto_con_due_legami); mutato[riferimento_corpo + 3] = 2; casi.append(bytes(mutato))
    carico_parametrico = 15
    nome_parametrico_n = u16(t0z_prodotto_con_parametro, carico_parametrico + 1)
    arita_parametrica = carico_parametrico + 3 + nome_parametrico_n
    mutato = bytearray(t0z_prodotto_con_parametro); mutato[arita_parametrica] = 0; casi.append(bytes(mutato))
    riferimento_parametro = t0z_prodotto_con_parametro.find(b"\x0b\x01\x01\x00")
    if riferimento_parametro < 0:
        raise AssertionError("riferimento al parametro assente dalla T0Z1 parametrica")
    mutato = bytearray(t0z_prodotto_con_parametro); mutato[riferimento_parametro + 3] = 1; casi.append(bytes(mutato))
    riferimento_locale = t0z_prodotto_con_parametro.find(b"\x13\x01\x02\x00")
    if riferimento_locale < 0:
        raise AssertionError("riferimento al legame assente dalla T0Z1 parametrica")
    mutato = bytearray(t0z_prodotto_con_parametro); mutato[riferimento_locale + 3] = 1; casi.append(bytes(mutato))
    chiamata_parametrica = t0z_prodotto_con_parametro.find(b"\x0c\x01\x00\x00\x01\x01\x01\x01")
    if chiamata_parametrica < 0:
        raise AssertionError("chiamata assente dalla T0Z1 parametrica")
    mutato = bytearray(t0z_prodotto_con_parametro); mutato[chiamata_parametrica + 2:chiamata_parametrica + 4] = (1).to_bytes(2, "little"); casi.append(bytes(mutato))
    nome_due_parametri_n = u16(t0z_prodotto_con_due_parametri, carico_parametrico + 1)
    arita_due_parametri = carico_parametrico + 3 + nome_due_parametri_n
    mutato = bytearray(t0z_prodotto_con_due_parametri); mutato[arita_due_parametri] = 1; casi.append(bytes(mutato))
    parametro0_due = arita_due_parametri + 1
    parametro1_due = parametro0_due + 3 + u16(t0z_prodotto_con_due_parametri, parametro0_due)
    tipo_parametro1_due = parametro1_due + 2 + u16(t0z_prodotto_con_due_parametri, parametro1_due)
    mutato = bytearray(t0z_prodotto_con_due_parametri); mutato[tipo_parametro1_due] = 2; casi.append(bytes(mutato))
    riferimento_parametro1_due = t0z_prodotto_con_due_parametri.find(b"\x0b\x01\x01\x01")
    if riferimento_parametro1_due < 0:
        raise AssertionError("riferimento al secondo parametro assente dalla T0Z1")
    mutato = bytearray(t0z_prodotto_con_due_parametri); mutato[riferimento_parametro1_due + 3] = 2; casi.append(bytes(mutato))
    riferimento_locale_due = t0z_prodotto_con_due_parametri.find(b"\x13\x01\x02\x00")
    if riferimento_locale_due < 0:
        raise AssertionError("riferimento al legame assente dalla T0Z1 a due parametri")
    mutato = bytearray(t0z_prodotto_con_due_parametri); mutato[riferimento_locale_due + 3] = 1; casi.append(bytes(mutato))
    chiamata_due = t0z_prodotto_con_due_parametri.find(b"\x0c\x01\x00\x00\x02\x01\x01\x01\x02")
    if chiamata_due < 0:
        raise AssertionError("chiamata binaria assente dalla T0Z1 a due parametri")
    mutato = bytearray(t0z_prodotto_con_due_parametri); mutato[chiamata_due + 8] = 1; casi.append(bytes(mutato))
    chiamata_esterna_composta = t0z_prodotto_composto.find(b"\x0c\x01\x01\x00\x01\x01\x01\x01")
    chiamata_interna_composta = t0z_prodotto_composto.find(b"\x0c\x01\x00\x00\x02\x01\x01\x01\x02")
    if chiamata_esterna_composta < 0 or chiamata_interna_composta < 0:
        raise AssertionError("chiamate annidate assenti dalla T0Z1 composta")
    mutato = bytearray(t0z_prodotto_composto); mutato[chiamata_esterna_composta + 2:chiamata_esterna_composta + 4] = (2).to_bytes(2, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z_prodotto_composto); mutato[chiamata_esterna_composta + 4] = 2; casi.append(bytes(mutato))
    mutato = bytearray(t0z_prodotto_composto); mutato[chiamata_esterna_composta + 8:chiamata_esterna_composta + 12] = (256).to_bytes(4, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z_prodotto_composto); mutato[chiamata_interna_composta + 2:chiamata_interna_composta + 4] = (1).to_bytes(2, "little"); casi.append(bytes(mutato))
    legame_composto_nominato = t0z_prodotto_composto_nominato.rfind(b"\x12\x01\x01\x00")
    riferimenti_composto_nominato = [
        i for i in range(len(t0z_prodotto_composto_nominato) - 3)
        if i > legame_composto_nominato
        and t0z_prodotto_composto_nominato[i:i + 4] == b"\x13\x01\x02\x00"
    ]
    if legame_composto_nominato < 0 or len(riferimenti_composto_nominato) != 2:
        raise AssertionError("legame o riferimenti assenti dalla T0Z1 composta nominata")
    mutato = bytearray(t0z_prodotto_composto_nominato); mutato[legame_composto_nominato + 3] = 1; casi.append(bytes(mutato))
    mutato = bytearray(t0z_prodotto_composto_nominato); mutato[legame_composto_nominato + 4:legame_composto_nominato + 8] = (38).to_bytes(4, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z_prodotto_composto_nominato); mutato[legame_composto_nominato + 45:legame_composto_nominato + 49] = (21).to_bytes(4, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z_prodotto_composto_nominato); mutato[riferimenti_composto_nominato[0] + 2] = 1; casi.append(bytes(mutato))
    mutato = bytearray(t0z_prodotto_composto_nominato); mutato[riferimenti_composto_nominato[1] + 3] = 1; casi.append(bytes(mutato))
    chiamata_due_risultati = t0z_due_risultati_calcolati.rfind(b"\x0c\x01\x00\x00\x02\x01\x01\x01\x02")
    chiamate_argomento = [
        i for i in range(len(t0z_due_risultati_calcolati) - 7)
        if t0z_due_risultati_calcolati[i:i + 8] == b"\x0c\x01\x01\x00\x01\x01\x01\x01"
    ]
    mutato = bytearray(t0z_due_risultati_calcolati); mutato[chiamata_due_risultati + 2:chiamata_due_risultati + 4] = (2).to_bytes(2, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z_due_risultati_calcolati); mutato[chiamata_due_risultati + 4] = 1; casi.append(bytes(mutato))
    mutato = bytearray(t0z_due_risultati_calcolati); mutato[chiamata_due_risultati + 9:chiamata_due_risultati + 13] = (17).to_bytes(4, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z_due_risultati_calcolati); mutato[chiamate_argomento[0] + 2:chiamate_argomento[0] + 4] = (0).to_bytes(2, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z_due_risultati_calcolati); mutato[chiamate_argomento[1] + 4] = 2; casi.append(bytes(mutato))
    legame0_due_risultati_nominati = t0z_due_risultati_calcolati_nominati.rfind(
        b"\x12\x01\x01\x00"
    )
    legame1_due_risultati_nominati = t0z_due_risultati_calcolati_nominati.rfind(
        b"\x12\x01\x01\x01"
    )
    riferimenti_due_risultati_nominati = [
        i
        for i in range(len(t0z_due_risultati_calcolati_nominati) - 3)
        if i > legame1_due_risultati_nominati
        and t0z_due_risultati_calcolati_nominati[i:i + 3] == b"\x13\x01\x02"
    ]
    if (
        legame0_due_risultati_nominati < 0
        or legame1_due_risultati_nominati < 0
        or len(riferimenti_due_risultati_nominati) != 2
    ):
        raise AssertionError("legami o riferimenti assenti dalla T0Z1 nominata")
    mutato = bytearray(t0z_due_risultati_calcolati_nominati); mutato[legame0_due_risultati_nominati + 3] = 1; casi.append(bytes(mutato))
    mutato = bytearray(t0z_due_risultati_calcolati_nominati); mutato[legame1_due_risultati_nominati + 3] = 0; casi.append(bytes(mutato))
    mutato = bytearray(t0z_due_risultati_calcolati_nominati); mutato[legame0_due_risultati_nominati + 4:legame0_due_risultati_nominati + 8] = (17).to_bytes(4, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z_due_risultati_calcolati_nominati); mutato[legame1_due_risultati_nominati + 24:legame1_due_risultati_nominati + 28] = (26).to_bytes(4, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z_due_risultati_calcolati_nominati); mutato[riferimenti_due_risultati_nominati[0] + 3] = 2; casi.append(bytes(mutato))
    mutato = bytearray(t0z_due_risultati_calcolati_nominati); mutato[riferimenti_due_risultati_nominati[1] + 2] = 1; casi.append(bytes(mutato))
    legame0_due_produttori = t0z_due_produttori_distinti.rfind(b"\x12\x01\x01\x00")
    legame1_due_produttori = t0z_due_produttori_distinti.rfind(b"\x12\x01\x01\x01")
    chiamata_secondo_produttore = t0z_due_produttori_distinti.rfind(
        b"\x0c\x01\x02\x00\x01\x01\x01\x01"
    )
    riferimenti_due_produttori = [
        i for i in range(len(t0z_due_produttori_distinti) - 3)
        if i > legame1_due_produttori
        and t0z_due_produttori_distinti[i:i + 3] == b"\x13\x01\x02"
    ]
    if (
        legame0_due_produttori < 0
        or legame1_due_produttori < 0
        or chiamata_secondo_produttore < 0
        or len(riferimenti_due_produttori) != 2
    ):
        raise AssertionError("provenienze, legami o riferimenti assenti dalla T0Z1")
    mutato = bytearray(t0z_due_produttori_distinti); mutato[legame0_due_produttori + 3] = 1; casi.append(bytes(mutato))
    mutato = bytearray(t0z_due_produttori_distinti); mutato[legame1_due_produttori + 3] = 0; casi.append(bytes(mutato))
    mutato = bytearray(t0z_due_produttori_distinti); mutato[legame0_due_produttori + 4:legame0_due_produttori + 8] = (17).to_bytes(4, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z_due_produttori_distinti); mutato[legame1_due_produttori + 24:legame1_due_produttori + 28] = (26).to_bytes(4, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z_due_produttori_distinti); mutato[chiamata_secondo_produttore + 2:chiamata_secondo_produttore + 4] = (4).to_bytes(2, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z_due_produttori_distinti); mutato[riferimenti_due_produttori[0] + 3] = 2; casi.append(bytes(mutato))
    mutato = bytearray(t0z_due_produttori_distinti); mutato[riferimenti_due_produttori[1] + 2] = 1; casi.append(bytes(mutato))
    legame0_riuso = t0z_riuso_risultato.rfind(b"\x12\x01\x01\x00")
    legame1_riuso = t0z_riuso_risultato.rfind(b"\x12\x01\x01\x01")
    chiamata_produttore_riuso = t0z_riuso_risultato.rfind(
        b"\x0c\x01\x02\x00\x01\x01\x01\x01"
    )
    riferimenti_riuso = [
        i for i in range(len(t0z_riuso_risultato) - 3)
        if i > legame1_riuso
        and t0z_riuso_risultato[i:i + 3] == b"\x13\x01\x02"
    ]
    if (
        legame0_riuso < 0
        or legame1_riuso < 0
        or chiamata_produttore_riuso < 0
        or len(riferimenti_riuso) != 3
    ):
        raise AssertionError("ventaglio, legami o riferimenti assenti dalla T0Z1")
    mutato = bytearray(t0z_riuso_risultato); mutato[legame0_riuso + 3] = 1; casi.append(bytes(mutato))
    mutato = bytearray(t0z_riuso_risultato); mutato[legame0_riuso + 4:legame0_riuso + 8] = (17).to_bytes(4, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z_riuso_risultato); mutato[legame1_riuso + 3] = 0; casi.append(bytes(mutato))
    mutato = bytearray(t0z_riuso_risultato); mutato[chiamata_produttore_riuso + 2:chiamata_produttore_riuso + 4] = (4).to_bytes(2, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z_riuso_risultato); mutato[riferimenti_riuso[0] + 3] = 1; casi.append(bytes(mutato))
    mutato = bytearray(t0z_riuso_risultato); mutato[riferimenti_riuso[1] + 3] = 2; casi.append(bytes(mutato))
    mutato = bytearray(t0z_riuso_risultato); mutato[riferimenti_riuso[2] + 2] = 1; casi.append(bytes(mutato))
    legame0_ricomposizione = t0z_ricomposizione.rfind(b"\x12\x01\x01\x00")
    legame1_ricomposizione = t0z_ricomposizione.rfind(b"\x12\x01\x01\x01")
    legame2_ricomposizione = t0z_ricomposizione.rfind(b"\x12\x01\x01\x02")
    chiamata_consumatore0 = t0z_ricomposizione.rfind(
        b"\x0c\x01\x02\x00\x01\x01\x01\x01"
    )
    chiamata_consumatore1 = t0z_ricomposizione.rfind(
        b"\x0c\x01\x03\x00\x01\x01\x01\x01"
    )
    riferimenti_ricomposizione = [
        i for i in range(len(t0z_ricomposizione) - 3)
        if i > legame0_ricomposizione
        and t0z_ricomposizione[i:i + 3] == b"\x13\x01\x02"
    ]
    if (
        min(legame0_ricomposizione, legame1_ricomposizione, legame2_ricomposizione,
            chiamata_consumatore0, chiamata_consumatore1) < 0
        or len(riferimenti_ricomposizione) != 4
    ):
        raise AssertionError("diamante, legami o riferimenti assenti dalla T0Z1")
    mutato = bytearray(t0z_ricomposizione); mutato[legame0_ricomposizione + 3] = 1; casi.append(bytes(mutato))
    mutato = bytearray(t0z_ricomposizione); mutato[legame0_ricomposizione + 4:legame0_ricomposizione + 8] = (17).to_bytes(4, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z_ricomposizione); mutato[legame1_ricomposizione + 3] = 0; casi.append(bytes(mutato))
    mutato = bytearray(t0z_ricomposizione); mutato[legame2_ricomposizione + 3] = 1; casi.append(bytes(mutato))
    mutato = bytearray(t0z_ricomposizione); mutato[chiamata_consumatore0 + 2:chiamata_consumatore0 + 4] = (5).to_bytes(2, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z_ricomposizione); mutato[chiamata_consumatore1 + 2:chiamata_consumatore1 + 4] = (5).to_bytes(2, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z_ricomposizione); mutato[riferimenti_ricomposizione[0] + 3] = 3; casi.append(bytes(mutato))
    mutato = bytearray(t0z_ricomposizione); mutato[riferimenti_ricomposizione[3] + 2] = 1; casi.append(bytes(mutato))
    alternativa_condizionale = t0z_ventaglio_condizionale.find(b"\x0f\x01")
    if alternativa_condizionale < 0:
        raise AssertionError("alternativa del ventaglio condizionale assente")
    dim_condizione = u32(t0z_ventaglio_condizionale, alternativa_condizionale + 2)
    posizione_vero_n = alternativa_condizionale + 6 + dim_condizione
    dim_vero = u32(t0z_ventaglio_condizionale, posizione_vero_n)
    inizio_vero = posizione_vero_n + 4
    posizione_falso_n = inizio_vero + dim_vero
    dim_falso = u32(t0z_ventaglio_condizionale, posizione_falso_n)
    inizio_falso = posizione_falso_n + 4
    chiamata_vera = t0z_ventaglio_condizionale.find(
        b"\x0c\x01", inizio_vero, posizione_falso_n
    )
    chiamata_falsa = t0z_ventaglio_condizionale.find(
        b"\x0c\x01", inizio_falso, inizio_falso + dim_falso
    )
    riferimento_vero = t0z_ventaglio_condizionale.find(
        b"\x0b\x01\x01\x00", chiamata_vera, posizione_falso_n
    )
    if min(chiamata_vera, chiamata_falsa, riferimento_vero) < 0:
        raise AssertionError("struttura T0Z1 del ventaglio condizionale incompleta")
    mutato = bytearray(t0z_ventaglio_condizionale); mutato[alternativa_condizionale + 1] = 2; casi.append(bytes(mutato))
    mutato = bytearray(t0z_ventaglio_condizionale); mutato[alternativa_condizionale + 2:alternativa_condizionale + 6] = (dim_condizione + 1).to_bytes(4, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z_ventaglio_condizionale); mutato[posizione_vero_n:posizione_vero_n + 4] = (dim_vero - 1).to_bytes(4, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z_ventaglio_condizionale); mutato[posizione_falso_n:posizione_falso_n + 4] = (dim_falso + 1).to_bytes(4, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z_ventaglio_condizionale); mutato[chiamata_vera + 2:chiamata_vera + 4] = (5).to_bytes(2, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z_ventaglio_condizionale); mutato[chiamata_falsa + 2:chiamata_falsa + 4] = (5).to_bytes(2, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z_ventaglio_condizionale); mutato[riferimento_vero + 3] = 2; casi.append(bytes(mutato))
    mutato = bytearray(t0z_ventaglio_condizionale); mutato[chiamata_falsa + 4] = 3; casi.append(bytes(mutato))
    costruzione_risultato = t0z_risultato.find(b"\x14\x04")
    recupero_risultato = t0z_risultato.find(b"\x15\x01")
    chiamate_risultato = [
        posizione
        for posizione in range(len(t0z_risultato) - 1)
        if t0z_risultato[posizione:posizione + 2] == b"\x0c\x04"
    ]
    if (
        costruzione_risultato < 0
        or recupero_risultato < 0
        or len(chiamate_risultato) != 2
    ):
        raise AssertionError("struttura T0Z1 del risultato incompleta")
    mutato = bytearray(t0z_risultato); mutato[costruzione_risultato + 1] = 1; casi.append(bytes(mutato))
    mutato = bytearray(t0z_risultato); mutato[costruzione_risultato + 2] = 2; casi.append(bytes(mutato))
    mutato = bytearray(t0z_risultato); mutato[costruzione_risultato + 3:costruzione_risultato + 7] = (5).to_bytes(4, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z_risultato); mutato[costruzione_risultato + 8] = 2; casi.append(bytes(mutato))
    mutato = bytearray(t0z_risultato); mutato[24] = 1; casi.append(bytes(mutato))
    for chiamata_risultato in chiamate_risultato:
        mutato = bytearray(t0z_risultato); mutato[chiamata_risultato + 1] = 1; casi.append(bytes(mutato))
    mutato = bytearray(t0z_risultato); mutato[recupero_risultato + 1] = 4; casi.append(bytes(mutato))
    mutato = bytearray(t0z_risultato); mutato[recupero_risultato + 2:recupero_risultato + 6] = (u32(t0z_risultato, recupero_risultato + 2) + 1).to_bytes(4, "little"); casi.append(bytes(mutato))
    mutato = bytearray(t0z_risultato); mutato[-3] = 2; casi.append(bytes(mutato))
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
    procedure_risultato_rig, blocchi_risultato_rig, _ = struttura_rig1(
        rig1_risultato
    )
    istruzioni_risultato_rig = istruzioni_rig1(
        rig1_risultato, blocchi_risultato_rig
    )
    iniezione_risultato = next(
        p for p in istruzioni_risultato_rig if rig1_risultato[p] == 15
    )
    chiamate_risultato_rig = [
        p for p in istruzioni_risultato_rig if rig1_risultato[p] == 6
    ]
    ritorni_risultato_rig = [
        p for p in istruzioni_risultato_rig if rig1_risultato[p] == 9
    ]
    salto_somma_risultato = next(
        p for p in istruzioni_risultato_rig if rig1_risultato[p] == 16
    )
    lato_risultato_ostile = bytearray(rig1_risultato)
    lato_risultato_ostile[iniezione_risultato + 4] = 2
    if interprete.call(
        "ValidaRIG1Strutturale",
        [list(lato_risultato_ostile), len(lato_risultato_ostile)],
    ) != 0:
        raise AssertionError("lato del risultato fuori dominio accettato")
    casi_risultato_strutturali: list[bytes] = []
    mutato = bytearray(rig1_risultato); mutato[24] = 1; casi_risultato_strutturali.append(bytes(mutato))
    mutato = bytearray(rig1_risultato); mutato[ritorni_risultato_rig[0] + 1:ritorni_risultato_rig[0] + 3] = (0).to_bytes(2, "little"); casi_risultato_strutturali.append(bytes(mutato))
    for chiamata_risultato_rig in chiamate_risultato_rig:
        mutato = bytearray(rig1_risultato); mutato[chiamata_risultato_rig + 3] = 1; casi_risultato_strutturali.append(bytes(mutato))
    mutato = bytearray(rig1_risultato); mutato[salto_somma_risultato + 1:salto_somma_risultato + 3] = (9).to_bytes(2, "little"); casi_risultato_strutturali.append(bytes(mutato))
    for indice, caso in enumerate(casi_risultato_strutturali):
        if interprete.call(
            "ValidaRIG1Strutturale", [list(caso), len(caso)]
        ) != 0:
            raise AssertionError(
                f"caso risultato strutturale {indice} accettato"
            )
        if interprete.call(
            "TalecRIG1Backend", [list(caso), len(caso)]
        ) != []:
            raise AssertionError(
                f"caso risultato strutturale {indice} raggiunge il backend"
            )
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
    prima_forma_prodotto = next(
        p for p in posizioni_coppia if rig1_coppia[p] == 13
    )
    celle_interne_ostili = bytearray(rig1_coppia)
    celle_interne_ostili[
        prima_forma_prodotto + 1:prima_forma_prodotto + 3
    ] = (26).to_bytes(2, "little")
    if interprete.call(
        "RisorseRIGB", [list(celle_interne_ostili), len(celle_interne_ostili)]
    ) != 0:
        raise AssertionError("limite di trentadue celle interne RIG1 non applicato")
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

    sorgente_politica_risultati = (
        ROOT
        / "docs/normativa/vettori/nucleo-semantico/"
        "osservazioni-fase-politica-risultati.tale"
    ).read_bytes()
    procedure_politica_risultati = semantica.tale.analizza(
        sorgente_politica_risultati.decode("utf-8")
    )
    semantica.tale.verifica_tipi(procedure_politica_risultati)
    t0z_politica_attesa = tale0_semantica.codifica_risultato_interprocedurale(
        semantica.tale0_centrale(procedure_politica_risultati)
    )
    esito_politica = bytes(interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_politica_risultati), len(sorgente_politica_risultati)],
    ))
    if len(esito_politica) < 12 or u32(esito_politica, 4) != 0:
        raise AssertionError("la parte anteriore Seed rifiuta la politica dei risultati")
    t0z_politica = esito_politica[12:]
    rig1_politica = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z_politica), len(t0z_politica)],
    ))
    ri_politica = semantica.abbassa_ri(procedure_politica_risultati)
    politica = next(
        procedura
        for procedura in ri_politica["procedure"]
        if procedura["nome"] == "combina"
    )
    principale_politica = next(
        procedura
        for procedura in ri_politica["procedure"]
        if procedura["nome"] == "principale"
    )
    chiamata_politica = principale_politica["blocchi"][0]["istruzioni"][-2]
    if (
        len(t0z_politica) != 1136
        or t0z_politica != t0z_politica_attesa
        or len(rig1_politica) != 1297
        or rig1_politica != semantica.codifica_ri_binaria(ri_politica)
        or politica["parametri"] != ["Somma[Intero,Intero]"] * 3
        or len(politica["blocchi"]) != 7
        or chiamata_politica.get("procedura") != "combina"
        or chiamata_politica.get("argomenti") != ["%12", "%13", "%3"]
        or semantica.esegui_ri(ri_politica, "principale", ()) != 42
        or interprete.call(
            "ValidaRIG1Semantica", [list(rig1_politica), len(rig1_politica)]
        ) != 1
        or interprete.call(
            "RisorseRIGB", [list(rig1_politica), len(rig1_politica)]
        ) != 1
    ):
        raise AssertionError("la catena Seed perde la politica dei risultati")
    codice_politica, simboli_politica = semantica.A64DaRI(ri_politica).costruisci()
    talo_politica = bytes(interprete.call(
        "TalecRIG1BackendDiagnostico",
        [list(rig1_politica), len(rig1_politica)],
    ))
    macho_politica = bytes(interprete.call(
        "TaleldRIG1TaloDiagnostico", [list(talo_politica), len(talo_politica)]
    ))
    if (
        len(codice_politica) != 1516
        or len(talo_politica) != 2023
        or talo_politica != semantica.tale.crea_talo(codice_politica, simboli_politica)
        or macho_politica != semantica.tale.crea_macho(codice_politica)
    ):
        raise AssertionError("TALO o Mach-O della politica dei risultati diverge")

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
        f"OK  parte anteriore Seed: coppia TALE → T0Z1 diretta {len(t0z_prodotto_centrale_diretto)} byte "
        f"(equivalente a T0D1 {len(storica_prodotto_centrale)} byte migrata) → RIG1 {len(rig1_prodotto_sorgente)} byte"
    )
    print(
        f"OK  prodotto centrale Seed: TALO {len(talo_prodotto_sorgente)} byte "
        "e Mach-O byte-identici all'oracolo"
    )
    print(
        f"OK  prodotto nominato Seed: TALE → T0Z1 diretta {len(t0z_prodotto_nominato_diretto)} byte "
        f"(equivalente a T0A1 {len(storica_prodotto_nominato)} byte migrata) → RIG1 {len(rig1_prodotto_nominato)} byte "
        f"→ TALO {len(talo_prodotto_nominato)} byte"
    )
    print(
        f"OK  prodotto riusato Seed: TALE → T0Z1 diretta {len(t0z_prodotto_riusato_diretto)} byte "
        f"(equivalente a T0A1 {len(storica_prodotto_riusato)} byte migrata) → RIG1 {len(rig1_prodotto_riusato)} byte "
        f"→ TALO {len(talo_prodotto_riusato)} byte con una costruzione e due proiezioni"
    )
    print(
        f"OK  prodotto calcolato Seed: TALE → T0Z1 diretta {len(t0z_prodotto_calcolato)} byte "
        f"→ RIG1 {len(rig1_prodotto_calcolato)} byte → TALO {len(talo_prodotto_calcolato)} byte "
        "con componenti valutate in ordine"
    )
    print(
        f"OK  prodotto con legame Seed: TALE → T0Z1 diretta {len(t0z_prodotto_con_legame)} byte "
        f"→ RIG1 {len(rig1_prodotto_con_legame)} byte → TALO {len(talo_prodotto_con_legame)} byte "
        "con un valore virtuale condiviso"
    )
    print(
        f"OK  prodotto con due legami Seed: TALE → T0Z1 diretta {len(t0z_prodotto_con_due_legami)} byte "
        f"→ RIG1 {len(rig1_prodotto_con_due_legami)} byte → TALO {len(talo_prodotto_con_due_legami)} byte "
        "con due valori virtuali condivisi"
    )
    print(
        f"OK  prodotto parametrico Seed: TALE → T0Z1 diretta {len(t0z_prodotto_con_parametro)} byte "
        f"→ RIG1 {len(rig1_prodotto_con_parametro)} byte → TALO {len(talo_prodotto_con_parametro)} byte "
        "con parametro, legame e chiamata distinti"
    )
    print(
        f"OK  prodotto con due parametri Seed: TALE → T0Z1 diretta {len(t0z_prodotto_con_due_parametri)} byte "
        f"→ RIG1 {len(rig1_prodotto_con_due_parametri)} byte → TALO {len(talo_prodotto_con_due_parametri)} byte "
        "con due posizioni parametriche e chiamata binaria"
    )
    print(
        f"OK  prodotto composto Seed: TALE → T0Z1 diretta {len(t0z_prodotto_composto)} byte "
        f"→ RIG1 {len(rig1_prodotto_composto)} byte → TALO {len(talo_prodotto_composto)} byte "
        "con risultato della chiamata interna inoltrato alla chiamata esterna"
    )
    print(
        f"OK  prodotto composto nominato Seed: TALE → T0Z1 diretta {len(t0z_prodotto_composto_nominato)} byte "
        f"→ RIG1 {len(rig1_prodotto_composto_nominato)} byte → TALO {len(talo_prodotto_composto_nominato)} byte "
        "con una sola composizione riusata due volte"
    )
    print(
        f"OK  due risultati calcolati Seed: TALE → T0Z1 diretta {len(t0z_due_risultati_calcolati)} byte "
        f"→ RIG1 {len(rig1_due_risultati_calcolati)} byte → TALO {len(talo_due_risultati_calcolati)} byte "
        "con due argomenti calcolati distinti"
    )
    print(
        f"OK  due risultati calcolati nominati Seed: TALE → T0Z1 diretta {len(t0z_due_risultati_calcolati_nominati)} byte "
        f"→ RIG1 {len(rig1_due_risultati_calcolati_nominati)} byte → TALO {len(talo_due_risultati_calcolati_nominati)} byte "
        "con due legami distinti inoltrati in ordine"
    )
    print(
        f"OK  due produttori distinti Seed: TALE → T0Z1 diretta {len(t0z_due_produttori_distinti)} byte "
        f"→ RIG1 {len(rig1_due_produttori_distinti)} byte → TALO {len(talo_due_produttori_distinti)} byte "
        "con destinazioni di chiamata e risultati distinti"
    )
    print(
        f"OK  riuso interprocedurale Seed: TALE → T0Z1 diretta {len(t0z_riuso_risultato)} byte "
        f"→ RIG1 {len(rig1_riuso_risultato)} byte → TALO {len(talo_riuso_risultato)} byte "
        "con il primo risultato inoltrato a due consumatori"
    )
    print(
        f"OK  ricomposizione Seed: TALE → T0Z1 diretta {len(t0z_ricomposizione)} byte "
        f"→ RIG1 {len(rig1_ricomposizione)} byte → TALO {len(talo_ricomposizione)} byte "
        "con due consumatori distinti ricomposti in ordine"
    )
    print(
        f"OK  ventaglio condizionale Seed: TALE → T0Z1 diretta {len(t0z_ventaglio_condizionale)} byte "
        f"→ RIG1 {len(rig1_ventaglio_condizionale)} byte → TALO {len(talo_ventaglio_condizionale)} byte "
        "con due rami esclusivi e unione tipata; T0K1 solo oracolo storico"
    )
    print(
        f"OK  risultato interprocedurale Seed: TALE → T0Z1 diretta {len(t0z_risultato)} byte "
        f"→ RIG1 {len(rig1_risultato)} byte → TALO {len(talo_risultato)} byte; "
        f"errore → 42, successo → 24, ABI composta byte-identica e {len(casi_risultato_strutturali) + 1} corruzioni respinte"
    )
    print(
        f"OK  risultato locale Seed: TALE → T0Z1 diretta {len(t0z_risultato_locale)} byte "
        f"→ RIG1 {len(rig1_risultato_locale)} byte → TALO {len(talo_risultato_locale)} byte; "
        f"errore → 42, successo → 24, legame eliminato e {len(casi_risultato_locale_t0z)} corruzioni respinte"
    )
    print(
        f"OK  parametro risultato Seed: TALE → T0Z1 diretta {len(t0z_parametro_risultato)} byte "
        f"→ RIG1 {len(rig1_parametro_risultato)} byte → TALO {len(talo_parametro_risultato)} byte; "
        f"errore → 42, successo → 24, ABI X0/X1 byte-identica e "
        f"{len(casi_parametro_risultato_t0z) + len(casi_parametro_risultato_rig)} corruzioni respinte"
    )
    print(
        f"OK  ripiego parametro Seed: TALE → T0Z1 diretta {len(t0z_ripiego_parametro)} byte "
        f"→ RIG1 {len(rig1_ripiego_parametro)} byte → TALO {len(talo_ripiego_parametro)} byte; "
        f"errore → 42/37, successo → 24, ABI X0/X1/X2 byte-identica e "
        f"{len(casi_ripiego_parametro_t0z) + len(casi_ripiego_parametro_rig)} corruzioni respinte"
    )
    print(
        f"OK  ripiego calcolato Seed: TALE → T0Z1 diretta {len(t0z_ripiego_calcolato)} byte "
        f"→ RIG1 {len(rig1_ripiego_calcolato)} byte → TALO {len(talo_ripiego_calcolato)} byte; "
        f"errore → 42/37, successo → 24, ABI X0/X1/X2/X3 byte-identica e "
        f"{len(casi_ripiego_calcolato_t0z) + len(casi_ripiego_calcolato_rig)} corruzioni respinte"
    )
    print(
        f"OK  ripiego locale calcolato Seed: TALE → T0Z1 diretta {len(t0z_ripiego_locale_calcolato)} byte "
        f"→ RIG1 {len(rig1_ripiego_locale_calcolato)} byte → TALO {len(talo_ripiego_locale_calcolato)} byte; "
        f"errore → 42/37, successo → 24, legame puro eliminato, ABI X0/X1/X2/X3 byte-identica e "
        f"{len(casi_ripiego_locale_calcolato_t0z) + len(casi_ripiego_locale_calcolato_rig)} corruzioni respinte"
    )
    print(
        f"OK  due legami di ripiego Seed: TALE → T0Z1 diretta {len(t0z_due_legami_ripiego)} byte "
        f"→ RIG1 {len(rig1_due_legami_ripiego)} byte → TALO {len(talo_due_legami_ripiego)} byte; "
        f"errore → 42/37, successo → 24, alias puro eliminato, ABI X0/X1/X2/X3 byte-identica e "
        f"{len(casi_due_legami_t0z) + len(casi_due_legami_rig)} corruzioni respinte"
    )
    print(
        f"OK  due calcoli di ripiego Seed: TALE → T0Z1 diretta {len(t0z_due_calcoli_ripiego)} byte "
        f"→ RIG1 {len(rig1_due_calcoli_ripiego)} byte → TALO {len(talo_due_calcoli_ripiego)} byte; "
        f"errore → 42/37, successo → 24, due somme dipendenti conservate, ABI X0/X1/X2/X3 byte-identica e "
        f"{len(casi_due_calcoli_t0z) + len(casi_due_calcoli_rig)} corruzioni respinte"
    )
    print(
        f"OK  riuso locale nel ripiego Seed: TALE → T0Z1 diretta {len(t0z_riuso_locale_ripiego)} byte "
        f"→ RIG1 {len(rig1_riuso_locale_ripiego)} byte → TALO {len(talo_riuso_locale_ripiego)} byte; "
        f"errore → 42/37, successo → 24, tre somme e due consumatori conservati, ABI X0/X1/X2/X3 byte-identica e "
        f"{len(casi_riuso_t0z) + len(casi_riuso_rig)} corruzioni respinte"
    )
    print(
        f"OK  riuso locale attraverso blocchi dominati Seed: TALE → T0Z1 diretta {len(t0z_blocchi_dominati)} byte "
        f"→ RIG1 {len(rig1_blocchi_dominati)} byte → TALO {len(talo_blocchi_dominati)} byte; "
        f"errore vero → 42, errore falso → 37, successo → 24, valore dominante condiviso, ABI X0/X1/X2/X3 byte-identica e "
        f"{len(casi_blocchi_dominati_t0z) + len(casi_blocchi_dominati_rig)} corruzioni respinte"
    )
    print(
        f"OK  unione locale post-ramo Seed: TALE → T0Z1 diretta {len(t0z_unione_post_ramo)} byte "
        f"→ RIG1 {len(rig1_unione_post_ramo)} byte → TALO {len(talo_unione_post_ramo)} byte; "
        f"errore falso → 42, errore vero → 40, successo → 24, parametro di unione consumato, ABI X0/X1/X2/X3 byte-identica e "
        f"{len(casi_unione_post_ramo_t0z) + len(casi_unione_post_ramo_rig)} corruzioni respinte"
    )
    print(
        f"OK  riuso locale nella continuazione dell'unione Seed: TALE → T0Z1 diretta {len(t0z_riuso_post_unione)} byte "
        f"→ RIG1 {len(rig1_riuso_post_unione)} byte → TALO {len(talo_riuso_post_unione)} byte; "
        f"errore falso → 42, errore vero → 70, successo → 24, valore unito riusato due volte, ABI X0/X1/X2/X3 byte-identica e "
        f"{len(casi_riuso_post_unione_t0z) + len(casi_riuso_post_unione_rig)} corruzioni respinte"
    )
    print(
        f"OK  due componenti nella stessa unione Seed: TALE → T0Z1 diretta {len(t0z_due_componenti)} byte "
        f"→ RIG1 {len(rig1_due_componenti)} byte → TALO {len(talo_due_componenti)} byte; "
        f"errore falso → 42, errore vero → 30, successo → 24, due parametri di blocco copiati in ordine, ABI X0/X1/X2/X3 byte-identica e "
        f"{len(casi_due_componenti_t0z) + len(casi_due_componenti_rig)} corruzioni respinte"
    )
    print(
        f"OK  risultato composto attraverso l'unione Seed: TALE → T0Z1 diretta {len(t0z_risultato_composto_unione)} byte "
        f"→ RIG1 {len(rig1_risultato_composto_unione)} byte → TALO {len(talo_risultato_composto_unione)} byte; "
        f"errore → 42, successo inoltrato → 24, ramo vero → 30, variante e contenuto copiati insieme, ABI byte-identica e "
        f"{len(casi_risultato_composto_t0z) + len(casi_risultato_composto_rig)} corruzioni respinte"
    )
    print(
        f"OK  due risultati locali composti Seed: TALE → T0Z1 diretta {len(t0z_due_risultati_locali)} byte "
        f"→ RIG1 {len(rig1_due_risultati_locali)} byte → TALO {len(talo_due_risultati_locali)} byte; "
        f"primo successo → 30, secondo successo → 42, doppio errore → 24, ordine e identità distinti, ABI byte-identica e "
        f"{len(casi_due_risultati_locali_t0z) + len(casi_due_risultati_locali_rig)} corruzioni respinte"
    )
    print(
        f"OK  inoltro di due risultati composti Seed: TALE → T0Z1 diretta {len(t0z_inoltro_due_risultati)} byte "
        f"→ RIG1 {len(rig1_inoltro_due_risultati)} byte → TALO {len(talo_inoltro_due_risultati)} byte; "
        f"primo successo → 30, secondo successo → 42, doppio errore → 24, due parametri composti distinti, ABI byte-identica e "
        f"{len(casi_inoltro_due_risultati_t0z) + len(casi_inoltro_due_risultati_rig)} corruzioni respinte"
    )
    print(
        f"OK  ripiego scalare con due risultati Seed: TALE → T0Z1 diretta {len(t0z_ripiego_inoltro)} byte "
        f"→ RIG1 {len(rig1_ripiego_inoltro)} byte → TALO {len(talo_ripiego_inoltro)} byte; "
        f"uscite 42/30/24/37, quinto registro ABI scalare, byte-identità e "
        f"{len(casi_ripiego_inoltro_t0z) + len(casi_ripiego_inoltro_rig)} corruzioni respinte"
    )
    print(
        f"OK  verifiche parametriche con risultati inoltrati Seed: TALE → T0Z1 diretta {len(t0z_verifiche_parametriche)} byte "
        f"→ RIG1 {len(rig1_verifiche_parametriche)} byte → TALO {len(talo_verifiche_parametriche)} byte; "
        f"uscite 42/30/24/37, produttori unari distinti, byte-identità e "
        f"{len(casi_verifiche_parametriche_t0z) + len(casi_verifiche_parametriche_rig)} corruzioni respinte"
    )
    print(
        f"OK  verifiche di fase atteso/osservato Seed: TALE → T0Z1 diretta {len(t0z_verifiche_fase)} byte "
        f"→ RIG1 {len(rig1_verifiche_fase)} byte → TALO {len(talo_verifiche_fase)} byte; "
        f"uscite 42/30/24/37, produttori binari distinti, byte-identità e "
        f"{len(casi_verifiche_fase_t0z) + len(casi_verifiche_fase_rig)} corruzioni respinte"
    )
    print(
        f"OK  osservazioni di fase calcolate Seed: TALE → T0Z1 diretta {len(t0z_osservazioni_fase)} byte "
        f"→ RIG1 {len(rig1_osservazioni_fase)} byte → TALO {len(talo_osservazioni_fase)} byte; "
        f"uscite 42/30/24/37, chiamate annidate ordinate, byte-identità e "
        f"{len(casi_osservazioni_fase_t0z) + len(casi_osservazioni_fase_rig)} corruzioni respinte"
    )
    print(
        f"OK  osservatori nominali parametrici Seed: TALE → T0Z1 {len(t0z_osservazioni_nomi)} byte "
        f"→ RIG1 {len(rig1_osservazioni_nomi)} byte; somme comuni, indici 0/1, uscita 42 e due diagnostiche nominali"
    )
    print(
        f"OK  politica finale Seed: T0Z1 {len(t0z_politica)} byte → RIG1 "
        f"{len(rig1_politica)} byte → TALO {len(talo_politica)} byte; tre somme "
        "ordinate, sette blocchi e uscita 42"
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
        f"{len(casi_risorse) + 1} limiti di risorsa applicati"
    )
    print(
        f"OK  collegatore Seed separato: Mach-O pre-firma byte-identico "
        f"({len(macho)} byte), {len(casi_talo)} TALO ostili diagnosticati TRG1"
    )
    print("OK  diagnostica TRG1: forma, semantica e risorse RIG1 classificate e posizionate")
    print("OK  ambiente RIG1 interno: parametro e locale distinti, ambito ripristinato, due casi ostili rifiutati")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

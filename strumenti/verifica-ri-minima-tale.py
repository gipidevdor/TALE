#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Verifica il formato candidato RIM1 e il traduttore di prodotto Seed."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INTERPRETE = ROOT / "strumenti/seed-interprete.py"
ANTERIORE = ROOT / "src/seed/talec-funzioni-frontend.seed"
POSTERIORE = ROOT / "src/seed/talec-funzioni.seed"
RIFERIMENTO = ROOT / "docs/normativa/vettori/ri-minima/controllo.rim1.hex"


def carica(nome: str, path: Path):
    spec = importlib.util.spec_from_file_location(nome, path)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def u16(dati: bytes, posizione: int) -> int:
    return int.from_bytes(dati[posizione : posizione + 2], "little")


def oracolo(forma: bytes, profilo: int) -> bytes:
    dim_provenienza = u16(forma, 6)
    inizio_record = 8 + dim_provenienza
    record = forma[inizio_record:]
    provenienza = forma[8:inizio_record]
    return (
        b"RIM1"
        + bytes((profilo, 0))
        + forma[4:6]
        + len(record).to_bytes(2, "little")
        + len(provenienza).to_bytes(2, "little")
        + record
        + provenienza
    )


def leggi_riferimento() -> bytes:
    parole = RIFERIMENTO.read_text(encoding="utf-8").split()
    return bytes(int(parola, 16) for parola in parole)


def sorgente_restituzione(espressione: str) -> bytes:
    return (
        "procedura principale() restituisce Intero.\n"
        f"restituisce {espressione}.\n"
    ).encode("utf-8")


def main() -> int:
    si = carica("seed_ri_interprete", INTERPRETE)
    programma = si.load_seed(ANTERIORE)
    posteriore = si.load_seed(POSTERIORE)
    duplicati = set(programma.routines) & set(posteriore.routines)
    if duplicati:
        print(f"FAIL: procedure duplicate: {sorted(duplicati)}", file=sys.stderr)
        return 1
    programma.routines.update(posteriore.routines)
    interprete = si.Interpreter(programma)

    casi = (
        ("TalecFunzioniFrontendCanone", 0),
        ("TalecVariabiliFrontendCanone", 1),
        ("TalecSelezioneFrontendCanone", 2),
        ("TalecControlloFrontendCanone", 3),
        ("TalecIterazioneFrontendCanone", 4),
        ("TalecDatiFrontendCanone", 5),
        ("TalecSequenzeFrontendCanone", 6),
        ("TalecSequenzeParametricheFrontendCanone", 7),
        ("TalecInoltroSequenzeFrontendCanone", 8),
        ("TalecVisteByteFrontendCanone", 9),
    )
    forme: list[tuple[bytes, bytes]] = []
    for ingresso, profilo in casi:
        forma = bytes(interprete.call(ingresso, []))
        ri = bytes(interprete.call("TraduciTale0RiMinima", [list(forma), len(forma)]))
        attesa = oracolo(forma, profilo)
        if ri != attesa:
            print(f"FAIL: prodotto e oracolo divergono per profilo {profilo}", file=sys.stderr)
            return 1
        if interprete.call("ValidaRiMinima", [list(ri), len(ri)]) != 1:
            print(f"FAIL: RIM1 valida rifiutata per profilo {profilo}", file=sys.stderr)
            return 1
        ritorno = bytes(interprete.call("Tale0DaRiMinima", [list(ri), len(ri)]))
        if ritorno != forma:
            print(f"FAIL: andata e ritorno non conservano TALE-0 per profilo {profilo}", file=sys.stderr)
            return 1
        forme.append((forma, ri))

    forma, ri = forme[-1]
    if ri != leggi_riferimento():
        print("FAIL: RIM1 diversa dal riferimento canonico", file=sys.stderr)
        return 1
    talo_ri = bytes(interprete.call("TalecRiTalo", [list(ri), len(ri)]))
    talo_diretto = bytes(
        interprete.call("TalecFunzioniTaloTale0", [list(forma), len(forma)])
    )
    if not talo_ri or talo_ri != talo_diretto:
        print("FAIL: la parte posteriore RIM1 diverge dal percorso TALE-0", file=sys.stderr)
        return 1
    macho_parametrico = bytes(
        interprete.call("TalecRiMinimaBackendE2E", [list(ri), len(ri)])
    )
    macho_diretto = bytes(
        interprete.call("TaleldFunzioniForma", [list(talo_ri), len(talo_ri)])
    )
    if macho_parametrico != macho_diretto:
        print("FAIL: la parte posteriore parametrica diverge", file=sys.stderr)
        return 1

    # Prova dinamica di indipendenza: queste procedure conservano il percorso
    # di andata/ritorno, ma non devono essere raggiunte dalla parte posteriore.
    ricostruisci = programma.routines["RicostruisciTale0RiMinima"]
    adatta = programma.routines["Tale0DaRiMinima"]
    programma.routines["RicostruisciTale0RiMinima"] = programma.routines["Pack16RiMinima"]
    programma.routines["Tale0DaRiMinima"] = programma.routines["Pack16RiMinima"]
    try:
        talo_senza_adattatore = bytes(
            interprete.call("TalecRiTalo", [list(ri), len(ri)])
        )
    finally:
        programma.routines["RicostruisciTale0RiMinima"] = ricostruisci
        programma.routines["Tale0DaRiMinima"] = adatta
    if talo_senza_adattatore != talo_diretto:
        print("FAIL: la parte posteriore dipende ancora dall'adattatore TALE-0", file=sys.stderr)
        return 1

    # Il frontend deve accettare sequenze byte e testo UTF-8 canonico, ma
    # rifiutare byte fuori dominio e le principali classi di UTF-8 illecito.
    validi = (
        "lunghezza(sequenza(1, 2, 3))",
        "elemento(sequenza(1), 4, 42)",
        "elemento(testo(65), 0, 0)",
        "elemento(testo(195, 168), 1, 0)",
        "elemento(testo(226, 130, 172), 2, 0)",
    )
    for espressione in validi:
        sorgente = sorgente_restituzione(espressione)
        esito = interprete.call("TalecSequenzeFrontend", [list(sorgente), len(sorgente)])
        if interprete.call("ErroreRisultatoF0", [esito]) != 0:
            print(f"FAIL: sequenza/testo valido rifiutato: {espressione}", file=sys.stderr)
            return 1

    non_validi = (
        ("elemento(sequenza(1, 2, 3, 4), 0, 0)", b"TALE-E-TALEC-SINTASSI-FUNZIONE-001"),
        ("elemento(sequenza(256), 0, 0)", b"TALE-E-TALEC-SEMANTICA-FUNZIONE-001"),
        ("elemento(testo(168), 0, 0)", b"TALE-E-TALEC-TESTO-UTF8-001"),
        ("elemento(testo(192, 168), 0, 0)", b"TALE-E-TALEC-TESTO-UTF8-001"),
        ("elemento(testo(195), 0, 0)", b"TALE-E-TALEC-TESTO-UTF8-001"),
        ("elemento(testo(237, 160, 128), 0, 0)", b"TALE-E-TALEC-TESTO-UTF8-001"),
    )
    for espressione, codice in non_validi:
        sorgente = sorgente_restituzione(espressione)
        diagnostica = bytes(
            interprete.call("DiagnosticaSequenzeFrontend", [list(sorgente), len(sorgente)])
        )
        if diagnostica[:4] != b"TFD1" or codice not in diagnostica:
            print(f"FAIL: diagnostica inattesa per: {espressione}", file=sys.stderr)
            return 1

    # La stessa procedura riceve descrittori di lunghezza diversa; il tipo
    # aggregato non può essere usato come scalare né sostituito con Intero.
    parametrico = bytes(interprete.call("TalecSequenzeParametricheFrontendCanone", []))
    if parametrico[:4] != b"T0L1":
        print("FAIL: il canone parametrico non produce T0L1", file=sys.stderr)
        return 1
    negativi_parametrici = (
        (
            "procedura misura(dati: SequenzaByte) restituisce Intero.\n"
            "restituisce dati.\n"
            "procedura principale() restituisce Intero.\n"
            "restituisce misura(sequenza(42)).\n"
        ),
        (
            "procedura misura(dati: SequenzaByte) restituisce Intero.\n"
            "restituisce lunghezza(dati).\n"
            "procedura principale() restituisce Intero.\n"
            "restituisce misura(42).\n"
        ),
        (
            "procedura misura(dati: SequenzaByte) restituisce Intero.\n"
            "restituisce lunghezza(dati).\n"
            "procedura principale() restituisce Intero.\n"
            "restituisce misura(sequenza(1, 2, 3, 4)).\n"
        ),
        (
            "procedura misura(dati: SequenzaByte) restituisce Intero.\n"
            "restituisce lunghezza(dati).\n"
            "procedura principale() restituisce Intero.\n"
            "restituisce misura(testo(168)).\n"
        ),
    )
    for sorgente_testo in negativi_parametrici:
        sorgente = sorgente_testo.encode("utf-8")
        esito = interprete.call(
            "TalecSequenzeParametricheFrontend", [list(sorgente), len(sorgente)]
        )
        if interprete.call("ErroreRisultatoF0", [esito]) == 0:
            print("FAIL: forma parametrica negativa accettata", file=sys.stderr)
            return 1

    inoltro = bytes(interprete.call("TalecInoltroSequenzeFrontendCanone", []))
    if inoltro[:4] != b"T0N1":
        print("FAIL: il canone d'inoltro non produce T0N1", file=sys.stderr)
        return 1
    negativi_inoltro = (
        (
            "procedura misura(dati: SequenzaByte) restituisce Intero.\n"
            "restituisce lunghezza(dati).\n"
            "procedura inoltra(dati: Intero) restituisce Intero.\n"
            "restituisce misura(dati).\n"
            "procedura principale() restituisce Intero.\n"
            "restituisce inoltra(42).\n"
        ),
        (
            "procedura misura(dati: SequenzaByte) restituisce Intero.\n"
            "restituisce dati.\n"
            "procedura principale() restituisce Intero.\n"
            "restituisce misura(sequenza(42)).\n"
        ),
        (
            "procedura misura() restituisce Intero.\n"
            "restituisce 42.\n"
            "procedura inoltra(dati: SequenzaByte) restituisce Intero.\n"
            "restituisce misura(dati).\n"
            "procedura principale() restituisce Intero.\n"
            "restituisce inoltra(sequenza(42)).\n"
        ),
    )
    for sorgente_testo in negativi_inoltro:
        sorgente = sorgente_testo.encode("utf-8")
        esito = interprete.call(
            "TalecInoltroSequenzeFrontend", [list(sorgente), len(sorgente)]
        )
        if interprete.call("ErroreRisultatoF0", [esito]) == 0:
            print("FAIL: inoltro negativo accettato", file=sys.stderr)
            return 1

    vista = bytes(interprete.call("TalecVisteByteFrontendCanone", []))
    if vista[:4] != b"T0W1" or 32 not in vista[8 + u16(vista, 6) :]:
        print("FAIL: il canone della vista non produce T0W1/operazione 32", file=sys.stderr)
        return 1
    negativi_vista = (
        (
            "procedura misura(dati: VistaByte, n: Intero) restituisce Intero.\n"
            "restituisce elemento(dati, 0, 0).\n"
            "procedura principale() restituisce Intero.\n"
            "sia dati: Vettore = vettore(1, 2, 3, 4).\n"
            "restituisce misura(presta(dati), 0).\n"
        ),
        (
            "procedura misura(dati: VistaByte, n: Intero) restituisce Intero.\n"
            "restituisce elemento(dati, 0, 0).\n"
            "procedura principale() restituisce Intero.\n"
            "sia dati: Vettore = vettore(1, 2, 3, 4).\n"
            "restituisce misura(presta(dati), 5).\n"
        ),
        (
            "procedura misura(dati: VistaByte, n: Intero) restituisce Intero.\n"
            "restituisce elemento(dati, 0, 0).\n"
            "procedura principale() restituisce Intero.\n"
            "sia dati: Vettore = vettore(1, 2, 3, 4).\n"
            "restituisce misura(presta(dati), 2 più 3).\n"
        ),
        (
            "procedura misura(dati: VistaByte, n: Intero) restituisce Intero.\n"
            "restituisce elemento(dati, 0, 0).\n"
            "procedura principale() restituisce Intero.\n"
            "sia dati: Vettore = vettore(1, 2, 3, 4).\n"
            "restituisce misura(dati, 1).\n"
        ),
        (
            "procedura misura(n: Intero, dati: VistaByte) restituisce Intero.\n"
            "restituisce n.\n"
            "procedura principale() restituisce Intero.\n"
            "restituisce 42.\n"
        ),
        (
            "procedura misura(dati: VistaByte, n: Intero) restituisce Intero.\n"
            "restituisce elemento(dati, 0, 0).\n"
            "procedura principale() restituisce Intero.\n"
            "sia dati: Vettore = vettore(256, 2, 3, 4).\n"
            "restituisce misura(presta(dati), 1).\n"
        ),
        (
            "procedura misura(dati: VistaByte, n: Intero) restituisce Intero.\n"
            "restituisce lunghezza(dati).\n"
            "procedura principale() restituisce Intero.\n"
            "sia dati: Vettore = vettore(1, 2, 3, 4).\n"
            "restituisce misura(presta(dati), 1).\n"
        ),
        (
            "procedura misura(dati: VistaByte, n: Intero) restituisce Intero.\n"
            "restituisce elemento(dati, 0, 0).\n"
            "procedura principale() restituisce Intero.\n"
            "sia dati: Vettore = vettore(1, 2, 3, 4).\n"
            "restituisce misura(presta(dati), 1 più 1 più 1).\n"
        ),
        (
            "procedura misura(dati: VistaByte, n: Intero) restituisce Intero.\n"
            "restituisce elemento(dati, 0, 0).\n"
            "procedura principale() restituisce Intero.\n"
            "sia dati: Vettore = vettore(1, 2, 3, 4).\n"
            "sia limite: Intero = 2.\n"
            "restituisce misura(presta(dati), limite più 0).\n"
        ),
        (
            "procedura misura(dati: VistaByte, n: Intero) restituisce Intero.\n"
            "restituisce elemento(dati, 0, 0).\n"
            "procedura principale() restituisce Intero.\n"
            "sia dati: Vettore = vettore(1, 2, 3, 4).\n"
            "restituisce misura(presta(dati), 256 più 0).\n"
        ),
        (
            "procedura misura(dati: VistaByte, n: Intero) restituisce Intero.\n"
            "restituisce elemento(dati, 0, 0).\n"
            "procedura principale() restituisce Intero.\n"
            "sia limite: Intero = 2 più 3.\n"
            "sia dati: Vettore = vettore(1, 2, 3, 4).\n"
            "restituisce misura(presta(dati), limite).\n"
        ),
        (
            "procedura misura(dati: VistaByte, n: Intero) restituisce Intero.\n"
            "restituisce elemento(dati, 0, 0).\n"
            "procedura principale() restituisce Intero.\n"
            "sia base: Intero = 2.\n"
            "sia limite: Intero = base.\n"
            "sia dati: Vettore = vettore(1, 2, 3, 4).\n"
            "restituisce misura(presta(dati), limite).\n"
        ),
        (
            "procedura misura(dati: VistaByte, n: Intero) restituisce Intero.\n"
            "restituisce elemento(dati, 0, 0).\n"
            "procedura principale() restituisce Intero.\n"
            "sia limite: Intero = se 1 uguale 1 allora 2 altrimenti 3.\n"
            "sia dati: Vettore = vettore(1, 2, 3, 4).\n"
            "restituisce misura(presta(dati), limite).\n"
        ),
    )
    for sorgente_testo in negativi_vista:
        sorgente = sorgente_testo.encode("utf-8")
        esito = interprete.call("TalecVisteByteFrontend", [list(sorgente), len(sorgente)])
        if interprete.call("ErroreRisultatoF0", [esito]) == 0:
            print("FAIL: vista byte negativa accettata", file=sys.stderr)
            return 1

    corrotti: list[bytes] = []
    for posizione, valore in ((0, 0), (4, 10), (5, 1), (8, 0), (12, 0)):
        mutato = bytearray(ri)
        mutato[posizione] = valore
        corrotti.append(bytes(mutato))
    ri_iterazione = forme[4][1]
    ciclo = ri_iterazione.index(20, 12, 12 + u16(ri_iterazione, 8))
    mutato = bytearray(ri_iterazione)
    mutato[ciclo] = 0
    corrotti.append(bytes(mutato))
    ri_dati = forme[5][1]
    dati = ri_dati.index(21, 12, 12 + u16(ri_dati, 8))
    mutato = bytearray(ri_dati)
    mutato[dati] = 0
    corrotti.append(bytes(mutato))
    ri_sequenza = forme[6][1]
    sequenza = ri_sequenza.index(22, 12, 12 + u16(ri_sequenza, 8))
    mutato = bytearray(ri_sequenza)
    mutato[sequenza] = 0
    corrotti.append(bytes(mutato))
    secondo_record = 12 + u16(ri, 13)
    mutato = bytearray(ri)
    mutato[secondo_record + 7] = 1
    corrotti.append(bytes(mutato))
    operazione_vista = ri.index(32, 12, 12 + u16(ri, 8))
    mutato = bytearray(ri)
    mutato[operazione_vista] = 31
    corrotti.append(bytes(mutato))
    mutato = bytearray(ri)
    mutato[operazione_vista - 10] = 16
    corrotti.append(bytes(mutato))
    vettore_vista = ri.index(26, 12, 12 + u16(ri, 8))
    mutato = bytearray(ri)
    mutato[vettore_vista + 2] = 1
    corrotti.append(bytes(mutato))
    chiamata_vista = ri.index(
        bytes((29, 1, 10, 1, 0, 10, 0, 0, 13, 25)),
        12,
        12 + u16(ri, 8),
    )
    mutato = bytearray(ri)
    mutato[chiamata_vista + 3] = 0
    corrotti.append(bytes(mutato))
    mutato = bytearray(ri)
    mutato[chiamata_vista + 8] = 10
    corrotti.append(bytes(mutato))
    mutato = bytearray(ri)
    mutato[chiamata_vista + 4] = 1
    corrotti.append(bytes(mutato))
    definizione_limite = ri.index(
        bytes((10, 1, 0, 10, 1, 0, 13, 15)),
        12,
        12 + u16(ri, 8),
    )
    mutato = bytearray(ri)
    mutato[definizione_limite + 1] = 4
    corrotti.append(bytes(mutato))
    chiamata_nominale = ri.index(
        bytes((29, 1, 16, 0, 25)),
        12,
        12 + u16(ri, 8),
    )
    mutato = bytearray(ri)
    mutato[chiamata_nominale + 3] = 1
    corrotti.append(bytes(mutato))
    mutato = bytearray(ri)
    mutato[chiamata_nominale + 2] = 10
    corrotti.append(bytes(mutato))
    corrotti.extend((ri[:-1], ri + b"\0"))
    for indice, mutato in enumerate(corrotti):
        if interprete.call("ValidaRiMinima", [list(mutato), len(mutato)]) != 0:
            print(f"FAIL: RIM1 ostile accettata, caso {indice}", file=sys.stderr)
            return 1
        diagnostica_ri = bytes(
            interprete.call("TalecRiMinimaBackendE2E", [list(mutato), len(mutato)])
        )
        if (
            diagnostica_ri[:6] != b"TRD1\x19\x00"
            or diagnostica_ri[6:31] != b"TALE-E-TALEC-RI-FORMA-001"
            or len(diagnostica_ri) != 35
            or int.from_bytes(diagnostica_ri[31:35], "little") > len(mutato)
        ):
            print(f"FAIL: diagnostica RIM1 non strutturata, caso {indice}", file=sys.stderr)
            return 1

    ri_seconda = bytes(
        interprete.call("TraduciTale0RiMinima", [list(forma), len(forma)])
    )
    if ri_seconda != ri:
        print("FAIL: serializzazione RIM1 non deterministica", file=sys.stderr)
        return 1

    print("OK  RIM1 rappresenta dieci profili fino alla vista byte con legame di lunghezza verificato")
    print("OK  UTF-8 canonico accettato; byte fuori dominio e quattro classi illecite rifiutati")
    print("OK  lunghezza in esecuzione conservata nella chiamata; quattro errori di tipo/capacità rifiutati")
    print("OK  descrittore inoltrato su due chiamate; tre incompatibilità e firma RI scalare rifiutate")
    print("OK  prestito call-scoped e limite nominale 1…4; tredici forme sorgente e nove RI ostili rifiutate")
    print("OK  prodotto Seed ≡ oracolo; andata/ritorno TALE-0 byte-identici")
    print("OK  parte posteriore parametrica consuma il confine RIM1 esterno")
    print("OK  parte posteriore RIM1 diretta; venti corruzioni producono diagnostiche TRD1")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

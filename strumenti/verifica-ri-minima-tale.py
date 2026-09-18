#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Verifica il formato canonico RIM1 e il traduttore di prodotto Seed."""
from __future__ import annotations

import hashlib
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INTERPRETE = ROOT / "strumenti/seed-interprete.py"
ANTERIORE = ROOT / "src/seed/talec-funzioni-frontend.seed"
POSTERIORE = ROOT / "src/seed/talec-funzioni.seed"
RIFERIMENTO = ROOT / "docs/normativa/vettori/ri-minima/controllo.rim1.hex"
SORGENTE_ESTERNO = ROOT / "docs/normativa/vettori/ri-minima/controllo.tale"
SORGENTE_VARIANTE = ROOT / "docs/normativa/vettori/ri-minima/controllo-variante.tale"
SORGENTE_ERRATO = ROOT / "docs/normativa/vettori/ri-minima/errore-sintassi.tale"
SORGENTE_UNIONE_COMPOSTA_PARAMETRICA = ROOT / "docs/normativa/vettori/nucleo-semantico/risultato-composto-parametrico.tale"
SORGENTE_DUE_RISULTATI_NOMI_PARAMETRICI = ROOT / "docs/normativa/vettori/nucleo-semantico/due-risultati-locali-nomi-parametrici.tale"
SORGENTE_OSSERVAZIONI_NOMI_PARAMETRICI = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-nomi-parametrici.tale"
SORGENTE_OSSERVAZIONI_TUTTI_NOMI_PARAMETRICI = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-tutti-nomi-parametrici.tale"
SORGENTE_OSSERVAZIONI_ESPRESSIONI_ARITMETICHE = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-espressioni-aritmetiche.tale"
SORGENTE_OSSERVAZIONI_LEGAMI_LOCALI = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-legami-locali.tale"
SORGENTE_OSSERVAZIONI_DUE_LEGAMI = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-due-legami-dipendenti.tale"
SORGENTE_OSSERVAZIONI_PARAMETRICHE = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-parametriche.tale"
SORGENTE_OSSERVAZIONI_MISURE_CALCOLATE = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-misure-calcolate.tale"
SORGENTE_OSSERVAZIONI_MISURA_LOCALE = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-misura-locale.tale"
SORGENTE_OSSERVAZIONI_MISURA_DIPENDENTE = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-misura-dipendente.tale"
SORGENTE_OSSERVAZIONI_MISURA_PARAMETRO_CHIAMANTE = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-misura-parametro-chiamante.tale"
SORGENTE_OSSERVAZIONI_COORDINATRICE_NOMINALE = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-coordinatrice-nominale.tale"
SORGENTE_OSSERVAZIONI_COORDINATRICE_DIRETTA = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-coordinatrice-diretta.tale"
SORGENTE_OSSERVAZIONI_COORDINATRICE_INGRESSO_STRUTTURATO = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-coordinatrice-ingresso-strutturato.tale"
SORGENTE_OSSERVAZIONI_COORDINATRICE_INGRESSO_PRODOTTO = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-coordinatrice-ingresso-prodotto.tale"
SORGENTE_OSSERVAZIONI_COORDINATRICE_SELEZIONE_NOMINALE = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-coordinatrice-selezione-nominale.tale"
SORGENTE_OSSERVAZIONI_FASE_PRODUTTRICE_DISTINTA = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-produttrice-distinta.tale"
SORGENTE_OSSERVAZIONI_FASE_USCITA_STRUTTURATA = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-uscita-strutturata.tale"
SORGENTE_OSSERVAZIONI_FASE_DUE_COMPONENTI = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-due-componenti.tale"
SORGENTE_OSSERVAZIONI_FASE_ESITO_DIAGNOSTICO = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-esito-diagnostico.tale"
SORGENTE_OSSERVAZIONI_FASE_TOTALIZZATORE_DISTINTO = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-totalizzatore-distinto.tale"
SORGENTE_OSSERVAZIONI_FASE_CARICO_DIAGNOSTICO_CALCOLATO = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-carico-diagnostico-calcolato.tale"
SORGENTE_OSSERVAZIONI_FASE_RIPIEGO_FINALE_CALCOLATO = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-ripiego-finale-calcolato.tale"
SORGENTE_OSSERVAZIONI_FASE_ESITO_SECONDARIO_VERIFICATO = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-esito-secondario-verificato.tale"
SORGENTE_OSSERVAZIONI_FASE_RIPIEGO_VERIFICATO = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-ripiego-verificato.tale"
SORGENTE_OSSERVAZIONI_FASE_LEGAME_RIPIEGO_VERIFICATO = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-legame-ripiego-verificato.tale"
SORGENTE_OSSERVAZIONI_FASE_RIUSO_RISULTATO_LOCALE = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-riuso-risultato-locale.tale"
SORGENTE_OSSERVAZIONI_FASE_INOLTRO_RISULTATO_LOCALE = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-inoltro-risultato-locale.tale"
SORGENTE_OSSERVAZIONI_FASE_DUE_RISULTATI_LOCALI = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-due-risultati-locali.tale"
SORGENTE_OSSERVAZIONI_FASE_POLITICA_RISULTATI = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-politica-risultati.tale"
PROFILI_ESTERNI = (
    (0, "TalecFunzioniFrontend", ROOT / "docs/normativa/vettori/funzioni/somma-42.tale"),
    (1, "TalecVariabiliFrontend", ROOT / "docs/normativa/vettori/variabili/un-locale.tale"),
    (2, "TalecSelezioneFrontend", ROOT / "docs/normativa/vettori/selezione/vero.tale"),
    (3, "TalecControlloFrontend", ROOT / "docs/normativa/vettori/controllo/ambiti-fratelli.tale"),
    (4, "TalecIterazioneFrontend", ROOT / "docs/normativa/vettori/iterazione/somma-intervallo.tale"),
    (5, "TalecDatiFrontend", ROOT / "docs/normativa/vettori/dati/visita-coppia.tale"),
    (6, "TalecSequenzeFrontend", ROOT / "docs/normativa/vettori/ri-minima/sequenza.tale"),
    (7, "TalecSequenzeParametricheFrontend", ROOT / "docs/normativa/vettori/ri-minima/sequenza-parametrica.tale"),
    (8, "TalecInoltroSequenzeFrontend", ROOT / "docs/normativa/vettori/ri-minima/inoltro-sequenza.tale"),
    (9, "TalecVisteByteFrontend", SORGENTE_ESTERNO),
    (10, "TalecAggregatiFrontend", ROOT / "docs/normativa/vettori/aggregati/visita-vettore.tale"),
    (11, "TalecPassaggioAggregatiFrontend", ROOT / "docs/normativa/vettori/passaggio-aggregati/accesso-parametro.tale"),
    (12, "TalecMemoriaFrontend", ROOT / "docs/normativa/vettori/memoria-posseduta/accesso-quarto.tale"),
    (13, "TalecPrestitiFrontend", ROOT / "docs/normativa/vettori/prestiti/accesso-prestato.tale"),
    (14, "TalecDoppioPrestitoFrontend", ROOT / "docs/normativa/vettori/doppio-prestito/somma-estremi.tale"),
)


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
        ("TalecAggregatiFrontendCanone", 10),
        ("TalecPassaggioAggregatiFrontendCanone", 11),
        ("TalecMemoriaFrontendCanone", 12),
        ("TalecPrestitiFrontendCanone", 13),
        ("TalecDoppioPrestitoFrontendCanone", 14),
    )
    forme: list[tuple[bytes, bytes]] = []
    for ingresso, profilo in casi:
        forma = bytes(interprete.call(ingresso, []))
        traduttore = "TraduciTale0RiMinima" if profilo < 10 else "TraduciTale0RiEstesa"
        validatore = "ValidaRiMinima" if profilo < 10 else "ValidaRiEstesa"
        inversa = "Tale0DaRiMinima" if profilo < 10 else "Tale0DaRiEstesa"
        ri = bytes(interprete.call(traduttore, [list(forma), len(forma)]))
        attesa = oracolo(forma, profilo)
        if ri != attesa:
            print(f"FAIL: prodotto e oracolo divergono per profilo {profilo}", file=sys.stderr)
            return 1
        if interprete.call(validatore, [list(ri), len(ri)]) != 1:
            print(f"FAIL: RIM1 valida rifiutata per profilo {profilo}", file=sys.stderr)
            return 1
        ritorno = bytes(interprete.call(inversa, [list(ri), len(ri)]))
        if ritorno != forma:
            print(f"FAIL: andata e ritorno non conservano TALE-0 per profilo {profilo}", file=sys.stderr)
            return 1
        forme.append((forma, ri))

    # Il riferimento storico resta il profilo 9 (VistaByte); PNT-0413 appende
    # i profili 10…14 senza rinumerare il canone precedente.
    forma, ri = forme[9]
    if ri != leggi_riferimento():
        print("FAIL: RIM1 diversa dal riferimento canonico", file=sys.stderr)
        return 1
    sorgente_esterno = SORGENTE_ESTERNO.read_bytes()
    ri_esterne: list[bytes] = []
    for profilo, ingresso_frontend, percorso in PROFILI_ESTERNI:
        sorgente_profilo = percorso.read_bytes()
        analisi_profilo = bytes(
            interprete.call(
                ingresso_frontend,
                [list(sorgente_profilo), len(sorgente_profilo)],
            )
        )
        if interprete.call("ErroreRisultatoF0", [list(analisi_profilo)]) != 0:
            print(
                f"FAIL: sorgente esterno del profilo {profilo} rifiutato dal proprio analizzatore",
                file=sys.stderr,
            )
            return 1
        forma_profilo = bytes(
            interprete.call("DatiRisultatoF0", [list(analisi_profilo)])
        )
        ri_attesa = bytes(
            interprete.call(
                "TraduciTale0RiEstesa",
                [list(forma_profilo), len(forma_profilo)],
            )
        )
        ri_profilo = bytes(
            interprete.call(
                "TalecRiEstesaFrontendProfiloEsterno",
                [list(sorgente_profilo), len(sorgente_profilo), profilo],
            )
        )
        if (
            ri_profilo != ri_attesa
            or not ri_profilo.startswith(b"RIM1")
            or ri_profilo[4] != profilo
            or interprete.call("ValidaRiEstesa", [list(ri_profilo), len(ri_profilo)]) != 1
        ):
            print(
                f"FAIL: ingresso esterno e percorso diretto divergono per profilo {profilo}",
                file=sys.stderr,
            )
            return 1
        ri_unificata = bytes(
            interprete.call(
                "TalecRiParteAnterioreUnificataEsterna",
                [list(sorgente_profilo), len(sorgente_profilo)],
            )
        )
        if ri_unificata != ri_attesa:
            print(
                f"FAIL: ingresso unificato e percorso diretto divergono per la classe {profilo}",
                file=sys.stderr,
            )
            return 1
        ri_esterne.append(ri_profilo)
    diagnostica_profilo = bytes(
        interprete.call(
            "TalecRiMinimaFrontendProfiloEsterno",
            [list(sorgente_esterno), len(sorgente_esterno), 10],
        )
    )
    if not diagnostica_profilo.startswith(b"TFD1"):
        print("FAIL: il frontend RIM1 minimo accetta il profilo esteso 10", file=sys.stderr)
        return 1
    diagnostica_profilo = bytes(
        interprete.call(
            "TalecRiEstesaFrontendProfiloEsterno",
            [list(sorgente_esterno), len(sorgente_esterno), 15],
        )
    )
    codice_profilo = b"TALE-E-TALEC-PROFILO-001"
    fine_profilo = 6 + len(codice_profilo)
    if (
        diagnostica_profilo[:6]
        != b"TFD1" + len(codice_profilo).to_bytes(2, "little")
        or diagnostica_profilo[6:fine_profilo] != codice_profilo
        or diagnostica_profilo[fine_profilo:] != b"\0\0\0\0\1\0\0\0\1\0\0\0"
    ):
        print("FAIL: profilo RIM1 illecito non produce TFD1 strutturata", file=sys.stderr)
        return 1
    sorgente_funzioni = PROFILI_ESTERNI[0][2].read_bytes()
    diagnostica_disaccordo = bytes(
        interprete.call(
            "TalecRiEstesaFrontendProfiloEsterno",
            [list(sorgente_funzioni), len(sorgente_funzioni), 9],
        )
    )
    if not diagnostica_disaccordo.startswith(b"TFD1"):
        print(
            "FAIL: sorgente e profilo in disaccordo non producono TFD1",
            file=sys.stderr,
        )
        return 1
    ri_esterna = bytes(
        interprete.call(
            "TalecRiMinimaFrontendEsterno",
            [list(sorgente_esterno), len(sorgente_esterno)],
        )
    )
    if ri_esterna != ri:
        print("FAIL: il sorgente esterno non riproduce la RIM1 canonica", file=sys.stderr)
        return 1
    sorgente_variante = SORGENTE_VARIANTE.read_bytes()
    ri_variante = bytes(
        interprete.call(
            "TalecRiMinimaFrontendEsterno",
            [list(sorgente_variante), len(sorgente_variante)],
        )
    )
    if not ri_variante.startswith(b"RIM1") or ri_variante == ri:
        print("FAIL: un secondo sorgente valido non produce una RIM1 distinta", file=sys.stderr)
        return 1
    sorgente_errato = SORGENTE_ERRATO.read_bytes()
    diagnostica_unificata = bytes(
        interprete.call(
            "TalecRiParteAnterioreUnificataEsterna",
            [list(sorgente_errato), len(sorgente_errato)],
        )
    )
    if not diagnostica_unificata.startswith(b"TFD1"):
        print("FAIL: ingresso unificato illecito non produce TFD1", file=sys.stderr)
        return 1
    diagnostica_frontend = bytes(
        interprete.call(
            "TalecRiMinimaFrontendEsterno",
            [list(sorgente_errato), len(sorgente_errato)],
        )
    )
    codice_frontend = b"TALE-E-TALEC-SINTASSI-FUNZIONE-001"
    fine_codice = 6 + len(codice_frontend)
    if (
        diagnostica_frontend[:6]
        != b"TFD1" + len(codice_frontend).to_bytes(2, "little")
        or diagnostica_frontend[6:fine_codice] != codice_frontend
        or len(diagnostica_frontend) != fine_codice + 12
        or diagnostica_frontend[fine_codice : fine_codice + 4] != b"\0\0\0\0"
        or diagnostica_frontend[fine_codice + 4 : fine_codice + 8] != b"\1\0\0\0"
        or diagnostica_frontend[fine_codice + 8 : fine_codice + 12] != b"\1\0\0\0"
    ):
        print("FAIL: il sorgente esterno illecito non produce TFD1 a 1:1", file=sys.stderr)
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

    sorgente_parametrica = SORGENTE_UNIONE_COMPOSTA_PARAMETRICA.read_bytes()
    esito_parametrico = interprete.call(
        "TalecRisultatoCompostoAttraversoUnioneDirettoFrontend",
        [list(sorgente_parametrica), len(sorgente_parametrica)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_parametrico]) != 0:
        print("FAIL: dichiarazioni composte parametriche rifiutate", file=sys.stderr)
        return 1
    t0z1_parametrica = bytes(interprete.call("DatiRisultatoF0", [esito_parametrico]))
    rig1_parametrica = bytes(
        interprete.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(t0z1_parametrica), len(t0z1_parametrica)],
        )
    )
    nomi_parametrici_n = len(b"fallisce") + len(b"propaga")
    if (
        len(t0z1_parametrica) != 163
        or len(rig1_parametrica) != 328
        or t0z1_parametrica[18:26] != b"fallisce"
        or t0z1_parametrica[52:59] != b"propaga"
        or u16(t0z1_parametrica, 53 + nomi_parametrici_n) != 0
        or u16(t0z1_parametrica, 135 + nomi_parametrici_n) != 1
        or b"fallisce" not in rig1_parametrica
        or b"propaga" not in rig1_parametrica
        or interprete.call(
            "ValidaRIG1Semantica", [list(rig1_parametrica), len(rig1_parametrica)]
        )
        != 1
    ):
        print("FAIL: nomi o dimensioni parametriche non conservati", file=sys.stderr)
        return 1
    for sorgente_ostile, errore_atteso in (
        (
            sorgente_parametrica.replace(
                b"restituisce fallisce().", b"restituisce assente().", 1
            ),
            1103,
        ),
        (
            sorgente_parametrica.replace(
                b"funzione propaga()", b"funzione fallisce()", 1
            ),
            1104,
        ),
    ):
        esito_ostile = interprete.call(
            "TalecRisultatoCompostoAttraversoUnioneDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) != errore_atteso:
            print("FAIL: errore di nome parametrico non rilevato", file=sys.stderr)
            return 1

    sorgente_due_risultati = SORGENTE_DUE_RISULTATI_NOMI_PARAMETRICI.read_bytes()
    esito_due_risultati = interprete.call(
        "TalecDueRisultatiLocaliCompostiDirettoFrontend",
        [list(sorgente_due_risultati), len(sorgente_due_risultati)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_due_risultati]) != 0:
        print("FAIL: due risultati locali con nomi parametrici rifiutati", file=sys.stderr)
        return 1
    t0z1_due_risultati = bytes(
        interprete.call("DatiRisultatoF0", [esito_due_risultati])
    )
    rig1_due_risultati = bytes(
        interprete.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(t0z1_due_risultati), len(t0z1_due_risultati)],
        )
    )
    if (
        len(t0z1_due_risultati) != 179
        or len(rig1_due_risultati) != 333
        or hashlib.sha256(t0z1_due_risultati).hexdigest()
        != "d140ffde8b285d0cc05799245db2d12c2b22b1a9e5386b7a9fa13a4fa5673847"
        or hashlib.sha256(rig1_due_risultati).hexdigest()
        != "3e3be040033144b82458dedd301a21ba5e0f992beb9613f25fe6e4cc5da805c4"
        or b"primaProva" not in t0z1_due_risultati
        or b"secondaProva" not in t0z1_due_risultati
        or b"primaProva" not in rig1_due_risultati
        or b"secondaProva" not in rig1_due_risultati
        or interprete.call(
            "ValidaRIG1Semantica", [list(rig1_due_risultati), len(rig1_due_risultati)]
        )
        != 1
    ):
        print("FAIL: tabella nominale riusata non conservata", file=sys.stderr)
        return 1
    raccolta_due_risultati = interprete.call(
        "RaccogliDichiarazioniDueRisultatiF0",
        [list(sorgente_due_risultati), len(sorgente_due_risultati)],
    )
    dati_raccolta = bytes(
        interprete.call("DatiRisultatoF0", [raccolta_due_risultati])
    )
    if (
        interprete.call("ErroreRisultatoF0", [raccolta_due_risultati]) != 0
        or interprete.call("DimRisultatoF0", [raccolta_due_risultati]) != 24
        or len(dati_raccolta) != 24
        or not (
            u16(dati_raccolta, 4)
            < u16(dati_raccolta, 6)
            < u16(dati_raccolta, 12)
            < u16(dati_raccolta, 14)
            < u16(dati_raccolta, 20)
            < u16(dati_raccolta, 22)
        )
    ):
        print("FAIL: raccolta dichiarazioni e intervalli dei corpi", file=sys.stderr)
        return 1
    sorgente_due_risultati_commento = sorgente_due_risultati.replace(
        b"restituisce errore(7).\nfunzione secondaProva()",
        b"restituisce errore(7).\n; funzione fantasma() restituisce RisultatoIntero.\nfunzione secondaProva()",
        1,
    )
    esito_due_risultati_commento = interprete.call(
        "TalecDueRisultatiLocaliCompostiDirettoFrontend",
        [list(sorgente_due_risultati_commento), len(sorgente_due_risultati_commento)],
    )
    if (
        interprete.call("ErroreRisultatoF0", [esito_due_risultati_commento]) != 0
        or bytes(interprete.call("DatiRisultatoF0", [esito_due_risultati_commento]))
        != t0z1_due_risultati
    ):
        print("FAIL: dichiarazione apparente nel commento", file=sys.stderr)
        return 1
    corpo_produttore_errato = sorgente_due_risultati.replace(
        b"restituisce errore(7).", b"restituisce errore().", 1
    )
    for sorgente_ostile, errore_atteso in (
        (
            sorgente_due_risultati.replace(
                b"= primaProva()", b"= assente()", 1
            ),
            1103,
        ),
        (
            sorgente_due_risultati.replace(
                b"funzione secondaProva()", b"funzione primaProva()", 1
            ),
            1104,
        ),
        (
            sorgente_due_risultati.replace(
                b"funzione primaProva()", b"funzione principale()", 1
            ),
            1104,
        ),
        (corpo_produttore_errato, 1102),
        (
            corpo_produttore_errato.replace(
                b"funzione secondaProva()", b"funzione primaProva()", 1
            ),
            1104,
        ),
    ):
        esito_ostile = interprete.call(
            "TalecDueRisultatiLocaliCompostiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) != errore_atteso:
            print("FAIL: errore nella tabella nominale riusata non rilevato", file=sys.stderr)
            return 1

    sorgente_osservazioni = SORGENTE_OSSERVAZIONI_NOMI_PARAMETRICI.read_bytes()
    esito_osservazioni = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_osservazioni), len(sorgente_osservazioni)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_osservazioni]) != 0:
        print("FAIL: osservatori nominali parametrici rifiutati", file=sys.stderr)
        return 1
    t0z1_osservazioni = bytes(interprete.call("DatiRisultatoF0", [esito_osservazioni]))
    rig1_osservazioni = bytes(
        interprete.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(t0z1_osservazioni), len(t0z1_osservazioni)],
        )
    )
    if (
        len(t0z1_osservazioni) != 534
        or len(rig1_osservazioni) != 789
        or hashlib.sha256(t0z1_osservazioni).hexdigest()
        != "5452337f36c245076e92a3d9155e87dd260d67375a3a31cf700fae3838fd8890"
        or hashlib.sha256(rig1_osservazioni).hexdigest()
        != "9c33a0f8f803726ee5f972e4a4fa0b7ebd4a4f1b31c6c98c616d91ede97100e1"
        or b"sondaSintassi" not in t0z1_osservazioni
        or b"sondaTipi" not in t0z1_osservazioni
        or b"sondaSintassi" not in rig1_osservazioni
        or b"sondaTipi" not in rig1_osservazioni
        or interprete.call(
            "ValidaRIG1Semantica", [list(rig1_osservazioni), len(rig1_osservazioni)]
        )
        != 1
    ):
        print("FAIL: osservatori, dimensioni o impronte parametriche non conservati", file=sys.stderr)
        return 1
    for sorgente_ostile, errore_atteso in (
        (
            sorgente_osservazioni.replace(
                b"4, sondaSintassi()", b"4, assente()", 1
            ),
            1103,
        ),
        (
            sorgente_osservazioni.replace(
                b"funzione sondaTipi()", b"funzione sondaSintassi()", 1
            ),
            1104,
        ),
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) != errore_atteso:
            print("FAIL: errore di nome degli osservatori non rilevato", file=sys.stderr)
            return 1

    sorgente_tutti_nomi = SORGENTE_OSSERVAZIONI_TUTTI_NOMI_PARAMETRICI.read_bytes()
    esito_tutti_nomi = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_tutti_nomi), len(sorgente_tutti_nomi)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_tutti_nomi]) != 0:
        print("FAIL: tabella nominale completa rifiutata", file=sys.stderr)
        return 1
    t0z1_tutti_nomi = bytes(interprete.call("DatiRisultatoF0", [esito_tutti_nomi]))
    rig1_tutti_nomi = bytes(
        interprete.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(t0z1_tutti_nomi), len(t0z1_tutti_nomi)],
        )
    )
    nomi_tutti = (
        b"sondaSintassi", b"sondaTipi", b"controllaSintassi",
        b"controllaTipi", b"combina",
    )
    if (
        len(t0z1_tutti_nomi) != 535
        or len(rig1_tutti_nomi) != 790
        or hashlib.sha256(t0z1_tutti_nomi).hexdigest()
        != "ef560b730cca67bae4c158107fe1fc3e04c22a3f82bf0ad58fd729a4b9daaf45"
        or hashlib.sha256(rig1_tutti_nomi).hexdigest()
        != "17b44f93a7fb2fdf61e4e2796c1cfed09102e5e27a266df21f752a41ac95296f"
        or any(nome not in t0z1_tutti_nomi for nome in nomi_tutti)
        or any(nome not in rig1_tutti_nomi for nome in nomi_tutti)
        or interprete.call(
            "ValidaRIG1Semantica", [list(rig1_tutti_nomi), len(rig1_tutti_nomi)]
        )
        != 1
    ):
        print("FAIL: tabella nominale completa non conservata", file=sys.stderr)
        return 1
    for sorgente_ostile, errore_atteso in (
        (sorgente_tutti_nomi.replace(b"controllaSintassi(4", b"assente(4", 1), 1103),
        (sorgente_tutti_nomi.replace(b"funzione controllaTipi(", b"funzione controllaSintassi(", 1), 1104),
        (sorgente_tutti_nomi.replace(b"restituisce combina(", b"restituisce assente(", 1), 1103),
        (sorgente_tutti_nomi.replace(b"funzione combina(", b"funzione sondaTipi(", 1), 1104),
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) != errore_atteso:
            print("FAIL: errore della tabella nominale completa non rilevato", file=sys.stderr)
            return 1

    sorgente_espressioni = SORGENTE_OSSERVAZIONI_ESPRESSIONI_ARITMETICHE.read_bytes()
    esito_espressioni = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_espressioni), len(sorgente_espressioni)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_espressioni]) != 0:
        print("FAIL: espressioni aritmetiche degli osservatori rifiutate", file=sys.stderr)
        return 1
    t0z1_espressioni = bytes(interprete.call("DatiRisultatoF0", [esito_espressioni]))
    rig1_espressioni = bytes(
        interprete.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(t0z1_espressioni), len(t0z1_espressioni)],
        )
    )
    if (
        len(t0z1_espressioni) != 567
        or len(rig1_espressioni) != 818
        or hashlib.sha256(t0z1_espressioni).hexdigest()
        != "5b14ce968c2f4daf3478517258fced5e5a51e5942321c372dda5aac1a0214bfb"
        or hashlib.sha256(rig1_espressioni).hexdigest()
        != "e48479fe04c8f2e51e408ab605ce0621a8437e3c1ff29efd529b09ae838780f3"
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_espressioni), len(t0z1_espressioni)],
        )
        != 1
        or interprete.call(
            "ValidaRIG1Semantica", [list(rig1_espressioni), len(rig1_espressioni)]
        )
        != 1
    ):
        print("FAIL: costruzione aritmetica T0Z1/RIG1 non deterministica", file=sys.stderr)
        return 1
    for sorgente_ostile in (
        sorgente_espressioni.replace(b"1 pi\xc3\xb9 2 per 2 pi\xc3\xb9 1", b"sondaTipi()", 1),
        sorgente_espressioni.replace(b"5 meno 3", b"1 meno 2", 1),
        sorgente_espressioni.replace(b"5 meno 3", b"5 pi\xc3\xb9", 1),
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print("FAIL: espressione osservatore fuori classe accettata", file=sys.stderr)
            return 1
    t0z1_ostile = bytearray(t0z1_espressioni)
    nome_primo_n = u16(t0z1_ostile, 16)
    t0z1_ostile[25 + nome_primo_n + 2] = 4
    if (
        interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_ostile), len(t0z1_ostile)],
        )
        != 0
        or interprete.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(t0z1_ostile), len(t0z1_ostile)],
        )
    ):
        print("FAIL: nodo aritmetico T0Z1 ostile accettato", file=sys.stderr)
        return 1
    rig1_ostile = bytearray(rig1_espressioni)
    nome_primo_n = u16(rig1_ostile, 15)
    istruzioni_primo = 10 + 7 + nome_primo_n + 6 + 17
    rig1_ostile[istruzioni_primo + 16 : istruzioni_primo + 18] = (3).to_bytes(2, "little")
    if (
        interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_ostile), len(rig1_ostile)],
        )
        != 0
        or interprete.call(
            "ValidaRIG1Semantica", [list(rig1_ostile), len(rig1_ostile)]
        )
        != 0
    ):
        print("FAIL: uso futuro RIG1 nell'osservatore accettato", file=sys.stderr)
        return 1

    sorgente_legami = SORGENTE_OSSERVAZIONI_LEGAMI_LOCALI.read_bytes()
    esito_legami = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_legami), len(sorgente_legami)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_legami]) != 0:
        print("FAIL: legami locali degli osservatori rifiutati", file=sys.stderr)
        return 1
    t0z1_legami = bytes(interprete.call("DatiRisultatoF0", [esito_legami]))
    rig1_legami = bytes(
        interprete.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(t0z1_legami), len(t0z1_legami)],
        )
    )
    if (
        len(t0z1_legami) != 599
        or len(rig1_legami) != 812
        or hashlib.sha256(t0z1_legami).hexdigest()
        != "7971fcc37e83d48c8ae98e3fe31bb9282c841ef5c1f84f67fd7860bc86a3bdb0"
        or hashlib.sha256(rig1_legami).hexdigest()
        != "552818408db923bc11acec8c474ff1d61be10f3c6ca3043e94d976a77e6ebdb2"
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_legami), len(t0z1_legami)],
        )
        != 1
        or interprete.call(
            "ValidaRIG1Semantica", [list(rig1_legami), len(rig1_legami)]
        )
        != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_legami), len(rig1_legami)],
        )
        != 1
    ):
        print("FAIL: costruzione con legami T0Z1/RIG1 non deterministica", file=sys.stderr)
        return 1
    for sorgente_ostile, errore_atteso in (
        (
            sorgente_legami.replace(
                b"restituisce base pi\xc3\xb9 base pi\xc3\xb9 1.",
                b"restituisce 1 pi\xc3\xb9 2.",
                1,
            ),
            1102,
        ),
        (sorgente_legami.replace(b"= 1 pi\xc3\xb9 2.", b"= base pi\xc3\xb9 2.", 1), 1106),
        (
            sorgente_legami.replace(
                b"restituisce base pi\xc3\xb9 base pi\xc3\xb9 1.",
                b"sia extra: Intero = 1.\nrestituisce base pi\xc3\xb9 base pi\xc3\xb9 1.",
                1,
            ),
            1102,
        ),
        (sorgente_legami.replace(b"restituisce scarto.", b"restituisce base.", 1), 1106),
        (sorgente_legami.replace(b"sia base: Intero", b"sia base: RisultatoIntero", 1), 1118),
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) != errore_atteso:
            print("FAIL: legame locale osservatore ostile accettato", file=sys.stderr)
            return 1
    t0z1_legame_indice_ostile = bytearray(t0z1_legami)
    nome_primo_n = u16(t0z1_legame_indice_ostile, 16)
    corpo_primo = 25 + nome_primo_n
    t0z1_legame_indice_ostile[corpo_primo + 3] = 1
    t0z1_riferimento_indice_ostile = bytearray(t0z1_legami)
    t0z1_riferimento_indice_ostile[corpo_primo + 51] = 1
    for t0z1_ostile in (
        t0z1_legame_indice_ostile,
        t0z1_riferimento_indice_ostile,
    ):
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
                [list(t0z1_ostile), len(t0z1_ostile)],
            )
            != 0
            or interprete.call(
                "TalecRIG1ParteAnterioreDaT0Z",
                [list(t0z1_ostile), len(t0z1_ostile)],
            )
        ):
            print("FAIL: indice locale T0Z1 ostile accettato", file=sys.stderr)
            return 1
    rig1_morto = bytearray(rig1_legami)
    nome_primo_n = u16(rig1_morto, 15)
    istruzioni_primo = 10 + 7 + nome_primo_n + 6 + 17
    rig1_morto[istruzioni_primo + 38 : istruzioni_primo + 40] = (2).to_bytes(2, "little")
    if (
        interprete.call(
            "ValidaRIG1Semantica", [list(rig1_morto), len(rig1_morto)]
        )
        != 0
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_morto), len(rig1_morto)],
        )
        != 0
    ):
        print("FAIL: sottografo RIG1 morto nell'osservatore accettato", file=sys.stderr)
        return 1

    sorgente_due_legami = SORGENTE_OSSERVAZIONI_DUE_LEGAMI.read_bytes()
    esito_due_legami = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_due_legami), len(sorgente_due_legami)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_due_legami]) != 0:
        print("FAIL: due legami dipendenti degli osservatori rifiutati", file=sys.stderr)
        return 1
    t0z1_due_legami = bytes(
        interprete.call("DatiRisultatoF0", [esito_due_legami])
    )
    rig1_due_legami = bytes(
        interprete.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(t0z1_due_legami), len(t0z1_due_legami)],
        )
    )
    if (
        len(t0z1_due_legami) != 647
        or len(rig1_due_legami) != 826
        or hashlib.sha256(t0z1_due_legami).hexdigest()
        != "bd90ae1793bd41905606a575fa6e7cb8a62905260c1ebfc598a9588f8ae945e5"
        or hashlib.sha256(rig1_due_legami).hexdigest()
        != "f14e2c3b3886c1bc6a5efd8e46ae69f080be7c22b20672cfbd98f20b02f4b70c"
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_due_legami), len(t0z1_due_legami)],
        )
        != 1
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_due_legami), len(rig1_due_legami)],
        )
        != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_due_legami), len(rig1_due_legami)],
        )
        != 1
    ):
        print("FAIL: catena di due legami T0Z1/RIG1 non deterministica", file=sys.stderr)
        return 1
    for sorgente_ostile, errore_atteso in (
        (
            sorgente_due_legami.replace(
                b"sia doppio: Intero = base pi\xc3\xb9 base.",
                b"sia doppio: Intero = 1 pi\xc3\xb9 1.",
                1,
            ),
            1102,
        ),
        (
            sorgente_due_legami.replace(
                b"sia doppio: Intero = base pi\xc3\xb9 base.",
                b"sia doppio: Intero = doppio pi\xc3\xb9 base.",
                1,
            ),
            1106,
        ),
        (
            sorgente_due_legami.replace(b"sia doppio: Intero", b"sia base: Intero", 1),
            1104,
        ),
        (
            sorgente_due_legami.replace(
                b"restituisce doppio pi\xc3\xb9 1.",
                b"restituisce base pi\xc3\xb9 1.",
                1,
            ),
            1102,
        ),
        (
            sorgente_due_legami.replace(
                b"restituisce doppio pi\xc3\xb9 1.",
                b"sia terzo: Intero = doppio.\nrestituisce doppio pi\xc3\xb9 1.",
                1,
            ),
            1102,
        ),
        (
            sorgente_due_legami.replace(
                b"sia base: Intero = 1 pi\xc3\xb9 2.",
                b"sia base: Intero = doppio pi\xc3\xb9 2.",
                1,
            ),
            1106,
        ),
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) != errore_atteso:
            print("FAIL: catena locale osservatore ostile accettata", file=sys.stderr)
            return 1
    t0z1_due_legami_ostile = bytearray(t0z1_due_legami)
    nome_primo_n = u16(t0z1_due_legami_ostile, 16)
    corpo_primo = 25 + nome_primo_n
    inizializzatore0_n = int.from_bytes(
        t0z1_due_legami_ostile[corpo_primo + 4 : corpo_primo + 8], "little"
    )
    secondo_legame = corpo_primo + 12 + inizializzatore0_n
    t0z1_due_legami_ostile[secondo_legame + 3] = 0
    t0z1_dipendenza_ostile = bytearray(t0z1_due_legami)
    riferimento_primo = t0z1_dipendenza_ostile.find(
        bytes((19, 1, 2, 0)), secondo_legame + 8
    )
    if riferimento_primo < 0:
        print("FAIL: riferimento del primo locale non trovato", file=sys.stderr)
        return 1
    t0z1_dipendenza_ostile[riferimento_primo + 3] = 1
    for t0z1_ostile in (t0z1_due_legami_ostile, t0z1_dipendenza_ostile):
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
                [list(t0z1_ostile), len(t0z1_ostile)],
            )
            != 0
            or interprete.call(
                "TalecRIG1ParteAnterioreDaT0Z",
                [list(t0z1_ostile), len(t0z1_ostile)],
            )
        ):
            print("FAIL: ordine o dipendenza T0Z1 dei due locali accettati", file=sys.stderr)
            return 1

    sorgente_parametrico = SORGENTE_OSSERVAZIONI_PARAMETRICHE.read_bytes()
    esito_parametrico = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_parametrico), len(sorgente_parametrico)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_parametrico]) != 0:
        print("FAIL: osservatori parametrici rifiutati", file=sys.stderr)
        return 1
    t0z1_parametrico = bytes(
        interprete.call("DatiRisultatoF0", [esito_parametrico])
    )
    rig1_parametrico = bytes(
        interprete.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(t0z1_parametrico), len(t0z1_parametrico)],
        )
    )
    if (
        len(t0z1_parametrico) != 679
        or len(rig1_parametrico) != 836
        or hashlib.sha256(t0z1_parametrico).hexdigest()
        != "683414f6a09a07db350bf505c02eb1b41d0ea2f7e9d903d46aa9ee155be7eafd"
        or hashlib.sha256(rig1_parametrico).hexdigest()
        != "4bdc1edb9609c9d84cca2c445d6e56240c9974b894a771542aaf60dd15a7d064"
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_parametrico), len(t0z1_parametrico)],
        )
        != 1
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_parametrico), len(rig1_parametrico)],
        )
        != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_parametrico), len(rig1_parametrico)],
        )
        != 1
    ):
        print("FAIL: osservatori parametrici T0Z1/RIG1 non deterministici", file=sys.stderr)
        return 1

    sorgente_misure = SORGENTE_OSSERVAZIONI_MISURE_CALCOLATE.read_bytes()
    esito_misure = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_misure), len(sorgente_misure)],
    )
    sorgente_misura_letterale = sorgente_misure.replace(b"4 meno 2", b"2", 1)
    esito_misura_letterale = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_misura_letterale), len(sorgente_misura_letterale)],
    )
    if (
        interprete.call("ErroreRisultatoF0", [esito_misure]) != 0
        or interprete.call("ErroreRisultatoF0", [esito_misura_letterale]) != 0
    ):
        print("FAIL: misura aritmetica chiusa rifiutata", file=sys.stderr)
        return 1
    t0z1_misure = bytes(interprete.call("DatiRisultatoF0", [esito_misure]))
    t0z1_misura_letterale = bytes(
        interprete.call("DatiRisultatoF0", [esito_misura_letterale])
    )
    for misura_equivalente in (b"1 pi\xc3\xb9 1", b"1 per 2"):
        sorgente_equivalente = sorgente_misure.replace(
            b"4 meno 2", misura_equivalente, 1
        )
        esito_equivalente = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_equivalente), len(sorgente_equivalente)],
        )
        if (
            interprete.call("ErroreRisultatoF0", [esito_equivalente]) != 0
            or bytes(interprete.call("DatiRisultatoF0", [esito_equivalente]))
            != t0z1_misura_letterale
        ):
            print(
                "FAIL: operatore della misura chiusa non canonico",
                file=sys.stderr,
            )
            return 1
    rig1_misure = bytes(
        interprete.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(t0z1_misure), len(t0z1_misure)],
        )
    )
    if (
        t0z1_misure != t0z1_misura_letterale
        or len(t0z1_misure) != 679
        or len(rig1_misure) != 836
        or hashlib.sha256(t0z1_misure).hexdigest()
        != "751819cc1681db68a9c9d0d6767ea45cb543b266d28db5b7c363622ac3f55de2"
        or hashlib.sha256(rig1_misure).hexdigest()
        != "110cd99ce023715c4c4ffc6aca4269d4744ee87ab54564c192f01c9c2eb94773"
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_misure), len(t0z1_misure)],
        )
        != 1
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_misure), len(rig1_misure)],
        )
        != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_misure), len(rig1_misure)],
        )
        != 1
    ):
        print("FAIL: piegatura canonica della misura non deterministica", file=sys.stderr)
        return 1
    for sorgente_ostile in (
        sorgente_misure.replace(b"4 meno 2", b"65535 pi\xc3\xb9 1", 1),
        sorgente_misure.replace(b"4 meno 2", b"1 meno 2", 1),
        sorgente_misure.replace(b"4 meno 2", b"seme pi\xc3\xb9 1", 1),
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print("FAIL: misura non chiusa o fuori dominio accettata", file=sys.stderr)
            return 1

    sorgente_misura_locale = SORGENTE_OSSERVAZIONI_MISURA_LOCALE.read_bytes()
    esito_misura_locale = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_misura_locale), len(sorgente_misura_locale)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_misura_locale]) != 0:
        print("FAIL: misura locale del chiamante rifiutata", file=sys.stderr)
        return 1
    t0z1_misura_locale = bytes(
        interprete.call("DatiRisultatoF0", [esito_misura_locale])
    )
    rig1_misura_locale = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z1_misura_locale), len(t0z1_misura_locale)],
    ))
    sesto_t0 = 10
    sesto_rig = 10
    for _ in range(5):
        sesto_t0 += int.from_bytes(t0z1_misura_locale[sesto_t0 + 1:sesto_t0 + 5], "little")
        sesto_rig += int.from_bytes(rig1_misura_locale[sesto_rig + 1:sesto_rig + 5], "little")
    corpo_principale = sesto_t0 + 25
    istruzioni_principale = sesto_rig + 40
    if (
        len(t0z1_misura_locale) != 711
        or len(rig1_misura_locale) != 838
        or hashlib.sha256(t0z1_misura_locale).hexdigest()
        != "7e6c11f04a09b7e836df2c62258db168c866f17bb937f032477b3fea8dc64bd9"
        or hashlib.sha256(rig1_misura_locale).hexdigest()
        != "3fdeb6a4d83583c6caf18beee42bf1b75b620bf6782ebcfc79afecb168991242"
        or t0z1_misura_locale[corpo_principale:corpo_principale + 4]
        != bytes((18, 1, 1, 0))
        or u16(rig1_misura_locale, istruzioni_principale + 13) != 2
        or u16(rig1_misura_locale, istruzioni_principale + 27) != 2
        or u16(rig1_misura_locale, istruzioni_principale + 47) != 2
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_misura_locale), len(t0z1_misura_locale)],
        ) != 1
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_misura_locale), len(rig1_misura_locale)],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_misura_locale), len(rig1_misura_locale)],
        ) != 1
    ):
        print("FAIL: misura locale T0Z1/RIG1 non canonica", file=sys.stderr)
        return 1
    sorgente_misura_locale_variante = (
        sorgente_misura_locale
        .replace(b"1 pi\xc3\xb9 1", b"3 pi\xc3\xb9 4", 1)
        .replace(b"controllaSintassi(1", b"controllaSintassi(3", 1)
        .replace(b"controllaTipi(2", b"controllaTipi(7", 1)
    )
    esito_misura_locale_variante = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [
            list(sorgente_misura_locale_variante),
            len(sorgente_misura_locale_variante),
        ],
    )
    t0z1_misura_locale_variante = bytes(
        interprete.call("DatiRisultatoF0", [esito_misura_locale_variante])
    )
    rig1_misura_locale_variante = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [
            list(t0z1_misura_locale_variante),
            len(t0z1_misura_locale_variante),
        ],
    ))
    if (
        interprete.call(
            "ErroreRisultatoF0", [esito_misura_locale_variante]
        ) != 0
        or t0z1_misura_locale_variante == t0z1_misura_locale
        or rig1_misura_locale_variante == rig1_misura_locale
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [
                list(t0z1_misura_locale_variante),
                len(t0z1_misura_locale_variante),
            ],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [
                list(rig1_misura_locale_variante),
                len(rig1_misura_locale_variante),
            ],
        ) != 1
    ):
        print("FAIL: variante parametrica della misura locale", file=sys.stderr)
        return 1
    for sorgente_ostile in (
        sorgente_misura_locale.replace(b"1 pi\xc3\xb9 1", b"1 per 1", 1),
        sorgente_misura_locale.replace(
            b"controllaSintassi(1", b"controllaSintassi(3", 1
        ),
        sorgente_misura_locale.replace(
            b"controllaTipi(2", b"controllaTipi(3", 1
        ),
        sorgente_misura_locale.replace(b"sondaTipi(misura)", b"sondaTipi(2)", 1),
        sorgente_misura_locale.replace(b"sia misura: Intero", b"sia secondo: Intero", 1),
        sorgente_misura_locale.replace(b"sondaSintassi(misura)", b"sondaSintassi(assente)", 1),
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print("FAIL: misura locale sorgente ostile accettata", file=sys.stderr)
            return 1
    riferimento_misura = t0z1_misura_locale.find(bytes((19, 1, 2, 0)))
    riferimento_primo_locale = t0z1_misura_locale.find(bytes((19, 4, 2, 1)))
    if min(riferimento_misura, riferimento_primo_locale) < 0:
        print("FAIL: riferimenti locali T0Z1 assenti", file=sys.stderr)
        return 1
    for posizione, valore in (
        (riferimento_misura + 3, 1),
        (riferimento_primo_locale + 3, 0),
    ):
        mutato = bytearray(t0z1_misura_locale)
        mutato[posizione] = valore
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "TalecRIG1OsservazioniFaseCalcolateRisultatiInoltratiDaT0Z",
                [list(mutato), len(mutato)],
            ) != []
        ):
            print("FAIL: indice locale T0Z1 ostile accettato", file=sys.stderr)
            return 1
    rig_mutato = bytearray(rig1_misura_locale)
    rig_mutato[istruzioni_principale + 47:istruzioni_principale + 49] = (1).to_bytes(2, "little")
    if interprete.call(
        "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
        [list(rig_mutato), len(rig_mutato)],
    ) != 0:
        print("FAIL: riuso SSA della misura ostile accettato", file=sys.stderr)
        return 1

    sorgente_misura_dipendente = SORGENTE_OSSERVAZIONI_MISURA_DIPENDENTE.read_bytes()
    esito_misura_dipendente = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_misura_dipendente), len(sorgente_misura_dipendente)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_misura_dipendente]) != 0:
        print("FAIL: misura dipendente del chiamante rifiutata", file=sys.stderr)
        return 1
    t0z1_misura_dipendente = bytes(
        interprete.call("DatiRisultatoF0", [esito_misura_dipendente])
    )
    rig1_misura_dipendente = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z1_misura_dipendente), len(t0z1_misura_dipendente)],
    ))
    sesto_t0_dipendente = 10
    sesto_rig_dipendente = 10
    for _ in range(5):
        sesto_t0_dipendente += int.from_bytes(
            t0z1_misura_dipendente[
                sesto_t0_dipendente + 1:sesto_t0_dipendente + 5
            ],
            "little",
        )
        sesto_rig_dipendente += int.from_bytes(
            rig1_misura_dipendente[
                sesto_rig_dipendente + 1:sesto_rig_dipendente + 5
            ],
            "little",
        )
    corpo_dipendente = sesto_t0_dipendente + 25
    misura_dipendente = corpo_dipendente + 16
    istruzioni_dipendenti = sesto_rig_dipendente + 40
    if (
        len(t0z1_misura_dipendente) != 727
        or len(rig1_misura_dipendente) != 832
        or hashlib.sha256(t0z1_misura_dipendente).hexdigest()
        != "8c3de43e3aa4b0e1efd5b0f934630295a0e978461c996d09bb78d9f00945bd51"
        or hashlib.sha256(rig1_misura_dipendente).hexdigest()
        != "a7197664efb851c08ecda4c4dc2e2c3a60e6afff446f15f663b0a37be7a5eb60"
        or t0z1_misura_dipendente[corpo_dipendente:corpo_dipendente + 12]
        != bytes((18, 1, 1, 0, 4, 0, 0, 0, 10, 1, 1, 0))
        or t0z1_misura_dipendente[
            misura_dipendente:misura_dipendente + 12
        ] != bytes((18, 1, 1, 1, 20, 0, 0, 0, 13, 1, 1, 2))
        or u16(rig1_misura_dipendente, istruzioni_dipendenti + 10) != 0
        or u16(rig1_misura_dipendente, istruzioni_dipendenti + 12) != 0
        or u16(rig1_misura_dipendente, istruzioni_dipendenti + 21) != 1
        or u16(rig1_misura_dipendente, istruzioni_dipendenti + 41) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_misura_dipendente), len(t0z1_misura_dipendente)],
        ) != 1
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_misura_dipendente), len(rig1_misura_dipendente)],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_misura_dipendente), len(rig1_misura_dipendente)],
        ) != 1
    ):
        print("FAIL: misura dipendente T0Z1/RIG1 non canonica", file=sys.stderr)
        return 1
    sorgente_misura_dipendente_variante = (
        sorgente_misura_dipendente
        .replace(b"sia base: Intero = 1", b"sia base: Intero = 3", 1)
        .replace(b"controllaSintassi(1", b"controllaSintassi(3", 1)
        .replace(b"controllaTipi(2", b"controllaTipi(6", 1)
    )
    esito_misura_dipendente_variante = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [
            list(sorgente_misura_dipendente_variante),
            len(sorgente_misura_dipendente_variante),
        ],
    )
    t0z1_misura_dipendente_variante = bytes(
        interprete.call(
            "DatiRisultatoF0", [esito_misura_dipendente_variante]
        )
    )
    rig1_misura_dipendente_variante = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [
            list(t0z1_misura_dipendente_variante),
            len(t0z1_misura_dipendente_variante),
        ],
    ))
    if (
        interprete.call(
            "ErroreRisultatoF0", [esito_misura_dipendente_variante]
        ) != 0
        or t0z1_misura_dipendente_variante == t0z1_misura_dipendente
        or rig1_misura_dipendente_variante == rig1_misura_dipendente
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [
                list(t0z1_misura_dipendente_variante),
                len(t0z1_misura_dipendente_variante),
            ],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [
                list(rig1_misura_dipendente_variante),
                len(rig1_misura_dipendente_variante),
            ],
        ) != 1
    ):
        print("FAIL: variante della misura dipendente", file=sys.stderr)
        return 1
    for sorgente_ostile in (
        sorgente_misura_dipendente.replace(
            b"sia misura: Intero = base pi\xc3\xb9 base",
            b"sia misura: Intero = base per base",
            1,
        ),
        sorgente_misura_dipendente.replace(
            b"sia misura: Intero = base pi\xc3\xb9 base",
            b"sia misura: Intero = base pi\xc3\xb9 1",
            1,
        ),
        sorgente_misura_dipendente.replace(
            b"sia misura: Intero = base pi\xc3\xb9 base",
            b"sia misura: Intero = 1",
            1,
        ),
        sorgente_misura_dipendente.replace(
            b"sia misura: Intero", b"sia base: Intero", 1
        ),
        sorgente_misura_dipendente.replace(
            b"sondaTipi(misura)", b"sondaTipi(base)", 1
        ),
        sorgente_misura_dipendente.replace(
            b"controllaSintassi(1", b"controllaSintassi(2", 1
        ),
        sorgente_misura_dipendente.replace(
            b"controllaTipi(2", b"controllaTipi(3", 1
        ),
        sorgente_misura_dipendente.replace(
            b"sia base: Intero = 1", b"sia base: Intero = 32768", 1
        ),
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print("FAIL: misura dipendente sorgente ostile accettata", file=sys.stderr)
            return 1
    riferimento_base_dipendente = t0z1_misura_dipendente.find(
        bytes((19, 1, 2, 0))
    )
    riferimento_misura_dipendente = t0z1_misura_dipendente.find(
        bytes((19, 1, 2, 1))
    )
    riferimento_primo_dipendente = t0z1_misura_dipendente.find(
        bytes((19, 4, 2, 2))
    )
    if min(
        riferimento_base_dipendente,
        riferimento_misura_dipendente,
        riferimento_primo_dipendente,
    ) < 0:
        print("FAIL: riferimenti T0Z1 dipendenti assenti", file=sys.stderr)
        return 1
    for posizione, valore in (
        (riferimento_base_dipendente + 3, 1),
        (riferimento_misura_dipendente + 3, 0),
        (riferimento_primo_dipendente + 3, 1),
    ):
        mutato = bytearray(t0z1_misura_dipendente)
        mutato[posizione] = valore
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "TalecRIG1OsservazioniFaseCalcolateRisultatiInoltratiDaT0Z",
                [list(mutato), len(mutato)],
            ) != []
        ):
            print("FAIL: dipendenza T0Z1 ostile accettata", file=sys.stderr)
            return 1
    for posizione, valore in (
        (istruzioni_dipendenti + 12, 1),
        (istruzioni_dipendenti + 41, 0),
    ):
        mutato = bytearray(rig1_misura_dipendente)
        mutato[posizione:posizione + 2] = valore.to_bytes(2, "little")
        if interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(mutato), len(mutato)],
        ) != 0:
            print("FAIL: riuso SSA dipendente ostile accettato", file=sys.stderr)
            return 1

    sorgente_misura_parametro = (
        SORGENTE_OSSERVAZIONI_MISURA_PARAMETRO_CHIAMANTE.read_bytes()
    )
    esito_misura_parametro = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_misura_parametro), len(sorgente_misura_parametro)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_misura_parametro]) != 0:
        print("FAIL: misura da parametro del chiamante rifiutata", file=sys.stderr)
        return 1
    t0z1_misura_parametro = bytes(
        interprete.call("DatiRisultatoF0", [esito_misura_parametro])
    )
    rig1_misura_parametro = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z1_misura_parametro), len(t0z1_misura_parametro)],
    ))
    talo_misura_parametro = bytes(interprete.call(
        "TalecRIG1Backend",
        [list(rig1_misura_parametro), len(rig1_misura_parametro)],
    ))
    sesto_t0_parametro = 10
    sesto_rig_parametro = 10
    for _ in range(5):
        sesto_t0_parametro += int.from_bytes(
            t0z1_misura_parametro[
                sesto_t0_parametro + 1:sesto_t0_parametro + 5
            ],
            "little",
        )
        sesto_rig_parametro += int.from_bytes(
            rig1_misura_parametro[
                sesto_rig_parametro + 1:sesto_rig_parametro + 5
            ],
            "little",
        )
    corpo_coordina = sesto_t0_parametro + 30
    istruzioni_coordina = sesto_rig_parametro + 39
    principale_t0_parametro = sesto_t0_parametro + 194
    principale_rig_parametro = sesto_rig_parametro + 114
    if (
        len(t0z1_misura_parametro) != 757
        or len(rig1_misura_parametro) != 888
        or len(talo_misura_parametro) != 1437
        or hashlib.sha256(t0z1_misura_parametro).hexdigest()
        != "58ecd20802299c55d563e1d016782ab717e78d6b46b72974765135960681894a"
        or hashlib.sha256(rig1_misura_parametro).hexdigest()
        != "8f2c60538a2d0b6cf6cf799dc9c2b5425f5946a02b2ffd389aa33cddf30e0780"
        or hashlib.sha256(talo_misura_parametro).hexdigest()
        != "775c58ce85f53f4e661a7baed02223f34664be33cdb7dabe4a77bfd8095686b6"
        or u16(t0z1_misura_parametro, 4) != 7
        or t0z1_misura_parametro[sesto_t0_parametro + 8:sesto_t0_parametro + 16]
        != b"coordina"
        or t0z1_misura_parametro[corpo_coordina:corpo_coordina + 12]
        != bytes((18, 1, 1, 0, 20, 0, 0, 0, 13, 1, 1, 2))
        or t0z1_misura_parametro[
            principale_t0_parametro + 8:principale_t0_parametro + 18
        ] != b"principale"
        or u16(rig1_misura_parametro, 4) != 7
        or rig1_misura_parametro[
            sesto_rig_parametro + 7:sesto_rig_parametro + 15
        ] != b"coordina"
        or rig1_misura_parametro[istruzioni_coordina] != 1
        or rig1_misura_parametro[istruzioni_coordina + 4] != 0
        or u16(rig1_misura_parametro, istruzioni_coordina + 9) != 0
        or u16(rig1_misura_parametro, istruzioni_coordina + 11) != 0
        or rig1_misura_parametro[
            principale_rig_parametro + 7:principale_rig_parametro + 17
        ] != b"principale"
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_misura_parametro), len(t0z1_misura_parametro)],
        ) != 1
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_misura_parametro), len(rig1_misura_parametro)],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_misura_parametro), len(rig1_misura_parametro)],
        ) != 1
    ):
        print("FAIL: misura parametrica T0Z1/RIG1/TALO non canonica", file=sys.stderr)
        return 1
    sorgente_misura_parametro_variante = sorgente_misura_parametro.replace(
        b"coordina(1)", b"coordina(3)", 1
    )
    esito_misura_parametro_variante = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [
            list(sorgente_misura_parametro_variante),
            len(sorgente_misura_parametro_variante),
        ],
    )
    t0z1_misura_parametro_variante = bytes(interprete.call(
        "DatiRisultatoF0", [esito_misura_parametro_variante]
    ))
    rig1_misura_parametro_variante = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [
            list(t0z1_misura_parametro_variante),
            len(t0z1_misura_parametro_variante),
        ],
    ))
    if (
        interprete.call(
            "ErroreRisultatoF0", [esito_misura_parametro_variante]
        ) != 0
        or t0z1_misura_parametro_variante == t0z1_misura_parametro
        or rig1_misura_parametro_variante == rig1_misura_parametro
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [
                list(t0z1_misura_parametro_variante),
                len(t0z1_misura_parametro_variante),
            ],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [
                list(rig1_misura_parametro_variante),
                len(rig1_misura_parametro_variante),
            ],
        ) != 1
    ):
        print("FAIL: variante della misura parametrica", file=sys.stderr)
        return 1
    for sorgente_ostile in (
        sorgente_misura_parametro.replace(
            b"funzione coordina", b"funzione coordinaAltro", 1
        ),
        sorgente_misura_parametro.replace(
            b"base: Intero", b"base: Logico", 1
        ),
        sorgente_misura_parametro.replace(
            b"sia misura: Intero = base pi\xc3\xb9 base",
            b"sia misura: Intero = base pi\xc3\xb9 1",
            1,
        ),
        sorgente_misura_parametro.replace(
            b"controllaSintassi(base", b"controllaSintassi(misura", 1
        ),
        sorgente_misura_parametro.replace(
            b"controllaTipi(misura", b"controllaTipi(base", 1
        ),
        sorgente_misura_parametro.replace(
            b"sondaTipi(misura)", b"sondaTipi(base)", 1
        ),
        sorgente_misura_parametro.replace(b"coordina(1)", b"coordina()", 1),
        sorgente_misura_parametro.replace(
            b"coordina(1)", b"coordina(32768)", 1
        ),
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print("FAIL: coordinatrice parametrica ostile accettata", file=sys.stderr)
            return 1
    riferimenti_parametro = []
    cerca_da = corpo_coordina
    while True:
        trovato = t0z1_misura_parametro.find(
            bytes((11, 1, 1, 0)), cerca_da, principale_t0_parametro
        )
        if trovato < 0:
            break
        riferimenti_parametro.append(trovato)
        cerca_da = trovato + 4
    riferimenti_misura = []
    cerca_da = corpo_coordina
    while True:
        trovato = t0z1_misura_parametro.find(
            bytes((19, 1, 2, 0)), cerca_da, principale_t0_parametro
        )
        if trovato < 0:
            break
        riferimenti_misura.append(trovato)
        cerca_da = trovato + 4
    if len(riferimenti_parametro) != 3 or len(riferimenti_misura) != 3:
        print("FAIL: riferimenti della coordinatrice non canonici", file=sys.stderr)
        return 1
    for posizione in (riferimenti_parametro[1] + 3, riferimenti_misura[0] + 3):
        mutato = bytearray(t0z1_misura_parametro)
        mutato[posizione] = 1
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "TalecRIG1OsservazioniFaseCalcolateRisultatiInoltratiDaT0Z",
                [list(mutato), len(mutato)],
            ) != []
        ):
            print("FAIL: coordinatrice T0Z1 ostile accettata", file=sys.stderr)
            return 1
    for posizione, valore in (
        (istruzioni_coordina + 4, 1),
        (istruzioni_coordina + 11, 1),
        (principale_rig_parametro + 50, 4),
    ):
        mutato = bytearray(rig1_misura_parametro)
        if posizione == principale_rig_parametro + 50:
            mutato[posizione:posizione + 2] = valore.to_bytes(2, "little")
        else:
            mutato[posizione] = valore
        if interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(mutato), len(mutato)],
        ) != 0:
            print("FAIL: coordinatrice RIG1 ostile accettata", file=sys.stderr)
            return 1

    sorgente_coordinatrice_nominale = (
        SORGENTE_OSSERVAZIONI_COORDINATRICE_NOMINALE.read_bytes()
    )
    esito_coordinatrice_nominale = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_coordinatrice_nominale), len(sorgente_coordinatrice_nominale)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_coordinatrice_nominale]) != 0:
        print("FAIL: nomi strutturali della coordinatrice rifiutati", file=sys.stderr)
        return 1
    t0z1_coordinatrice_nominale = bytes(interprete.call(
        "DatiRisultatoF0", [esito_coordinatrice_nominale]
    ))
    rig1_coordinatrice_nominale = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z1_coordinatrice_nominale), len(t0z1_coordinatrice_nominale)],
    ))
    talo_coordinatrice_nominale = bytes(interprete.call(
        "TalecRIG1Backend",
        [list(rig1_coordinatrice_nominale), len(rig1_coordinatrice_nominale)],
    ))
    sesto_t0_nominale = 10
    sesto_rig_nominale = 10
    for _ in range(5):
        sesto_t0_nominale += int.from_bytes(
            t0z1_coordinatrice_nominale[
                sesto_t0_nominale + 1:sesto_t0_nominale + 5
            ],
            "little",
        )
        sesto_rig_nominale += int.from_bytes(
            rig1_coordinatrice_nominale[
                sesto_rig_nominale + 1:sesto_rig_nominale + 5
            ],
            "little",
        )
    principale_t0_nominale = sesto_t0_nominale + int.from_bytes(
        t0z1_coordinatrice_nominale[
            sesto_t0_nominale + 1:sesto_t0_nominale + 5
        ],
        "little",
    )
    principale_rig_nominale = sesto_rig_nominale + int.from_bytes(
        rig1_coordinatrice_nominale[
            sesto_rig_nominale + 1:sesto_rig_nominale + 5
        ],
        "little",
    )
    if (
        len(t0z1_coordinatrice_nominale) != 769
        or len(rig1_coordinatrice_nominale) != 892
        or len(talo_coordinatrice_nominale) != 1441
        or hashlib.sha256(t0z1_coordinatrice_nominale).hexdigest()
        != "a7b57e8575b47edb41958ff313205b0ec4fc6f9b870e9574d3d9e0be8950af2b"
        or hashlib.sha256(rig1_coordinatrice_nominale).hexdigest()
        != "8fb08007a5cff76cad93cefc2937c2cbe3cb4bc7a6eb567a39c5472f7c6bca58"
        or hashlib.sha256(talo_coordinatrice_nominale).hexdigest()
        != "7bcea935fd1ec887a7414212edfdc799163383154b90b18ae9c1594531c05253"
        or t0z1_coordinatrice_nominale[
            sesto_t0_nominale + 8:sesto_t0_nominale + 20
        ] != b"coordinaFasi"
        or t0z1_coordinatrice_nominale[
            sesto_t0_nominale + 23:sesto_t0_nominale + 35
        ] != b"ingressoFase"
        or t0z1_coordinatrice_nominale[
            principale_t0_nominale + 8:principale_t0_nominale + 18
        ] != b"principale"
        or rig1_coordinatrice_nominale[
            sesto_rig_nominale + 7:sesto_rig_nominale + 19
        ] != b"coordinaFasi"
        or rig1_coordinatrice_nominale[
            principale_rig_nominale + 7:principale_rig_nominale + 17
        ] != b"principale"
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_coordinatrice_nominale), len(t0z1_coordinatrice_nominale)],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_coordinatrice_nominale), len(rig1_coordinatrice_nominale)],
        ) != 1
    ):
        print("FAIL: coordinatrice nominale T0Z1/RIG1/TALO non canonica", file=sys.stderr)
        return 1
    t0z1_nome_vuoto = bytearray(t0z1_coordinatrice_nominale)
    t0z1_nome_vuoto[sesto_t0_nominale + 6:sesto_t0_nominale + 8] = b"\0\0"
    rig1_nome_vuoto = bytearray(rig1_coordinatrice_nominale)
    rig1_nome_vuoto[sesto_rig_nominale + 5:sesto_rig_nominale + 7] = b"\0\0"
    if (
        interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_nome_vuoto), len(t0z1_nome_vuoto)],
        ) != 0
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_nome_vuoto), len(rig1_nome_vuoto)],
        ) != 0
    ):
        print("FAIL: nome strutturale vuoto accettato", file=sys.stderr)
        return 1
    for sorgente_ostile in (
        sorgente_coordinatrice_nominale.replace(
            b"coordinaFasi", b"sondaSintassi"
        ),
        sorgente_coordinatrice_nominale.replace(
            b"ingressoFase", b"dimensione"
        ),
        sorgente_coordinatrice_nominale.replace(
            b"esitoSintassi", b"esitoTipi"
        ),
        sorgente_coordinatrice_nominale.replace(
            b"restituisce coordinaFasi(1)", b"restituisce coordina(1)", 1
        ),
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print("FAIL: nome strutturale ostile accettato", file=sys.stderr)
            return 1

    sorgente_coordinatrice_diretta = (
        SORGENTE_OSSERVAZIONI_COORDINATRICE_DIRETTA.read_bytes()
    )
    esito_coordinatrice_diretta = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_coordinatrice_diretta), len(sorgente_coordinatrice_diretta)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_coordinatrice_diretta]) != 0:
        print("FAIL: sequenza locale vuota della coordinatrice rifiutata", file=sys.stderr)
        return 1
    t0z1_coordinatrice_diretta = bytes(interprete.call(
        "DatiRisultatoF0", [esito_coordinatrice_diretta]
    ))
    rig1_coordinatrice_diretta = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z1_coordinatrice_diretta), len(t0z1_coordinatrice_diretta)],
    ))
    talo_coordinatrice_diretta = bytes(interprete.call(
        "TalecRIG1Backend",
        [list(rig1_coordinatrice_diretta), len(rig1_coordinatrice_diretta)],
    ))
    sesto_t0_diretto = 10
    sesto_rig_diretto = 10
    for _ in range(5):
        sesto_t0_diretto += int.from_bytes(
            t0z1_coordinatrice_diretta[
                sesto_t0_diretto + 1:sesto_t0_diretto + 5
            ],
            "little",
        )
        sesto_rig_diretto += int.from_bytes(
            rig1_coordinatrice_diretta[
                sesto_rig_diretto + 1:sesto_rig_diretto + 5
            ],
            "little",
        )
    nome_coordinatrice_n = u16(t0z1_coordinatrice_diretta, sesto_t0_diretto + 6)
    nome_parametro_l = sesto_t0_diretto + 9 + nome_coordinatrice_n
    nome_parametro_n = u16(t0z1_coordinatrice_diretta, nome_parametro_l)
    corpo_n_l = nome_parametro_l + 5 + nome_parametro_n
    corpo_diretto = corpo_n_l + 4
    secondo_legame_diretto = corpo_diretto + 49
    nome_rig_n = u16(rig1_coordinatrice_diretta, sesto_rig_diretto + 5)
    blocco_rig_diretto = sesto_rig_diretto + 14 + nome_rig_n
    istruzioni_rig_dirette = blocco_rig_diretto + 17
    principale_rig_diretto = sesto_rig_diretto + int.from_bytes(
        rig1_coordinatrice_diretta[
            sesto_rig_diretto + 1:sesto_rig_diretto + 5
        ],
        "little",
    )
    if (
        len(t0z1_coordinatrice_diretta) != 740
        or len(rig1_coordinatrice_diretta) != 887
        or len(talo_coordinatrice_diretta) != 1428
        or hashlib.sha256(t0z1_coordinatrice_diretta).hexdigest()
        != "22094213e50ba813e750a2bc13fed685748b700bb282fd074754f64c6b4cf7d2"
        or hashlib.sha256(rig1_coordinatrice_diretta).hexdigest()
        != "83d06ade2082f19602ab11247959353386d19e4763ca665aaf7a8fad402d710e"
        or hashlib.sha256(talo_coordinatrice_diretta).hexdigest()
        != "f3ffaf54d84c16b929d5f4b0602affa352b4feacdf72d07b539e2d0c9d027758"
        or t0z1_coordinatrice_diretta[
            sesto_t0_diretto + 8:sesto_t0_diretto + 23
        ] != b"coordinaDiretta"
        or int.from_bytes(
            t0z1_coordinatrice_diretta[corpo_n_l:corpo_n_l + 4], "little"
        ) != 132
        or t0z1_coordinatrice_diretta[corpo_diretto:corpo_diretto + 4]
        != bytes((18, 1, 4, 0))
        or t0z1_coordinatrice_diretta[
            secondo_legame_diretto:secondo_legame_diretto + 4
        ] != bytes((18, 1, 4, 1))
        or u16(rig1_coordinatrice_diretta, blocco_rig_diretto + 15) != 8
        or rig1_coordinatrice_diretta[istruzioni_rig_dirette] != 1
        or rig1_coordinatrice_diretta[istruzioni_rig_dirette + 5] != 6
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_coordinatrice_diretta), len(t0z1_coordinatrice_diretta)],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_coordinatrice_diretta), len(rig1_coordinatrice_diretta)],
        ) != 1
    ):
        print("FAIL: sequenza locale parametrica T0Z1/RIG1/TALO non canonica", file=sys.stderr)
        return 1
    for etichetta, sorgente_ostile in (
        (
            "nome-futuro",
            sorgente_coordinatrice_diretta.replace(
                b"sondaSintassi(ingressoFase)", b"sondaSintassi(esitoTipi)", 1
            ),
        ),
        (
            "duplicato",
            sorgente_coordinatrice_diretta.replace(
                b"esitoSintassi", b"esitoTipi"
            ),
        ),
        (
            "nome-libero",
            sorgente_coordinatrice_diretta.replace(
                b"sondaTipi(ingressoFase)", b"sondaTipi(dimensione)", 1
            ),
        ),
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print(
                f"FAIL: coordinatrice diretta ostile {etichetta} accettata",
                file=sys.stderr,
            )
            return 1
    for posizione, valore in (
        (corpo_diretto + 3, 1),
        (secondo_legame_diretto + 3, 2),
    ):
        mutato = bytearray(t0z1_coordinatrice_diretta)
        mutato[posizione] = valore
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "TalecRIG1OsservazioniFaseCalcolateRisultatiInoltratiDaT0Z",
                [list(mutato), len(mutato)],
            ) != []
        ):
            print("FAIL: indice diretto T0Z1 ostile accettato", file=sys.stderr)
            return 1
    for posizione, valore in (
        (istruzioni_rig_dirette + 5, 3),
        (principale_rig_diretto + 50, 4),
    ):
        mutato = bytearray(rig1_coordinatrice_diretta)
        if posizione == principale_rig_diretto + 50:
            mutato[posizione:posizione + 2] = valore.to_bytes(2, "little")
        else:
            mutato[posizione] = valore
        if interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(mutato), len(mutato)],
        ) != 0:
            print("FAIL: sequenza diretta RIG1 ostile accettata", file=sys.stderr)
            return 1

    sorgente_ingresso_strutturato = (
        SORGENTE_OSSERVAZIONI_COORDINATRICE_INGRESSO_STRUTTURATO.read_bytes()
    )
    esito_ingresso_strutturato = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_ingresso_strutturato), len(sorgente_ingresso_strutturato)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_ingresso_strutturato]) != 0:
        print("FAIL: ingresso strutturato della coordinatrice rifiutato", file=sys.stderr)
        return 1
    t0z1_ingresso_strutturato = bytes(interprete.call(
        "DatiRisultatoF0", [esito_ingresso_strutturato]
    ))
    rig1_ingresso_strutturato = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z1_ingresso_strutturato), len(t0z1_ingresso_strutturato)],
    ))
    talo_ingresso_strutturato = bytes(interprete.call(
        "TalecRIG1Backend",
        [list(rig1_ingresso_strutturato), len(rig1_ingresso_strutturato)],
    ))
    sesto_t0_strutturato = 10
    sesto_rig_strutturato = 10
    for _ in range(5):
        sesto_t0_strutturato += int.from_bytes(
            t0z1_ingresso_strutturato[
                sesto_t0_strutturato + 1:sesto_t0_strutturato + 5
            ], "little",
        )
        sesto_rig_strutturato += int.from_bytes(
            rig1_ingresso_strutturato[
                sesto_rig_strutturato + 1:sesto_rig_strutturato + 5
            ], "little",
        )
    principale_t0_strutturato = sesto_t0_strutturato + int.from_bytes(
        t0z1_ingresso_strutturato[
            sesto_t0_strutturato + 1:sesto_t0_strutturato + 5
        ], "little",
    )
    argomento_t0_strutturato = principale_t0_strutturato + 37
    principale_rig_strutturato = sesto_rig_strutturato + int.from_bytes(
        rig1_ingresso_strutturato[
            sesto_rig_strutturato + 1:sesto_rig_strutturato + 5
        ], "little",
    )
    istruzioni_rig_strutturate = principale_rig_strutturato + 40
    if (
        len(t0z1_ingresso_strutturato) != 768
        or len(rig1_ingresso_strutturato) != 909
        or len(talo_ingresso_strutturato) != 1484
        or hashlib.sha256(t0z1_ingresso_strutturato).hexdigest()
        != "e586aba8b6c292b1ca9cd3b4dbe2599656ab81d1c70dc68d6dfb52aa309bfcbf"
        or hashlib.sha256(rig1_ingresso_strutturato).hexdigest()
        != "89c5267817ab72bfe484cf1a4943f3f2ef1dde030d28986c662658feb5f09a78"
        or hashlib.sha256(talo_ingresso_strutturato).hexdigest()
        != "f186a4f3c83b10b46cbd2fc1aaaf2970f86559e8a0d6a8beae4818d8a5b7ab01"
        or t0z1_ingresso_strutturato[
            argomento_t0_strutturato:argomento_t0_strutturato + 2
        ] != bytes((23, 1))
        or t0z1_ingresso_strutturato[
            argomento_t0_strutturato + 6:argomento_t0_strutturato + 8
        ] != bytes((22, 5))
        or u16(t0z1_ingresso_strutturato, argomento_t0_strutturato + 22) != 0
        or rig1_ingresso_strutturato[istruzioni_rig_strutturate] != 21
        or rig1_ingresso_strutturato[istruzioni_rig_strutturate + 12] != 2
        or rig1_ingresso_strutturato[istruzioni_rig_strutturate + 18] != 22
        or rig1_ingresso_strutturato[istruzioni_rig_strutturate + 28] != 6
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_ingresso_strutturato), len(t0z1_ingresso_strutturato)],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_ingresso_strutturato), len(rig1_ingresso_strutturato)],
        ) != 1
    ):
        print("FAIL: ingresso strutturato T0Z1/RIG1/TALO non canonico", file=sys.stderr)
        return 1
    for sorgente_ostile in (
        sorgente_ingresso_strutturato.replace(
            b"sequenza(1, 2)", b"sequenza()", 1
        ),
        sorgente_ingresso_strutturato.replace(
            b"sequenza(1, 2)", b"sequenza(1, 2, 3, 4)", 1
        ),
        sorgente_ingresso_strutturato.replace(
            b"sequenza(1, 2)", b"sequenza(256, 2)", 1
        ),
        sorgente_ingresso_strutturato.replace(
            b"sequenza(1, 2), 0, 0", b"sequenza(1, 2), 0, 32768", 1
        ),
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print("FAIL: ingresso strutturato sorgente ostile accettato", file=sys.stderr)
            return 1
    for posizione, valore in (
        (argomento_t0_strutturato, 22),
        (argomento_t0_strutturato + 14, 1),
        (argomento_t0_strutturato + 20, 11),
    ):
        mutato = bytearray(t0z1_ingresso_strutturato)
        mutato[posizione] = valore
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "TalecRIG1OsservazioniFaseCalcolateRisultatiInoltratiDaT0Z",
                [list(mutato), len(mutato)],
            ) != []
        ):
            print("FAIL: ingresso strutturato T0Z1 ostile accettato", file=sys.stderr)
            return 1
    for posizione, valore in (
        (istruzioni_rig_strutturate, 20),
        (istruzioni_rig_strutturate + 10, 1),
        (istruzioni_rig_strutturate + 18, 21),
    ):
        mutato = bytearray(rig1_ingresso_strutturato)
        mutato[posizione] = valore
        if interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(mutato), len(mutato)],
        ) != 0:
            print("FAIL: ingresso strutturato RIG1 ostile accettato", file=sys.stderr)
            return 1

    sorgente_ingresso_prodotto = (
        SORGENTE_OSSERVAZIONI_COORDINATRICE_INGRESSO_PRODOTTO.read_bytes()
    )
    esito_ingresso_prodotto = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_ingresso_prodotto), len(sorgente_ingresso_prodotto)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_ingresso_prodotto]) != 0:
        print("FAIL: ingresso prodotto da una fase rifiutato", file=sys.stderr)
        return 1
    t0z1_ingresso_prodotto = bytes(interprete.call(
        "DatiRisultatoF0", [esito_ingresso_prodotto]
    ))
    rig1_ingresso_prodotto = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z1_ingresso_prodotto), len(t0z1_ingresso_prodotto)],
    ))
    talo_ingresso_prodotto = bytes(interprete.call(
        "TalecRIG1Backend",
        [list(rig1_ingresso_prodotto), len(rig1_ingresso_prodotto)],
    ))
    sesto_t0_prodotto = 10
    sesto_rig_prodotto = 10
    for _ in range(5):
        sesto_t0_prodotto += int.from_bytes(
            t0z1_ingresso_prodotto[sesto_t0_prodotto + 1:sesto_t0_prodotto + 5],
            "little",
        )
        sesto_rig_prodotto += int.from_bytes(
            rig1_ingresso_prodotto[sesto_rig_prodotto + 1:sesto_rig_prodotto + 5],
            "little",
        )
    principale_t0_prodotto = sesto_t0_prodotto + int.from_bytes(
        t0z1_ingresso_prodotto[sesto_t0_prodotto + 1:sesto_t0_prodotto + 5],
        "little",
    )
    argomento_t0_prodotto = principale_t0_prodotto + 37
    nodo_t0_prodotto = argomento_t0_prodotto + 12
    principale_rig_prodotto = sesto_rig_prodotto + int.from_bytes(
        rig1_ingresso_prodotto[sesto_rig_prodotto + 1:sesto_rig_prodotto + 5],
        "little",
    )
    istruzioni_rig_prodotte = principale_rig_prodotto + 40
    if (
        len(t0z1_ingresso_prodotto) != 780
        or len(rig1_ingresso_prodotto) != 918
        or len(talo_ingresso_prodotto) != 1500
        or hashlib.sha256(t0z1_ingresso_prodotto).hexdigest()
        != "230c6bc92283c3d13f1470bad6554b80ad630afd13372fd184403019f0481a56"
        or hashlib.sha256(rig1_ingresso_prodotto).hexdigest()
        != "6f67e403f101705c3e1a610fcdf33cc07f8fbc1f542890ade8c8011b45d0b3e6"
        or hashlib.sha256(talo_ingresso_prodotto).hexdigest()
        != "c510feac22342be40cdb5acf501a696655a00fc4dd1a76398ad90cb96a68de40"
        or t0z1_ingresso_prodotto[
            argomento_t0_prodotto:argomento_t0_prodotto + 2
        ] != bytes((12, 1))
        or u16(t0z1_ingresso_prodotto, argomento_t0_prodotto + 2) != 1
        or int.from_bytes(
            t0z1_ingresso_prodotto[
                argomento_t0_prodotto + 8:argomento_t0_prodotto + 12
            ],
            "little",
        ) != 32
        or t0z1_ingresso_prodotto[nodo_t0_prodotto:nodo_t0_prodotto + 2]
        != bytes((23, 1))
        or rig1_ingresso_prodotto[istruzioni_rig_prodotte + 28] != 6
        or u16(rig1_ingresso_prodotto, istruzioni_rig_prodotte + 32) != 1
        or u16(rig1_ingresso_prodotto, istruzioni_rig_prodotte + 35) != 2
        or rig1_ingresso_prodotto[istruzioni_rig_prodotte + 37] != 6
        or u16(rig1_ingresso_prodotto, istruzioni_rig_prodotte + 44) != 3
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_ingresso_prodotto), len(t0z1_ingresso_prodotto)],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_ingresso_prodotto), len(rig1_ingresso_prodotto)],
        ) != 1
    ):
        print("FAIL: ingresso prodotto T0Z1/RIG1/TALO non canonico", file=sys.stderr)
        return 1
    for sorgente_ostile in (
        sorgente_ingresso_prodotto.replace(
            b"sondaTipi(elemento", b"controllaTipi(elemento", 1
        ),
        sorgente_ingresso_prodotto.replace(
            b"sondaTipi(elemento", b"sondaTipi(sondaTipi(elemento", 1
        ),
        sorgente_ingresso_prodotto.replace(
            b"sondaTipi(elemento(sequenza(1, 2), 0, 0))", b"sondaTipi(1)", 1
        ),
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print("FAIL: ingresso prodotto sorgente ostile accettato", file=sys.stderr)
            return 1
    for posizione, valore in (
        (argomento_t0_prodotto + 2, 2),
        (argomento_t0_prodotto + 8, 31),
        (nodo_t0_prodotto, 22),
    ):
        mutato = bytearray(t0z1_ingresso_prodotto)
        mutato[posizione] = valore
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "TalecRIG1OsservazioniFaseCalcolateRisultatiInoltratiDaT0Z",
                [list(mutato), len(mutato)],
            ) != []
        ):
            print("FAIL: ingresso prodotto T0Z1 ostile accettato", file=sys.stderr)
            return 1
    for posizione, valore in (
        (istruzioni_rig_prodotte + 28, 5),
        (istruzioni_rig_prodotte + 32, 2),
        (istruzioni_rig_prodotte + 35, 1),
        (istruzioni_rig_prodotte + 44, 2),
    ):
        mutato = bytearray(rig1_ingresso_prodotto)
        mutato[posizione] = valore
        if interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(mutato), len(mutato)],
        ) != 0:
            print("FAIL: ingresso prodotto RIG1 ostile accettato", file=sys.stderr)
            return 1

    sorgente_fase_nominale = (
        SORGENTE_OSSERVAZIONI_COORDINATRICE_SELEZIONE_NOMINALE.read_bytes()
    )
    esito_fase_nominale = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_fase_nominale), len(sorgente_fase_nominale)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_fase_nominale]) != 0:
        print("FAIL: selezione nominale della fase rifiutata", file=sys.stderr)
        return 1
    t0z1_fase_nominale = bytes(interprete.call(
        "DatiRisultatoF0", [esito_fase_nominale]
    ))
    rig1_fase_nominale = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z1_fase_nominale), len(t0z1_fase_nominale)],
    ))
    talo_fase_nominale = bytes(interprete.call(
        "TalecRIG1Backend",
        [list(rig1_fase_nominale), len(rig1_fase_nominale)],
    ))
    sesto_t0_nominale = 10
    sesto_rig_nominale = 10
    for _ in range(5):
        sesto_t0_nominale += int.from_bytes(
            t0z1_fase_nominale[sesto_t0_nominale + 1:sesto_t0_nominale + 5],
            "little",
        )
        sesto_rig_nominale += int.from_bytes(
            rig1_fase_nominale[sesto_rig_nominale + 1:sesto_rig_nominale + 5],
            "little",
        )
    principale_t0_nominale = sesto_t0_nominale + int.from_bytes(
        t0z1_fase_nominale[sesto_t0_nominale + 1:sesto_t0_nominale + 5],
        "little",
    )
    argomento_t0_nominale = principale_t0_nominale + 37
    principale_rig_nominale = sesto_rig_nominale + int.from_bytes(
        rig1_fase_nominale[sesto_rig_nominale + 1:sesto_rig_nominale + 5],
        "little",
    )
    istruzioni_rig_nominali = principale_rig_nominale + 40
    if (
        len(t0z1_fase_nominale) != 780
        or len(rig1_fase_nominale) != 918
        or len(talo_fase_nominale) != 1500
        or hashlib.sha256(t0z1_fase_nominale).hexdigest()
        != "5eaf3d06df1e766336acf67959ffb071abf1a4504da8c116e23a0aa49f104bbe"
        or hashlib.sha256(rig1_fase_nominale).hexdigest()
        != "06973a5b46ddaa071c3d1f29792951bda63eed56760d18323c3b83ba08297527"
        or hashlib.sha256(talo_fase_nominale).hexdigest()
        != "b9160598e553709a73c8336bd58986796a6c3f9a2fccdac467a93715040cb4f8"
        or u16(t0z1_fase_nominale, argomento_t0_nominale + 2) != 0
        or u16(rig1_fase_nominale, istruzioni_rig_nominali + 32) != 0
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_fase_nominale), len(t0z1_fase_nominale)],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_fase_nominale), len(rig1_fase_nominale)],
        ) != 1
    ):
        print("FAIL: selezione nominale T0Z1/RIG1/TALO non canonica", file=sys.stderr)
        return 1
    for sorgente_ostile in (
        sorgente_fase_nominale.replace(
            b"sondaSintassi(elemento", b"controllaSintassi(elemento", 1
        ),
        sorgente_fase_nominale.replace(
            b"sondaSintassi(elemento", b"sondaSintassi(sondaTipi(elemento", 1
        ),
        sorgente_fase_nominale.replace(
            b"sondaSintassi(elemento(sequenza(1, 2), 0, 0))",
            b"sondaSintassi(1)",
            1,
        ),
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print("FAIL: selezione nominale sorgente ostile accettata", file=sys.stderr)
            return 1
    for documento, posizione, messaggio in (
        (t0z1_fase_nominale, argomento_t0_nominale + 2, "T0Z1"),
        (rig1_fase_nominale, istruzioni_rig_nominali + 32, "RIG1"),
    ):
        mutato = bytearray(documento)
        mutato[posizione] = 2
        valido = interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0"
            if messaggio == "T0Z1"
            else "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(mutato), len(mutato)],
        )
        if valido != 0:
            print(f"FAIL: indice fase {messaggio} ostile accettato", file=sys.stderr)
            return 1

    sorgente_fase_distinta = SORGENTE_OSSERVAZIONI_FASE_PRODUTTRICE_DISTINTA.read_bytes()
    esito_fase_distinta = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_fase_distinta), len(sorgente_fase_distinta)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_fase_distinta]) != 0:
        print("FAIL: procedura produttrice di fase distinta rifiutata", file=sys.stderr)
        return 1
    t0z1_fase_distinta = bytes(interprete.call(
        "DatiRisultatoF0", [esito_fase_distinta]
    ))
    rig1_fase_distinta = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z1_fase_distinta), len(t0z1_fase_distinta)],
    ))
    talo_fase_distinta = bytes(interprete.call(
        "TalecRIG1Backend",
        [list(rig1_fase_distinta), len(rig1_fase_distinta)],
    ))
    fase_t0_distinta = 10
    fase_rig_distinta = 10
    for _ in range(5):
        fase_t0_distinta += int.from_bytes(
            t0z1_fase_distinta[fase_t0_distinta + 1:fase_t0_distinta + 5],
            "little",
        )
        fase_rig_distinta += int.from_bytes(
            rig1_fase_distinta[fase_rig_distinta + 1:fase_rig_distinta + 5],
            "little",
        )
    nome_fase_t0_n = u16(t0z1_fase_distinta, fase_t0_distinta + 6)
    firma_fase_t0 = fase_t0_distinta + 8 + nome_fase_t0_n
    nome_fase_rig_n = u16(rig1_fase_distinta, fase_rig_distinta + 5)
    firma_fase_rig = fase_rig_distinta + 7 + nome_fase_rig_n
    coordinatrice_t0_distinta = fase_t0_distinta + int.from_bytes(
        t0z1_fase_distinta[fase_t0_distinta + 1:fase_t0_distinta + 5],
        "little",
    )
    coordinatrice_rig_distinta = fase_rig_distinta + int.from_bytes(
        rig1_fase_distinta[fase_rig_distinta + 1:fase_rig_distinta + 5],
        "little",
    )
    principale_t0_distinta = coordinatrice_t0_distinta + int.from_bytes(
        t0z1_fase_distinta[
            coordinatrice_t0_distinta + 1:coordinatrice_t0_distinta + 5
        ],
        "little",
    )
    principale_rig_distinta = coordinatrice_rig_distinta + int.from_bytes(
        rig1_fase_distinta[
            coordinatrice_rig_distinta + 1:coordinatrice_rig_distinta + 5
        ],
        "little",
    )
    argomento_t0_distinto = principale_t0_distinta + 37
    istruzioni_rig_distinte = principale_rig_distinta + 40
    if (
        len(t0z1_fase_distinta) != 837
        or len(rig1_fase_distinta) != 982
        or len(talo_fase_distinta) != 1608
        or hashlib.sha256(t0z1_fase_distinta).hexdigest()
        != "d9c56750a5c8e62118a36f1944adb903e993e6d51d65618eac3bdc401dc89e22"
        or hashlib.sha256(rig1_fase_distinta).hexdigest()
        != "c2813b07e6cf4b41c6125119708753840411a2f34cc799056eef85b0fd1e6772"
        or hashlib.sha256(talo_fase_distinta).hexdigest()
        != "fed7c1cbf75c5d8c58e689ec5a582fd5768122293db3a5ba01d2066c5f2e4d6c"
        or u16(t0z1_fase_distinta, 4) != 8
        or t0z1_fase_distinta[
            fase_t0_distinta + 8:fase_t0_distinta + 8 + nome_fase_t0_n
        ] != b"preparaFase"
        or t0z1_fase_distinta[firma_fase_t0] != 1
        or u16(t0z1_fase_distinta, argomento_t0_distinto + 2) != 5
        or u16(t0z1_fase_distinta, principale_t0_distinta + 27) != 6
        or u16(rig1_fase_distinta, 4) != 8
        or rig1_fase_distinta[
            fase_rig_distinta + 7:fase_rig_distinta + 7 + nome_fase_rig_n
        ] != b"preparaFase"
        or rig1_fase_distinta[firma_fase_rig + 1] != 1
        or u16(rig1_fase_distinta, istruzioni_rig_distinte + 32) != 5
        or u16(rig1_fase_distinta, istruzioni_rig_distinte + 41) != 6
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_fase_distinta), len(t0z1_fase_distinta)],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_fase_distinta), len(rig1_fase_distinta)],
        ) != 1
    ):
        print("FAIL: fase distinta T0Z1/RIG1/TALO non canonica", file=sys.stderr)
        return 1
    for sorgente_ostile in (
        sorgente_fase_distinta.replace(
            b"funzione preparaFase", b"funzione sondaTipi", 1
        ),
        sorgente_fase_distinta.replace(
            b"preparaFase(semeFase: Intero)", b"preparaFase()", 1
        ),
        sorgente_fase_distinta.replace(
            b"coordinaDiretta(preparaFase(elemento(sequenza(1, 2), 0, 0)))",
            b"coordinaDiretta(elemento(sequenza(1, 2), 0, 0))",
            1,
        ),
        sorgente_fase_distinta.replace(
            b"coordinaDiretta(preparaFase(elemento(sequenza(1, 2), 0, 0)))",
            b"coordinaDiretta(sondaTipi(elemento(sequenza(1, 2), 0, 0)))",
            1,
        ),
        sorgente_fase_distinta.replace(
            "semeFase più 6".encode(), "semeFase uguale 6".encode(), 1
        ),
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print("FAIL: fase distinta sorgente ostile accettata", file=sys.stderr)
            return 1
    for posizione, valore in (
        (4, 7),
        (firma_fase_t0, 0),
        (argomento_t0_distinto + 2, 1),
        (principale_t0_distinta + 27, 5),
    ):
        mutato = bytearray(t0z1_fase_distinta)
        mutato[posizione] = valore
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "TalecRIG1OsservazioniFaseCalcolateRisultatiInoltratiDaT0Z",
                [list(mutato), len(mutato)],
            ) != []
        ):
            print("FAIL: fase distinta T0Z1 ostile accettata", file=sys.stderr)
            return 1
    for posizione, valore in (
        (4, 7),
        (firma_fase_rig + 1, 0),
        (istruzioni_rig_distinte + 32, 1),
        (istruzioni_rig_distinte + 41, 5),
    ):
        mutato = bytearray(rig1_fase_distinta)
        mutato[posizione] = valore
        if interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(mutato), len(mutato)],
        ) != 0:
            print("FAIL: fase distinta RIG1 ostile accettata", file=sys.stderr)
            return 1

    sorgente_fase_strutturata = SORGENTE_OSSERVAZIONI_FASE_USCITA_STRUTTURATA.read_bytes()
    esito_fase_strutturata = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_fase_strutturata), len(sorgente_fase_strutturata)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_fase_strutturata]) != 0:
        print("FAIL: uscita strutturata della fase rifiutata", file=sys.stderr)
        return 1
    t0z1_fase_strutturata = bytes(
        interprete.call("DatiRisultatoF0", [esito_fase_strutturata])
    )
    rig1_fase_strutturata = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z1_fase_strutturata), len(t0z1_fase_strutturata)],
    ))
    talo_fase_strutturata = bytes(interprete.call(
        "TalecRIG1Backend",
        [list(rig1_fase_strutturata), len(rig1_fase_strutturata)],
    ))
    fase_t0_strutturata = 10
    fase_rig_strutturata = 10
    for _ in range(5):
        fase_t0_strutturata += int.from_bytes(
            t0z1_fase_strutturata[fase_t0_strutturata + 1:fase_t0_strutturata + 5],
            "little",
        )
        fase_rig_strutturata += int.from_bytes(
            rig1_fase_strutturata[fase_rig_strutturata + 1:fase_rig_strutturata + 5],
            "little",
        )
    nome_fase_t0_strutturata_n = u16(t0z1_fase_strutturata, fase_t0_strutturata + 6)
    firma_fase_t0_strutturata = fase_t0_strutturata + 8 + nome_fase_t0_strutturata_n
    coordinatrice_t0_strutturata = fase_t0_strutturata + int.from_bytes(
        t0z1_fase_strutturata[fase_t0_strutturata + 1:fase_t0_strutturata + 5],
        "little",
    )
    nome_coordinatrice_t0_strutturata_n = u16(
        t0z1_fase_strutturata, coordinatrice_t0_strutturata + 6
    )
    firma_coordinatrice_t0_strutturata = (
        coordinatrice_t0_strutturata + 8 + nome_coordinatrice_t0_strutturata_n
    )
    nome_fase_rig_strutturata_n = u16(rig1_fase_strutturata, fase_rig_strutturata + 5)
    firma_fase_rig_strutturata = fase_rig_strutturata + 7 + nome_fase_rig_strutturata_n
    blocco_fase_rig_strutturata = firma_fase_rig_strutturata + 7
    istruzioni_fase_rig_strutturata = blocco_fase_rig_strutturata + 17
    coordinatrice_rig_strutturata = fase_rig_strutturata + int.from_bytes(
        rig1_fase_strutturata[fase_rig_strutturata + 1:fase_rig_strutturata + 5],
        "little",
    )
    nome_coordinatrice_rig_strutturata_n = u16(
        rig1_fase_strutturata, coordinatrice_rig_strutturata + 5
    )
    firma_coordinatrice_rig_strutturata = (
        coordinatrice_rig_strutturata + 7 + nome_coordinatrice_rig_strutturata_n
    )
    istruzioni_coordinatrice_rig_strutturata = (
        firma_coordinatrice_rig_strutturata + 7 + 17
    )
    if (
        len(t0z1_fase_strutturata) != 894
        or len(rig1_fase_strutturata) != 1001
        or len(talo_fase_strutturata) != 1636
        or hashlib.sha256(t0z1_fase_strutturata).hexdigest()
        != "679d185f236c4d4b13a8ae2fda82d3039fa2ce7c687b6ed4d32485258126f8e8"
        or hashlib.sha256(rig1_fase_strutturata).hexdigest()
        != "20b20eb28777efb22d20a927e157324706440a2ddbc1d146f98b09351df73fbe"
        or hashlib.sha256(talo_fase_strutturata).hexdigest()
        != "e5c0980eee0ee2029cd33220e61b01431db76caa9ea550c7dfa26d0d223b3b6c"
        or t0z1_fase_strutturata[firma_fase_t0_strutturata + 12] != 3
        or t0z1_fase_strutturata[firma_coordinatrice_t0_strutturata + 15] != 3
        or rig1_fase_strutturata[firma_fase_rig_strutturata + 3] != 3
        or rig1_fase_strutturata[istruzioni_fase_rig_strutturata + 19] != 13
        or rig1_fase_strutturata[firma_coordinatrice_rig_strutturata + 2] != 3
        or rig1_fase_strutturata[istruzioni_coordinatrice_rig_strutturata + 5] != 14
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_fase_strutturata), len(t0z1_fase_strutturata)],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_fase_strutturata), len(rig1_fase_strutturata)],
        ) != 1
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_fase_strutturata), len(rig1_fase_strutturata)],
        ) != 1
    ):
        print("FAIL: uscita strutturata T0Z1/RIG1/TALO non canonica", file=sys.stderr)
        return 1
    for sorgente_ostile in (
        sorgente_fase_strutturata.replace(
            b"funzione preparaFase(semeFase: Intero) restituisce Vettore.",
            b"funzione preparaFase(semeFase: Intero) restituisce Intero.", 1,
        ),
        sorgente_fase_strutturata.replace(
            b"restituisce vettore(semeFase, semeFase pi\xc3\xb9 6).",
            b"restituisce semeFase pi\xc3\xb9 6.", 1,
        ),
        sorgente_fase_strutturata.replace(
            b"vettore(semeFase, semeFase pi\xc3\xb9 6)",
            b"vettore(1, semeFase pi\xc3\xb9 6)", 1,
        ),
        sorgente_fase_strutturata.replace(
            b"vettore(semeFase, semeFase pi\xc3\xb9 6)",
            b"vettore(semeFase, semeFase pi\xc3\xb9 6, semeFase)", 1,
        ),
        sorgente_fase_strutturata.replace(
            b"coordinaStrutturata(ingressoFase: Vettore)",
            b"coordinaStrutturata(ingressoFase: Intero)", 1,
        ),
        sorgente_fase_strutturata.replace(
            b"elemento(ingressoFase, 1, 0)",
            b"elemento(ingressoFase, 2, 0)", 1,
        ),
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print("FAIL: uscita strutturata sorgente ostile accettata", file=sys.stderr)
            return 1
    for posizione, valore in (
        (firma_fase_t0_strutturata + 12, 1),
        (firma_coordinatrice_t0_strutturata + 15, 1),
        (fase_t0_strutturata + 37, 13),
    ):
        mutato = bytearray(t0z1_fase_strutturata)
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
            print("FAIL: uscita strutturata T0Z1 ostile accettata", file=sys.stderr)
            return 1
    for posizione, valore in (
        (firma_fase_rig_strutturata + 3, 1),
        (istruzioni_fase_rig_strutturata + 19, 3),
        (firma_coordinatrice_rig_strutturata + 2, 1),
        (istruzioni_coordinatrice_rig_strutturata + 11, 2),
    ):
        mutato = bytearray(rig1_fase_strutturata)
        mutato[posizione] = valore
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "ValidaRIG1Semantica", [list(mutato), len(mutato)]
            ) != 0
        ):
            print("FAIL: uscita strutturata RIG1 ostile accettata", file=sys.stderr)
            return 1

    sorgente_due_componenti = SORGENTE_OSSERVAZIONI_FASE_DUE_COMPONENTI.read_bytes()
    esito_due_componenti = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_due_componenti), len(sorgente_due_componenti)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_due_componenti]) != 0:
        print("FAIL: consumo distinto delle componenti rifiutato", file=sys.stderr)
        return 1
    t0z1_due_componenti = bytes(
        interprete.call("DatiRisultatoF0", [esito_due_componenti])
    )
    rig1_due_componenti = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z1_due_componenti), len(t0z1_due_componenti)],
    ))
    talo_due_componenti = bytes(interprete.call(
        "TalecRIG1Backend",
        [list(rig1_due_componenti), len(rig1_due_componenti)],
    ))
    fase_t0_due_componenti = 10
    fase_rig_due_componenti = 10
    for _ in range(5):
        fase_t0_due_componenti += int.from_bytes(
            t0z1_due_componenti[
                fase_t0_due_componenti + 1:fase_t0_due_componenti + 5
            ],
            "little",
        )
        fase_rig_due_componenti += int.from_bytes(
            rig1_due_componenti[
                fase_rig_due_componenti + 1:fase_rig_due_componenti + 5
            ],
            "little",
        )
    coordinatrice_t0_due_componenti = fase_t0_due_componenti + int.from_bytes(
        t0z1_due_componenti[
            fase_t0_due_componenti + 1:fase_t0_due_componenti + 5
        ],
        "little",
    )
    nome_coordinatrice_t0_due_componenti_n = u16(
        t0z1_due_componenti, coordinatrice_t0_due_componenti + 6
    )
    parametro_coordinatrice_t0_due_componenti_n = u16(
        t0z1_due_componenti,
        coordinatrice_t0_due_componenti
        + 9
        + nome_coordinatrice_t0_due_componenti_n,
    )
    corpo_coordinatrice_t0_due_componenti = (
        coordinatrice_t0_due_componenti
        + 18
        + nome_coordinatrice_t0_due_componenti_n
        + parametro_coordinatrice_t0_due_componenti_n
    )
    coordinatrice_rig_due_componenti = fase_rig_due_componenti + int.from_bytes(
        rig1_due_componenti[
            fase_rig_due_componenti + 1:fase_rig_due_componenti + 5
        ],
        "little",
    )
    nome_coordinatrice_rig_due_componenti_n = u16(
        rig1_due_componenti, coordinatrice_rig_due_componenti + 5
    )
    firma_coordinatrice_rig_due_componenti = (
        coordinatrice_rig_due_componenti
        + 7
        + nome_coordinatrice_rig_due_componenti_n
    )
    istruzioni_coordinatrice_rig_due_componenti = (
        firma_coordinatrice_rig_due_componenti + 7 + 17
    )
    if (
        len(t0z1_due_componenti) != 931
        or len(rig1_due_componenti) != 1001
        or len(talo_due_componenti) != 1635
        or hashlib.sha256(t0z1_due_componenti).hexdigest()
        != "951223879bee2a1c9dba495d3f7ae810ef1dc43aa7819782807141895f36fc77"
        or hashlib.sha256(rig1_due_componenti).hexdigest()
        != "9fd2425c915ae3157679fe95c36eb82d8ccb6ec65d67bb3d2ff0b5823d8346dd"
        or hashlib.sha256(talo_due_componenti).hexdigest()
        != "68caf96cee006062b5316447bb2999a1fd00096b96ab4c37453bb1d951b905e8"
        or u16(
            t0z1_due_componenti,
            corpo_coordinatrice_t0_due_componenti + 24,
        ) != 0
        or u16(
            t0z1_due_componenti,
            corpo_coordinatrice_t0_due_componenti + 62,
        ) != 1
        or rig1_due_componenti[
            istruzioni_coordinatrice_rig_due_componenti + 5
        ] != 14
        or rig1_due_componenti[
            istruzioni_coordinatrice_rig_due_componenti + 12
        ] != 14
        or rig1_due_componenti[
            istruzioni_coordinatrice_rig_due_componenti + 11
        ] != 0
        or rig1_due_componenti[
            istruzioni_coordinatrice_rig_due_componenti + 18
        ] != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_due_componenti), len(t0z1_due_componenti)],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_due_componenti), len(rig1_due_componenti)],
        ) != 1
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_due_componenti), len(rig1_due_componenti)],
        ) != 1
    ):
        print("FAIL: consumo distinto T0Z1/RIG1/TALO non canonico", file=sys.stderr)
        return 1
    for sorgente_ostile in (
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
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print("FAIL: consumo distinto sorgente ostile accettato", file=sys.stderr)
            return 1
    for posizione, valore in (
        (corpo_coordinatrice_t0_due_componenti + 24, 1),
        (corpo_coordinatrice_t0_due_componenti + 62, 0),
    ):
        mutato = bytearray(t0z1_due_componenti)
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
            print("FAIL: consumo distinto T0Z1 ostile accettato", file=sys.stderr)
            return 1
    for posizione, valore in (
        (istruzioni_coordinatrice_rig_due_componenti + 11, 1),
        (istruzioni_coordinatrice_rig_due_componenti + 18, 0),
        (istruzioni_coordinatrice_rig_due_componenti + 70, 2),
    ):
        mutato = bytearray(rig1_due_componenti)
        mutato[posizione] = valore
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "ValidaRIG1Semantica", [list(mutato), len(mutato)]
            ) != 0
        ):
            print("FAIL: consumo distinto RIG1 ostile accettato", file=sys.stderr)
            return 1

    sorgente_esito_diagnostico = (
        SORGENTE_OSSERVAZIONI_FASE_ESITO_DIAGNOSTICO.read_bytes()
    )
    esito_diagnostico = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_esito_diagnostico), len(sorgente_esito_diagnostico)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_diagnostico]) != 0:
        print("FAIL: esito diagnostico della coordinatrice rifiutato", file=sys.stderr)
        return 1
    t0z1_esito_diagnostico = bytes(
        interprete.call("DatiRisultatoF0", [esito_diagnostico])
    )
    rig1_esito_diagnostico = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z1_esito_diagnostico), len(t0z1_esito_diagnostico)],
    ))
    talo_esito_diagnostico = bytes(interprete.call(
        "TalecRIG1Backend",
        [list(rig1_esito_diagnostico), len(rig1_esito_diagnostico)],
    ))
    fase_t0_esito_diagnostico = 10
    fase_rig_esito_diagnostico = 10
    for _ in range(5):
        fase_t0_esito_diagnostico += int.from_bytes(
            t0z1_esito_diagnostico[
                fase_t0_esito_diagnostico + 1:fase_t0_esito_diagnostico + 5
            ],
            "little",
        )
        fase_rig_esito_diagnostico += int.from_bytes(
            rig1_esito_diagnostico[
                fase_rig_esito_diagnostico + 1:fase_rig_esito_diagnostico + 5
            ],
            "little",
        )
    coordinatrice_t0_esito_diagnostico = (
        fase_t0_esito_diagnostico
        + int.from_bytes(
            t0z1_esito_diagnostico[
                fase_t0_esito_diagnostico + 1:fase_t0_esito_diagnostico + 5
            ],
            "little",
        )
    )
    nome_coordinatrice_t0_esito_diagnostico_n = u16(
        t0z1_esito_diagnostico, coordinatrice_t0_esito_diagnostico + 6
    )
    firma_coordinatrice_t0_esito_diagnostico = (
        coordinatrice_t0_esito_diagnostico
        + 8
        + nome_coordinatrice_t0_esito_diagnostico_n
    )
    nome_parametro_t0_esito_diagnostico_n = u16(
        t0z1_esito_diagnostico,
        firma_coordinatrice_t0_esito_diagnostico + 1,
    )
    corpo_coordinatrice_t0_esito_diagnostico = (
        firma_coordinatrice_t0_esito_diagnostico
        + 10
        + nome_parametro_t0_esito_diagnostico_n
    )
    coordinatrice_rig_esito_diagnostico = (
        fase_rig_esito_diagnostico
        + int.from_bytes(
            rig1_esito_diagnostico[
                fase_rig_esito_diagnostico + 1:fase_rig_esito_diagnostico + 5
            ],
            "little",
        )
    )
    nome_coordinatrice_rig_esito_diagnostico_n = u16(
        rig1_esito_diagnostico, coordinatrice_rig_esito_diagnostico + 5
    )
    firma_coordinatrice_rig_esito_diagnostico = (
        coordinatrice_rig_esito_diagnostico
        + 7
        + nome_coordinatrice_rig_esito_diagnostico_n
    )
    istruzioni_coordinatrice_rig_esito_diagnostico = (
        firma_coordinatrice_rig_esito_diagnostico + 7 + 17
    )
    if (
        len(t0z1_esito_diagnostico) != 953
        or len(rig1_esito_diagnostico) != 1136
        or len(talo_esito_diagnostico) != 1748
        or hashlib.sha256(t0z1_esito_diagnostico).hexdigest()
        != "e178a8d8e520c34ee11ce9c238e27e0a3f7c33ff472de4c1600978b90406bc38"
        or hashlib.sha256(rig1_esito_diagnostico).hexdigest()
        != "03998f6d82d6463d7a91f074271b1d359e9449813b813c02b494800269711e52"
        or hashlib.sha256(talo_esito_diagnostico).hexdigest()
        != "2631fc602cb299b1e56fb7d4b3969723a58c4ef222e67af0ca9f66c42aa61785"
        or t0z1_esito_diagnostico[
            firma_coordinatrice_t0_esito_diagnostico
            + 4
            + nome_parametro_t0_esito_diagnostico_n
        ] != 4
        or rig1_esito_diagnostico[
            firma_coordinatrice_rig_esito_diagnostico + 3
        ] != 4
        or u16(
            rig1_esito_diagnostico,
            istruzioni_coordinatrice_rig_esito_diagnostico + 70,
        ) != 1
        or u16(
            rig1_esito_diagnostico,
            istruzioni_coordinatrice_rig_esito_diagnostico + 72,
        ) != 2
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_esito_diagnostico), len(t0z1_esito_diagnostico)],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_esito_diagnostico), len(rig1_esito_diagnostico)],
        ) != 1
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_esito_diagnostico), len(rig1_esito_diagnostico)],
        ) != 1
        or interprete.call(
            "RisorseRIGB",
            [list(rig1_esito_diagnostico), len(rig1_esito_diagnostico)],
        ) != 1
    ):
        print("FAIL: esito diagnostico T0Z1/RIG1/TALO non canonico", file=sys.stderr)
        return 1
    for sorgente_ostile in (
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
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print("FAIL: esito diagnostico sorgente ostile accettato", file=sys.stderr)
            return 1
    for posizione, valore in (
        (
            firma_coordinatrice_t0_esito_diagnostico
            + 4
            + nome_parametro_t0_esito_diagnostico_n,
            1,
        ),
        (corpo_coordinatrice_t0_esito_diagnostico + 24, 1),
    ):
        mutato = bytearray(t0z1_esito_diagnostico)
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
            print("FAIL: esito diagnostico T0Z1 ostile accettato", file=sys.stderr)
            return 1
    for posizione, valore in (
        (firma_coordinatrice_rig_esito_diagnostico + 3, 1),
        (istruzioni_coordinatrice_rig_esito_diagnostico + 70, 2),
        (istruzioni_coordinatrice_rig_esito_diagnostico + 72, 1),
    ):
        mutato = bytearray(rig1_esito_diagnostico)
        mutato[posizione] = valore
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "ValidaRIG1Semantica", [list(mutato), len(mutato)]
            ) != 0
        ):
            print("FAIL: esito diagnostico RIG1 ostile accettato", file=sys.stderr)
            return 1
    risorsa_ostile = bytearray(rig1_esito_diagnostico)
    risorsa_ostile[
        istruzioni_coordinatrice_rig_esito_diagnostico + 29
    ] = 23
    if interprete.call(
        "RisorseRIGB", [list(risorsa_ostile), len(risorsa_ostile)]
    ) != 0:
        print("FAIL: telaio oltre trentadue celle accettato", file=sys.stderr)
        return 1

    sorgente_totalizzatore = (
        SORGENTE_OSSERVAZIONI_FASE_TOTALIZZATORE_DISTINTO.read_bytes()
    )
    esito_totalizzatore = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_totalizzatore), len(sorgente_totalizzatore)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_totalizzatore]) != 0:
        print("FAIL: totalizzazione distinta rifiutata", file=sys.stderr)
        return 1
    t0z1_totalizzatore = bytes(
        interprete.call("DatiRisultatoF0", [esito_totalizzatore])
    )
    rig1_totalizzatore = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z1_totalizzatore), len(t0z1_totalizzatore)],
    ))
    talo_totalizzatore = bytes(interprete.call(
        "TalecRIG1Backend",
        [list(rig1_totalizzatore), len(rig1_totalizzatore)],
    ))
    principale_t0_totalizzatore = len(t0z1_totalizzatore) - 118
    corpo_principale_t0_totalizzatore = principale_t0_totalizzatore + 25
    principale_rig_totalizzatore = len(rig1_totalizzatore) - 121
    istruzioni_principale_rig_totalizzatore = (
        principale_rig_totalizzatore + 40
    )
    iniezione_neutra_rig_totalizzatore = (
        istruzioni_principale_rig_totalizzatore + 52
    )
    chiamata_totalizzatore_rig = istruzioni_principale_rig_totalizzatore + 65
    if (
        len(t0z1_totalizzatore) != 976
        or len(rig1_totalizzatore) != 1110
        or len(talo_totalizzatore) != 1756
        or hashlib.sha256(t0z1_totalizzatore).hexdigest()
        != "63253050f78e06a303b231fb54935c196fcb331b8d96713f4be14935cdaf6710"
        or hashlib.sha256(rig1_totalizzatore).hexdigest()
        != "c3f6f16b74b25f8f7cf074ab0864082f8bf0d55ccc8412c5390da9ffdf02258e"
        or hashlib.sha256(talo_totalizzatore).hexdigest()
        != "b50fa2c8e402d224a36ca0e2bc4fe29b45aab7d759e1753fcf6c6aca1f267e48"
        or u16(t0z1_totalizzatore, corpo_principale_t0_totalizzatore + 2) != 4
        or t0z1_totalizzatore[corpo_principale_t0_totalizzatore + 76] != 1
        or rig1_totalizzatore[iniezione_neutra_rig_totalizzatore] != 15
        or rig1_totalizzatore[iniezione_neutra_rig_totalizzatore + 4] != 1
        or rig1_totalizzatore[chiamata_totalizzatore_rig] != 6
        or u16(rig1_totalizzatore, chiamata_totalizzatore_rig + 4) != 4
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_totalizzatore), len(t0z1_totalizzatore)],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_totalizzatore), len(rig1_totalizzatore)],
        ) != 1
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_totalizzatore), len(rig1_totalizzatore)],
        ) != 1
    ):
        print("FAIL: totalizzazione distinta T0Z1/RIG1/TALO non canonica", file=sys.stderr)
        return 1
    for sorgente_ostile in (
        sorgente_totalizzatore.replace(
            b"combina(coordinaDiagnostica", b"recupera(coordinaDiagnostica", 1
        ),
        sorgente_totalizzatore.replace(b"errore(0), 0", b"successo(0), 0", 1),
        sorgente_totalizzatore.replace(b"errore(0), 0", b"errore(1), 0", 1),
        sorgente_totalizzatore.replace(b"errore(0), 0", b"errore(0), 1", 1),
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print("FAIL: totalizzazione distinta sorgente ostile accettata", file=sys.stderr)
            return 1
    for posizione, valore in (
        (corpo_principale_t0_totalizzatore + 2, 3),
        (corpo_principale_t0_totalizzatore + 76, 0),
    ):
        mutato = bytearray(t0z1_totalizzatore)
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
            print("FAIL: totalizzazione distinta T0Z1 ostile accettata", file=sys.stderr)
            return 1
    for posizione, valore in (
        (iniezione_neutra_rig_totalizzatore + 4, 0),
        (chiamata_totalizzatore_rig + 4, 3),
        (chiamata_totalizzatore_rig + 9, 4),
    ):
        mutato = bytearray(rig1_totalizzatore)
        mutato[posizione:posizione + 2] = valore.to_bytes(2, "little")
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "ValidaRIG1Semantica", [list(mutato), len(mutato)]
            ) != 0
        ):
            print("FAIL: totalizzazione distinta RIG1 ostile accettata", file=sys.stderr)
            return 1

    sorgente_carico_diagnostico = (
        SORGENTE_OSSERVAZIONI_FASE_CARICO_DIAGNOSTICO_CALCOLATO.read_bytes()
    )
    esito_carico_diagnostico = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_carico_diagnostico), len(sorgente_carico_diagnostico)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_carico_diagnostico]) != 0:
        print("FAIL: carico diagnostico calcolato rifiutato", file=sys.stderr)
        return 1
    t0z1_carico_diagnostico = bytes(
        interprete.call("DatiRisultatoF0", [esito_carico_diagnostico])
    )
    rig1_carico_diagnostico = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z1_carico_diagnostico), len(t0z1_carico_diagnostico)],
    ))
    talo_carico_diagnostico = bytes(interprete.call(
        "TalecRIG1Backend",
        [list(rig1_carico_diagnostico), len(rig1_carico_diagnostico)],
    ))
    principale_t0_carico_diagnostico = len(t0z1_carico_diagnostico) - 130
    corpo_principale_t0_carico_diagnostico = (
        principale_t0_carico_diagnostico + 25
    )
    principale_rig_carico_diagnostico = len(rig1_carico_diagnostico) - 130
    istruzioni_principale_rig_carico_diagnostico = (
        principale_rig_carico_diagnostico + 40
    )
    chiamata_carico_diagnostico_rig = (
        istruzioni_principale_rig_carico_diagnostico + 52
    )
    costruzione_errore_rig = istruzioni_principale_rig_carico_diagnostico + 61
    chiamata_totalizzatore_calcolato_rig = (
        istruzioni_principale_rig_carico_diagnostico + 74
    )
    if (
        len(t0z1_carico_diagnostico) != 988
        or len(rig1_carico_diagnostico) != 1119
        or len(talo_carico_diagnostico) != 1764
        or hashlib.sha256(t0z1_carico_diagnostico).hexdigest()
        != "f35d3fa8688252eee8aed36b2426c98f44317df0f8d057d7e889718b97656913"
        or hashlib.sha256(rig1_carico_diagnostico).hexdigest()
        != "35360ecc621ddc5f61465dd55128b183ed62c9b231af7c281c2d8e60c30f11b6"
        or hashlib.sha256(talo_carico_diagnostico).hexdigest()
        != "9201d4f48e808025bf4fb0c93021e33f3950fb2ede219fdac9f832dfce74850a"
        or u16(t0z1_carico_diagnostico, corpo_principale_t0_carico_diagnostico + 2) != 4
        or t0z1_carico_diagnostico[corpo_principale_t0_carico_diagnostico + 76] != 1
        or u16(t0z1_carico_diagnostico, corpo_principale_t0_carico_diagnostico + 83) != 0
        or u16(t0z1_carico_diagnostico, corpo_principale_t0_carico_diagnostico + 95) != 1
        or rig1_carico_diagnostico[chiamata_carico_diagnostico_rig] != 6
        or u16(rig1_carico_diagnostico, chiamata_carico_diagnostico_rig + 4) != 0
        or u16(rig1_carico_diagnostico, chiamata_carico_diagnostico_rig + 7) != 6
        or rig1_carico_diagnostico[costruzione_errore_rig] != 15
        or u16(rig1_carico_diagnostico, costruzione_errore_rig + 5) != 7
        or rig1_carico_diagnostico[chiamata_totalizzatore_calcolato_rig] != 6
        or u16(rig1_carico_diagnostico, chiamata_totalizzatore_calcolato_rig + 4) != 4
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_carico_diagnostico), len(t0z1_carico_diagnostico)],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_carico_diagnostico), len(rig1_carico_diagnostico)],
        ) != 1
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_carico_diagnostico), len(rig1_carico_diagnostico)],
        ) != 1
        or interprete.call(
            "RisorseRIGB",
            [list(rig1_carico_diagnostico), len(rig1_carico_diagnostico)],
        ) != 1
    ):
        print("FAIL: carico diagnostico calcolato T0Z1/RIG1/TALO non canonico", file=sys.stderr)
        return 1
    for sorgente_ostile in (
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
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print("FAIL: carico diagnostico calcolato sorgente ostile accettato", file=sys.stderr)
            return 1
    for posizione, valore in (
        (corpo_principale_t0_carico_diagnostico + 83, 1),
        (corpo_principale_t0_carico_diagnostico + 95, 0),
    ):
        mutato = bytearray(t0z1_carico_diagnostico)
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
            print("FAIL: carico diagnostico calcolato T0Z1 ostile accettato", file=sys.stderr)
            return 1
    for posizione, valore in (
        (chiamata_carico_diagnostico_rig + 4, 1),
        (chiamata_carico_diagnostico_rig + 7, 5),
        (costruzione_errore_rig + 5, 6),
    ):
        mutato = bytearray(rig1_carico_diagnostico)
        mutato[posizione:posizione + 2] = valore.to_bytes(2, "little")
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "ValidaRIG1Semantica", [list(mutato), len(mutato)]
            ) != 0
        ):
            print("FAIL: carico diagnostico calcolato RIG1 ostile accettato", file=sys.stderr)
            return 1

    sorgente_ripiego_finale = (
        SORGENTE_OSSERVAZIONI_FASE_RIPIEGO_FINALE_CALCOLATO.read_bytes()
    )
    esito_ripiego_finale = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_ripiego_finale), len(sorgente_ripiego_finale)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_ripiego_finale]) != 0:
        print("FAIL: ripiego finale calcolato rifiutato", file=sys.stderr)
        return 1
    t0z1_ripiego_finale = bytes(
        interprete.call("DatiRisultatoF0", [esito_ripiego_finale])
    )
    rig1_ripiego_finale = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z1_ripiego_finale), len(t0z1_ripiego_finale)],
    ))
    talo_ripiego_finale = bytes(interprete.call(
        "TalecRIG1Backend",
        [list(rig1_ripiego_finale), len(rig1_ripiego_finale)],
    ))
    principale_t0_ripiego_finale = len(t0z1_ripiego_finale) - 142
    corpo_principale_t0_ripiego_finale = principale_t0_ripiego_finale + 25
    principale_rig_ripiego_finale = len(rig1_ripiego_finale) - 133
    istruzioni_principale_rig_ripiego_finale = principale_rig_ripiego_finale + 40
    chiamata_carico_ripiego_rig = istruzioni_principale_rig_ripiego_finale + 52
    costruzione_errore_ripiego_rig = istruzioni_principale_rig_ripiego_finale + 61
    chiamata_ripiego_finale_rig = istruzioni_principale_rig_ripiego_finale + 68
    chiamata_totalizzatore_ripiego_rig = (
        istruzioni_principale_rig_ripiego_finale + 77
    )
    if (
        len(t0z1_ripiego_finale) != 1000
        or len(rig1_ripiego_finale) != 1122
        or len(talo_ripiego_finale) != 1772
        or hashlib.sha256(t0z1_ripiego_finale).hexdigest()
        != "642bfac9d3af4717496ec975279158bdb192523513272fd1011db8c419994f67"
        or hashlib.sha256(rig1_ripiego_finale).hexdigest()
        != "dbba76798741e5c9bbdf105081e21a8345eda859ad8bc25ee323baf1736120c7"
        or hashlib.sha256(talo_ripiego_finale).hexdigest()
        != "ade768bb3b2221abcca6724c936a796173cceeaa9b25c243988185c7eecd9ed9"
        or u16(t0z1_ripiego_finale, corpo_principale_t0_ripiego_finale + 2) != 4
        or t0z1_ripiego_finale[corpo_principale_t0_ripiego_finale + 76] != 1
        or u16(t0z1_ripiego_finale, corpo_principale_t0_ripiego_finale + 83) != 0
        or u16(t0z1_ripiego_finale, corpo_principale_t0_ripiego_finale + 95) != 1
        or u16(t0z1_ripiego_finale, corpo_principale_t0_ripiego_finale + 97) != 16
        or u16(t0z1_ripiego_finale, corpo_principale_t0_ripiego_finale + 103) != 1
        or u16(t0z1_ripiego_finale, corpo_principale_t0_ripiego_finale + 115) != 1
        or rig1_ripiego_finale[chiamata_carico_ripiego_rig] != 6
        or u16(rig1_ripiego_finale, chiamata_carico_ripiego_rig + 4) != 0
        or u16(rig1_ripiego_finale, chiamata_carico_ripiego_rig + 7) != 6
        or rig1_ripiego_finale[costruzione_errore_ripiego_rig] != 15
        or u16(rig1_ripiego_finale, costruzione_errore_ripiego_rig + 5) != 7
        or rig1_ripiego_finale[chiamata_ripiego_finale_rig] != 6
        or u16(rig1_ripiego_finale, chiamata_ripiego_finale_rig + 4) != 1
        or u16(rig1_ripiego_finale, chiamata_ripiego_finale_rig + 7) != 6
        or rig1_ripiego_finale[chiamata_totalizzatore_ripiego_rig] != 6
        or u16(rig1_ripiego_finale, chiamata_totalizzatore_ripiego_rig + 4) != 4
        or u16(rig1_ripiego_finale, chiamata_totalizzatore_ripiego_rig + 11) != 10
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_ripiego_finale), len(t0z1_ripiego_finale)],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_ripiego_finale), len(rig1_ripiego_finale)],
        ) != 1
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_ripiego_finale), len(rig1_ripiego_finale)],
        ) != 1
        or interprete.call(
            "RisorseRIGB",
            [list(rig1_ripiego_finale), len(rig1_ripiego_finale)],
        ) != 1
    ):
        print("FAIL: ripiego finale calcolato T0Z1/RIG1/TALO non canonico", file=sys.stderr)
        return 1
    for sorgente_ostile in (
        sorgente_ripiego_finale.replace(
            b"sondaTipi(1)).", b"sondaSintassi(1)).", 1
        ),
        sorgente_ripiego_finale.replace(b"sondaTipi(1)).", b"sondaTipi(0)).", 1),
        sorgente_ripiego_finale.replace(
            b"sondaTipi(1)).", b"sondaTipi(1, 1)).", 1
        ),
        sorgente_ripiego_finale.replace(
            b"sondaTipi(1)).", b"sondaTipi(1) pi\xc3\xb9 0).", 1
        ),
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print("FAIL: ripiego finale calcolato sorgente ostile accettato", file=sys.stderr)
            return 1
    for posizione, valore in (
        (corpo_principale_t0_ripiego_finale + 103, 0),
        (corpo_principale_t0_ripiego_finale + 115, 0),
    ):
        mutato = bytearray(t0z1_ripiego_finale)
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
            print("FAIL: ripiego finale calcolato T0Z1 ostile accettato", file=sys.stderr)
            return 1
    for posizione, valore in (
        (chiamata_ripiego_finale_rig + 4, 0),
        (chiamata_ripiego_finale_rig + 7, 5),
        (chiamata_totalizzatore_ripiego_rig + 11, 9),
    ):
        mutato = bytearray(rig1_ripiego_finale)
        mutato[posizione:posizione + 2] = valore.to_bytes(2, "little")
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "ValidaRIG1Semantica", [list(mutato), len(mutato)]
            ) != 0
        ):
            print("FAIL: ripiego finale calcolato RIG1 ostile accettato", file=sys.stderr)
            return 1

    sorgente_esito_secondario = (
        SORGENTE_OSSERVAZIONI_FASE_ESITO_SECONDARIO_VERIFICATO.read_bytes()
    )
    esito_esito_secondario = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_esito_secondario), len(sorgente_esito_secondario)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_esito_secondario]) != 0:
        print("FAIL: esito secondario verificato rifiutato", file=sys.stderr)
        return 1
    t0z1_esito_secondario = bytes(
        interprete.call("DatiRisultatoF0", [esito_esito_secondario])
    )
    rig1_esito_secondario = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z1_esito_secondario), len(t0z1_esito_secondario)],
    ))
    talo_esito_secondario = bytes(interprete.call(
        "TalecRIG1Backend",
        [list(rig1_esito_secondario), len(rig1_esito_secondario)],
    ))
    principale_t0_esito_secondario = len(t0z1_esito_secondario) - 156
    corpo_principale_t0_esito_secondario = principale_t0_esito_secondario + 25
    principale_rig_esito_secondario = len(rig1_esito_secondario) - 137
    istruzioni_principale_rig_esito_secondario = (
        principale_rig_esito_secondario + 40
    )
    chiamata_sonda_sintassi_rig = istruzioni_principale_rig_esito_secondario + 52
    chiamata_verifica_secondaria_rig = (
        istruzioni_principale_rig_esito_secondario + 61
    )
    chiamata_ripiego_secondario_rig = (
        istruzioni_principale_rig_esito_secondario + 72
    )
    chiamata_totalizzatore_secondario_rig = (
        istruzioni_principale_rig_esito_secondario + 81
    )
    if (
        len(t0z1_esito_secondario) != 1014
        or len(rig1_esito_secondario) != 1126
        or len(talo_esito_secondario) != 1772
        or hashlib.sha256(t0z1_esito_secondario).hexdigest()
        != "b77a12b306e09c09c4e468428ffdb24597baf4a864c48f4278ebdf268938a501"
        or hashlib.sha256(rig1_esito_secondario).hexdigest()
        != "1b6df3fc73da6fbdca185d7dcbda9a7ca9b995254b328b4c3cc65c430f5d04bb"
        or hashlib.sha256(talo_esito_secondario).hexdigest()
        != "d52209a936c19aade78e6d995b487a39269f9c085e12426ca397bc431675b05e"
        or u16(t0z1_esito_secondario, corpo_principale_t0_esito_secondario + 2) != 4
        or u16(t0z1_esito_secondario, corpo_principale_t0_esito_secondario + 70) != 37
        or t0z1_esito_secondario[corpo_principale_t0_esito_secondario + 74] != 12
        or u16(t0z1_esito_secondario, corpo_principale_t0_esito_secondario + 76) != 2
        or u16(t0z1_esito_secondario, corpo_principale_t0_esito_secondario + 89) != 0
        or t0z1_esito_secondario[corpo_principale_t0_esito_secondario + 95] != 12
        or u16(t0z1_esito_secondario, corpo_principale_t0_esito_secondario + 97) != 0
        or u16(t0z1_esito_secondario, corpo_principale_t0_esito_secondario + 109) != 1
        or u16(t0z1_esito_secondario, corpo_principale_t0_esito_secondario + 111) != 16
        or u16(t0z1_esito_secondario, corpo_principale_t0_esito_secondario + 117) != 1
        or u16(t0z1_esito_secondario, corpo_principale_t0_esito_secondario + 129) != 1
        or rig1_esito_secondario[chiamata_sonda_sintassi_rig] != 6
        or u16(rig1_esito_secondario, chiamata_sonda_sintassi_rig + 4) != 0
        or u16(rig1_esito_secondario, chiamata_sonda_sintassi_rig + 7) != 6
        or rig1_esito_secondario[chiamata_verifica_secondaria_rig] != 6
        or u16(rig1_esito_secondario, chiamata_verifica_secondaria_rig + 1) != 8
        or rig1_esito_secondario[chiamata_verifica_secondaria_rig + 3] != 4
        or u16(rig1_esito_secondario, chiamata_verifica_secondaria_rig + 4) != 2
        or rig1_esito_secondario[chiamata_verifica_secondaria_rig + 6] != 2
        or u16(rig1_esito_secondario, chiamata_verifica_secondaria_rig + 7) != 1
        or u16(rig1_esito_secondario, chiamata_verifica_secondaria_rig + 9) != 7
        or rig1_esito_secondario[chiamata_ripiego_secondario_rig] != 6
        or u16(rig1_esito_secondario, chiamata_ripiego_secondario_rig + 4) != 1
        or u16(rig1_esito_secondario, chiamata_ripiego_secondario_rig + 7) != 6
        or rig1_esito_secondario[chiamata_totalizzatore_secondario_rig] != 6
        or u16(rig1_esito_secondario, chiamata_totalizzatore_secondario_rig + 4) != 4
        or u16(rig1_esito_secondario, chiamata_totalizzatore_secondario_rig + 9) != 8
        or u16(rig1_esito_secondario, chiamata_totalizzatore_secondario_rig + 11) != 10
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_esito_secondario), len(t0z1_esito_secondario)],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_esito_secondario), len(rig1_esito_secondario)],
        ) != 1
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_esito_secondario), len(rig1_esito_secondario)],
        ) != 1
        or interprete.call(
            "RisorseRIGB",
            [list(rig1_esito_secondario), len(rig1_esito_secondario)],
        ) != 1
    ):
        print("FAIL: esito secondario verificato T0Z1/RIG1/TALO non canonico", file=sys.stderr)
        return 1
    for sorgente_ostile in (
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
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print("FAIL: esito secondario verificato sorgente ostile accettato", file=sys.stderr)
            return 1
    for posizione, valore in (
        (corpo_principale_t0_esito_secondario + 76, 3),
        (corpo_principale_t0_esito_secondario + 89, 1),
        (corpo_principale_t0_esito_secondario + 97, 1),
    ):
        mutato = bytearray(t0z1_esito_secondario)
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
            print("FAIL: esito secondario verificato T0Z1 ostile accettato", file=sys.stderr)
            return 1
    for posizione, valore in (
        (chiamata_verifica_secondaria_rig + 4, 3),
        (chiamata_verifica_secondaria_rig + 7, 0),
        (chiamata_verifica_secondaria_rig + 9, 6),
    ):
        mutato = bytearray(rig1_esito_secondario)
        mutato[posizione:posizione + 2] = valore.to_bytes(2, "little")
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "ValidaRIG1Semantica", [list(mutato), len(mutato)]
            ) != 0
        ):
            print("FAIL: esito secondario verificato RIG1 ostile accettato", file=sys.stderr)
            return 1

    sorgente_ripiego_verificato = (
        SORGENTE_OSSERVAZIONI_FASE_RIPIEGO_VERIFICATO.read_bytes()
    )
    esito_ripiego_verificato = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_ripiego_verificato), len(sorgente_ripiego_verificato)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_ripiego_verificato]) != 0:
        print("FAIL: ripiego verificato rifiutato", file=sys.stderr)
        return 1
    t0z1_ripiego_verificato = bytes(
        interprete.call("DatiRisultatoF0", [esito_ripiego_verificato])
    )
    rig1_ripiego_verificato = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z1_ripiego_verificato), len(t0z1_ripiego_verificato)],
    ))
    talo_ripiego_verificato = bytes(interprete.call(
        "TalecRIG1Backend",
        [list(rig1_ripiego_verificato), len(rig1_ripiego_verificato)],
    ))
    principale_t0_ripiego_verificato = len(t0z1_ripiego_verificato) - 191
    corpo_principale_t0_ripiego_verificato = (
        principale_t0_ripiego_verificato + 25
    )
    principale_rig_ripiego_verificato = len(rig1_ripiego_verificato) - 229
    istruzioni_principale_rig_ripiego_verificato = (
        principale_rig_ripiego_verificato + 40
    )
    chiamata_verifica_ripiego_rig = (
        istruzioni_principale_rig_ripiego_verificato + 81
    )
    salto_ripiego_rig = istruzioni_principale_rig_ripiego_verificato + 92
    successo_ripiego_rig = istruzioni_principale_rig_ripiego_verificato + 116
    errore_ripiego_rig = istruzioni_principale_rig_ripiego_verificato + 142
    unione_ripiego_rig = istruzioni_principale_rig_ripiego_verificato + 168
    chiamata_totalizzatore_ripiego_verificato_rig = unione_ripiego_rig + 5
    if (
        len(t0z1_ripiego_verificato) != 1049
        or len(rig1_ripiego_verificato) != 1218
        or len(talo_ripiego_verificato) != 1844
        or hashlib.sha256(t0z1_ripiego_verificato).hexdigest()
        != "6834d37be995cc8b6a4b8b4c586bafbc0ec36f07568231a3c032b6236633d73c"
        or hashlib.sha256(rig1_ripiego_verificato).hexdigest()
        != "c6db03cc97f072291a1cdd640d5134ca8cf67e8c7c4b72de11afc7cdb9be8178"
        or hashlib.sha256(talo_ripiego_verificato).hexdigest()
        != "c2401ebee8d5ab0d767a3ec3b97a8d92320c57b7eb92cc5ca6a33992038324e6"
        or u16(
            t0z1_ripiego_verificato,
            corpo_principale_t0_ripiego_verificato + 111,
        ) != 51
        or t0z1_ripiego_verificato[
            corpo_principale_t0_ripiego_verificato + 115
        ] != 21
        or u16(
            t0z1_ripiego_verificato,
            corpo_principale_t0_ripiego_verificato + 117,
        ) != 37
        or t0z1_ripiego_verificato[
            corpo_principale_t0_ripiego_verificato + 121
        ] != 12
        or u16(
            t0z1_ripiego_verificato,
            corpo_principale_t0_ripiego_verificato + 123,
        ) != 3
        or u16(
            t0z1_ripiego_verificato,
            corpo_principale_t0_ripiego_verificato + 136,
        ) != 0
        or u16(
            t0z1_ripiego_verificato,
            corpo_principale_t0_ripiego_verificato + 144,
        ) != 1
        or u16(
            t0z1_ripiego_verificato,
            corpo_principale_t0_ripiego_verificato + 156,
        ) != 1
        or u16(
            t0z1_ripiego_verificato,
            corpo_principale_t0_ripiego_verificato + 164,
        ) != 1
        or rig1_ripiego_verificato[chiamata_verifica_ripiego_rig] != 6
        or u16(rig1_ripiego_verificato, chiamata_verifica_ripiego_rig + 1) != 11
        or u16(rig1_ripiego_verificato, chiamata_verifica_ripiego_rig + 4) != 3
        or u16(rig1_ripiego_verificato, chiamata_verifica_ripiego_rig + 7) != 1
        or u16(rig1_ripiego_verificato, chiamata_verifica_ripiego_rig + 9) != 10
        or rig1_ripiego_verificato[salto_ripiego_rig] != 16
        or u16(rig1_ripiego_verificato, salto_ripiego_rig + 1) != 11
        or u16(rig1_ripiego_verificato, salto_ripiego_rig + 3) != 1
        or u16(rig1_ripiego_verificato, salto_ripiego_rig + 5) != 2
        or rig1_ripiego_verificato[successo_ripiego_rig] != 11
        or u16(rig1_ripiego_verificato, successo_ripiego_rig + 1) != 12
        or rig1_ripiego_verificato[successo_ripiego_rig + 5] != 12
        or u16(rig1_ripiego_verificato, successo_ripiego_rig + 6) != 3
        or u16(rig1_ripiego_verificato, successo_ripiego_rig + 9) != 12
        or rig1_ripiego_verificato[errore_ripiego_rig] != 11
        or u16(rig1_ripiego_verificato, errore_ripiego_rig + 1) != 13
        or rig1_ripiego_verificato[errore_ripiego_rig + 5] != 12
        or u16(rig1_ripiego_verificato, errore_ripiego_rig + 9) != 6
        or rig1_ripiego_verificato[unione_ripiego_rig] != 11
        or u16(rig1_ripiego_verificato, unione_ripiego_rig + 1) != 14
        or rig1_ripiego_verificato[
            chiamata_totalizzatore_ripiego_verificato_rig
        ] != 6
        or u16(
            rig1_ripiego_verificato,
            chiamata_totalizzatore_ripiego_verificato_rig + 1,
        ) != 15
        or u16(
            rig1_ripiego_verificato,
            chiamata_totalizzatore_ripiego_verificato_rig + 4,
        ) != 4
        or u16(
            rig1_ripiego_verificato,
            chiamata_totalizzatore_ripiego_verificato_rig + 11,
        ) != 14
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_ripiego_verificato), len(t0z1_ripiego_verificato)],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_ripiego_verificato), len(rig1_ripiego_verificato)],
        ) != 1
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_ripiego_verificato), len(rig1_ripiego_verificato)],
        ) != 1
        or interprete.call(
            "RisorseRIGB",
            [list(rig1_ripiego_verificato), len(rig1_ripiego_verificato)],
        ) != 1
    ):
        print("FAIL: ripiego verificato T0Z1/RIG1/TALO non canonico", file=sys.stderr)
        return 1
    for sorgente_ostile in (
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
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print("FAIL: ripiego verificato sorgente ostile accettato", file=sys.stderr)
            return 1
    for posizione, valore in (
        (corpo_principale_t0_ripiego_verificato + 115, 20),
        (corpo_principale_t0_ripiego_verificato + 123, 2),
        (corpo_principale_t0_ripiego_verificato + 144, 0),
        (corpo_principale_t0_ripiego_verificato + 164, 0),
    ):
        mutato = bytearray(t0z1_ripiego_verificato)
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
            print("FAIL: ripiego verificato T0Z1 ostile accettato", file=sys.stderr)
            return 1
    for posizione, valore in (
        (chiamata_verifica_ripiego_rig + 4, 2),
        (salto_ripiego_rig + 3, 2),
        (errore_ripiego_rig + 9, 13),
        (chiamata_totalizzatore_ripiego_verificato_rig + 11, 13),
    ):
        mutato = bytearray(rig1_ripiego_verificato)
        mutato[posizione:posizione + 2] = valore.to_bytes(2, "little")
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "ValidaRIG1Semantica", [list(mutato), len(mutato)]
            ) != 0
        ):
            print("FAIL: ripiego verificato RIG1 ostile accettato", file=sys.stderr)
            return 1

    sorgente_legame_ripiego_verificato = (
        SORGENTE_OSSERVAZIONI_FASE_LEGAME_RIPIEGO_VERIFICATO.read_bytes()
    )
    esito_legame_ripiego_verificato = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [
            list(sorgente_legame_ripiego_verificato),
            len(sorgente_legame_ripiego_verificato),
        ],
    )
    if interprete.call("ErroreRisultatoF0", [esito_legame_ripiego_verificato]) != 0:
        print("FAIL: legame del ripiego verificato rifiutato", file=sys.stderr)
        return 1
    t0z1_legame_ripiego_verificato = bytes(
        interprete.call("DatiRisultatoF0", [esito_legame_ripiego_verificato])
    )
    rig1_legame_ripiego_verificato = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [
            list(t0z1_legame_ripiego_verificato),
            len(t0z1_legame_ripiego_verificato),
        ],
    ))
    talo_legame_ripiego_verificato = bytes(interprete.call(
        "TalecRIG1Backend",
        [
            list(rig1_legame_ripiego_verificato),
            len(rig1_legame_ripiego_verificato),
        ],
    ))
    principale_t0_legame_ripiego = len(t0z1_legame_ripiego_verificato) - 207
    corpo_principale_t0_legame_ripiego = principale_t0_legame_ripiego + 25
    principale_rig_legame_ripiego = len(rig1_legame_ripiego_verificato) - 229
    istruzioni_rig_legame_ripiego = principale_rig_legame_ripiego + 40
    inizializzatore_rig_legame_ripiego = istruzioni_rig_legame_ripiego + 34
    verifica_inizializzatore_rig_legame_ripiego = (
        istruzioni_rig_legame_ripiego + 43
    )
    verifica_secondaria_rig_legame_ripiego = istruzioni_rig_legame_ripiego + 81
    salto_rig_legame_ripiego = istruzioni_rig_legame_ripiego + 92
    totalizzatore_rig_legame_ripiego = istruzioni_rig_legame_ripiego + 173
    if (
        len(t0z1_legame_ripiego_verificato) != 1065
        or len(rig1_legame_ripiego_verificato) != 1218
        or len(talo_legame_ripiego_verificato) != 1844
        or hashlib.sha256(t0z1_legame_ripiego_verificato).hexdigest()
        != "711c9a44371ae633a81744e68a95d8a0114496af9919e23039f05bd5057dda5d"
        or hashlib.sha256(rig1_legame_ripiego_verificato).hexdigest()
        != "d54b6f783b3b3ce3f82afc762ebd1875fa9340fedec0112f027cf4693df77bc2"
        or hashlib.sha256(talo_legame_ripiego_verificato).hexdigest()
        != "3126a5cf0522ece7d198f4ae2a4181354f00dc7110faf7fb25efc00f472d4c56"
        or t0z1_legame_ripiego_verificato[
            corpo_principale_t0_legame_ripiego:corpo_principale_t0_legame_ripiego + 4
        ] != bytes((18, 1, 4, 0))
        or int.from_bytes(
            t0z1_legame_ripiego_verificato[
                corpo_principale_t0_legame_ripiego + 4:
                corpo_principale_t0_legame_ripiego + 8
            ], "little"
        ) != 37
        or t0z1_legame_ripiego_verificato[
            corpo_principale_t0_legame_ripiego + 8:
            corpo_principale_t0_legame_ripiego + 12
        ] != bytes((12, 4, 3, 0))
        or int.from_bytes(
            t0z1_legame_ripiego_verificato[
                corpo_principale_t0_legame_ripiego + 45:
                corpo_principale_t0_legame_ripiego + 49
            ], "little"
        ) != 133
        or int.from_bytes(
            t0z1_legame_ripiego_verificato[
                corpo_principale_t0_legame_ripiego + 160:
                corpo_principale_t0_legame_ripiego + 164
            ], "little"
        ) != 18
        or t0z1_legame_ripiego_verificato[
            corpo_principale_t0_legame_ripiego + 164:
            corpo_principale_t0_legame_ripiego + 174
        ] != bytes((21, 1, 4, 0, 0, 0, 19, 4, 2, 0))
        or t0z1_legame_ripiego_verificato[
            corpo_principale_t0_legame_ripiego + 178:
            corpo_principale_t0_legame_ripiego + 182
        ] != bytes((10, 1, 1, 0))
        or rig1_legame_ripiego_verificato[
            istruzioni_rig_legame_ripiego + 28
        ] != 2
        or rig1_legame_ripiego_verificato[inizializzatore_rig_legame_ripiego]
        != 6
        or u16(
            rig1_legame_ripiego_verificato,
            inizializzatore_rig_legame_ripiego + 1,
        ) != 10
        or u16(
            rig1_legame_ripiego_verificato,
            inizializzatore_rig_legame_ripiego + 4,
        ) != 1
        or u16(
            rig1_legame_ripiego_verificato,
            verifica_inizializzatore_rig_legame_ripiego + 1,
        ) != 11
        or u16(
            rig1_legame_ripiego_verificato,
            verifica_inizializzatore_rig_legame_ripiego + 4,
        ) != 3
        or u16(
            rig1_legame_ripiego_verificato,
            verifica_secondaria_rig_legame_ripiego + 4,
        ) != 2
        or u16(
            rig1_legame_ripiego_verificato,
            salto_rig_legame_ripiego + 1,
        ) != 11
        or u16(
            rig1_legame_ripiego_verificato,
            totalizzatore_rig_legame_ripiego + 11,
        ) != 14
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [
                list(t0z1_legame_ripiego_verificato),
                len(t0z1_legame_ripiego_verificato),
            ],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [
                list(rig1_legame_ripiego_verificato),
                len(rig1_legame_ripiego_verificato),
            ],
        ) != 1
        or interprete.call(
            "ValidaRIG1Semantica",
            [
                list(rig1_legame_ripiego_verificato),
                len(rig1_legame_ripiego_verificato),
            ],
        ) != 1
        or interprete.call(
            "RisorseRIGB",
            [
                list(rig1_legame_ripiego_verificato),
                len(rig1_legame_ripiego_verificato),
            ],
        ) != 1
    ):
        print(
            "FAIL: legame del ripiego verificato T0Z1/RIG1/TALO non canonico",
            file=sys.stderr,
        )
        return 1
    for sorgente_ostile in (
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
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print(
                "FAIL: legame del ripiego verificato sorgente ostile accettato",
                file=sys.stderr,
            )
            return 1
    for posizione, valore in (
        (corpo_principale_t0_legame_ripiego + 2, 1),
        (corpo_principale_t0_legame_ripiego + 3, 1),
        (corpo_principale_t0_legame_ripiego + 171, 1),
        (corpo_principale_t0_legame_ripiego + 173, 1),
    ):
        mutato = bytearray(t0z1_legame_ripiego_verificato)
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
            print(
                "FAIL: legame del ripiego verificato T0Z1 ostile accettato",
                file=sys.stderr,
            )
            return 1
    for posizione, valore in (
        (inizializzatore_rig_legame_ripiego + 1, 6),
        (verifica_inizializzatore_rig_legame_ripiego + 9, 9),
        (salto_rig_legame_ripiego + 1, 10),
        (totalizzatore_rig_legame_ripiego + 11, 13),
    ):
        mutato = bytearray(rig1_legame_ripiego_verificato)
        mutato[posizione:posizione + 2] = valore.to_bytes(2, "little")
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "ValidaRIG1Semantica", [list(mutato), len(mutato)]
            ) != 0
        ):
            print(
                "FAIL: legame del ripiego verificato RIG1 ostile accettato",
                file=sys.stderr,
            )
            return 1

    sorgente_riuso_risultato_locale = (
        SORGENTE_OSSERVAZIONI_FASE_RIUSO_RISULTATO_LOCALE.read_bytes()
    )
    esito_riuso_risultato_locale = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_riuso_risultato_locale), len(sorgente_riuso_risultato_locale)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_riuso_risultato_locale]) != 0:
        print("FAIL: riuso del risultato locale rifiutato", file=sys.stderr)
        return 1
    t0z1_riuso_risultato_locale = bytes(
        interprete.call("DatiRisultatoF0", [esito_riuso_risultato_locale])
    )
    rig1_riuso_risultato_locale = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z1_riuso_risultato_locale), len(t0z1_riuso_risultato_locale)],
    ))
    talo_riuso_risultato_locale = bytes(interprete.call(
        "TalecRIG1Backend",
        [list(rig1_riuso_risultato_locale), len(rig1_riuso_risultato_locale)],
    ))
    corpo_t0_riuso = len(t0z1_riuso_risultato_locale) - 174 + 25
    istruzioni_rig_riuso = len(rig1_riuso_risultato_locale) - 209 + 40
    chiamata_finale_rig_riuso = istruzioni_rig_riuso + 153
    if (
        len(t0z1_riuso_risultato_locale) != 1032
        or len(rig1_riuso_risultato_locale) != 1198
        or len(talo_riuso_risultato_locale) != 1812
        or hashlib.sha256(t0z1_riuso_risultato_locale).hexdigest()
        != "e03abdacb2904e42242fd6279aecb1008bbe645c27d80e661c0c89374a7ec8e6"
        or hashlib.sha256(rig1_riuso_risultato_locale).hexdigest()
        != "f5feee0efb3789586623d2682ad3a4fb6c2b048c6cfcc0b2f586c9f90dc145b4"
        or hashlib.sha256(talo_riuso_risultato_locale).hexdigest()
        != "31cc51495a09bf2c6a95f44c2298c6a72f15cab6b9b29f8fc23c99aee5b96813"
        or t0z1_riuso_risultato_locale[corpo_t0_riuso:corpo_t0_riuso + 4]
        != bytes((18, 1, 4, 0))
        or int.from_bytes(
            t0z1_riuso_risultato_locale[corpo_t0_riuso + 45:corpo_t0_riuso + 49],
            "little",
        ) != 100
        or t0z1_riuso_risultato_locale[
            corpo_t0_riuso + 123:corpo_t0_riuso + 127
        ] != bytes((19, 4, 2, 0))
        or t0z1_riuso_risultato_locale[
            corpo_t0_riuso + 137:corpo_t0_riuso + 141
        ] != bytes((19, 4, 2, 0))
        or u16(rig1_riuso_risultato_locale, istruzioni_rig_riuso - 2) != 9
        or u16(rig1_riuso_risultato_locale, istruzioni_rig_riuso + 44) != 11
        or u16(rig1_riuso_risultato_locale, istruzioni_rig_riuso + 73) != 11
        or u16(rig1_riuso_risultato_locale, chiamata_finale_rig_riuso + 9) != 11
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_riuso_risultato_locale), len(t0z1_riuso_risultato_locale)],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_riuso_risultato_locale), len(rig1_riuso_risultato_locale)],
        ) != 1
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_riuso_risultato_locale), len(rig1_riuso_risultato_locale)],
        ) != 1
        or interprete.call(
            "RisorseRIGB",
            [list(rig1_riuso_risultato_locale), len(rig1_riuso_risultato_locale)],
        ) != 1
    ):
        print("FAIL: riuso del risultato locale non canonico", file=sys.stderr)
        return 1
    for sorgente_ostile in (
        sorgente_riuso_risultato_locale.replace(
            b"sia r: RisultatoIntero", b"sia r: Intero", 1
        ),
        sorgente_riuso_risultato_locale.replace(b"), r, recupera", b"), x, recupera", 1),
        sorgente_riuso_risultato_locale.replace(b"recupera(r, 1)", b"recupera(x, 1)", 1),
        sorgente_riuso_risultato_locale.replace(b"recupera(r, 1)", b"recupera(r, 0)", 1),
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print("FAIL: riuso del risultato locale sorgente ostile accettato", file=sys.stderr)
            return 1
    for posizione, valore in (
        (corpo_t0_riuso + 126, 1),
        (corpo_t0_riuso + 140, 1),
    ):
        mutato = bytearray(t0z1_riuso_risultato_locale)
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
            print("FAIL: riuso del risultato locale T0Z1 ostile accettato", file=sys.stderr)
            return 1
    for posizione, valore in (
        (istruzioni_rig_riuso + 73, 10),
        (chiamata_finale_rig_riuso + 9, 8),
    ):
        mutato = bytearray(rig1_riuso_risultato_locale)
        mutato[posizione:posizione + 2] = valore.to_bytes(2, "little")
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "ValidaRIG1Semantica", [list(mutato), len(mutato)]
            ) != 0
        ):
            print("FAIL: riuso del risultato locale RIG1 ostile accettato", file=sys.stderr)
            return 1

    sorgente_inoltro_risultato_locale = (
        SORGENTE_OSSERVAZIONI_FASE_INOLTRO_RISULTATO_LOCALE.read_bytes()
    )
    esito_inoltro_risultato_locale = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [
            list(sorgente_inoltro_risultato_locale),
            len(sorgente_inoltro_risultato_locale),
        ],
    )
    if interprete.call("ErroreRisultatoF0", [esito_inoltro_risultato_locale]) != 0:
        print("FAIL: inoltro intermedio del risultato locale rifiutato", file=sys.stderr)
        return 1
    t0z1_inoltro_risultato_locale = bytes(
        interprete.call("DatiRisultatoF0", [esito_inoltro_risultato_locale])
    )
    rig1_inoltro_risultato_locale = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z1_inoltro_risultato_locale), len(t0z1_inoltro_risultato_locale)],
    ))
    talo_inoltro_risultato_locale = bytes(interprete.call(
        "TalecRIG1Backend",
        [list(rig1_inoltro_risultato_locale), len(rig1_inoltro_risultato_locale)],
    ))
    principale_t0_inoltro = 903
    corpo_t0_inoltro = principale_t0_inoltro + 25
    inoltratore_rig = 989
    istruzioni_inoltratore_rig = 1038
    principale_rig_inoltro = 1046
    istruzioni_principale_rig_inoltro = principale_rig_inoltro + 40
    chiamata_inoltro_rig = istruzioni_principale_rig_inoltro + 72
    if (
        len(t0z1_inoltro_risultato_locale) != 1089
        or len(rig1_inoltro_risultato_locale) != 1264
        or len(talo_inoltro_risultato_locale) != 1943
        or hashlib.sha256(t0z1_inoltro_risultato_locale).hexdigest()
        != "5d1035569cff52d6d2f0e42755f650423d9fd2466a1d30690f9be3ed4c307a8b"
        or hashlib.sha256(rig1_inoltro_risultato_locale).hexdigest()
        != "be98422cc59b22492fb2484af6e76b207cdd53fa4aed986da37cd69f7a894677"
        or hashlib.sha256(talo_inoltro_risultato_locale).hexdigest()
        != "5953fe59093cec844943948d3b28b6d18d6d2d0894f47f380ca10478fa8e9e61"
        or t0z1_inoltro_risultato_locale[858:863]
        != bytes((1, 45, 0, 0, 0))
        or t0z1_inoltro_risultato_locale[899:903]
        != bytes((11, 4, 1, 0))
        or int.from_bytes(
            t0z1_inoltro_risultato_locale[corpo_t0_inoltro + 45:corpo_t0_inoltro + 49],
            "little",
        ) != 112
        or t0z1_inoltro_risultato_locale[
            corpo_t0_inoltro + 123:corpo_t0_inoltro + 139
        ] != bytes((12, 4, 7, 0, 1, 4, 4, 1, 4, 0, 0, 0, 19, 4, 2, 0))
        or u16(rig1_inoltro_risultato_locale, 4) != 9
        or rig1_inoltro_risultato_locale[inoltratore_rig:inoltratore_rig + 5]
        != bytes((1, 57, 0, 0, 0))
        or rig1_inoltro_risultato_locale[
            istruzioni_inoltratore_rig:istruzioni_inoltratore_rig + 8
        ] != bytes((1, 0, 0, 4, 0, 9, 0, 0))
        or rig1_inoltro_risultato_locale[chiamata_inoltro_rig] != 6
        or u16(rig1_inoltro_risultato_locale, chiamata_inoltro_rig + 1) != 5
        or u16(rig1_inoltro_risultato_locale, chiamata_inoltro_rig + 4) != 7
        or u16(rig1_inoltro_risultato_locale, chiamata_inoltro_rig + 7) != 11
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_inoltro_risultato_locale), len(t0z1_inoltro_risultato_locale)],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_inoltro_risultato_locale), len(rig1_inoltro_risultato_locale)],
        ) != 1
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_inoltro_risultato_locale), len(rig1_inoltro_risultato_locale)],
        ) != 1
        or interprete.call(
            "RisorseRIGB",
            [list(rig1_inoltro_risultato_locale), len(rig1_inoltro_risultato_locale)],
        ) != 1
    ):
        print("FAIL: inoltro intermedio del risultato locale non canonico", file=sys.stderr)
        return 1
    for sorgente_ostile in (
        sorgente_inoltro_risultato_locale.replace(
            b"esito: RisultatoIntero", b"dato: RisultatoIntero", 1
        ),
        sorgente_inoltro_risultato_locale.replace(
            b"esito: RisultatoIntero", b"esito: Intero", 1
        ),
        sorgente_inoltro_risultato_locale.replace(
            b"restituisce esito.", b"restituisce altro.", 1
        ),
        sorgente_inoltro_risultato_locale.replace(
            b"inoltraDiagnostica(r)", b"inoltraDiagnostica(x)", 1
        ),
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print("FAIL: inoltro intermedio sorgente ostile accettato", file=sys.stderr)
            return 1
    for posizione in (863, 892, 893, 900, 902, 1053, 1066):
        mutato = bytearray(t0z1_inoltro_risultato_locale)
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
            print("FAIL: inoltro intermedio T0Z1 ostile accettato", file=sys.stderr)
            return 1
    for posizione in (1016, 1017, 1038, 1044, 1158, 1162, 1165):
        mutato = bytearray(rig1_inoltro_risultato_locale)
        mutato[posizione] = 1 if mutato[posizione] != 1 else 2
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "ValidaRIG1Semantica", [list(mutato), len(mutato)]
            ) != 0
        ):
            print("FAIL: inoltro intermedio RIG1 ostile accettato", file=sys.stderr)
            return 1

    sorgente_due_risultati_locali = (
        SORGENTE_OSSERVAZIONI_FASE_DUE_RISULTATI_LOCALI.read_bytes()
    )
    esito_due_risultati_locali = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_due_risultati_locali), len(sorgente_due_risultati_locali)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_due_risultati_locali]) != 0:
        print("FAIL: due risultati locali distinti rifiutati", file=sys.stderr)
        return 1
    t0z1_due_risultati_locali = bytes(
        interprete.call("DatiRisultatoF0", [esito_due_risultati_locali])
    )
    rig1_due_risultati_locali = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z1_due_risultati_locali), len(t0z1_due_risultati_locali)],
    ))
    talo_due_risultati_locali = bytes(interprete.call(
        "TalecRIG1Backend",
        [list(rig1_due_risultati_locali), len(rig1_due_risultati_locali)],
    ))
    if (
        len(t0z1_due_risultati_locali) != 1138
        or len(rig1_due_risultati_locali) != 1284
        or len(talo_due_risultati_locali) != 1975
        or hashlib.sha256(t0z1_due_risultati_locali).hexdigest()
        != "52a7ad4812bc9b686f8a7cee320dc33a2722314c2badae0de525e5a6788d8e28"
        or hashlib.sha256(rig1_due_risultati_locali).hexdigest()
        != "727559cead430017798067b34df333e6269f002eabd1e522a41dea33d0e1725a"
        or hashlib.sha256(talo_due_risultati_locali).hexdigest()
        != "fc4d95c74bbc002331bd92c4697497e4c4b1465d1970505245592b7c5affad71"
        or u16(t0z1_due_risultati_locali, 4) != 9
        or t0z1_due_risultati_locali[928:932] != bytes((18, 1, 4, 0))
        or t0z1_due_risultati_locali[977:981] != bytes((18, 1, 4, 1))
        or t0z1_due_risultati_locali[1100:1116]
        != bytes((12, 4, 7, 0, 1, 4, 4, 1, 4, 0, 0, 0, 19, 4, 2, 1))
        or rig1_due_risultati_locali[1158:1167]
        != bytes((6, 7, 0, 1, 0, 0, 1, 6, 0))
        or rig1_due_risultati_locali[1167:1178]
        != bytes((6, 8, 0, 4, 2, 0, 2, 1, 0, 7, 0))
        or rig1_due_risultati_locali[1178:1187]
        != bytes((6, 5, 0, 4, 7, 0, 1, 8, 0))
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_due_risultati_locali), len(t0z1_due_risultati_locali)],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_due_risultati_locali), len(rig1_due_risultati_locali)],
        ) != 1
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_due_risultati_locali), len(rig1_due_risultati_locali)],
        ) != 1
        or interprete.call(
            "RisorseRIGB",
            [list(rig1_due_risultati_locali), len(rig1_due_risultati_locali)],
        ) != 1
    ):
        print("FAIL: due risultati locali distinti non canonici", file=sys.stderr)
        return 1
    for sorgente_ostile in (
        sorgente_due_risultati_locali.replace(
            b"sia s: RisultatoIntero", b"sia r: RisultatoIntero", 1
        ),
        sorgente_due_risultati_locali.replace(
            b"inoltraDiagnostica(s)", b"inoltraDiagnostica(r)", 1
        ),
        sorgente_due_risultati_locali.replace(
            b"recupera(r, 1)", b"recupera(s, 1)", 1
        ),
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print("FAIL: due risultati locali sorgente ostili accettati", file=sys.stderr)
            return 1
    for posizione in (930, 980, 987, 1103, 1115):
        mutato = bytearray(t0z1_due_risultati_locali)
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
            print("FAIL: due risultati locali T0Z1 ostili accettati", file=sys.stderr)
            return 1
    for posizione in (1163, 1172, 1185):
        mutato = bytearray(rig1_due_risultati_locali)
        mutato[posizione] = 1 if mutato[posizione] != 1 else 2
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "ValidaRIG1Semantica", [list(mutato), len(mutato)]
            ) != 0
        ):
            print("FAIL: due risultati locali RIG1 ostili accettati", file=sys.stderr)
            return 1
    print(
        "OK  due risultati locali distinti conservano produttori e usi "
        "separati; T0Z1/RIG1/TALO 1.138/1.284/1.975 byte e undici forme "
        "ostili rifiutate"
    )

    sorgente_politica_risultati = (
        SORGENTE_OSSERVAZIONI_FASE_POLITICA_RISULTATI.read_bytes()
    )
    esito_politica_risultati = interprete.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_politica_risultati), len(sorgente_politica_risultati)],
    )
    if interprete.call("ErroreRisultatoF0", [esito_politica_risultati]) != 0:
        print("FAIL: politica finale dei risultati rifiutata", file=sys.stderr)
        return 1
    t0z1_politica_risultati = bytes(
        interprete.call("DatiRisultatoF0", [esito_politica_risultati])
    )
    rig1_politica_risultati = bytes(interprete.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z1_politica_risultati), len(t0z1_politica_risultati)],
    ))
    talo_politica_risultati = bytes(interprete.call(
        "TalecRIG1Backend",
        [list(rig1_politica_risultati), len(rig1_politica_risultati)],
    ))
    if (
        len(t0z1_politica_risultati) != 1136
        or len(rig1_politica_risultati) != 1297
        or len(talo_politica_risultati) != 2023
        or hashlib.sha256(t0z1_politica_risultati).hexdigest()
        != "f011ccc0ef4180988bfd2e3a3fae64492b31cd817203532699f66bb87468e4e5"
        or hashlib.sha256(rig1_politica_risultati).hexdigest()
        != "b5a0ba87cf1b99bac537154496565b2c02110e57919979aba4b21e19e4800d92"
        or hashlib.sha256(talo_politica_risultati).hexdigest()
        != "2029cdc8965db03002c34da2e29df00c77c908c6ead473b523403b59d9a89b18"
        or u16(t0z1_politica_risultati, 4) != 9
        or u16(rig1_politica_risultati, 4) != 9
        or rig1_politica_risultati[512:533]
        != bytes((1, 24, 1, 0, 0, 7, 0, 99, 111, 109, 98, 105, 110, 97,
                  1, 3, 4, 4, 4, 1, 0))
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_politica_risultati), len(t0z1_politica_risultati)],
        ) != 1
        or interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_politica_risultati), len(rig1_politica_risultati)],
        ) != 1
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_politica_risultati), len(rig1_politica_risultati)],
        ) != 1
        or interprete.call(
            "RisorseRIGB",
            [list(rig1_politica_risultati), len(rig1_politica_risultati)],
        ) != 1
    ):
        print("FAIL: politica finale dei risultati non canonica", file=sys.stderr)
        return 1
    for sorgente_ostile in (
        sorgente_politica_risultati.replace(
            b"terzo:RisultatoIntero", b"terzo:Intero", 1
        ),
        sorgente_politica_risultati.replace(
            b"recupera(terzo, 1)", b"recupera(terzo, 2)", 1
        ),
        sorgente_politica_risultati.replace(b", r).", b", s).", 1),
        sorgente_politica_risultati.replace(
            b"inoltraDiagnostica(s), r", b"inoltraDiagnostica(r), s", 1
        ),
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print("FAIL: politica finale sorgente ostile accettata", file=sys.stderr)
            return 1
    for posizione in (531, 930, 1120):
        mutato = bytearray(t0z1_politica_risultati)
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
            print("FAIL: politica finale T0Z1 ostile accettata", file=sys.stderr)
            return 1
    for posizione in (530, 573, 1292):
        mutato = bytearray(rig1_politica_risultati)
        mutato[posizione] = 1 if mutato[posizione] != 1 else 2
        if (
            interprete.call(
                "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
                [list(mutato), len(mutato)],
            ) != 0
            or interprete.call(
                "ValidaRIG1Semantica", [list(mutato), len(mutato)]
            ) != 0
        ):
            print("FAIL: politica finale RIG1 ostile accettata", file=sys.stderr)
            return 1
    print(
        "OK  politica finale conserva tre somme tipate e ordinate; "
        "T0Z1/RIG1/TALO 1.136/1.297/2.023 byte e dieci forme ostili rifiutate"
    )

    for sorgente_ostile in (
        sorgente_parametrico.replace(b"seme: Intero", b"seme: Logico", 1),
        sorgente_parametrico.replace(b"sondaSintassi(1)", b"sondaSintassi()", 1),
        sorgente_parametrico.replace(b"sondaTipi(2)", b"sondaTipi(2, 3)", 1),
        sorgente_parametrico.replace(b"seme pi\xc3\xb9 2", b"1 pi\xc3\xb9 2", 1),
        sorgente_parametrico.replace(b"sia base: Intero", b"sia seme: Intero", 1),
    ):
        esito_ostile = interprete.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_ostile), len(sorgente_ostile)],
        )
        if interprete.call("ErroreRisultatoF0", [esito_ostile]) == 0:
            print("FAIL: firma o uso parametrico osservatore ostile accettato", file=sys.stderr)
            return 1
    t0z1_parametro_ostile = bytearray(t0z1_parametrico)
    riferimento_parametro = t0z1_parametro_ostile.find(bytes((11, 1, 1, 0)))
    if riferimento_parametro < 0:
        print("FAIL: riferimento parametro T0Z1 non trovato", file=sys.stderr)
        return 1
    t0z1_parametro_ostile[riferimento_parametro + 3] = 1
    if (
        interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiZ0",
            [list(t0z1_parametro_ostile), len(t0z1_parametro_ostile)],
        )
        != 0
        or interprete.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(t0z1_parametro_ostile), len(t0z1_parametro_ostile)],
        )
    ):
        print("FAIL: indice parametro T0Z1 ostile accettato", file=sys.stderr)
        return 1
    rig1_parametro_ostile = bytearray(rig1_parametrico)
    nome_primo_n = u16(rig1_parametro_ostile, 15)
    istruzioni_primo = 10 + 7 + nome_primo_n + 7 + 17
    if rig1_parametro_ostile[istruzioni_primo] != 1:
        print("FAIL: caricamento parametro RIG1 non trovato", file=sys.stderr)
        return 1
    rig1_parametro_ostile[istruzioni_primo + 4] = 1
    if (
        interprete.call(
            "EOsservazioniFaseCalcolateRisultatiInoltratiRIG0",
            [list(rig1_parametro_ostile), len(rig1_parametro_ostile)],
        )
        != 0
        or interprete.call(
            "ValidaRIG1Semantica",
            [list(rig1_parametro_ostile), len(rig1_parametro_ostile)],
        )
        != 0
    ):
        print("FAIL: indice parametro RIG1 ostile accettato", file=sys.stderr)
        return 1

    ri_seconda = bytes(
        interprete.call("TraduciTale0RiMinima", [list(forma), len(forma)])
    )
    if ri_seconda != ri:
        print("FAIL: serializzazione RIM1 non deterministica", file=sys.stderr)
        return 1

    print("OK  RIM1 canonica ed estesa candidata rappresentano quindici profili fino ai prestiti")
    print("OK  UTF-8 canonico accettato; byte fuori dominio e quattro classi illecite rifiutati")
    print("OK  lunghezza in esecuzione conservata nella chiamata; quattro errori di tipo/capacità rifiutati")
    print("OK  descrittore inoltrato su due chiamate; tre incompatibilità e firma RI scalare rifiutate")
    print("OK  prestito call-scoped e limite nominale 1…4; tredici forme sorgente e nove RI ostili rifiutate")
    print("OK  prodotto Seed ≡ oracolo; andata/ritorno TALE-0 byte-identici")
    print("OK  un solo ingresso riconosce quindici classi sorgente → RIM1 equivalenti ai percorsi diretti")
    print("OK  profilo illecito, disaccordo sorgente/profilo e sorgente errato → TFD1; variante RIM1 distinta")
    print("OK  parte posteriore parametrica consuma il confine RIM1 esterno")
    print("OK  parte posteriore RIM1 diretta; venti corruzioni producono diagnostiche TRD1")
    print("OK  dichiarazioni composte parametriche conservano nomi, indici risolti e dimensioni in T0Z1/RIG1; due errori di nome rifiutati")
    print("OK  tabella nominale riusata parametrizza due produttori locali; impronte T0Z1/RIG1 stabili e tre errori di nome rifiutati")
    print("OK  dichiarazioni raccolte prima dei corpi in 24 byte; commento escluso, corpo errato e priorità del duplicato verificati")
    print("OK  osservatori nominali parametrici conservano nomi, dimensioni e impronte T0Z1/RIG1; due errori di nome rifiutati")
    print("OK  tabella nominale completa conserva cinque simboli in T0Z1/RIG1; quattro errori di dichiarazione o riferimento rifiutati")
    print("OK  espressioni aritmetiche componibili negli osservatori → T0Z1/RIG1 deterministiche; sorgenti e RI ostili rifiutati")
    print("OK  un legame locale per osservatore è risolto una volta e riusabile; cinque sorgenti e tre RI ostili rifiutati")
    print("OK  due legami dipendenti per osservatore conservano ordine, dominanza e singola valutazione; sei sorgenti e due T0Z1 ostili rifiutati")
    print("OK  parametro Intero e due locali per osservatore attraversano T0Z1/RIG1; firme, uso e indici ostili rifiutati")
    print("OK  misura aritmetica chiusa piegata nel letterale T0Z1 canonico; underflow, overflow e nome libero rifiutati")
    print("OK  misura locale del chiamante conservata in T0Z1 e calcolata una volta in RIG1; riferimenti e riuso SSA verificati")
    print("OK  misura dipendente da un locale precedente conserva dominanza T0Z1 e riuso SSA minimo; otto sorgenti e cinque RI ostili rifiutati")
    print("OK  coordinatrice unaria e nomi strutturali conservano parametro, misura e involucro in T0Z1/RIG1/TALO; dodici sorgenti e sette RI ostili rifiutati")
    print("OK  sequenza locale parametrica della coordinatrice conserva le forme con zero o una misura; T0Z1/RIG1/TALO diretti e cinque casi ostili verificati")
    print("OK  ingresso strutturato della coordinatrice conserva vettore compatto e accesso totalizzato; T0Z1/RIG1/TALO e dodici corruzioni o sorgenti ostili verificati")
    print("OK  ingresso prodotto dal secondo osservatore compone due chiamate canoniche; T0Z1/RIG1/TALO e sette corruzioni o sorgenti ostili verificati")
    print("OK  fase produttrice scelta nominalmente fra due osservatori; indice T0Z1/RIG1 e cinque forme ostili verificati")
    print("OK  procedura produttrice di fase distinta; ruolo e indici T0Z1/RIG1/TALO, cinque sorgenti e otto RI ostili verificati")
    print("OK  uscita strutturata della fase distinta; costruzione, proiezione e inoltro T0Z1/RIG1/TALO, sei sorgenti e sette artefatti ostili verificati")
    print("OK  due componenti della fase percorrono verifiche distinte e la prima alimenta il ripiego; T0Z1/RIG1/TALO, quattro sorgenti e cinque artefatti ostili verificati")
    print("OK  la coordinatrice conserva un esito diagnostico composto fino all'involucro; T0Z1/RIG1/TALO, quattro sorgenti e sei artefatti ostili verificati")
    print("OK  totalizzazione distinta nel chiamante con esito neutro esplicito; T0Z1/RIG1/TALO, quattro sorgenti e cinque artefatti ostili verificati")
    print("OK  carico diagnostico calcolato da una procedura e totalizzato nel chiamante; T0Z1/RIG1/TALO, quattro sorgenti e cinque artefatti ostili verificati")
    print("OK  ripiego finale calcolato da una seconda procedura e totalizzato nel chiamante; T0Z1/RIG1/TALO, quattro sorgenti e cinque artefatti ostili verificati")
    print("OK  esito secondario prodotto dal verificatore binario nominato; T0Z1/RIG1/TALO, quattro sorgenti e sei artefatti ostili verificati")
    print("OK  ripiego prodotto dal secondo verificatore e recuperato con unione esplicita; T0Z1/RIG1/TALO, quattro sorgenti e otto artefatti ostili verificati")
    print("OK  ripiego verificato legato localmente e riusato per indice SSA; T0Z1/RIG1/TALO, quattro sorgenti e otto artefatti ostili verificati")
    print("OK  risultato locale riusato come argomento e scrutinio; T0Z1/RIG1/TALO, quattro sorgenti e quattro artefatti ostili verificati")
    print("OK  risultato locale attraversa una procedura identità prima del consumo; T0Z1/RIG1/TALO, quattro sorgenti e quattordici artefatti ostili verificati")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

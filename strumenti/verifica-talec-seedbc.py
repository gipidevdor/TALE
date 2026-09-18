#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""verifica-talec-seedbc.py — F2b-7…F2b-11: emit strutturato ≡ golden commitati.

Oracolo host (PNT-0010 analogia): --talec / --talec-talo / fixture abbassa-*
devono riprodurre i .seedbc.bin senza scrivere. NON è seed-vm.
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EMIT = ROOT / "strumenti" / "seed-emit-strutturato.py"
EMBED = ROOT / "strumenti" / "genera-abbassa-fixture-embed.py"


def _load(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"impossibile caricare {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[path.stem] = mod
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    print("verifica-talec-seedbc — emit strutturato ≡ golden (F2b-7…11; ≠ VM)")
    em = _load(EMIT)
    err = 0

    sorgente_frontend = (
        ROOT / "src/seed/talec-funzioni-frontend.seed"
    ).read_text(encoding="utf-8")
    inizio_componibile = sorgente_frontend.index(
        "procedura TalecTale0ParteAnterioreComponibileEsterna("
    )
    fine_componibile = sorgente_frontend.index(
        "\nprocedura ", inizio_componibile + 1
    )
    corpo_componibile = sorgente_frontend[inizio_componibile:fine_componibile]
    if "TalecRIG1" in corpo_componibile:
        print(
            "FAIL: la parte anteriore componibile attiva abbassa ancora a RIG1",
            file=sys.stderr,
        )
        err = 1
    else:
        print("OK  parte anteriore componibile termina al confine T0Z1 PNT-0443")

    marcatori_parametrici = (
        "procedura PrefissoRisultatoCompostoParametricoF0(",
        "procedura DocumentoRisultatoCompostoAttraversoUnioneNomiZ0(",
        "procedura DocumentoRisultatoCompostoAttraversoUnioneNomiRIG0(",
        "procedura DocumentoDueRisultatiLocaliCompostiNomiZ0(",
        "procedura DocumentoDueRisultatiLocaliCompostiNomiRIG0(",
        "procedura NodoSommaLetteraliZ0(",
        "procedura ConflittoTabellaNominaleF0(",
        "procedura RisolviTabellaNominaleF0(",
        "procedura RaccogliDichiarazioniDueRisultatiF0(",
        "procedura LeggiCorpoProduttoreDueRisultatiF0(",
        "procedura LeggiCorpoPrincipaleDueRisultatiF0(",
        "procedura LeggiOsservazioneFaseCalcolataNomeF0(",
        "procedura DocumentoOsservazioniFaseCalcolateRisultatiInoltratiEspressioniTuttiNomiZ0(",
        "procedura DocumentoOsservazioniFaseCalcolateRisultatiInoltratiEspressioniTuttiNomiRIG0(",
        "procedura EspressioneAritmeticaOsservazioneValidaZ0(",
        "procedura EspressioneAritmeticaOsservazioneContieneParametroZ0(",
        "procedura EspressioneOsservazioneConLocaliValidaZ0(",
        "procedura ProceduraInteroProduceInteroRIG0(",
        "procedura ProceduraPrincipaleOsservazioniFaseParametricheRIG0(",
        "procedura PiegaEspressioneAritmeticaChiusaF0(",
        "procedura DocumentoOsservazioniFaseMisuraLocaleZ0(",
        "procedura ProceduraPrincipaleOsservazioniFaseMisuraLocaleRIG0(",
        "procedura DocumentoOsservazioniFaseMisuraLocaleRIG0(",
        "procedura DocumentoOsservazioniFaseMisuraParametroChiamanteZ0(",
        "procedura RegistroOsservazioneAritmeticaZ0(",
        "procedura RegistroCoordinatriceOsservazioniFaseZ0(",
        "procedura ConcludiOsservazioniFaseMisuraParametroChiamanteFrontendF0(",
        "procedura TalecOsservazioniFaseMisuraParametroChiamanteDirettoFrontend(",
        "procedura ProceduraOsservazioneAritmeticaDaT0ZRIG0(",
        "procedura ProcedureOsservazioniFaseMisuraParametroChiamanteRIG0(",
        "procedura DocumentoOsservazioniFaseMisuraParametroChiamanteRIG0(",
        "procedura NodoIngressoStrutturatoCoordinatriceZ0(",
        "procedura EOsservazioniFaseCoordinatriceZ0(",
        "procedura DocumentoOsservazioniFaseCalcolateRisultatiInoltratiNomiZ0(",
        "procedura DocumentoOsservazioniFaseCalcolateRisultatiInoltratiNomiRIG0(",
        "procedura RegistroFaseStrutturataZ0(",
        "procedura RegistroCoordinatriceStrutturataZ0(",
        "procedura RegistroCoordinatriceDueComponentiZ0(",
        "procedura RegistroCoordinatriceEsitoDiagnosticoZ0(",
        "procedura ProceduraFaseStrutturataRIG0(",
        "procedura ProceduraCoordinatriceStrutturataRIG0(",
        "procedura ProceduraCoordinatriceDueComponentiRIG0(",
        "procedura ProceduraCoordinatriceEsitoDiagnosticoRIG0(",
        "procedura ProceduraPrincipaleEsitoDiagnosticoRIG0(",
        "procedura ProceduraPrincipaleTotalizzazioneDistintaRIG0(",
        "procedura DopoChiamataVerificataTotalizzazioneF0(",
        "procedura Pack512F0(",
        "procedura RipetiByteF0(",
        "procedura EspandiSorgenteF0(",
        "procedura DopoInoltroRisultatoLocaleF0(",
        "procedura ProceduraInoltroRisultatoLocaleRIG0(",
        "procedura ProceduraPoliticaTreRisultatiRIG0(",
        "procedura ProceduraPrincipalePoliticaRisultatiRIG0(",
        "procedura EProcedureOsservazioniFaseStrutturataRIG0(",
        "procedura TalecTale0InoltroDueRisultatiCompostiEsterna(",
        "procedura TalecTale0RipiegoScalareInoltroDueRisultatiCompostiEsterna(",
        "procedura TalecTale0VerificheParametricheRisultatiInoltratiEsterna(",
        "procedura TalecTale0VerificheFaseAttesoOsservatoRisultatiInoltratiEsterna(",
    )
    mancanti_parametrici = [
        marcatore
        for marcatore in marcatori_parametrici
        if marcatore not in sorgente_frontend
    ]
    if mancanti_parametrici:
        print(
            "FAIL: costruzione composta parametrica PNT-0444/0475 incompleta",
            file=sys.stderr,
        )
        err = 1
    else:
        print("OK  dichiarazioni, corpi, osservatori, espressioni, parametri, legami, misure, sequenze locali e politica dei risultati sono separati o parametrici PNT-0444…0479")

    sorgente_osservazioni_fase = (
        ROOT
        / "docs/normativa/vettori/nucleo-semantico/"
        "osservazioni-fase-calcolate-risultati-inoltrati.tale"
    ).read_bytes()
    try:
        involucro_osservazioni_fase = em.emit_talec_funzioni_frontend(
            write=False,
            verbose=False,
            ingresso=(
                "TalecTale0OsservazioniFaseCalcolateRisultatiInoltratiDiretto"
            ),
            input_sorgente=sorgente_osservazioni_fase,
        )
    except RuntimeError as exc:
        print(
            "FAIL: involucro storico delle osservazioni di fase oltre "
            f"FILE_CAP: {exc}",
            file=sys.stderr,
        )
        err = 1
    else:
        if len(involucro_osservazioni_fase) != 64_922:
            print(
                "FAIL: involucro storico delle osservazioni di fase "
                "diverso da 64.922 byte",
                file=sys.stderr,
            )
            err = 1
        else:
            print(
                "OK  involucro storico delle osservazioni di fase "
                "compattato entro FILE_CAP (64.922 byte)"
            )

    try:
        rig1_migrata = em.emit_talec_rig1(
            write=False,
            verbose=False,
            ingresso="TalecRIG1ProdottoCentraleMigratoCanone",
        )
    except RuntimeError as exc:
        print(
            f"FAIL: prodotto RIG1 centrale migrato oltre FILE_CAP: {exc}",
            file=sys.stderr,
        )
        err = 1
    else:
        print(
            "OK  prodotto RIG1 centrale migrato entro FILE_CAP "
            f"({len(rig1_migrata)} byte)"
        )

    coordinatore = (ROOT / "strumenti/talec.py").read_text(encoding="utf-8")
    if coordinatore.count("= abbassa_tale0(") != 6:
        print(
            "FAIL: i sei percorsi T0Z1 non condividono l'abbassatore",
            file=sys.stderr,
        )
        err = 1
    else:
        print("OK  un solo adattatore trasferisce le sei T0Z1 candidate a RIG1")

    want_talec = (ROOT / "src/seed/talec.seedbc.bin").read_bytes()
    got_talec = em.emit_talec(write=False, verbose=False)
    if len(got_talec) > 0x10000:
        print(
            f"FAIL: emit --talec {len(got_talec)} B > FILE_CAP 65536",
            file=sys.stderr,
        )
        err = 1
    elif got_talec != want_talec:
        print("FAIL: emit --talec ≠ talec.seedbc.bin", file=sys.stderr)
        err = 1
    else:
        print(f"OK  emit --talec ≡ talec.seedbc.bin ({len(want_talec)} byte)")

    want_talo = (ROOT / "src/seed/talec-talo.seedbc.bin").read_bytes()
    got_talo = em.emit_talec_talo(write=False, verbose=False)
    if len(got_talo) > 0x10000:
        print(
            f"FAIL: emit --talec-talo {len(got_talo)} B > FILE_CAP 65536",
            file=sys.stderr,
        )
        err = 1
    elif got_talo != want_talo:
        print("FAIL: emit --talec-talo ≠ talec-talo.seedbc.bin", file=sys.stderr)
        err = 1
    else:
        print(f"OK  emit --talec-talo ≡ talec-talo.seedbc.bin ({len(want_talo)} byte)")

    for nome, emetti in (
        ("talec-ri-minima", em.emit_talec_ri_minima),
        ("talec-ri-minima-frontend", em.emit_talec_ri_minima_frontend),
        ("talec-ri-minima-backend-e2e", em.emit_talec_ri_minima_backend_e2e),
        ("talec-ri-minima-e2e", em.emit_talec_ri_minima_e2e),
        ("talec-parte-anteriore", em.emit_talec_parte_anteriore),
        ("talec-parte-anteriore-componibile", em.emit_talec_parte_anteriore_componibile),
        ("talec-parte-anteriore-scalare", em.emit_talec_parte_anteriore_scalare),
        ("talec-moduli-rig1", em.emit_talec_moduli_rig1),
        ("talec-interfaccia-pubblica", em.emit_talec_interfaccia_pubblica),
        ("talec-oggetto-libreria-interfaccia", em.emit_talec_oggetto_libreria_interfaccia),
        ("talec-oggetto-principale-interfaccia", em.emit_talec_oggetto_principale_interfaccia),
        ("taleld-interfaccia-pubblica", em.emit_taleld_interfaccia_pubblica),
        (
            "talec-oggetto-principale-tre-interfaccia",
            em.emit_talec_oggetto_principale_tre_interfaccia,
        ),
        (
            "talec-oggetto-matematica-tre-interfaccia",
            em.emit_talec_oggetto_matematica_tre_interfaccia,
        ),
        (
            "talec-oggetto-principale-transitivo-interfaccia",
            em.emit_talec_oggetto_principale_transitivo_interfaccia,
        ),
        (
            "taleld-tre-interfaccia-pubblica",
            em.emit_taleld_tre_interfaccia_pubblica,
        ),
        (
            "talec-oggetto-principale-diamante-interfaccia",
            em.emit_talec_oggetto_principale_diamante_interfaccia,
        ),
        (
            "taleld-diamante-interfaccia-pubblica",
            em.emit_taleld_diamante_interfaccia_pubblica,
        ),
        (
            "taleld-crea-pacchetto-interfaccia-pubblica",
            em.emit_taleld_crea_pacchetto_interfaccia_pubblica,
        ),
        (
            "taleld-pacchetto-interfaccia-pubblica",
            em.emit_taleld_pacchetto_interfaccia_pubblica,
        ),
        ("talec-ri-estesa-frontend", em.emit_talec_ri_estesa_frontend),
        ("talec-ri-estesa-backend-e2e", em.emit_talec_ri_estesa_backend_e2e),
        ("taleld-pacchetto-topologico-cinque", em.emit_taleld_pacchetto_topologico_cinque),
        ("taleld-emissione-generale-cinque", em.emit_taleld_emissione_generale_cinque),
        ("taleld-emissione-generale-due", em.emit_taleld_emissione_generale_due),
        ("taleld-emissione-generale-tre", em.emit_taleld_emissione_generale_tre),
        ("taleld-emissione-generale", em.emit_taleld_emissione_generale),
        ("taleld-pacchetto-topologico-due", em.emit_taleld_pacchetto_topologico_due),
        ("taleld-pacchetto-topologico-tre", em.emit_taleld_pacchetto_topologico_tre),
        ("taleld-pacchetto-topologico", em.emit_taleld_pacchetto_topologico),
        ("taleld-piano-parametrico-due", em.emit_taleld_piano_parametrico_due),
        ("taleld-piano-parametrico-tre", em.emit_taleld_piano_parametrico_tre),
        ("taleld-piano-parametrico", em.emit_taleld_piano_parametrico),
        ("taleld-ordinamento-topologico", em.emit_taleld_ordinamento_topologico),
        ("taleld-grafo-metadati", em.emit_taleld_grafo_metadati),
        ("taleld-pacchetto-parametrico-due", em.emit_taleld_pacchetto_parametrico_due),
        ("taleld-pacchetto-parametrico-tre", em.emit_taleld_pacchetto_parametrico_tre),
        ("taleld-pacchetto-parametrico", em.emit_taleld_pacchetto_parametrico),
        ("taleld-pacchetto-oggetti", em.emit_taleld_pacchetto_oggetti),
        ("taleld-ordine-oggetti", em.emit_taleld_ordine_oggetti),
        ("talec-grafo-diamante", em.emit_talec_grafo_diamante),
        ("talec-principale-diamante", em.emit_talec_principale_diamante),
        ("talec-calcolo-diamante", em.emit_talec_calcolo_diamante),
        ("talec-interfaccia-calcolo-diamante", em.emit_talec_interfaccia_calcolo_diamante),
        ("talec-dipendenza-transitiva", em.emit_talec_dipendenza_transitiva),
        ("talec-principale-transitivo", em.emit_talec_principale_transitivo),
        ("talec-matematica-transitiva", em.emit_talec_matematica_transitiva),
        ("talec-interfaccia-matematica-transitiva", em.emit_talec_interfaccia_matematica_transitiva),
        ("talec-tre-moduli", em.emit_talec_tre_moduli),
        ("talec-principale-tre", em.emit_talec_principale_tre),
        ("talec-interfaccia-matematica-tre", em.emit_talec_interfaccia_matematica_tre),
        ("talec-interfaccia-algebra-tre", em.emit_talec_interfaccia_algebra_tre),
        ("talec-moduli-firma-binaria", em.emit_talec_moduli_firma_binaria),
        ("talec-principale-firma-binaria", em.emit_talec_principale_firma_binaria),
        ("talec-interfaccia-firme-binarie", em.emit_talec_interfaccia_firme_binarie),
        ("talec-moduli-firma-nullaria", em.emit_talec_moduli_firma_nullaria),
        ("talec-principale-firma-nullaria", em.emit_talec_principale_firma_nullaria),
        ("talec-interfaccia-firme", em.emit_talec_interfaccia_firme),
        ("talec-moduli-importi-parametrici", em.emit_talec_moduli_importi_parametrici),
        ("talec-principale-un-importo", em.emit_talec_principale_un_importo),
        ("talec-moduli-codegen-interfaccia", em.emit_talec_moduli_codegen_interfaccia),
        ("talec-principale-importi-invertiti", em.emit_talec_principale_importi_invertiti),
        ("talec-moduli-interfaccia-e2e", em.emit_talec_moduli_interfaccia_e2e),
        ("talec-principale-da-interfaccia", em.emit_talec_principale_da_interfaccia),
        ("talec-interfaccia-matematica", em.emit_talec_interfaccia_matematica),
        ("talec-moduli-multipli-e2e", em.emit_talec_moduli_multipli_e2e),
        ("talec-modulo-principale-multiplo", em.emit_talec_modulo_principale_multiplo),
        ("talec-modulo-libreria-multipla", em.emit_talec_modulo_libreria_multipla),
        ("talec-moduli-sorgente-e2e", em.emit_talec_moduli_sorgente_e2e),
        ("talec-modulo-principale-sorgente", em.emit_talec_modulo_principale_sorgente),
        ("talec-modulo-libreria-sorgente", em.emit_talec_modulo_libreria_sorgente),
        ("taleld-moduli", em.emit_taleld_moduli),
        ("talec-modulo-principale", em.emit_talec_modulo_principale),
        ("talec-modulo-libreria", em.emit_talec_modulo_libreria),
        ("talec-doppio-prestito-e2e", em.emit_talec_doppio_prestito_e2e),
        ("talec-doppio-prestito-frontend", em.emit_talec_doppio_prestito_frontend),
        ("talec-prestiti-e2e", em.emit_talec_prestiti_e2e),
        ("talec-prestiti-frontend", em.emit_talec_prestiti_frontend),
        ("talec-memoria-e2e", em.emit_talec_memoria_e2e),
        ("talec-memoria-frontend", em.emit_talec_memoria_frontend),
        ("talec-passaggio-aggregati-e2e", em.emit_talec_passaggio_aggregati_e2e),
        ("talec-passaggio-aggregati-frontend", em.emit_talec_passaggio_aggregati_frontend),
        ("talec-aggregati-e2e", em.emit_talec_aggregati_e2e),
        ("talec-aggregati-frontend", em.emit_talec_aggregati_frontend),
        ("talec-dati-e2e", em.emit_talec_dati_e2e),
        ("talec-dati-frontend", em.emit_talec_dati_frontend),
        ("talec-iterazione-e2e", em.emit_talec_iterazione_e2e),
        ("talec-iterazione-frontend", em.emit_talec_iterazione_frontend),
        ("talec-controllo-e2e", em.emit_talec_controllo_e2e),
        ("talec-controllo-frontend", em.emit_talec_controllo_frontend),
        ("talec-selezione-e2e", em.emit_talec_selezione_e2e),
        ("talec-selezione-frontend", em.emit_talec_selezione_frontend),
        ("talec-variabili-e2e", em.emit_talec_variabili_e2e),
        ("talec-variabili-frontend", em.emit_talec_variabili_frontend),
        ("talec-funzioni-e2e", em.emit_talec_funzioni_e2e),
        ("talec-funzioni-frontend", em.emit_talec_funzioni_frontend),
        ("talec-funzioni", em.emit_talec_funzioni),
        ("talec-funzioni-macho", em.emit_talec_funzioni_macho),
    ):
        want = (ROOT / f"src/seed/{nome}.seedbc.bin").read_bytes()
        got = emetti(write=False, verbose=False)
        if got != want or len(got) > 0x10000:
            print(f"FAIL: emit --{nome} ≠ golden o oltre FILE_CAP", file=sys.stderr)
            err = 1
        else:
            print(f"OK  emit --{nome} ≡ {nome}.seedbc.bin ({len(want)} byte)")

    ri_path = ROOT / "docs/normativa/vettori/ri-minima/controllo.rim1.hex"
    ri_esterna = bytes.fromhex(ri_path.read_text(encoding="utf-8"))
    try:
        em.emit_talec_ri_minima_backend_e2e(
            write=False, verbose=False, input_ri=b"\0" * 4097
        )
    except RuntimeError as exc:
        if "oltre 4096 byte" not in str(exc):
            print(f"FAIL: errore inatteso sul limite RIM1: {exc}", file=sys.stderr)
            err = 1
    else:
        print("FAIL: ingresso RIM1 oltre 4096 byte accettato", file=sys.stderr)
        err = 1
    try:
        sorgente_al_limite = em.emit_talec_parte_anteriore(
            write=False, verbose=False, input_source=b" " * 2048
        )
        if len(sorgente_al_limite) > 0x10000:
            print("FAIL: ingresso sorgente di 2048 byte oltre FILE_CAP", file=sys.stderr)
            err = 1
    except RuntimeError as exc:
        print(f"FAIL: ingresso sorgente di 2048 byte rifiutato: {exc}", file=sys.stderr)
        err = 1
    try:
        em.emit_talec_parte_anteriore(
            write=False, verbose=False, input_source=b" " * 2049
        )
    except RuntimeError as exc:
        if "oltre 2048 byte" not in str(exc):
            print(f"FAIL: errore inatteso sul limite sorgente: {exc}", file=sys.stderr)
            err = 1
    else:
        print("FAIL: ingresso sorgente oltre 2048 byte accettato", file=sys.stderr)
        err = 1
    try:
        sorgente_componibile_al_limite = em.emit_talec_parte_anteriore_componibile(
            write=False, verbose=False, input_source=b"funzione" + b" " * 2040
        )
        if len(sorgente_componibile_al_limite) != 64_160:
            print(
                "FAIL: involucro componibile limite diverso da 64.160 byte",
                file=sys.stderr,
            )
            err = 1
        else:
            print(
                "OK  ingresso componibile 2048 byte impacchettato entro "
                "FILE_CAP (64.160 byte)"
            )
    except RuntimeError as exc:
        print(f"FAIL: ingresso componibile di 2048 byte rifiutato: {exc}", file=sys.stderr)
        err = 1
    try:
        controllo_escape_al_limite = em.emit_talec_parte_anteriore_componibile(
            write=False, verbose=False, input_source=b"\x01" * 2048
        )
        if len(controllo_escape_al_limite) != 64_148:
            print(
                "FAIL: selezione adattiva dell'involucro diverso da 64.148 byte",
                file=sys.stderr,
            )
            err = 1
        else:
            print(
                "OK  escaping non conveniente escluso; ingresso uniforme "
                "ostile entro FILE_CAP (64.148 byte)"
            )
    except RuntimeError as exc:
        print(
            f"FAIL: ingresso uniforme ostile di 2048 byte rifiutato: {exc}",
            file=sys.stderr,
        )
        err = 1
    percorsi_vettori_fase = sorted(
        (ROOT / "docs/normativa/vettori/nucleo-semantico").glob(
            "osservazioni-fase-*.tale"
        )
    )
    misure_vettori_fase: list[tuple[int, Path]] = []
    for percorso in percorsi_vettori_fase:
        try:
            involucro = em.emit_talec_parte_anteriore_componibile(
                write=False,
                verbose=False,
                input_source=percorso.read_bytes(),
            )
        except RuntimeError as exc:
            print(
                f"FAIL: involucro {percorso.name} oltre FILE_CAP: {exc}",
                file=sys.stderr,
            )
            err = 1
        else:
            misure_vettori_fase.append((len(involucro), percorso))
    if misure_vettori_fase and len(misure_vettori_fase) == len(percorsi_vettori_fase):
        misura_massima, percorso_massimo = max(misure_vettori_fase)
        print(
            "OK  tutti gli involucri delle osservazioni di fase entro FILE_CAP "
            f"({len(misure_vettori_fase)} vettori; massimo {misura_massima} byte: "
            f"{percorso_massimo.name})"
        )
    sorgente_inoltro_due_risultati = (
        ROOT
        / "docs/normativa/vettori/nucleo-semantico/"
        "inoltro-due-risultati-composti.tale"
    ).read_bytes()
    try:
        involucro_inoltro_due_risultati = em.emit_talec_inoltro_due_risultati(
            verbose=False,
            input_source=sorgente_inoltro_due_risultati,
        )
        if len(involucro_inoltro_due_risultati) != 20_138:
            print(
                "FAIL: involucro PNT-0476 diverso da 20.138 byte",
                file=sys.stderr,
            )
            err = 1
        else:
            print(
                "OK  candidato Seed PNT-0476 entro FILE_CAP (20.138 byte)"
            )
    except RuntimeError as exc:
        print(f"FAIL: candidato Seed PNT-0476 rifiutato: {exc}", file=sys.stderr)
        err = 1
    try:
        involucro_inoltro_al_limite = em.emit_talec_inoltro_due_risultati(
            verbose=False,
            input_source=b"funzione" + b" " * 2040,
        )
        if len(involucro_inoltro_al_limite) > 0x10000:
            print(
                "FAIL: candidato PNT-0476 da 2048 byte oltre FILE_CAP",
                file=sys.stderr,
            )
            err = 1
        else:
            print(
                "OK  candidato Seed PNT-0476 da 2048 byte entro FILE_CAP "
                f"({len(involucro_inoltro_al_limite)} byte)"
            )
    except RuntimeError as exc:
        print(
            f"FAIL: candidato PNT-0476 da 2048 byte rifiutato: {exc}",
            file=sys.stderr,
        )
        err = 1
    try:
        em.emit_talec_inoltro_due_risultati(
            verbose=False,
            input_source=b"funzione" + b" " * 2041,
        )
    except RuntimeError as exc:
        if "oltre 2048 byte" not in str(exc):
            print(
                f"FAIL: errore inatteso sul limite PNT-0476: {exc}",
                file=sys.stderr,
            )
            err = 1
    else:
        print("FAIL: candidato PNT-0476 oltre 2048 byte accettato", file=sys.stderr)
        err = 1
    sorgente_ripiego_scalare = (
        ROOT
        / "docs/normativa/vettori/nucleo-semantico/"
        "ripiego-scalare-inoltro-due-risultati-composti.tale"
    ).read_bytes()
    try:
        involucro_ripiego_scalare = (
            em.emit_talec_ripiego_scalare_inoltro_due_risultati(
                verbose=False,
                input_source=sorgente_ripiego_scalare,
            )
        )
        if len(involucro_ripiego_scalare) != 20_404:
            print(
                "FAIL: involucro PNT-0477 diverso da 20.404 byte",
                file=sys.stderr,
            )
            err = 1
        else:
            print("OK  candidato Seed PNT-0477 entro FILE_CAP (20.404 byte)")
    except RuntimeError as exc:
        print(f"FAIL: candidato Seed PNT-0477 rifiutato: {exc}", file=sys.stderr)
        err = 1
    try:
        involucro_ripiego_al_limite = (
            em.emit_talec_ripiego_scalare_inoltro_due_risultati(
                verbose=False,
                input_source=b"funzione" + b" " * 2040,
            )
        )
        if len(involucro_ripiego_al_limite) != 19_888:
            print(
                "FAIL: candidato PNT-0477 limite diverso da 19.888 byte",
                file=sys.stderr,
            )
            err = 1
        else:
            print(
                "OK  candidato Seed PNT-0477 da 2048 byte entro FILE_CAP "
                "(19.888 byte)"
            )
    except RuntimeError as exc:
        print(
            f"FAIL: candidato PNT-0477 da 2048 byte rifiutato: {exc}",
            file=sys.stderr,
        )
        err = 1
    try:
        em.emit_talec_ripiego_scalare_inoltro_due_risultati(
            verbose=False,
            input_source=b"funzione" + b" " * 2041,
        )
    except RuntimeError as exc:
        if "oltre 2048 byte" not in str(exc):
            print(
                f"FAIL: errore inatteso sul limite PNT-0477: {exc}",
                file=sys.stderr,
            )
            err = 1
    else:
        print("FAIL: candidato PNT-0477 oltre 2048 byte accettato", file=sys.stderr)
        err = 1
    sorgente_verifiche_parametriche = (
        ROOT
        / "docs/normativa/vettori/nucleo-semantico/"
        "verifiche-parametriche-risultati-inoltrati.tale"
    ).read_bytes()
    try:
        involucro_verifiche_parametriche = (
            em.emit_talec_verifiche_parametriche_risultati_inoltrati(
                verbose=False,
                input_source=sorgente_verifiche_parametriche,
            )
        )
        if len(involucro_verifiche_parametriche) != 21_297:
            print(
                "FAIL: involucro PNT-0478 diverso da 21.297 byte",
                file=sys.stderr,
            )
            err = 1
        else:
            print("OK  candidato Seed PNT-0478 entro FILE_CAP (21.297 byte)")
    except RuntimeError as exc:
        print(f"FAIL: candidato Seed PNT-0478 rifiutato: {exc}", file=sys.stderr)
        err = 1
    try:
        involucro_parametriche_al_limite = (
            em.emit_talec_verifiche_parametriche_risultati_inoltrati(
                verbose=False,
                input_source=b"funzione" + b" " * 2040,
            )
        )
        if len(involucro_parametriche_al_limite) != 20_568:
            print(
                "FAIL: candidato PNT-0478 limite diverso da 20.568 byte",
                file=sys.stderr,
            )
            err = 1
        else:
            print(
                "OK  candidato Seed PNT-0478 da 2048 byte entro FILE_CAP "
                "(20.568 byte)"
            )
    except RuntimeError as exc:
        print(
            f"FAIL: candidato PNT-0478 da 2048 byte rifiutato: {exc}",
            file=sys.stderr,
        )
        err = 1
    try:
        em.emit_talec_verifiche_parametriche_risultati_inoltrati(
            verbose=False,
            input_source=b"funzione" + b" " * 2041,
        )
    except RuntimeError as exc:
        if "oltre 2048 byte" not in str(exc):
            print(
                f"FAIL: errore inatteso sul limite PNT-0478: {exc}",
                file=sys.stderr,
            )
            err = 1
    else:
        print("FAIL: candidato PNT-0478 oltre 2048 byte accettato", file=sys.stderr)
        err = 1
    sorgente_verifiche_fase = (
        ROOT
        / "docs/normativa/vettori/nucleo-semantico/"
        "verifiche-fase-atteso-osservato-risultati-inoltrati.tale"
    ).read_bytes()
    try:
        involucro_verifiche_fase = (
            em.emit_talec_verifiche_fase_atteso_osservato_risultati_inoltrati(
                verbose=False,
                input_source=sorgente_verifiche_fase,
            )
        )
        if len(involucro_verifiche_fase) != 21_813:
            print(
                "FAIL: involucro PNT-0479 diverso da 21.813 byte",
                file=sys.stderr,
            )
            err = 1
        else:
            print("OK  candidato Seed PNT-0479 entro FILE_CAP (21.813 byte)")
    except RuntimeError as exc:
        print(f"FAIL: candidato Seed PNT-0479 rifiutato: {exc}", file=sys.stderr)
        err = 1
    try:
        involucro_verifiche_fase_al_limite = (
            em.emit_talec_verifiche_fase_atteso_osservato_risultati_inoltrati(
                verbose=False,
                input_source=b"funzione" + b" " * 2040,
            )
        )
        if len(involucro_verifiche_fase_al_limite) != 21_039:
            print(
                "FAIL: candidato PNT-0479 limite diverso da 21.039 byte",
                file=sys.stderr,
            )
            err = 1
        else:
            print(
                "OK  candidato Seed PNT-0479 da 2048 byte entro FILE_CAP "
                "(21.039 byte)"
            )
    except RuntimeError as exc:
        print(
            f"FAIL: candidato PNT-0479 da 2048 byte rifiutato: {exc}",
            file=sys.stderr,
        )
        err = 1
    try:
        em.emit_talec_verifiche_fase_atteso_osservato_risultati_inoltrati(
            verbose=False,
            input_source=b"funzione" + b" " * 2041,
        )
    except RuntimeError as exc:
        if "oltre 2048 byte" not in str(exc):
            print(
                f"FAIL: errore inatteso sul limite PNT-0479: {exc}",
                file=sys.stderr,
            )
            err = 1
    else:
        print("FAIL: candidato PNT-0479 oltre 2048 byte accettato", file=sys.stderr)
        err = 1
    try:
        em.emit_talec_parte_anteriore_componibile(
            write=False, verbose=False, input_source=b"funzione" + b" " * 2041
        )
    except RuntimeError as exc:
        if "oltre 2048 byte" not in str(exc):
            print(f"FAIL: errore inatteso sul limite componibile: {exc}", file=sys.stderr)
            err = 1
    else:
        print("FAIL: ingresso componibile oltre 2048 byte accettato", file=sys.stderr)
        err = 1
    try:
        sorgente_scalare_al_limite = em.emit_talec_parte_anteriore_scalare(
            write=False, verbose=False, input_source=b"funzione" + b" " * 477
        )
        if len(sorgente_scalare_al_limite) != 49_805:
            print(
                "FAIL: involucro scalare limite diverso da 49.805 byte",
                file=sys.stderr,
            )
            err = 1
    except RuntimeError as exc:
        print(f"FAIL: ingresso scalare di 485 byte rifiutato: {exc}", file=sys.stderr)
        err = 1
    try:
        em.emit_talec_parte_anteriore_scalare(
            write=False, verbose=False, input_source=b"funzione" + b" " * 478
        )
    except RuntimeError as exc:
        if "oltre 485 byte" not in str(exc):
            print(f"FAIL: errore inatteso sul limite scalare: {exc}", file=sys.stderr)
            err = 1
    else:
        print("FAIL: ingresso scalare oltre 485 byte accettato", file=sys.stderr)
        err = 1
    try:
        moduli_al_limite = em.emit_talec_moduli_rig1(
            write=False,
            verbose=False,
            input_libreria=b" " * 512,
            input_principale=b" " * 512,
        )
        if len(moduli_al_limite) > 0x10000:
            print("FAIL: due unità modulo al limite oltre FILE_CAP", file=sys.stderr)
            err = 1
    except RuntimeError as exc:
        print(f"FAIL: unità modulo di 512 byte rifiutate: {exc}", file=sys.stderr)
        err = 1
    try:
        em.emit_talec_moduli_rig1(
            write=False,
            verbose=False,
            input_libreria=b" " * 513,
            input_principale=b"",
        )
    except RuntimeError as exc:
        if "oltre 512 byte" not in str(exc):
            print(f"FAIL: errore inatteso sul limite modulo: {exc}", file=sys.stderr)
            err = 1
    else:
        print("FAIL: unità modulo oltre 512 byte accettata", file=sys.stderr)
        err = 1
    try:
        interfaccia_al_limite = em.emit_talec_interfaccia_pubblica(
            write=False, verbose=False, input_source=b" " * 512
        )
        principale_al_limite = em.emit_talec_oggetto_principale_interfaccia(
            write=False, verbose=False, input_source=b" " * 512
        )
        if max(len(interfaccia_al_limite), len(principale_al_limite)) > 0x10000:
            print("FAIL: stadio TALI al limite oltre FILE_CAP", file=sys.stderr)
            err = 1
    except RuntimeError as exc:
        print(f"FAIL: unità TALI di 512 byte rifiutata: {exc}", file=sys.stderr)
        err = 1
    try:
        em.emit_talec_interfaccia_pubblica(
            write=False, verbose=False, input_source=b" " * 513
        )
    except RuntimeError as exc:
        if "oltre 512 byte" not in str(exc):
            print(f"FAIL: errore inatteso sul limite TALI: {exc}", file=sys.stderr)
            err = 1
    else:
        print("FAIL: unità TALI oltre 512 byte accettata", file=sys.stderr)
        err = 1
    ri_binaria = ROOT / "build/verifica-ri-input.rim1"
    ri_binaria.parent.mkdir(exist_ok=True)
    ri_binaria.write_bytes(ri_esterna)
    r_ri = subprocess.run(
        [
            sys.executable,
            str(EMIT),
            "--talec-ri-minima-backend-e2e",
            "--ri-input",
            str(ri_binaria),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if r_ri.returncode != 0:
        print(r_ri.stderr or "FAIL: --ri-input binario rifiutato", file=sys.stderr)
        err = 1
    else:
        print("OK  limite RIM1 4096 byte e --ri-input binario applicati senza semantica ospitante")

    source_path = ROOT / "docs/normativa/vettori/doppio-prestito/somma-estremi.tale"
    r_source_unificato = subprocess.run(
        [
            sys.executable,
            str(EMIT),
            "--talec-parte-anteriore",
            "--source-input",
            str(source_path),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if r_source_unificato.returncode != 0:
        print(r_source_unificato.stderr or "FAIL: ingresso unificato rifiutato", file=sys.stderr)
        err = 1
    else:
        print("OK  --talec-parte-anteriore riceve il sorgente senza selezione di profilo")
    source_scalare = ROOT / "docs/normativa/vettori/nucleo-semantico/grafo-scalare-visita-coppia.tale"
    r_source_scalare = subprocess.run(
        [
            sys.executable,
            str(EMIT),
            "--talec-parte-anteriore-scalare",
            "--source-input",
            str(source_scalare),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if r_source_scalare.returncode != 0:
        print(r_source_scalare.stderr or "FAIL: ingresso scalare rifiutato", file=sys.stderr)
        err = 1
    else:
        print("OK  --talec-parte-anteriore-scalare riceve il sorgente senza profilo")
    r_source = subprocess.run(
        [
            sys.executable,
            str(EMIT),
            "--talec-ri-estesa-frontend",
            "--source-input",
            str(source_path),
            "--profilo-rim1",
            "14",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if r_source.returncode != 0:
        print(r_source.stderr or "FAIL: --source-input binario rifiutato", file=sys.stderr)
        err = 1
    else:
        print("OK  limite sorgente 2048 byte, --source-input e profilo RIM1 esplicito applicati meccanicamente")

    r = subprocess.run(
        [sys.executable, str(EMBED), "--all", "--check"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if r.returncode != 0:
        print(r.stderr or r.stdout, file=sys.stderr)
        err = 1
    else:
        for line in (r.stdout or "").strip().splitlines():
            print(line)

    want_ab = (ROOT / "src/seed/abbassa-talec.seedbc.bin").read_bytes()
    got_ab = em.emit_abbassa_talec(write=False, verbose=False)
    if len(got_ab) > 0x10000:
        print(
            f"FAIL: emit --abbassa-talec {len(got_ab)} B > FILE_CAP 65536",
            file=sys.stderr,
        )
        err = 1
    elif got_ab != want_ab:
        print("FAIL: emit --abbassa-talec ≠ abbassa-talec.seedbc.bin", file=sys.stderr)
        err = 1
    else:
        print(
            f"OK  emit --abbassa-talec ≡ abbassa-talec.seedbc.bin ({len(want_ab)} byte)"
        )

    want_ts = (ROOT / "src/seed/taleld-strutturato.seedbc.bin").read_bytes()
    got_ts = em.emit_taleld_strutturato(write=False, verbose=False)
    if got_ts != want_ts:
        print(
            "FAIL: emit --taleld-strutturato ≠ taleld-strutturato.seedbc.bin",
            file=sys.stderr,
        )
        err = 1
    else:
        print(
            f"OK  emit --taleld-strutturato ≡ taleld-strutturato.seedbc.bin "
            f"({len(want_ts)} byte)"
        )

    want_ats = (ROOT / "src/seed/abbassa-taleld-strutturato.seedbc.bin").read_bytes()
    got_ats = em.emit_abbassa_taleld_strutturato(write=False, verbose=False)
    if got_ats != want_ats:
        print(
            "FAIL: emit --abbassa-taleld-strutturato ≠ "
            "abbassa-taleld-strutturato.seedbc.bin",
            file=sys.stderr,
        )
        err = 1
    else:
        print(
            f"OK  emit --abbassa-taleld-strutturato ≡ "
            f"abbassa-taleld-strutturato.seedbc.bin ({len(want_ats)} byte)"
        )

    if err:
        print("verifica-talec-seedbc FALLITA.", file=sys.stderr)
        return 1
    print("verifica-talec-seedbc OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())

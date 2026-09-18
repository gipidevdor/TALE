#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Esegue sulla macchina di fondazione RIM1 canonica e l'estensione candidata."""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VM_PRE = ROOT / "src/bootstrap/nucleo/seed-vm.macho.pre.bin"
SEEDBC_RI = ROOT / "src/seed/talec-ri-minima.seedbc.bin"
SEEDBC_FRONTEND = ROOT / "src/seed/talec-ri-minima-frontend.seedbc.bin"
SEEDBC_PARTE_ANTERIORE_UNIFICATA = ROOT / "src/seed/talec-parte-anteriore.seedbc.bin"
SEEDBC_PARTE_ANTERIORE_COMPONIBILE = ROOT / "src/seed/talec-parte-anteriore-componibile.seedbc.bin"
SEEDBC_PARTE_ANTERIORE_SCALARE = ROOT / "src/seed/talec-parte-anteriore-scalare.seedbc.bin"
SEEDBC_E2E = ROOT / "src/seed/talec-ri-minima-e2e.seedbc.bin"
SEEDBC_BACKEND_E2E = ROOT / "src/seed/talec-ri-minima-backend-e2e.seedbc.bin"
SEEDBC_ESTESA_BACKEND_E2E = ROOT / "src/seed/talec-ri-estesa-backend-e2e.seedbc.bin"
SORGENTE = ROOT / "docs/normativa/vettori/ri-minima/controllo.tale"
SORGENTE_VARIANTE = ROOT / "docs/normativa/vettori/ri-minima/controllo-variante.tale"
SORGENTE_ERRATO = ROOT / "docs/normativa/vettori/ri-minima/errore-sintassi.tale"
SORGENTE_COMPONIBILE = ROOT / "docs/normativa/vettori/nucleo-semantico/osservazioni-fase-calcolate-risultati-inoltrati.tale"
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
SORGENTE_INOLTRO_DUE_RISULTATI = ROOT / "docs/normativa/vettori/nucleo-semantico/inoltro-due-risultati-composti.tale"
SORGENTE_RIPIEGO_SCALARE_DUE_RISULTATI = ROOT / "docs/normativa/vettori/nucleo-semantico/ripiego-scalare-inoltro-due-risultati-composti.tale"
SORGENTE_VERIFICHE_PARAMETRICHE = ROOT / "docs/normativa/vettori/nucleo-semantico/verifiche-parametriche-risultati-inoltrati.tale"
SORGENTE_VERIFICHE_FASE = ROOT / "docs/normativa/vettori/nucleo-semantico/verifiche-fase-atteso-osservato-risultati-inoltrati.tale"
SORGENTE_COMPONIBILE_OSTILE = ROOT / "docs/normativa/vettori/negativi/tale/osservazioni-fase-argomenti-invertiti.tale"
SORGENTI_SCALARI = (
    ("binario", ROOT / "docs/normativa/vettori/nucleo-semantico/grafo-scalare-binario.tale", 121),
    ("annidato", ROOT / "docs/normativa/vettori/nucleo-semantico/grafo-scalare-annidato.tale", 199),
    ("ventaglio", ROOT / "docs/normativa/vettori/nucleo-semantico/ventaglio-condizionale-due-consumatori.tale", 438),
    ("legami", ROOT / "docs/normativa/vettori/nucleo-semantico/grafo-scalare-con-legami.tale", 144),
    ("iterazione", ROOT / "docs/normativa/vettori/nucleo-semantico/grafo-scalare-con-iterazione.tale", 230),
    ("coppia", ROOT / "docs/normativa/vettori/nucleo-semantico/grafo-scalare-visita-coppia.tale", 234),
    ("vettore", ROOT / "docs/normativa/vettori/nucleo-semantico/grafo-scalare-vettore-nominato.tale", 80),
    ("vettore-unitario", ROOT / "docs/normativa/vettori/nucleo-semantico/grafo-scalare-visita-vettore-unitario.tale", 201),
    ("vettore-iterato", ROOT / "docs/normativa/vettori/nucleo-semantico/grafo-scalare-visita-vettore-nominato.tale", 201),
    ("vettore-ternario", ROOT / "docs/normativa/vettori/nucleo-semantico/grafo-scalare-visita-vettore-ternario.tale", 201),
    ("vettore-parametro", ROOT / "docs/normativa/vettori/passaggio-aggregati/accesso-parametro.tale", 135),
    ("vettore-posseduto", ROOT / "docs/normativa/vettori/memoria-posseduta/accesso-quarto.tale", 81),
    ("vettore-posseduto-lunghezza", ROOT / "docs/normativa/vettori/memoria-posseduta/lunghezza-frame.tale", 85),
    ("prestito-accesso", ROOT / "docs/normativa/vettori/prestiti/accesso-prestato.tale", 135),
    ("prestito-lunghezza", ROOT / "docs/normativa/vettori/prestiti/lunghezza-prestata.tale", 134),
    ("prestito-due-proprietari", ROOT / "docs/normativa/vettori/prestiti/due-proprietari.tale", 146),
    ("doppio-prestito-somma", ROOT / "docs/normativa/vettori/doppio-prestito/somma-estremi.tale", 185),
    ("doppio-prestito-ordine", ROOT / "docs/normativa/vettori/doppio-prestito/ordine-argomenti.tale", 183),
)
EVIDENZE_DOPPIO_PRESTITO = {
    "doppio-prestito-somma": (
        215,
        529,
        "db874d4552f75f7ccb199c3a12a5561b9e0ad57be45168fbb2e7cad99c1a6bd2",
    ),
    "doppio-prestito-ordine": (
        213,
        527,
        "4fc2a4b930277ca7c3d2a04cca0e7a2aab12ef56fbc90488962075dcc6d48b4a",
    ),
}
SORGENTE_UNIONE_COMPOSTA = ROOT / "docs/normativa/vettori/nucleo-semantico/risultato-composto-attraverso-unione.tale"
SORGENTE_UNIONE_COMPOSTA_PARAMETRICA = ROOT / "docs/normativa/vettori/nucleo-semantico/risultato-composto-parametrico.tale"
SORGENTE_DUE_RISULTATI_NOMI_PARAMETRICI = ROOT / "docs/normativa/vettori/nucleo-semantico/due-risultati-locali-nomi-parametrici.tale"
SORGENTI_SCALARI_OSTILI = (
    (
        ROOT / "docs/normativa/vettori/negativi/tale/grafo-scalare-nome-ignoto.tale",
        "TALE-E-TALEC-NOME-001",
    ),
    (
        ROOT / "docs/normativa/vettori/negativi/tale/grafo-scalare-arita-errata.tale",
        "TALE-E-TALEC-TIPO-ARGOMENTI-001",
    ),
    (
        ROOT / "docs/normativa/vettori/negativi/tale/grafo-scalare-legame-duplicato.tale",
        "TALE-E-TALEC-NOME-LOCALE-001",
    ),
    (
        ROOT / "docs/normativa/vettori/negativi/tale/grafo-scalare-vettore-troppo-lungo.tale",
        "TALE-E-TALEC-SINTASSI-FUNZIONE-001",
    ),
    (
        ROOT / "docs/normativa/vettori/negativi/tale/grafo-scalare-vettore-argomento-scalare.tale",
        "TALE-E-TALEC-TIPO-ARGOMENTI-002",
    ),
    (
        ROOT / "docs/normativa/vettori/memoria-posseduta/negativi/cinque-elementi.tale",
        "TALE-E-TALEC-SINTASSI-FUNZIONE-001",
    ),
    (
        ROOT / "docs/normativa/vettori/memoria-posseduta/negativi/cessione-a-procedura.tale",
        "TALE-E-TALEC-PROPRIETA-001",
    ),
    (
        ROOT / "docs/normativa/vettori/prestiti/negativi/prestito-omesso.tale",
        "TALE-E-TALEC-PROPRIETA-001",
    ),
    (
        ROOT / "docs/normativa/vettori/prestiti/negativi/prestito-compatto.tale",
        "TALE-E-TALEC-PRESTITO-001",
    ),
    (
        ROOT / "docs/normativa/vettori/doppio-prestito/negativi/prestito-duplicato.tale",
        "TALE-E-TALEC-PRESTITO-DUPLICATO-001",
    ),
    (
        ROOT / "docs/normativa/vettori/doppio-prestito/negativi/secondo-omesso.tale",
        "TALE-E-TALEC-PROPRIETA-001",
    ),
    (
        ROOT / "docs/normativa/vettori/doppio-prestito/negativi/secondo-compatto.tale",
        "TALE-E-TALEC-PRESTITO-001",
    ),
)
PROFILI_ESTERNI = (
    (0, "funzioni", ROOT / "docs/normativa/vettori/funzioni/somma-42.tale"),
    (1, "variabili", ROOT / "docs/normativa/vettori/variabili/un-locale.tale"),
    (2, "selezione", ROOT / "docs/normativa/vettori/selezione/vero.tale"),
    (3, "controllo", ROOT / "docs/normativa/vettori/controllo/ambiti-fratelli.tale"),
    (4, "iterazione", ROOT / "docs/normativa/vettori/iterazione/somma-intervallo.tale"),
    (5, "dati", ROOT / "docs/normativa/vettori/dati/visita-coppia.tale"),
    (6, "sequenza", ROOT / "docs/normativa/vettori/ri-minima/sequenza.tale"),
    (7, "sequenza-parametrica", ROOT / "docs/normativa/vettori/ri-minima/sequenza-parametrica.tale"),
    (8, "inoltro-sequenza", ROOT / "docs/normativa/vettori/ri-minima/inoltro-sequenza.tale"),
    (9, "vista-byte", SORGENTE),
    (10, "aggregati", ROOT / "docs/normativa/vettori/aggregati/visita-vettore.tale"),
    (11, "passaggio-aggregati", ROOT / "docs/normativa/vettori/passaggio-aggregati/accesso-parametro.tale"),
    (12, "memoria", ROOT / "docs/normativa/vettori/memoria-posseduta/accesso-quarto.tale"),
    (13, "prestito", ROOT / "docs/normativa/vettori/prestiti/accesso-prestato.tale"),
    (14, "doppio-prestito", ROOT / "docs/normativa/vettori/doppio-prestito/somma-estremi.tale"),
)
ANTERIORE = ROOT / "src/seed/talec-funzioni-frontend.seed"
POSTERIORE = ROOT / "src/seed/talec-funzioni.seed"
INTERPRETE = ROOT / "strumenti/seed-interprete.py"
EMETTITORE = ROOT / "strumenti/seed-emit-strutturato.py"
COORDINATORE = ROOT / "strumenti/talec.py"
ORACOLO_RIG1 = ROOT / "strumenti/verifica-nucleo-semantico-tale.py"
VM_INPUT = Path("/tmp/tale-seed-vm.seedbc")
VM_OUTPUT = Path("/tmp/tale-seed-vm.out")


def carica(nome: str, path: Path):
    spec = importlib.util.spec_from_file_location(nome, path)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def esegui_vm(vm: Path, programma: Path) -> bytes:
    shutil.copy2(programma, VM_INPUT)
    VM_OUTPUT.unlink(missing_ok=True)
    subprocess.run([str(vm)], check=True)
    return VM_OUTPUT.read_bytes()


def main() -> int:
    piattaforma = f"{os.uname().sysname}-{os.uname().machine}"
    if piattaforma not in ("Darwin-arm64", "Darwin-aarch64"):
        print(f"FAIL: richiede macOS arm64, ora {piattaforma}", file=sys.stderr)
        return 2
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    vm = build / "seed-vm-run-ri-minima"
    shutil.copy2(VM_PRE, vm)
    vm.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(vm)], check=True, capture_output=True)

    si = carica("seed_ri_vm_interprete", INTERPRETE)
    programma = si.load_seed(ANTERIORE)
    posteriore = si.load_seed(POSTERIORE)
    programma.routines.update(posteriore.routines)
    riferimento = si.Interpreter(programma)

    ri_vm = esegui_vm(vm, SEEDBC_RI)
    ri_attesa = bytes(riferimento.call("TalecRiMinimaCanone", []))
    if ri_vm != ri_attesa or ri_vm[:4] != b"RIM1":
        print("FAIL: macchina e riferimento divergono sulla RIM1", file=sys.stderr)
        return 1
    emettitore = carica("seed_ri_vm_emettitore", EMETTITORE)
    oracolo_rig1 = carica("seed_ri_vm_oracolo_rig1", ORACOLO_RIG1)
    ri_per_profilo: dict[int, bytes] = {}
    for profilo, nome_profilo, percorso_sorgente in PROFILI_ESTERNI:
        sorgente_profilo = percorso_sorgente.read_bytes()
        programma_profilo = build / f"talec-frontend-unificato-{profilo}.seedbc"
        programma_profilo.write_bytes(
            emettitore.emit_talec_parte_anteriore(
                write=False,
                verbose=False,
                input_source=sorgente_profilo,
            )
        )
        ri_profilo = esegui_vm(vm, programma_profilo)
        ri_attesa_profilo = bytes(
            riferimento.call(
                "TalecRiParteAnterioreUnificataEsterna",
                [list(sorgente_profilo), len(sorgente_profilo)],
            )
        )
        if (
            ri_profilo != ri_attesa_profilo
            or not ri_profilo.startswith(b"RIM1")
            or len(ri_profilo) < 12
            or ri_profilo[4] != profilo
        ):
            print(
                f"FAIL: ingresso unificato {nome_profilo} diverge dal percorso diretto",
                file=sys.stderr,
            )
            return 1
        ri_per_profilo[profilo] = ri_profilo
        if profilo == 9 and programma_profilo.read_bytes() != SEEDBC_PARTE_ANTERIORE_UNIFICATA.read_bytes():
            print("FAIL: la parte anteriore unificata non è riproducibile", file=sys.stderr)
            return 1
        programma_posteriore_profilo = (
            build / f"talec-ri-minima-posteriore-profilo-{profilo}.seedbc"
        )
        programma_posteriore_profilo.write_bytes(
            emettitore.emit_talec_ri_estesa_backend_e2e(
                write=False, verbose=False, input_ri=ri_profilo
            )
        )
        if (
            profilo == 9
            and programma_posteriore_profilo.read_bytes()
            != SEEDBC_ESTESA_BACKEND_E2E.read_bytes()
        ):
            print("FAIL: il backend RIM1 esteso canonico non è riproducibile", file=sys.stderr)
            return 1
        macho_profilo = esegui_vm(vm, programma_posteriore_profilo)
        if len(macho_profilo) != 20480 or macho_profilo[:4] != b"\xcf\xfa\xed\xfe":
            print(f"FAIL: sorgente {nome_profilo} non produce Mach-O", file=sys.stderr)
            return 1
        eseguibile_profilo = build / f"talec-ri-minima-profilo-{profilo}-exit42"
        eseguibile_profilo.write_bytes(macho_profilo)
        eseguibile_profilo.chmod(0o755)
        subprocess.run(
            ["codesign", "-s", "-", "--force", str(eseguibile_profilo)],
            check=True,
            capture_output=True,
        )
        esito_profilo = subprocess.run(
            [str(eseguibile_profilo)], check=False
        ).returncode
        if esito_profilo != 42:
            print(
                f"FAIL: sorgente {nome_profilo} termina con {esito_profilo}, atteso 42",
                file=sys.stderr,
            )
            return 1

    programma_profilo_errato = build / "talec-ri-minima-frontend-profilo-errato.seedbc"
    programma_profilo_errato.write_bytes(
        emettitore.emit_talec_ri_estesa_frontend(
            write=False,
            verbose=False,
            input_source=SORGENTE.read_bytes(),
            input_profile=15,
        )
    )
    diagnostica_profilo = esegui_vm(vm, programma_profilo_errato)
    codice_profilo = b"TALE-E-TALEC-PROFILO-001"
    fine_profilo = 6 + len(codice_profilo)
    if (
        diagnostica_profilo[:6]
        != b"TFD1" + len(codice_profilo).to_bytes(2, "little")
        or diagnostica_profilo[6:fine_profilo] != codice_profilo
        or diagnostica_profilo[fine_profilo:]
        != b"\0\0\0\0\1\0\0\0\1\0\0\0"
    ):
        print("FAIL: profilo esterno illecito non produce TFD1", file=sys.stderr)
        return 1

    programma_frontend = build / "talec-ri-minima-frontend-input.seedbc"
    involucro_frontend = emettitore.emit_talec_ri_minima_frontend(
        write=False, verbose=False, input_source=SORGENTE.read_bytes()
    )
    programma_frontend.write_bytes(involucro_frontend)
    if involucro_frontend != SEEDBC_FRONTEND.read_bytes():
        print("FAIL: il sorgente canonico non riproduce il frontend esterno", file=sys.stderr)
        return 1
    ri_esterna = esegui_vm(vm, programma_frontend)
    if ri_esterna != ri_vm:
        print("FAIL: il frontend esterno non riproduce la RIM1 canonica", file=sys.stderr)
        return 1

    programma_errato = build / "talec-ri-minima-frontend-errato.seedbc"
    programma_errato.write_bytes(
        emettitore.emit_talec_ri_minima_frontend(
            write=False, verbose=False, input_source=SORGENTE_ERRATO.read_bytes()
        )
    )
    diagnostica_frontend = esegui_vm(vm, programma_errato)
    codice_frontend = b"TALE-E-TALEC-SINTASSI-FUNZIONE-001"
    fine_codice = 6 + len(codice_frontend)
    if (
        diagnostica_frontend[:6]
        != b"TFD1" + len(codice_frontend).to_bytes(2, "little")
        or diagnostica_frontend[6:fine_codice] != codice_frontend
        or len(diagnostica_frontend) != fine_codice + 12
        or int.from_bytes(diagnostica_frontend[fine_codice : fine_codice + 4], "little") != 0
        or int.from_bytes(diagnostica_frontend[fine_codice + 4 : fine_codice + 8], "little") != 1
        or int.from_bytes(diagnostica_frontend[fine_codice + 8 : fine_codice + 12], "little") != 1
    ):
        print("FAIL: diagnostica TFD1 inattesa per il sorgente esterno", file=sys.stderr)
        return 1

    programma_variante = build / "talec-ri-minima-frontend-variante.seedbc"
    programma_variante.write_bytes(
        emettitore.emit_talec_ri_minima_frontend(
            write=False, verbose=False, input_source=SORGENTE_VARIANTE.read_bytes()
        )
    )
    ri_variante = esegui_vm(vm, programma_variante)
    if not ri_variante.startswith(b"RIM1") or ri_variante == ri_vm:
        print("FAIL: il secondo sorgente non produce una RIM1 distinta", file=sys.stderr)
        return 1

    programma_posteriore = build / "talec-ri-minima-posteriore-input.seedbc"
    involucro = emettitore.emit_talec_ri_minima_backend_e2e(
        write=False, verbose=False, input_ri=ri_vm
    )
    programma_posteriore.write_bytes(involucro)
    if involucro != SEEDBC_BACKEND_E2E.read_bytes():
        print("FAIL: ingresso RIM1 esterno non riproduce l'artefatto canonico", file=sys.stderr)
        return 1

    macho = esegui_vm(vm, programma_posteriore)
    if len(macho) != 20480 or macho[:4] != b"\xcf\xfa\xed\xfe":
        print("FAIL: lo stadio posteriore RIM1 non produce il Mach-O atteso", file=sys.stderr)
        return 1
    macho_monolitico = esegui_vm(vm, SEEDBC_E2E)
    if macho != macho_monolitico:
        print("FAIL: prodotto separato e prodotto monolitico divergono", file=sys.stderr)
        return 1

    programma_posteriore_variante = build / "talec-ri-minima-posteriore-variante.seedbc"
    programma_posteriore_variante.write_bytes(
        emettitore.emit_talec_ri_minima_backend_e2e(
            write=False, verbose=False, input_ri=ri_variante
        )
    )
    macho_variante = esegui_vm(vm, programma_posteriore_variante)
    if macho_variante[:4] != b"\xcf\xfa\xed\xfe" or macho_variante == macho:
        print("FAIL: la RIM1 variante non produce un Mach-O distinto", file=sys.stderr)
        return 1

    corrotti = (
        (b"", 0),
        (bytes((0,)) + ri_vm[1:], 0),
        (ri_vm[:-1], len(ri_vm) - 1),
        (ri_vm + b"\0", len(ri_vm)),
    )
    for indice, (ri_ostile, posizione_attesa) in enumerate(corrotti):
        ostile = build / f"talec-ri-minima-posteriore-ostile-{indice}.seedbc"
        ostile.write_bytes(
            emettitore.emit_talec_ri_minima_backend_e2e(
                write=False, verbose=False, input_ri=ri_ostile
            )
        )
        diagnostica = esegui_vm(vm, ostile)
        if (
            diagnostica[:6] != b"TRD1\x19\x00"
            or diagnostica[6:31] != b"TALE-E-TALEC-RI-FORMA-001"
            or len(diagnostica) != 35
            or int.from_bytes(diagnostica[31:35], "little") != posizione_attesa
        ):
            print(f"FAIL: diagnostica RIM1 esterna inattesa, caso {indice}", file=sys.stderr)
            return 1

    ri_estesa = ri_per_profilo[10]
    corrotti_estesi = (
        (ri_estesa[:4] + bytes((15,)) + ri_estesa[5:], 4),
        (ri_estesa[:-1], len(ri_estesa) - 1),
        (ri_estesa + b"\0", len(ri_estesa)),
    )
    for indice, (ri_ostile, posizione_attesa) in enumerate(corrotti_estesi):
        ostile = build / f"talec-ri-estesa-posteriore-ostile-{indice}.seedbc"
        ostile.write_bytes(
            emettitore.emit_talec_ri_estesa_backend_e2e(
                write=False, verbose=False, input_ri=ri_ostile
            )
        )
        diagnostica = esegui_vm(vm, ostile)
        if (
            diagnostica[:6] != b"TRD1\x19\x00"
            or diagnostica[6:31] != b"TALE-E-TALEC-RI-FORMA-001"
            or len(diagnostica) != 35
            or int.from_bytes(diagnostica[31:35], "little") != posizione_attesa
        ):
            print(
                f"FAIL: diagnostica RIM1 estesa inattesa, caso {indice}",
                file=sys.stderr,
            )
            return 1
    eseguibile = build / "talec-ri-minima-exit42"
    eseguibile.write_bytes(macho)
    eseguibile.chmod(0o755)
    subprocess.run(["codesign", "-s", "-", "--force", str(eseguibile)], check=True, capture_output=True)
    esito = subprocess.run([str(eseguibile)], check=False).returncode
    if esito != 42:
        print(f"FAIL: Mach-O tramite RIM1 termina con {esito}, atteso 42", file=sys.stderr)
        return 1

    eseguibile_variante = build / "talec-ri-minima-exit43"
    eseguibile_variante.write_bytes(macho_variante)
    eseguibile_variante.chmod(0o755)
    subprocess.run(
        ["codesign", "-s", "-", "--force", str(eseguibile_variante)],
        check=True,
        capture_output=True,
    )
    esito_variante = subprocess.run([str(eseguibile_variante)], check=False).returncode
    if esito_variante != 43:
        print(
            f"FAIL: Mach-O del secondo sorgente termina con {esito_variante}, atteso 43",
            file=sys.stderr,
        )
        return 1

    eseguibile_coordinato = build / "talec-coordinato-doppio-prestito"
    coordinato = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(ROOT / "docs/normativa/vettori/doppio-prestito/somma-estremi.tale"),
            "-o",
            str(eseguibile_coordinato),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if coordinato.returncode != 0:
        print(coordinato.stderr or "FAIL: compilatore unificato", file=sys.stderr)
        return 1
    esito_coordinato = subprocess.run(
        [str(eseguibile_coordinato)], check=False
    ).returncode
    if esito_coordinato != 42:
        print(
            f"FAIL: compilatore unificato termina con {esito_coordinato}, atteso 42",
            file=sys.stderr,
        )
        return 1
    sorgente_componibile = SORGENTE_COMPONIBILE.read_bytes()
    involucro_componibile = emettitore.emit_talec_parte_anteriore_componibile(
        write=False,
        verbose=False,
        input_source=sorgente_componibile,
    )
    if involucro_componibile != SEEDBC_PARTE_ANTERIORE_COMPONIBILE.read_bytes():
        print("FAIL: la parte anteriore componibile non è riproducibile", file=sys.stderr)
        return 1
    programma_componibile = build / "talec-parte-anteriore-componibile-input.seedbc"
    programma_componibile.write_bytes(involucro_componibile)
    t0z1_componibile = esegui_vm(vm, programma_componibile)
    esito_componibile_atteso = bytes(
        riferimento.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_componibile), len(sorgente_componibile)],
        )
    )
    t0z1_componibile_attesa = esito_componibile_atteso[12:]
    if (
        t0z1_componibile != t0z1_componibile_attesa
        or len(t0z1_componibile) != 538
        or not t0z1_componibile.startswith(b"T0Z1")
    ):
        print("FAIL: la parte anteriore componibile non produce T0Z1", file=sys.stderr)
        return 1
    programma_abbassatore_componibile = build / "talec-rig1-componibile.seedbc"
    programma_abbassatore_componibile.write_bytes(
        emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            input_t0z=t0z1_componibile,
        )
    )
    rig1_componibile = esegui_vm(vm, programma_abbassatore_componibile)
    rig1_componibile_attesa = bytes(
        riferimento.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(t0z1_componibile_attesa), len(t0z1_componibile_attesa)],
        )
    )
    rig1_componibile_incorporata = bytes(
        riferimento.call(
            "TalecRIG1ParteAnterioreComponibileEsterna",
            [list(sorgente_componibile), len(sorgente_componibile)],
        )
    )
    if (
        rig1_componibile != rig1_componibile_attesa
        or rig1_componibile != rig1_componibile_incorporata
        or len(rig1_componibile) != 793
        or not rig1_componibile.startswith(b"RIG1")
    ):
        print(
            "FAIL: l'abbassatore comune non produce la RIG1 componibile "
            f"(VM={len(rig1_componibile)}/"
            f"{hashlib.sha256(rig1_componibile).hexdigest()}, "
            f"generica={len(rig1_componibile_attesa)}/"
            f"{hashlib.sha256(rig1_componibile_attesa).hexdigest()}, "
            f"incorporata={len(rig1_componibile_incorporata)}/"
            f"{hashlib.sha256(rig1_componibile_incorporata).hexdigest()})",
            file=sys.stderr,
        )
        return 1
    sorgente_componibile_ostile = SORGENTE_COMPONIBILE_OSTILE.read_bytes()
    programma_componibile_ostile = build / "talec-parte-anteriore-componibile-ostile.seedbc"
    programma_componibile_ostile.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False,
            verbose=False,
            input_source=sorgente_componibile_ostile,
        )
    )
    diagnostica_componibile = esegui_vm(vm, programma_componibile_ostile)
    if (
        not diagnostica_componibile.startswith(b"TFD1")
        or len(diagnostica_componibile) < 18
        or int.from_bytes(diagnostica_componibile[-12:-8], "little")
        != len(sorgente_componibile_ostile)
    ):
        print("FAIL: il sorgente componibile ostile non produce TFD1 limitata", file=sys.stderr)
        return 1
    eseguibile_componibile = build / "talec-coordinato-componibile"
    ri_componibile = build / "talec-coordinato-componibile.rig1"
    eseguibile_componibile.unlink(missing_ok=True)
    ri_componibile.unlink(missing_ok=True)
    coordinato_componibile = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_COMPONIBILE),
            "-o",
            str(eseguibile_componibile),
            "--conserva-ri",
            str(ri_componibile),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        coordinato_componibile.returncode != 0
        or not ri_componibile.is_file()
        or ri_componibile.read_bytes() != rig1_componibile
        or "RIG1 793 byte" not in coordinato_componibile.stdout
    ):
        print(
            coordinato_componibile.stderr
            or "FAIL: il compilatore pubblico non conserva la RIG1 componibile",
            file=sys.stderr,
        )
        return 1
    esito_componibile = subprocess.run(
        [str(eseguibile_componibile)], check=False
    ).returncode
    if esito_componibile != 42:
        print(
            f"FAIL: il programma componibile termina con {esito_componibile}, atteso 42",
            file=sys.stderr,
        )
        return 1

    testo_componibile = sorgente_componibile.decode("utf-8")
    testo_doppio_errore = testo_componibile.replace(
        "restituisce 1 più 1.", "restituisce 2 più 2.", 1
    )
    varianti_componibili = (
        (
            "prima-successo",
            testo_componibile.replace(
                "restituisce 3 più 4.", "restituisce 2 più 2.", 1
            ),
            30,
        ),
        ("doppio-errore-24", testo_doppio_errore, 24),
        (
            "doppio-errore-37",
            testo_doppio_errore.replace(
                "gestisce(primo, secondo, 24)",
                "gestisce(primo, secondo, 37)",
                1,
            ),
            37,
        ),
    )
    for nome_variante, testo_variante, uscita_attesa in varianti_componibili:
        if testo_variante == testo_componibile:
            print(
                f"FAIL: la variante componibile {nome_variante} non muta il sorgente",
                file=sys.stderr,
            )
            return 1
        sorgente_variante = build / f"componibile-{nome_variante}.tale"
        eseguibile_variante = build / f"componibile-{nome_variante}"
        sorgente_variante.write_text(testo_variante, encoding="utf-8")
        eseguibile_variante.unlink(missing_ok=True)
        coordinato_variante = subprocess.run(
            [
                sys.executable,
                str(COORDINATORE),
                str(sorgente_variante),
                "-o",
                str(eseguibile_variante),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        if (
            coordinato_variante.returncode != 0
            or "RIG1 793 byte" not in coordinato_variante.stdout
        ):
            print(
                coordinato_variante.stderr
                or f"FAIL: il compilatore pubblico rifiuta la variante {nome_variante}",
                file=sys.stderr,
            )
            return 1
        esito_variante = subprocess.run(
            [str(eseguibile_variante)], check=False
        ).returncode
        if esito_variante != uscita_attesa:
            print(
                f"FAIL: la variante componibile {nome_variante} termina con "
                f"{esito_variante}, atteso {uscita_attesa}",
                file=sys.stderr,
            )
            return 1

    for nome_scalare, percorso_scalare, dimensione_rig1 in SORGENTI_SCALARI:
        sorgente_scalare = percorso_scalare.read_bytes()
        involucro_scalare = emettitore.emit_talec_parte_anteriore_scalare(
            write=False,
            verbose=False,
            input_source=sorgente_scalare,
        )
        if (
            nome_scalare == "coppia"
            and involucro_scalare != SEEDBC_PARTE_ANTERIORE_SCALARE.read_bytes()
        ):
            print("FAIL: la parte anteriore scalare non è riproducibile", file=sys.stderr)
            return 1
        programma_scalare = build / f"talec-parte-anteriore-scalare-{nome_scalare}.seedbc"
        programma_scalare.write_bytes(involucro_scalare)
        t0z1_scalare = esegui_vm(vm, programma_scalare)
        ingresso_scalare_atteso = (
            "TalecLegamiScalariDirettoFrontend"
            if nome_scalare in {
                "legami", "iterazione", "coppia", "vettore",
                "vettore-unitario", "vettore-iterato", "vettore-ternario",
                "vettore-parametro", "vettore-posseduto",
                "vettore-posseduto-lunghezza",
                "prestito-accesso", "prestito-lunghezza",
                "prestito-due-proprietari",
                "doppio-prestito-somma", "doppio-prestito-ordine",
            }
            else "TalecVentaglioCondizionaleDueConsumatoriDirettoFrontend"
        )
        esito_scalare_atteso = bytes(
            riferimento.call(
                ingresso_scalare_atteso,
                [list(sorgente_scalare), len(sorgente_scalare)],
            )
        )
        t0z1_scalare_attesa = esito_scalare_atteso[12:]
        if (
            t0z1_scalare != t0z1_scalare_attesa
            or not t0z1_scalare.startswith(b"T0Z1")
        ):
            print(
                f"FAIL: parte anteriore scalare {nome_scalare} non produce T0Z1 attesa",
                file=sys.stderr,
            )
            return 1
        programma_abbassatore = build / f"talec-rig1-scalare-{nome_scalare}.seedbc"
        programma_abbassatore.write_bytes(
            emettitore.emit_talec_rig1(
                write=False,
                verbose=False,
                input_t0z=t0z1_scalare,
            )
        )
        rig1_scalare = esegui_vm(vm, programma_abbassatore)
        rig1_scalare_attesa = bytes(
            riferimento.call(
                "TalecRIG1DaT0Z",
                [list(t0z1_scalare_attesa), len(t0z1_scalare_attesa)],
            )
        )
        if (
            rig1_scalare != rig1_scalare_attesa
            or len(rig1_scalare) != dimensione_rig1
            or not rig1_scalare.startswith(b"RIG1")
        ):
            print(
                f"FAIL: abbassamento scalare {nome_scalare} non produce RIG1 attesa",
                file=sys.stderr,
            )
            return 1
        if nome_scalare == "iterazione":
            documento_iterazione = oracolo_rig1.decodifica_ri_binaria(
                rig1_scalare
            )
            blocchi_iterazione = documento_iterazione["procedure"][0]["blocchi"]
            if (
                [blocco["nome"] for blocco in blocchi_iterazione]
                != ["ingresso", "intestazione", "corpo", "uscita"]
                or [
                    istruzione["operazione"]
                    for istruzione in blocchi_iterazione[1]["istruzioni"]
                ][-2:]
                != ["confronta_minore_senza_segno", "salta_se_con"]
                or blocchi_iterazione[2]["istruzioni"][-1].get("blocco")
                != "intestazione"
                or oracolo_rig1.esegui_ri(
                    documento_iterazione, "principale", ()
                )
                != 42
                or oracolo_rig1.codifica_ri_binaria(documento_iterazione)
                != rig1_scalare
            ):
                print("FAIL: forma o round-trip RIG1 dell'iterazione", file=sys.stderr)
                return 1
        if nome_scalare == "coppia":
            documento_coppia = oracolo_rig1.decodifica_ri_binaria(rig1_scalare)
            blocchi_coppia = documento_coppia["procedure"][0]["blocchi"]
            accessi_coppia = [
                istruzione
                for blocco in blocchi_coppia
                for istruzione in blocco["istruzioni"]
                if istruzione["operazione"] == "elemento_coppia_totalizzato"
            ]
            if (
                [blocco["nome"] for blocco in blocchi_coppia]
                != ["ingresso", "intestazione", "corpo", "uscita"]
                or len(accessi_coppia) != 1
                or accessi_coppia[0]
                != {
                    "operazione": "elemento_coppia_totalizzato",
                    "destinazione": "%10",
                    "tipo": "Intero",
                    "primo": 19,
                    "secondo": 42,
                    "indice": "%7",
                    "ripiego": 0,
                }
                or oracolo_rig1.esegui_ri(documento_coppia, "principale", ())
                != 42
                or oracolo_rig1.codifica_ri_binaria(documento_coppia)
                != rig1_scalare
            ):
                print("FAIL: forma o semantica RIG1 della visita alla coppia", file=sys.stderr)
                return 1

            for etichetta, inizio, limite, ripiego, atteso in (
                ("zero", 0, 1, 7, 19),
                ("uno", 1, 2, 7, 42),
                ("fuori", 2, 3, 7, 7),
            ):
                variante = copy.deepcopy(documento_coppia)
                ingresso_variante = variante["procedure"][0]["blocchi"][0]["istruzioni"]
                ingresso_variante[0]["valore"] = inizio
                ingresso_variante[1]["valore"] = limite
                accesso_variante = next(
                    istruzione
                    for blocco in variante["procedure"][0]["blocchi"]
                    for istruzione in blocco["istruzioni"]
                    if istruzione["operazione"] == "elemento_coppia_totalizzato"
                )
                accesso_variante["ripiego"] = ripiego
                rig1_variante = oracolo_rig1.codifica_ri_binaria(variante)
                if oracolo_rig1.esegui_ri(variante, "principale", ()) != atteso:
                    print(f"FAIL: accesso totalizzato alla coppia, indice {etichetta}", file=sys.stderr)
                    return 1

                programma_variante_coppia = build / f"talec-rig1-coppia-{etichetta}.seedbc"
                programma_variante_coppia.write_bytes(
                    emettitore.emit_talec_rig1_backend(
                        write=False,
                        verbose=False,
                        input_rig1=rig1_variante,
                    )
                )
                if not esegui_vm(vm, programma_variante_coppia).startswith(b"TALO"):
                    print(f"FAIL: backend Seed rifiuta la coppia, indice {etichetta}", file=sys.stderr)
                    return 1

            firma_accesso = bytes((19, 10, 0, 1, 19, 0, 42, 0, 7, 0, 0, 0))
            posizione_accesso = rig1_scalare.find(firma_accesso)
            if posizione_accesso < 0:
                print("FAIL: accesso totalizzato non localizzabile nella RIG1", file=sys.stderr)
                return 1
            corrotti_coppia: list[bytes] = []
            corrotto = bytearray(rig1_scalare)
            corrotto[posizione_accesso + 3] = 2
            corrotti_coppia.append(bytes(corrotto))
            corrotto = bytearray(rig1_scalare)
            corrotto[posizione_accesso + 8 : posizione_accesso + 10] = (16).to_bytes(2, "little")
            corrotti_coppia.append(bytes(corrotto))
            corrotto = bytearray(rig1_scalare[:-1])
            corrotti_coppia.append(bytes(corrotto))
            for indice_corrotto, rig1_corrotto in enumerate(corrotti_coppia):
                try:
                    oracolo_rig1.decodifica_ri_binaria(rig1_corrotto)
                except (ValueError, oracolo_rig1.ErroreRI):
                    pass
                else:
                    print(
                        f"FAIL: oracolo accetta RIG1 coppia ostile {indice_corrotto}",
                        file=sys.stderr,
                    )
                    return 1
                programma_corrotto = build / f"talec-rig1-coppia-ostile-{indice_corrotto}.seedbc"
                programma_corrotto.write_bytes(
                    emettitore.emit_talec_rig1_backend(
                        write=False,
                        verbose=False,
                        input_rig1=rig1_corrotto,
                    )
                )
                if not esegui_vm(vm, programma_corrotto).startswith(b"TRG1"):
                    print(
                        f"FAIL: backend Seed accetta RIG1 coppia ostile {indice_corrotto}",
                        file=sys.stderr,
                    )
                    return 1

        if nome_scalare in {"vettore-unitario", "vettore-iterato", "vettore-ternario"}:
            documento_vettore_iterato = oracolo_rig1.decodifica_ri_binaria(
                rig1_scalare
            )
            blocchi_vettore_iterato = documento_vettore_iterato["procedure"][0]["blocchi"]
            istruzioni_vettore_iterato = [
                istruzione
                for blocco in blocchi_vettore_iterato
                for istruzione in blocco["istruzioni"]
            ]
            accessi_vettore_iterato = [
                istruzione
                for istruzione in istruzioni_vettore_iterato
                if istruzione["operazione"] == "elemento_vettore_totalizzato"
            ]
            costanti_vettore_iterato = [
                istruzione
                for istruzione in istruzioni_vettore_iterato
                if istruzione["operazione"] == "costante_vettore_compatto"
            ]
            descrittore_vettore_iterato = costanti_vettore_iterato[0]["descrittore"] if costanti_vettore_iterato else 0
            if (
                [blocco["nome"] for blocco in blocchi_vettore_iterato]
                != ["ingresso", "intestazione", "corpo", "uscita"]
                or len(costanti_vettore_iterato) != 1
                or (descrittore_vettore_iterato >> 48) not in (1, 2, 3)
                or accessi_vettore_iterato
                != [{
                    "operazione": "elemento_vettore_totalizzato",
                    "destinazione": "%7",
                    "tipo": "Intero",
                    "vettore": "%0",
                    "indice": "%3",
                    "ripiego": 0,
                }]
                or oracolo_rig1.esegui_ri(
                    documento_vettore_iterato, "principale", ()
                )
                != 42
                or oracolo_rig1.codifica_ri_binaria(documento_vettore_iterato)
                != rig1_scalare
            ):
                print(
                    "FAIL: forma, legame o semantica RIG1 del vettore iterato",
                    file=sys.stderr,
                )
                return 1

            if nome_scalare == "vettore-iterato":
                for etichetta, inizio, limite, ripiego, atteso in (
                    ("zero", 0, 1, 7, 19),
                    ("uno", 1, 2, 7, 42),
                    ("fuori", 2, 3, 7, 7),
                ):
                    variante = copy.deepcopy(documento_vettore_iterato)
                    ingresso_variante = variante["procedure"][0]["blocchi"][0]["istruzioni"]
                    ingresso_variante[1]["valore"] = inizio
                    ingresso_variante[2]["valore"] = limite
                    accesso_variante = next(
                        istruzione
                        for blocco in variante["procedure"][0]["blocchi"]
                        for istruzione in blocco["istruzioni"]
                        if istruzione["operazione"] == "elemento_vettore_totalizzato"
                    )
                    accesso_variante["ripiego"] = ripiego
                    rig1_variante = oracolo_rig1.codifica_ri_binaria(variante)
                    if oracolo_rig1.esegui_ri(variante, "principale", ()) != atteso:
                        print(f"FAIL: accesso totalizzato al vettore, indice {etichetta}", file=sys.stderr)
                        return 1
                    if oracolo_rig1.codifica_ri_binaria(
                        oracolo_rig1.decodifica_ri_binaria(rig1_variante)
                    ) != rig1_variante:
                        print(f"FAIL: round-trip del vettore, indice {etichetta}", file=sys.stderr)
                        return 1

            firma_costante_vettore = bytes((21, 0, 0, 5))
            firma_accesso_vettore = bytes((22, 7, 0, 1, 0, 0, 3, 0, 0, 0))
            posizione_costante_vettore = rig1_scalare.find(firma_costante_vettore)
            posizione_accesso_vettore = rig1_scalare.find(firma_accesso_vettore)
            if posizione_costante_vettore < 0 or posizione_accesso_vettore < 0:
                print("FAIL: descrittore o accesso al vettore non localizzabile nella RIG1", file=sys.stderr)
                return 1
            corrotti_vettore: list[bytes] = []
            for offset, valore, ampiezza in (
                (11, 1, 1),
                (10, 0, 1),
            ):
                corrotto = bytearray(rig1_scalare)
                corrotto[
                    posizione_costante_vettore + offset:
                    posizione_costante_vettore + offset + ampiezza
                ] = valore.to_bytes(ampiezza, "little")
                corrotti_vettore.append(bytes(corrotto))
            if (descrittore_vettore_iterato >> 48) < 3:
                corrotto = bytearray(rig1_scalare)
                corrotto[posizione_costante_vettore + 8:posizione_costante_vettore + 10] = (1).to_bytes(2, "little")
                corrotti_vettore.append(bytes(corrotto))
            for offset, valore in ((4, 1), (6, 0), (4, 99)):
                corrotto = bytearray(rig1_scalare)
                corrotto[
                    posizione_accesso_vettore + offset:
                    posizione_accesso_vettore + offset + 2
                ] = valore.to_bytes(2, "little")
                corrotti_vettore.append(bytes(corrotto))
            for indice_corrotto, rig1_corrotto in enumerate(corrotti_vettore):
                try:
                    oracolo_rig1.decodifica_ri_binaria(rig1_corrotto)
                except (ValueError, oracolo_rig1.ErroreRI):
                    pass
                else:
                    print(
                        f"FAIL: oracolo accetta RIG1 vettore ostile {indice_corrotto}",
                        file=sys.stderr,
                    )
                    return 1
                programma_corrotto = build / f"talec-rig1-vettore-ostile-{indice_corrotto}.seedbc"
                programma_corrotto.write_bytes(
                    emettitore.emit_talec_rig1_backend(
                        write=False,
                        verbose=False,
                        input_rig1=rig1_corrotto,
                    )
                )
                if not esegui_vm(vm, programma_corrotto).startswith(b"TRG1"):
                    print(
                        f"FAIL: backend Seed accetta RIG1 vettore ostile {indice_corrotto}",
                        file=sys.stderr,
                    )
                    return 1

        if nome_scalare == "vettore-parametro":
            documento_vettore_parametro = oracolo_rig1.decodifica_ri_binaria(
                rig1_scalare
            )
            procedure_vettore_parametro = documento_vettore_parametro["procedure"]
            if (
                [procedura["nome"] for procedura in procedure_vettore_parametro]
                != ["ultimo", "principale"]
                or procedure_vettore_parametro[0]["parametri"]
                != ["VettoreCompatto[Intero]"]
                or [
                    istruzione["operazione"]
                    for istruzione in procedure_vettore_parametro[0]["blocchi"][0]["istruzioni"]
                ]
                != [
                    "parametro", "costante", "elemento_vettore_totalizzato",
                    "restituisci",
                ]
                or [
                    istruzione["operazione"]
                    for istruzione in procedure_vettore_parametro[1]["blocchi"][0]["istruzioni"]
                ]
                != ["costante_vettore_compatto", "chiama", "restituisci"]
                or oracolo_rig1.esegui_ri(
                    documento_vettore_parametro, "principale", ()
                )
                != 42
                or oracolo_rig1.codifica_ri_binaria(documento_vettore_parametro)
                != rig1_scalare
            ):
                print(
                    "FAIL: il descrittore non attraversa firma, parametro e chiamata RIG1",
                    file=sys.stderr,
                )
                return 1

            firme_mutazioni = (
                (b"\x06\x00ultimo\x02\x01\x05\x01", 10, b"\x01"),
                (b"\x01\x00\x00\x05\x00", 3, b"\x01"),
                (b"\x16\x02\x00\x01\x00\x00\x01\x00\x00\x00", 4, b"\x63\x00"),
                (b"\x15\x00\x00\x05\x0a\x00\x0b\x00\x2a\x00\x03\x00", 11, b"\x01"),
                (b"\x06\x01\x00\x01\x00\x00\x01\x00\x00", 4, b"\x01\x00"),
            )
            for indice_corrotto, (firma, scarto, sostituzione) in enumerate(
                firme_mutazioni
            ):
                posizione = rig1_scalare.find(firma)
                if posizione < 0:
                    print(
                        f"FAIL: campo RIG1 del passaggio vettore non localizzabile {indice_corrotto}",
                        file=sys.stderr,
                    )
                    return 1
                rig1_corrotto = bytearray(rig1_scalare)
                inizio = posizione + scarto
                rig1_corrotto[inizio:inizio + len(sostituzione)] = sostituzione
                programma_corrotto = (
                    build / f"talec-rig1-vettore-parametro-ostile-{indice_corrotto}.seedbc"
                )
                programma_corrotto.write_bytes(
                    emettitore.emit_talec_rig1_backend(
                        write=False,
                        verbose=False,
                        input_rig1=bytes(rig1_corrotto),
                    )
                )
                if not esegui_vm(vm, programma_corrotto).startswith(b"TRG1"):
                    print(
                        f"FAIL: backend Seed accetta passaggio vettore ostile {indice_corrotto}",
                        file=sys.stderr,
                    )
                    return 1

        if nome_scalare in {
            "vettore-posseduto", "vettore-posseduto-lunghezza"
        }:
            documento_posseduto = oracolo_rig1.decodifica_ri_binaria(
                rig1_scalare
            )
            istruzioni_possedute = documento_posseduto["procedure"][0]["blocchi"][0]["istruzioni"]
            operazioni_possedute = [
                istruzione["operazione"] for istruzione in istruzioni_possedute
            ]
            operazioni_attese = (
                [
                    "inizializza_vettore_posseduto", "costante",
                    "elemento_vettore_posseduto_totalizzato", "restituisci",
                ]
                if nome_scalare == "vettore-posseduto"
                else [
                    "inizializza_vettore_posseduto", "costante", "costante",
                    "somma", "restituisci",
                ]
            )
            if (
                operazioni_possedute != operazioni_attese
                or istruzioni_possedute[0].get("tipo")
                != "VettorePosseduto[Intero;4]"
                or oracolo_rig1.esegui_ri(
                    documento_posseduto, "principale", ()
                ) != 42
                or oracolo_rig1.codifica_ri_binaria(documento_posseduto)
                != rig1_scalare
            ):
                print(
                    f"FAIL: forma o semantica RIG1 posseduta {nome_scalare}",
                    file=sys.stderr,
                )
                return 1

        if nome_scalare.startswith("prestito-"):
            documento_prestito = oracolo_rig1.decodifica_ri_binaria(rig1_scalare)
            ausiliaria_prestito = documento_prestito["procedure"][0]
            operazioni_prestito = [
                istruzione["operazione"]
                for istruzione in ausiliaria_prestito["blocchi"][0]["istruzioni"]
            ]
            if (
                ausiliaria_prestito["parametri"]
                != ["PrestitoImmutabile[VettorePosseduto[Intero;4]]"]
                or (
                    nome_scalare == "prestito-accesso"
                    and "elemento_prestito_immutabile_totalizzato"
                    not in operazioni_prestito
                )
                or oracolo_rig1.esegui_ri(
                    documento_prestito, "principale", ()
                ) != 42
                or oracolo_rig1.codifica_ri_binaria(documento_prestito)
                != rig1_scalare
            ):
                print(
                    f"FAIL: forma, durata o semantica RIG1 del {nome_scalare}",
                    file=sys.stderr,
                )
                return 1

            if nome_scalare == "prestito-accesso":
                firme_mutazioni = (
                    (b"\x02\x01\x07\x01\x00\x01\x00", 2, b"\x01"),
                    (b"\x17\x00\x00\x06", 3, b"\x01"),
                    (b"\x19\x02\x00\x01\x00\x00\x01\x00\x00\x00", 0, b"\x03"),
                    (b"\x06\x01\x00\x01\x00\x00\x01\x00\x00", 7, b"\x01\x00"),
                    (b"\x19\x02\x00\x01\x00\x00\x01\x00\x00\x00", 4, b"\x01\x00"),
                )
                for indice_corrotto, (firma, scarto, sostituzione) in enumerate(
                    firme_mutazioni
                ):
                    posizione = rig1_scalare.find(firma)
                    if posizione < 0:
                        print(
                            f"FAIL: campo del prestito non localizzabile {indice_corrotto}",
                            file=sys.stderr,
                        )
                        return 1
                    corrotto = bytearray(rig1_scalare)
                    inizio = posizione + scarto
                    corrotto[inizio:inizio + len(sostituzione)] = sostituzione
                    rig1_corrotto = bytes(corrotto)
                    try:
                        oracolo_rig1.decodifica_ri_binaria(rig1_corrotto)
                    except (ValueError, oracolo_rig1.ErroreRI):
                        pass
                    else:
                        print(
                            f"FAIL: oracolo accetta prestito RIG1 ostile {indice_corrotto}",
                            file=sys.stderr,
                        )
                        return 1
                    programma_corrotto = build / f"talec-rig1-prestito-ostile-{indice_corrotto}.seedbc"
                    programma_corrotto.write_bytes(
                        emettitore.emit_talec_rig1_backend(
                            write=False,
                            verbose=False,
                            input_rig1=rig1_corrotto,
                        )
                    )
                    if not esegui_vm(vm, programma_corrotto).startswith(b"TRG1"):
                        print(
                            f"FAIL: backend Seed accetta prestito RIG1 ostile {indice_corrotto}",
                            file=sys.stderr,
                        )
                        return 1

        if nome_scalare.startswith("doppio-prestito-"):
            dimensione_t0z1, dimensione_talo, impronta_macho = (
                EVIDENZE_DOPPIO_PRESTITO[nome_scalare]
            )
            documento_prestito = oracolo_rig1.decodifica_ri_binaria(rig1_scalare)
            ausiliaria_prestito, principale_prestito = documento_prestito["procedure"]
            firma_doppia = [
                "PrestitoImmutabile[VettorePosseduto[Intero;4]]",
                "PrestitoImmutabile[VettorePosseduto[Intero;4]]",
            ]
            istruzioni_ausiliaria = ausiliaria_prestito["blocchi"][0]["istruzioni"]
            istruzioni_principale = principale_prestito["blocchi"][0]["istruzioni"]
            parametri_prestito = [
                istruzione
                for istruzione in istruzioni_ausiliaria
                if istruzione["operazione"] == "parametro"
            ]
            accessi_prestito = [
                istruzione
                for istruzione in istruzioni_ausiliaria
                if istruzione["operazione"]
                == "elemento_prestito_immutabile_totalizzato"
            ]
            chiamata_prestito = next(
                istruzione
                for istruzione in istruzioni_principale
                if istruzione["operazione"] == "chiama"
            )
            if (
                len(t0z1_scalare) != dimensione_t0z1
                or
                ausiliaria_prestito["parametri"] != firma_doppia
                or [p.get("indice") for p in parametri_prestito] != [0, 1]
                or len(accessi_prestito) != 2
                or chiamata_prestito.get("argomenti") != ["%0", "%1"]
                or oracolo_rig1.esegui_ri(
                    documento_prestito, "principale", ()
                ) != 42
                or oracolo_rig1.codifica_ri_binaria(documento_prestito)
                != rig1_scalare
            ):
                print(
                    f"FAIL: forma, non alias o ordine RIG1 del {nome_scalare}",
                    file=sys.stderr,
                )
                return 1

            programma_posteriore = (
                build / f"talec-rig1-doppio-prestito-{nome_scalare}.seedbc"
            )
            programma_posteriore.write_bytes(
                emettitore.emit_talec_rig1_backend(
                    write=False,
                    verbose=False,
                    input_rig1=rig1_scalare,
                )
            )
            talo_prestito = esegui_vm(vm, programma_posteriore)
            programma_collegatore = (
                build / f"taleld-rig1-doppio-prestito-{nome_scalare}.seedbc"
            )
            programma_collegatore.write_bytes(
                emettitore.emit_taleld_rig1(
                    write=False,
                    verbose=False,
                    input_talo=talo_prestito,
                )
            )
            macho_prestito = esegui_vm(vm, programma_collegatore)
            if (
                len(talo_prestito) != dimensione_talo
                or len(macho_prestito) != 20480
                or hashlib.sha256(macho_prestito).hexdigest() != impronta_macho
            ):
                print(
                    f"FAIL: evidenza binaria del {nome_scalare}",
                    file=sys.stderr,
                )
                return 1

            if nome_scalare == "doppio-prestito-somma":
                firme_mutazioni = (
                    (b"\x02\x02\x07\x07\x01\x00", 3, b"\x01"),
                    (b"\x01\x03\x00\x07\x01", 4, b"\x00"),
                    (
                        b"\x06\x02\x00\x01\x00\x00\x02\x00\x00\x01\x00",
                        9,
                        b"\x00\x00",
                    ),
                    (
                        b"\x06\x02\x00\x01\x00\x00\x02\x00\x00\x01\x00",
                        9,
                        b"\x02\x00",
                    ),
                    (b"\x19\x05\x00\x01\x03\x00\x04\x00\x00\x00", 4, b"\x02\x00"),
                )
                for indice_corrotto, (firma, scarto, sostituzione) in enumerate(
                    firme_mutazioni
                ):
                    posizione = rig1_scalare.find(firma)
                    if posizione < 0:
                        print(
                            f"FAIL: campo del doppio prestito non localizzabile {indice_corrotto}",
                            file=sys.stderr,
                        )
                        return 1
                    corrotto = bytearray(rig1_scalare)
                    inizio = posizione + scarto
                    corrotto[inizio:inizio + len(sostituzione)] = sostituzione
                    rig1_corrotto = bytes(corrotto)
                    try:
                        oracolo_rig1.decodifica_ri_binaria(rig1_corrotto)
                    except (ValueError, oracolo_rig1.ErroreRI):
                        pass
                    else:
                        print(
                            f"FAIL: oracolo accetta doppio prestito RIG1 ostile {indice_corrotto}",
                            file=sys.stderr,
                        )
                        return 1
                    programma_corrotto = (
                        build / f"talec-rig1-doppio-prestito-ostile-{indice_corrotto}.seedbc"
                    )
                    programma_corrotto.write_bytes(
                        emettitore.emit_talec_rig1_backend(
                            write=False,
                            verbose=False,
                            input_rig1=rig1_corrotto,
                        )
                    )
                    if not esegui_vm(vm, programma_corrotto).startswith(b"TRG1"):
                        print(
                            f"FAIL: backend Seed accetta doppio prestito RIG1 ostile {indice_corrotto}",
                            file=sys.stderr,
                        )
                        return 1

        if nome_scalare == "vettore":
            documento_vettore = oracolo_rig1.decodifica_ri_binaria(
                rig1_scalare
            )
            istruzioni_vettore = documento_vettore["procedure"][0]["blocchi"][0][
                "istruzioni"
            ]
            if (
                len(t0z1_scalare) != 76
                or [istruzione["operazione"] for istruzione in istruzioni_vettore]
                != [
                    "costante",
                    "costante",
                    "forma_prodotto",
                    "componente_prodotto",
                    "restituisci",
                ]
                or istruzioni_vettore[2].get("tipo")
                != "Prodotto[Intero,Intero]"
                or istruzioni_vettore[3].get("indice") != 1
                or oracolo_rig1.esegui_ri(
                    documento_vettore, "principale", ()
                )
                != 42
                or oracolo_rig1.codifica_ri_binaria(documento_vettore)
                != rig1_scalare
            ):
                print("FAIL: forma o semantica RIG1 del vettore nominato", file=sys.stderr)
                return 1

            si_elementare = emettitore._load_interprete()
            sorgente_emettitore = si_elementare.load_seed(
                emettitore.SEED_TALEC_FUNZIONI_FRONTEND
            )
            emettitore_elementare = emettitore.StructuredEmitter(
                si_elementare,
                sorgente_emettitore,
                compatta_codice=True,
                compatta_rami_vuoti=True,
                compatta_assegnazioni_inerti=True,
                compatta_letterali_byte=False,
            )
            involucro_elementare = emettitore_elementare.build_entry_with_bytes(
                "TalecTale0ParteAnterioreScalareEsterna",
                sorgente_scalare,
                pack_u64=True,
            )
            if len(involucro_elementare) <= len(involucro_scalare):
                print(
                    "FAIL: la compattazione dei letterali non riduce l'involucro",
                    file=sys.stderr,
                )
                return 1

        if nome_scalare == "iterazione":
            posizione_parametro = rig1_scalare.find(b"\x0b\x03\x00\x01\x00")
            posizione_diramazione = rig1_scalare.find(b"\x12\x06\x00\x02\x00\x03\x00\x03")
            if posizione_parametro < 0 or posizione_diramazione < 0:
                print("FAIL: istruzioni iterative non localizzabili", file=sys.stderr)
                return 1
            corrotti_iterazione: list[bytes] = []
            corrotto = bytearray(rig1_scalare)
            corrotto[6:10] = (len(corrotto) + 1).to_bytes(4, "little")
            corrotti_iterazione.append(bytes(corrotto))
            corrotto = bytearray(rig1_scalare)
            corrotto[posizione_parametro + 4] = 2
            corrotti_iterazione.append(bytes(corrotto))
            corrotto = bytearray(rig1_scalare)
            corrotto[posizione_diramazione + 7] = 2
            corrotti_iterazione.append(bytes(corrotto))
            corrotto = bytearray(rig1_scalare)
            corrotto[posizione_diramazione + 3 : posizione_diramazione + 5] = (9).to_bytes(2, "little")
            corrotti_iterazione.append(bytes(corrotto))
            for indice_corrotto, rig1_corrotto in enumerate(corrotti_iterazione):
                try:
                    oracolo_rig1.decodifica_ri_binaria(rig1_corrotto)
                except (ValueError, oracolo_rig1.ErroreRI):
                    pass
                else:
                    print(
                        f"FAIL: oracolo accetta RIG1 iterativa ostile {indice_corrotto}",
                        file=sys.stderr,
                    )
                    return 1
                programma_corrotto = build / f"talec-rig1-iterazione-ostile-{indice_corrotto}.seedbc"
                programma_corrotto.write_bytes(
                    emettitore.emit_talec_rig1_backend(
                        write=False,
                        verbose=False,
                        input_rig1=rig1_corrotto,
                    )
                )
                if not esegui_vm(vm, programma_corrotto).startswith(b"TRG1"):
                    print(
                        f"FAIL: backend Seed accetta RIG1 iterativa ostile {indice_corrotto}",
                        file=sys.stderr,
                    )
                    return 1

            sorgente_vuota = sorgente_scalare.replace(
                b"da 0 fino 7", b"da 7 fino 0", 1
            )
            percorso_vuoto = build / "talec-scalare-iterazione-vuota.tale"
            percorso_vuoto.write_bytes(sorgente_vuota)
            ri_vuota = bytes(
                riferimento.call(
                    "TalecLegamiScalariDirettoFrontend",
                    [list(sorgente_vuota), len(sorgente_vuota)],
                )
            )[12:]
            ri_vuota = bytes(
                riferimento.call("TalecRIG1DaT0Z", [list(ri_vuota), len(ri_vuota)])
            )
            if oracolo_rig1.esegui_ri(
                oracolo_rig1.decodifica_ri_binaria(ri_vuota), "principale", ()
            ) != 21:
                print("FAIL: intervallo iterativo vuoto nella RIG1", file=sys.stderr)
                return 1
            eseguibile_vuoto = build / "talec-scalare-iterazione-vuota"
            coordinato_vuoto = subprocess.run(
                [
                    sys.executable,
                    str(COORDINATORE),
                    str(percorso_vuoto),
                    "-o",
                    str(eseguibile_vuoto),
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            if (
                coordinato_vuoto.returncode != 0
                or subprocess.run([str(eseguibile_vuoto)], check=False).returncode
                != 21
            ):
                print(
                    coordinato_vuoto.stderr
                    or "FAIL: intervallo iterativo vuoto nel percorso pubblico",
                    file=sys.stderr,
                )
                return 1
        eseguibile_scalare = build / f"talec-coordinato-scalare-{nome_scalare}"
        ri_scalare = build / f"talec-coordinato-scalare-{nome_scalare}.rig1"
        eseguibile_scalare.unlink(missing_ok=True)
        ri_scalare.unlink(missing_ok=True)
        coordinato_scalare = subprocess.run(
            [
                sys.executable,
                str(COORDINATORE),
                str(percorso_scalare),
                "-o",
                str(eseguibile_scalare),
                "--conserva-ri",
                str(ri_scalare),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        if (
            coordinato_scalare.returncode != 0
            or not ri_scalare.is_file()
            or ri_scalare.read_bytes() != rig1_scalare
            or subprocess.run([str(eseguibile_scalare)], check=False).returncode != 42
        ):
            print(
                coordinato_scalare.stderr
                or f"FAIL: percorso pubblico scalare {nome_scalare}",
                file=sys.stderr,
            )
            return 1
        if nome_scalare == "coppia":
            pre_firma_a = build / "talec-scalare-deterministico-a.macho.pre"
            pre_firma_b = build / "talec-scalare-deterministico-b.macho.pre"
            for percorso_pre_firma in (pre_firma_a, pre_firma_b):
                percorso_pre_firma.unlink(missing_ok=True)
                esito_pre_firma = subprocess.run(
                    [
                        sys.executable,
                        str(COORDINATORE),
                        str(percorso_scalare),
                        "-o",
                        str(percorso_pre_firma),
                        "--pre-firma",
                    ],
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                )
                if esito_pre_firma.returncode != 0:
                    print(
                        esito_pre_firma.stderr
                        or "FAIL: Mach-O scalare pre-firma non prodotto",
                        file=sys.stderr,
                    )
                    return 1
            pre_firma = pre_firma_a.read_bytes()
            if (
                pre_firma != pre_firma_b.read_bytes()
                or len(pre_firma) != 20480
                or hashlib.sha256(pre_firma).hexdigest()
                != "6d22758bfeec97077524dbc685920a14e5641b72b25423620b4368a7228513bf"
            ):
                print("FAIL: Mach-O scalare pre-firma non deterministico", file=sys.stderr)
                return 1

    sorgente_unione = SORGENTE_UNIONE_COMPOSTA.read_bytes()
    programma_unione = build / "talec-parte-anteriore-unione-composta.seedbc"
    programma_unione.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False,
            verbose=False,
            input_source=sorgente_unione,
        )
    )
    t0z1_unione_prodotta = esegui_vm(vm, programma_unione)
    esito_unione_atteso = bytes(
        riferimento.call(
            "TalecRisultatoCompostoAttraversoUnioneDirettoFrontend",
            [list(sorgente_unione), len(sorgente_unione)],
        )
    )
    t0z1_unione = esito_unione_atteso[12:]
    if t0z1_unione_prodotta != t0z1_unione or len(t0z1_unione) != 160:
        print("FAIL: controllo con unione composta non produce T0Z1 attesa", file=sys.stderr)
        return 1
    programma_abbassatore_unione = build / "talec-rig1-unione-composta.seedbc"
    programma_abbassatore_unione.write_bytes(
        emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            input_t0z=t0z1_unione_prodotta,
        )
    )
    rig1_unione = esegui_vm(vm, programma_abbassatore_unione)
    rig1_unione_attesa = bytes(
        riferimento.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(t0z1_unione), len(t0z1_unione)],
        )
    )
    if rig1_unione != rig1_unione_attesa or len(rig1_unione) != 325:
        print("FAIL: controllo con unione composta non produce RIG1 attesa", file=sys.stderr)
        return 1
    for etichetta, sorgente_variante, uscita_attesa in (
        ("errore", sorgente_unione, 42),
        ("ramo-vero", sorgente_unione.replace(b"42 uguale 0", b"42 uguale 42", 1), 30),
    ):
        percorso_variante = build / f"talec-unione-composta-{etichetta}.tale"
        eseguibile_variante = build / f"talec-unione-composta-{etichetta}"
        ri_variante = build / f"talec-unione-composta-{etichetta}.rig1"
        percorso_variante.write_bytes(sorgente_variante)
        eseguibile_variante.unlink(missing_ok=True)
        ri_variante.unlink(missing_ok=True)
        coordinato_variante = subprocess.run(
            [
                sys.executable,
                str(COORDINATORE),
                str(percorso_variante),
                "-o",
                str(eseguibile_variante),
                "--conserva-ri",
                str(ri_variante),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        if (
            coordinato_variante.returncode != 0
            or not ri_variante.is_file()
            or len(ri_variante.read_bytes()) != 325
            or subprocess.run([str(eseguibile_variante)], check=False).returncode
            != uscita_attesa
        ):
            print(
                coordinato_variante.stderr
                or f"FAIL: variante unione composta {etichetta}",
                file=sys.stderr,
            )
            return 1

    sorgente_parametrica = SORGENTE_UNIONE_COMPOSTA_PARAMETRICA.read_bytes()
    programma_parametrico = build / "talec-parte-anteriore-unione-composta-parametrica.seedbc"
    programma_parametrico.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False,
            verbose=False,
            input_source=sorgente_parametrica,
        )
    )
    t0z1_parametrica_prodotta = esegui_vm(vm, programma_parametrico)
    esito_parametrico_atteso = bytes(
        riferimento.call(
            "TalecRisultatoCompostoAttraversoUnioneDirettoFrontend",
            [list(sorgente_parametrica), len(sorgente_parametrica)],
        )
    )
    t0z1_parametrica = esito_parametrico_atteso[12:]
    if (
        t0z1_parametrica_prodotta != t0z1_parametrica
        or len(t0z1_parametrica) != 163
        or b"fallisce" not in t0z1_parametrica
        or b"propaga" not in t0z1_parametrica
    ):
        print("FAIL: nomi parametrici non conservati nella T0Z1 composta", file=sys.stderr)
        return 1
    programma_abbassatore_parametrico = build / "talec-rig1-unione-composta-parametrica.seedbc"
    programma_abbassatore_parametrico.write_bytes(
        emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            input_t0z=t0z1_parametrica_prodotta,
        )
    )
    rig1_parametrica = esegui_vm(vm, programma_abbassatore_parametrico)
    rig1_parametrica_attesa = bytes(
        riferimento.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(t0z1_parametrica), len(t0z1_parametrica)],
        )
    )
    if (
        rig1_parametrica != rig1_parametrica_attesa
        or len(rig1_parametrica) != 328
        or b"fallisce" not in rig1_parametrica
        or b"propaga" not in rig1_parametrica
    ):
        print("FAIL: nomi parametrici non conservati nella RIG1 composta", file=sys.stderr)
        return 1
    for etichetta, sorgente_variante, uscita_attesa in (
        ("ramo-vero", sorgente_parametrica, 33),
        (
            "inoltro-errore",
            sorgente_parametrica.replace(b"40 uguale 40", b"40 uguale 0", 1),
            40,
        ),
    ):
        percorso_variante = build / f"talec-unione-parametrica-{etichetta}.tale"
        eseguibile_variante = build / f"talec-unione-parametrica-{etichetta}"
        ri_variante = build / f"talec-unione-parametrica-{etichetta}.rig1"
        percorso_variante.write_bytes(sorgente_variante)
        eseguibile_variante.unlink(missing_ok=True)
        ri_variante.unlink(missing_ok=True)
        coordinato_variante = subprocess.run(
            [
                sys.executable,
                str(COORDINATORE),
                str(percorso_variante),
                "-o",
                str(eseguibile_variante),
                "--conserva-ri",
                str(ri_variante),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        if (
            coordinato_variante.returncode != 0
            or not ri_variante.is_file()
            or len(ri_variante.read_bytes()) != 328
            or subprocess.run([str(eseguibile_variante)], check=False).returncode
            != uscita_attesa
        ):
            print(
                coordinato_variante.stderr
                or f"FAIL: variante unione parametrica {etichetta}",
                file=sys.stderr,
            )
            return 1

    for etichetta, sorgente_ostile, codice_ostile in (
        (
            "riferimento-ignoto",
            sorgente_parametrica.replace(
                b"restituisce fallisce().", b"restituisce assente().", 1
            ),
            "TALE-E-TALEC-NOME-001",
        ),
        (
            "dichiarazione-duplicata",
            sorgente_parametrica.replace(
                b"funzione propaga()", b"funzione fallisce()", 1
            ),
            "TALE-E-TALEC-NOME-002",
        ),
    ):
        programma_ostile = build / f"talec-unione-parametrica-{etichetta}.seedbc"
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False,
                verbose=False,
                input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        percorso_ostile = build / f"talec-unione-parametrica-{etichetta}.tale"
        uscita_ostile = build / f"talec-unione-parametrica-{etichetta}"
        percorso_ostile.write_bytes(sorgente_ostile)
        uscita_ostile.unlink(missing_ok=True)
        comando_ostile = subprocess.run(
            [
                sys.executable,
                str(COORDINATORE),
                str(percorso_ostile),
                "-o",
                str(uscita_ostile),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or codice_ostile.encode("ascii") not in diagnostica_ostile
            or comando_ostile.returncode != 1
            or uscita_ostile.exists()
            or codice_ostile not in comando_ostile.stderr
        ):
            print(f"FAIL: unione parametrica ostile {etichetta}", file=sys.stderr)
            return 1

    sorgente_due_risultati = SORGENTE_DUE_RISULTATI_NOMI_PARAMETRICI.read_bytes()
    programma_due_risultati = build / "talec-parte-anteriore-due-risultati-nomi.seedbc"
    programma_due_risultati.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False,
            verbose=False,
            input_source=sorgente_due_risultati,
        )
    )
    t0z1_due_risultati = esegui_vm(vm, programma_due_risultati)
    esito_due_risultati_atteso = bytes(
        riferimento.call(
            "TalecDueRisultatiLocaliCompostiDirettoFrontend",
            [list(sorgente_due_risultati), len(sorgente_due_risultati)],
        )
    )
    if (
        t0z1_due_risultati != esito_due_risultati_atteso[12:]
        or len(t0z1_due_risultati) != 179
        or b"primaProva" not in t0z1_due_risultati
        or b"secondaProva" not in t0z1_due_risultati
    ):
        print("FAIL: tabella nominale riusata non riprodotta in T0Z1", file=sys.stderr)
        return 1
    sorgente_due_risultati_commento = sorgente_due_risultati.replace(
        b"restituisce errore(7).\nfunzione secondaProva()",
        b"restituisce errore(7).\n; funzione fantasma() restituisce RisultatoIntero.\nfunzione secondaProva()",
        1,
    )
    programma_due_risultati_commento = (
        build / "talec-parte-anteriore-due-risultati-commento.seedbc"
    )
    programma_due_risultati_commento.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False,
            verbose=False,
            input_source=sorgente_due_risultati_commento,
        )
    )
    if esegui_vm(vm, programma_due_risultati_commento) != t0z1_due_risultati:
        print("FAIL: dichiarazione apparente nel commento", file=sys.stderr)
        return 1
    programma_rig1_due_risultati = build / "talec-rig1-due-risultati-nomi.seedbc"
    programma_rig1_due_risultati.write_bytes(
        emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            input_t0z=t0z1_due_risultati,
        )
    )
    rig1_due_risultati = esegui_vm(vm, programma_rig1_due_risultati)
    rig1_due_risultati_attesa = bytes(
        riferimento.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(t0z1_due_risultati), len(t0z1_due_risultati)],
        )
    )
    if (
        rig1_due_risultati != rig1_due_risultati_attesa
        or len(rig1_due_risultati) != 333
        or b"primaProva" not in rig1_due_risultati
        or b"secondaProva" not in rig1_due_risultati
    ):
        print("FAIL: tabella nominale riusata non riprodotta in RIG1", file=sys.stderr)
        return 1
    eseguibile_due_risultati = build / "talec-due-risultati-nomi"
    ri_due_risultati = build / "talec-due-risultati-nomi.rig1"
    eseguibile_due_risultati.unlink(missing_ok=True)
    ri_due_risultati.unlink(missing_ok=True)
    comando_due_risultati = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_DUE_RISULTATI_NOMI_PARAMETRICI),
            "-o",
            str(eseguibile_due_risultati),
            "--conserva-ri",
            str(ri_due_risultati),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_due_risultati.returncode != 0
        or not ri_due_risultati.is_file()
        or ri_due_risultati.read_bytes() != rig1_due_risultati
        or subprocess.run([str(eseguibile_due_risultati)], check=False).returncode != 42
    ):
        print(
            comando_due_risultati.stderr
            or "FAIL: percorso pubblico della tabella nominale riusata",
            file=sys.stderr,
        )
        return 1
    for etichetta, sorgente_ostile, codice_ostile in (
        (
            "riferimento-ignoto",
            sorgente_due_risultati.replace(b"= primaProva()", b"= assente()", 1),
            "TALE-E-TALEC-NOME-001",
        ),
        (
            "dichiarazione-duplicata",
            sorgente_due_risultati.replace(
                b"funzione secondaProva()", b"funzione primaProva()", 1
            ),
            "TALE-E-TALEC-NOME-002",
        ),
        (
            "ingresso-riservato",
            sorgente_due_risultati.replace(
                b"funzione primaProva()", b"funzione principale()", 1
            ),
            "TALE-E-TALEC-NOME-002",
        ),
        (
            "corpo-malformato",
            sorgente_due_risultati.replace(
                b"restituisce errore(7).", b"restituisce errore().", 1
            ),
            "TALE-E-TALEC-SINTASSI-FUNZIONE-001",
        ),
        (
            "priorita-dichiarazioni",
            sorgente_due_risultati.replace(
                b"restituisce errore(7).", b"restituisce errore().", 1
            ).replace(
                b"funzione secondaProva()", b"funzione primaProva()", 1
            ),
            "TALE-E-TALEC-NOME-002",
        ),
    ):
        programma_ostile = build / f"talec-due-risultati-nomi-{etichetta}.seedbc"
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False,
                verbose=False,
                input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or codice_ostile.encode("ascii") not in diagnostica_ostile
        ):
            print(f"FAIL: tabella nominale riusata ostile {etichetta}", file=sys.stderr)
            return 1

    sorgente_priorita = sorgente_due_risultati.replace(
        b"restituisce errore(7).", b"restituisce errore().", 1
    ).replace(b"funzione secondaProva()", b"funzione primaProva()", 1)
    percorso_priorita = build / "talec-due-risultati-priorita-dichiarazioni.tale"
    uscita_priorita = build / "talec-due-risultati-priorita-dichiarazioni"
    percorso_priorita.write_bytes(sorgente_priorita)
    uscita_priorita.unlink(missing_ok=True)
    comando_priorita = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(percorso_priorita),
            "-o",
            str(uscita_priorita),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_priorita.returncode != 1
        or uscita_priorita.exists()
        or "TALE-E-TALEC-NOME-002" not in comando_priorita.stderr
    ):
        print("FAIL: priorità dichiarazioni/corpi nel comando pubblico", file=sys.stderr)
        return 1

    sorgente_osservazioni_parametriche = SORGENTE_OSSERVAZIONI_NOMI_PARAMETRICI.read_bytes()
    programma_osservazioni_parametriche = (
        build / "talec-parte-anteriore-osservazioni-nomi-parametrici.seedbc"
    )
    programma_osservazioni_parametriche.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False,
            verbose=False,
            input_source=sorgente_osservazioni_parametriche,
        )
    )
    t0z1_osservazioni_prodotta = esegui_vm(vm, programma_osservazioni_parametriche)
    esito_osservazioni_atteso = bytes(
        riferimento.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_osservazioni_parametriche), len(sorgente_osservazioni_parametriche)],
        )
    )
    t0z1_osservazioni = esito_osservazioni_atteso[12:]
    if (
        t0z1_osservazioni_prodotta != t0z1_osservazioni
        or len(t0z1_osservazioni) != 534
        or b"sondaSintassi" not in t0z1_osservazioni
        or b"sondaTipi" not in t0z1_osservazioni
    ):
        print("FAIL: nomi degli osservatori non conservati nella T0Z1", file=sys.stderr)
        return 1
    programma_abbassatore_osservazioni = (
        build / "talec-rig1-osservazioni-nomi-parametrici.seedbc"
    )
    programma_abbassatore_osservazioni.write_bytes(
        emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            input_t0z=t0z1_osservazioni_prodotta,
        )
    )
    rig1_osservazioni = esegui_vm(vm, programma_abbassatore_osservazioni)
    rig1_osservazioni_attesa = bytes(
        riferimento.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(t0z1_osservazioni), len(t0z1_osservazioni)],
        )
    )
    if (
        rig1_osservazioni != rig1_osservazioni_attesa
        or len(rig1_osservazioni) != 789
        or b"sondaSintassi" not in rig1_osservazioni
        or b"sondaTipi" not in rig1_osservazioni
    ):
        print("FAIL: nomi degli osservatori non conservati nella RIG1", file=sys.stderr)
        return 1
    eseguibile_osservazioni = build / "talec-osservazioni-nomi-parametrici"
    ri_osservazioni = build / "talec-osservazioni-nomi-parametrici.rig1"
    eseguibile_osservazioni.unlink(missing_ok=True)
    ri_osservazioni.unlink(missing_ok=True)
    comando_osservazioni = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_NOMI_PARAMETRICI),
            "-o",
            str(eseguibile_osservazioni),
            "--conserva-ri",
            str(ri_osservazioni),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_osservazioni.returncode != 0
        or not ri_osservazioni.is_file()
        or ri_osservazioni.read_bytes() != rig1_osservazioni
        or subprocess.run([str(eseguibile_osservazioni)], check=False).returncode != 42
    ):
        print(
            comando_osservazioni.stderr
            or "FAIL: percorso pubblico degli osservatori parametrici",
            file=sys.stderr,
        )
        return 1
    for etichetta, sorgente_ostile, codice_ostile in (
        (
            "riferimento-ignoto",
            sorgente_osservazioni_parametriche.replace(
                b"4, sondaSintassi()", b"4, assente()", 1
            ),
            "TALE-E-TALEC-NOME-001",
        ),
        (
            "dichiarazione-duplicata",
            sorgente_osservazioni_parametriche.replace(
                b"funzione sondaTipi()", b"funzione sondaSintassi()", 1
            ),
            "TALE-E-TALEC-NOME-002",
        ),
    ):
        programma_ostile = build / f"talec-osservazioni-parametriche-{etichetta}.seedbc"
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False,
                verbose=False,
                input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        percorso_ostile = build / f"talec-osservazioni-parametriche-{etichetta}.tale"
        uscita_ostile = build / f"talec-osservazioni-parametriche-{etichetta}"
        percorso_ostile.write_bytes(sorgente_ostile)
        uscita_ostile.unlink(missing_ok=True)
        comando_ostile = subprocess.run(
            [
                sys.executable,
                str(COORDINATORE),
                str(percorso_ostile),
                "-o",
                str(uscita_ostile),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or codice_ostile.encode("ascii") not in diagnostica_ostile
            or comando_ostile.returncode != 1
            or uscita_ostile.exists()
            or codice_ostile not in comando_ostile.stderr
        ):
            print(f"FAIL: osservatori parametrici ostili {etichetta}", file=sys.stderr)
            return 1

    sorgente_tutti_nomi = SORGENTE_OSSERVAZIONI_TUTTI_NOMI_PARAMETRICI.read_bytes()
    programma_tutti_nomi = build / "talec-parte-anteriore-osservazioni-tutti-nomi.seedbc"
    programma_tutti_nomi.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False, verbose=False, input_source=sorgente_tutti_nomi,
        )
    )
    t0z1_tutti_nomi = esegui_vm(vm, programma_tutti_nomi)
    esito_tutti_nomi_atteso = bytes(
        riferimento.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_tutti_nomi), len(sorgente_tutti_nomi)],
        )
    )
    if t0z1_tutti_nomi != esito_tutti_nomi_atteso[12:] or len(t0z1_tutti_nomi) != 535:
        print("FAIL: tabella nominale completa non riprodotta in T0Z1", file=sys.stderr)
        return 1
    programma_rig1_tutti_nomi = build / "talec-rig1-osservazioni-tutti-nomi.seedbc"
    programma_rig1_tutti_nomi.write_bytes(
        emettitore.emit_talec_rig1(
            write=False, verbose=False, input_t0z=t0z1_tutti_nomi,
        )
    )
    rig1_tutti_nomi = esegui_vm(vm, programma_rig1_tutti_nomi)
    rig1_tutti_nomi_attesa = bytes(
        riferimento.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(t0z1_tutti_nomi), len(t0z1_tutti_nomi)],
        )
    )
    nomi_tutti = (
        b"sondaSintassi", b"sondaTipi", b"controllaSintassi",
        b"controllaTipi", b"combina",
    )
    if (
        rig1_tutti_nomi != rig1_tutti_nomi_attesa
        or len(rig1_tutti_nomi) != 790
        or any(nome not in t0z1_tutti_nomi for nome in nomi_tutti)
        or any(nome not in rig1_tutti_nomi for nome in nomi_tutti)
    ):
        print("FAIL: tabella nominale completa non riprodotta in RIG1", file=sys.stderr)
        return 1
    eseguibile_tutti_nomi = build / "talec-osservazioni-tutti-nomi"
    ri_tutti_nomi = build / "talec-osservazioni-tutti-nomi.rig1"
    eseguibile_tutti_nomi.unlink(missing_ok=True)
    ri_tutti_nomi.unlink(missing_ok=True)
    comando_tutti_nomi = subprocess.run(
        [
            sys.executable, str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_TUTTI_NOMI_PARAMETRICI),
            "-o", str(eseguibile_tutti_nomi), "--conserva-ri", str(ri_tutti_nomi),
        ],
        cwd=ROOT, capture_output=True, text=True,
    )
    if (
        comando_tutti_nomi.returncode != 0
        or not ri_tutti_nomi.is_file()
        or ri_tutti_nomi.read_bytes() != rig1_tutti_nomi
        or subprocess.run([str(eseguibile_tutti_nomi)], check=False).returncode != 42
    ):
        print(comando_tutti_nomi.stderr or "FAIL: percorso pubblico della tabella nominale completa", file=sys.stderr)
        return 1
    for etichetta, sorgente_ostile, codice_ostile in (
        ("verifica-ignota", sorgente_tutti_nomi.replace(b"controllaSintassi(4", b"assente(4", 1), "TALE-E-TALEC-NOME-001"),
        ("verifica-duplicata", sorgente_tutti_nomi.replace(b"funzione controllaTipi(", b"funzione controllaSintassi(", 1), "TALE-E-TALEC-NOME-002"),
        ("consumatore-ignoto", sorgente_tutti_nomi.replace(b"restituisce combina(", b"restituisce assente(", 1), "TALE-E-TALEC-NOME-001"),
        ("consumatore-duplicato", sorgente_tutti_nomi.replace(b"funzione combina(", b"funzione sondaTipi(", 1), "TALE-E-TALEC-NOME-002"),
    ):
        programma_ostile = build / f"talec-tutti-nomi-{etichetta}.seedbc"
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False, verbose=False, input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or codice_ostile.encode("ascii") not in diagnostica_ostile
        ):
            print(f"FAIL: tabella nominale completa ostile {etichetta}", file=sys.stderr)
            return 1

    sorgente_espressioni = SORGENTE_OSSERVAZIONI_ESPRESSIONI_ARITMETICHE.read_bytes()
    programma_espressioni = build / "talec-parte-anteriore-osservazioni-espressioni.seedbc"
    programma_espressioni.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False, verbose=False, input_source=sorgente_espressioni,
        )
    )
    t0z1_espressioni = esegui_vm(vm, programma_espressioni)
    esito_espressioni_atteso = bytes(
        riferimento.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_espressioni), len(sorgente_espressioni)],
        )
    )
    if t0z1_espressioni != esito_espressioni_atteso[12:] or len(t0z1_espressioni) != 567:
        print("FAIL: espressioni aritmetiche non riprodotte in T0Z1", file=sys.stderr)
        return 1
    programma_rig1_espressioni = build / "talec-rig1-osservazioni-espressioni.seedbc"
    programma_rig1_espressioni.write_bytes(
        emettitore.emit_talec_rig1(
            write=False, verbose=False, input_t0z=t0z1_espressioni,
        )
    )
    rig1_espressioni = esegui_vm(vm, programma_rig1_espressioni)
    rig1_espressioni_attesa = bytes(
        riferimento.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(t0z1_espressioni), len(t0z1_espressioni)],
        )
    )
    if rig1_espressioni != rig1_espressioni_attesa or len(rig1_espressioni) != 818:
        print("FAIL: espressioni aritmetiche non riprodotte in RIG1", file=sys.stderr)
        return 1
    eseguibile_espressioni = build / "talec-osservazioni-espressioni"
    ri_espressioni = build / "talec-osservazioni-espressioni.rig1"
    eseguibile_espressioni.unlink(missing_ok=True)
    ri_espressioni.unlink(missing_ok=True)
    comando_espressioni = subprocess.run(
        [
            sys.executable, str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_ESPRESSIONI_ARITMETICHE),
            "-o", str(eseguibile_espressioni), "--conserva-ri", str(ri_espressioni),
        ],
        cwd=ROOT, capture_output=True, text=True,
    )
    if (
        comando_espressioni.returncode != 0
        or not ri_espressioni.is_file()
        or ri_espressioni.read_bytes() != rig1_espressioni
        or subprocess.run([str(eseguibile_espressioni)], check=False).returncode != 42
    ):
        print(comando_espressioni.stderr or "FAIL: percorso pubblico delle espressioni osservatore", file=sys.stderr)
        return 1
    for etichetta, sorgente_ostile in (
        (
            "chiamata",
            sorgente_espressioni.replace(
                b"1 pi\xc3\xb9 2 per 2 pi\xc3\xb9 1", b"sondaTipi()", 1
            ),
        ),
        ("sottrazione", sorgente_espressioni.replace(b"5 meno 3", b"1 meno 2", 1)),
        ("operando", sorgente_espressioni.replace(b"5 meno 3", b"5 pi\xc3\xb9", 1)),
    ):
        programma_ostile = build / f"talec-osservazioni-espressioni-{etichetta}.seedbc"
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False, verbose=False, input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or b"TALE-E-TALEC-SINTASSI-FUNZIONE-001" not in diagnostica_ostile
        ):
            print(f"FAIL: espressione osservatore ostile {etichetta}", file=sys.stderr)
            return 1

    sorgente_legame_ripiego_verificato = (
        SORGENTE_OSSERVAZIONI_FASE_LEGAME_RIPIEGO_VERIFICATO.read_bytes()
    )
    programma_legame_ripiego_verificato = (
        build / "talec-parte-anteriore-fase-legame-ripiego-verificato.seedbc"
    )
    programma_legame_ripiego_verificato.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False,
            verbose=False,
            input_source=sorgente_legame_ripiego_verificato,
        )
    )
    t0z1_legame_ripiego_verificato = esegui_vm(
        vm, programma_legame_ripiego_verificato
    )
    legame_ripiego_verificato_atteso = bytes(riferimento.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [
            list(sorgente_legame_ripiego_verificato),
            len(sorgente_legame_ripiego_verificato),
        ],
    ))
    if (
        t0z1_legame_ripiego_verificato
        != legame_ripiego_verificato_atteso[12:]
        or len(t0z1_legame_ripiego_verificato) != 1065
        or hashlib.sha256(t0z1_legame_ripiego_verificato).hexdigest()
        != "711c9a44371ae633a81744e68a95d8a0114496af9919e23039f05bd5057dda5d"
    ):
        print(
            "FAIL: legame del ripiego verificato non conservato nel T0Z1",
            file=sys.stderr,
        )
        return 1
    programma_rig1_legame_ripiego = (
        build / "talec-rig1-fase-legame-ripiego-verificato.seedbc"
    )
    programma_rig1_legame_ripiego.write_bytes(
        emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            input_t0z=t0z1_legame_ripiego_verificato,
        )
    )
    rig1_legame_ripiego_verificato = esegui_vm(
        vm, programma_rig1_legame_ripiego
    )
    documento_legame_ripiego = oracolo_rig1.decodifica_ri_binaria(
        rig1_legame_ripiego_verificato
    )
    if (
        len(rig1_legame_ripiego_verificato) != 1218
        or hashlib.sha256(rig1_legame_ripiego_verificato).hexdigest()
        != "d54b6f783b3b3ce3f82afc762ebd1875fa9340fedec0112f027cf4693df77bc2"
        or len(documento_legame_ripiego["procedure"][-1]["blocchi"]) != 4
        or oracolo_rig1.esegui_ri(
            documento_legame_ripiego, "principale", ()
        ) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_legame_ripiego)
        != rig1_legame_ripiego_verificato
    ):
        print(
            "FAIL: legame del ripiego verificato non canonico in RIG1",
            file=sys.stderr,
        )
        return 1
    programma_backend_legame_ripiego = (
        build / "talec-backend-fase-legame-ripiego-verificato.seedbc"
    )
    programma_backend_legame_ripiego.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False,
            verbose=False,
            input_rig1=rig1_legame_ripiego_verificato,
        )
    )
    talo_legame_ripiego_verificato = esegui_vm(
        vm, programma_backend_legame_ripiego
    )
    if (
        len(talo_legame_ripiego_verificato) != 1844
        or hashlib.sha256(talo_legame_ripiego_verificato).hexdigest()
        != "3126a5cf0522ece7d198f4ae2a4181354f00dc7110faf7fb25efc00f472d4c56"
    ):
        print(
            "FAIL: TALO del legame del ripiego verificato non riproducibile",
            file=sys.stderr,
        )
        return 1
    eseguibile_legame_ripiego = build / "talec-fase-legame-ripiego-verificato"
    ri_legame_ripiego = build / "talec-fase-legame-ripiego-verificato.rig1"
    eseguibile_legame_ripiego.unlink(missing_ok=True)
    ri_legame_ripiego.unlink(missing_ok=True)
    comando_legame_ripiego = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_FASE_LEGAME_RIPIEGO_VERIFICATO),
            "-o",
            str(eseguibile_legame_ripiego),
            "--conserva-ri",
            str(ri_legame_ripiego),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_legame_ripiego.returncode != 0
        or not ri_legame_ripiego.is_file()
        or ri_legame_ripiego.read_bytes() != rig1_legame_ripiego_verificato
        or subprocess.run(
            [str(eseguibile_legame_ripiego)], check=False
        ).returncode != 42
    ):
        print(
            comando_legame_ripiego.stderr
            or "FAIL: percorso pubblico del legame del ripiego verificato",
            file=sys.stderr,
        )
        return 1
    for etichetta, sorgente_ostile in (
        (
            "tipo-locale",
            sorgente_legame_ripiego_verificato.replace(
                b"sia r: RisultatoIntero", b"sia r: Intero", 1
            ),
        ),
        (
            "verificatore-diverso",
            sorgente_legame_ripiego_verificato.replace(
                b"controllaTipi(0, sondaTipi(1))",
                b"controllaSintassi(0, sondaTipi(1))", 1,
            ),
        ),
        (
            "riferimento-diverso",
            sorgente_legame_ripiego_verificato.replace(
                b"recupera(r, 1)", b"recupera(x, 1)", 1
            ),
        ),
        (
            "ripiego-diverso",
            sorgente_legame_ripiego_verificato.replace(
                b"recupera(r, 1)", b"recupera(r, 0)", 1
            ),
        ),
    ):
        programma_ostile = (
            build / f"talec-legame-ripiego-verificato-ostile-{etichetta}.seedbc"
        )
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False,
                verbose=False,
                input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or b"TALE-E-TALEC-SINTASSI-FUNZIONE-001"
            not in diagnostica_ostile
        ):
            print(
                f"FAIL: legame del ripiego verificato ostile {etichetta}",
                file=sys.stderr,
            )
            return 1

    sorgente_riuso_risultato_locale = (
        SORGENTE_OSSERVAZIONI_FASE_RIUSO_RISULTATO_LOCALE.read_bytes()
    )
    programma_riuso_risultato_locale = (
        build / "talec-parte-anteriore-fase-riuso-risultato-locale.seedbc"
    )
    programma_riuso_risultato_locale.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False, verbose=False, input_source=sorgente_riuso_risultato_locale,
        )
    )
    t0z1_riuso_risultato_locale = esegui_vm(vm, programma_riuso_risultato_locale)
    atteso_riuso_risultato_locale = bytes(riferimento.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_riuso_risultato_locale), len(sorgente_riuso_risultato_locale)],
    ))
    if (
        t0z1_riuso_risultato_locale != atteso_riuso_risultato_locale[12:]
        or len(t0z1_riuso_risultato_locale) != 1032
        or hashlib.sha256(t0z1_riuso_risultato_locale).hexdigest()
        != "e03abdacb2904e42242fd6279aecb1008bbe645c27d80e661c0c89374a7ec8e6"
    ):
        print("FAIL: riuso del risultato locale non conservato nel T0Z1", file=sys.stderr)
        return 1
    programma_rig1_riuso = build / "talec-rig1-fase-riuso-risultato-locale.seedbc"
    programma_rig1_riuso.write_bytes(
        emettitore.emit_talec_rig1(
            write=False, verbose=False, input_t0z=t0z1_riuso_risultato_locale,
        )
    )
    rig1_riuso_risultato_locale = esegui_vm(vm, programma_rig1_riuso)
    documento_riuso = oracolo_rig1.decodifica_ri_binaria(rig1_riuso_risultato_locale)
    if (
        len(rig1_riuso_risultato_locale) != 1198
        or hashlib.sha256(rig1_riuso_risultato_locale).hexdigest()
        != "f5feee0efb3789586623d2682ad3a4fb6c2b048c6cfcc0b2f586c9f90dc145b4"
        or len(documento_riuso["procedure"][-1]["blocchi"]) != 4
        or oracolo_rig1.esegui_ri(documento_riuso, "principale", ()) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_riuso)
        != rig1_riuso_risultato_locale
    ):
        print("FAIL: riuso del risultato locale non canonico in RIG1", file=sys.stderr)
        return 1
    programma_backend_riuso = build / "talec-backend-fase-riuso-risultato-locale.seedbc"
    programma_backend_riuso.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False, verbose=False, input_rig1=rig1_riuso_risultato_locale,
        )
    )
    talo_riuso_risultato_locale = esegui_vm(vm, programma_backend_riuso)
    if (
        len(talo_riuso_risultato_locale) != 1812
        or hashlib.sha256(talo_riuso_risultato_locale).hexdigest()
        != "31cc51495a09bf2c6a95f44c2298c6a72f15cab6b9b29f8fc23c99aee5b96813"
    ):
        print("FAIL: TALO del riuso locale non riproducibile", file=sys.stderr)
        return 1
    eseguibile_riuso = build / "talec-fase-riuso-risultato-locale"
    rig_conservata_riuso = build / "talec-fase-riuso-risultato-locale.rig1"
    eseguibile_riuso.unlink(missing_ok=True)
    rig_conservata_riuso.unlink(missing_ok=True)
    comando_riuso = subprocess.run(
        [
            sys.executable, str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_FASE_RIUSO_RISULTATO_LOCALE),
            "-o", str(eseguibile_riuso), "--conserva-ri", str(rig_conservata_riuso),
        ],
        cwd=ROOT, capture_output=True, text=True,
    )
    if (
        comando_riuso.returncode != 0
        or not rig_conservata_riuso.is_file()
        or rig_conservata_riuso.read_bytes() != rig1_riuso_risultato_locale
        or subprocess.run([str(eseguibile_riuso)], check=False).returncode != 42
    ):
        print(comando_riuso.stderr or "FAIL: percorso pubblico del riuso locale", file=sys.stderr)
        return 1
    for etichetta, sorgente_ostile in (
        ("secondo-uso", sorgente_riuso_risultato_locale.replace(b"), r, recupera", b"), x, recupera", 1)),
        ("terzo-uso", sorgente_riuso_risultato_locale.replace(b"recupera(r, 1)", b"recupera(x, 1)", 1)),
        ("ripiego", sorgente_riuso_risultato_locale.replace(b"recupera(r, 1)", b"recupera(r, 0)", 1)),
    ):
        programma_ostile = build / f"talec-riuso-risultato-locale-ostile-{etichetta}.seedbc"
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False, verbose=False, input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or b"TALE-E-TALEC-SINTASSI-FUNZIONE-001" not in diagnostica_ostile
        ):
            print(f"FAIL: riuso del risultato locale ostile {etichetta}", file=sys.stderr)
            return 1
    print(
        "OK  riuso strutturato del risultato locale → due riferimenti T0Z1, "
        "un valore SSA → T0Z1 1032 byte → RIG1 1198 byte → TALO 1812 byte "
        "→ uscita nativa 42; forme ostili → TFD1"
    )

    sorgente_inoltro_risultato_locale = (
        SORGENTE_OSSERVAZIONI_FASE_INOLTRO_RISULTATO_LOCALE.read_bytes()
    )
    programma_inoltro_risultato_locale = (
        build / "talec-parte-anteriore-fase-inoltro-risultato-locale.seedbc"
    )
    programma_inoltro_risultato_locale.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False,
            verbose=False,
            input_source=sorgente_inoltro_risultato_locale,
        )
    )
    t0z1_inoltro_risultato_locale = esegui_vm(
        vm, programma_inoltro_risultato_locale
    )
    atteso_inoltro_risultato_locale = bytes(riferimento.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [
            list(sorgente_inoltro_risultato_locale),
            len(sorgente_inoltro_risultato_locale),
        ],
    ))
    if (
        t0z1_inoltro_risultato_locale != atteso_inoltro_risultato_locale[12:]
        or len(t0z1_inoltro_risultato_locale) != 1089
        or hashlib.sha256(t0z1_inoltro_risultato_locale).hexdigest()
        != "5d1035569cff52d6d2f0e42755f650423d9fd2466a1d30690f9be3ed4c307a8b"
    ):
        print("FAIL: inoltro intermedio non conservato nel T0Z1", file=sys.stderr)
        return 1
    programma_rig1_inoltro = (
        build / "talec-rig1-fase-inoltro-risultato-locale.seedbc"
    )
    programma_rig1_inoltro.write_bytes(
        emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            input_t0z=t0z1_inoltro_risultato_locale,
        )
    )
    rig1_inoltro_risultato_locale = esegui_vm(vm, programma_rig1_inoltro)
    documento_inoltro = oracolo_rig1.decodifica_ri_binaria(
        rig1_inoltro_risultato_locale
    )
    if (
        len(rig1_inoltro_risultato_locale) != 1264
        or hashlib.sha256(rig1_inoltro_risultato_locale).hexdigest()
        != "be98422cc59b22492fb2484af6e76b207cdd53fa4aed986da37cd69f7a894677"
        or len(documento_inoltro["procedure"]) != 9
        or documento_inoltro["procedure"][-2]["nome"] != "inoltraDiagnostica"
        or oracolo_rig1.esegui_ri(documento_inoltro, "principale", ()) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_inoltro)
        != rig1_inoltro_risultato_locale
    ):
        print("FAIL: inoltro intermedio non canonico in RIG1", file=sys.stderr)
        return 1
    programma_backend_inoltro = (
        build / "talec-backend-fase-inoltro-risultato-locale.seedbc"
    )
    programma_backend_inoltro.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False,
            verbose=False,
            input_rig1=rig1_inoltro_risultato_locale,
        )
    )
    talo_inoltro_risultato_locale = esegui_vm(vm, programma_backend_inoltro)
    if (
        len(talo_inoltro_risultato_locale) != 1943
        or hashlib.sha256(talo_inoltro_risultato_locale).hexdigest()
        != "5953fe59093cec844943948d3b28b6d18d6d2d0894f47f380ca10478fa8e9e61"
    ):
        print("FAIL: TALO dell'inoltro intermedio non riproducibile", file=sys.stderr)
        return 1
    eseguibile_inoltro = build / "talec-fase-inoltro-risultato-locale"
    rig_conservata_inoltro = build / "talec-fase-inoltro-risultato-locale.rig1"
    eseguibile_inoltro.unlink(missing_ok=True)
    rig_conservata_inoltro.unlink(missing_ok=True)
    comando_inoltro = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_FASE_INOLTRO_RISULTATO_LOCALE),
            "-o",
            str(eseguibile_inoltro),
            "--conserva-ri",
            str(rig_conservata_inoltro),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_inoltro.returncode != 0
        or not rig_conservata_inoltro.is_file()
        or rig_conservata_inoltro.read_bytes() != rig1_inoltro_risultato_locale
        or subprocess.run([str(eseguibile_inoltro)], check=False).returncode != 42
    ):
        print(
            comando_inoltro.stderr
            or "FAIL: percorso pubblico dell'inoltro intermedio",
            file=sys.stderr,
        )
        return 1
    for etichetta, sorgente_ostile in (
        (
            "tipo-parametro",
            sorgente_inoltro_risultato_locale.replace(
                b"esito: RisultatoIntero", b"esito: Intero", 1
            ),
        ),
        (
            "corpo",
            sorgente_inoltro_risultato_locale.replace(
                b"restituisce esito.", b"restituisce altro.", 1
            ),
        ),
        (
            "chiamata",
            sorgente_inoltro_risultato_locale.replace(
                b"inoltraDiagnostica(r)", b"inoltraDiagnostico(r)", 1
            ),
        ),
        (
            "argomento",
            sorgente_inoltro_risultato_locale.replace(
                b"inoltraDiagnostica(r)", b"inoltraDiagnostica(x)", 1
            ),
        ),
    ):
        programma_ostile = (
            build / f"talec-inoltro-risultato-locale-ostile-{etichetta}.seedbc"
        )
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False,
                verbose=False,
                input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or b"TALE-E-TALEC-SINTASSI-FUNZIONE-001"
            not in diagnostica_ostile
        ):
            print(
                f"FAIL: inoltro intermedio ostile {etichetta}",
                file=sys.stderr,
            )
            return 1
    print(
        "OK  inoltro intermedio del risultato locale → identità composta "
        "T0Z1 1089 byte → RIG1 1264 byte → TALO 1943 byte → uscita "
        "nativa 42; forme ostili → TFD1"
    )

    sorgente_due_risultati_locali = (
        SORGENTE_OSSERVAZIONI_FASE_DUE_RISULTATI_LOCALI.read_bytes()
    )
    programma_due_risultati_locali = (
        build / "talec-parte-anteriore-fase-due-risultati-locali.seedbc"
    )
    programma_due_risultati_locali.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False,
            verbose=False,
            input_source=sorgente_due_risultati_locali,
        )
    )
    t0z1_due_risultati_locali = esegui_vm(vm, programma_due_risultati_locali)
    atteso_due_risultati_locali = bytes(riferimento.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_due_risultati_locali), len(sorgente_due_risultati_locali)],
    ))
    if (
        t0z1_due_risultati_locali != atteso_due_risultati_locali[12:]
        or len(t0z1_due_risultati_locali) != 1138
        or hashlib.sha256(t0z1_due_risultati_locali).hexdigest()
        != "52a7ad4812bc9b686f8a7cee320dc33a2722314c2badae0de525e5a6788d8e28"
    ):
        print("FAIL: due risultati locali non conservati nel T0Z1", file=sys.stderr)
        return 1
    programma_rig1_due_risultati = (
        build / "talec-rig1-fase-due-risultati-locali.seedbc"
    )
    programma_rig1_due_risultati.write_bytes(
        emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            input_t0z=t0z1_due_risultati_locali,
        )
    )
    rig1_due_risultati_locali = esegui_vm(vm, programma_rig1_due_risultati)
    documento_due_risultati = oracolo_rig1.decodifica_ri_binaria(
        rig1_due_risultati_locali
    )
    istruzioni_due_risultati = documento_due_risultati["procedure"][-1][
        "blocchi"
    ][0]["istruzioni"]
    if (
        len(rig1_due_risultati_locali) != 1284
        or hashlib.sha256(rig1_due_risultati_locali).hexdigest()
        != "727559cead430017798067b34df333e6269f002eabd1e522a41dea33d0e1725a"
        or [istruzione.get("destinazione") for istruzione in istruzioni_due_risultati[8:11]]
        != ["%7", "%8", "%5"]
        or istruzioni_due_risultati[10].get("argomenti") != ["%8"]
        or istruzioni_due_risultati[11].get("valore") != "%11"
        or oracolo_rig1.esegui_ri(documento_due_risultati, "principale", ()) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_due_risultati)
        != rig1_due_risultati_locali
    ):
        print("FAIL: due risultati locali non distinti in RIG1", file=sys.stderr)
        return 1
    programma_backend_due_risultati = (
        build / "talec-backend-fase-due-risultati-locali.seedbc"
    )
    programma_backend_due_risultati.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False,
            verbose=False,
            input_rig1=rig1_due_risultati_locali,
        )
    )
    talo_due_risultati_locali = esegui_vm(vm, programma_backend_due_risultati)
    if (
        len(talo_due_risultati_locali) != 1975
        or hashlib.sha256(talo_due_risultati_locali).hexdigest()
        != "fc4d95c74bbc002331bd92c4697497e4c4b1465d1970505245592b7c5affad71"
    ):
        print("FAIL: TALO dei due risultati locali non riproducibile", file=sys.stderr)
        return 1
    eseguibile_due_risultati = build / "talec-fase-due-risultati-locali"
    rig_conservata_due_risultati = build / "talec-fase-due-risultati-locali.rig1"
    eseguibile_due_risultati.unlink(missing_ok=True)
    rig_conservata_due_risultati.unlink(missing_ok=True)
    comando_due_risultati = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_FASE_DUE_RISULTATI_LOCALI),
            "-o",
            str(eseguibile_due_risultati),
            "--conserva-ri",
            str(rig_conservata_due_risultati),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_due_risultati.returncode != 0
        or not rig_conservata_due_risultati.is_file()
        or rig_conservata_due_risultati.read_bytes() != rig1_due_risultati_locali
        or subprocess.run([str(eseguibile_due_risultati)], check=False).returncode
        != 42
    ):
        print(
            comando_due_risultati.stderr
            or "FAIL: percorso pubblico dei due risultati locali",
            file=sys.stderr,
        )
        return 1
    for etichetta, sorgente_ostile in (
        (
            "duplicato",
            sorgente_due_risultati_locali.replace(
                b"sia s: RisultatoIntero", b"sia r: RisultatoIntero", 1
            ),
        ),
        (
            "inoltro",
            sorgente_due_risultati_locali.replace(
                b"inoltraDiagnostica(s)", b"inoltraDiagnostica(r)", 1
            ),
        ),
        (
            "recupero",
            sorgente_due_risultati_locali.replace(
                b"recupera(r, 1)", b"recupera(s, 1)", 1
            ),
        ),
    ):
        programma_ostile = build / f"talec-due-risultati-locali-ostile-{etichetta}.seedbc"
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False,
                verbose=False,
                input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or b"TALE-E-TALEC-SINTASSI-FUNZIONE-001" not in diagnostica_ostile
        ):
            print(f"FAIL: due risultati locali ostili {etichetta}", file=sys.stderr)
            return 1
    print(
        "OK  due risultati diagnostici locali distinti → due produttori SSA, "
        "inoltro di s e recupero di r → T0Z1 1138 byte → RIG1 1284 byte "
        "→ TALO 1975 byte → uscita nativa 42; forme ostili → TFD1"
    )

    sorgente_politica_risultati = (
        SORGENTE_OSSERVAZIONI_FASE_POLITICA_RISULTATI.read_bytes()
    )
    programma_politica_risultati = (
        build / "talec-parte-anteriore-fase-politica-risultati.seedbc"
    )
    programma_politica_risultati.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False,
            verbose=False,
            input_source=sorgente_politica_risultati,
        )
    )
    t0z1_politica_risultati = esegui_vm(vm, programma_politica_risultati)
    atteso_politica_risultati = bytes(riferimento.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_politica_risultati), len(sorgente_politica_risultati)],
    ))
    if (
        t0z1_politica_risultati != atteso_politica_risultati[12:]
        or len(t0z1_politica_risultati) != 1136
        or hashlib.sha256(t0z1_politica_risultati).hexdigest()
        != "f011ccc0ef4180988bfd2e3a3fae64492b31cd817203532699f66bb87468e4e5"
    ):
        print("FAIL: politica dei risultati non conservata nel T0Z1", file=sys.stderr)
        return 1
    programma_rig1_politica = build / "talec-rig1-fase-politica-risultati.seedbc"
    programma_rig1_politica.write_bytes(
        emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            input_t0z=t0z1_politica_risultati,
        )
    )
    rig1_politica_risultati = esegui_vm(vm, programma_rig1_politica)
    documento_politica_risultati = oracolo_rig1.decodifica_ri_binaria(
        rig1_politica_risultati
    )
    procedura_politica = next(
        (
            procedura
            for procedura in documento_politica_risultati["procedure"]
            if procedura.get("nome") == "combina"
        ),
        {},
    )
    if (
        len(rig1_politica_risultati) != 1297
        or hashlib.sha256(rig1_politica_risultati).hexdigest()
        != "b5a0ba87cf1b99bac537154496565b2c02110e57919979aba4b21e19e4800d92"
        or procedura_politica.get("nome") != "combina"
        or procedura_politica.get("parametri")
        != ["Somma[Intero,Intero]"] * 3
        or len(procedura_politica.get("blocchi", ())) != 7
        or oracolo_rig1.esegui_ri(documento_politica_risultati, "principale", ())
        != 42
        or oracolo_rig1.codifica_ri_binaria(documento_politica_risultati)
        != rig1_politica_risultati
    ):
        print("FAIL: politica dei risultati non distinta in RIG1", file=sys.stderr)
        return 1
    programma_backend_politica = (
        build / "talec-backend-fase-politica-risultati.seedbc"
    )
    programma_backend_politica.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False,
            verbose=False,
            input_rig1=rig1_politica_risultati,
        )
    )
    talo_politica_risultati = esegui_vm(vm, programma_backend_politica)
    if (
        len(talo_politica_risultati) != 2023
        or hashlib.sha256(talo_politica_risultati).hexdigest()
        != "2029cdc8965db03002c34da2e29df00c77c908c6ead473b523403b59d9a89b18"
    ):
        print("FAIL: TALO della politica dei risultati non riproducibile", file=sys.stderr)
        return 1
    eseguibile_politica = build / "talec-fase-politica-risultati"
    rig_conservata_politica = build / "talec-fase-politica-risultati.rig1"
    eseguibile_politica.unlink(missing_ok=True)
    rig_conservata_politica.unlink(missing_ok=True)
    comando_politica = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_FASE_POLITICA_RISULTATI),
            "-o",
            str(eseguibile_politica),
            "--conserva-ri",
            str(rig_conservata_politica),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_politica.returncode != 0
        or not rig_conservata_politica.is_file()
        or rig_conservata_politica.read_bytes() != rig1_politica_risultati
        or subprocess.run([str(eseguibile_politica)], check=False).returncode != 42
    ):
        print(
            comando_politica.stderr or "FAIL: percorso pubblico della politica risultati",
            file=sys.stderr,
        )
        return 1
    for etichetta, sorgente_ostile in (
        (
            "tipo-terzo",
            sorgente_politica_risultati.replace(
                b"terzo:RisultatoIntero", b"terzo:Intero", 1
            ),
        ),
        (
            "recupero-terzo",
            sorgente_politica_risultati.replace(
                b"recupera(terzo, 1)", b"recupera(terzo, 2)", 1
            ),
        ),
        (
            "argomento-finale",
            sorgente_politica_risultati.replace(b", r).", b", s).", 1),
        ),
        (
            "inoltro-finale",
            sorgente_politica_risultati.replace(
                b"inoltraDiagnostica(s), r", b"inoltraDiagnostica(r), s", 1
            ),
        ),
    ):
        programma_ostile = build / f"talec-politica-risultati-ostile-{etichetta}.seedbc"
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False,
                verbose=False,
                input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or b"TALE-E-TALEC-SINTASSI-FUNZIONE-001" not in diagnostica_ostile
        ):
            print(f"FAIL: politica risultati ostile {etichetta}", file=sys.stderr)
            return 1
    print(
        "OK  politica finale su tre risultati distinti → sette blocchi RIG1, "
        "ordine e identità preservati → T0Z1 1136 byte → RIG1 1297 byte "
        "→ TALO 2023 byte → uscita nativa 42; forme ostili → TFD1"
    )

    # PNT-0476: lo stesso comando pubblico seleziona anche la grammatica
    # PNT-0407, mantenendo il riconoscimento nel prodotto Seed dedicato e
    # consegnando il T0Z1 al dispatcher RIG1 comune.
    sorgente_inoltro_due_risultati = SORGENTE_INOLTRO_DUE_RISULTATI.read_bytes()
    programma_inoltro_due_risultati = (
        build / "talec-parte-anteriore-inoltro-due-risultati.seedbc"
    )
    involucro_inoltro_due_risultati = (
        emettitore.emit_talec_inoltro_due_risultati(
            verbose=False,
            input_source=sorgente_inoltro_due_risultati,
        )
    )
    programma_inoltro_due_risultati.write_bytes(involucro_inoltro_due_risultati)
    t0z1_inoltro_due_risultati = esegui_vm(
        vm, programma_inoltro_due_risultati
    )
    t0z1_inoltro_atteso = bytes(riferimento.call(
        "TalecTale0InoltroDueRisultatiCompostiDiretto",
        [list(sorgente_inoltro_due_risultati), len(sorgente_inoltro_due_risultati)],
    ))
    if (
        len(involucro_inoltro_due_risultati) != 20138
        or hashlib.sha256(involucro_inoltro_due_risultati).hexdigest()
        != "e2fbc902eafa140602a41ec076c27bc8256456ae31c0ba3f509a1e061b42032e"
        or t0z1_inoltro_due_risultati != t0z1_inoltro_atteso
        or len(t0z1_inoltro_due_risultati) != 242
        or hashlib.sha256(t0z1_inoltro_due_risultati).hexdigest()
        != "ca1e74533b21008aefe4364a78c73caf9deb25a9f22500d1f8628fcf937668f2"
    ):
        print("FAIL: inoltro di due risultati non conservato nel T0Z1", file=sys.stderr)
        return 1
    programma_rig1_inoltro_due_risultati = (
        build / "talec-rig1-inoltro-due-risultati.seedbc"
    )
    programma_rig1_inoltro_due_risultati.write_bytes(
        emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            input_t0z=t0z1_inoltro_due_risultati,
        )
    )
    rig1_inoltro_due_risultati = esegui_vm(
        vm, programma_rig1_inoltro_due_risultati
    )
    documento_inoltro_due_risultati = oracolo_rig1.decodifica_ri_binaria(
        rig1_inoltro_due_risultati
    )
    gestisce_inoltro = next(
        (
            procedura
            for procedura in documento_inoltro_due_risultati["procedure"]
            if procedura.get("nome") == "gestisce"
        ),
        {},
    )
    istruzioni_principale_inoltro = documento_inoltro_due_risultati[
        "procedure"
    ][-1]["blocchi"][0]["istruzioni"]
    if (
        len(rig1_inoltro_due_risultati) != 394
        or hashlib.sha256(rig1_inoltro_due_risultati).hexdigest()
        != "383532106bc9fd5e6d388e6378d87215e7c78c01c878f22c73d52f40b5d3aaa3"
        or gestisce_inoltro.get("parametri")
        != ["Somma[Intero,Intero]"] * 2
        or len(gestisce_inoltro.get("blocchi", ())) != 5
        or istruzioni_principale_inoltro[2].get("procedura") != "gestisce"
        or istruzioni_principale_inoltro[2].get("argomenti") != ["%0", "%1"]
        or oracolo_rig1.esegui_ri(
            documento_inoltro_due_risultati, "principale", ()
        ) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_inoltro_due_risultati)
        != rig1_inoltro_due_risultati
    ):
        print("FAIL: inoltro di due risultati non distinto in RIG1", file=sys.stderr)
        return 1
    programma_backend_inoltro_due_risultati = (
        build / "talec-backend-inoltro-due-risultati.seedbc"
    )
    programma_backend_inoltro_due_risultati.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False,
            verbose=False,
            input_rig1=rig1_inoltro_due_risultati,
        )
    )
    talo_inoltro_due_risultati = esegui_vm(
        vm, programma_backend_inoltro_due_risultati
    )
    if (
        len(talo_inoltro_due_risultati) != 730
        or hashlib.sha256(talo_inoltro_due_risultati).hexdigest()
        != "f44d99249b1aab7fa8a5fcb35e3e225f322fdcdd1b4414a411823ae641aecffa"
    ):
        print("FAIL: TALO dell'inoltro di due risultati non riproducibile", file=sys.stderr)
        return 1
    eseguibile_inoltro_due_risultati = build / "talec-inoltro-due-risultati"
    ri_inoltro_due_risultati = build / "talec-inoltro-due-risultati.rig1"
    eseguibile_inoltro_due_risultati.unlink(missing_ok=True)
    ri_inoltro_due_risultati.unlink(missing_ok=True)
    comando_inoltro_due_risultati = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_INOLTRO_DUE_RISULTATI),
            "-o",
            str(eseguibile_inoltro_due_risultati),
            "--conserva-ri",
            str(ri_inoltro_due_risultati),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_inoltro_due_risultati.returncode != 0
        or not ri_inoltro_due_risultati.is_file()
        or ri_inoltro_due_risultati.read_bytes() != rig1_inoltro_due_risultati
        or subprocess.run(
            [str(eseguibile_inoltro_due_risultati)], check=False
        ).returncode != 42
    ):
        print(
            comando_inoltro_due_risultati.stderr
            or "FAIL: percorso pubblico dell'inoltro di due risultati",
            file=sys.stderr,
        )
        return 1
    for etichetta, sorgente_ostile in (
        (
            "tipo-secondo",
            sorgente_inoltro_due_risultati.replace(
                b"secondo: RisultatoIntero", b"secondo: Intero", 1
            ),
        ),
        (
            "ordine-recupero",
            sorgente_inoltro_due_risultati.replace(
                b"recupera(primo, recupera(secondo, 24))",
                b"recupera(secondo, recupera(primo, 24))",
                1,
            ),
        ),
        (
            "ordine-chiamata",
            sorgente_inoltro_due_risultati.replace(
                b"gestisce(primo, secondo)", b"gestisce(secondo, primo)", 1
            ),
        ),
    ):
        programma_ostile = (
            build / f"talec-inoltro-due-risultati-ostile-{etichetta}.seedbc"
        )
        programma_ostile.write_bytes(
            emettitore.emit_talec_inoltro_due_risultati(
                verbose=False,
                input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or b"TALE-E-TALEC-SINTASSI-FUNZIONE-001"
            not in diagnostica_ostile
        ):
            print(
                f"FAIL: inoltro di due risultati ostile {etichetta}",
                file=sys.stderr,
            )
            return 1
    print(
        "OK  PNT-0476: comando unificato → due risultati composti ordinati → "
        "T0Z1 242 byte → RIG1 394 byte → TALO 730 byte → uscita nativa 42; "
        "tre forme ostili → TFD1"
    )

    # PNT-0477: il comando pubblico seleziona anche la grammatica PNT-0408 e
    # conserva il quinto registro ABI scalare dopo le due somme composte.
    sorgente_ripiego_scalare = SORGENTE_RIPIEGO_SCALARE_DUE_RISULTATI.read_bytes()
    programma_ripiego_scalare = (
        build / "talec-parte-anteriore-ripiego-scalare-due-risultati.seedbc"
    )
    involucro_ripiego_scalare = (
        emettitore.emit_talec_ripiego_scalare_inoltro_due_risultati(
            verbose=False,
            input_source=sorgente_ripiego_scalare,
        )
    )
    programma_ripiego_scalare.write_bytes(involucro_ripiego_scalare)
    t0z1_ripiego_scalare = esegui_vm(vm, programma_ripiego_scalare)
    t0z1_ripiego_atteso = bytes(riferimento.call(
        "TalecTale0RipiegoScalareInoltroDueRisultatiCompostiDiretto",
        [list(sorgente_ripiego_scalare), len(sorgente_ripiego_scalare)],
    ))
    if (
        len(involucro_ripiego_scalare) != 20404
        or hashlib.sha256(involucro_ripiego_scalare).hexdigest()
        != "1650eb129018360288dcb4b0403189a0b85fe1be4879e957796c90afb51aa491"
        or t0z1_ripiego_scalare != t0z1_ripiego_atteso
        or len(t0z1_ripiego_scalare) != 261
        or hashlib.sha256(t0z1_ripiego_scalare).hexdigest()
        != "ff361f61ace5cb0d5adc8cb359e3df9c29b297d60564c3f059a6988aee90292d"
    ):
        print("FAIL: ripiego scalare non conservato nel T0Z1", file=sys.stderr)
        return 1
    programma_rig1_ripiego_scalare = (
        build / "talec-rig1-ripiego-scalare-due-risultati.seedbc"
    )
    involucro_rig1_ripiego_scalare = emettitore.emit_talec_rig1(
        write=False,
        verbose=False,
        input_t0z=t0z1_ripiego_scalare,
    )
    if (
        len(involucro_rig1_ripiego_scalare) != 62_511
        or hashlib.sha256(involucro_rig1_ripiego_scalare).hexdigest()
        != "bff4732cae1b6c9a6945c4ec7429b331e7096c29068b7b13ef6ae3ec800ce173"
    ):
        print("FAIL: involucro RIG1 PNT-0477 non riproducibile", file=sys.stderr)
        return 1
    programma_rig1_ripiego_scalare.write_bytes(involucro_rig1_ripiego_scalare)
    rig1_ripiego_scalare = esegui_vm(vm, programma_rig1_ripiego_scalare)
    documento_ripiego_scalare = oracolo_rig1.decodifica_ri_binaria(
        rig1_ripiego_scalare
    )
    gestisce_ripiego = next(
        (
            procedura
            for procedura in documento_ripiego_scalare["procedure"]
            if procedura.get("nome") == "gestisce"
        ),
        {},
    )
    chiamata_gestisce_ripiego = next(
        (
            istruzione
            for istruzione in documento_ripiego_scalare["procedure"][-1][
                "blocchi"
            ][0]["istruzioni"]
            if istruzione.get("procedura") == "gestisce"
        ),
        {},
    )
    if (
        len(rig1_ripiego_scalare) != 402
        or hashlib.sha256(rig1_ripiego_scalare).hexdigest()
        != "8a37a5cf217df95e8e22188c76dbe204885c385bc08aad4f6947695d36101173"
        or gestisce_ripiego.get("parametri")
        != ["Somma[Intero,Intero]", "Somma[Intero,Intero]", "Intero"]
        or len(gestisce_ripiego.get("blocchi", ())) != 5
        or chiamata_gestisce_ripiego.get("argomenti") != ["%0", "%1", "%2"]
        or oracolo_rig1.esegui_ri(
            documento_ripiego_scalare, "principale", ()
        ) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_ripiego_scalare)
        != rig1_ripiego_scalare
    ):
        print("FAIL: quinto argomento scalare non distinto in RIG1", file=sys.stderr)
        return 1
    programma_backend_ripiego_scalare = (
        build / "talec-backend-ripiego-scalare-due-risultati.seedbc"
    )
    programma_backend_ripiego_scalare.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False,
            verbose=False,
            input_rig1=rig1_ripiego_scalare,
        )
    )
    talo_ripiego_scalare = esegui_vm(vm, programma_backend_ripiego_scalare)
    if (
        len(talo_ripiego_scalare) != 746
        or hashlib.sha256(talo_ripiego_scalare).hexdigest()
        != "570e7072373a42bc190c5ac0036cb7d53729bdfa3b11418bcf5259d6d776a012"
    ):
        print("FAIL: TALO del ripiego scalare non riproducibile", file=sys.stderr)
        return 1
    eseguibile_ripiego_scalare = build / "talec-ripiego-scalare-due-risultati"
    ri_ripiego_scalare = build / "talec-ripiego-scalare-due-risultati.rig1"
    eseguibile_ripiego_scalare.unlink(missing_ok=True)
    ri_ripiego_scalare.unlink(missing_ok=True)
    comando_ripiego_scalare = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_RIPIEGO_SCALARE_DUE_RISULTATI),
            "-o",
            str(eseguibile_ripiego_scalare),
            "--conserva-ri",
            str(ri_ripiego_scalare),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_ripiego_scalare.returncode != 0
        or not ri_ripiego_scalare.is_file()
        or ri_ripiego_scalare.read_bytes() != rig1_ripiego_scalare
        or subprocess.run(
            [str(eseguibile_ripiego_scalare)], check=False
        ).returncode != 42
    ):
        print(
            comando_ripiego_scalare.stderr
            or "FAIL: percorso pubblico del ripiego scalare",
            file=sys.stderr,
        )
        return 1
    for etichetta, sorgente_ostile in (
        (
            "tipo-ripiego",
            sorgente_ripiego_scalare.replace(
                b"ripiego: Intero", b"ripiego: RisultatoIntero", 1
            ),
        ),
        (
            "ordine-chiamata",
            sorgente_ripiego_scalare.replace(
                b"gestisce(primo, secondo, 24)",
                b"gestisce(secondo, primo, 24)",
                1,
            ),
        ),
        (
            "ripiego-mancante",
            sorgente_ripiego_scalare.replace(
                b"gestisce(primo, secondo, 24)", b"gestisce(primo, secondo)", 1
            ),
        ),
    ):
        programma_ostile = (
            build / f"talec-ripiego-scalare-ostile-{etichetta}.seedbc"
        )
        programma_ostile.write_bytes(
            emettitore.emit_talec_ripiego_scalare_inoltro_due_risultati(
                verbose=False,
                input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if not diagnostica_ostile.startswith(b"TFD1"):
            print(
                f"FAIL: ripiego scalare ostile {etichetta}",
                file=sys.stderr,
            )
            return 1
    print(
        "OK  PNT-0477: comando unificato → due risultati e ripiego scalare → "
        "T0Z1 261 byte → RIG1 402 byte → TALO 746 byte → uscita nativa 42; "
        "X4 e tre forme ostili verificati"
    )

    # PNT-0478: due verificatori unari parametrici raggiungono il comando
    # pubblico e conservano risultati, parametri e ripiego nel dispatcher comune.
    sorgente_verifiche_parametriche = SORGENTE_VERIFICHE_PARAMETRICHE.read_bytes()
    programma_verifiche_parametriche = (
        build / "talec-parte-anteriore-verifiche-parametriche.seedbc"
    )
    involucro_verifiche_parametriche = (
        emettitore.emit_talec_verifiche_parametriche_risultati_inoltrati(
            verbose=False,
            input_source=sorgente_verifiche_parametriche,
        )
    )
    programma_verifiche_parametriche.write_bytes(
        involucro_verifiche_parametriche
    )
    t0z1_verifiche_parametriche = esegui_vm(
        vm, programma_verifiche_parametriche
    )
    t0z1_verifiche_parametriche_atteso = bytes(riferimento.call(
        "TalecTale0VerificheParametricheRisultatiInoltratiDiretto",
        [list(sorgente_verifiche_parametriche), len(sorgente_verifiche_parametriche)],
    ))
    if (
        len(involucro_verifiche_parametriche) != 21_297
        or hashlib.sha256(involucro_verifiche_parametriche).hexdigest()
        != "3f67764c69acadd114c448c1ad405a3f1e99c254a6acad7b7153dff3c4d76dd8"
        or t0z1_verifiche_parametriche != t0z1_verifiche_parametriche_atteso
        or len(t0z1_verifiche_parametriche) != 394
        or hashlib.sha256(t0z1_verifiche_parametriche).hexdigest()
        != "e17529df629be58b7cb84cf9d136b61551a0681d0a463646cadf7f1a502f7585"
    ):
        print("FAIL: verifiche parametriche non conservate nel T0Z1", file=sys.stderr)
        return 1
    programma_rig1_verifiche_parametriche = (
        build / "talec-rig1-verifiche-parametriche.seedbc"
    )
    involucro_rig1_verifiche_parametriche = emettitore.emit_talec_rig1(
        write=False,
        verbose=False,
        input_t0z=t0z1_verifiche_parametriche,
    )
    if (
        len(involucro_rig1_verifiche_parametriche) != 62_670
        or hashlib.sha256(involucro_rig1_verifiche_parametriche).hexdigest()
        != "89ed6014b3ea9298fa4d5be81895483f4158293e7cc02ec7cd6aedf156dee449"
    ):
        print("FAIL: involucro RIG1 PNT-0478 non riproducibile", file=sys.stderr)
        return 1
    programma_rig1_verifiche_parametriche.write_bytes(
        involucro_rig1_verifiche_parametriche
    )
    rig1_verifiche_parametriche = esegui_vm(
        vm, programma_rig1_verifiche_parametriche
    )
    documento_verifiche_parametriche = oracolo_rig1.decodifica_ri_binaria(
        rig1_verifiche_parametriche
    )
    procedure_verifiche_parametriche = {
        procedura.get("nome"): procedura
        for procedura in documento_verifiche_parametriche["procedure"]
    }
    chiamate_principale_parametriche = [
        istruzione
        for blocco in procedure_verifiche_parametriche["principale"]["blocchi"]
        for istruzione in blocco["istruzioni"]
        if "procedura" in istruzione
    ]
    if (
        len(rig1_verifiche_parametriche) != 643
        or hashlib.sha256(rig1_verifiche_parametriche).hexdigest()
        != "a28982fe44a260f3d36aa73b1a45d6cdf50f3aa0f253878011377be218ba1f2d"
        or procedure_verifiche_parametriche["verificaSintassi"].get("parametri")
        != ["Intero"]
        or procedure_verifiche_parametriche["verificaTipi"].get("parametri")
        != ["Intero"]
        or len(procedure_verifiche_parametriche["verificaSintassi"].get("blocchi", ()))
        != 4
        or len(procedure_verifiche_parametriche["verificaTipi"].get("blocchi", ()))
        != 4
        or [chiamata.get("procedura") for chiamata in chiamate_principale_parametriche]
        != ["verificaSintassi", "verificaTipi", "gestisce"]
        or [chiamata.get("argomenti") for chiamata in chiamate_principale_parametriche]
        != [["%0"], ["%2"], ["%1", "%3", "%4"]]
        or oracolo_rig1.esegui_ri(
            documento_verifiche_parametriche, "principale", ()
        ) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_verifiche_parametriche)
        != rig1_verifiche_parametriche
    ):
        print("FAIL: parametri o risultati delle verifiche persi in RIG1", file=sys.stderr)
        return 1
    programma_backend_verifiche_parametriche = (
        build / "talec-backend-verifiche-parametriche.seedbc"
    )
    programma_backend_verifiche_parametriche.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False,
            verbose=False,
            input_rig1=rig1_verifiche_parametriche,
        )
    )
    talo_verifiche_parametriche = esegui_vm(
        vm, programma_backend_verifiche_parametriche
    )
    if (
        len(talo_verifiche_parametriche) != 1_003
        or hashlib.sha256(talo_verifiche_parametriche).hexdigest()
        != "5c8992719eb944878b294d7b5e96a9ce480bccd5658924d1f70865f418d923c2"
    ):
        print("FAIL: TALO delle verifiche parametriche non riproducibile", file=sys.stderr)
        return 1
    eseguibile_verifiche_parametriche = build / "talec-verifiche-parametriche"
    ri_verifiche_parametriche = build / "talec-verifiche-parametriche.rig1"
    eseguibile_verifiche_parametriche.unlink(missing_ok=True)
    ri_verifiche_parametriche.unlink(missing_ok=True)
    comando_verifiche_parametriche = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_VERIFICHE_PARAMETRICHE),
            "-o",
            str(eseguibile_verifiche_parametriche),
            "--conserva-ri",
            str(ri_verifiche_parametriche),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_verifiche_parametriche.returncode != 0
        or not ri_verifiche_parametriche.is_file()
        or ri_verifiche_parametriche.read_bytes() != rig1_verifiche_parametriche
        or subprocess.run(
            [str(eseguibile_verifiche_parametriche)], check=False
        ).returncode != 42
    ):
        print(
            comando_verifiche_parametriche.stderr
            or "FAIL: percorso pubblico delle verifiche parametriche",
            file=sys.stderr,
        )
        return 1
    for etichetta, sorgente_ostile in (
        (
            "tipo-parametro",
            sorgente_verifiche_parametriche.replace(
                b"codice: Intero", b"codice: RisultatoIntero", 1
            ),
        ),
        (
            "errore-non-parametrico",
            sorgente_verifiche_parametriche.replace(
                b"errore(codice)", b"errore(7)", 1
            ),
        ),
        (
            "argomento-mancante",
            sorgente_verifiche_parametriche.replace(
                b"verificaSintassi(7)", b"verificaSintassi()", 1
            ),
        ),
    ):
        programma_ostile = build / f"talec-verifiche-parametriche-ostile-{etichetta}.seedbc"
        programma_ostile.write_bytes(
            emettitore.emit_talec_verifiche_parametriche_risultati_inoltrati(
                verbose=False,
                input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if not diagnostica_ostile.startswith(b"TFD1"):
            print(
                f"FAIL: verifiche parametriche ostili {etichetta}",
                file=sys.stderr,
            )
            return 1
    print(
        "OK  PNT-0478: comando unificato → verificatori unari parametrici → "
        "T0Z1 394 byte → RIG1 643 byte → TALO 1.003 byte → uscita nativa 42; "
        "ordine, parametri, X4 e tre forme ostili verificati"
    )

    # PNT-0479: due verificatori binari ricevono coppie atteso/osservato dal
    # comando pubblico e conservano ordine, confronto e contenuto d'errore.
    sorgente_verifiche_fase = SORGENTE_VERIFICHE_FASE.read_bytes()
    programma_verifiche_fase = (
        build / "talec-parte-anteriore-verifiche-fase.seedbc"
    )
    involucro_verifiche_fase = (
        emettitore.emit_talec_verifiche_fase_atteso_osservato_risultati_inoltrati(
            verbose=False,
            input_source=sorgente_verifiche_fase,
        )
    )
    programma_verifiche_fase.write_bytes(involucro_verifiche_fase)
    t0z1_verifiche_fase = esegui_vm(vm, programma_verifiche_fase)
    t0z1_verifiche_fase_atteso = bytes(riferimento.call(
        "TalecTale0VerificheFaseAttesoOsservatoRisultatiInoltratiDiretto",
        [list(sorgente_verifiche_fase), len(sorgente_verifiche_fase)],
    ))
    if (
        len(involucro_verifiche_fase) != 21_813
        or hashlib.sha256(involucro_verifiche_fase).hexdigest()
        != "dd563e19ea4dad8d6a985d57f4f48d8bb136f163c027067e5f97ed70f3b5091b"
        or t0z1_verifiche_fase != t0z1_verifiche_fase_atteso
        or len(t0z1_verifiche_fase) != 436
        or hashlib.sha256(t0z1_verifiche_fase).hexdigest()
        != "2ff6c7b5cc72a88e4011f18ce712c3ab8436ed1c219081feae02eef6a31400d6"
    ):
        print("FAIL: verifiche di fase non conservate nel T0Z1", file=sys.stderr)
        return 1
    programma_rig1_verifiche_fase = build / "talec-rig1-verifiche-fase.seedbc"
    involucro_rig1_verifiche_fase = emettitore.emit_talec_rig1(
        write=False,
        verbose=False,
        input_t0z=t0z1_verifiche_fase,
    )
    if (
        len(involucro_rig1_verifiche_fase) != 62_735
        or hashlib.sha256(involucro_rig1_verifiche_fase).hexdigest()
        != "b38d55ddb749ff53c9e1d6b2e32ed72af050b3cc5dc96810e85df20a8a723800"
    ):
        print("FAIL: involucro RIG1 PNT-0479 non riproducibile", file=sys.stderr)
        return 1
    programma_rig1_verifiche_fase.write_bytes(involucro_rig1_verifiche_fase)
    rig1_verifiche_fase = esegui_vm(vm, programma_rig1_verifiche_fase)
    documento_verifiche_fase = oracolo_rig1.decodifica_ri_binaria(
        rig1_verifiche_fase
    )
    procedure_verifiche_fase = {
        procedura.get("nome"): procedura
        for procedura in documento_verifiche_fase["procedure"]
    }
    chiamate_principale_verifiche_fase = [
        istruzione
        for blocco in procedure_verifiche_fase["principale"]["blocchi"]
        for istruzione in blocco["istruzioni"]
        if "procedura" in istruzione
    ]
    produttori_verifiche_fase = [
        procedure_verifiche_fase["verificaSintassi"],
        procedure_verifiche_fase["verificaTipi"],
    ]
    if (
        len(rig1_verifiche_fase) != 659
        or hashlib.sha256(rig1_verifiche_fase).hexdigest()
        != "06a719d5b0b2a3feda27b4b412656463c267b24ff5f1b5918097fff050135513"
        or any(
            produttore.get("parametri") != ["Intero", "Intero"]
            or len(produttore.get("blocchi", ())) != 4
            or produttore["blocchi"][0]["istruzioni"][1].get("indice") != 1
            or produttore["blocchi"][0]["istruzioni"][2].get("operandi")
            != ["%1", "%0"]
            or produttore["blocchi"][2]["istruzioni"][0].get("operando")
            != "%1"
            for produttore in produttori_verifiche_fase
        )
        or [
            chiamata.get("procedura")
            for chiamata in chiamate_principale_verifiche_fase
        ]
        != ["verificaSintassi", "verificaTipi", "gestisce"]
        or [
            chiamata.get("argomenti")
            for chiamata in chiamate_principale_verifiche_fase
        ]
        != [["%0", "%1"], ["%3", "%4"], ["%2", "%5", "%6"]]
        or oracolo_rig1.esegui_ri(
            documento_verifiche_fase, "principale", ()
        ) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_verifiche_fase)
        != rig1_verifiche_fase
    ):
        print(
            "FAIL: coppie atteso/osservato o risultati persi in RIG1",
            file=sys.stderr,
        )
        return 1
    programma_backend_verifiche_fase = (
        build / "talec-backend-verifiche-fase.seedbc"
    )
    programma_backend_verifiche_fase.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False,
            verbose=False,
            input_rig1=rig1_verifiche_fase,
        )
    )
    talo_verifiche_fase = esegui_vm(vm, programma_backend_verifiche_fase)
    if (
        len(talo_verifiche_fase) != 1_035
        or hashlib.sha256(talo_verifiche_fase).hexdigest()
        != "668d806adcce78ddfeeb3a92763b316c7192b0884adec33d85912e156e1ebfd3"
    ):
        print("FAIL: TALO delle verifiche di fase non riproducibile", file=sys.stderr)
        return 1
    eseguibile_verifiche_fase = build / "talec-verifiche-fase"
    ri_verifiche_fase = build / "talec-verifiche-fase.rig1"
    eseguibile_verifiche_fase.unlink(missing_ok=True)
    ri_verifiche_fase.unlink(missing_ok=True)
    comando_verifiche_fase = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_VERIFICHE_FASE),
            "-o",
            str(eseguibile_verifiche_fase),
            "--conserva-ri",
            str(ri_verifiche_fase),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_verifiche_fase.returncode != 0
        or not ri_verifiche_fase.is_file()
        or ri_verifiche_fase.read_bytes() != rig1_verifiche_fase
        or subprocess.run(
            [str(eseguibile_verifiche_fase)], check=False
        ).returncode != 42
    ):
        print(
            comando_verifiche_fase.stderr
            or "FAIL: percorso pubblico delle verifiche di fase",
            file=sys.stderr,
        )
        return 1
    for etichetta, sorgente_ostile in (
        (
            "ordine-confronto",
            sorgente_verifiche_fase.replace(
                b"osservato uguale atteso", b"atteso uguale osservato", 1
            ),
        ),
        (
            "errore-atteso",
            sorgente_verifiche_fase.replace(
                b"errore(osservato)", b"errore(atteso)", 1
            ),
        ),
        (
            "argomento-mancante",
            sorgente_verifiche_fase.replace(
                b"verificaSintassi(4, 7)", b"verificaSintassi(4)", 1
            ),
        ),
    ):
        programma_ostile = build / f"talec-verifiche-fase-ostile-{etichetta}.seedbc"
        programma_ostile.write_bytes(
            emettitore.emit_talec_verifiche_fase_atteso_osservato_risultati_inoltrati(
                verbose=False,
                input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if not diagnostica_ostile.startswith(b"TFD1"):
            print(
                f"FAIL: verifiche di fase ostili {etichetta}",
                file=sys.stderr,
            )
            return 1
    print(
        "OK  PNT-0479: comando unificato → verifiche binarie atteso/osservato → "
        "T0Z1 436 byte → RIG1 659 byte → TALO 1.035 byte → uscita nativa 42; "
        "ordine, confronto, contenuto d'errore e tre forme ostili verificati"
    )

    sorgente_esito_secondario = (
        SORGENTE_OSSERVAZIONI_FASE_ESITO_SECONDARIO_VERIFICATO.read_bytes()
    )
    programma_esito_secondario = (
        build / "talec-parte-anteriore-fase-esito-secondario.seedbc"
    )
    programma_esito_secondario.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False,
            verbose=False,
            input_source=sorgente_esito_secondario,
        )
    )
    t0z1_esito_secondario = esegui_vm(vm, programma_esito_secondario)
    esito_secondario_atteso = bytes(riferimento.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_esito_secondario), len(sorgente_esito_secondario)],
    ))
    if (
        t0z1_esito_secondario != esito_secondario_atteso[12:]
        or len(t0z1_esito_secondario) != 1014
        or hashlib.sha256(t0z1_esito_secondario).hexdigest()
        != "b77a12b306e09c09c4e468428ffdb24597baf4a864c48f4278ebdf268938a501"
    ):
        print("FAIL: esito secondario verificato non conservato nel T0Z1", file=sys.stderr)
        return 1
    programma_rig1_esito_secondario = (
        build / "talec-rig1-fase-esito-secondario.seedbc"
    )
    programma_rig1_esito_secondario.write_bytes(
        emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            input_t0z=t0z1_esito_secondario,
        )
    )
    rig1_esito_secondario = esegui_vm(vm, programma_rig1_esito_secondario)
    documento_esito_secondario = oracolo_rig1.decodifica_ri_binaria(
        rig1_esito_secondario
    )
    if (
        len(rig1_esito_secondario) != 1126
        or hashlib.sha256(rig1_esito_secondario).hexdigest()
        != "1b6df3fc73da6fbdca185d7dcbda9a7ca9b995254b328b4c3cc65c430f5d04bb"
        or oracolo_rig1.esegui_ri(
            documento_esito_secondario, "principale", ()
        ) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_esito_secondario)
        != rig1_esito_secondario
    ):
        print("FAIL: esito secondario verificato non canonico in RIG1", file=sys.stderr)
        return 1
    programma_backend_esito_secondario = (
        build / "talec-backend-fase-esito-secondario.seedbc"
    )
    programma_backend_esito_secondario.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False,
            verbose=False,
            input_rig1=rig1_esito_secondario,
        )
    )
    talo_esito_secondario = esegui_vm(vm, programma_backend_esito_secondario)
    if (
        len(talo_esito_secondario) != 1772
        or hashlib.sha256(talo_esito_secondario).hexdigest()
        != "d52209a936c19aade78e6d995b487a39269f9c085e12426ca397bc431675b05e"
    ):
        print("FAIL: TALO dell'esito secondario verificato non riproducibile", file=sys.stderr)
        return 1
    eseguibile_esito_secondario = build / "talec-fase-esito-secondario"
    ri_esito_secondario = build / "talec-fase-esito-secondario.rig1"
    eseguibile_esito_secondario.unlink(missing_ok=True)
    ri_esito_secondario.unlink(missing_ok=True)
    comando_esito_secondario = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_FASE_ESITO_SECONDARIO_VERIFICATO),
            "-o",
            str(eseguibile_esito_secondario),
            "--conserva-ri",
            str(ri_esito_secondario),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_esito_secondario.returncode != 0
        or not ri_esito_secondario.is_file()
        or ri_esito_secondario.read_bytes() != rig1_esito_secondario
        or subprocess.run(
            [str(eseguibile_esito_secondario)], check=False
        ).returncode != 42
    ):
        print(
            comando_esito_secondario.stderr
            or "FAIL: percorso pubblico dell'esito secondario verificato",
            file=sys.stderr,
        )
        return 1
    for etichetta, sorgente_ostile in (
        (
            "verificatore-diverso",
            sorgente_esito_secondario.replace(
                b"controllaSintassi(0, sondaSintassi(1))",
                b"controllaTipi(0, sondaSintassi(1))",
                1,
            ),
        ),
        (
            "atteso-diverso",
            sorgente_esito_secondario.replace(
                b"controllaSintassi(0, sondaSintassi(1))",
                b"controllaSintassi(1, sondaSintassi(1))",
                1,
            ),
        ),
    ):
        programma_ostile = (
            build / f"talec-esito-secondario-ostile-{etichetta}.seedbc"
        )
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False,
                verbose=False,
                input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or b"TALE-E-TALEC-SINTASSI-FUNZIONE-001"
            not in diagnostica_ostile
        ):
            print(
                f"FAIL: esito secondario verificato ostile {etichetta}",
                file=sys.stderr,
            )
            return 1

    sorgente_ripiego_verificato = (
        SORGENTE_OSSERVAZIONI_FASE_RIPIEGO_VERIFICATO.read_bytes()
    )
    programma_ripiego_verificato = (
        build / "talec-parte-anteriore-fase-ripiego-verificato.seedbc"
    )
    programma_ripiego_verificato.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False,
            verbose=False,
            input_source=sorgente_ripiego_verificato,
        )
    )
    t0z1_ripiego_verificato = esegui_vm(vm, programma_ripiego_verificato)
    ripiego_verificato_atteso = bytes(riferimento.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_ripiego_verificato), len(sorgente_ripiego_verificato)],
    ))
    if (
        t0z1_ripiego_verificato != ripiego_verificato_atteso[12:]
        or len(t0z1_ripiego_verificato) != 1049
        or hashlib.sha256(t0z1_ripiego_verificato).hexdigest()
        != "6834d37be995cc8b6a4b8b4c586bafbc0ec36f07568231a3c032b6236633d73c"
    ):
        print("FAIL: ripiego verificato non conservato nel T0Z1", file=sys.stderr)
        return 1
    programma_rig1_ripiego_verificato = (
        build / "talec-rig1-fase-ripiego-verificato.seedbc"
    )
    programma_rig1_ripiego_verificato.write_bytes(
        emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            input_t0z=t0z1_ripiego_verificato,
        )
    )
    rig1_ripiego_verificato = esegui_vm(vm, programma_rig1_ripiego_verificato)
    documento_ripiego_verificato = oracolo_rig1.decodifica_ri_binaria(
        rig1_ripiego_verificato
    )
    if (
        len(rig1_ripiego_verificato) != 1218
        or hashlib.sha256(rig1_ripiego_verificato).hexdigest()
        != "c6db03cc97f072291a1cdd640d5134ca8cf67e8c7c4b72de11afc7cdb9be8178"
        or len(documento_ripiego_verificato["procedure"][-1]["blocchi"]) != 4
        or oracolo_rig1.esegui_ri(
            documento_ripiego_verificato, "principale", ()
        ) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_ripiego_verificato)
        != rig1_ripiego_verificato
    ):
        print("FAIL: ripiego verificato non canonico in RIG1", file=sys.stderr)
        return 1
    programma_backend_ripiego_verificato = (
        build / "talec-backend-fase-ripiego-verificato.seedbc"
    )
    programma_backend_ripiego_verificato.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False,
            verbose=False,
            input_rig1=rig1_ripiego_verificato,
        )
    )
    talo_ripiego_verificato = esegui_vm(vm, programma_backend_ripiego_verificato)
    if (
        len(talo_ripiego_verificato) != 1844
        or hashlib.sha256(talo_ripiego_verificato).hexdigest()
        != "c2401ebee8d5ab0d767a3ec3b97a8d92320c57b7eb92cc5ca6a33992038324e6"
    ):
        print("FAIL: TALO del ripiego verificato non riproducibile", file=sys.stderr)
        return 1
    eseguibile_ripiego_verificato = build / "talec-fase-ripiego-verificato"
    ri_ripiego_verificato = build / "talec-fase-ripiego-verificato.rig1"
    eseguibile_ripiego_verificato.unlink(missing_ok=True)
    ri_ripiego_verificato.unlink(missing_ok=True)
    comando_ripiego_verificato = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_FASE_RIPIEGO_VERIFICATO),
            "-o",
            str(eseguibile_ripiego_verificato),
            "--conserva-ri",
            str(ri_ripiego_verificato),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_ripiego_verificato.returncode != 0
        or not ri_ripiego_verificato.is_file()
        or ri_ripiego_verificato.read_bytes() != rig1_ripiego_verificato
        or subprocess.run(
            [str(eseguibile_ripiego_verificato)], check=False
        ).returncode != 42
    ):
        print(
            comando_ripiego_verificato.stderr
            or "FAIL: percorso pubblico del ripiego verificato",
            file=sys.stderr,
        )
        return 1
    for etichetta, sorgente_ostile in (
        (
            "verificatore-diverso",
            sorgente_ripiego_verificato.replace(
                b"controllaTipi(0, sondaTipi(1))",
                b"controllaSintassi(0, sondaTipi(1))",
                1,
            ),
        ),
        (
            "ripiego-diverso",
            sorgente_ripiego_verificato.replace(
                b"recupera(controllaTipi(0, sondaTipi(1)), 1)",
                b"recupera(controllaTipi(0, sondaTipi(1)), 0)",
                1,
            ),
        ),
    ):
        programma_ostile = (
            build / f"talec-ripiego-verificato-ostile-{etichetta}.seedbc"
        )
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False,
                verbose=False,
                input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or b"TALE-E-TALEC-SINTASSI-FUNZIONE-001"
            not in diagnostica_ostile
        ):
            print(
                f"FAIL: ripiego verificato ostile {etichetta}",
                file=sys.stderr,
            )
            return 1

    sorgente_fase_nominale = (
        SORGENTE_OSSERVAZIONI_COORDINATRICE_SELEZIONE_NOMINALE.read_bytes()
    )
    programma_fase_nominale = (
        build / "talec-parte-anteriore-osservazioni-fase-nominale.seedbc"
    )
    programma_fase_nominale.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False,
            verbose=False,
            input_source=sorgente_fase_nominale,
        )
    )
    t0z1_fase_nominale = esegui_vm(vm, programma_fase_nominale)
    esito_fase_nominale_atteso = bytes(riferimento.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_fase_nominale), len(sorgente_fase_nominale)],
    ))
    if (
        t0z1_fase_nominale != esito_fase_nominale_atteso[12:]
        or len(t0z1_fase_nominale) != 780
        or hashlib.sha256(t0z1_fase_nominale).hexdigest()
        != "5eaf3d06df1e766336acf67959ffb071abf1a4504da8c116e23a0aa49f104bbe"
    ):
        print("FAIL: selezione nominale non conservata nel T0Z1", file=sys.stderr)
        return 1
    programma_rig1_fase_nominale = (
        build / "talec-rig1-osservazioni-fase-nominale.seedbc"
    )
    programma_rig1_fase_nominale.write_bytes(
        emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            input_t0z=t0z1_fase_nominale,
        )
    )
    rig1_fase_nominale = esegui_vm(vm, programma_rig1_fase_nominale)
    documento_fase_nominale = oracolo_rig1.decodifica_ri_binaria(
        rig1_fase_nominale
    )
    if (
        len(rig1_fase_nominale) != 918
        or hashlib.sha256(rig1_fase_nominale).hexdigest()
        != "06973a5b46ddaa071c3d1f29792951bda63eed56760d18323c3b83ba08297527"
        or oracolo_rig1.esegui_ri(
            documento_fase_nominale, "principale", ()
        ) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_fase_nominale)
        != rig1_fase_nominale
    ):
        print("FAIL: selezione nominale non canonica in RIG1", file=sys.stderr)
        return 1
    programma_backend_fase_nominale = (
        build / "talec-backend-osservazioni-fase-nominale.seedbc"
    )
    programma_backend_fase_nominale.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False,
            verbose=False,
            input_rig1=rig1_fase_nominale,
        )
    )
    talo_fase_nominale = esegui_vm(vm, programma_backend_fase_nominale)
    if (
        len(talo_fase_nominale) != 1500
        or hashlib.sha256(talo_fase_nominale).hexdigest()
        != "b9160598e553709a73c8336bd58986796a6c3f9a2fccdac467a93715040cb4f8"
    ):
        print("FAIL: TALO della selezione nominale non riproducibile", file=sys.stderr)
        return 1
    eseguibile_fase_nominale = build / "talec-fase-nominale"
    ri_fase_nominale = build / "talec-fase-nominale.rig1"
    eseguibile_fase_nominale.unlink(missing_ok=True)
    ri_fase_nominale.unlink(missing_ok=True)
    comando_fase_nominale = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_COORDINATRICE_SELEZIONE_NOMINALE),
            "-o",
            str(eseguibile_fase_nominale),
            "--conserva-ri",
            str(ri_fase_nominale),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_fase_nominale.returncode != 0
        or not ri_fase_nominale.is_file()
        or ri_fase_nominale.read_bytes() != rig1_fase_nominale
        or subprocess.run(
            [str(eseguibile_fase_nominale)], check=False
        ).returncode != 42
    ):
        print(
            comando_fase_nominale.stderr
            or "FAIL: percorso pubblico selezione nominale della fase",
            file=sys.stderr,
        )
        return 1

    sorgente_fase_distinta = SORGENTE_OSSERVAZIONI_FASE_PRODUTTRICE_DISTINTA.read_bytes()
    programma_fase_distinta = (
        build / "talec-parte-anteriore-fase-produttrice-distinta.seedbc"
    )
    programma_fase_distinta.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False,
            verbose=False,
            input_source=sorgente_fase_distinta,
        )
    )
    t0z1_fase_distinta = esegui_vm(vm, programma_fase_distinta)
    esito_fase_distinta_atteso = bytes(riferimento.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_fase_distinta), len(sorgente_fase_distinta)],
    ))
    if (
        t0z1_fase_distinta != esito_fase_distinta_atteso[12:]
        or len(t0z1_fase_distinta) != 837
        or hashlib.sha256(t0z1_fase_distinta).hexdigest()
        != "d9c56750a5c8e62118a36f1944adb903e993e6d51d65618eac3bdc401dc89e22"
    ):
        print("FAIL: ruolo della fase distinta non conservato nel T0Z1", file=sys.stderr)
        return 1
    programma_rig1_fase_distinta = (
        build / "talec-rig1-fase-produttrice-distinta.seedbc"
    )
    programma_rig1_fase_distinta.write_bytes(
        emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            input_t0z=t0z1_fase_distinta,
        )
    )
    rig1_fase_distinta = esegui_vm(vm, programma_rig1_fase_distinta)
    documento_fase_distinta = oracolo_rig1.decodifica_ri_binaria(
        rig1_fase_distinta
    )
    if (
        len(rig1_fase_distinta) != 982
        or hashlib.sha256(rig1_fase_distinta).hexdigest()
        != "c2813b07e6cf4b41c6125119708753840411a2f34cc799056eef85b0fd1e6772"
        or oracolo_rig1.esegui_ri(
            documento_fase_distinta, "principale", ()
        ) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_fase_distinta)
        != rig1_fase_distinta
    ):
        print("FAIL: ruolo della fase distinta non canonico in RIG1", file=sys.stderr)
        return 1
    programma_backend_fase_distinta = (
        build / "talec-backend-fase-produttrice-distinta.seedbc"
    )
    programma_backend_fase_distinta.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False,
            verbose=False,
            input_rig1=rig1_fase_distinta,
        )
    )
    talo_fase_distinta = esegui_vm(vm, programma_backend_fase_distinta)
    if (
        len(talo_fase_distinta) != 1608
        or hashlib.sha256(talo_fase_distinta).hexdigest()
        != "fed7c1cbf75c5d8c58e689ec5a582fd5768122293db3a5ba01d2066c5f2e4d6c"
    ):
        print("FAIL: TALO della fase distinta non riproducibile", file=sys.stderr)
        return 1
    eseguibile_fase_distinta = build / "talec-fase-produttrice-distinta"
    ri_fase_distinta = build / "talec-fase-produttrice-distinta.rig1"
    eseguibile_fase_distinta.unlink(missing_ok=True)
    ri_fase_distinta.unlink(missing_ok=True)
    comando_fase_distinta = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_FASE_PRODUTTRICE_DISTINTA),
            "-o",
            str(eseguibile_fase_distinta),
            "--conserva-ri",
            str(ri_fase_distinta),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_fase_distinta.returncode != 0
        or not ri_fase_distinta.is_file()
        or ri_fase_distinta.read_bytes() != rig1_fase_distinta
        or subprocess.run(
            [str(eseguibile_fase_distinta)], check=False
        ).returncode != 42
    ):
        print(
            comando_fase_distinta.stderr
            or "FAIL: percorso pubblico della fase produttrice distinta",
            file=sys.stderr,
        )
        return 1

    sorgente_fase_strutturata = SORGENTE_OSSERVAZIONI_FASE_USCITA_STRUTTURATA.read_bytes()
    programma_fase_strutturata = (
        build / "talec-parte-anteriore-fase-uscita-strutturata.seedbc"
    )
    programma_fase_strutturata.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False,
            verbose=False,
            input_source=sorgente_fase_strutturata,
        )
    )
    t0z1_fase_strutturata = esegui_vm(vm, programma_fase_strutturata)
    esito_fase_strutturata_atteso = bytes(riferimento.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_fase_strutturata), len(sorgente_fase_strutturata)],
    ))
    if (
        t0z1_fase_strutturata != esito_fase_strutturata_atteso[12:]
        or len(t0z1_fase_strutturata) != 894
        or hashlib.sha256(t0z1_fase_strutturata).hexdigest()
        != "679d185f236c4d4b13a8ae2fda82d3039fa2ce7c687b6ed4d32485258126f8e8"
    ):
        print("FAIL: uscita strutturata della fase non conservata nel T0Z1", file=sys.stderr)
        return 1
    programma_rig1_fase_strutturata = (
        build / "talec-rig1-fase-uscita-strutturata.seedbc"
    )
    programma_rig1_fase_strutturata.write_bytes(
        emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            input_t0z=t0z1_fase_strutturata,
        )
    )
    rig1_fase_strutturata = esegui_vm(vm, programma_rig1_fase_strutturata)
    documento_fase_strutturata = oracolo_rig1.decodifica_ri_binaria(
        rig1_fase_strutturata
    )
    if (
        len(rig1_fase_strutturata) != 1001
        or hashlib.sha256(rig1_fase_strutturata).hexdigest()
        != "20b20eb28777efb22d20a927e157324706440a2ddbc1d146f98b09351df73fbe"
        or oracolo_rig1.esegui_ri(
            documento_fase_strutturata, "principale", ()
        ) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_fase_strutturata)
        != rig1_fase_strutturata
    ):
        print("FAIL: uscita strutturata della fase non canonica in RIG1", file=sys.stderr)
        return 1
    programma_backend_fase_strutturata = (
        build / "talec-backend-fase-uscita-strutturata.seedbc"
    )
    programma_backend_fase_strutturata.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False,
            verbose=False,
            input_rig1=rig1_fase_strutturata,
        )
    )
    talo_fase_strutturata = esegui_vm(vm, programma_backend_fase_strutturata)
    if (
        len(talo_fase_strutturata) != 1636
        or hashlib.sha256(talo_fase_strutturata).hexdigest()
        != "e5c0980eee0ee2029cd33220e61b01431db76caa9ea550c7dfa26d0d223b3b6c"
    ):
        print("FAIL: TALO dell'uscita strutturata non riproducibile", file=sys.stderr)
        return 1
    eseguibile_fase_strutturata = build / "talec-fase-uscita-strutturata"
    ri_fase_strutturata = build / "talec-fase-uscita-strutturata.rig1"
    eseguibile_fase_strutturata.unlink(missing_ok=True)
    ri_fase_strutturata.unlink(missing_ok=True)
    comando_fase_strutturata = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_FASE_USCITA_STRUTTURATA),
            "-o",
            str(eseguibile_fase_strutturata),
            "--conserva-ri",
            str(ri_fase_strutturata),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_fase_strutturata.returncode != 0
        or not ri_fase_strutturata.is_file()
        or ri_fase_strutturata.read_bytes() != rig1_fase_strutturata
        or subprocess.run(
            [str(eseguibile_fase_strutturata)], check=False
        ).returncode != 42
    ):
        print(
            comando_fase_strutturata.stderr
            or "FAIL: percorso pubblico dell'uscita strutturata della fase",
            file=sys.stderr,
        )
        return 1

    for etichetta, sorgente_ostile in (
        (
            "componente-costante",
            sorgente_fase_strutturata.replace(
                b"vettore(semeFase, semeFase pi\xc3\xb9 6)",
                b"vettore(1, semeFase pi\xc3\xb9 6)", 1,
            ),
        ),
        (
            "cardinalita-tre",
            sorgente_fase_strutturata.replace(
                b"vettore(semeFase, semeFase pi\xc3\xb9 6)",
                b"vettore(semeFase, semeFase pi\xc3\xb9 6, semeFase)", 1,
            ),
        ),
    ):
        programma_ostile = build / f"talec-fase-strutturata-ostile-{etichetta}.seedbc"
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False, verbose=False, input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or b"TALE-E-TALEC-SINTASSI-FUNZIONE-001"
            not in diagnostica_ostile
        ):
            print(
                f"FAIL: uscita strutturata ostile {etichetta}",
                file=sys.stderr,
            )
            return 1

    sorgente_due_componenti = SORGENTE_OSSERVAZIONI_FASE_DUE_COMPONENTI.read_bytes()
    programma_due_componenti = (
        build / "talec-parte-anteriore-fase-due-componenti.seedbc"
    )
    programma_due_componenti.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False,
            verbose=False,
            input_source=sorgente_due_componenti,
        )
    )
    t0z1_due_componenti = esegui_vm(vm, programma_due_componenti)
    esito_due_componenti_atteso = bytes(riferimento.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_due_componenti), len(sorgente_due_componenti)],
    ))
    if (
        t0z1_due_componenti != esito_due_componenti_atteso[12:]
        or len(t0z1_due_componenti) != 931
        or hashlib.sha256(t0z1_due_componenti).hexdigest()
        != "951223879bee2a1c9dba495d3f7ae810ef1dc43aa7819782807141895f36fc77"
    ):
        print("FAIL: due componenti della fase non conservate nel T0Z1", file=sys.stderr)
        return 1
    programma_rig1_due_componenti = build / "talec-rig1-fase-due-componenti.seedbc"
    programma_rig1_due_componenti.write_bytes(
        emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            input_t0z=t0z1_due_componenti,
        )
    )
    rig1_due_componenti = esegui_vm(vm, programma_rig1_due_componenti)
    documento_due_componenti = oracolo_rig1.decodifica_ri_binaria(
        rig1_due_componenti
    )
    if (
        len(rig1_due_componenti) != 1001
        or hashlib.sha256(rig1_due_componenti).hexdigest()
        != "9fd2425c915ae3157679fe95c36eb82d8ccb6ec65d67bb3d2ff0b5823d8346dd"
        or oracolo_rig1.esegui_ri(
            documento_due_componenti, "principale", ()
        ) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_due_componenti)
        != rig1_due_componenti
    ):
        print("FAIL: due componenti della fase non canoniche in RIG1", file=sys.stderr)
        return 1
    programma_backend_due_componenti = (
        build / "talec-backend-fase-due-componenti.seedbc"
    )
    programma_backend_due_componenti.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False,
            verbose=False,
            input_rig1=rig1_due_componenti,
        )
    )
    talo_due_componenti = esegui_vm(vm, programma_backend_due_componenti)
    if (
        len(talo_due_componenti) != 1635
        or hashlib.sha256(talo_due_componenti).hexdigest()
        != "68caf96cee006062b5316447bb2999a1fd00096b96ab4c37453bb1d951b905e8"
    ):
        print("FAIL: TALO delle due componenti non riproducibile", file=sys.stderr)
        return 1
    eseguibile_due_componenti = build / "talec-fase-due-componenti"
    ri_due_componenti = build / "talec-fase-due-componenti.rig1"
    eseguibile_due_componenti.unlink(missing_ok=True)
    ri_due_componenti.unlink(missing_ok=True)
    comando_due_componenti = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_FASE_DUE_COMPONENTI),
            "-o",
            str(eseguibile_due_componenti),
            "--conserva-ri",
            str(ri_due_componenti),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_due_componenti.returncode != 0
        or not ri_due_componenti.is_file()
        or ri_due_componenti.read_bytes() != rig1_due_componenti
        or subprocess.run(
            [str(eseguibile_due_componenti)], check=False
        ).returncode != 42
    ):
        print(
            comando_due_componenti.stderr
            or "FAIL: percorso pubblico delle due componenti della fase",
            file=sys.stderr,
        )
        return 1
    for etichetta, sorgente_ostile in (
        (
            "indici-invertiti",
            sorgente_due_componenti.replace(
                b"elemento(ingressoFase, 0, 0).\nsia baseTipi: Intero = elemento(ingressoFase, 1, 0)",
                b"elemento(ingressoFase, 1, 0).\nsia baseTipi: Intero = elemento(ingressoFase, 0, 0)",
                1,
            ),
        ),
        (
            "ripiego-seconda-componente",
            sorgente_due_componenti.replace(
                b"combina(esitoSintassi, esitoTipi, baseSintassi)",
                b"combina(esitoSintassi, esitoTipi, baseTipi)",
                1,
            ),
        ),
    ):
        programma_ostile = build / f"talec-due-componenti-ostile-{etichetta}.seedbc"
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False,
                verbose=False,
                input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or b"TALE-E-TALEC-SINTASSI-FUNZIONE-001"
            not in diagnostica_ostile
        ):
            print(f"FAIL: due componenti ostili {etichetta}", file=sys.stderr)
            return 1

    sorgente_esito_diagnostico = (
        SORGENTE_OSSERVAZIONI_FASE_ESITO_DIAGNOSTICO.read_bytes()
    )
    programma_esito_diagnostico = (
        build / "talec-parte-anteriore-fase-esito-diagnostico.seedbc"
    )
    programma_esito_diagnostico.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False,
            verbose=False,
            input_source=sorgente_esito_diagnostico,
        )
    )
    t0z1_esito_diagnostico = esegui_vm(vm, programma_esito_diagnostico)
    esito_diagnostico_atteso = bytes(riferimento.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_esito_diagnostico), len(sorgente_esito_diagnostico)],
    ))
    if (
        t0z1_esito_diagnostico != esito_diagnostico_atteso[12:]
        or len(t0z1_esito_diagnostico) != 953
        or hashlib.sha256(t0z1_esito_diagnostico).hexdigest()
        != "e178a8d8e520c34ee11ce9c238e27e0a3f7c33ff472de4c1600978b90406bc38"
    ):
        print("FAIL: esito diagnostico non conservato nel T0Z1", file=sys.stderr)
        return 1
    programma_rig1_esito_diagnostico = (
        build / "talec-rig1-fase-esito-diagnostico.seedbc"
    )
    programma_rig1_esito_diagnostico.write_bytes(
        emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            input_t0z=t0z1_esito_diagnostico,
        )
    )
    rig1_esito_diagnostico = esegui_vm(vm, programma_rig1_esito_diagnostico)
    documento_esito_diagnostico = oracolo_rig1.decodifica_ri_binaria(
        rig1_esito_diagnostico
    )
    if (
        len(rig1_esito_diagnostico) != 1136
        or hashlib.sha256(rig1_esito_diagnostico).hexdigest()
        != "03998f6d82d6463d7a91f074271b1d359e9449813b813c02b494800269711e52"
        or oracolo_rig1.esegui_ri(
            documento_esito_diagnostico, "principale", ()
        ) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_esito_diagnostico)
        != rig1_esito_diagnostico
    ):
        print("FAIL: esito diagnostico non canonico in RIG1", file=sys.stderr)
        return 1
    programma_backend_esito_diagnostico = (
        build / "talec-backend-fase-esito-diagnostico.seedbc"
    )
    programma_backend_esito_diagnostico.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False,
            verbose=False,
            input_rig1=rig1_esito_diagnostico,
        )
    )
    talo_esito_diagnostico = esegui_vm(
        vm, programma_backend_esito_diagnostico
    )
    if (
        len(talo_esito_diagnostico) != 1748
        or hashlib.sha256(talo_esito_diagnostico).hexdigest()
        != "2631fc602cb299b1e56fb7d4b3969723a58c4ef222e67af0ca9f66c42aa61785"
    ):
        print("FAIL: TALO dell'esito diagnostico non riproducibile", file=sys.stderr)
        return 1
    eseguibile_esito_diagnostico = build / "talec-fase-esito-diagnostico"
    ri_esito_diagnostico = build / "talec-fase-esito-diagnostico.rig1"
    eseguibile_esito_diagnostico.unlink(missing_ok=True)
    ri_esito_diagnostico.unlink(missing_ok=True)
    comando_esito_diagnostico = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_FASE_ESITO_DIAGNOSTICO),
            "-o",
            str(eseguibile_esito_diagnostico),
            "--conserva-ri",
            str(ri_esito_diagnostico),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_esito_diagnostico.returncode != 0
        or not ri_esito_diagnostico.is_file()
        or ri_esito_diagnostico.read_bytes() != rig1_esito_diagnostico
        or subprocess.run(
            [str(eseguibile_esito_diagnostico)], check=False
        ).returncode != 42
    ):
        print(
            comando_esito_diagnostico.stderr
            or "FAIL: percorso pubblico dell'esito diagnostico",
            file=sys.stderr,
        )
        return 1
    for etichetta, sorgente_ostile in (
        (
            "rami-invertiti",
            sorgente_esito_diagnostico.replace(
                b"allora esitoSintassi altrimenti esitoTipi",
                b"allora esitoTipi altrimenti esitoSintassi",
                1,
            ),
        ),
        (
            "ripiego-non-zero",
            sorgente_esito_diagnostico.replace(
                b"coordinaDiagnostica(preparaFase(elemento(sequenza(1, 2), 0, 0))), 0",
                b"coordinaDiagnostica(preparaFase(elemento(sequenza(1, 2), 0, 0))), 1",
                1,
            ),
        ),
    ):
        programma_ostile = (
            build / f"talec-esito-diagnostico-ostile-{etichetta}.seedbc"
        )
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False,
                verbose=False,
                input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or b"TALE-E-TALEC-SINTASSI-FUNZIONE-001"
            not in diagnostica_ostile
        ):
            print(f"FAIL: esito diagnostico ostile {etichetta}", file=sys.stderr)
            return 1

    sorgente_totalizzatore = (
        SORGENTE_OSSERVAZIONI_FASE_TOTALIZZATORE_DISTINTO.read_bytes()
    )
    programma_totalizzatore = (
        build / "talec-parte-anteriore-fase-totalizzatore-distinto.seedbc"
    )
    programma_totalizzatore.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False,
            verbose=False,
            input_source=sorgente_totalizzatore,
        )
    )
    t0z1_totalizzatore = esegui_vm(vm, programma_totalizzatore)
    totalizzatore_atteso = bytes(riferimento.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_totalizzatore), len(sorgente_totalizzatore)],
    ))
    if (
        t0z1_totalizzatore != totalizzatore_atteso[12:]
        or len(t0z1_totalizzatore) != 976
        or hashlib.sha256(t0z1_totalizzatore).hexdigest()
        != "63253050f78e06a303b231fb54935c196fcb331b8d96713f4be14935cdaf6710"
    ):
        print("FAIL: totalizzazione distinta non conservata nel T0Z1", file=sys.stderr)
        return 1
    programma_rig1_totalizzatore = (
        build / "talec-rig1-fase-totalizzatore-distinto.seedbc"
    )
    programma_rig1_totalizzatore.write_bytes(
        emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            input_t0z=t0z1_totalizzatore,
        )
    )
    rig1_totalizzatore = esegui_vm(vm, programma_rig1_totalizzatore)
    documento_totalizzatore = oracolo_rig1.decodifica_ri_binaria(
        rig1_totalizzatore
    )
    if (
        len(rig1_totalizzatore) != 1110
        or hashlib.sha256(rig1_totalizzatore).hexdigest()
        != "c3f6f16b74b25f8f7cf074ab0864082f8bf0d55ccc8412c5390da9ffdf02258e"
        or oracolo_rig1.esegui_ri(
            documento_totalizzatore, "principale", ()
        ) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_totalizzatore)
        != rig1_totalizzatore
    ):
        print("FAIL: totalizzazione distinta non canonica in RIG1", file=sys.stderr)
        return 1
    programma_backend_totalizzatore = (
        build / "talec-backend-fase-totalizzatore-distinto.seedbc"
    )
    programma_backend_totalizzatore.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False,
            verbose=False,
            input_rig1=rig1_totalizzatore,
        )
    )
    talo_totalizzatore = esegui_vm(vm, programma_backend_totalizzatore)
    if (
        len(talo_totalizzatore) != 1756
        or hashlib.sha256(talo_totalizzatore).hexdigest()
        != "b50fa2c8e402d224a36ca0e2bc4fe29b45aab7d759e1753fcf6c6aca1f267e48"
    ):
        print("FAIL: TALO della totalizzazione distinta non riproducibile", file=sys.stderr)
        return 1
    eseguibile_totalizzatore = build / "talec-fase-totalizzatore-distinto"
    ri_totalizzatore = build / "talec-fase-totalizzatore-distinto.rig1"
    eseguibile_totalizzatore.unlink(missing_ok=True)
    ri_totalizzatore.unlink(missing_ok=True)
    comando_totalizzatore = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_FASE_TOTALIZZATORE_DISTINTO),
            "-o",
            str(eseguibile_totalizzatore),
            "--conserva-ri",
            str(ri_totalizzatore),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_totalizzatore.returncode != 0
        or not ri_totalizzatore.is_file()
        or ri_totalizzatore.read_bytes() != rig1_totalizzatore
        or subprocess.run(
            [str(eseguibile_totalizzatore)], check=False
        ).returncode != 42
    ):
        print(
            comando_totalizzatore.stderr
            or "FAIL: percorso pubblico della totalizzazione distinta",
            file=sys.stderr,
        )
        return 1
    for etichetta, sorgente_ostile in (
        (
            "esito-neutro-successo",
            sorgente_totalizzatore.replace(
                b"errore(0), 0", b"successo(0), 0", 1
            ),
        ),
        (
            "ripiego-finale-non-zero",
            sorgente_totalizzatore.replace(
                b"errore(0), 0", b"errore(0), 1", 1
            ),
        ),
    ):
        programma_ostile = (
            build / f"talec-totalizzatore-distinto-ostile-{etichetta}.seedbc"
        )
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False,
                verbose=False,
                input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or b"TALE-E-TALEC-SINTASSI-FUNZIONE-001"
            not in diagnostica_ostile
        ):
            print(
                f"FAIL: totalizzazione distinta ostile {etichetta}",
                file=sys.stderr,
            )
            return 1

    sorgente_carico_diagnostico = (
        SORGENTE_OSSERVAZIONI_FASE_CARICO_DIAGNOSTICO_CALCOLATO.read_bytes()
    )
    programma_carico_diagnostico = (
        build / "talec-parte-anteriore-fase-carico-diagnostico.seedbc"
    )
    programma_carico_diagnostico.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False,
            verbose=False,
            input_source=sorgente_carico_diagnostico,
        )
    )
    t0z1_carico_diagnostico = esegui_vm(vm, programma_carico_diagnostico)
    carico_diagnostico_atteso = bytes(riferimento.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_carico_diagnostico), len(sorgente_carico_diagnostico)],
    ))
    if (
        t0z1_carico_diagnostico != carico_diagnostico_atteso[12:]
        or len(t0z1_carico_diagnostico) != 988
        or hashlib.sha256(t0z1_carico_diagnostico).hexdigest()
        != "f35d3fa8688252eee8aed36b2426c98f44317df0f8d057d7e889718b97656913"
    ):
        print("FAIL: carico diagnostico calcolato non conservato nel T0Z1", file=sys.stderr)
        return 1
    programma_rig1_carico_diagnostico = (
        build / "talec-rig1-fase-carico-diagnostico.seedbc"
    )
    programma_rig1_carico_diagnostico.write_bytes(
        emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            input_t0z=t0z1_carico_diagnostico,
        )
    )
    rig1_carico_diagnostico = esegui_vm(vm, programma_rig1_carico_diagnostico)
    documento_carico_diagnostico = oracolo_rig1.decodifica_ri_binaria(
        rig1_carico_diagnostico
    )
    if (
        len(rig1_carico_diagnostico) != 1119
        or hashlib.sha256(rig1_carico_diagnostico).hexdigest()
        != "35360ecc621ddc5f61465dd55128b183ed62c9b231af7c281c2d8e60c30f11b6"
        or oracolo_rig1.esegui_ri(
            documento_carico_diagnostico, "principale", ()
        ) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_carico_diagnostico)
        != rig1_carico_diagnostico
    ):
        print("FAIL: carico diagnostico calcolato non canonico in RIG1", file=sys.stderr)
        return 1
    programma_backend_carico_diagnostico = (
        build / "talec-backend-fase-carico-diagnostico.seedbc"
    )
    programma_backend_carico_diagnostico.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False,
            verbose=False,
            input_rig1=rig1_carico_diagnostico,
        )
    )
    talo_carico_diagnostico = esegui_vm(vm, programma_backend_carico_diagnostico)
    if (
        len(talo_carico_diagnostico) != 1764
        or hashlib.sha256(talo_carico_diagnostico).hexdigest()
        != "9201d4f48e808025bf4fb0c93021e33f3950fb2ede219fdac9f832dfce74850a"
    ):
        print("FAIL: TALO del carico diagnostico calcolato non riproducibile", file=sys.stderr)
        return 1
    eseguibile_carico_diagnostico = build / "talec-fase-carico-diagnostico"
    ri_carico_diagnostico = build / "talec-fase-carico-diagnostico.rig1"
    eseguibile_carico_diagnostico.unlink(missing_ok=True)
    ri_carico_diagnostico.unlink(missing_ok=True)
    comando_carico_diagnostico = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_FASE_CARICO_DIAGNOSTICO_CALCOLATO),
            "-o",
            str(eseguibile_carico_diagnostico),
            "--conserva-ri",
            str(ri_carico_diagnostico),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_carico_diagnostico.returncode != 0
        or not ri_carico_diagnostico.is_file()
        or ri_carico_diagnostico.read_bytes() != rig1_carico_diagnostico
        or subprocess.run(
            [str(eseguibile_carico_diagnostico)], check=False
        ).returncode != 42
    ):
        print(
            comando_carico_diagnostico.stderr
            or "FAIL: percorso pubblico del carico diagnostico calcolato",
            file=sys.stderr,
        )
        return 1
    for etichetta, sorgente_ostile in (
        (
            "variante-successo",
            sorgente_carico_diagnostico.replace(
                b"errore(sondaSintassi(1))", b"successo(sondaSintassi(1))", 1
            ),
        ),
        (
            "osservatore-diverso",
            sorgente_carico_diagnostico.replace(
                b"errore(sondaSintassi(1))", b"errore(sondaTipi(1))", 1
            ),
        ),
    ):
        programma_ostile = (
            build / f"talec-carico-diagnostico-ostile-{etichetta}.seedbc"
        )
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False,
                verbose=False,
                input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or b"TALE-E-TALEC-SINTASSI-FUNZIONE-001"
            not in diagnostica_ostile
        ):
            print(
                f"FAIL: carico diagnostico calcolato ostile {etichetta}",
                file=sys.stderr,
            )
            return 1

    sorgente_ripiego_finale = (
        SORGENTE_OSSERVAZIONI_FASE_RIPIEGO_FINALE_CALCOLATO.read_bytes()
    )
    programma_ripiego_finale = (
        build / "talec-parte-anteriore-fase-ripiego-finale.seedbc"
    )
    programma_ripiego_finale.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False,
            verbose=False,
            input_source=sorgente_ripiego_finale,
        )
    )
    t0z1_ripiego_finale = esegui_vm(vm, programma_ripiego_finale)
    ripiego_finale_atteso = bytes(riferimento.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_ripiego_finale), len(sorgente_ripiego_finale)],
    ))
    if (
        t0z1_ripiego_finale != ripiego_finale_atteso[12:]
        or len(t0z1_ripiego_finale) != 1000
        or hashlib.sha256(t0z1_ripiego_finale).hexdigest()
        != "642bfac9d3af4717496ec975279158bdb192523513272fd1011db8c419994f67"
    ):
        print("FAIL: ripiego finale calcolato non conservato nel T0Z1", file=sys.stderr)
        return 1
    programma_rig1_ripiego_finale = (
        build / "talec-rig1-fase-ripiego-finale.seedbc"
    )
    programma_rig1_ripiego_finale.write_bytes(
        emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            input_t0z=t0z1_ripiego_finale,
        )
    )
    rig1_ripiego_finale = esegui_vm(vm, programma_rig1_ripiego_finale)
    documento_ripiego_finale = oracolo_rig1.decodifica_ri_binaria(
        rig1_ripiego_finale
    )
    if (
        len(rig1_ripiego_finale) != 1122
        or hashlib.sha256(rig1_ripiego_finale).hexdigest()
        != "dbba76798741e5c9bbdf105081e21a8345eda859ad8bc25ee323baf1736120c7"
        or oracolo_rig1.esegui_ri(
            documento_ripiego_finale, "principale", ()
        ) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_ripiego_finale)
        != rig1_ripiego_finale
    ):
        print("FAIL: ripiego finale calcolato non canonico in RIG1", file=sys.stderr)
        return 1
    programma_backend_ripiego_finale = (
        build / "talec-backend-fase-ripiego-finale.seedbc"
    )
    programma_backend_ripiego_finale.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False,
            verbose=False,
            input_rig1=rig1_ripiego_finale,
        )
    )
    talo_ripiego_finale = esegui_vm(vm, programma_backend_ripiego_finale)
    if (
        len(talo_ripiego_finale) != 1772
        or hashlib.sha256(talo_ripiego_finale).hexdigest()
        != "ade768bb3b2221abcca6724c936a796173cceeaa9b25c243988185c7eecd9ed9"
    ):
        print("FAIL: TALO del ripiego finale calcolato non riproducibile", file=sys.stderr)
        return 1
    eseguibile_ripiego_finale = build / "talec-fase-ripiego-finale"
    ri_ripiego_finale = build / "talec-fase-ripiego-finale.rig1"
    eseguibile_ripiego_finale.unlink(missing_ok=True)
    ri_ripiego_finale.unlink(missing_ok=True)
    comando_ripiego_finale = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_FASE_RIPIEGO_FINALE_CALCOLATO),
            "-o",
            str(eseguibile_ripiego_finale),
            "--conserva-ri",
            str(ri_ripiego_finale),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_ripiego_finale.returncode != 0
        or not ri_ripiego_finale.is_file()
        or ri_ripiego_finale.read_bytes() != rig1_ripiego_finale
        or subprocess.run(
            [str(eseguibile_ripiego_finale)], check=False
        ).returncode != 42
    ):
        print(
            comando_ripiego_finale.stderr
            or "FAIL: percorso pubblico del ripiego finale calcolato",
            file=sys.stderr,
        )
        return 1
    for etichetta, sorgente_ostile in (
        (
            "osservatore-diverso",
            sorgente_ripiego_finale.replace(
                b"sondaTipi(1)).", b"sondaSintassi(1)).", 1
            ),
        ),
        (
            "argomento-zero",
            sorgente_ripiego_finale.replace(
                b"sondaTipi(1)).", b"sondaTipi(0)).", 1
            ),
        ),
    ):
        programma_ostile = (
            build / f"talec-ripiego-finale-ostile-{etichetta}.seedbc"
        )
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False,
                verbose=False,
                input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or b"TALE-E-TALEC-SINTASSI-FUNZIONE-001"
            not in diagnostica_ostile
        ):
            print(
                f"FAIL: ripiego finale calcolato ostile {etichetta}",
                file=sys.stderr,
            )
            return 1

    sorgente_legami = SORGENTE_OSSERVAZIONI_LEGAMI_LOCALI.read_bytes()
    programma_legami = build / "talec-parte-anteriore-osservazioni-legami.seedbc"
    programma_legami.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False, verbose=False, input_source=sorgente_legami,
        )
    )
    t0z1_legami = esegui_vm(vm, programma_legami)
    esito_legami_atteso = bytes(
        riferimento.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_legami), len(sorgente_legami)],
        )
    )
    if t0z1_legami != esito_legami_atteso[12:] or len(t0z1_legami) != 599:
        print("FAIL: legami locali degli osservatori non riprodotti in T0Z1", file=sys.stderr)
        return 1
    programma_rig1_legami = build / "talec-rig1-osservazioni-legami.seedbc"
    programma_rig1_legami.write_bytes(
        emettitore.emit_talec_rig1(
            write=False, verbose=False, input_t0z=t0z1_legami,
        )
    )
    rig1_legami = esegui_vm(vm, programma_rig1_legami)
    rig1_legami_attesa = bytes(
        riferimento.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(t0z1_legami), len(t0z1_legami)],
        )
    )
    if rig1_legami != rig1_legami_attesa or len(rig1_legami) != 812:
        print("FAIL: legami locali degli osservatori non riprodotti in RIG1", file=sys.stderr)
        return 1
    eseguibile_legami = build / "talec-osservazioni-legami"
    ri_legami = build / "talec-osservazioni-legami.rig1"
    eseguibile_legami.unlink(missing_ok=True)
    ri_legami.unlink(missing_ok=True)
    comando_legami = subprocess.run(
        [
            sys.executable, str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_LEGAMI_LOCALI),
            "-o", str(eseguibile_legami), "--conserva-ri", str(ri_legami),
        ],
        cwd=ROOT, capture_output=True, text=True,
    )
    if (
        comando_legami.returncode != 0
        or not ri_legami.is_file()
        or ri_legami.read_bytes() != rig1_legami
        or subprocess.run([str(eseguibile_legami)], check=False).returncode != 42
    ):
        print(comando_legami.stderr or "FAIL: percorso pubblico dei legami osservatore", file=sys.stderr)
        return 1
    for etichetta, sorgente_ostile, codice_ostile in (
        (
            "inutilizzato",
            sorgente_legami.replace(
                b"restituisce base pi\xc3\xb9 base pi\xc3\xb9 1.",
                b"restituisce 1 pi\xc3\xb9 2.",
                1,
            ),
            "TALE-E-TALEC-SINTASSI-FUNZIONE-001",
        ),
        (
            "autoinizializzato",
            sorgente_legami.replace(b"= 1 pi\xc3\xb9 2.", b"= base pi\xc3\xb9 2.", 1),
            "TALE-E-TALEC-SINTASSI-FUNZIONE-001",
        ),
        (
            "secondo",
            sorgente_legami.replace(
                b"restituisce base pi\xc3\xb9 base pi\xc3\xb9 1.",
                b"sia extra: Intero = 1.\nrestituisce base pi\xc3\xb9 base pi\xc3\xb9 1.",
                1,
            ),
            "TALE-E-TALEC-SINTASSI-FUNZIONE-001",
        ),
        (
            "fuori-ambito",
            sorgente_legami.replace(b"restituisce scarto.", b"restituisce base.", 1),
            "TALE-E-TALEC-SINTASSI-FUNZIONE-001",
        ),
        (
            "tipo",
            sorgente_legami.replace(b"sia base: Intero", b"sia base: RisultatoIntero", 1),
            "TALE-E-TALEC-SINTASSI-FUNZIONE-001",
        ),
    ):
        programma_ostile = build / f"talec-osservazioni-legami-{etichetta}.seedbc"
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False, verbose=False, input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or codice_ostile.encode("ascii") not in diagnostica_ostile
        ):
            print(f"FAIL: legame osservatore ostile {etichetta}", file=sys.stderr)
            return 1

    sorgente_due_legami = SORGENTE_OSSERVAZIONI_DUE_LEGAMI.read_bytes()
    programma_due_legami = build / "talec-parte-anteriore-osservazioni-due-legami.seedbc"
    programma_due_legami.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False, verbose=False, input_source=sorgente_due_legami,
        )
    )
    t0z1_due_legami = esegui_vm(vm, programma_due_legami)
    esito_due_legami_atteso = bytes(
        riferimento.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_due_legami), len(sorgente_due_legami)],
        )
    )
    if (
        t0z1_due_legami != esito_due_legami_atteso[12:]
        or len(t0z1_due_legami) != 647
        or hashlib.sha256(t0z1_due_legami).hexdigest()
        != "bd90ae1793bd41905606a575fa6e7cb8a62905260c1ebfc598a9588f8ae945e5"
    ):
        print("FAIL: due legami dipendenti non riprodotti in T0Z1", file=sys.stderr)
        return 1
    programma_rig1_due_legami = build / "talec-rig1-osservazioni-due-legami.seedbc"
    programma_rig1_due_legami.write_bytes(
        emettitore.emit_talec_rig1(
            write=False, verbose=False, input_t0z=t0z1_due_legami,
        )
    )
    rig1_due_legami = esegui_vm(vm, programma_rig1_due_legami)
    rig1_due_legami_attesa = bytes(
        riferimento.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(t0z1_due_legami), len(t0z1_due_legami)],
        )
    )
    documento_due_legami = oracolo_rig1.decodifica_ri_binaria(rig1_due_legami)
    istruzioni_sintassi_due_legami = documento_due_legami["procedure"][0]["blocchi"][0]["istruzioni"]
    istruzioni_tipi_due_legami = documento_due_legami["procedure"][1]["blocchi"][0]["istruzioni"]
    if (
        rig1_due_legami != rig1_due_legami_attesa
        or len(rig1_due_legami) != 826
        or hashlib.sha256(rig1_due_legami).hexdigest()
        != "f14e2c3b3886c1bc6a5efd8e46ae69f080be7c22b20672cfbd98f20b02f4b70c"
        or [i["operazione"] for i in istruzioni_sintassi_due_legami]
        != ["costante", "costante", "somma", "somma", "costante", "somma", "restituisci"]
        or istruzioni_sintassi_due_legami[3].get("operandi") != ["%2", "%2"]
        or istruzioni_sintassi_due_legami[5].get("operandi") != ["%3", "%4"]
        or [i["operazione"] for i in istruzioni_tipi_due_legami]
        != ["costante", "costante", "sottrai", "costante", "moltiplica", "restituisci"]
        or istruzioni_tipi_due_legami[4].get("operandi") != ["%2", "%3"]
        or oracolo_rig1.esegui_ri(documento_due_legami, "principale", ()) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_due_legami) != rig1_due_legami
    ):
        print("FAIL: ordine, dipendenza o semantica RIG1 dei due legami", file=sys.stderr)
        return 1
    eseguibile_due_legami = build / "talec-osservazioni-due-legami"
    ri_due_legami = build / "talec-osservazioni-due-legami.rig1"
    eseguibile_due_legami.unlink(missing_ok=True)
    ri_due_legami.unlink(missing_ok=True)
    comando_due_legami = subprocess.run(
        [
            sys.executable, str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_DUE_LEGAMI),
            "-o", str(eseguibile_due_legami), "--conserva-ri", str(ri_due_legami),
        ],
        cwd=ROOT, capture_output=True, text=True,
    )
    if (
        comando_due_legami.returncode != 0
        or not ri_due_legami.is_file()
        or ri_due_legami.read_bytes() != rig1_due_legami
        or subprocess.run([str(eseguibile_due_legami)], check=False).returncode != 42
    ):
        print(comando_due_legami.stderr or "FAIL: percorso pubblico dei due legami osservatore", file=sys.stderr)
        return 1
    for etichetta, sorgente_ostile, codice_ostile in (
        (
            "indipendente",
            sorgente_due_legami.replace(
                b"sia doppio: Intero = base pi\xc3\xb9 base.",
                b"sia doppio: Intero = 1 pi\xc3\xb9 1.",
                1,
            ),
            b"TALE-E-TALEC-SINTASSI-FUNZIONE-001",
        ),
        (
            "autoinizializzato",
            sorgente_due_legami.replace(
                b"sia doppio: Intero = base pi\xc3\xb9 base.",
                b"sia doppio: Intero = doppio pi\xc3\xb9 base.",
                1,
            ),
            b"TALE-E-TALEC-SINTASSI-FUNZIONE-001",
        ),
        (
            "duplicato",
            sorgente_due_legami.replace(b"sia doppio: Intero", b"sia base: Intero", 1),
            b"TALE-E-TALEC-NOME-002",
        ),
        (
            "ultimo-inutilizzato",
            sorgente_due_legami.replace(
                b"restituisce doppio pi\xc3\xb9 1.",
                b"restituisce base pi\xc3\xb9 1.",
                1,
            ),
            b"TALE-E-TALEC-SINTASSI-FUNZIONE-001",
        ),
        (
            "terzo",
            sorgente_due_legami.replace(
                b"restituisce doppio pi\xc3\xb9 1.",
                b"sia terzo: Intero = doppio.\nrestituisce doppio pi\xc3\xb9 1.",
                1,
            ),
            b"TALE-E-TALEC-SINTASSI-FUNZIONE-001",
        ),
        (
            "riferimento-in-avanti",
            sorgente_due_legami.replace(
                b"sia base: Intero = 1 pi\xc3\xb9 2.",
                b"sia base: Intero = doppio pi\xc3\xb9 2.",
                1,
            ),
            b"TALE-E-TALEC-SINTASSI-FUNZIONE-001",
        ),
    ):
        programma_ostile = build / f"talec-osservazioni-due-legami-{etichetta}.seedbc"
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False, verbose=False, input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or codice_ostile not in diagnostica_ostile
        ):
            print(f"FAIL: due legami osservatore ostili {etichetta}", file=sys.stderr)
            return 1

    sorgente_parametrico = SORGENTE_OSSERVAZIONI_PARAMETRICHE.read_bytes()
    programma_parametrico = build / "talec-parte-anteriore-osservazioni-parametriche.seedbc"
    programma_parametrico.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False, verbose=False, input_source=sorgente_parametrico,
        )
    )
    t0z1_parametrico = esegui_vm(vm, programma_parametrico)
    esito_parametrico_atteso = bytes(
        riferimento.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_parametrico), len(sorgente_parametrico)],
        )
    )
    if (
        t0z1_parametrico != esito_parametrico_atteso[12:]
        or len(t0z1_parametrico) != 679
        or hashlib.sha256(t0z1_parametrico).hexdigest()
        != "683414f6a09a07db350bf505c02eb1b41d0ea2f7e9d903d46aa9ee155be7eafd"
    ):
        print("FAIL: osservatori parametrici non riprodotti in T0Z1", file=sys.stderr)
        return 1
    programma_rig1_parametrico = build / "talec-rig1-osservazioni-parametriche.seedbc"
    programma_rig1_parametrico.write_bytes(
        emettitore.emit_talec_rig1(
            write=False, verbose=False, input_t0z=t0z1_parametrico,
        )
    )
    rig1_parametrico = esegui_vm(vm, programma_rig1_parametrico)
    rig1_parametrico_attesa = bytes(
        riferimento.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(t0z1_parametrico), len(t0z1_parametrico)],
        )
    )
    documento_parametrico = oracolo_rig1.decodifica_ri_binaria(rig1_parametrico)
    istruzioni_sintassi_parametriche = documento_parametrico["procedure"][0]["blocchi"][0]["istruzioni"]
    istruzioni_tipi_parametriche = documento_parametrico["procedure"][1]["blocchi"][0]["istruzioni"]
    if (
        rig1_parametrico != rig1_parametrico_attesa
        or len(rig1_parametrico) != 836
        or hashlib.sha256(rig1_parametrico).hexdigest()
        != "4bdc1edb9609c9d84cca2c445d6e56240c9974b894a771542aaf60dd15a7d064"
        or [i["operazione"] for i in istruzioni_sintassi_parametriche]
        != ["parametro", "costante", "somma", "somma", "costante", "somma", "restituisci"]
        or istruzioni_sintassi_parametriche[0].get("indice") != 0
        or istruzioni_sintassi_parametriche[3].get("operandi") != ["%2", "%2"]
        or [i["operazione"] for i in istruzioni_tipi_parametriche]
        != ["parametro", "costante", "moltiplica", "costante", "moltiplica", "restituisci"]
        or istruzioni_tipi_parametriche[0].get("indice") != 0
        or oracolo_rig1.esegui_ri(documento_parametrico, "principale", ()) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_parametrico) != rig1_parametrico
    ):
        print("FAIL: parametro, locali o semantica RIG1 degli osservatori", file=sys.stderr)
        return 1
    eseguibile_parametrico = build / "talec-osservazioni-parametriche"
    ri_parametrico = build / "talec-osservazioni-parametriche.rig1"
    eseguibile_parametrico.unlink(missing_ok=True)
    ri_parametrico.unlink(missing_ok=True)
    comando_parametrico = subprocess.run(
        [
            sys.executable, str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_PARAMETRICHE),
            "-o", str(eseguibile_parametrico), "--conserva-ri", str(ri_parametrico),
        ],
        cwd=ROOT, capture_output=True, text=True,
    )
    if (
        comando_parametrico.returncode != 0
        or not ri_parametrico.is_file()
        or ri_parametrico.read_bytes() != rig1_parametrico
        or subprocess.run([str(eseguibile_parametrico)], check=False).returncode != 42
    ):
        print(comando_parametrico.stderr or "FAIL: percorso pubblico osservatori parametrici", file=sys.stderr)
        return 1
    for etichetta, sorgente_ostile, codice_ostile in (
        (
            "tipo-parametro",
            sorgente_parametrico.replace(b"seme: Intero", b"seme: Logico", 1),
            b"TALE-E-TALEC-TIPO-LOCALE-001",
        ),
        (
            "argomento-omesso",
            sorgente_parametrico.replace(b"sondaSintassi(1)", b"sondaSintassi()", 1),
            b"TALE-E-TALEC-SINTASSI-FUNZIONE-001",
        ),
        (
            "parametro-inutilizzato",
            sorgente_parametrico.replace(b"seme pi\xc3\xb9 2", b"1 pi\xc3\xb9 2", 1),
            b"TALE-E-TALEC-SINTASSI-FUNZIONE-001",
        ),
        (
            "parametro-duplicato",
            sorgente_parametrico.replace(b"sia base: Intero", b"sia seme: Intero", 1),
            b"TALE-E-TALEC-NOME-002",
        ),
    ):
        programma_ostile = build / f"talec-osservazioni-parametriche-{etichetta}.seedbc"
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False, verbose=False, input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or codice_ostile not in diagnostica_ostile
        ):
            print(f"FAIL: osservatore parametrico ostile {etichetta}", file=sys.stderr)
            return 1

    sorgente_misure = SORGENTE_OSSERVAZIONI_MISURE_CALCOLATE.read_bytes()
    programma_misure = build / "talec-parte-anteriore-osservazioni-misure.seedbc"
    programma_misure.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False, verbose=False, input_source=sorgente_misure,
        )
    )
    t0z1_misure = esegui_vm(vm, programma_misure)
    esito_misure_atteso = bytes(
        riferimento.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_misure), len(sorgente_misure)],
        )
    )
    sorgente_misura_letterale = sorgente_misure.replace(b"4 meno 2", b"2", 1)
    esito_misura_letterale = bytes(
        riferimento.call(
            "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
            [list(sorgente_misura_letterale), len(sorgente_misura_letterale)],
        )
    )
    if (
        t0z1_misure != esito_misure_atteso[12:]
        or t0z1_misure != esito_misura_letterale[12:]
        or len(t0z1_misure) != 679
        or hashlib.sha256(t0z1_misure).hexdigest()
        != "751819cc1681db68a9c9d0d6767ea45cb543b266d28db5b7c363622ac3f55de2"
    ):
        print("FAIL: misura calcolata non piegata nel T0Z1 canonico", file=sys.stderr)
        return 1
    for etichetta, misura_equivalente in (
        ("somma", b"1 pi\xc3\xb9 1"),
        ("prodotto", b"1 per 2"),
    ):
        sorgente_equivalente = sorgente_misure.replace(
            b"4 meno 2", misura_equivalente, 1
        )
        programma_equivalente = build / (
            f"talec-parte-anteriore-osservazioni-misure-{etichetta}.seedbc"
        )
        programma_equivalente.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False,
                verbose=False,
                input_source=sorgente_equivalente,
            )
        )
        if esegui_vm(vm, programma_equivalente) != t0z1_misure:
            print(
                f"FAIL: misura equivalente {etichetta} non canonica",
                file=sys.stderr,
            )
            return 1
    programma_rig1_misure = build / "talec-rig1-osservazioni-misure.seedbc"
    programma_rig1_misure.write_bytes(
        emettitore.emit_talec_rig1(
            write=False, verbose=False, input_t0z=t0z1_misure,
        )
    )
    rig1_misure = esegui_vm(vm, programma_rig1_misure)
    rig1_misure_attesa = bytes(
        riferimento.call(
            "TalecRIG1ParteAnterioreDaT0Z",
            [list(t0z1_misure), len(t0z1_misure)],
        )
    )
    documento_misure = oracolo_rig1.decodifica_ri_binaria(rig1_misure)
    if (
        rig1_misure != rig1_misure_attesa
        or len(rig1_misure) != 836
        or hashlib.sha256(rig1_misure).hexdigest()
        != "110cd99ce023715c4c4ffc6aca4269d4744ee87ab54564c192f01c9c2eb94773"
        or oracolo_rig1.esegui_ri(documento_misure, "principale", ()) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_misure) != rig1_misure
    ):
        print("FAIL: misura canonica persa nell'abbassamento RIG1", file=sys.stderr)
        return 1
    programma_backend_misure = build / "talec-backend-osservazioni-misure.seedbc"
    programma_backend_misure.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False, verbose=False, input_rig1=rig1_misure,
        )
    )
    talo_misure = esegui_vm(vm, programma_backend_misure)
    if (
        len(talo_misure) != 1340
        or hashlib.sha256(talo_misure).hexdigest()
        != "92fbfb8a7be4caa7aee25451ddcd8fca0edc87cf66ce1b674b6e094bb42e578f"
    ):
        print("FAIL: TALO della misura calcolata non riproducibile", file=sys.stderr)
        return 1
    eseguibile_misure = build / "talec-osservazioni-misure"
    ri_misure = build / "talec-osservazioni-misure.rig1"
    eseguibile_misure.unlink(missing_ok=True)
    ri_misure.unlink(missing_ok=True)
    comando_misure = subprocess.run(
        [
            sys.executable, str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_MISURE_CALCOLATE),
            "-o", str(eseguibile_misure), "--conserva-ri", str(ri_misure),
        ],
        cwd=ROOT, capture_output=True, text=True,
    )
    if (
        comando_misure.returncode != 0
        or not ri_misure.is_file()
        or ri_misure.read_bytes() != rig1_misure
        or subprocess.run([str(eseguibile_misure)], check=False).returncode != 42
    ):
        print(comando_misure.stderr or "FAIL: percorso pubblico misura calcolata", file=sys.stderr)
        return 1
    for etichetta, sorgente_ostile, codice_ostile in (
        (
            "overflow",
            sorgente_misure.replace(b"4 meno 2", b"65535 pi\xc3\xb9 1", 1),
            b"TALE-E-TALEC-SINTASSI-FUNZIONE-001",
        ),
        (
            "underflow",
            sorgente_misure.replace(b"4 meno 2", b"1 meno 2", 1),
            b"TALE-E-TALEC-SINTASSI-FUNZIONE-001",
        ),
        (
            "nome-libero",
            sorgente_misure.replace(b"4 meno 2", b"seme pi\xc3\xb9 1", 1),
            b"TALE-E-TALEC-SINTASSI-FUNZIONE-001",
        ),
    ):
        programma_ostile = build / f"talec-osservazioni-misure-{etichetta}.seedbc"
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False, verbose=False, input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or codice_ostile not in diagnostica_ostile
        ):
            print(f"FAIL: misura osservatore ostile {etichetta}", file=sys.stderr)
            return 1

    sorgente_misura_locale = SORGENTE_OSSERVAZIONI_MISURA_LOCALE.read_bytes()
    programma_misura_locale = build / "talec-parte-anteriore-osservazioni-misura-locale.seedbc"
    programma_misura_locale.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False, verbose=False, input_source=sorgente_misura_locale,
        )
    )
    t0z1_misura_locale = esegui_vm(vm, programma_misura_locale)
    esito_misura_locale_atteso = bytes(riferimento.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_misura_locale), len(sorgente_misura_locale)],
    ))
    if (
        t0z1_misura_locale != esito_misura_locale_atteso[12:]
        or len(t0z1_misura_locale) != 711
        or hashlib.sha256(t0z1_misura_locale).hexdigest()
        != "7e6c11f04a09b7e836df2c62258db168c866f17bb937f032477b3fea8dc64bd9"
    ):
        print("FAIL: misura locale non conservata nel T0Z1 canonico", file=sys.stderr)
        return 1
    programma_rig1_misura_locale = build / "talec-rig1-osservazioni-misura-locale.seedbc"
    programma_rig1_misura_locale.write_bytes(
        emettitore.emit_talec_rig1(
            write=False, verbose=False, input_t0z=t0z1_misura_locale,
        )
    )
    rig1_misura_locale = esegui_vm(vm, programma_rig1_misura_locale)
    rig1_misura_locale_attesa = bytes(riferimento.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z1_misura_locale), len(t0z1_misura_locale)],
    ))
    documento_misura_locale = oracolo_rig1.decodifica_ri_binaria(
        rig1_misura_locale
    )
    if (
        rig1_misura_locale != rig1_misura_locale_attesa
        or len(rig1_misura_locale) != 838
        or hashlib.sha256(rig1_misura_locale).hexdigest()
        != "3fdeb6a4d83583c6caf18beee42bf1b75b620bf6782ebcfc79afecb168991242"
        or oracolo_rig1.esegui_ri(
            documento_misura_locale, "principale", ()
        ) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_misura_locale)
        != rig1_misura_locale
    ):
        print("FAIL: singola valutazione della misura locale persa in RIG1", file=sys.stderr)
        return 1
    programma_backend_misura_locale = build / "talec-backend-osservazioni-misura-locale.seedbc"
    programma_backend_misura_locale.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False, verbose=False, input_rig1=rig1_misura_locale,
        )
    )
    talo_misura_locale = esegui_vm(vm, programma_backend_misura_locale)
    if (
        len(talo_misura_locale) != 1348
        or hashlib.sha256(talo_misura_locale).hexdigest()
        != "7a0e780badedbb585e8e752df84785a90b499e5230a78723961af29f6182edd3"
    ):
        print("FAIL: TALO della misura locale non riproducibile", file=sys.stderr)
        return 1
    eseguibile_misura_locale = build / "talec-osservazioni-misura-locale"
    ri_misura_locale = build / "talec-osservazioni-misura-locale.rig1"
    eseguibile_misura_locale.unlink(missing_ok=True)
    ri_misura_locale.unlink(missing_ok=True)
    comando_misura_locale = subprocess.run(
        [
            sys.executable, str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_MISURA_LOCALE),
            "-o", str(eseguibile_misura_locale),
            "--conserva-ri", str(ri_misura_locale),
        ],
        cwd=ROOT, capture_output=True, text=True,
    )
    if (
        comando_misura_locale.returncode != 0
        or not ri_misura_locale.is_file()
        or ri_misura_locale.read_bytes() != rig1_misura_locale
        or subprocess.run(
            [str(eseguibile_misura_locale)], check=False
        ).returncode != 42
    ):
        print(
            comando_misura_locale.stderr
            or "FAIL: percorso pubblico misura locale",
            file=sys.stderr,
        )
        return 1
    for etichetta, sorgente_ostile in (
        (
            "operatore",
            sorgente_misura_locale.replace(b"1 pi\xc3\xb9 1", b"1 per 1", 1),
        ),
        (
            "argomento-letterale",
            sorgente_misura_locale.replace(
                b"sondaTipi(misura)", b"sondaTipi(2)", 1
            ),
        ),
        (
            "nome-conflittuale",
            sorgente_misura_locale.replace(
                b"sia misura: Intero", b"sia secondo: Intero", 1
            ),
        ),
    ):
        programma_ostile = build / f"talec-osservazioni-misura-locale-{etichetta}.seedbc"
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False, verbose=False, input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or b"TALE-E-TALEC-SINTASSI-FUNZIONE-001"
            not in diagnostica_ostile
        ):
            print(f"FAIL: misura locale ostile {etichetta}", file=sys.stderr)
            return 1

    sorgente_misura_dipendente = SORGENTE_OSSERVAZIONI_MISURA_DIPENDENTE.read_bytes()
    programma_misura_dipendente = (
        build / "talec-parte-anteriore-osservazioni-misura-dipendente.seedbc"
    )
    programma_misura_dipendente.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False, verbose=False, input_source=sorgente_misura_dipendente,
        )
    )
    t0z1_misura_dipendente = esegui_vm(vm, programma_misura_dipendente)
    esito_misura_dipendente_atteso = bytes(riferimento.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_misura_dipendente), len(sorgente_misura_dipendente)],
    ))
    if (
        t0z1_misura_dipendente != esito_misura_dipendente_atteso[12:]
        or len(t0z1_misura_dipendente) != 727
        or hashlib.sha256(t0z1_misura_dipendente).hexdigest()
        != "8c3de43e3aa4b0e1efd5b0f934630295a0e978461c996d09bb78d9f00945bd51"
    ):
        print("FAIL: misura dipendente non conservata nel T0Z1", file=sys.stderr)
        return 1
    programma_rig1_misura_dipendente = (
        build / "talec-rig1-osservazioni-misura-dipendente.seedbc"
    )
    programma_rig1_misura_dipendente.write_bytes(
        emettitore.emit_talec_rig1(
            write=False, verbose=False, input_t0z=t0z1_misura_dipendente,
        )
    )
    rig1_misura_dipendente = esegui_vm(vm, programma_rig1_misura_dipendente)
    rig1_misura_dipendente_attesa = bytes(riferimento.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z1_misura_dipendente), len(t0z1_misura_dipendente)],
    ))
    documento_misura_dipendente = oracolo_rig1.decodifica_ri_binaria(
        rig1_misura_dipendente
    )
    if (
        rig1_misura_dipendente != rig1_misura_dipendente_attesa
        or len(rig1_misura_dipendente) != 832
        or hashlib.sha256(rig1_misura_dipendente).hexdigest()
        != "a7197664efb851c08ecda4c4dc2e2c3a60e6afff446f15f663b0a37be7a5eb60"
        or oracolo_rig1.esegui_ri(
            documento_misura_dipendente, "principale", ()
        ) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_misura_dipendente)
        != rig1_misura_dipendente
    ):
        print("FAIL: misura dipendente non canonica in RIG1", file=sys.stderr)
        return 1
    programma_backend_misura_dipendente = (
        build / "talec-backend-osservazioni-misura-dipendente.seedbc"
    )
    programma_backend_misura_dipendente.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False, verbose=False, input_rig1=rig1_misura_dipendente,
        )
    )
    talo_misura_dipendente = esegui_vm(vm, programma_backend_misura_dipendente)
    if (
        len(talo_misura_dipendente) != 1340
        or hashlib.sha256(talo_misura_dipendente).hexdigest()
        != "0b0a28856d9fa8b869f633fd8533977af8417615531207f97f4003ce3ef7ccf7"
    ):
        print("FAIL: TALO della misura dipendente non riproducibile", file=sys.stderr)
        return 1
    eseguibile_misura_dipendente = build / "talec-osservazioni-misura-dipendente"
    ri_misura_dipendente = build / "talec-osservazioni-misura-dipendente.rig1"
    eseguibile_misura_dipendente.unlink(missing_ok=True)
    ri_misura_dipendente.unlink(missing_ok=True)
    comando_misura_dipendente = subprocess.run(
        [
            sys.executable, str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_MISURA_DIPENDENTE),
            "-o", str(eseguibile_misura_dipendente),
            "--conserva-ri", str(ri_misura_dipendente),
        ],
        cwd=ROOT, capture_output=True, text=True,
    )
    if (
        comando_misura_dipendente.returncode != 0
        or not ri_misura_dipendente.is_file()
        or ri_misura_dipendente.read_bytes() != rig1_misura_dipendente
        or subprocess.run(
            [str(eseguibile_misura_dipendente)], check=False
        ).returncode != 42
    ):
        print(
            comando_misura_dipendente.stderr
            or "FAIL: percorso pubblico misura dipendente",
            file=sys.stderr,
        )
        return 1
    for etichetta, sorgente_ostile in (
        (
            "operatore",
            sorgente_misura_dipendente.replace(
                b"sia misura: Intero = base pi\xc3\xb9 base",
                b"sia misura: Intero = base per base",
                1,
            ),
        ),
        (
            "argomento-base",
            sorgente_misura_dipendente.replace(
                b"sondaTipi(misura)", b"sondaTipi(base)", 1
            ),
        ),
        (
            "overflow",
            sorgente_misura_dipendente.replace(
                b"sia base: Intero = 1", b"sia base: Intero = 32768", 1
            ),
        ),
    ):
        programma_ostile = (
            build / f"talec-osservazioni-misura-dipendente-{etichetta}.seedbc"
        )
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False, verbose=False, input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or b"TALE-E-TALEC-SINTASSI-FUNZIONE-001"
            not in diagnostica_ostile
        ):
            print(f"FAIL: misura dipendente ostile {etichetta}", file=sys.stderr)
            return 1

    sorgente_misura_parametro = (
        SORGENTE_OSSERVAZIONI_MISURA_PARAMETRO_CHIAMANTE.read_bytes()
    )
    programma_misura_parametro = (
        build / "talec-parte-anteriore-osservazioni-misura-parametro.seedbc"
    )
    programma_misura_parametro.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False, verbose=False, input_source=sorgente_misura_parametro,
        )
    )
    t0z1_misura_parametro = esegui_vm(vm, programma_misura_parametro)
    esito_misura_parametro_atteso = bytes(riferimento.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_misura_parametro), len(sorgente_misura_parametro)],
    ))
    if (
        t0z1_misura_parametro != esito_misura_parametro_atteso[12:]
        or len(t0z1_misura_parametro) != 757
        or hashlib.sha256(t0z1_misura_parametro).hexdigest()
        != "58ecd20802299c55d563e1d016782ab717e78d6b46b72974765135960681894a"
    ):
        print("FAIL: misura parametrica non conservata nel T0Z1", file=sys.stderr)
        return 1
    programma_rig1_misura_parametro = (
        build / "talec-rig1-osservazioni-misura-parametro.seedbc"
    )
    programma_rig1_misura_parametro.write_bytes(
        emettitore.emit_talec_rig1(
            write=False, verbose=False, input_t0z=t0z1_misura_parametro,
        )
    )
    rig1_misura_parametro = esegui_vm(vm, programma_rig1_misura_parametro)
    rig1_misura_parametro_attesa = bytes(riferimento.call(
        "TalecRIG1ParteAnterioreDaT0Z",
        [list(t0z1_misura_parametro), len(t0z1_misura_parametro)],
    ))
    documento_misura_parametro = oracolo_rig1.decodifica_ri_binaria(
        rig1_misura_parametro
    )
    if (
        rig1_misura_parametro != rig1_misura_parametro_attesa
        or len(rig1_misura_parametro) != 888
        or hashlib.sha256(rig1_misura_parametro).hexdigest()
        != "8f2c60538a2d0b6cf6cf799dc9c2b5425f5946a02b2ffd389aa33cddf30e0780"
        or oracolo_rig1.esegui_ri(
            documento_misura_parametro, "principale", ()
        ) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_misura_parametro)
        != rig1_misura_parametro
    ):
        print("FAIL: misura parametrica non canonica in RIG1", file=sys.stderr)
        return 1
    programma_backend_misura_parametro = (
        build / "talec-backend-osservazioni-misura-parametro.seedbc"
    )
    programma_backend_misura_parametro.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False, verbose=False, input_rig1=rig1_misura_parametro,
        )
    )
    talo_misura_parametro = esegui_vm(vm, programma_backend_misura_parametro)
    if (
        len(talo_misura_parametro) != 1437
        or hashlib.sha256(talo_misura_parametro).hexdigest()
        != "775c58ce85f53f4e661a7baed02223f34664be33cdb7dabe4a77bfd8095686b6"
    ):
        print("FAIL: TALO della misura parametrica non riproducibile", file=sys.stderr)
        return 1
    eseguibile_misura_parametro = build / "talec-osservazioni-misura-parametro"
    ri_misura_parametro = build / "talec-osservazioni-misura-parametro.rig1"
    eseguibile_misura_parametro.unlink(missing_ok=True)
    ri_misura_parametro.unlink(missing_ok=True)
    comando_misura_parametro = subprocess.run(
        [
            sys.executable, str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_MISURA_PARAMETRO_CHIAMANTE),
            "-o", str(eseguibile_misura_parametro),
            "--conserva-ri", str(ri_misura_parametro),
        ],
        cwd=ROOT, capture_output=True, text=True,
    )
    if (
        comando_misura_parametro.returncode != 0
        or not ri_misura_parametro.is_file()
        or ri_misura_parametro.read_bytes() != rig1_misura_parametro
        or subprocess.run(
            [str(eseguibile_misura_parametro)], check=False
        ).returncode != 42
    ):
        print(
            comando_misura_parametro.stderr
            or "FAIL: percorso pubblico misura parametrica",
            file=sys.stderr,
        )
        return 1
    for etichetta, sorgente_ostile in (
        (
            "operatore",
            sorgente_misura_parametro.replace(
                b"sia misura: Intero = base pi\xc3\xb9 base",
                b"sia misura: Intero = base per base", 1,
            ),
        ),
        (
            "atteso",
            sorgente_misura_parametro.replace(
                b"controllaSintassi(base", b"controllaSintassi(misura", 1
            ),
        ),
        (
            "overflow",
            sorgente_misura_parametro.replace(
                b"coordina(1)", b"coordina(32768)", 1
            ),
        ),
    ):
        programma_ostile = (
            build / f"talec-osservazioni-misura-parametro-{etichetta}.seedbc"
        )
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False, verbose=False, input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or b"TALE-E-TALEC-SINTASSI-FUNZIONE-001"
            not in diagnostica_ostile
        ):
            print(f"FAIL: misura parametrica ostile {etichetta}", file=sys.stderr)
            return 1

    sorgente_coordinatrice_nominale = (
        SORGENTE_OSSERVAZIONI_COORDINATRICE_NOMINALE.read_bytes()
    )
    programma_coordinatrice_nominale = (
        build / "talec-parte-anteriore-osservazioni-coordinatrice-nominale.seedbc"
    )
    programma_coordinatrice_nominale.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False,
            verbose=False,
            input_source=sorgente_coordinatrice_nominale,
        )
    )
    t0z1_coordinatrice_nominale = esegui_vm(
        vm, programma_coordinatrice_nominale
    )
    esito_coordinatrice_nominale_atteso = bytes(riferimento.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [
            list(sorgente_coordinatrice_nominale),
            len(sorgente_coordinatrice_nominale),
        ],
    ))
    if (
        t0z1_coordinatrice_nominale
        != esito_coordinatrice_nominale_atteso[12:]
        or len(t0z1_coordinatrice_nominale) != 769
        or hashlib.sha256(t0z1_coordinatrice_nominale).hexdigest()
        != "a7b57e8575b47edb41958ff313205b0ec4fc6f9b870e9574d3d9e0be8950af2b"
    ):
        print("FAIL: nomi strutturali non conservati nel T0Z1", file=sys.stderr)
        return 1
    programma_rig1_coordinatrice_nominale = (
        build / "talec-rig1-osservazioni-coordinatrice-nominale.seedbc"
    )
    programma_rig1_coordinatrice_nominale.write_bytes(
        emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            input_t0z=t0z1_coordinatrice_nominale,
        )
    )
    rig1_coordinatrice_nominale = esegui_vm(
        vm, programma_rig1_coordinatrice_nominale
    )
    documento_coordinatrice_nominale = oracolo_rig1.decodifica_ri_binaria(
        rig1_coordinatrice_nominale
    )
    if (
        len(rig1_coordinatrice_nominale) != 892
        or hashlib.sha256(rig1_coordinatrice_nominale).hexdigest()
        != "8fb08007a5cff76cad93cefc2937c2cbe3cb4bc7a6eb567a39c5472f7c6bca58"
        or oracolo_rig1.esegui_ri(
            documento_coordinatrice_nominale, "principale", ()
        ) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_coordinatrice_nominale)
        != rig1_coordinatrice_nominale
    ):
        print("FAIL: coordinatrice nominale non canonica in RIG1", file=sys.stderr)
        return 1
    programma_backend_coordinatrice_nominale = (
        build / "talec-backend-osservazioni-coordinatrice-nominale.seedbc"
    )
    programma_backend_coordinatrice_nominale.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False,
            verbose=False,
            input_rig1=rig1_coordinatrice_nominale,
        )
    )
    talo_coordinatrice_nominale = esegui_vm(
        vm, programma_backend_coordinatrice_nominale
    )
    if (
        len(talo_coordinatrice_nominale) != 1441
        or hashlib.sha256(talo_coordinatrice_nominale).hexdigest()
        != "7bcea935fd1ec887a7414212edfdc799163383154b90b18ae9c1594531c05253"
    ):
        print("FAIL: TALO della coordinatrice nominale non riproducibile", file=sys.stderr)
        return 1
    eseguibile_coordinatrice_nominale = build / "talec-coordinatrice-nominale"
    ri_coordinatrice_nominale = build / "talec-coordinatrice-nominale.rig1"
    eseguibile_coordinatrice_nominale.unlink(missing_ok=True)
    ri_coordinatrice_nominale.unlink(missing_ok=True)
    comando_coordinatrice_nominale = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_COORDINATRICE_NOMINALE),
            "-o",
            str(eseguibile_coordinatrice_nominale),
            "--conserva-ri",
            str(ri_coordinatrice_nominale),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_coordinatrice_nominale.returncode != 0
        or not ri_coordinatrice_nominale.is_file()
        or ri_coordinatrice_nominale.read_bytes() != rig1_coordinatrice_nominale
        or subprocess.run(
            [str(eseguibile_coordinatrice_nominale)], check=False
        ).returncode != 42
    ):
        print(
            comando_coordinatrice_nominale.stderr
            or "FAIL: percorso pubblico coordinatrice nominale",
            file=sys.stderr,
        )
        return 1
    for etichetta, sorgente_ostile in (
        (
            "collisione-parametro-locale",
            sorgente_coordinatrice_nominale.replace(
                b"ingressoFase", b"dimensione"
            ),
        ),
        (
            "collisione-locali",
            sorgente_coordinatrice_nominale.replace(
                b"esitoSintassi", b"esitoTipi"
            ),
        ),
        (
            "riferimento-coordinatrice",
            sorgente_coordinatrice_nominale.replace(
                b"restituisce coordinaFasi(1)",
                b"restituisce coordina(1)",
                1,
            ),
        ),
    ):
        programma_ostile = (
            build / f"talec-osservazioni-coordinatrice-nominale-{etichetta}.seedbc"
        )
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False, verbose=False, input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or b"TALE-E-TALEC-SINTASSI-FUNZIONE-001"
            not in diagnostica_ostile
        ):
            print(
                f"FAIL: nome strutturale ostile {etichetta}",
                file=sys.stderr,
            )
            return 1

    sorgente_coordinatrice_diretta = (
        SORGENTE_OSSERVAZIONI_COORDINATRICE_DIRETTA.read_bytes()
    )
    programma_coordinatrice_diretta = (
        build / "talec-parte-anteriore-osservazioni-coordinatrice-diretta.seedbc"
    )
    programma_coordinatrice_diretta.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False,
            verbose=False,
            input_source=sorgente_coordinatrice_diretta,
        )
    )
    t0z1_coordinatrice_diretta = esegui_vm(vm, programma_coordinatrice_diretta)
    esito_coordinatrice_diretta_atteso = bytes(riferimento.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [
            list(sorgente_coordinatrice_diretta),
            len(sorgente_coordinatrice_diretta),
        ],
    ))
    if (
        t0z1_coordinatrice_diretta != esito_coordinatrice_diretta_atteso[12:]
        or len(t0z1_coordinatrice_diretta) != 740
        or hashlib.sha256(t0z1_coordinatrice_diretta).hexdigest()
        != "22094213e50ba813e750a2bc13fed685748b700bb282fd074754f64c6b4cf7d2"
    ):
        print("FAIL: sequenza locale diretta non conservata nel T0Z1", file=sys.stderr)
        return 1
    programma_rig1_coordinatrice_diretta = (
        build / "talec-rig1-osservazioni-coordinatrice-diretta.seedbc"
    )
    programma_rig1_coordinatrice_diretta.write_bytes(
        emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            input_t0z=t0z1_coordinatrice_diretta,
        )
    )
    rig1_coordinatrice_diretta = esegui_vm(
        vm, programma_rig1_coordinatrice_diretta
    )
    documento_coordinatrice_diretta = oracolo_rig1.decodifica_ri_binaria(
        rig1_coordinatrice_diretta
    )
    if (
        len(rig1_coordinatrice_diretta) != 887
        or hashlib.sha256(rig1_coordinatrice_diretta).hexdigest()
        != "83d06ade2082f19602ab11247959353386d19e4763ca665aaf7a8fad402d710e"
        or oracolo_rig1.esegui_ri(
            documento_coordinatrice_diretta, "principale", ()
        ) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_coordinatrice_diretta)
        != rig1_coordinatrice_diretta
    ):
        print("FAIL: coordinatrice diretta non canonica in RIG1", file=sys.stderr)
        return 1
    programma_backend_coordinatrice_diretta = (
        build / "talec-backend-osservazioni-coordinatrice-diretta.seedbc"
    )
    programma_backend_coordinatrice_diretta.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False,
            verbose=False,
            input_rig1=rig1_coordinatrice_diretta,
        )
    )
    talo_coordinatrice_diretta = esegui_vm(
        vm, programma_backend_coordinatrice_diretta
    )
    if (
        len(talo_coordinatrice_diretta) != 1428
        or hashlib.sha256(talo_coordinatrice_diretta).hexdigest()
        != "f3ffaf54d84c16b929d5f4b0602affa352b4feacdf72d07b539e2d0c9d027758"
    ):
        print("FAIL: TALO della coordinatrice diretta non riproducibile", file=sys.stderr)
        return 1
    eseguibile_coordinatrice_diretta = build / "talec-coordinatrice-diretta"
    ri_coordinatrice_diretta = build / "talec-coordinatrice-diretta.rig1"
    eseguibile_coordinatrice_diretta.unlink(missing_ok=True)
    ri_coordinatrice_diretta.unlink(missing_ok=True)
    comando_coordinatrice_diretta = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_COORDINATRICE_DIRETTA),
            "-o",
            str(eseguibile_coordinatrice_diretta),
            "--conserva-ri",
            str(ri_coordinatrice_diretta),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_coordinatrice_diretta.returncode != 0
        or not ri_coordinatrice_diretta.is_file()
        or ri_coordinatrice_diretta.read_bytes() != rig1_coordinatrice_diretta
        or subprocess.run(
            [str(eseguibile_coordinatrice_diretta)], check=False
        ).returncode != 42
    ):
        print(
            comando_coordinatrice_diretta.stderr
            or "FAIL: percorso pubblico coordinatrice diretta",
            file=sys.stderr,
        )
        return 1
    for etichetta, sorgente_ostile in (
        (
            "nome-futuro",
            sorgente_coordinatrice_diretta.replace(
                b"sondaSintassi(ingressoFase)",
                b"sondaSintassi(esitoTipi)",
                1,
            ),
        ),
        (
            "nome-libero",
            sorgente_coordinatrice_diretta.replace(
                b"sondaTipi(ingressoFase)", b"sondaTipi(dimensione)", 1
            ),
        ),
    ):
        programma_ostile = (
            build / f"talec-osservazioni-coordinatrice-diretta-{etichetta}.seedbc"
        )
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False, verbose=False, input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or b"TALE-E-TALEC-SINTASSI-FUNZIONE-001"
            not in diagnostica_ostile
        ):
            print(
                f"FAIL: coordinatrice diretta ostile {etichetta}",
                file=sys.stderr,
            )
            return 1

    sorgente_ingresso_strutturato = (
        SORGENTE_OSSERVAZIONI_COORDINATRICE_INGRESSO_STRUTTURATO.read_bytes()
    )
    programma_ingresso_strutturato = (
        build / "talec-parte-anteriore-osservazioni-ingresso-strutturato.seedbc"
    )
    programma_ingresso_strutturato.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False,
            verbose=False,
            input_source=sorgente_ingresso_strutturato,
        )
    )
    t0z1_ingresso_strutturato = esegui_vm(vm, programma_ingresso_strutturato)
    esito_ingresso_strutturato_atteso = bytes(riferimento.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [
            list(sorgente_ingresso_strutturato),
            len(sorgente_ingresso_strutturato),
        ],
    ))
    if (
        t0z1_ingresso_strutturato != esito_ingresso_strutturato_atteso[12:]
        or len(t0z1_ingresso_strutturato) != 768
        or hashlib.sha256(t0z1_ingresso_strutturato).hexdigest()
        != "e586aba8b6c292b1ca9cd3b4dbe2599656ab81d1c70dc68d6dfb52aa309bfcbf"
    ):
        print("FAIL: ingresso strutturato non conservato nel T0Z1", file=sys.stderr)
        return 1
    programma_rig1_ingresso_strutturato = (
        build / "talec-rig1-osservazioni-ingresso-strutturato.seedbc"
    )
    programma_rig1_ingresso_strutturato.write_bytes(
        emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            input_t0z=t0z1_ingresso_strutturato,
        )
    )
    rig1_ingresso_strutturato = esegui_vm(
        vm, programma_rig1_ingresso_strutturato
    )
    documento_ingresso_strutturato = oracolo_rig1.decodifica_ri_binaria(
        rig1_ingresso_strutturato
    )
    if (
        len(rig1_ingresso_strutturato) != 909
        or hashlib.sha256(rig1_ingresso_strutturato).hexdigest()
        != "89c5267817ab72bfe484cf1a4943f3f2ef1dde030d28986c662658feb5f09a78"
        or oracolo_rig1.esegui_ri(
            documento_ingresso_strutturato, "principale", ()
        ) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_ingresso_strutturato)
        != rig1_ingresso_strutturato
    ):
        print("FAIL: ingresso strutturato non canonico in RIG1", file=sys.stderr)
        return 1
    programma_backend_ingresso_strutturato = (
        build / "talec-backend-osservazioni-ingresso-strutturato.seedbc"
    )
    programma_backend_ingresso_strutturato.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False,
            verbose=False,
            input_rig1=rig1_ingresso_strutturato,
        )
    )
    talo_ingresso_strutturato = esegui_vm(
        vm, programma_backend_ingresso_strutturato
    )
    if (
        len(talo_ingresso_strutturato) != 1484
        or hashlib.sha256(talo_ingresso_strutturato).hexdigest()
        != "f186a4f3c83b10b46cbd2fc1aaaf2970f86559e8a0d6a8beae4818d8a5b7ab01"
    ):
        print("FAIL: TALO dell'ingresso strutturato non riproducibile", file=sys.stderr)
        return 1
    eseguibile_ingresso_strutturato = build / "talec-ingresso-strutturato"
    ri_ingresso_strutturato = build / "talec-ingresso-strutturato.rig1"
    eseguibile_ingresso_strutturato.unlink(missing_ok=True)
    ri_ingresso_strutturato.unlink(missing_ok=True)
    comando_ingresso_strutturato = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_COORDINATRICE_INGRESSO_STRUTTURATO),
            "-o",
            str(eseguibile_ingresso_strutturato),
            "--conserva-ri",
            str(ri_ingresso_strutturato),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_ingresso_strutturato.returncode != 0
        or not ri_ingresso_strutturato.is_file()
        or ri_ingresso_strutturato.read_bytes() != rig1_ingresso_strutturato
        or subprocess.run(
            [str(eseguibile_ingresso_strutturato)], check=False
        ).returncode != 42
    ):
        print(
            comando_ingresso_strutturato.stderr
            or "FAIL: percorso pubblico ingresso strutturato",
            file=sys.stderr,
        )
        return 1
    for etichetta, sorgente_ostile in (
        (
            "sequenza-vuota",
            sorgente_ingresso_strutturato.replace(b"sequenza(1, 2)", b"sequenza()"),
        ),
        (
            "sequenza-estesa",
            sorgente_ingresso_strutturato.replace(
                b"sequenza(1, 2)", b"sequenza(1, 2, 3, 4)"
            ),
        ),
        (
            "elemento-fuori-byte",
            sorgente_ingresso_strutturato.replace(b"sequenza(1, 2)", b"sequenza(1, 256)"),
        ),
    ):
        programma_ostile = (
            build / f"talec-osservazioni-ingresso-strutturato-{etichetta}.seedbc"
        )
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False, verbose=False, input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or b"TALE-E-TALEC-SINTASSI-FUNZIONE-001"
            not in diagnostica_ostile
        ):
            print(
                f"FAIL: ingresso strutturato ostile {etichetta}",
                file=sys.stderr,
            )
            return 1

    sorgente_ingresso_prodotto = (
        SORGENTE_OSSERVAZIONI_COORDINATRICE_INGRESSO_PRODOTTO.read_bytes()
    )
    programma_ingresso_prodotto = (
        build / "talec-parte-anteriore-osservazioni-ingresso-prodotto.seedbc"
    )
    programma_ingresso_prodotto.write_bytes(
        emettitore.emit_talec_parte_anteriore_componibile(
            write=False,
            verbose=False,
            input_source=sorgente_ingresso_prodotto,
        )
    )
    t0z1_ingresso_prodotto = esegui_vm(vm, programma_ingresso_prodotto)
    esito_ingresso_prodotto_atteso = bytes(riferimento.call(
        "TalecOsservazioniFaseCalcolateRisultatiInoltratiDirettoFrontend",
        [list(sorgente_ingresso_prodotto), len(sorgente_ingresso_prodotto)],
    ))
    if (
        t0z1_ingresso_prodotto != esito_ingresso_prodotto_atteso[12:]
        or len(t0z1_ingresso_prodotto) != 780
        or hashlib.sha256(t0z1_ingresso_prodotto).hexdigest()
        != "230c6bc92283c3d13f1470bad6554b80ad630afd13372fd184403019f0481a56"
    ):
        print("FAIL: ingresso prodotto non conservato nel T0Z1", file=sys.stderr)
        return 1
    programma_rig1_ingresso_prodotto = (
        build / "talec-rig1-osservazioni-ingresso-prodotto.seedbc"
    )
    programma_rig1_ingresso_prodotto.write_bytes(
        emettitore.emit_talec_rig1(
            write=False,
            verbose=False,
            input_t0z=t0z1_ingresso_prodotto,
        )
    )
    rig1_ingresso_prodotto = esegui_vm(vm, programma_rig1_ingresso_prodotto)
    documento_ingresso_prodotto = oracolo_rig1.decodifica_ri_binaria(
        rig1_ingresso_prodotto
    )
    if (
        len(rig1_ingresso_prodotto) != 918
        or hashlib.sha256(rig1_ingresso_prodotto).hexdigest()
        != "6f67e403f101705c3e1a610fcdf33cc07f8fbc1f542890ade8c8011b45d0b3e6"
        or oracolo_rig1.esegui_ri(
            documento_ingresso_prodotto, "principale", ()
        ) != 42
        or oracolo_rig1.codifica_ri_binaria(documento_ingresso_prodotto)
        != rig1_ingresso_prodotto
    ):
        print("FAIL: ingresso prodotto non canonico in RIG1", file=sys.stderr)
        return 1
    programma_backend_ingresso_prodotto = (
        build / "talec-backend-osservazioni-ingresso-prodotto.seedbc"
    )
    programma_backend_ingresso_prodotto.write_bytes(
        emettitore.emit_talec_rig1_backend(
            write=False,
            verbose=False,
            input_rig1=rig1_ingresso_prodotto,
        )
    )
    talo_ingresso_prodotto = esegui_vm(vm, programma_backend_ingresso_prodotto)
    if (
        len(talo_ingresso_prodotto) != 1500
        or hashlib.sha256(talo_ingresso_prodotto).hexdigest()
        != "c510feac22342be40cdb5acf501a696655a00fc4dd1a76398ad90cb96a68de40"
    ):
        print("FAIL: TALO dell'ingresso prodotto non riproducibile", file=sys.stderr)
        return 1
    eseguibile_ingresso_prodotto = build / "talec-ingresso-prodotto"
    ri_ingresso_prodotto = build / "talec-ingresso-prodotto.rig1"
    eseguibile_ingresso_prodotto.unlink(missing_ok=True)
    ri_ingresso_prodotto.unlink(missing_ok=True)
    comando_ingresso_prodotto = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_OSSERVAZIONI_COORDINATRICE_INGRESSO_PRODOTTO),
            "-o",
            str(eseguibile_ingresso_prodotto),
            "--conserva-ri",
            str(ri_ingresso_prodotto),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_ingresso_prodotto.returncode != 0
        or not ri_ingresso_prodotto.is_file()
        or ri_ingresso_prodotto.read_bytes() != rig1_ingresso_prodotto
        or subprocess.run(
            [str(eseguibile_ingresso_prodotto)], check=False
        ).returncode != 42
    ):
        print(
            comando_ingresso_prodotto.stderr
            or "FAIL: percorso pubblico ingresso prodotto",
            file=sys.stderr,
        )
        return 1
    for etichetta, sorgente_ostile in (
        (
            "fase-errata",
            sorgente_ingresso_prodotto.replace(
                b"sondaTipi(elemento", b"controllaTipi(elemento", 1
            ),
        ),
        (
            "fase-annidata",
            sorgente_ingresso_prodotto.replace(
                b"sondaTipi(elemento", b"sondaTipi(sondaTipi(elemento", 1
            ),
        ),
        (
            "ingresso-scalare",
            sorgente_ingresso_prodotto.replace(
                b"sondaTipi(elemento(sequenza(1, 2), 0, 0))",
                b"sondaTipi(1)",
                1,
            ),
        ),
    ):
        programma_ostile = (
            build / f"talec-osservazioni-ingresso-prodotto-{etichetta}.seedbc"
        )
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_componibile(
                write=False, verbose=False, input_source=sorgente_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or b"TALE-E-TALEC-SINTASSI-FUNZIONE-001"
            not in diagnostica_ostile
        ):
            print(
                f"FAIL: ingresso prodotto ostile {etichetta}",
                file=sys.stderr,
            )
            return 1

    for sorgente_ostile, codice_ostile in SORGENTI_SCALARI_OSTILI:
        testo_ostile = sorgente_ostile.read_bytes()
        programma_ostile = build / f"talec-scalare-ostile-{sorgente_ostile.stem}.seedbc"
        programma_ostile.write_bytes(
            emettitore.emit_talec_parte_anteriore_scalare(
                write=False,
                verbose=False,
                input_source=testo_ostile,
            )
        )
        diagnostica_ostile = esegui_vm(vm, programma_ostile)
        uscita_ostile = build / f"talec-scalare-ostile-{sorgente_ostile.stem}"
        uscita_ostile.unlink(missing_ok=True)
        comando_ostile = subprocess.run(
            [
                sys.executable,
                str(COORDINATORE),
                str(sorgente_ostile),
                "-o",
                str(uscita_ostile),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        if (
            not diagnostica_ostile.startswith(b"TFD1")
            or codice_ostile.encode("ascii") not in diagnostica_ostile
            or comando_ostile.returncode != 1
            or uscita_ostile.exists()
            or codice_ostile not in comando_ostile.stderr
        ):
            print(
                f"FAIL: sorgente scalare ostile {sorgente_ostile.name}",
                file=sys.stderr,
            )
            return 1

    uscita_con_profilo = build / "talec-opzione-profilo-vietata"
    opzione_profilo = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(ROOT / "docs/normativa/vettori/funzioni/somma-42.tale"),
            "--profilo",
            "funzioni",
            "-o",
            str(uscita_con_profilo),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if opzione_profilo.returncode != 2 or uscita_con_profilo.exists():
        print("FAIL: talec espone ancora la selezione pubblica del profilo", file=sys.stderr)
        return 1
    uscita_errata = build / "talec-sorgente-errato"
    comando_errato = subprocess.run(
        [
            sys.executable,
            str(COORDINATORE),
            str(SORGENTE_ERRATO),
            "-o",
            str(uscita_errata),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if (
        comando_errato.returncode != 1
        or uscita_errata.exists()
        or "TALE-E-TALEC-SINTASSI-FUNZIONE-001" not in comando_errato.stderr
        or ":1:1:" not in comando_errato.stderr
    ):
        print("FAIL: talec non preserva la diagnostica TFD1 atomica", file=sys.stderr)
        return 1

    print(f"OK  macchina di fondazione → RIM1 byte-identica ({len(ri_vm)} byte)")
    print("OK  un solo ingresso su quindici classi sorgente → RIM1 attese → Mach-O → uscita 42")
    print("OK  compatibilità interna: numero di profilo illecito → diagnostica TFD1")
    print("OK  talec senza selezione di profilo → eseguibile nativo → uscita 42")
    print("OK  parte anteriore componibile → T0Z1 tipata e risolta → abbassatore RIG1 comune → uscita 42")
    print("OK  diciotto grafi scalari, inclusi vettore compatto, proprietario e due prestiti immutabili → T0Z1 generale → RIG1 byte-identica → uscita 42; quindici RIG1 di memoria ostili → TRG1")
    print("OK  compattazione dei letterali riduce l'involucro e conserva la RIG1 dell'oracolo")
    print("OK  iterazione finita → quattro blocchi RIG1, rientro esplicito e Mach-O pre-firma byte-identico")
    print("OK  intervallo vuoto → accumulatore iniziale 21; quattro RIG1 iterative ostili → TRG1")
    print("OK  coppia visitata nel ciclo → indici 0/1/fuori limite totalizzati; tre RIG1 ostili → TRG1")
    print("OK  vettore compatto visitato nel ciclo → un descrittore; descrittori e riferimenti RIG1 ostili → TRG1")
    print("OK  controllo con unione composta → T0Z1 160 byte → RIG1 325 byte → uscite 42/30")
    print("OK  dichiarazioni composte parametriche → nomi risolti in T0Z1 163 byte → RIG1 328 byte → uscite 33/40; due errori di nome → TFD1")
    print("OK  tabella nominale riusata → produttori PNT-0406 risolti in T0Z1 179 byte → RIG1 333 byte → uscita 42; tre errori di nome → TFD1")
    print("OK  raccolta dichiarazioni PNT-0448 precede i corpi; commento escluso, corpo errato → sintassi, corpo errato + duplicato → nome; nessuna uscita parziale")
    print("OK  osservatori nominali parametrici → somme T0Z1 comuni, nomi risolti in T0Z1 534 byte → RIG1 789 byte → uscita 42; due errori di nome → TFD1")
    print("OK  tabella nominale completa → cinque nomi risolti in T0Z1 535 byte → RIG1 790 byte → uscita 42; quattro errori di nome → TFD1")
    print("OK  osservatori aritmetici componibili → T0Z1 567 byte → RIG1 818 byte → uscita 42; tre espressioni fuori classe → TFD1")
    print("OK  un legame Intero per osservatore → T0Z1 599 byte → RIG1 812 byte → uscita 42; riuso singola valutazione e cinque errori → TFD1")
    print("OK  due legami dipendenti per osservatore → T0Z1 647 byte → RIG1 826 byte → uscita 42; ordine, dipendenza e sei errori → TFD1")
    print("OK  parametro Intero e due locali per osservatore → T0Z1 679 byte → RIG1 836 byte → uscita 42; firme, uso e indici ostili rifiutati")
    print("OK  misure equivalenti con più/meno/per → letterale T0Z1 canonico → RIG1 836 byte → TALO 1340 byte → uscita 42; tre misure ostili rifiutate")
    print("OK  misura locale del chiamante → T0Z1 711 byte → una somma SSA in RIG1 838 byte → TALO 1348 byte → uscita 42; tre sorgenti ostili rifiutate")
    print("OK  misura dipendente da un locale precedente → T0Z1 727 byte → RIG1 832 byte → TALO 1340 byte → uscita 42; tre sorgenti ostili rifiutate")
    print("OK  coordinatrice con parametro Intero → T0Z1 757 byte → RIG1 888 byte → TALO 1437 byte → uscita 42; tre sorgenti ostili rifiutate")
    print("OK  nomi strutturali della coordinatrice risolti per ambito → T0Z1 769 byte → RIG1 892 byte → TALO 1441 byte → uscita 42; tre collisioni o riferimenti ostili rifiutati")
    print("OK  sequenza locale parametrica della coordinatrice → forma diretta T0Z1 740 byte → RIG1 887 byte → TALO 1428 byte → uscita 42; nomi futuri o liberi rifiutati")
    print("OK  ingresso strutturato della coordinatrice → accesso totalizzato T0Z1 768 byte → RIG1 909 byte → TALO 1484 byte → uscita 42; tre forme ostili rifiutate")
    print("OK  ingresso prodotto da una fase → due chiamate composte T0Z1 780 byte → RIG1 918 byte → TALO 1500 byte → uscita 42; tre forme ostili rifiutate")
    print("OK  fase produttrice scelta nominalmente → indice 0 in T0Z1/RIG1 → TALO 1500 byte → uscita nativa 42")
    print("OK  procedura produttrice di fase distinta → ottavo record e indici 5/6 in T0Z1/RIG1 → TALO 1608 byte → uscita nativa 42")
    print("OK  fase distinta con uscita strutturata → Prodotto[Intero,Intero] T0Z1/RIG1 → TALO 1636 byte → uscita nativa 42; dipendenza e cardinalità ostili → TFD1")
    print("OK  due componenti della fase → proiezioni 0/1 verso cammini distinti → T0Z1 931 byte → RIG1 1001 byte → TALO 1635 byte → uscita nativa 42; ordine e ripiego ostili → TFD1")
    print("OK  coordinatrice con esito diagnostico → selezione strutturata e totalizzazione nel chiamante → T0Z1 953 byte → RIG1 1136 byte → TALO 1748 byte → uscita nativa 42; rami e ripiego ostili → TFD1")
    print("OK  totalizzazione distinta nel chiamante → esito neutro esplicito e chiamata composta → T0Z1 976 byte → RIG1 1110 byte → TALO 1756 byte → uscita nativa 42; forme ostili → TFD1")
    print("OK  carico diagnostico calcolato → chiamata scalare e costruzione errore → T0Z1 988 byte → RIG1 1119 byte → TALO 1764 byte → uscita nativa 42; forme ostili → TFD1")
    print("OK  ripiego finale calcolato → seconda chiamata scalare → T0Z1 1000 byte → RIG1 1122 byte → TALO 1772 byte → uscita nativa 42; forme ostili → TFD1")
    print("OK  esito secondario verificato → chiamata binaria annidata → T0Z1 1014 byte → RIG1 1126 byte → TALO 1772 byte → uscita nativa 42; forme ostili → TFD1")
    print("OK  ripiego verificato → recupero con unione a quattro blocchi → T0Z1 1049 byte → RIG1 1218 byte → TALO 1844 byte → uscita nativa 42; forme ostili → TFD1")
    print("OK  ripiego verificato legato localmente → riuso SSA con unione a quattro blocchi → T0Z1 1065 byte → RIG1 1218 byte → TALO 1844 byte → uscita nativa 42; forme ostili → TFD1")
    print("OK  errori scalari, inclusi proprietà e prestito illeciti → TFD1 senza uscita parziale")
    print("OK  sorgente componibile ostile → TFD1 posizionata senza accessi oltre ingresso")
    print("OK  l'opzione pubblica --profilo è rifiutata senza creare uscite")
    print("OK  sorgente illecito → diagnostica TFD1 pubblica e nessuna uscita parziale")
    print("OK  due sorgenti esterni validi → RIM1/Mach-O distinti → uscite 42/43")
    print("OK  sorgente esterno illecito → diagnostica TFD1 posizionata a 1:1")
    print("OK  ingresso RIM1 esterno → parte posteriore byte-identica al prodotto monolitico")
    print("OK  quattro ingressi RIM1 esterni ostili producono diagnostiche TRD1 posizionate")
    print("OK  tre ingressi RIM1 estesi ostili producono diagnostiche TRD1 posizionate")
    print("OK  VistaByte con legame di lunghezza → T0W1 → RIM1 profilo 9 → TALO diretto → Mach-O → uscita 42")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

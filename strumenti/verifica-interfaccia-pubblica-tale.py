#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
# SPDX-License-Identifier: BSD-3-Clause
"""Verifica le candidate PNT-0428…0442 contro PNT-0329…0347."""

from __future__ import annotations

import importlib.util
import itertools
import os
import struct
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INTERPRETE = ROOT / "strumenti/seed-interprete.py"
INTERFACCIA = ROOT / "strumenti/verifica-interfaccia-moduli-tale.py"
MODULI = ROOT / "strumenti/verifica-moduli-multipli-tale.py"
CODEGEN = ROOT / "strumenti/verifica-codegen-interfaccia-tale.py"
IMPORTI = ROOT / "strumenti/verifica-importi-parametrici-tale.py"
FIRME = ROOT / "strumenti/verifica-firme-interfaccia-tale.py"
FIRME_BINARIE = ROOT / "strumenti/verifica-firme-binarie-tale.py"
TRE_MODULI = ROOT / "strumenti/verifica-tre-moduli-tale.py"
DIPENDENZA_TRANSITIVA = ROOT / "strumenti/verifica-dipendenza-transitiva-tale.py"
GRAFO_DIAMANTE = ROOT / "strumenti/verifica-grafo-diamante-tale.py"
MACHO_REF = ROOT / "strumenti/macho42-ref.py"
TALEC = ROOT / "strumenti/talec.py"
LIBRERIA = ROOT / "docs/normativa/vettori/moduli-multipli/libreria.tale"
PRINCIPALE = ROOT / "docs/normativa/vettori/moduli-multipli/principale.tale"
PRINCIPALE_INVERTITO = (
    ROOT / "docs/normativa/vettori/moduli-multipli/principale-importi-invertiti.tale"
)
PRINCIPALE_UN_IMPORTO = (
    ROOT / "docs/normativa/vettori/moduli-multipli/principale-un-importo.tale"
)
LIBRERIA_FIRME = (
    ROOT / "docs/normativa/vettori/moduli-multipli/libreria-firme.tale"
)
PRINCIPALE_COSTANTE = (
    ROOT / "docs/normativa/vettori/moduli-multipli/principale-costante.tale"
)
LIBRERIA_FIRME_BINARIE = (
    ROOT / "docs/normativa/vettori/moduli-multipli/libreria-firme-binarie.tale"
)
PRINCIPALE_SOMMA = (
    ROOT / "docs/normativa/vettori/moduli-multipli/principale-somma.tale"
)
LIBRERIA_ALGEBRA = (
    ROOT / "docs/normativa/vettori/moduli-multipli/libreria-algebra.tale"
)
LIBRERIA_MATEMATICA_SOMMA = (
    ROOT / "docs/normativa/vettori/moduli-multipli/libreria-matematica-somma.tale"
)
PRINCIPALE_TRE_MODULI = (
    ROOT / "docs/normativa/vettori/moduli-multipli/principale-tre-moduli.tale"
)
LIBRERIA_MATEMATICA_TRANSITIVA = (
    ROOT / "docs/normativa/vettori/moduli-multipli/libreria-matematica-transitiva.tale"
)
PRINCIPALE_TRANSITIVO = (
    ROOT / "docs/normativa/vettori/moduli-multipli/principale-transitivo.tale"
)
LIBRERIA_CALCOLO_DIAMANTE = (
    ROOT / "docs/normativa/vettori/moduli-multipli/libreria-calcolo-diamante.tale"
)
PRINCIPALE_DIAMANTE = (
    ROOT / "docs/normativa/vettori/moduli-multipli/principale-diamante.tale"
)
LIBRERIA_MINIMA = ROOT / "docs/normativa/vettori/moduli/libreria.tale"
PRINCIPALE_MINIMO = ROOT / "docs/normativa/vettori/moduli/principale.tale"
NEGATIVI = ROOT / "docs/normativa/vettori/moduli-multipli/negativi"
FILES = tuple(
    ROOT / "src/seed" / nome
    for nome in (
        "talec-funzioni.seed",
        "taleld-moduli.seed",
        "talec-moduli-sorgente.seed",
        "taleld-moduli-multipli.seed",
        "talec-moduli-multipli-sorgente.seed",
        "talec-interfaccia-moduli.seed",
        "talec-codegen-interfaccia.seed",
        "talec-importi-parametrici.seed",
        "talec-firme-interfaccia.seed",
        "talec-firme-binarie.seed",
        "talec-tre-moduli.seed",
        "talec-dipendenza-transitiva.seed",
        "talec-grafo-diamante.seed",
        "talec-grafo-cinque.seed",
        "taleld-ordine-oggetti.seed",
        "taleld-pacchetto-oggetti.seed",
        "taleld-pacchetto-parametrico.seed",
        "taleld-grafo-metadati.seed",
        "taleld-ordinamento-topologico.seed",
        "taleld-piano-parametrico.seed",
        "taleld-emissione-generale.seed",
        "taleld-pacchetto-topologico.seed",
        "talec-interfaccia-pubblica.seed",
    )
)


def carica(nome: str, path: Path):
    spec = importlib.util.spec_from_file_location(nome, path)
    assert spec and spec.loader
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def prodotto_seed(si):
    programma = si.load_seed(FILES[0])
    for path in FILES[1:]:
        aggiunta = si.load_seed(path)
        duplicati = set(programma.routines) & set(aggiunta.routines)
        if duplicati:
            raise RuntimeError(f"procedure duplicate: {sorted(duplicati)}")
        programma.routines.update(aggiunta.routines)
    return si.Interpreter(programma)


def chiama(prodotto, nome: str, *dati: bytes) -> bytes:
    argomenti: list[object] = []
    for payload in dati:
        argomenti.extend((list(payload), len(payload)))
    return bytes(prodotto.call(nome, argomenti))


def argomenti_piano_parametrico(*oggetti: bytes) -> list[object]:
    argomenti: list[object] = [len(oggetti)]
    for oggetto in oggetti + (b"",) * (5 - len(oggetti)):
        argomenti.extend((list(oggetto), len(oggetto)))
    return argomenti


def sezione_talo(blob: bytes, tipo: int) -> tuple[int, int]:
    for indice in range(int.from_bytes(blob[10:12], "little")):
        base = 32 + indice * 32
        if int.from_bytes(blob[base:base + 4], "little") == tipo:
            return (
                int.from_bytes(blob[base + 8:base + 16], "little"),
                int.from_bytes(blob[base + 16:base + 24], "little"),
            )
    raise AssertionError(f"sezione TALO {tipo} assente")


def rendi_ciclo_topologico(blob: bytes, con_crc) -> bytes:
    mutato = bytearray(blob)
    offset, dimensione = sezione_talo(blob, 2)
    importo = definizione = None
    for record in range(offset, offset + dimensione, 24):
        indice_sezione = int.from_bytes(blob[record + 4:record + 8], "little")
        legame = int.from_bytes(blob[record + 16:record + 20], "little")
        if indice_sezione == 0xFFFFFFFF and legame == 3:
            importo = record
        if indice_sezione != 0xFFFFFFFF and legame == 2:
            definizione = record
    assert importo is not None and definizione is not None
    mutato[importo:importo + 4] = blob[definizione:definizione + 4]
    return bytes(con_crc(mutato))


def codice_tfd1(dati: bytes) -> str | None:
    if not dati.startswith(b"TFD1") or len(dati) < 18:
        return None
    dimensione = int.from_bytes(dati[4:6], "little")
    fine = 6 + dimensione
    if len(dati) != fine + 12:
        return None
    if dati[fine:] != (0).to_bytes(4, "little") + (1).to_bytes(
        4, "little"
    ) + (1).to_bytes(4, "little"):
        return None
    return dati[6:fine].decode("ascii")


def esegui_pubblico(argomenti: list[str]) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        [sys.executable, str(TALEC), *argomenti],
        check=False,
        capture_output=True,
    )


def verifica_pubblico(
    tali: bytes,
    libreria: bytes,
    principale: bytes,
    principale_invertito: bytes,
    macho: bytes,
    principale_incrementa: bytes,
    macho_incrementa: bytes,
    sorgente_raddoppia: bytes,
    principale_raddoppia: bytes,
    macho_raddoppia: bytes,
    tali_firme: bytes,
    libreria_firme: bytes,
    principale_costante: bytes,
    macho_costante: bytes,
    tali_binarie: bytes,
    libreria_binaria: bytes,
    principale_somma: bytes,
    macho_somma: bytes,
) -> int:
    piattaforma = f"{os.uname().sysname}-{os.uname().machine}"
    if piattaforma not in ("Darwin-arm64", "Darwin-aarch64"):
        print(f"SKIP comando pubblico e VM nativa su {piattaforma}")
        return 0
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(
        dir=build, prefix="verifica-interfaccia-pubblica-"
    ) as directory:
        base = Path(directory)
        uscite: list[bytes] = []
        prodotti: list[tuple[bytes, bytes, bytes]] = []
        for indice in range(2):
            uscita = base / f"programma-{indice}"
            directory_prodotti = base / f"prodotti-{indice}"
            esito = esegui_pubblico(
                [
                    str(LIBRERIA),
                    str(PRINCIPALE),
                    "-o",
                    str(uscita),
                    "--conserva-prodotti-modulari",
                    str(directory_prodotti),
                    "--pre-firma",
                ]
            )
            if esito.returncode != 0:
                print(esito.stderr.decode(errors="replace"), file=sys.stderr)
                print("FAIL: invocazione pubblica multi-simbolo", file=sys.stderr)
                return 1
            uscite.append(uscita.read_bytes())
            prodotti.append(
                (
                    (directory_prodotti / "matematica.tali").read_bytes(),
                    (directory_prodotti / "matematica.talo").read_bytes(),
                    (directory_prodotti / "applicazione.talo").read_bytes(),
                )
            )
        attesi = (tali, libreria, principale)
        if uscite != [macho, macho] or prodotti != [attesi, attesi]:
            print("FAIL: prodotti pubblici non esatti o non deterministici", file=sys.stderr)
            return 1

        uscite_invertite: list[bytes] = []
        prodotti_invertiti: list[tuple[bytes, bytes, bytes]] = []
        for indice in range(2):
            uscita = base / f"programma-invertito-{indice}"
            directory_prodotti = base / f"prodotti-invertiti-{indice}"
            esito = esegui_pubblico(
                [
                    str(LIBRERIA),
                    str(PRINCIPALE_INVERTITO),
                    "-o",
                    str(uscita),
                    "--conserva-prodotti-modulari",
                    str(directory_prodotti),
                    "--pre-firma",
                ]
            )
            if esito.returncode != 0:
                print(esito.stderr.decode(errors="replace"), file=sys.stderr)
                print("FAIL: invocazione pubblica a importi invertiti", file=sys.stderr)
                return 1
            uscite_invertite.append(uscita.read_bytes())
            prodotti_invertiti.append(
                (
                    (directory_prodotti / "matematica.tali").read_bytes(),
                    (directory_prodotti / "matematica.talo").read_bytes(),
                    (directory_prodotti / "applicazione.talo").read_bytes(),
                )
            )
        attesi_invertiti = (tali, libreria, principale_invertito)
        if (
            uscite_invertite != [macho, macho]
            or prodotti_invertiti != [attesi_invertiti, attesi_invertiti]
        ):
            print(
                "FAIL: percorso pubblico per nome non esatto o non deterministico",
                file=sys.stderr,
            )
            return 1

        sorgente_raddoppia_path = base / "principale-solo-raddoppia.tale"
        sorgente_raddoppia_path.write_bytes(sorgente_raddoppia)
        casi_un_importo = (
            (
                "incrementa",
                PRINCIPALE_UN_IMPORTO,
                principale_incrementa,
                macho_incrementa,
            ),
            (
                "raddoppia",
                sorgente_raddoppia_path,
                principale_raddoppia,
                macho_raddoppia,
            ),
        )
        for nome, sorgente, principale_atteso, macho_atteso in casi_un_importo:
            osservati: list[tuple[bytes, tuple[bytes, bytes, bytes]]] = []
            for indice in range(2):
                uscita = base / f"programma-{nome}-{indice}"
                directory_prodotti = base / f"prodotti-{nome}-{indice}"
                esito = esegui_pubblico(
                    [
                        str(LIBRERIA),
                        str(sorgente),
                        "-o",
                        str(uscita),
                        "--conserva-prodotti-modulari",
                        str(directory_prodotti),
                        "--pre-firma",
                    ]
                )
                if esito.returncode != 0:
                    print(esito.stderr.decode(errors="replace"), file=sys.stderr)
                    print(f"FAIL: invocazione pubblica solo {nome}", file=sys.stderr)
                    return 1
                osservati.append(
                    (
                        uscita.read_bytes(),
                        (
                            (directory_prodotti / "matematica.tali").read_bytes(),
                            (directory_prodotti / "matematica.talo").read_bytes(),
                            (directory_prodotti / "applicazione.talo").read_bytes(),
                        ),
                    )
                )
            atteso = (macho_atteso, (tali, libreria, principale_atteso))
            if osservati != [atteso, atteso]:
                print(
                    f"FAIL: percorso pubblico solo {nome} non deterministico",
                    file=sys.stderr,
                )
                return 1

        osservati_costante: list[tuple[bytes, tuple[bytes, bytes, bytes]]] = []
        for indice in range(2):
            uscita = base / f"programma-costante-{indice}"
            directory_prodotti = base / f"prodotti-costante-{indice}"
            esito = esegui_pubblico(
                [
                    str(LIBRERIA_FIRME),
                    str(PRINCIPALE_COSTANTE),
                    "-o",
                    str(uscita),
                    "--conserva-prodotti-modulari",
                    str(directory_prodotti),
                    "--pre-firma",
                ]
            )
            if esito.returncode != 0:
                print(esito.stderr.decode(errors="replace"), file=sys.stderr)
                print("FAIL: invocazione pubblica nullaria", file=sys.stderr)
                return 1
            osservati_costante.append(
                (
                    uscita.read_bytes(),
                    (
                        (directory_prodotti / "matematica.tali").read_bytes(),
                        (directory_prodotti / "matematica.talo").read_bytes(),
                        (directory_prodotti / "applicazione.talo").read_bytes(),
                    ),
                )
            )
        atteso_costante = (
            macho_costante,
            (tali_firme, libreria_firme, principale_costante),
        )
        if osservati_costante != [atteso_costante, atteso_costante]:
            print("FAIL: percorso pubblico nullario non deterministico", file=sys.stderr)
            return 1

        osservati_somma: list[tuple[bytes, tuple[bytes, bytes, bytes]]] = []
        for indice in range(2):
            uscita = base / f"programma-somma-{indice}"
            directory_prodotti = base / f"prodotti-somma-{indice}"
            esito = esegui_pubblico(
                [
                    str(LIBRERIA_FIRME_BINARIE),
                    str(PRINCIPALE_SOMMA),
                    "-o",
                    str(uscita),
                    "--conserva-prodotti-modulari",
                    str(directory_prodotti),
                    "--pre-firma",
                ]
            )
            if esito.returncode != 0:
                print(esito.stderr.decode(errors="replace"), file=sys.stderr)
                print("FAIL: invocazione pubblica binaria", file=sys.stderr)
                return 1
            osservati_somma.append(
                (
                    uscita.read_bytes(),
                    (
                        (directory_prodotti / "matematica.tali").read_bytes(),
                        (directory_prodotti / "matematica.talo").read_bytes(),
                        (directory_prodotti / "applicazione.talo").read_bytes(),
                    ),
                )
            )
        atteso_somma = (
            macho_somma,
            (tali_binarie, libreria_binaria, principale_somma),
        )
        if osservati_somma != [atteso_somma, atteso_somma]:
            print("FAIL: percorso pubblico binario non deterministico", file=sys.stderr)
            return 1

        firmato = base / "programma-firmato"
        esito = esegui_pubblico(
            [str(LIBRERIA_FIRME_BINARIE), str(PRINCIPALE_SOMMA), "-o", str(firmato)]
        )
        if esito.returncode != 0 or subprocess.run(
            [str(firmato)], check=False
        ).returncode != 42:
            print("FAIL: programma pubblico binario non termina 42", file=sys.stderr)
            return 1

        sorgente_argomento = base / "principale-costante-con-argomento.tale"
        sorgente_argomento.write_bytes(
            PRINCIPALE_COSTANTE.read_bytes().replace(
                b"costante().", b"costante(1)."
            )
        )
        argomento_spurio = esegui_pubblico(
            [
                str(LIBRERIA_FIRME),
                str(sorgente_argomento),
                "-o",
                str(base / "no-argomento"),
            ]
        )
        if (
            argomento_spurio.returncode != 1
            or b"INTERFACCIA-PRINCIPALE-001" not in argomento_spurio.stderr
        ):
            print("FAIL: chiamata nullaria con argomento non rifiutata", file=sys.stderr)
            return 1

        firma_assente = esegui_pubblico(
            [
                str(LIBRERIA),
                str(PRINCIPALE_COSTANTE),
                "-o",
                str(base / "no-firma"),
            ]
        )
        if (
            firma_assente.returncode != 1
            or b"INTERFACCIA-TALI-001" not in firma_assente.stderr
        ):
            print("FAIL: chiamata nullaria accettata senza firma TALI", file=sys.stderr)
            return 1

        sorgente_un_argomento = base / "principale-somma-un-argomento.tale"
        sorgente_un_argomento.write_bytes(
            PRINCIPALE_SOMMA.read_bytes().replace(
                b"somma(20, 22).", b"somma(20)."
            )
        )
        argomento_mancante = esegui_pubblico(
            [
                str(LIBRERIA_FIRME_BINARIE),
                str(sorgente_un_argomento),
                "-o",
                str(base / "no-somma-unaria"),
            ]
        )
        if (
            argomento_mancante.returncode != 1
            or b"INTERFACCIA-PRINCIPALE-001" not in argomento_mancante.stderr
        ):
            print("FAIL: chiamata binaria con un argomento non rifiutata", file=sys.stderr)
            return 1

        firma_binaria_assente = esegui_pubblico(
            [
                str(LIBRERIA_FIRME),
                str(PRINCIPALE_SOMMA),
                "-o",
                str(base / "no-firma-binaria"),
            ]
        )
        if (
            firma_binaria_assente.returncode != 1
            or b"INTERFACCIA-TALI-001" not in firma_binaria_assente.stderr
        ):
            print("FAIL: chiamata binaria accettata senza firma TALI", file=sys.stderr)
            return 1

        negativi_libreria = (
            "esportazione-duplicata.tale",
            "esportazioni-invertite.tale",
            "seconda-esportazione-assente.tale",
        )
        negativi_principale = (
            "composizione-invertita.tale",
            "secondo-uso-assente.tale",
        )
        for nome in negativi_libreria:
            esito = esegui_pubblico(
                [str(NEGATIVI / nome), str(PRINCIPALE), "-o", str(base / "no")]
            )
            if esito.returncode != 1 or b"INTERFACCIA-LIBRERIA-001" not in esito.stderr:
                print(f"FAIL: diagnostica pubblica libreria {nome}", file=sys.stderr)
                return 1
        for nome in negativi_principale:
            esito = esegui_pubblico(
                [str(LIBRERIA), str(NEGATIVI / nome), "-o", str(base / "no")]
            )
            if esito.returncode != 1 or b"INTERFACCIA-PRINCIPALE-001" not in esito.stderr:
                print(f"FAIL: diagnostica pubblica principale {nome}", file=sys.stderr)
                return 1

        ri_vietata = esegui_pubblico(
            [
                str(LIBRERIA),
                str(PRINCIPALE),
                "-o",
                str(base / "no-ri"),
                "--conserva-ri",
                str(base / "no.rig1"),
            ]
        )
        if ri_vietata.returncode != 2 or b"non si applica" not in ri_vietata.stderr:
            print("FAIL: --conserva-ri accettata sulla catena TALI", file=sys.stderr)
            return 1

        sovrapposta = base / "sovrapposti"
        conflitto = esegui_pubblico(
            [
                str(LIBRERIA),
                str(PRINCIPALE),
                "-o",
                str(sovrapposta / "matematica.tali"),
                "--conserva-prodotti-modulari",
                str(sovrapposta),
            ]
        )
        if conflitto.returncode != 2 or b"percorsi distinti" not in conflitto.stderr:
            print("FAIL: sovrapposizione prodotti non rifiutata", file=sys.stderr)
            return 1
    print("OK  quattro piani e firme nullaria/binaria pubblici riproducibili; uscita 42")
    return 0


def verifica_pubblico_minimo(prodotto) -> int:
    sorgente_libreria = LIBRERIA_MINIMA.read_bytes()
    sorgente_principale = PRINCIPALE_MINIMO.read_bytes()
    oggetto_libreria = chiama(
        prodotto, "TalecModuloLibreriaSorgente", sorgente_libreria
    )
    oggetto_principale = chiama(
        prodotto, "TalecModuloPrincipaleSorgente", sorgente_principale
    )
    ordine_pacchetto = (oggetto_principale, oggetto_libreria)
    pacchetto = chiama(
        prodotto,
        "TaleldCreaPacchettoParametricoDueInterfacciaPubblica",
        *ordine_pacchetto,
    )
    pacchetto_canone = bytes(
        prodotto.call("PacchettoParametricoDueCanone", [])
    )
    macho = chiama(
        prodotto, "TaleldDaPacchettoParametricoInterfacciaPubblica", pacchetto
    )
    argomenti_piano = argomenti_piano_parametrico(*ordine_pacchetto)
    piano = tuple(prodotto.call("PianoTopologicoParametrico", argomenti_piano))
    piano_da_pacchetto = tuple(
        prodotto.call(
            "PianoPacchettoTopologico", [list(pacchetto), len(pacchetto)]
        )
    )
    macho_da_piano = bytes(
        prodotto.call("TaleldDaPianoParametrico", argomenti_piano)
    )
    macho_da_pacchetto_topologico = bytes(
        prodotto.call(
            "TaleldPacchettoTopologico", [list(pacchetto), len(pacchetto)]
        )
    )
    macho_diretto = bytes(prodotto.call("TaleldModuliCanone", []))
    if (
        tuple(map(len, (oggetto_libreria, oggetto_principale, pacchetto)))
        != (173, 261, 450)
        or pacchetto != pacchetto_canone
        or pacchetto[:8] != b"TALP\x02\x00\x02\x00"
        or struct.unpack_from("<II", pacchetto, 8)
        != tuple(map(len, ordine_pacchetto))
        or piano != (1, 2, 1, 0)
        or piano_da_pacchetto != piano
        or macho_da_piano != macho_diretto
        or macho_da_pacchetto_topologico != macho_diretto
        or macho != macho_diretto
    ):
        print("FAIL: catena minima TALP v2 diversa da PNT-0330/0342", file=sys.stderr)
        return 1
    if codice_tfd1(
        chiama(
            prodotto,
            "TaleldCreaPacchettoParametricoDueInterfacciaPubblica",
            oggetto_libreria,
            oggetto_libreria,
        )
    ) != "TALE-E-TALELD-INTERFACCIA-OGGETTI-001":
        print("FAIL: produttore TALP v2 minimo accetta un duplicato", file=sys.stderr)
        return 1
    pacchetto_corrotto = bytearray(pacchetto)
    pacchetto_corrotto[-1] ^= 1
    if codice_tfd1(
        chiama(
            prodotto,
            "TaleldDaPacchettoParametricoInterfacciaPubblica",
            bytes(pacchetto_corrotto),
        )
    ) != "TALE-E-TALELD-INTERFACCIA-PACCHETTO-001":
        print("FAIL: consumatore TALP v2 minimo accetta payload corrotto", file=sys.stderr)
        return 1

    piattaforma = f"{os.uname().sysname}-{os.uname().machine}"
    if piattaforma not in ("Darwin-arm64", "Darwin-aarch64"):
        print(f"SKIP comando pubblico minimo TALP v2 su {piattaforma}")
        return 0
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(
        dir=build, prefix="verifica-interfaccia-pubblica-minima-"
    ) as directory:
        base = Path(directory)
        nomi = ("matematica.talo", "applicazione.talo", "oggetti.talp")
        attesi = (oggetto_libreria, oggetto_principale, pacchetto)
        osservati: list[tuple[bytes, tuple[bytes, ...]]] = []
        for indice in range(2):
            uscita = base / f"programma-{indice}"
            prodotti = base / f"prodotti-{indice}"
            esito = esegui_pubblico(
                [
                    str(LIBRERIA_MINIMA),
                    str(PRINCIPALE_MINIMO),
                    "-o",
                    str(uscita),
                    "--conserva-prodotti-modulari",
                    str(prodotti),
                    "--pre-firma",
                ]
            )
            if esito.returncode != 0:
                print(esito.stderr.decode(errors="replace"), file=sys.stderr)
                print("FAIL: invocazione pubblica minima TALP v2", file=sys.stderr)
                return 1
            osservati.append(
                (
                    uscita.read_bytes(),
                    tuple((prodotti / nome).read_bytes() for nome in nomi),
                )
            )
        if osservati != [(macho, attesi), (macho, attesi)]:
            print("FAIL: prodotti minimi TALP v2 non deterministici", file=sys.stderr)
            return 1
        esito_ri = esegui_pubblico(
            [
                str(LIBRERIA_MINIMA),
                str(PRINCIPALE_MINIMO),
                "-o",
                str(base / "programma-con-ri"),
                "--conserva-ri",
                str(base / "moduli.rig1"),
                "--pre-firma",
            ]
        )
        ri_canonica = bytes(prodotto.call("TalecModuliSorgenteRIG1Canone", []))
        if (
            esito_ri.returncode != 0
            or (base / "moduli.rig1").read_bytes() != ri_canonica
            or (base / "programma-con-ri").read_bytes() != macho
        ):
            print(
                "FAIL: --conserva-ri non preserva la RIG1 diagnostica minima",
                file=sys.stderr,
            )
            return 1
        firmato = base / "programma-firmato"
        esito_firmato = esegui_pubblico(
            [
                str(LIBRERIA_MINIMA),
                str(PRINCIPALE_MINIMO),
                "-o",
                str(firmato),
            ]
        )
        if esito_firmato.returncode != 0 or subprocess.run(
            [str(firmato)], check=False
        ).returncode != 42:
            print("FAIL: Mach-O pubblico minimo non termina 42", file=sys.stderr)
            return 1
    print(
        "OK  due TALO minimi, piano parametrico e TALP v2 da 450 byte; "
        "RIG1 conservabile; uscita 42"
    )
    return 0


def verifica_pubblico_tre(prodotto, tr, mm, mr) -> int:
    sorgenti = (
        LIBRERIA_ALGEBRA.read_bytes(),
        LIBRERIA_MATEMATICA_SOMMA.read_bytes(),
        PRINCIPALE_TRE_MODULI.read_bytes(),
    )
    tali_algebra = chiama(prodotto, "TalecInterfacciaPubblica", sorgenti[0])
    tali_matematica = chiama(prodotto, "TalecInterfacciaPubblica", sorgenti[1])
    oggetto_algebra = chiama(
        prodotto, "TalecOggettoLibreriaInterfacciaPubblica", sorgenti[0]
    )
    oggetto_matematica = chiama(
        prodotto,
        "TalecOggettoMatematicaTrePubblico",
        sorgenti[1],
        tali_algebra,
    )
    oggetto_principale = chiama(
        prodotto,
        "TalecOggettoPrincipaleTreInterfacciaPubblica",
        sorgenti[2],
        tali_algebra,
        tali_matematica,
    )
    macho_diretto = chiama(
        prodotto,
        "TaleldTreInterfacciaPubblica",
        oggetto_algebra,
        oggetto_matematica,
        oggetto_principale,
    )
    ordine_pacchetto = (
        oggetto_principale,
        oggetto_algebra,
        oggetto_matematica,
    )
    pacchetto = chiama(
        prodotto,
        "TaleldCreaPacchettoParametricoTreInterfacciaPubblica",
        *ordine_pacchetto,
    )
    pacchetto_canone = bytes(
        prodotto.call("PacchettoParametricoTreCanone", [])
    )
    macho = chiama(
        prodotto, "TaleldDaPacchettoParametricoInterfacciaPubblica", pacchetto
    )
    argomenti_piano = argomenti_piano_parametrico(*ordine_pacchetto)
    piano = tuple(prodotto.call("PianoTopologicoParametrico", argomenti_piano))
    piano_da_pacchetto = tuple(
        prodotto.call(
            "PianoPacchettoTopologico", [list(pacchetto), len(pacchetto)]
        )
    )
    macho_da_piano = bytes(
        prodotto.call("TaleldDaPianoParametrico", argomenti_piano)
    )
    macho_da_pacchetto_topologico = bytes(
        prodotto.call(
            "TaleldPacchettoTopologico", [list(pacchetto), len(pacchetto)]
        )
    )
    attesi_oggetto = tr.oggetti(mm)
    payload = struct.pack(
        "<IIIIIIIIII",
        0xD2800260,
        0x94000005,
        0xD28002C1,
        0x94000005,
        0xD2800030,
        0xD4001001,
        0x91000400,
        0xD65F03C0,
        0x8B010000,
        0xD65F03C0,
    )
    attesi = (
        tr.tali(b"algebra", b"incrementa", 1),
        tr.tali(b"matematica", b"somma", 2),
        *attesi_oggetto,
    )
    if (
        (
            tali_algebra,
            tali_matematica,
            oggetto_algebra,
            oggetto_matematica,
            oggetto_principale,
        )
        != attesi
        or piano != (1, 3, 1, 2, 0)
        or piano_da_pacchetto != piano
        or macho_da_piano != macho
        or macho_da_pacchetto_topologico != macho
        or macho != tr.immagine_attesa(mr, payload)
        or macho_diretto != macho
    ):
        print("FAIL: catena pubblica a tre unità diversa da PNT-0337", file=sys.stderr)
        return 1
    if (
        pacchetto != pacchetto_canone
        or len(pacchetto) != 677
        or pacchetto[:8] != b"TALP\x02\x00\x03\x00"
        or struct.unpack_from("<III", pacchetto, 8)
        != tuple(map(len, ordine_pacchetto))
    ):
        print("FAIL: TALP v2 a tre unità diverso da PNT-0342", file=sys.stderr)
        return 1

    if codice_tfd1(
        chiama(
            prodotto,
            "TalecOggettoPrincipaleTreInterfacciaPubblica",
            sorgenti[2],
            tali_matematica,
            tali_algebra,
        )
    ) != "TALE-E-TALEC-INTERFACCIA-TALI-001":
        print("FAIL: interfacce a tre unità scambiate non rifiutate", file=sys.stderr)
        return 1
    firma_errata = bytearray(tali_matematica)
    firma_errata[48] = 1
    firma_errata = tr.con_crc(firma_errata)
    if codice_tfd1(
        chiama(
            prodotto,
            "TalecOggettoPrincipaleTreInterfacciaPubblica",
            sorgenti[2],
            tali_algebra,
            firma_errata,
        )
    ) != "TALE-E-TALEC-INTERFACCIA-TALI-001":
        print("FAIL: firma binaria a tre unità errata non rifiutata", file=sys.stderr)
        return 1
    algebra_ostile = mm.con_crc(
        oggetto_algebra[:162] + b"X" + oggetto_algebra[163:]
    )
    for nome, algebra, matematica in (
        ("oggetto corrotto", algebra_ostile, oggetto_matematica),
        ("oggetti scambiati", oggetto_matematica, oggetto_algebra),
    ):
        if codice_tfd1(
            chiama(
                prodotto,
                "TaleldTreInterfacciaPubblica",
                algebra,
                matematica,
                oggetto_principale,
            )
        ) != "TALE-E-TALELD-INTERFACCIA-OGGETTI-001":
            print(f"FAIL: {nome} a tre unità non rifiutato", file=sys.stderr)
            return 1
    if codice_tfd1(
        chiama(
            prodotto,
            "TaleldCreaPacchettoParametricoTreInterfacciaPubblica",
            oggetto_algebra,
            oggetto_matematica,
            oggetto_matematica,
        )
    ) != "TALE-E-TALELD-INTERFACCIA-OGGETTI-001":
        print("FAIL: produttore TALP v2 a tre accetta un duplicato", file=sys.stderr)
        return 1
    pacchetto_con_coda = pacchetto + b"\x00"
    if codice_tfd1(
        chiama(
            prodotto,
            "TaleldDaPacchettoParametricoInterfacciaPubblica",
            pacchetto_con_coda,
        )
    ) != "TALE-E-TALELD-INTERFACCIA-PACCHETTO-001":
        print("FAIL: consumatore TALP v2 a tre accetta una coda", file=sys.stderr)
        return 1

    piattaforma = f"{os.uname().sysname}-{os.uname().machine}"
    if piattaforma not in ("Darwin-arm64", "Darwin-aarch64"):
        print(f"SKIP comando pubblico a tre unità su {piattaforma}")
        return 0
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(
        dir=build, prefix="verifica-interfaccia-pubblica-tre-"
    ) as directory:
        base = Path(directory)
        osservati: list[tuple[bytes, tuple[bytes, ...]]] = []
        nomi = (
            "algebra.tali",
            "matematica.tali",
            "algebra.talo",
            "matematica.talo",
            "applicazione.talo",
            "oggetti.talp",
        )
        for indice in range(2):
            uscita = base / f"programma-{indice}"
            prodotti = base / f"prodotti-{indice}"
            esito = esegui_pubblico(
                [
                    str(LIBRERIA_ALGEBRA),
                    str(LIBRERIA_MATEMATICA_SOMMA),
                    str(PRINCIPALE_TRE_MODULI),
                    "-o",
                    str(uscita),
                    "--conserva-prodotti-modulari",
                    str(prodotti),
                    "--pre-firma",
                ]
            )
            if esito.returncode != 0:
                print(esito.stderr.decode(errors="replace"), file=sys.stderr)
                print("FAIL: invocazione pubblica a tre unità", file=sys.stderr)
                return 1
            osservati.append(
                (uscita.read_bytes(), tuple((prodotti / nome).read_bytes() for nome in nomi))
            )
        attesi_con_pacchetto = (*attesi, pacchetto)
        if osservati != [
            (macho, attesi_con_pacchetto),
            (macho, attesi_con_pacchetto),
        ]:
            print("FAIL: prodotti a tre unità non esatti o non deterministici", file=sys.stderr)
            return 1

        scambiati = esegui_pubblico(
            [
                str(LIBRERIA_MATEMATICA_SOMMA),
                str(LIBRERIA_ALGEBRA),
                str(PRINCIPALE_TRE_MODULI),
                "-o",
                str(base / "no-scambio"),
            ]
        )
        if scambiati.returncode != 1 or b"INTERFACCIA-LIBRERIA-001" not in scambiati.stderr:
            print("FAIL: ordine delle librerie non imposto", file=sys.stderr)
            return 1
        troncato = base / "principale-troncato.tale"
        troncato.write_bytes(sorgenti[2][:-1])
        esito_troncato = esegui_pubblico(
            [
                str(LIBRERIA_ALGEBRA),
                str(LIBRERIA_MATEMATICA_SOMMA),
                str(troncato),
                "-o",
                str(base / "no-troncato"),
            ]
        )
        if esito_troncato.returncode != 1 or b"INTERFACCIA-PRINCIPALE-001" not in esito_troncato.stderr:
            print("FAIL: sorgente principale troncato non diagnosticato", file=sys.stderr)
            return 1
        esito_ri = esegui_pubblico(
            [
                str(LIBRERIA_ALGEBRA),
                str(LIBRERIA_MATEMATICA_SOMMA),
                str(PRINCIPALE_TRE_MODULI),
                "-o",
                str(base / "no-ri"),
                "--conserva-ri",
                str(base / "no.rig1"),
            ]
        )
        if esito_ri.returncode != 2 or b"non si applica" not in esito_ri.stderr:
            print("FAIL: --conserva-ri accettata sui tre moduli", file=sys.stderr)
            return 1

        firmato = base / "programma-firmato"
        esito_firmato = esegui_pubblico(
            [
                str(LIBRERIA_ALGEBRA),
                str(LIBRERIA_MATEMATICA_SOMMA),
                str(PRINCIPALE_TRE_MODULI),
                "-o",
                str(firmato),
            ]
        )
        if esito_firmato.returncode != 0 or subprocess.run(
            [str(firmato)], check=False
        ).returncode != 42:
            print("FAIL: Mach-O pubblico a tre unità non termina 42", file=sys.stderr)
            return 1
    print("OK  due TALI, tre TALO, piano parametrico e TALP v2 da 677 byte; uscita 42")
    return 0


def verifica_pubblico_transitivo(prodotto, dt, tr, mm, mr) -> int:
    sorgenti = (
        LIBRERIA_ALGEBRA.read_bytes(),
        LIBRERIA_MATEMATICA_TRANSITIVA.read_bytes(),
        PRINCIPALE_TRANSITIVO.read_bytes(),
    )
    tali_algebra = chiama(prodotto, "TalecInterfacciaPubblica", sorgenti[0])
    tali_matematica = chiama(prodotto, "TalecInterfacciaPubblica", sorgenti[1])
    oggetto_algebra = chiama(
        prodotto, "TalecOggettoLibreriaInterfacciaPubblica", sorgenti[0]
    )
    oggetto_matematica = chiama(
        prodotto,
        "TalecOggettoMatematicaTrePubblico",
        sorgenti[1],
        tali_algebra,
    )
    oggetto_principale = chiama(
        prodotto,
        "TalecOggettoPrincipaleTransitivoInterfacciaPubblica",
        sorgenti[2],
        tali_matematica,
    )
    macho = chiama(
        prodotto,
        "TaleldTreInterfacciaPubblica",
        oggetto_algebra,
        oggetto_matematica,
        oggetto_principale,
    )
    attesi = (
        dt.tali(b"algebra", b"incrementa"),
        dt.tali(b"matematica", b"duevolte"),
        *dt.oggetti(mm),
    )
    payload = struct.pack(
        "<IIIIIIIIIIIIIIII",
        0xD2800500,
        0x94000003,
        0xD2800030,
        0xD4001001,
        0xA9BE7BFD,
        0xA90153F3,
        0x910003FD,
        0xAA0003F3,
        0xAA0103F4,
        0x94000005,
        0x94000004,
        0xA94153F3,
        0xA8C27BFD,
        0xD65F03C0,
        0x91000400,
        0xD65F03C0,
    )
    osservati = (
        tali_algebra,
        tali_matematica,
        oggetto_algebra,
        oggetto_matematica,
        oggetto_principale,
    )
    if osservati != attesi or macho != dt.immagine_attesa(mr, payload):
        print("FAIL: catena pubblica transitiva diversa da PNT-0338", file=sys.stderr)
        return 1

    if codice_tfd1(
        chiama(
            prodotto,
            "TalecOggettoMatematicaTrePubblico",
            sorgenti[1],
            tali_matematica,
        )
    ) != "TALE-E-TALEC-INTERFACCIA-TALI-001":
        print("FAIL: libreria intermedia accetta la TALI errata", file=sys.stderr)
        return 1
    if codice_tfd1(
        chiama(
            prodotto,
            "TalecOggettoPrincipaleTransitivoInterfacciaPubblica",
            sorgenti[2],
            tali_algebra,
        )
    ) != "TALE-E-TALEC-INTERFACCIA-TALI-001":
        print("FAIL: principale transitivo accetta la TALI errata", file=sys.stderr)
        return 1

    oggetti_indipendenti = tr.oggetti(mm)
    for nome, matematica, principale in (
        ("matematica transitiva/principale indipendente", oggetto_matematica, oggetti_indipendenti[2]),
        ("matematica indipendente/principale transitivo", oggetti_indipendenti[1], oggetto_principale),
    ):
        if codice_tfd1(
            chiama(
                prodotto,
                "TaleldTreInterfacciaPubblica",
                oggetto_algebra,
                matematica,
                principale,
            )
        ) != "TALE-E-TALELD-INTERFACCIA-OGGETTI-001":
            print(f"FAIL: famiglia incrociata accettata: {nome}", file=sys.stderr)
            return 1

    piattaforma = f"{os.uname().sysname}-{os.uname().machine}"
    if piattaforma not in ("Darwin-arm64", "Darwin-aarch64"):
        print(f"SKIP comando pubblico transitivo su {piattaforma}")
        return 0
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    nomi = (
        "algebra.tali",
        "matematica.tali",
        "algebra.talo",
        "matematica.talo",
        "applicazione.talo",
    )
    with tempfile.TemporaryDirectory(
        dir=build, prefix="verifica-interfaccia-pubblica-transitiva-"
    ) as directory:
        base = Path(directory)
        osservati_pubblici: list[tuple[bytes, tuple[bytes, ...]]] = []
        for indice in range(2):
            uscita = base / f"programma-{indice}"
            prodotti = base / f"prodotti-{indice}"
            esito = esegui_pubblico(
                [
                    str(LIBRERIA_ALGEBRA),
                    str(LIBRERIA_MATEMATICA_TRANSITIVA),
                    str(PRINCIPALE_TRANSITIVO),
                    "-o",
                    str(uscita),
                    "--conserva-prodotti-modulari",
                    str(prodotti),
                    "--pre-firma",
                ]
            )
            if esito.returncode != 0:
                print(esito.stderr.decode(errors="replace"), file=sys.stderr)
                print("FAIL: invocazione pubblica transitiva", file=sys.stderr)
                return 1
            osservati_pubblici.append(
                (
                    uscita.read_bytes(),
                    tuple((prodotti / nome).read_bytes() for nome in nomi),
                )
            )
        if osservati_pubblici != [(macho, attesi), (macho, attesi)]:
            print("FAIL: prodotti transitivi non esatti o non deterministici", file=sys.stderr)
            return 1

        principale_indipendente = esegui_pubblico(
            [
                str(LIBRERIA_ALGEBRA),
                str(LIBRERIA_MATEMATICA_TRANSITIVA),
                str(PRINCIPALE_TRE_MODULI),
                "-o",
                str(base / "no-incrocio"),
            ]
        )
        if (
            principale_indipendente.returncode != 1
            or b"INTERFACCIA-PRINCIPALE-001" not in principale_indipendente.stderr
        ):
            print("FAIL: sorgenti di famiglie diverse non rifiutati", file=sys.stderr)
            return 1

        firmato = base / "programma-firmato"
        esito_firmato = esegui_pubblico(
            [
                str(LIBRERIA_ALGEBRA),
                str(LIBRERIA_MATEMATICA_TRANSITIVA),
                str(PRINCIPALE_TRANSITIVO),
                "-o",
                str(firmato),
            ]
        )
        if esito_firmato.returncode != 0 or subprocess.run(
            [str(firmato)], check=False
        ).returncode != 42:
            print("FAIL: Mach-O pubblico transitivo non termina 42", file=sys.stderr)
            return 1
    print("OK  dipendenza transitiva pubblica riproducibile; uscita 42")
    return 0


def verifica_pubblico_diamante(prodotto, gd, dt, mm, mr) -> int:
    sorgenti = (
        LIBRERIA_ALGEBRA.read_bytes(),
        LIBRERIA_MATEMATICA_TRANSITIVA.read_bytes(),
        LIBRERIA_CALCOLO_DIAMANTE.read_bytes(),
        PRINCIPALE_DIAMANTE.read_bytes(),
    )
    tali_algebra = chiama(prodotto, "TalecInterfacciaPubblica", sorgenti[0])
    tali_matematica = chiama(prodotto, "TalecInterfacciaPubblica", sorgenti[1])
    tali_calcolo = chiama(prodotto, "TalecInterfacciaPubblica", sorgenti[2])
    oggetto_algebra = chiama(
        prodotto, "TalecOggettoLibreriaInterfacciaPubblica", sorgenti[0]
    )
    oggetto_matematica = chiama(
        prodotto, "TalecOggettoRamoPubblico", sorgenti[1], tali_algebra
    )
    oggetto_calcolo = chiama(
        prodotto, "TalecOggettoRamoPubblico", sorgenti[2], tali_algebra
    )
    oggetto_principale = chiama(
        prodotto,
        "TalecOggettoPrincipaleDiamanteInterfacciaPubblica",
        sorgenti[3],
        tali_matematica,
        tali_calcolo,
    )
    oggetti_pubblici = (
        oggetto_algebra,
        oggetto_matematica,
        oggetto_calcolo,
        oggetto_principale,
    )
    macho_quattro_ingressi = chiama(
        prodotto, "TaleldDiamanteInterfacciaPubblica", *oggetti_pubblici
    )
    ordine_pacchetto = (
        oggetto_calcolo,
        oggetto_principale,
        oggetto_algebra,
        oggetto_matematica,
    )
    pacchetto = chiama(
        prodotto,
        "TaleldCreaPacchettoParametricoQuattroInterfacciaPubblica",
        *ordine_pacchetto,
    )
    pacchetto_canone = bytes(
        prodotto.call("PacchettoParametricoQuattroCanone", [])
    )
    macho = chiama(
        prodotto, "TaleldDaPacchettoParametricoInterfacciaPubblica", pacchetto
    )
    ruoli_metadati = tuple(
        prodotto.call(
            "RuoloGrafoDaMetadati", [list(oggetto), len(oggetto)]
        )
        for oggetto in oggetti_pubblici
    )
    argomenti_topologici: list[object] = []
    for oggetto in ordine_pacchetto:
        argomenti_topologici.extend((list(oggetto), len(oggetto)))
    piano_topologico = tuple(
        prodotto.call("PianoTopologicoQuattro", argomenti_topologici)
    )
    argomenti_parametrici = argomenti_piano_parametrico(*ordine_pacchetto)
    piano_parametrico = tuple(
        prodotto.call("PianoTopologicoParametrico", argomenti_parametrici)
    )
    piano_da_pacchetto = tuple(
        prodotto.call(
            "PianoPacchettoTopologico", [list(pacchetto), len(pacchetto)]
        )
    )
    macho_da_metadati = chiama(
        prodotto, "TaleldGrafoDaMetadati", *ordine_pacchetto
    )
    macho_da_topologico = chiama(
        prodotto, "TaleldGrafoTopologico", *ordine_pacchetto
    )
    macho_da_piano_parametrico = bytes(
        prodotto.call("TaleldDaPianoParametrico", argomenti_parametrici)
    )
    macho_da_pacchetto_generale = bytes(
        prodotto.call(
            "TaleldPacchettoTopologico", [list(pacchetto), len(pacchetto)]
        )
    )
    macho_da_pacchetto_metadati = bytes(
        prodotto.call(
            "TaleldQuattroDaPacchettoMetadatiInterfacciaPubblica",
            [list(pacchetto)],
        )
    )
    macho_da_pacchetto_topologico = bytes(
        prodotto.call(
            "TaleldQuattroDaPacchettoTopologicoInterfacciaPubblica",
            [list(pacchetto)],
        )
    )
    pacchetto_v1 = chiama(
        prodotto, "TaleldCreaPacchettoInterfacciaPubblica", *ordine_pacchetto
    )
    pacchetto_v1_canone = bytes(
        prodotto.call("PacchettoOggettiDiamanteCanone", [])
    )
    macho_v1 = chiama(
        prodotto, "TaleldDaPacchettoInterfacciaPubblica", pacchetto_v1
    )
    oggetti = gd.oggetti(mm)
    attesi = (
        gd.tali(b"algebra", b"incrementa"),
        gd.tali(b"matematica", b"duevolte"),
        gd.tali(b"calcolo", b"trevolte"),
        *oggetti,
    )
    parole = (
        0xD28004A0, 0x94000004, 0x9400000D, 0xD2800030, 0xD4001001,
        0xA9BE7BFD, 0xA90153F3, 0x910003FD, 0xAA0003F3, 0xAA0103F4,
        0x94000010, 0x9400000F, 0xA94153F3, 0xA8C27BFD, 0xD65F03C0,
        0xA9BE7BFD, 0xA90153F3, 0x910003FD, 0xAA0003F3, 0xAA0103F4,
        0x94000006, 0x94000005, 0x94000004, 0xA94153F3, 0xA8C27BFD,
        0xD65F03C0, 0x91000400, 0xD65F03C0,
    )
    atteso_macho = gd.immagine_attesa(
        mr, struct.pack("<" + "I" * len(parole), *parole)
    )
    osservati = (
        tali_algebra,
        tali_matematica,
        tali_calcolo,
        oggetto_algebra,
        oggetto_matematica,
        oggetto_calcolo,
        oggetto_principale,
    )
    if (
        osservati != attesi
        or pacchetto != pacchetto_canone
        or len(pacchetto) != 1144
        or pacchetto[:8] != b"TALP\x02\x00\x04\x00"
        or struct.unpack_from("<IIII", pacchetto, 8)
        != tuple(map(len, ordine_pacchetto))
        or ruoli_metadati != (1, 2, 3, 4)
        or piano_topologico != (1, 2, 3, 0, 1)
        or piano_parametrico != (1, 4, 2, 3, 0, 1)
        or piano_da_pacchetto != piano_parametrico
        or macho_da_metadati != atteso_macho
        or macho_da_topologico != atteso_macho
        or macho_da_piano_parametrico != atteso_macho
        or macho_da_pacchetto_generale != atteso_macho
        or macho_da_pacchetto_metadati != atteso_macho
        or macho_da_pacchetto_topologico != atteso_macho
        or macho != atteso_macho
        or macho_quattro_ingressi != atteso_macho
        or pacchetto_v1 != pacchetto_v1_canone
        or pacchetto_v1[:8] != b"TALP\x01\x00\x04\x00"
        or macho_v1 != atteso_macho
    ):
        print("FAIL: catena pubblica a diamante diversa da PNT-0339", file=sys.stderr)
        return 1

    pacchetto_cinque = bytes(
        prodotto.call("PacchettoTopologicoCinqueCanone", [])
    )
    if codice_tfd1(
        chiama(
            prodotto,
            "TaleldDaPacchettoParametricoInterfacciaPubblica",
            pacchetto_cinque,
        )
    ) != "TALE-E-TALELD-INTERFACCIA-PACCHETTO-001":
        print("FAIL: il consumatore pubblico accetta TALP v2 N=5", file=sys.stderr)
        return 1

    for nome, esito in (
        (
            "ramo con TALI derivata",
            chiama(prodotto, "TalecOggettoRamoPubblico", sorgenti[2], tali_matematica),
        ),
        (
            "TALI derivate scambiate",
            chiama(
                prodotto,
                "TalecOggettoPrincipaleDiamanteInterfacciaPubblica",
                sorgenti[3],
                tali_calcolo,
                tali_matematica,
            ),
        ),
    ):
        if codice_tfd1(esito) != "TALE-E-TALEC-INTERFACCIA-TALI-001":
            print(f"FAIL: {nome} non rifiutato", file=sys.stderr)
            return 1
    permutazioni_rappresentative = tuple(
        oggetti_pubblici[i:] + oggetti_pubblici[:i] for i in range(1, 4)
    ) + (tuple(reversed(oggetti_pubblici)),)
    for indice, permutazione in enumerate(permutazioni_rappresentative, 1):
        if chiama(
            prodotto, "TaleldDiamanteInterfacciaPubblica", *permutazione
        ) != macho:
            print(
                f"FAIL: permutazione TALO pubblica aggiuntiva {indice}/4 non normalizzata",
                file=sys.stderr,
            )
            return 1
    classi_oggetti = tuple(
        prodotto.call("TipoOggettoDiamante", [list(oggetto), len(oggetto)])
        for oggetto in oggetti_pubblici
    )
    for indice, classi in enumerate(
        itertools.permutations(classi_oggetti), start=1
    ):
        if (
            sum(classi) != 10
            or classi[0] * classi[1] * classi[2] * classi[3] != 24
        ):
            print(
                f"FAIL: invariante TALO pubblico {indice}/24",
                file=sys.stderr,
            )
            return 1
    duplicati = (
        oggetto_algebra,
        oggetto_matematica,
        oggetto_calcolo,
        oggetto_calcolo,
    )
    if codice_tfd1(
        chiama(prodotto, "TaleldDiamanteInterfacciaPubblica", *duplicati)
    ) != "TALE-E-TALELD-INTERFACCIA-OGGETTI-001":
        print("FAIL: TALO duplicato non rifiutato", file=sys.stderr)
        return 1
    if codice_tfd1(
        chiama(
            prodotto,
            "TaleldCreaPacchettoParametricoQuattroInterfacciaPubblica",
            *duplicati,
        )
    ) != "TALE-E-TALELD-INTERFACCIA-OGGETTI-001":
        print("FAIL: produttore TALP accetta un TALO duplicato", file=sys.stderr)
        return 1
    alterato = bytearray(oggetto_principale)
    alterato[-1] ^= 1
    corrotti = (
        oggetto_algebra,
        oggetto_matematica,
        oggetto_calcolo,
        bytes(alterato),
    )
    if codice_tfd1(
        chiama(prodotto, "TaleldDiamanteInterfacciaPubblica", *corrotti)
    ) != "TALE-E-TALELD-INTERFACCIA-OGGETTI-001":
        print("FAIL: TALO alterato di pari dimensione non rifiutato", file=sys.stderr)
        return 1
    if codice_tfd1(
        chiama(
            prodotto,
            "TaleldCreaPacchettoParametricoQuattroInterfacciaPubblica",
            *corrotti,
        )
    ) != "TALE-E-TALELD-INTERFACCIA-OGGETTI-001":
        print("FAIL: produttore TALP accetta un TALO alterato", file=sys.stderr)
        return 1
    troncati = (
        oggetto_algebra,
        oggetto_matematica,
        oggetto_calcolo,
        oggetto_principale[:-1],
    )
    if codice_tfd1(
        chiama(prodotto, "TaleldDiamanteInterfacciaPubblica", *troncati)
    ) != "TALE-E-TALELD-INTERFACCIA-OGGETTI-001":
        print("FAIL: TALO troncato non rifiutato", file=sys.stderr)
        return 1
    if codice_tfd1(
        chiama(
            prodotto,
            "TaleldCreaPacchettoParametricoQuattroInterfacciaPubblica",
            *troncati,
        )
    ) != "TALE-E-TALELD-INTERFACCIA-OGGETTI-001":
        print("FAIL: produttore TALP accetta un TALO troncato", file=sys.stderr)
        return 1
    oggetti_transitivi = dt.oggetti(mm)
    if codice_tfd1(
        chiama(
            prodotto,
            "TaleldDiamanteInterfacciaPubblica",
            oggetto_algebra,
            oggetto_matematica,
            oggetto_calcolo,
            oggetti_transitivi[2],
        )
    ) != "TALE-E-TALELD-INTERFACCIA-OGGETTI-001":
        print("FAIL: famiglia transitiva/diamante incrociata accettata", file=sys.stderr)
        return 1

    pacchetti_invalidi: list[tuple[str, bytes]] = []
    magia = bytearray(pacchetto); magia[3] = ord("X")
    pacchetti_invalidi.append(("magia", bytes(magia)))
    versione = bytearray(pacchetto); versione[4] = 1
    pacchetti_invalidi.append(("versione", bytes(versione)))
    conteggio = bytearray(pacchetto); conteggio[6] = 3
    pacchetti_invalidi.append(("conteggio", bytes(conteggio)))
    riservato = bytearray(pacchetto); riservato[7] = 1
    pacchetti_invalidi.append(("riservato", bytes(riservato)))
    zero = bytearray(pacchetto); zero[8:12] = b"\x00\x00\x00\x00"
    pacchetti_invalidi.append(("lunghezza nulla", bytes(zero)))
    incoerente = bytearray(pacchetto)
    incoerente[8:12] = struct.pack("<I", len(ordine_pacchetto[0]) + 1)
    pacchetti_invalidi.append(("lunghezza incoerente", bytes(incoerente)))
    pacchetti_invalidi.append(("troncamento", pacchetto[:-1]))
    pacchetti_invalidi.append(("coda", pacchetto + b"\x00"))
    payload_corrotto = bytearray(pacchetto); payload_corrotto[-1] ^= 1
    pacchetti_invalidi.append(("payload corrotto", bytes(payload_corrotto)))
    algebra_metadati_ostili = bytearray(oggetto_algebra)
    algebra_metadati_ostili[152] = 255
    algebra_metadati_ostili = bytearray(mm.con_crc(algebra_metadati_ostili))
    ordine_metadati_ostili = (
        oggetto_calcolo,
        oggetto_principale,
        bytes(algebra_metadati_ostili),
        oggetto_matematica,
    )
    pacchetti_invalidi.append(
        (
            "indice di stringa TALO fuori limite",
            b"TALP\x02\x00\x04\x00"
            + struct.pack(
                "<IIII", *tuple(map(len, ordine_metadati_ostili))
            )
            + b"".join(ordine_metadati_ostili),
        )
    )
    algebra_codice_mutato = bytearray(oggetto_algebra)
    algebra_codice_mutato[128] ^= 1
    algebra_codice_mutato = bytearray(mm.con_crc(algebra_codice_mutato))
    if prodotto.call(
        "RuoloGrafoDaMetadati",
        [list(algebra_codice_mutato), len(algebra_codice_mutato)],
    ) != 1:
        print("FAIL: il ruolo pubblico dipende dal codice TALO", file=sys.stderr)
        return 1
    ordine_codice_mutato = (
        oggetto_calcolo,
        oggetto_principale,
        bytes(algebra_codice_mutato),
        oggetto_matematica,
    )
    argomenti_codice_mutato: list[object] = []
    for oggetto in ordine_codice_mutato:
        argomenti_codice_mutato.extend((list(oggetto), len(oggetto)))
    if prodotto.call(
        "PianoTopologicoQuattro", argomenti_codice_mutato
    )[0] != 1:
        print("FAIL: il piano pubblico dipende dal codice TALO", file=sys.stderr)
        return 1
    if prodotto.call(
        "PianoTopologicoParametrico",
        argomenti_piano_parametrico(*ordine_codice_mutato),
    )[0] != 1:
        print("FAIL: il piano parametrico pubblico dipende dal codice TALO", file=sys.stderr)
        return 1
    pacchetti_invalidi.append(
        (
            "codice mutato con ruolo conservato",
            b"TALP\x02\x00\x04\x00"
            + struct.pack("<IIII", *tuple(map(len, ordine_codice_mutato)))
            + b"".join(ordine_codice_mutato),
        )
    )
    principale_ciclico = rendi_ciclo_topologico(oggetto_principale, mm.con_crc)
    ordine_ciclico = (
        oggetto_calcolo,
        principale_ciclico,
        oggetto_algebra,
        oggetto_matematica,
    )
    argomenti_ciclici: list[object] = []
    for oggetto in ordine_ciclico:
        argomenti_ciclici.extend((list(oggetto), len(oggetto)))
    if prodotto.call("PianoTopologicoQuattro", argomenti_ciclici)[0] != 0:
        print("FAIL: il piano pubblico accetta un ciclo", file=sys.stderr)
        return 1
    if prodotto.call(
        "PianoTopologicoParametrico",
        argomenti_piano_parametrico(*ordine_ciclico),
    )[0] != 0:
        print("FAIL: il piano parametrico pubblico accetta un ciclo", file=sys.stderr)
        return 1
    pacchetti_invalidi.append(
        (
            "auto-dipendenza ciclica",
            b"TALP\x02\x00\x04\x00"
            + struct.pack("<IIII", *tuple(map(len, ordine_ciclico)))
            + b"".join(ordine_ciclico),
        )
    )
    for nome, pacchetto_invalido in pacchetti_invalidi:
        if codice_tfd1(
            chiama(
                prodotto,
                "TaleldDaPacchettoParametricoInterfacciaPubblica",
                pacchetto_invalido,
            )
        ) != "TALE-E-TALELD-INTERFACCIA-PACCHETTO-001":
            print(f"FAIL: TALP con {nome} non rifiutato", file=sys.stderr)
            return 1

    piattaforma = f"{os.uname().sysname}-{os.uname().machine}"
    if piattaforma not in ("Darwin-arm64", "Darwin-aarch64"):
        print(f"SKIP comando pubblico a diamante su {piattaforma}")
        return 0
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    nomi = (
        "algebra.tali",
        "matematica.tali",
        "calcolo.tali",
        "algebra.talo",
        "matematica.talo",
        "calcolo.talo",
        "applicazione.talo",
        "oggetti.talp",
    )
    with tempfile.TemporaryDirectory(
        dir=build, prefix="verifica-interfaccia-pubblica-diamante-"
    ) as directory:
        base = Path(directory)
        osservati_pubblici: list[tuple[bytes, tuple[bytes, ...]]] = []
        for indice in range(2):
            uscita = base / f"programma-{indice}"
            prodotti = base / f"prodotti-{indice}"
            esito = esegui_pubblico(
                [
                    str(LIBRERIA_ALGEBRA),
                    str(LIBRERIA_MATEMATICA_TRANSITIVA),
                    str(LIBRERIA_CALCOLO_DIAMANTE),
                    str(PRINCIPALE_DIAMANTE),
                    "-o",
                    str(uscita),
                    "--conserva-prodotti-modulari",
                    str(prodotti),
                    "--pre-firma",
                ]
            )
            if esito.returncode != 0:
                print(esito.stderr.decode(errors="replace"), file=sys.stderr)
                print("FAIL: invocazione pubblica a diamante", file=sys.stderr)
                return 1
            osservati_pubblici.append(
                (
                    uscita.read_bytes(),
                    tuple((prodotti / nome).read_bytes() for nome in nomi),
                )
            )
        attesi_con_pacchetto = (*attesi, pacchetto)
        if osservati_pubblici != [
            (macho, attesi_con_pacchetto),
            (macho, attesi_con_pacchetto),
        ]:
            print("FAIL: prodotti del diamante non esatti o deterministici", file=sys.stderr)
            return 1

        scambiati = esegui_pubblico(
            [
                str(LIBRERIA_ALGEBRA),
                str(LIBRERIA_CALCOLO_DIAMANTE),
                str(LIBRERIA_MATEMATICA_TRANSITIVA),
                str(PRINCIPALE_DIAMANTE),
                "-o",
                str(base / "no-scambio"),
            ]
        )
        if scambiati.returncode != 1 or b"INTERFACCIA-LIBRERIA-001" not in scambiati.stderr:
            print("FAIL: ruoli dei rami non imposti", file=sys.stderr)
            return 1
        troncato = base / "calcolo-troncato.tale"
        troncato.write_bytes(sorgenti[2][:-1])
        esito_troncato = esegui_pubblico(
            [
                str(LIBRERIA_ALGEBRA),
                str(LIBRERIA_MATEMATICA_TRANSITIVA),
                str(troncato),
                str(PRINCIPALE_DIAMANTE),
                "-o",
                str(base / "no-troncato"),
            ]
        )
        if esito_troncato.returncode != 1 or b"INTERFACCIA-LIBRERIA-001" not in esito_troncato.stderr:
            print("FAIL: ramo troncato non diagnosticato", file=sys.stderr)
            return 1
        esito_ri = esegui_pubblico(
            [
                str(LIBRERIA_ALGEBRA),
                str(LIBRERIA_MATEMATICA_TRANSITIVA),
                str(LIBRERIA_CALCOLO_DIAMANTE),
                str(PRINCIPALE_DIAMANTE),
                "-o",
                str(base / "no-ri"),
                "--conserva-ri",
                str(base / "no.rig1"),
            ]
        )
        if esito_ri.returncode != 2 or b"non si applica" not in esito_ri.stderr:
            print("FAIL: --conserva-ri accettata sul diamante", file=sys.stderr)
            return 1
        troppi = esegui_pubblico(
            [
                str(LIBRERIA_ALGEBRA),
                str(LIBRERIA_MATEMATICA_TRANSITIVA),
                str(LIBRERIA_CALCOLO_DIAMANTE),
                str(PRINCIPALE_DIAMANTE),
                str(PRINCIPALE_DIAMANTE),
                "-o",
                str(base / "no-cinque"),
            ]
        )
        if troppi.returncode != 2 or b"uno a quattro sorgenti" not in troppi.stderr:
            print("FAIL: quinto sorgente non rifiutato", file=sys.stderr)
            return 1
        firmato = base / "programma-firmato"
        esito_firmato = esegui_pubblico(
            [
                str(LIBRERIA_ALGEBRA),
                str(LIBRERIA_MATEMATICA_TRANSITIVA),
                str(LIBRERIA_CALCOLO_DIAMANTE),
                str(PRINCIPALE_DIAMANTE),
                "-o",
                str(firmato),
            ]
        )
        if esito_firmato.returncode != 0 or subprocess.run(
            [str(firmato)], check=False
        ).returncode != 42:
            print("FAIL: Mach-O pubblico a diamante non termina 42", file=sys.stderr)
            return 1
    print("OK  24 classificazioni e 5 collegamenti TALO pubblici indipendenti dall'ordine")
    print("OK  duplicati e oggetti corrotti o troncati sono rifiutati")
    print(
        "OK  TALP v2 Seed da 1.144 byte attraversa pacchetto topologico ed "
        "emettitore generale, rifiuta i cicli ed è riproducibile"
    )
    print("OK  tre TALI, quattro TALO e un TALP pubblici riproducibili; uscita 42")
    return 0


def verifica_instradamento_pacchetto_topologico() -> int:
    sorgente = (
        ROOT / "src/seed/talec-interfaccia-pubblica.seed"
    ).read_text(encoding="utf-8")
    corpo_autenticazione = sorgente.split(
        "procedura ValidaOggettiPacchettoParametricoInterfacciaPubblica", 1
    )[1].split(
        "procedura TaleldCreaPacchettoParametricoInterfacciaPubblica", 1
    )[0]
    corpo_consumatore = sorgente.split(
        "procedura TaleldDaPacchettoParametricoInterfacciaPubblica", 1
    )[1]
    richiesti = ("PianoPacchettoTopologico", "TaleldPacchettoTopologico")
    storici = (
        "TaleldDueDaPacchettoPianoParametricoInterfacciaPubblica",
        "TaleldTreDaPacchettoPianoParametricoInterfacciaPubblica",
        "TaleldQuattroDaPacchettoPianoParametricoInterfacciaPubblica",
    )
    if "PianoTopologicoParametrico" in corpo_autenticazione:
        print("FAIL: l'autenticazione ricostruisce ancora il piano", file=sys.stderr)
        return 1
    if any(nome not in corpo_consumatore for nome in richiesti):
        print("FAIL: il consumatore non usa PNT-0346/PNT-0347", file=sys.stderr)
        return 1
    if any(nome in corpo_consumatore for nome in storici):
        print("FAIL: il consumatore raggiunge ancora un emettitore storico", file=sys.stderr)
        return 1
    print("OK  il consumatore instrada solo pacchetto topologico ed emettitore generale")
    return 0


def main() -> int:
    if verifica_instradamento_pacchetto_topologico():
        return 1
    si = carica("interfaccia_pubblica_interprete", INTERPRETE)
    vi = carica("interfaccia_pubblica_formato", INTERFACCIA)
    mm = carica("interfaccia_pubblica_moduli", MODULI)
    cg = carica("interfaccia_pubblica_codegen", CODEGEN)
    ip = carica("interfaccia_pubblica_importi", IMPORTI)
    fi = carica("interfaccia_pubblica_firme", FIRME)
    fb = carica("interfaccia_pubblica_firme_binarie", FIRME_BINARIE)
    tr = carica("interfaccia_pubblica_tre_moduli", TRE_MODULI)
    dt = carica("interfaccia_pubblica_transitiva", DIPENDENZA_TRANSITIVA)
    gd = carica("interfaccia_pubblica_diamante", GRAFO_DIAMANTE)
    mr = carica("interfaccia_pubblica_macho", MACHO_REF)
    prodotto = prodotto_seed(si)
    sorgente_libreria = LIBRERIA.read_bytes()
    sorgente_principale = PRINCIPALE.read_bytes()
    sorgente_principale_invertito = PRINCIPALE_INVERTITO.read_bytes()
    sorgente_principale_incrementa = PRINCIPALE_UN_IMPORTO.read_bytes()
    sorgente_principale_raddoppia = ip.sorgente_unico("raddoppia", 21)
    sorgente_libreria_firme = LIBRERIA_FIRME.read_bytes()
    sorgente_principale_costante = PRINCIPALE_COSTANTE.read_bytes()
    sorgente_libreria_binaria = LIBRERIA_FIRME_BINARIE.read_bytes()
    sorgente_principale_somma = PRINCIPALE_SOMMA.read_bytes()

    tali = chiama(prodotto, "TalecInterfacciaPubblica", sorgente_libreria)
    tali_invertita = vi.interfaccia(
        "matematica", ["raddoppia", "incrementa"]
    )
    oggetto_libreria = chiama(
        prodotto, "TalecOggettoLibreriaInterfacciaPubblica", sorgente_libreria
    )
    oggetto_principale = chiama(
        prodotto,
        "TalecOggettoPrincipaleInterfacciaPubblica",
        sorgente_principale,
        tali,
    )
    oggetto_principale_invertito = chiama(
        prodotto,
        "TalecOggettoPrincipaleInterfacciaPubblica",
        sorgente_principale_invertito,
        tali,
    )
    oggetto_principale_incrementa = chiama(
        prodotto,
        "TalecOggettoPrincipaleInterfacciaPubblica",
        sorgente_principale_incrementa,
        tali,
    )
    oggetto_principale_raddoppia = chiama(
        prodotto,
        "TalecOggettoPrincipaleInterfacciaPubblica",
        sorgente_principale_raddoppia,
        tali,
    )
    tali_incrementa = vi.interfaccia("matematica", ["incrementa"])
    tali_raddoppia = vi.interfaccia("matematica", ["raddoppia"])
    if chiama(
        prodotto,
        "TalecOggettoPrincipaleInterfacciaPubblica",
        sorgente_principale_incrementa,
        tali_incrementa,
    ) != oggetto_principale_incrementa or chiama(
        prodotto,
        "TalecOggettoPrincipaleInterfacciaPubblica",
        sorgente_principale_raddoppia,
        tali_raddoppia,
    ) != oggetto_principale_raddoppia:
        print("FAIL: TALI minima non basta al relativo importo", file=sys.stderr)
        return 1
    if chiama(
        prodotto,
        "TalecOggettoPrincipaleInterfacciaPubblica",
        sorgente_principale,
        tali_invertita,
    ) != oggetto_principale or chiama(
        prodotto,
        "TalecOggettoPrincipaleInterfacciaPubblica",
        sorgente_principale_invertito,
        tali_invertita,
    ) != oggetto_principale_invertito:
        print("FAIL: l'ordine dei record TALI influenza il TALO", file=sys.stderr)
        return 1
    macho = chiama(
        prodotto,
        "TaleldInterfacciaPubblica",
        oggetto_libreria,
        oggetto_principale,
    )
    macho_invertito = chiama(
        prodotto,
        "TaleldInterfacciaPubblica",
        oggetto_libreria,
        oggetto_principale_invertito,
    )
    macho_incrementa = chiama(
        prodotto,
        "TaleldInterfacciaPubblica",
        oggetto_libreria,
        oggetto_principale_incrementa,
    )
    macho_raddoppia = chiama(
        prodotto,
        "TaleldInterfacciaPubblica",
        oggetto_libreria,
        oggetto_principale_raddoppia,
    )
    tali_firme = chiama(
        prodotto, "TalecInterfacciaPubblica", sorgente_libreria_firme
    )
    oggetto_libreria_firme = chiama(
        prodotto,
        "TalecOggettoLibreriaInterfacciaPubblica",
        sorgente_libreria_firme,
    )
    oggetto_principale_costante = chiama(
        prodotto,
        "TalecOggettoPrincipaleInterfacciaPubblica",
        sorgente_principale_costante,
        tali_firme,
    )
    macho_costante = chiama(
        prodotto,
        "TaleldInterfacciaPubblica",
        oggetto_libreria_firme,
        oggetto_principale_costante,
    )
    tali_binarie = chiama(
        prodotto, "TalecInterfacciaPubblica", sorgente_libreria_binaria
    )
    oggetto_libreria_binaria = chiama(
        prodotto,
        "TalecOggettoLibreriaInterfacciaPubblica",
        sorgente_libreria_binaria,
    )
    oggetto_principale_somma = chiama(
        prodotto,
        "TalecOggettoPrincipaleInterfacciaPubblica",
        sorgente_principale_somma,
        tali_binarie,
    )
    macho_somma = chiama(
        prodotto,
        "TaleldInterfacciaPubblica",
        oggetto_libreria_binaria,
        oggetto_principale_somma,
    )
    if tali != vi.interfaccia("matematica", ["incrementa", "raddoppia"]):
        print("FAIL: TALI pubblica diversa dall'oracolo Accettato", file=sys.stderr)
        return 1
    if oggetto_libreria != mm.oggetto_libreria():
        print("FAIL: TALO libreria diverso dall'oracolo Accettato", file=sys.stderr)
        return 1
    if oggetto_principale != mm.oggetto_principale():
        print("FAIL: TALO principale diverso dall'oracolo Accettato", file=sys.stderr)
        return 1
    atteso_invertito = cg.oggetto_principale(
        mm, ("raddoppia", "incrementa"), (1, 0)
    )
    if oggetto_principale_invertito != atteso_invertito:
        print("FAIL: TALO invertito diverso dall'oracolo PNT-0333", file=sys.stderr)
        return 1
    atteso_incrementa = ip.oggetto_principale(mm, ("incrementa",))
    atteso_raddoppia = ip.oggetto_principale(mm, ("raddoppia",))
    if (
        oggetto_principale_incrementa != atteso_incrementa
        or oggetto_principale_raddoppia != atteso_raddoppia
        or tuple(
            map(
                len,
                (oggetto_principale_incrementa, oggetto_principale_raddoppia),
            )
        )
        != (261, 260)
    ):
        print("FAIL: TALO a un importo diversi dall'oracolo PNT-0334", file=sys.stderr)
        return 1
    payload_incrementa = struct.pack(
        "<IIIIIIII",
        0xD2800520,
        0x94000003,
        0xD2800030,
        0xD4001001,
        0x91000400,
        0xD65F03C0,
        0x8B000000,
        0xD65F03C0,
    )
    payload_raddoppia = struct.pack(
        "<IIIIIIII",
        0xD28002A0,
        0x94000005,
        0xD2800030,
        0xD4001001,
        0x91000400,
        0xD65F03C0,
        0x8B000000,
        0xD65F03C0,
    )
    if macho_incrementa != ip.immagine_attesa(
        mr, payload_incrementa
    ) or macho_raddoppia != ip.immagine_attesa(mr, payload_raddoppia):
        print("FAIL: Mach-O a un importo diversi dall'oracolo PNT-0334", file=sys.stderr)
        return 1
    if (
        len(macho) != 20480
        or macho[:4] != b"\xcf\xfa\xed\xfe"
        or macho_invertito != macho
    ):
        print("FAIL: collegatore pubblico non produce Mach-O", file=sys.stderr)
        return 1
    payload_costante = struct.pack(
        "<IIIIIIIII",
        0x94000007,
        0xD2800030,
        0xD4001001,
        0x91000400,
        0xD65F03C0,
        0x8B000000,
        0xD65F03C0,
        0xD2800540,
        0xD65F03C0,
    )
    if (
        tali_firme != fi.interfaccia_firme()
        or oggetto_libreria_firme != fi.oggetto_libreria(mm)
        or oggetto_principale_costante != fi.oggetto_principale(mm)
        or macho_costante != fi.immagine_attesa(mr, payload_costante)
        or tuple(
            map(
                len,
                (
                    tali_firme,
                    oggetto_libreria_firme,
                    oggetto_principale_costante,
                ),
            )
        )
        != (108, 258, 259)
    ):
        print("FAIL: firma nullaria pubblica diversa dall'oracolo PNT-0335", file=sys.stderr)
        return 1
    libreria_binaria_attesa, principale_somma_atteso = fb.oggetti(mm)
    payload_somma = struct.pack(
        "<IIIIIIIIIIIII",
        0xD2800280,
        0xD28002C1,
        0x94000009,
        0xD2800030,
        0xD4001001,
        0x91000400,
        0xD65F03C0,
        0x8B000000,
        0xD65F03C0,
        0xD2800540,
        0xD65F03C0,
        0x8B010000,
        0xD65F03C0,
    )
    if (
        tali_binarie != fb.interfaccia()
        or oggetto_libreria_binaria != libreria_binaria_attesa
        or oggetto_principale_somma != principale_somma_atteso
        or macho_somma != fb.immagine_attesa(mr, payload_somma)
        or tuple(
            map(
                len,
                (
                    tali_binarie,
                    oggetto_libreria_binaria,
                    oggetto_principale_somma,
                ),
            )
        )
        != (126, 297, 264)
    ):
        print("FAIL: firma binaria pubblica diversa dall'oracolo PNT-0336", file=sys.stderr)
        return 1

    firma_errata = bytearray(tali_firme)
    firma_errata[72] = 1
    firma_errata[74] = 1
    firma_errata = bytearray(fi.con_crc_tali(firma_errata))
    if codice_tfd1(
        chiama(
            prodotto,
            "TalecOggettoPrincipaleInterfacciaPubblica",
            sorgente_principale_costante,
            bytes(firma_errata),
        )
    ) != "TALE-E-TALEC-INTERFACCIA-TALI-001":
        print("FAIL: arità TALI incoerente non classificata", file=sys.stderr)
        return 1
    sorgente_costante_errato = sorgente_principale_costante.replace(
        b"costante().", b"costante(1)."
    )
    if codice_tfd1(
        chiama(
            prodotto,
            "TalecOggettoPrincipaleInterfacciaPubblica",
            sorgente_costante_errato,
            tali_firme,
        )
    ) != "TALE-E-TALEC-INTERFACCIA-PRINCIPALE-001":
        print("FAIL: argomento spurio nullario non classificato", file=sys.stderr)
        return 1
    firma_binaria_errata = bytearray(tali_binarie)
    firma_binaria_errata[84] = 1
    firma_binaria_errata = bytearray(fb.con_crc(firma_binaria_errata))
    if codice_tfd1(
        chiama(
            prodotto,
            "TalecOggettoPrincipaleInterfacciaPubblica",
            sorgente_principale_somma,
            bytes(firma_binaria_errata),
        )
    ) != "TALE-E-TALEC-INTERFACCIA-TALI-001":
        print("FAIL: arità binaria TALI incoerente non classificata", file=sys.stderr)
        return 1
    sorgente_somma_errato = sorgente_principale_somma.replace(
        b"somma(20, 22).", b"somma(20)."
    )
    if codice_tfd1(
        chiama(
            prodotto,
            "TalecOggettoPrincipaleInterfacciaPubblica",
            sorgente_somma_errato,
            tali_binarie,
        )
    ) != "TALE-E-TALEC-INTERFACCIA-PRINCIPALE-001":
        print("FAIL: argomento mancante binario non classificato", file=sys.stderr)
        return 1

    casi = (
        ("esportazione-duplicata.tale", "TalecInterfacciaPubblica", "LIBRERIA"),
        ("esportazioni-invertite.tale", "TalecInterfacciaPubblica", "LIBRERIA"),
        ("seconda-esportazione-assente.tale", "TalecInterfacciaPubblica", "LIBRERIA"),
    )
    for nome, ingresso, frammento in casi:
        esito = chiama(prodotto, ingresso, (NEGATIVI / nome).read_bytes())
        if codice_tfd1(esito) != f"TALE-E-TALEC-INTERFACCIA-{frammento}-001":
            print(f"FAIL: diagnostica Seed {nome}", file=sys.stderr)
            return 1
    for nome in (
        "composizione-invertita.tale",
        "secondo-uso-assente.tale",
    ):
        esito = chiama(
            prodotto,
            "TalecOggettoPrincipaleInterfacciaPubblica",
            (NEGATIVI / nome).read_bytes(),
            tali,
        )
        if codice_tfd1(esito) != "TALE-E-TALEC-INTERFACCIA-PRINCIPALE-001":
            print(f"FAIL: diagnostica Seed {nome}", file=sys.stderr)
            return 1

    tali_ostile = bytearray(tali)
    tali_ostile[0] = 0
    if codice_tfd1(
        chiama(
            prodotto,
            "TalecOggettoPrincipaleInterfacciaPubblica",
            sorgente_principale,
            bytes(tali_ostile),
        )
    ) != "TALE-E-TALEC-INTERFACCIA-TALI-001":
        print("FAIL: TALI ostile non classificata", file=sys.stderr)
        return 1
    talo_ostile = bytearray(oggetto_libreria)
    talo_ostile[0] = 0
    if codice_tfd1(
        chiama(
            prodotto,
            "TaleldInterfacciaPubblica",
            bytes(talo_ostile),
            oggetto_principale,
        )
    ) != "TALE-E-TALELD-INTERFACCIA-OGGETTI-001":
        print("FAIL: TALO ostile non classificato", file=sys.stderr)
        return 1
    principale_ostile = bytearray(oggetto_principale_invertito)
    struct.pack_into("<I", principale_ostile, 264, 0)
    principale_ostile = bytearray(mm.con_crc(principale_ostile))
    if codice_tfd1(
        chiama(
            prodotto,
            "TaleldInterfacciaPubblica",
            oggetto_libreria,
            bytes(principale_ostile),
        )
    ) != "TALE-E-TALELD-INTERFACCIA-OGGETTI-001":
        print("FAIL: TALO con rilocazione posizionale non classificato", file=sys.stderr)
        return 1
    principale_uno_ostile = bytearray(oggetto_principale_incrementa)
    struct.pack_into("<I", principale_uno_ostile, 224, 1)
    principale_uno_ostile = bytearray(mm.con_crc(principale_uno_ostile))
    if codice_tfd1(
        chiama(
            prodotto,
            "TaleldInterfacciaPubblica",
            oggetto_libreria,
            bytes(principale_uno_ostile),
        )
    ) != "TALE-E-TALELD-INTERFACCIA-OGGETTI-001":
        print("FAIL: TALO parametrico incoerente non classificato", file=sys.stderr)
        return 1
    libreria_firme_ostile = bytearray(oggetto_libreria_firme)
    libreria_firme_ostile[226] = ord("X")
    libreria_firme_ostile = bytearray(mm.con_crc(libreria_firme_ostile))
    principale_costante_ostile = bytearray(oggetto_principale_costante)
    struct.pack_into("<I", principale_costante_ostile, 232, 1)
    principale_costante_ostile = bytearray(mm.con_crc(principale_costante_ostile))
    principale_somma_ostile = bytearray(oggetto_principale_somma)
    struct.pack_into("<I", principale_somma_ostile, 240, 4)
    principale_somma_ostile = bytearray(mm.con_crc(principale_somma_ostile))
    for nome, libreria_bad, principale_bad in (
        (
            "libreria a firme corrotta",
            bytes(libreria_firme_ostile),
            oggetto_principale_costante,
        ),
        (
            "rilocazione nullaria incoerente",
            oggetto_libreria_firme,
            bytes(principale_costante_ostile),
        ),
        (
            "coppia di oggetti incompatibile",
            oggetto_libreria,
            oggetto_principale_costante,
        ),
        (
            "rilocazione binaria incoerente",
            oggetto_libreria_binaria,
            bytes(principale_somma_ostile),
        ),
        (
            "libreria nullaria con principale binario",
            oggetto_libreria_firme,
            oggetto_principale_somma,
        ),
        (
            "libreria binaria con principale nullario",
            oggetto_libreria_binaria,
            oggetto_principale_costante,
        ),
    ):
        if codice_tfd1(
            chiama(
                prodotto,
                "TaleldInterfacciaPubblica",
                libreria_bad,
                principale_bad,
            )
        ) != "TALE-E-TALELD-INTERFACCIA-OGGETTI-001":
            print(f"FAIL: {nome} non classificata", file=sys.stderr)
            return 1

    if verifica_pubblico(
        tali,
        oggetto_libreria,
        oggetto_principale,
        oggetto_principale_invertito,
        macho,
        oggetto_principale_incrementa,
        macho_incrementa,
        sorgente_principale_raddoppia,
        oggetto_principale_raddoppia,
        macho_raddoppia,
        tali_firme,
        oggetto_libreria_firme,
        oggetto_principale_costante,
        macho_costante,
        tali_binarie,
        oggetto_libreria_binaria,
        oggetto_principale_somma,
        macho_somma,
    ):
        return 1
    if verifica_pubblico_minimo(prodotto):
        return 1
    if verifica_pubblico_tre(prodotto, tr, mm, mr):
        return 1
    if verifica_pubblico_transitivo(prodotto, dt, tr, mm, mr):
        return 1
    if verifica_pubblico_diamante(prodotto, gd, dt, mm, mr):
        return 1
    print("OK  quattro piani TALE -> TALI 87 -> TALO 216+260/261/320 -> Mach-O")
    print("OK  costante() -> TALI 108 -> TALO 258+259 -> Mach-O senza argomento X0")
    print("OK  somma(20, 22) -> TALI 126 -> TALO 297+264 -> Mach-O con X0/X1")
    print("OK  TALO distinti con rilocazioni [0,1]/[1,0] -> Mach-O identico")
    print("OK  TALI minima e ordine dei record indipendenti dagli importi")
    print("OK  sorgenti, arità TALI, TALO e coppie incompatibili rifiutati con TFD1")
    print(
        "verifica-interfaccia-pubblica-tale OK "
        "(PNT-0428…PNT-0442 Bozze; PNT-0329…0347 Accettate)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

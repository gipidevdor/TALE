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
        ("talec-ri-minima-backend-e2e", em.emit_talec_ri_minima_backend_e2e),
        ("talec-ri-minima-e2e", em.emit_talec_ri_minima_e2e),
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

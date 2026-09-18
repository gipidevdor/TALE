#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Controllo deterministico della terminologia nella nuova prosa TALE."""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "docs/terminologia/regole-controllo.json"
REPERTORIO = ROOT / "docs/terminologia/REPERTORIO.md"


@dataclass(frozen=True)
class Errore:
    file: str
    riga: int
    messaggio: str


def carica_configurazione() -> dict[str, object]:
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def file_da_controllare(config: dict[str, object]) -> list[Path]:
    esenti = {ROOT / p for p in config["file_esenti"]}
    trovati: set[Path] = set()
    for nome in config["percorsi"]:
        path = ROOT / nome
        if path.is_dir():
            trovati.update(path.rglob("*.md"))
        elif path.is_file():
            trovati.add(path)
    return sorted(path for path in trovati if path not in esenti)


def prosa_per_riga(testo: str, prefissi_esenti: tuple[str, ...]) -> list[str]:
    risultato: list[str] = []
    nel_codice = False
    for originale in testo.splitlines():
        riga = originale
        if riga.lstrip().startswith("```"):
            nel_codice = not nel_codice
            risultato.append("")
            continue
        if (
            nel_codice
            or riga.lstrip().startswith(prefissi_esenti)
            or riga.lstrip().startswith("#")
            or riga.lstrip().startswith("<!--")
        ):
            risultato.append("")
            continue
        riga = re.sub(r"`[^`]*`", "", riga)
        riga = re.sub(r"\[[^\]]*\]\([^)]*\)", "", riga)
        risultato.append(riga)
    return risultato


def schema_termine(termine: str) -> re.Pattern[str]:
    return re.compile(rf"(?<![\w-]){re.escape(termine)}(?![\w-])", re.IGNORECASE)


def analizza_testo(
    nome: str, testo: str, config: dict[str, object]
) -> list[Errore]:
    prefissi = tuple(config["prefissi_riga_esenti"])
    righe = prosa_per_riga(testo, prefissi)
    errori: list[Errore] = []
    for numero, riga in enumerate(righe, 1):
        for termine in config["termini_vietati"]:
            if schema_termine(termine).search(riga):
                errori.append(
                    Errore(nome, numero, f"termine vietato nella nuova prosa: {termine!r}")
                )

        sigle_ammesse = set(config["sigle_ammesse"])
        sigle_ammesse.update(config["sigle_internazionali"])
        for corrispondenza in re.finditer(r"\b[A-ZÀ-Ý]{2,}(?:-[0-9]+)?\b", riga):
            sigla = corrispondenza.group(0)
            base = re.sub(r"-[0-9]+$", "", sigla)
            if sigla not in sigle_ammesse and base not in sigle_ammesse:
                errori.append(
                    Errore(nome, numero, f"sigla non definita o non ammessa: {sigla}")
                )

    prosa = "\n".join(righe)
    for sigla, forma_estesa in config["sigle_internazionali"].items():
        occorrenza = re.search(rf"\b{re.escape(sigla)}\b", prosa)
        if not occorrenza:
            continue
        prima = prosa[: occorrenza.start()].casefold()
        forma_schema = r"\s+".join(re.escape(parola) for parola in forma_estesa.casefold().split())
        if not re.search(forma_schema, prima):
            numero = prosa[: occorrenza.start()].count("\n") + 1
            errori.append(
                Errore(
                    nome,
                    numero,
                    f"sigla {sigla} usata prima della denominazione italiana «{forma_estesa}»",
                )
            )
    return errori


def verifica_repertorio(config: dict[str, object]) -> list[Errore]:
    testo = REPERTORIO.read_text(encoding="utf-8")
    sezioni = re.split(r"(?m)^## ", testo)[1:]
    richiesti = tuple(config["campi_repertorio"])
    errori: list[Errore] = []
    for sezione in sezioni:
        titolo = sezione.splitlines()[0].strip()
        for campo in richiesti:
            if not re.search(rf"(?m)^{re.escape(campo)}", sezione):
                errori.append(
                    Errore(
                        str(REPERTORIO.relative_to(ROOT)),
                        1,
                        f"voce «{titolo}» priva del campo {campo}",
                    )
                )
    if not sezioni:
        errori.append(
            Errore(str(REPERTORIO.relative_to(ROOT)), 1, "repertorio senza voci")
        )
    return errori


def auto_prova(config: dict[str, object]) -> None:
    positivo = "albero sintattico astratto (AST) e rappresentazione intermedia (RI)."
    assert not analizza_testo("positivo.md", positivo, config)
    errori = analizza_testo("negativo.md", "Il frontend produce AST.", config)
    assert any("termine vietato" in errore.messaggio for errore in errori)
    assert any("sigla AST" in errore.messaggio for errore in errori)
    sigla_ignota = analizza_testo("sigla.md", "Formato XYZ non definito.", config)
    assert any("sigla non definita" in errore.messaggio for errore in sigla_ignota)
    eccezione = "Il nome `frontend.seed` resta un identificatore storico."
    assert not analizza_testo("eccezione.md", eccezione, config)


def main() -> int:
    argomenti = argparse.ArgumentParser()
    argomenti.add_argument("--self-test", action="store_true")
    args = argomenti.parse_args()
    config = carica_configurazione()
    if args.self_test:
        auto_prova(config)
        print("OK  prove positive, negative ed eccezioni del controllo terminologico")
        return 0

    errori = verifica_repertorio(config)
    file = file_da_controllare(config)
    for path in file:
        relativo = str(path.relative_to(ROOT))
        errori.extend(analizza_testo(relativo, path.read_text(encoding="utf-8"), config))
    if errori:
        for errore in errori:
            print(f"FAIL {errore.file}:{errore.riga}: {errore.messaggio}", file=sys.stderr)
        return 1
    print(f"OK  terminologia: {len(file)} documenti, repertorio completo, nessun termine vietato")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

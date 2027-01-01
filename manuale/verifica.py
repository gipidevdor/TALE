# SPDX-License-Identifier: Apache-2.0
"""Confronta l’edizione corrente con il compilatore dello stesso ramo."""

import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

from bs4 import BeautifulSoup
from markdown_it import MarkdownIt


BASE = Path(__file__).resolve().parent
RADICE = BASE.parent


def parole_riservate(testo):
    sys.path.insert(0, str(RADICE))
    try:
        from tale.modello import _RISERVATE
    finally:
        sys.path.pop(0)
    parole = testo.split()
    differenza = set(parole) ^ _RISERVATE
    if differenza or len(set(parole)) != len(parole):
        raise ValueError(f"Elenco delle parole riservate duplicato o divergente: {sorted(differenza)}")
    return len(parole)


def produzioni(blocchi):
    """I terminali fra virgolette e le descrizioni fra ? non sono rinvii."""
    testo = re.sub(r'"[^"]*"|\?[^?]*\?', "", "\n".join(blocchi))
    regole = re.findall(r"^(\w+)\s*=", testo, re.MULTILINE)
    nomi = set(regole)
    if len(nomi) != len(regole):
        raise ValueError("Produzione ripetuta nella grammatica.")
    mancanti = (set(re.findall(r"\b\w+\b", testo)) | {"programma"}) - nomi
    if mancanti:
        raise ValueError(f"Produzioni mancanti: {sorted(mancanti)}")
    return len(regole)


def voci_del_sorgente(grammatica, voci):
    """Ogni simbolo della lingua corrente deve portare a una regola dall’indice."""
    termini = set()
    for blocco in grammatica:
        corrente = re.split(r"^storico\s*=", blocco, maxsplit=1, flags=re.MULTILINE)[0]
        for simbolo in re.findall(r'"([^"]+)"', corrente):
            if not simbolo.isdecimal():
                termini.add(simbolo)
    mancanti = termini - voci
    if mancanti:
        raise ValueError(f"Voci della grammatica assenti dall’indice: {sorted(mancanti)}")
    return len(termini)


def verifica(sorgente, attesa, origine):
    prova = subprocess.run(
        [RADICE / "talec", sorgente, "--verifica"], cwd=RADICE,
        capture_output=True, encoding="utf-8", timeout=60,
    )
    if attesa:
        valido = prova.returncode == 1 and not prova.stdout and attesa in prova.stderr
    else:
        valido = prova.returncode == 0
    if not valido:
        raise ValueError(f"{origine}: attesa {attesa or 'verifica riuscita'}, "
                         f"codice {prova.returncode}.\n{prova.stdout}{prova.stderr}")


def controlla():
    versione = json.loads((BASE / "edizioni.json").read_text(encoding="utf-8"))[-1]
    cartella = BASE / versione
    lettore = MarkdownIt().enable("table")
    buoni = rifiuti = 0
    grammatica = []
    voci = set()
    riservate = 0
    for capitolo in sorted(cartella.glob("*.md")):
        testo = capitolo.read_text(encoding="utf-8")
        if capitolo.stem == "indice":
            indice = BeautifulSoup(lettore.render(testo), "html.parser")
            for riga in indice.select("tbody tr"):
                if riga.select_one("td a[href]"):
                    for voce in riga.select("td:first-child code"):
                        voci.update(voce.get_text().split())
        # Un modulo introdotto da «usa» vede soltanto i file dello stesso capitolo.
        with TemporaryDirectory() as lavoro:
            for blocco in lettore.parse(testo):
                if blocco.type != "fence":
                    continue
                forma = blocco.info.strip()
                riga = blocco.map[0] + 1
                origine = f"{capitolo.name}:{riga}"
                if not forma.startswith("tale") and re.search(
                    r"^pubblica funzione\b", blocco.content, re.MULTILINE
                ):
                    raise ValueError(f"{origine}: specifica l’esito del programma con «tale» o «tale rifiuta: …».")
                if forma == "text riservate" and capitolo.stem == "lessico":
                    if riservate:
                        raise ValueError("Elenco delle parole riservate ripetuto.")
                    riservate = parole_riservate(blocco.content)
                if forma == "ebnf" and capitolo.stem == "grammatica":
                    grammatica.append(blocco.content)
                if forma.split()[:1] != ["tale"] or forma == "tale frammento":
                    continue
                if forma != "tale" and not re.fullmatch("tale rifiuta: .+", forma):
                    raise ValueError(f"{origine}: esito atteso sconosciuto.")
                attesa = forma.removeprefix("tale rifiuta: ") if forma != "tale" else ""
                nome = re.search(r"^pubblica funzione (\w+)", blocco.content, re.MULTILINE)
                file = Path(lavoro) / ((nome[1] if nome else "esempio") + ".tale")
                file.write_text(blocco.content, encoding="utf-8")
                verifica(file, attesa, origine)
                if attesa:
                    rifiuti += 1
                else:
                    buoni += 1
    if not riservate:
        raise ValueError("Manca l’elenco delle parole riservate.")
    if not buoni or not rifiuti:
        raise ValueError("Servono sia programmi validi sia esempi respinti.")
    print(f"TALE {versione}: {riservate} parole riservate, {produzioni(grammatica)} produzioni, "
          f"{voci_del_sorgente(grammatica, voci)} simboli indicizzati, "
          f"{buoni} programmi verificati, {rifiuti} rifiuti confermati.")


if __name__ == "__main__":
    controlla()

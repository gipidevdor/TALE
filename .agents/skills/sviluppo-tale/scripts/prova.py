# SPDX-License-Identifier: Apache-2.0
"""Trova le prove direttamente collegate a una modifica di TALE."""

import argparse
import ast
from pathlib import Path
import subprocess
import sys
import unittest


def modifiche():
    def git(*argomenti):
        dati = subprocess.check_output(["git", *argomenti, "-z"])
        return {Path(nome) for nome in dati.decode().split("\0") if nome}

    return git("diff", "--name-only", "HEAD") | git("ls-files", "--others", "--exclude-standard")


def importazioni(albero):
    for nodo in ast.walk(albero):
        # I processi esterni usano il punto di ingresso senza importarlo.
        if isinstance(nodo, ast.Constant) and nodo.value in ("talec", "./talec"):
            yield "tale.comando"
        elif isinstance(nodo, ast.Import):
            for voce in nodo.names:
                yield voce.name
        elif isinstance(nodo, ast.ImportFrom):
            if nodo.module == "tale" or (nodo.level == 1 and not nodo.module):
                for voce in nodo.names:
                    yield "tale." + voce.name
            elif nodo.module:
                yield ("tale." if nodo.level == 1 else "") + nodo.module


def dipendenze(percorso):
    testo = percorso.read_text(encoding="utf-8")
    return set(importazioni(ast.parse(testo, filename=str(percorso))))


def sorgenti_collegati(file, estendi):
    sorgenti = {p.name: p.name for p in file if p.suffix == ".tale"}
    if estendi and sorgenti:
        # Come talec, risolvi «usa» solo fra vicini e per un solo livello.
        from tale.modello import Errore
        from tale.moduli import _apertura

        for cartella in {p.parent for p in file if p.suffix == ".tale"}:
            for fonte in cartella.glob("*.tale"):
                if fonte in file or fonte.is_symlink() or not fonte.is_file():
                    continue
                try:
                    _, nomi = _apertura(fonte.read_bytes())
                except (Errore, UnicodeDecodeError, OSError) as errore:
                    print(f"{fonte}: dipendenze incerte ({errore})", file=sys.stderr)
                    sorgenti[fonte.name] = fonte.name
                    continue
                for nome in nomi:
                    usato = fonte.with_name(nome + ".tale")
                    if usato in file:
                        sorgenti[fonte.name] = f"{fonte.name} → {usato.name}"
                        break
    return sorgenti


def seleziona(file, estendi):
    moduli = {f"tale.{p.stem}" for p in file if p.parent == Path("tale") and p.suffix == ".py"}
    sorgenti = sorgenti_collegati(file, estendi)
    motivi = {nome: nome for nome in moduli}
    if estendi and moduli:
        dipende_da = {"tale." + p.stem: dipendenze(p) for p in Path("tale").glob("*.py")}
        frontiera = moduli
        while frontiera:
            prossimi = set()
            for nome, usati in dipende_da.items():
                comuni = usati & frontiera
                if comuni and nome not in motivi:
                    motivi[nome] = f"{nome} → {motivi[min(comuni)]}"
                    prossimi.add(nome)
            frontiera = prossimi

    for prova in sorted(Path("prove").glob("test_*.py")):
        ragioni = set()
        if prova in file:
            ragioni.add("prova modificata")
        if sorgenti:
            testo = prova.read_text(encoding="utf-8")
            ragioni.update(motivo for nome, motivo in sorgenti.items() if nome in testo)
        if moduli:
            collegati = dipendenze(prova) & motivi.keys()
            ragioni.update(motivi[nome] for nome in (collegati & moduli or collegati))
        if ragioni:
            print(prova, ", ".join(sorted(ragioni)))
            yield prova


def principale():
    argomenti = argparse.ArgumentParser(description=__doc__)
    argomenti.add_argument("percorsi", nargs="*", type=Path, help="file relativi alla radice")
    argomenti.add_argument("--esegui", action="store_true", help="esegui le prove selezionate")
    argomenti.add_argument("--estendi", action="store_true", help="segui gli import indiretti e le direttive usa")
    opzioni = argomenti.parse_args()
    radice = Path.cwd()
    if not (radice / "talec").is_file() or not (radice / "prove").is_dir():
        argomenti.error("esegui dalla radice di TALE")
    sys.path.insert(0, str(radice))
    file = set(opzioni.percorsi) or modifiche()
    scelte = list(seleziona(file, opzioni.estendi))
    if not scelte:
        print("Nessuna prova diretta. Usa la tabella di AGENTS.md.", file=sys.stderr)
        return 2
    sys.stdout.flush()
    if not opzioni.esegui:
        return 0

    caricatore = unittest.TestLoader()
    suite = unittest.TestSuite()
    for prova in scelte:
        casi = caricatore.discover("prove", pattern=prova.name)
        if not casi.countTestCases():
            argomenti.error(f"nessun caso in {prova}")
        suite.addTests(casi)
    esito = unittest.TextTestRunner(verbosity=2).run(suite)
    return int(not esito.wasSuccessful() or esito.testsRun == len(esito.skipped))


if __name__ == "__main__":
    try:
        sys.exit(principale())
    except BrokenPipeError:
        sys.stdout.close()
        sys.exit(1)

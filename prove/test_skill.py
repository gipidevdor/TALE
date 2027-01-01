# SPDX-License-Identifier: Apache-2.0
"""Le istruzioni di sviluppo devono restare eseguibili nella copia corrente."""

import ast
from pathlib import Path
import re
import shlex
import subprocess
import sys
import unittest


RADICE = Path(__file__).resolve().parents[1]
PERCORSO = Path(".agents/skills/sviluppo-tale/SKILL.md")
TESTO = (RADICE / PERCORSO).read_text(encoding="utf-8")
ESEMPI = re.findall(r"(?<!`)`([^`\n]+)`(?!`)", TESTO)


class Skill(unittest.TestCase):
    def test_estensione_dai_moduli_tale_al_chiamante(self):
        comando = [sys.executable, "-B", str(PERCORSO.parent / "scripts/prova.py"),
                   "compilatore/seleziona.tale"]
        dirette = subprocess.check_output(comando, cwd=RADICE, text=True)
        estese = subprocess.check_output(comando + ["--estendi"], cwd=RADICE, text=True)
        self.assertIn("prove/test_seleziona.py", dirette)
        self.assertNotIn("prove/test_flusso.py", dirette)
        self.assertIn("prove/test_flusso.py avvio.tale → seleziona.tale", estese)
        self.assertIn("prove/test_riscontro_scansione.py", estese)
        self.assertNotIn("prove/test_cifre.py", estese)

    def test_selezione_diretta_ed_estesa(self):
        comando = [sys.executable, "-B", str(PERCORSO.parent / "scripts/prova.py"), "tale/registri.py"]
        dirette = subprocess.check_output(comando, cwd=RADICE, text=True)
        estese = subprocess.check_output(comando + ["--estendi"], cwd=RADICE, text=True)
        self.assertIn("prove/test_registri.py", dirette)
        self.assertIn("prove/test_chiamate_native.py", estese)
        self.assertTrue(set(dirette.splitlines()) <= set(estese.splitlines()))

    def test_il_comando_raggiunge_anche_le_prove_a_processi_separati(self):
        comando = [sys.executable, "-B", str(PERCORSO.parent / "scripts/prova.py"), "tale/comando.py"]
        dirette = subprocess.check_output(comando, cwd=RADICE, text=True)
        self.assertIn("prove/test_tale.py tale.comando", dirette)

    def test_richiamo_e_intestazione(self):
        istruzioni = (RADICE / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn(str(PERCORSO), istruzioni)
        apertura, intestazione, _ = TESTO.split("---\n", 2)
        self.assertEqual(apertura, "")
        self.assertRegex(intestazione, rf"(?m)^name: {PERCORSO.parent.name}$")
        self.assertRegex(intestazione, r"(?m)^description: +\S")

    def test_percorsi_locali(self):
        for esempio in ESEMPI:
            if esempio.startswith(("./", ".agents/", "manuale/", "tale/", "prove/",
                                   "compilatore/", "esempi/", "AGENTS.md", "strumenti/")):
                percorso = shlex.split(esempio)[0]
                with self.subTest(percorso=percorso):
                    self.assertTrue((RADICE / percorso).exists(), percorso)

    def test_filtro_seleziona_una_prova(self):
        comandi = [shlex.split(e) for e in ESEMPI if "unittest discover" in e and " -k " in e]
        self.assertTrue(comandi, "Manca un esempio di prova mirata con -k")
        for comando in comandi:
            cartella = RADICE / comando[comando.index("-s") + 1]
            schema = comando[comando.index("-p") + 1]
            filtro = comando[comando.index("-k") + 1]
            with self.subTest(schema=schema, filtro=filtro):
                nomi = [
                    nodo.name
                    for file in cartella.glob(schema)
                    for nodo in ast.walk(ast.parse(file.read_text(encoding="utf-8")))
                    if isinstance(nodo, ast.FunctionDef) and nodo.name.startswith("test_")
                ]
                self.assertTrue(any(filtro in nome for nome in nomi), filtro)

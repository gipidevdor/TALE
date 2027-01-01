<!-- SPDX-License-Identifier: Apache-2.0 -->

# Comporre il manuale

La cartella `manuale` nel ramo `main` conserva i sorgenti delle edizioni.
La pubblicazione usa anche i file del marchio in `docs/identita`. Dalla radice,
con Python 3.9 o successivo, prepara l’ambiente una sola volta.

```sh
python3 -m venv build/venv-manuale
build/venv-manuale/bin/python -m pip install -r manuale/requirements.txt
```

Per ricostruire il sito e controllare i collegamenti usa:

```sh
build/venv-manuale/bin/python -B manuale/verifica.py
build/venv-manuale/bin/python -B manuale/genera.py
python3 -m http.server 8837 --bind 127.0.0.1 --directory build/manuale
```

Apri [la copertina](http://127.0.0.1:8837/). Il generatore ricrea interamente
`build/manuale`. La cartella è riservata all’uscita HTML. Il flusso
[Manuale di TALE](../.github/workflows/manuale.yml) genera e pubblica su
GitHub Pages quando cambiano i sorgenti o il tema su `main`. Scegli GitHub Actions
come origine delle Pages. Il collegamento a GitHub segue `GITHUB_REPOSITORY`.

Consulta [la guida allo sviluppo](0.1.0/sviluppo.md#controllare-la-specifica)
per gli esempi verificabili e la procedura di pubblicazione di una nuova edizione.

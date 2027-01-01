<!-- SPDX-License-Identifier: Apache-2.0 -->

# Comporre il manuale

Il ramo `manuale` conserva i sorgenti delle edizioni. La pubblicazione usa il
contenuto di questo ramo e i file del marchio in `docs/identita`. Dalla radice,
con Python 3.9 o successivo, prepara l’ambiente una sola volta.

```sh
python3 -m venv build/venv-manuale
build/venv-manuale/bin/python -m pip install -r manuale/requirements.txt
```

Per ricostruire il sito e controllare i collegamenti usa:

```sh
build/venv-manuale/bin/python -B manuale/genera.py
python3 -m http.server 8837 --bind 127.0.0.1 --directory build/manuale
```

Apri [la copertina](http://127.0.0.1:8837/). Il generatore ricrea interamente
`build/manuale`. La cartella è riservata all’uscita HTML. Il flusso
[Manuale di TALE](../.github/workflows/manuale.yml) genera e pubblica su
GitHub Pages dopo un aggiornamento del ramo `manuale`. Scegli GitHub Actions
come origine delle Pages. Il collegamento a GitHub segue `GITHUB_REPOSITORY`.

## Preparare un’edizione successiva

1. Copia `manuale/2026` in `manuale/2027` e cambia il titolo in `2027/indice.json`.
   Lascia i capitoli del 2026 nei loro percorsi. Conserva i nomi dei capitoli
   corrispondenti e usa collegamenti Markdown relativi fra capitoli.
2. Scrivi in `2027/edizione.md` le differenze, con un programma minimo ammesso,
   la variazione respinta, la diagnosi attesa e il riferimento alla prova.
   Distingui le regole della lingua dai limiti del compilatore. Indica per
   ogni modifica se un programma precedente cambia valore o richiede una migrazione.
3. Aggiungi `"2027"` in coda a [edizioni.json](edizioni.json). L’ultima voce
   determina il frontespizio alla radice. Ogni edizione ha indice, ricerca
   e collegamenti con il proprio prefisso. Controlla entrambe le copertine,
   l’archivio e la ricerca prima di pubblicare.

Il vecchio prefisso `/01/` conserva i collegamenti alla prima edizione,
compresi i frammenti di sezione. Per le nuove citazioni usa `/2026/`.

Markdown-it-py legge il testo e le tabelle, Pygments distingue le parole
di TALE e i comandi di shell, Jinja2 compone i modelli e Beautiful Soup
controlla pagine e destinazioni. Gli esempi si verificano con il compilatore
della versione descritta. Le pagine usano risorse locali. I caratteri latini
WOFF2 provengono da Fontsource e conservano le rispettive licenze in
[tema/font](tema/font/).

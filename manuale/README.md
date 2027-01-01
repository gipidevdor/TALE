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

## Controllare la specifica

Per verificare gli esempi servono Python 3.9 o successivo e Z3 nel `PATH`.
[Il controllo](verifica.py) prende l’ultima
edizione elencata. Nel Markdown usa questi indicatori dopo i tre accenti gravi.

| Indicatore | Esito atteso |
| --- | --- |
| `tale` | Programma completo che supera `./talec FILE --verifica`. |
| `tale rifiuta: Garanzia violata` | Programma respinto con codice 1, uscita ordinaria vuota e la diagnosi indicata dopo i due punti. |
| `tale frammento` | Estratto che richiede il contesto spiegato nel testo, per esempio un ramo. |
| `ebnf` | Produzione del capitolo sulla grammatica. Ogni nome deve avere una sola definizione. |
| `text riservate` nel lessico | Elenco delle parole riservate, confrontato con quello del lettore. |

Per documentare `usa`, presenta il modulo prima del programma che lo
importa nello stesso capitolo. Il controllo salva ogni programma in una
cartella temporanea con il nome della funzione pubblica. GitHub Pages esegue
la verifica degli esempi prima di pubblicare. Per le edizioni archiviate
usa il compilatore dell’edizione corrispondente.

## Preparare un’edizione successiva

Ogni edizione usa tre numeri separati da punti. Per esempio, per passare
da `0.1.0` a `0.2.0` segui questi passi.

1. Copia `manuale/0.1.0` in `manuale/0.2.0` e cambia il titolo in `0.2.0/indice.json`.
   Lascia i capitoli della versione 0.1.0 nei loro percorsi. Conserva i nomi dei capitoli
   corrispondenti e usa collegamenti Markdown relativi fra capitoli.
2. Scrivi in `0.2.0/edizione.md` le differenze, con un programma minimo ammesso,
   la variazione respinta, la diagnosi attesa e il riferimento alla prova.
   Distingui le regole della lingua dai limiti del compilatore. Indica per
   ogni modifica se un programma precedente cambia valore o richiede una migrazione.
3. Aggiungi `"0.2.0"` in coda a [edizioni.json](edizioni.json). L’ultima voce
   determina il frontespizio alla radice. Ogni edizione ha indice, ricerca
   e collegamenti con il proprio prefisso. Controlla entrambe le copertine,
   l’archivio e la ricerca prima di pubblicare.

I prefissi `/01/` e `/2026/` conservano i collegamenti alla versione 0.1.0,
compresi i frammenti di sezione. Per le nuove citazioni usa `/0.1.0/`.

Markdown-it-py legge il testo e le tabelle, Pygments distingue le parole
di TALE e i comandi di shell, Jinja2 compone i modelli e Beautiful Soup
controlla pagine e destinazioni. Gli esempi si verificano con il compilatore
della versione descritta. Le pagine usano risorse locali. I caratteri latini
WOFF2 provengono da Fontsource e conservano le rispettive licenze in
[tema/font](tema/font/).

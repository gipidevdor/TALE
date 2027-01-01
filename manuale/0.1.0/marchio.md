<!-- SPDX-License-Identifier: Apache-2.0 -->

# Il marchio di TALE

![TALE tra graffe](../../docs/identita/logo.svg)

Nel marchio, due parentesi graffe racchiudono il nome TALE. Sono le stesse
che nel sorgente delimitano la proprietà da dimostrare, come nella clausola
`garantisce { risultato >= 0 }`.
La losanga segna il centro della composizione. Per l’avatar usa la sola
T tra graffe e lascia visibile lo spazio avorio anche nel ritaglio circolare.

![La T tra graffe](../../docs/identita/simbolo.svg)

Il frontespizio riprende la tradizione tipografica di Parma. Le quattro
maiuscole si ispirano ai caratteri di Giambattista Bodoni. Osserva la T
del frontespizio. Il tratto verticale è largo, mentre i brevi tratti alle estremità
sono sottili. In tipografia questi tratti terminali si chiamano **grazie**.
Ai lati della losanga, due filetti richiamano il tricolore.

## File del marchio

Scegli il formato in base alla destinazione. Per una pagina che si adatta
alla larghezza dello schermo usa il file SVG. Il disegno conserva i contorni
anche quando lo ingrandisci. Per un servizio che richiede un’immagine di
dimensioni prestabilite scegli il PNG e controlla le misure nella tabella.
La prima misura indica la larghezza in pixel, la seconda l’altezza.

Prima di riusare il nome o il simbolo, consulta la sezione 6 della
[licenza Apache 2.0](../../LICENSE). Il permesso che la licenza concede
per i marchi si limita agli usi ragionevoli e consueti necessari per indicare
l’origine dell’opera e riprodurre gli [avvisi](../../NOTICE).

| Uso | Formati |
| --- | --- |
| Copertina del README | [Logo tra graffe](../../docs/identita/logo.svg) · [PNG](../../docs/identita/logo.png) · 2172 × 724 |
| Licenza del progetto | [Badge Apache 2.0](../../docs/identita/licenza.svg) · 202 × 36 |
| Simbolo del linguaggio | [SVG](../../docs/identita/simbolo.svg) · [PNG 1024 × 1024](../../docs/identita/simbolo.png) |
| Frontespizio con fregio | [SVG](../../docs/identita/frontespizio.svg) · [PNG originale](../../docs/identita/tale.png) · 2172 × 724 |
| Anteprima social del repository | [SVG](../../docs/identita/sociale.svg) · [PNG per GitHub](../../docs/identita/sociale.png) · 1280 × 640 |
| Badge per i progetti scritti in TALE | [SVG](../../docs/identita/badge.svg) · [PNG](../../docs/identita/badge.png) · 154 × 32 |
| Anteprima con fregio | [SVG](../../docs/identita/github.svg) · [PNG](../../docs/identita/github.png) · 1280 × 640 |
| Marchio su fondo chiaro | [SVG](../../docs/identita/tale.svg) · [PNG trasparente](../../docs/identita/marchio.png) |
| Marchio su fondo scuro | [SVG avorio](../../docs/identita/tale-negativo.svg) |
| Stampa | [PDF vettoriale](../../docs/identita/tale.pdf) |
| Iniziale con fregio | [SVG](../../docs/identita/iniziale.svg) · [PNG 1024 × 1024](../../docs/identita/avatar.png) |
| Icona del browser | [SVG](../../docs/identita/favicon.svg) · [ICO da 16 a 256 px](../../docs/identita/favicon.ico) |
| Schermata Home | [PNG 180 × 180](../../docs/identita/apple-touch-icon.png) |

![La T di TALE](../../docs/identita/iniziale.svg)

Nell’icona che compare sulla scheda del browser, detta anche *favicon*,
le aste sono più spesse. A 16 pixel questa correzione rende l’iniziale
leggibile anche quando il fregio si distingue appena.

## Badge per GitHub

[![Scritto in TALE](../../docs/identita/badge.svg)](../../compilatore/avvio.tale)

Per usarlo in un altro progetto, copia [badge.svg](../../docs/identita/badge.svg) nella cartella
`docs/` e inserisci questa riga nel README. Sostituisci `esempi/` con il
percorso dei tuoi sorgenti.

```md
[![Scritto in TALE](docs/badge.svg)](esempi/)
```

Il badge nel README di TALE apre il nucleo di avvio. Il disegno del badge è contenuto interamente nel file SVG.
Dopo averlo scaricato puoi visualizzarlo anche senza connessione.
Il collegamento si trova nel testo Markdown che avvolge l’immagine.
Per farlo puntare a un singolo esempio, sostituisci `esempi/` con il
percorso del relativo file `.tale`.

## Frontespizio e anteprima

La larghezza del frontespizio è pari a tre volte la sua altezza. Nella versione vettoriale le lettere e il
fregio sono tracciati su un fondo avorio uniforme. Il file PNG originale
conserva la grana della carta. Per i collegamenti condivisi su GitHub
usa `sociale.png`, con proporzioni 2∶1 e il titolo «Programmare in italiano».

Per aggiornare l’anteprima, apri il terminale nella cartella principale del
progetto e usa il comando `rsvg-convert` della libreria librsvg. I comandi
seguenti scrivono i file PNG accanto ai corrispondenti sorgenti SVG.
Nel file vettoriale il nome TALE è già disegnato mediante tracciati.
Per comporre il sottotitolo usa Georgia. Per il testo del badge usa Verdana.
Se il programma di esportazione sostituisce uno di questi caratteri,
confronta il risultato con l’anteprima originale prima di distribuirlo.

```sh
rsvg-convert docs/identita/logo.svg -o docs/identita/logo.png
rsvg-convert -w 1024 docs/identita/simbolo.svg -o docs/identita/simbolo.png
rsvg-convert docs/identita/badge.svg -o docs/identita/badge.png
rsvg-convert docs/identita/sociale.svg -o docs/identita/sociale.png
rsvg-convert docs/identita/github.svg -o docs/identita/github.png
```

## Composizione

Per i titoli scegli il carattere Bodoni Moda nel peso Regular. Per stabilire quanto spazio lasciare
intorno al marchio, misura la T dopo aver scelto le dimensioni definitive.
Se, per esempio, la T è alta 80 pixel, lascia almeno 40 pixel liberi su
ciascun lato. Mantieni il verde a sinistra e il rosso a destra sia nella
versione con le graffe sia in quella con i filetti.

| Carta avorio | Inchiostro | Verde bosco | Rosso granata |
| --- | --- | --- | --- |
| `#FAF7EF` | `#23211D` | `#244E3D` | `#862F2C` |

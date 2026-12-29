<!-- SPDX-License-Identifier: Apache-2.0 -->

# Il marchio di TALE

![TALE tra graffe](logo.svg)

Le graffe racchiudono il nome come in `garantisce { risultato >= 0 }`.
La losanga segna il centro della composizione. Per l’avatar usa la sola
T tra graffe e lascia visibile lo spazio avorio anche nel ritaglio circolare.

<img src="simbolo.svg" width="160" alt="La T tra graffe">

Il frontespizio riprende la tradizione tipografica di Parma. Le quattro maiuscole, ispirate ai caratteri di Giambattista Bodoni, alternano aste robuste e grazie sottili. Due filetti ai lati di una losanga richiamano il tricolore.

## File del marchio

Prima di riusare il nome o il simbolo, consulta la sezione 6 della
[licenza Apache 2.0](../../LICENSE). Il permesso che la licenza concede
per i marchi si limita agli usi ragionevoli e consueti necessari per indicare
l’origine dell’opera e riprodurre gli [avvisi](../../NOTICE).

| Uso | Formati |
| --- | --- |
| Copertina del README | [Logo tra graffe](logo.svg) · [PNG](logo.png) · 2172 × 724 |
| Licenza del progetto | [Badge Apache 2.0](licenza.svg) · 202 × 36 |
| Simbolo del linguaggio | [SVG](simbolo.svg) · [PNG 1024 × 1024](simbolo.png) |
| Frontespizio con fregio | [SVG](frontespizio.svg) · [PNG originale](tale.png) · 2172 × 724 |
| Anteprima social del repository | [SVG](sociale.svg) · [PNG per GitHub](sociale.png) · 1280 × 640 |
| Badge per i progetti scritti in TALE | [SVG](badge.svg) · [PNG](badge.png) · 154 × 32 |
| Anteprima con fregio | [SVG](github.svg) · [PNG](github.png) · 1280 × 640 |
| Marchio su fondo chiaro | [SVG](tale.svg) · [PNG trasparente](marchio.png) |
| Marchio su fondo scuro | [SVG avorio](tale-negativo.svg) |
| Stampa | [PDF vettoriale](tale.pdf) |
| Iniziale con fregio | [SVG](iniziale.svg) · [PNG 1024 × 1024](avatar.png) |
| Icona del browser | [SVG](favicon.svg) · [ICO da 16 a 256 px](favicon.ico) |
| Schermata Home | [PNG 180 × 180](apple-touch-icon.png) |

<img src="iniziale.svg" width="128" alt="La T di TALE">

Nella favicon le aste sono più spesse per mantenere leggibile l’iniziale anche a 16 pixel.

## Badge per GitHub

[![Scritto in TALE](badge.svg)](../../compilatore/avvio.tale)

Per usarlo in un altro progetto, copia [badge.svg](badge.svg) nella cartella
`docs/` e inserisci questa riga nel README. Sostituisci `esempi/` con il
percorso dei tuoi sorgenti.

```md
[![Scritto in TALE](docs/badge.svg)](esempi/)
```

Il badge nel README di TALE apre il nucleo di avvio. Il file è autonomo
e si può visualizzare anche senza una connessione.

## Frontespizio e anteprima

Il frontespizio ha proporzioni 3∶1. Nella versione vettoriale le lettere e il
fregio sono tracciati su un fondo avorio uniforme. La versione originale
in PNG conserva la grana della carta. Per i collegamenti condivisi su GitHub
usa `sociale.png`, con proporzioni 2∶1 e il titolo «Programmare in italiano».

Per esportare una nuova anteprima dalla radice del progetto usa
`rsvg-convert` di librsvg.
Il nome TALE è tracciato in vettoriale. Il sottotitolo usa Georgia e il badge usa Verdana.

```sh
rsvg-convert docs/identita/logo.svg -o docs/identita/logo.png
rsvg-convert -w 1024 docs/identita/simbolo.svg -o docs/identita/simbolo.png
rsvg-convert docs/identita/badge.svg -o docs/identita/badge.png
rsvg-convert docs/identita/sociale.svg -o docs/identita/sociale.png
rsvg-convert docs/identita/github.svg -o docs/identita/github.png
```

## Composizione

Per i titoli usa Bodoni Moda Regular. Lascia intorno al marchio orizzontale almeno metà dell’altezza della T. Usa il verde a sinistra e il rosso a destra per le graffe o i filetti.

| Carta avorio | Inchiostro | Verde bosco | Rosso granata |
| --- | --- | --- | --- |
| `#FAF7EF` | `#23211D` | `#244E3D` | `#862F2C` |

<!--
SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
SPDX-License-Identifier: BSD-3-Clause
-->

# Asset grafici TALE

Bundle manifesto per README, social e marchio. Stile unico: hero cream.

**Perché è fatto così:** [`RATIONALE-ESTETICA.md`](RATIONALE-ESTETICA.md)
(origine dal hero, palette, semiotica del punto, regole per nuove lastre).

## File

| File | Ruolo | Dimensioni |
| :--- | :--- | :--- |
| [`tale-hero.svg`](tale-hero.svg) / [`tale-hero.png`](tale-hero.png) | Hero README | 1600×900 |
| [`tale-og.svg`](tale-og.svg) / [`tale-og.png`](tale-og.png) | Open Graph / anteprima social | 1200×630 |
| [`tale-square.svg`](tale-square.svg) / [`tale-square.png`](tale-square.png) | Avatar / lastra quadrata | 1080×1080 |
| [`tale-banner.svg`](tale-banner.svg) / [`tale-banner.png`](tale-banner.png) | Banner orizzontale | 1500×500 |
| [`tale-mark.svg`](tale-mark.svg) / [`tale-mark.png`](tale-mark.png) | Marchio compatto | 512×512 |

Fonte preferita: SVG. PNG = raster di supporto (Pillow).

## Stile

Palette e typeface del manifesto originale: fondo `#f4ebd8`, inchiostro
`#1a1510`, accento `#0b3d91`, Georgia / Times serif (fallback Liberation /
DejaVu Serif in raster Linux), filetti tipografici, copy
«italiano tecnico normato · …» e «periodo · punto · norma».

L’unica modifica intenzionale rispetto al hero pre-artwork #29 è la
**grandezza del testo** sul hero (wordmark / tagline / footer più grandi;
filetti riposizionati di conseguenza). Le lastre og / square / banner / mark
sono **varianti di formato** dello stesso manifesto: nessuna variante dark,
nessun redesign di palette o typeface.

## Rigenerare i PNG

```bash
python3 -m pip install --user pillow   # se manca
python3 strumenti/rasterizza-hero.py
```

Su macOS, se `python3` di sistema non vede Pillow, usare il Python di Xcode:

```bash
/Applications/Xcode.app/Contents/Developer/usr/bin/python3 -m pip install --user pillow
/Applications/Xcode.app/Contents/Developer/usr/bin/python3 strumenti/rasterizza-hero.py
```

Lo script scrive tutte e cinque le lastre PNG sotto `docs/assets/`.
Il PNG hero di riferimento è tipicamente rasterizzato su macOS con Georgia;
su Linux (Liberation/DejaVu) usare `--skip-hero` per non sovrascrivere
`tale-hero.png` nel deposito:

```bash
python3 strumenti/rasterizza-hero.py --skip-hero
```

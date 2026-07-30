<!--
SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
SPDX-License-Identifier: BSD-3-Clause
-->

# Asset grafici TALE

Hero manifesto per il README GitHub.

## File

| File | Ruolo | Dimensioni |
| :--- | :--- | :--- |
| [`tale-hero.svg`](tale-hero.svg) | Fonte hero (README) | 1600×900 |
| [`tale-hero.png`](tale-hero.png) | Raster (embedding / fallback) | 1600×900 |

## Stile

Palette e typeface del manifesto originale: fondo `#f4ebd8`, inchiostro
`#1a1510`, accento `#0b3d91`, Georgia / Times serif, filetti tipografici,
copy «italiano tecnico normato · …» e «periodo · punto · norma».

L’unica modifica intenzionale rispetto al hero pre-artwork #29 è la
**grandezza del testo** (wordmark / tagline / footer più grandi; filetti
riposizionati di conseguenza). Nessuna variante dark, nessun redesign di
palette o typeface.

## Rigenerare il PNG

```bash
python3 -m pip install --user pillow   # se manca
python3 strumenti/rasterizza-hero.py
```

Su macOS, se `python3` di sistema non vede Pillow, usare il Python di Xcode:

```bash
/Applications/Xcode.app/Contents/Developer/usr/bin/python3 -m pip install --user pillow
/Applications/Xcode.app/Contents/Developer/usr/bin/python3 strumenti/rasterizza-hero.py
```

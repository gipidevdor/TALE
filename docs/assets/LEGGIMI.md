<!--
SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
SPDX-License-Identifier: BSD-3-Clause
-->

# Asset grafici TALE

Set hero / social per README GitHub e anteprima Open Graph.

## File

| File | Ruolo | Dimensioni |
| :--- | :--- | :--- |
| [`tale-hero.svg`](tale-hero.svg) | Fonte hero **light** (README) | 1280×640 |
| [`tale-hero-dark.svg`](tale-hero-dark.svg) | Hero **dark** (`prefers-color-scheme`) | 1280×640 |
| [`tale-hero.png`](tale-hero.png) | Raster light (embedding / fallback) | 1280×640 |
| [`tale-hero-dark.png`](tale-hero-dark.png) | Raster dark | 1280×640 |
| [`tale-og.png`](tale-og.png) | Anteprima **Open Graph** / social GitHub (dark) | 1280×640 |

## Caratteristiche GitHub sfruttate

1. **Open Graph / Social preview** — canvas **1280×640**. Caricare
   `tale-og.png` in *Settings → General → Social preview* del repository
   per l’unfurl di link e card repository.
2. **README hero** — SVG in cima al README; variante dark via
   `<picture>` + `prefers-color-scheme` (tema GitHub chiaro/scuro).
3. **Alt text** — descrive linguaggio + toolchain e la catena di compilazione.
4. **Coerenza badge** — accento `#0b3d91` allineato al badge licenza del README.

## Copy sull’immagine

- **TALE.** — wordmark
- **Linguaggio e toolchain** — cosa è lo strumento (non un’app generica)
- **italiano tecnico normato · compilato · tipizzato · memory-safe**
- Catena: `TALE → TALE-0 → RI → AArch64 → TALO → Mach-O`
- Piattaforma / strumenti: `Apple Silicon · taleas · taleld · Seed`

## Rigenerare i PNG

Fonte editabile: gli SVG. I PNG si rigenerano con:

```bash
# macOS con Xcode / Pillow installato per quel Python:
python3 -m pip install --user pillow   # se manca
python3 strumenti/rasterizza-hero.py
```

Su macOS, se `python3` di sistema non vede Pillow, usare il Python di Xcode:

```bash
/Applications/Xcode.app/Contents/Developer/usr/bin/python3 -m pip install --user pillow
/Applications/Xcode.app/Contents/Developer/usr/bin/python3 strumenti/rasterizza-hero.py
```

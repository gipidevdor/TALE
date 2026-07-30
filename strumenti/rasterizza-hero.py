#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
# SPDX-License-Identifier: BSD-3-Clause
"""Rasterizza docs/assets/tale-hero.svg (stile manifesto cream/Georgia) a PNG 1600×900.

Allinea colori, typeface e layout all'SVG; le misure di testo seguono la
versione size-up (wordmark/tagline/footer più grandi rispetto al hero
pre-artwork #29).
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1600, 900
ROOT = Path(__file__).resolve().parents[1] / "docs" / "assets"

# Palette manifesto (pre-#29)
BG = (244, 235, 216)  # #f4ebd8
INK = (26, 21, 16)  # #1a1510
ACCENT = (11, 61, 145)  # #0b3d91
MUTED = (92, 83, 70)  # #5c5346

GEORGIA_BOLD = [
    "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
    "/Library/Fonts/Georgia Bold.ttf",
]
GEORGIA = [
    "/System/Library/Fonts/Supplemental/Georgia.ttf",
    "/Library/Fonts/Georgia.ttf",
]


def load_font(paths: list[str], size: int) -> ImageFont.ImageFont:
    for path in paths:
        p = Path(path)
        if not p.exists():
            continue
        try:
            return ImageFont.truetype(str(p), size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def center_text(
    draw: ImageDraw.ImageDraw,
    y: int,
    text: str,
    font: ImageFont.ImageFont,
    fill: tuple[int, int, int],
    *,
    tracking: float = 0.0,
) -> None:
    """Disegna testo centrato; tracking è frazione della dimensione del font (em)."""
    if tracking == 0.0:
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        draw.text(((W - tw) / 2, y), text, font=font, fill=fill)
        return

    size = getattr(font, "size", 12)
    gap = size * tracking
    widths: list[float] = []
    for ch in text:
        bbox = draw.textbbox((0, 0), ch, font=font)
        widths.append(float(bbox[2] - bbox[0]))
    total = sum(widths) + gap * max(0, len(text) - 1)
    x = (W - total) / 2
    for ch, cw in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill)
        x += cw + gap


def main() -> None:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    # Filetti sopra/sotto il wordmark (allineati all'SVG size-up)
    draw.line((600, 230, 1000, 230), fill=INK, width=2)
    draw.line((600, 470, 1000, 470), fill=INK, width=2)

    font_title = load_font(GEORGIA_BOLD, 230)
    font_tag = load_font(GEORGIA, 34)
    font_foot = load_font(GEORGIA, 24)

    # Wordmark TALE. — tracking ~0.12em; punto accento blu
    tale = "TALE"
    gap = 230 * 0.12
    widths = []
    for ch in tale:
        bbox = draw.textbbox((0, 0), ch, font=font_title)
        widths.append(float(bbox[2] - bbox[0]))
    dot_bbox = draw.textbbox((0, 0), ".", font=font_title)
    dot_w = float(dot_bbox[2] - dot_bbox[0])
    total = sum(widths) + gap * len(tale) + dot_w  # gap anche prima del punto
    x = (W - total) / 2
    # Baseline SVG y=420 ≈ top di testo Pillow: stima ascent
    ascent, _ = font_title.getmetrics()
    y_title = 420 - ascent
    for ch, cw in zip(tale, widths):
        draw.text((x, y_title), ch, font=font_title, fill=INK)
        x += cw + gap
    draw.text((x, y_title), ".", font=font_title, fill=ACCENT)

    tag = "italiano tecnico normato · compilato · tipizzato · sicuro nella memoria"
    ascent_tag, _ = font_tag.getmetrics()
    center_text(draw, 545 - ascent_tag, tag, font_tag, INK, tracking=0.05)

    foot = "periodo · punto · norma"
    ascent_foot, _ = font_foot.getmetrics()
    center_text(draw, 615 - ascent_foot, foot, font_foot, MUTED, tracking=0.18)

    out = ROOT / "tale-hero.png"
    img.save(out, format="PNG", optimize=True)
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()

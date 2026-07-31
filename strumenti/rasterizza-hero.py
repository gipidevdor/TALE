#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
# SPDX-License-Identifier: BSD-3-Clause
"""Rasterizza il bundle manifesto TALE (hero + og + square + banner + mark).

Allinea colori e typeface agli SVG in docs/assets/: fondo cream, inchiostro,
punto accento blu, Georgia (fallback Liberation/DejaVu Serif su Linux).
L'hero resta size-up rispetto al pre-artwork #29; le altre lastre sono
varianti di formato, non un redesign di palette.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1] / "docs" / "assets"

# Palette manifesto (pre-#29 / hero corrente)
BG = (244, 235, 216)  # #f4ebd8
INK = (26, 21, 16)  # #1a1510
ACCENT = (11, 61, 145)  # #0b3d91
MUTED = (92, 83, 70)  # #5c5346

GEORGIA_BOLD = [
    "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
    "/Library/Fonts/Georgia Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
]
GEORGIA = [
    "/System/Library/Fonts/Supplemental/Georgia.ttf",
    "/Library/Fonts/Georgia.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf",
]

TAG = "italiano tecnico normato · compilato · tipizzato · sicuro nella memoria"
FOOT = "periodo · punto · norma"


@dataclass(frozen=True)
class Lastra:
    name: str
    width: int
    height: int
    title_size: int
    tag_size: int
    foot_size: int
    rule_half: int
    y_rule_top: int
    y_title_baseline: int
    y_rule_bot: int
    y_tag_baseline: int
    y_foot_baseline: int
    # Se True, tagline su due righe (square).
    tag_split: bool = False


LASTRE: tuple[Lastra, ...] = (
    Lastra(
        name="tale-hero",
        width=1600,
        height=900,
        title_size=230,
        tag_size=34,
        foot_size=24,
        rule_half=200,
        y_rule_top=230,
        y_title_baseline=420,
        y_rule_bot=470,
        y_tag_baseline=545,
        y_foot_baseline=615,
    ),
    Lastra(
        name="tale-og",
        width=1200,
        height=630,
        title_size=168,
        tag_size=24,
        foot_size=18,
        rule_half=180,
        y_rule_top=155,
        y_title_baseline=300,
        y_rule_bot=340,
        y_tag_baseline=400,
        y_foot_baseline=455,
    ),
    Lastra(
        name="tale-square",
        width=1080,
        height=1080,
        title_size=200,
        tag_size=26,
        foot_size=20,
        rule_half=240,
        y_rule_top=330,
        y_title_baseline=530,
        y_rule_bot=580,
        y_tag_baseline=660,
        y_foot_baseline=775,
        tag_split=True,
    ),
    Lastra(
        name="tale-banner",
        width=1500,
        height=500,
        title_size=150,
        tag_size=22,
        foot_size=18,
        rule_half=230,
        y_rule_top=120,
        y_title_baseline=255,
        y_rule_bot=290,
        y_tag_baseline=350,
        y_foot_baseline=400,
    ),
    Lastra(
        name="tale-mark",
        width=512,
        height=512,
        title_size=108,
        tag_size=0,
        foot_size=16,
        rule_half=136,
        y_rule_top=185,
        y_title_baseline=290,
        y_rule_bot=320,
        y_tag_baseline=0,
        y_foot_baseline=375,
    ),
)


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
    canvas_w: int,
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
        draw.text(((canvas_w - tw) / 2, y), text, font=font, fill=fill)
        return

    size = getattr(font, "size", 12)
    gap = size * tracking
    widths: list[float] = []
    for ch in text:
        bbox = draw.textbbox((0, 0), ch, font=font)
        widths.append(float(bbox[2] - bbox[0]))
    total = sum(widths) + gap * max(0, len(text) - 1)
    x = (canvas_w - total) / 2
    for ch, cw in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill)
        x += cw + gap


def draw_wordmark(
    draw: ImageDraw.ImageDraw,
    canvas_w: int,
    y_baseline: int,
    font: ImageFont.ImageFont,
    title_size: int,
) -> None:
    tale = "TALE"
    gap = title_size * 0.12
    widths: list[float] = []
    for ch in tale:
        bbox = draw.textbbox((0, 0), ch, font=font)
        widths.append(float(bbox[2] - bbox[0]))
    dot_bbox = draw.textbbox((0, 0), ".", font=font)
    dot_w = float(dot_bbox[2] - dot_bbox[0])
    total = sum(widths) + gap * len(tale) + dot_w
    x = (canvas_w - total) / 2
    ascent, _ = font.getmetrics()
    y_title = y_baseline - ascent
    for ch, cw in zip(tale, widths):
        draw.text((x, y_title), ch, font=font, fill=INK)
        x += cw + gap
    draw.text((x, y_title), ".", font=font, fill=ACCENT)


def rasterizza(lastra: Lastra) -> Path:
    img = Image.new("RGB", (lastra.width, lastra.height), BG)
    draw = ImageDraw.Draw(img)
    cx = lastra.width // 2

    draw.line(
        (cx - lastra.rule_half, lastra.y_rule_top, cx + lastra.rule_half, lastra.y_rule_top),
        fill=INK,
        width=2,
    )
    draw.line(
        (cx - lastra.rule_half, lastra.y_rule_bot, cx + lastra.rule_half, lastra.y_rule_bot),
        fill=INK,
        width=2,
    )

    font_title = load_font(GEORGIA_BOLD, lastra.title_size)
    draw_wordmark(draw, lastra.width, lastra.y_title_baseline, font_title, lastra.title_size)

    if lastra.tag_size > 0:
        font_tag = load_font(GEORGIA, lastra.tag_size)
        ascent_tag, _ = font_tag.getmetrics()
        if lastra.tag_split:
            line1 = "italiano tecnico normato"
            line2 = "compilato · tipizzato · sicuro nella memoria"
            center_text(
                draw,
                lastra.width,
                lastra.y_tag_baseline - ascent_tag,
                line1,
                font_tag,
                INK,
                tracking=0.05,
            )
            font_tag2 = load_font(GEORGIA, max(1, lastra.tag_size - 4))
            ascent2, _ = font_tag2.getmetrics()
            center_text(
                draw,
                lastra.width,
                lastra.y_tag_baseline + 45 - ascent2,
                line2,
                font_tag2,
                INK,
                tracking=0.05,
            )
        else:
            center_text(
                draw,
                lastra.width,
                lastra.y_tag_baseline - ascent_tag,
                TAG,
                font_tag,
                INK,
                tracking=0.05,
            )

    if lastra.foot_size > 0:
        font_foot = load_font(GEORGIA, lastra.foot_size)
        ascent_foot, _ = font_foot.getmetrics()
        center_text(
            draw,
            lastra.width,
            lastra.y_foot_baseline - ascent_foot,
            FOOT,
            font_foot,
            MUTED,
            tracking=0.18,
        )

    out = ROOT / f"{lastra.name}.png"
    img.save(out, format="PNG", optimize=True)
    return out


def main(argv: list[str] | None = None) -> None:
    import sys

    args = list(sys.argv[1:] if argv is None else argv)
    skip_hero = "--skip-hero" in args
    for lastra in LASTRE:
        if skip_hero and lastra.name == "tale-hero":
            print(f"skip {lastra.name}.png (--skip-hero)")
            continue
        out = rasterizza(lastra)
        print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()

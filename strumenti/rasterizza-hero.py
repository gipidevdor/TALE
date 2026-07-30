#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
# SPDX-License-Identifier: BSD-3-Clause
"""Rasterizza l'artwork hero/OG TALE a 1280×640 (allineato agli SVG in docs/assets/)."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 640
ROOT = Path(__file__).resolve().parents[1] / "docs" / "assets"

BOLD = [
    "/System/Library/Fonts/Supplemental/Arial Black.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
]
REGULAR = [
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial.ttf",
]
MONO = [
    "/System/Library/Fonts/Menlo.ttc",
    "/System/Library/Fonts/Supplemental/Courier New Bold.ttf",
]


def load_font(paths: list[str], size: int, index: int = 0) -> ImageFont.ImageFont:
    for path in paths:
        p = Path(path)
        if not p.exists():
            continue
        try:
            if p.suffix.lower() == ".ttc":
                return ImageFont.truetype(str(p), size=size, index=index)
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
) -> None:
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) / 2, y), text, font=font, fill=fill)


def render(mode: str, out: Path) -> None:
    if mode == "light":
        bg = (238, 241, 246)
        bar = (11, 61, 145)
        title_c = (10, 22, 40)
        accent = (11, 61, 145)
        sub = (10, 22, 40)
        meta = (42, 53, 72)
        chain = (10, 22, 40)
        foot = (61, 74, 92)
        rule = (11, 61, 145)
    else:
        bg = (10, 22, 40)
        bar = (91, 141, 239)
        title_c = (240, 244, 250)
        accent = (91, 141, 239)
        sub = (240, 244, 250)
        meta = (168, 180, 196)
        chain = (226, 232, 240)
        foot = (138, 151, 168)
        rule = (91, 141, 239)

    img = Image.new("RGB", (W, H), bg)
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 0, 18, H), fill=bar)

    font_title = load_font(BOLD, 176)
    font_sub = load_font(BOLD, 44)
    font_meta = load_font(REGULAR, 32)
    font_chain = load_font(MONO, 28)
    font_foot = load_font(REGULAR, 26)

    tale = "TALE"
    bbox = draw.textbbox((0, 0), tale, font=font_title)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x0 = (W - tw) / 2 - 12
    y0 = 72
    draw.text((x0, y0), tale, font=font_title, fill=title_c)
    dot_r = 16
    dot_x = x0 + tw + 8
    dot_y = y0 + th - dot_r * 2 - 6
    draw.ellipse((dot_x, dot_y, dot_x + dot_r * 2, dot_y + dot_r * 2), fill=accent)

    center_text(draw, 290, "Linguaggio e toolchain", font_sub, sub)
    center_text(
        draw,
        352,
        "italiano tecnico normato · compilato · tipizzato · memory-safe",
        font_meta,
        meta,
    )

    draw.line((220, 420, 1060, 420), fill=rule, width=3)
    center_text(
        draw,
        450,
        "TALE → TALE-0 → RI → AArch64 → TALO → Mach-O",
        font_chain,
        chain,
    )
    center_text(draw, 520, "Apple Silicon · taleas · taleld · Seed", font_foot, foot)

    img.save(out, format="PNG", optimize=True)
    print(f"wrote {out} ({out.stat().st_size} bytes)")


def main() -> None:
    render("light", ROOT / "tale-hero.png")
    render("dark", ROOT / "tale-hero-dark.png")
    render("dark", ROOT / "tale-og.png")


if __name__ == "__main__":
    main()

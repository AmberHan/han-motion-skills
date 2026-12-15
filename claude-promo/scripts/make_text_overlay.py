#!/usr/bin/env python3
"""Generate per-shot text overlay PNGs for assemble_arc.py (text_dir).

Input JSON: a list of shots, e.g.
  [
    {"id": "s01", "title": "江城 · 晨光", "subtitle": "RIVER CITY AT DAWN"},
    {"id": "finale", "title": "江城", "style": "finale"}
  ]

Output: <out>/<id>.png, transparent 1920x1080, white serif text centered at
the top (title ~4.5% of frame height, subtitle ~1.8% letter-spaced caps,
finale ~9%), soft shadow + optional top gradient so text stays readable on
light backgrounds. assemble_arc.py overlays these with `overlay=0:0`.

Usage:
  python3 scripts/make_text_overlay.py texts.json --out text/
  python3 scripts/make_text_overlay.py texts.json --out text/ \
      --font fonts/NotoSerifSC-Bold.otf --no-gradient

Font: --font wins; otherwise fonts/ in the current directory, then common
system Noto Serif CJK locations. Download Noto Serif SC (OFL, free for
commercial use) from https://fonts.google.com/noto/specimen/Noto+Serif+SC
and put the .otf/.ttf into your project fonts/ directory. Requires Pillow.
"""
import argparse
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
FONT_CANDIDATES = [
    "fonts/NotoSerifSC-Bold.otf",
    "fonts/NotoSerifSC-Regular.otf",
    "fonts/NotoSerifSC-VF.ttf",
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
    "/System/Library/Fonts/Supplemental/Songti.ttc",
    "C:/Windows/Fonts/simsun.ttc",
]


def find_font(explicit):
    if explicit:
        if not os.path.exists(explicit):
            sys.exit(f"font not found: {explicit}")
        return explicit
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            return p
    sys.exit(
        "no serif font found; download Noto Serif SC from "
        "https://fonts.google.com/noto/specimen/Noto+Serif+SC "
        "into fonts/ or pass --font <path>"
    )


def text_width(draw, text, font, spacing=0):
    if not text:
        return 0
    return sum(draw.textlength(ch, font=font) for ch in text) + spacing * (len(text) - 1)


def draw_centered(draw, text, y, font, fill, spacing=0):
    x = (W - text_width(draw, text, font, spacing)) / 2
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + spacing


def render(item, font_path, gradient=True):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if gradient:
        grad = Image.new("L", (1, H), 0)
        for y in range(H):
            grad.putpixel((0, y), int(110 * max(0.0, 1 - y / (H * 0.34))))
        black = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        black.putalpha(grad.resize((W, H)))
        img.alpha_composite(black)

    style = item.get("style", "shot")
    title_px = int(H * (0.09 if style == "finale" else 0.045))
    sub_px = int(H * 0.018)
    title_font = ImageFont.truetype(font_path, title_px)
    sub_font = ImageFont.truetype(font_path, sub_px)
    title = item.get("title", "")
    subtitle = (item.get("subtitle") or "").upper()
    top = int(H * (0.10 if style == "finale" else 0.055))

    # Shadow layer, blurred, then crisp text on top.
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    draw_centered(sd, title, top + 3, title_font, (0, 0, 0, 170))
    if subtitle:
        draw_centered(sd, subtitle, top + title_px + 18 + 2, sub_font,
                      (0, 0, 0, 170), spacing=sub_px * 0.45)
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(4)))

    draw = ImageDraw.Draw(img)
    draw_centered(draw, title, top, title_font, (255, 255, 255, 255))
    if subtitle:
        draw_centered(draw, subtitle, top + title_px + 18, sub_font,
                      (255, 255, 255, 235), spacing=sub_px * 0.45)
    return img


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("texts", help="JSON list of {id, title, subtitle?, style?}")
    ap.add_argument("--out", default="text", help="output directory (default: text/)")
    ap.add_argument("--font", help="path to a serif .otf/.ttf/.ttc font")
    ap.add_argument("--no-gradient", action="store_true",
                    help="skip the top darkening gradient")
    args = ap.parse_args()

    font_path = find_font(args.font)
    items = json.load(open(args.texts, encoding="utf-8"))
    os.makedirs(args.out, exist_ok=True)
    for item in items:
        out = os.path.join(args.out, item["id"] + ".png")
        render(item, font_path, gradient=not args.no_gradient).save(out)
        print("wrote", out)


if __name__ == "__main__":
    main()

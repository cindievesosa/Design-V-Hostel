#!/usr/bin/env python3
"""
title.py - STEP 6: set the sheet title in the faded corner, burned into the image.

Use this when the image is the deliverable (PNG/PDF). If the image goes into a slide deck,
set the same three lines as live text in the deck instead (see 05_PIPELINE.md, step 6),
so they stay editable. Same positions, sizes and fonts either way.

  KICKER    Montserrat Bold, 12 pt, all caps, letter-spaced 5 pt, ink colour        at (0.8 in, 0.9 in)
  Title     Cormorant Garamond Regular, 60 pt, ink colour                           at (0.8 in, 1.45 in)
  subtitle  Cormorant Garamond Italic, 22 pt, ink colour at ~80 %, lower case        at (0.8 in, 2.6 in)

usage: python3 -I title.py IN.png OUT.png --kicker "SECONDARY PROGRAM  ·  F1" --title "The Indoor Garden"
       --subtitle "fruit and vegetables grown under light, inside the ruin" [--sheet-width-in 17]
       [--ink "#000000"] [--sub-ink "#333333"] [--side left|right]
"""
import argparse, os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "fonts")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--kicker", default=""); ap.add_argument("--title", required=True); ap.add_argument("--subtitle", default="")
    ap.add_argument("--sheet-width-in", type=float, default=17.0)
    ap.add_argument("--ink", default="#000000"); ap.add_argument("--sub-ink", default="#333333")
    ap.add_argument("--side", default="left")
    a = ap.parse_args()
    im = Image.open(a.inp).convert("RGB"); W, H = im.size
    dpi = W / a.sheet_width_in
    pt = lambda p: p / 72 * dpi
    inch = lambda i: i * dpi
    d = ImageDraw.Draw(im)
    f_k = ImageFont.truetype(os.path.join(FONTS, "montserrat-latin-700-normal.woff"), round(pt(12)))
    f_t = ImageFont.truetype(os.path.join(FONTS, "cormorant-garamond-latin-400-normal.woff"), round(pt(60)))
    f_s = ImageFont.truetype(os.path.join(FONTS, "cormorant-garamond-latin-400-italic.woff"), round(pt(22)))
    x = inch(0.8)
    def place(text, font, y, fill, spacing=0.0):
        nonlocal x
        if a.side == "right":
            w = sum(d.textlength(c, font=font) + spacing for c in text) if spacing else d.textlength(text, font=font)
            x0 = W - inch(0.8) - w
        else: x0 = x
        if spacing:
            cx = x0
            for c in text:
                d.text((cx, y), c, font=font, fill=fill); cx += d.textlength(c, font=font) + spacing
        else: d.text((x0, y), text, font=font, fill=fill)
    if a.kicker: place(a.kicker.upper(), f_k, inch(0.9), a.ink, spacing=pt(5))
    place(a.title, f_t, inch(1.45), a.ink)
    if a.subtitle: place(a.subtitle, f_s, inch(2.6), a.sub_ink)
    im.save(a.out, quality=92) if a.out.lower().endswith((".jpg", ".jpeg")) else im.save(a.out)
    print("wrote", a.out)

if __name__ == "__main__":
    main()

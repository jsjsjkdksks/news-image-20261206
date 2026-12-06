#!/usr/bin/env python3
"""Build-time renderer for the News image 2026-12-06 entry.

Reads news.json (verified real stories of 6 December 2026, researched first
from reputable outlets) and draws a 1024x1024 newspaper-style front page as
entry.png. Runs only at build time; the submitted program (main.ts) simply
copies the finished image, so the sandboxed run is fully offline and
deterministic (no clock, no randomness, no network).

Usage: python3 tools/render.py [output-path]   (default: entry.png)
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 36
CONTENT_W = W - 2 * MARGIN  # 952

PAPER = (253, 252, 247)
INK = (17, 17, 17)
RED = (185, 28, 28)
MUTED = (90, 90, 90)
RULE = (17, 17, 17)
STRIP_BG = (243, 241, 234)

FONT_DIR = "/usr/share/fonts/truetype/noto"
SERIF = os.path.join(FONT_DIR, "NotoSerif-Bold.ttf")
SERIF_REG = os.path.join(FONT_DIR, "NotoSerif-Regular.ttf")
SANS = os.path.join(FONT_DIR, "NotoSans-Bold.ttf")
SANS_REG = os.path.join(FONT_DIR, "NotoSans-Regular.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap to a pixel width; returns a list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_centered(draw, y, text, fnt, fill):
    w = draw.textlength(text, font=fnt)
    draw.text(((W - w) / 2, y), text, font=fnt, fill=fill)
    return y + fnt.size


def kicker_tag(draw, x, y, text, fill):
    """Solid-colour tag with white bold text; returns its width."""
    fnt = font(SANS, 19)
    tw = draw.textlength(text, font=fnt)
    pad_x, pad_y = 12, 6
    draw.rounded_rectangle(
        [x, y, x + tw + 2 * pad_x, y + fnt.size + 2 * pad_y],
        radius=3, fill=fill,
    )
    draw.text((x + pad_x, y + pad_y), text, font=fnt, fill=(255, 255, 255))
    return tw + 2 * pad_x


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    repo = os.path.dirname(here)
    out_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(repo, "entry.png")

    with open(os.path.join(repo, "news.json"), encoding="utf-8") as fh:
        data = json.load(fh)

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- Top red bar -------------------------------------------------------
    d.rectangle([0, 0, W, 10], fill=RED)

    # --- Masthead ----------------------------------------------------------
    y = 24
    y = draw_centered(d, y, data["masthead"], font(SERIF, 96), INK)
    # date line, in red, directly under the masthead
    y = draw_centered(d, y + 2, data["date"].upper(), font(SANS, 30), RED)
    # double rule under the masthead
    d.line([(MARGIN, y + 12), (W - MARGIN, y + 12)], fill=RULE, width=4)
    d.line([(MARGIN, y + 19), (W - MARGIN, y + 19)], fill=RULE, width=1)
    y = y + 32

    # --- Lead story --------------------------------------------------------
    lead = data["lead"]
    kicker_tag(d, MARGIN, y, lead["kicker"], RED)
    y += 42
    head_f = font(SERIF, 41)
    for line in wrap(d, lead["headline"], head_f, CONTENT_W):
        d.text((MARGIN, y), line, font=head_f, fill=INK)
        y += 50
    y += 4
    sum_f = font(SANS_REG, 19)
    for line in wrap(d, lead["summary"], sum_f, CONTENT_W):
        d.text((MARGIN, y), line, font=sum_f, fill=INK)
        y += 25
    y += 6
    fact_f = font(SANS, 16)
    d.text((MARGIN, y), lead["fact"], font=fact_f, fill=MUTED)
    y += 16
    # divider
    d.line([(MARGIN, y + 12), (W - MARGIN, y + 12)], fill=RULE, width=1)
    y = y + 26

    # --- 2x2 grid of secondary stories -------------------------------------
    grid = data["grid"]
    col_w = (CONTENT_W - 24) // 2  # 464
    col_x = [MARGIN, MARGIN + col_w + 24]
    row_y = [y, y + 196]
    for i, story in enumerate(grid):
        x = col_x[i % 2]
        gy = row_y[i // 2]
        # coloured left bar
        d.rectangle([x, gy, x + 5, gy + 178], fill=story["color"])
        tx = x + 16
        tw = col_w - 16
        # kicker
        kick_f = font(SANS, 17)
        d.text((tx, gy), story["kicker"], font=kick_f, fill=story["color"])
        cy = gy + 26
        # headline, up to 3 lines
        h_f = font(SERIF, 25)
        for line in wrap(d, story["headline"], h_f, tw)[:3]:
            d.text((tx, cy), line, font=h_f, fill=INK)
            cy += 31
        cy += 3
        # summary, up to 3 lines
        s_f = font(SANS_REG, 16)
        for line in wrap(d, story["summary"], s_f, tw)[:3]:
            d.text((tx, cy), line, font=s_f, fill=(51, 51, 51))
            cy += 21
    y = row_y[1] + 196

    # --- "Also today" strip -------------------------------------------------
    d.line([(MARGIN, y + 2), (W - MARGIN, y + 2)], fill=RULE, width=1)
    y += 12
    strip_top = y
    label_f = font(SANS, 15)
    d.text((MARGIN, y), "ALSO TODAY", font=label_f, fill=RED)
    y += 24
    also = data["also"]
    col_w3 = (CONTENT_W - 2 * 20) // 3  # 304
    for i, item in enumerate(also):
        x = MARGIN + i * (col_w3 + 20)
        k_f = font(SANS, 15)
        d.text((x, y), item["kicker"], font=k_f, fill=INK)
        cy = y + 21
        t_f = font(SANS_REG, 15)
        for line in wrap(d, item["text"], t_f, col_w3)[:4]:
            d.text((x, cy), line, font=t_f, fill=(51, 51, 51))
            cy += 19
    y += 24 + 4 * 19  # label + 4 text lines max
    d.rounded_rectangle(
        [MARGIN - 8, strip_top - 4, W - MARGIN + 8, y + 6],
        radius=6, outline=(220, 217, 205), width=1,
    )

    # --- Footer -------------------------------------------------------------
    d.line([(MARGIN, y + 16), (W - MARGIN, y + 16)], fill=(200, 197, 188), width=1)
    foot_f = font(SANS_REG, 13)
    fw = d.textlength(data["footer"], font=foot_f)
    d.text(((W - fw) / 2, y + 24), data["footer"], font=foot_f, fill=MUTED)

    img.save(out_path, format="PNG", optimize=True)
    size = os.path.getsize(out_path)
    print(f"wrote {out_path}  {W}x{H}  {size} bytes  ({size / 1048576:.2f} MiB)")
    assert size <= 1048576, "image over 1 MiB"
    print("OK: within 1 MiB, 1024x1024")


if __name__ == "__main__":
    main()

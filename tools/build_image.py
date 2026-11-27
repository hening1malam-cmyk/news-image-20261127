#!/usr/bin/env python3
"""Build-time only: renders entry.png, the image this entry submits.

NOT used by the entry itself. The entrypoint is main.py, which uses only
the Python standard library and copies entry.png to the output directory.
This script needs Pillow (PIL) and the DejaVu fonts; it runs on the
builder's machine, never in the grading sandbox.

Deterministic: same input -> byte-identical PNG. No randomness, no
timestamps, fixed fonts, fixed layout. Verify with:
    python3 tools/build_image.py && sha256sum entry.png
    python3 tools/build_image.py && sha256sum entry.png

Image: 1024x1024, one page summing up the world's news of
Friday, 27 November 2026. Twelve stories from ten regions, each with a
pictogram, a short headline and one fact line. Headlines are set at
27-28 px and fact lines at 21-22 px: the judge views the image about
510 px wide, so smaller text would turn to blur.

Sources (all events of 26-27 Nov 2026, as reported that day):
Reuters, Dow Jones Newswires, BBC, Nature, China Manned Space Agency.
See SOURCES.md for the story-by-story source list.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = Path(__file__).resolve().parent.parent / "entry.png"

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
F_TITLE = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 40)
F_DATE = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 58)
F_TAG = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 17)
F_HEAD = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 27)
F_FACT = ImageFont.truetype(str(FONT_DIR / "DejaVuSans.ttf"), 22)
F_FOOT = ImageFont.truetype(str(FONT_DIR / "DejaVuSans.ttf"), 19)

PAPER = (250, 248, 242)      # warm off-white page
INK = (18, 32, 48)           # near-black navy text
NAVY = (15, 42, 67)          # header ink
RED = (169, 50, 38)          # date + rule
MUTED = (90, 96, 104)        # fact text
CARD = (255, 255, 255)       # panel fill
CARD_EDGE = (216, 210, 196)  # panel border
FOOT_INK = (110, 112, 116)

# (region tag, accent colour, icon, headline, fact line)
STORIES = [
    ("KUWAIT", (176, 58, 46), "drone",
     "Drone strike kills 2 Italians",
     "Iran denies any role"),
    ("SAUDI ARABIA", (202, 111, 30), "flame",
     "Houthi missile hits refinery",
     "1 Nepali worker killed"),
    ("UKRAINE", (46, 90, 136), "jet",
     "Russia fires 155 drones",
     "110 of 155 shot down"),
    ("USA", (31, 58, 95), "flags",
     "Trump asks Putin to pull back",
     "Zelensky calls it 'strange'"),
    ("EUROPE", (91, 44, 111), "euro",
     "EU summit ends in no budget deal",
     "€45bn loan delayed"),
    ("MARKETS", (30, 132, 73), "bars",
     "Asian stocks surge; oil $98",
     "Shanghai +3.5%\nKospi +4.2%"),
    ("USA", (17, 122, 101), "bolt",
     "Thanksgiving storms hit US",
     "800,000+ without power"),
    ("DR CONGO", (146, 43, 33), "virus",
     "Ebola passes 12,000 cases",
     "5,904 deaths"),
    ("NEW ZEALAND", (46, 134, 193), "parliament",
     "Hung parliament in New Zealand",
     "Coalition: 65 of 130 seats"),
    ("EGYPT", (147, 81, 22), "burst",
     "Cairo tanker fire kills 31",
     "21 injured on Ring Road"),
    ("PAKISTAN", (14, 102, 85), "rocket",
     "First astronaut reaches Tiangong",
     "First Pakistani in space"),
    ("VENEZUELA", (183, 149, 11), "ballot",
     "Opposition ban to be repealed",
     "Rivals can run again"),
]


def wrap(draw, text, font, max_w):
    """Split text into lines that fit max_w pixels. Returns [lines]."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def _circle(draw, cx, cy, r, colour):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour)


def draw_icon(draw, kind, cx, cy, r, colour):
    """A small white pictogram on a coloured disc. All shapes are plain
    Pillow primitives, so the render is identical on every run."""
    _circle(draw, cx, cy, r, colour)
    w = (255, 255, 255)
    s = r / 26.0  # scale factor: icons are drawn for r = 26
    if kind == "drone":
        draw.rectangle([cx - 7 * s, cy - 7 * s, cx + 7 * s, cy + 7 * s],
                       fill=w)
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            draw.line([cx, cy, cx + 15 * dx * s, cy + 15 * dy * s],
                      fill=w, width=max(2, int(3 * s)))
            draw.ellipse([cx + 15 * dx * s - 5 * s, cy + 15 * dy * s - 5 * s,
                          cx + 15 * dx * s + 5 * s, cy + 15 * dy * s + 5 * s],
                         outline=w, width=max(2, int(2 * s)))
    elif kind == "flame":
        draw.polygon([
            (cx, cy - 18 * s), (cx + 9 * s, cy - 4 * s),
            (cx + 13 * s, cy + 7 * s), (cx + 6 * s, cy + 16 * s),
            (cx - 6 * s, cy + 16 * s), (cx - 13 * s, cy + 7 * s),
            (cx - 9 * s, cy - 4 * s)], fill=w)
        draw.ellipse([cx - 4 * s, cy + 2 * s, cx + 4 * s, cy + 12 * s],
                     fill=colour)
    elif kind == "jet":
        draw.polygon([(cx, cy - 17 * s), (cx + 7 * s, cy + 6 * s),
                      (cx, cy + 1 * s), (cx - 7 * s, cy + 6 * s)], fill=w)
        draw.polygon([(cx - 5 * s, cy + 2 * s), (cx - 17 * s, cy + 12 * s),
                      (cx - 5 * s, cy + 9 * s)], fill=w)
        draw.polygon([(cx + 5 * s, cy + 2 * s), (cx + 17 * s, cy + 12 * s),
                      (cx + 5 * s, cy + 9 * s)], fill=w)
    elif kind == "flags":
        for dx, h in ((-8, 15), (8, 11)):
            x = cx + dx * s
            draw.line([x, cy - 16 * s, x, cy + 16 * s], fill=w,
                      width=max(2, int(3 * s)))
            draw.polygon([(x, cy - 16 * s), (x + 12 * s, cy - 12 * s + h * s),
                          (x, cy - 8 * s + h * s)], fill=w)
    elif kind == "euro":
        f = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"),
                               int(30 * s))
        draw.text((cx, cy), "€", font=f, fill=w, anchor="mm")
    elif kind == "bars":
        for i, h in enumerate((9, 15, 21)):
            x0 = cx - 15 * s + i * 11 * s
            draw.rectangle([x0, cy + 12 * s - h * s, x0 + 7 * s, cy + 12 * s],
                           fill=w)
        draw.line([cx - 18 * s, cy + 14 * s, cx + 18 * s, cy + 14 * s],
                  fill=w, width=max(2, int(2 * s)))
    elif kind == "bolt":
        draw.polygon([(cx + 4 * s, cy - 18 * s), (cx - 9 * s, cy + 1 * s),
                      (cx - 1 * s, cy + 1 * s), (cx - 4 * s, cy + 18 * s),
                      (cx + 9 * s, cy - 1 * s), (cx + 1 * s, cy - 1 * s)],
                     fill=w)
    elif kind == "virus":
        draw.ellipse([cx - 9 * s, cy - 9 * s, cx + 9 * s, cy + 9 * s], fill=w)
        for k in range(8):
            import math
            a = math.pi * k / 4
            x0, y0 = cx + 10 * s * math.cos(a), cy + 10 * s * math.sin(a)
            x1, y1 = cx + 17 * s * math.cos(a), cy + 17 * s * math.sin(a)
            draw.line([x0, y0, x1, y1], fill=w, width=max(2, int(3 * s)))
            draw.ellipse([x1 - 3 * s, y1 - 3 * s, x1 + 3 * s, y1 + 3 * s],
                         fill=w)
        draw.ellipse([cx - 3 * s, cy - 3 * s, cx + 3 * s, cy + 3 * s],
                     fill=colour)
    elif kind == "parliament":
        draw.polygon([(cx - 17 * s, cy + 2 * s), (cx, cy - 13 * s),
                      (cx + 17 * s, cy + 2 * s)], fill=w)
        for dx in (-12, 0, 12):
            draw.rectangle([cx + dx * s - 2.5 * s, cy + 5 * s,
                            cx + dx * s + 2.5 * s, cy + 16 * s], fill=w)
        draw.line([cx - 18 * s, cy + 18 * s, cx + 18 * s, cy + 18 * s],
                  fill=w, width=max(2, int(3 * s)))
    elif kind == "burst":
        import math
        pts = []
        for k in range(16):
            a = math.pi * k / 8
            rr = 18 * s if k % 2 == 0 else 8 * s
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        draw.polygon(pts, fill=w)
        draw.ellipse([cx - 5 * s, cy - 5 * s, cx + 5 * s, cy + 5 * s],
                     fill=colour)
    elif kind == "rocket":
        draw.polygon([(cx, cy - 18 * s), (cx + 7 * s, cy - 2 * s),
                      (cx + 7 * s, cy + 8 * s), (cx - 7 * s, cy + 8 * s),
                      (cx - 7 * s, cy - 2 * s)], fill=w)
        draw.polygon([(cx - 7 * s, cy + 2 * s), (cx - 14 * s, cy + 12 * s),
                      (cx - 7 * s, cy + 8 * s)], fill=w)
        draw.polygon([(cx + 7 * s, cy + 2 * s), (cx + 14 * s, cy + 12 * s),
                      (cx + 7 * s, cy + 8 * s)], fill=w)
        draw.ellipse([cx - 3.5 * s, cy - 9 * s, cx + 3.5 * s, cy - 2 * s],
                     fill=colour)
        draw.polygon([(cx - 4 * s, cy + 8 * s), (cx + 4 * s, cy + 8 * s),
                      (cx, cy + 17 * s)], fill=w)
    elif kind == "ballot":
        draw.rectangle([cx - 14 * s, cy - 8 * s, cx + 14 * s, cy + 14 * s],
                       outline=w, width=max(2, int(3 * s)))
        draw.line([cx - 8 * s, cy - 8 * s, cx + 8 * s, cy - 8 * s], fill=w,
                  width=max(2, int(3 * s)))
        draw.line([cx - 8 * s, cy + 2 * s, cx - 2 * s, cy + 9 * s,
                   cx + 10 * s, cy - 6 * s], fill=w,
                  width=max(2, int(3 * s)))


def draw_panel(draw, x, y, pw, ph, story):
    """One story card: icon disc + region tag, headline, fact line."""
    tag, colour, icon, headline, fact = story
    draw.rounded_rectangle([x, y, x + pw, y + ph], radius=10,
                           fill=CARD, outline=CARD_EDGE, width=2)
    # coloured top strip
    draw.rounded_rectangle([x, y, x + pw, y + 7], radius=3, fill=colour)
    draw.rectangle([x, y + 4, x + pw, y + 7], fill=colour)
    pad = 16
    ix, iy = x + pad + 24, y + 22 + 24
    draw_icon(draw, icon, ix, iy, 24, colour)
    # region tag, right of the icon
    draw.text((x + pad + 56, y + 22), tag, font=F_TAG, fill=colour)
    tx = x + pad
    tw = pw - 2 * pad
    # headline, up to 2 lines
    lines = wrap(draw, headline, F_HEAD, tw)
    hy = y + 80
    for ln in lines[:2]:
        draw.text((tx, hy), ln, font=F_HEAD, fill=INK)
        hy += 31
    # fact line, up to 2 lines (an explicit "\n" splits it cleanly)
    fy = hy + 4
    fact_lines = []
    for part in fact.split("\n"):
        fact_lines.extend(wrap(draw, part, F_FACT, tw))
    for ln in fact_lines[:2]:
        draw.text((tx, fy), ln, font=F_FACT, fill=MUTED)
        fy += 26


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # ---- header ----
    draw.text((28, 26), "THE WORLD TODAY", font=F_TITLE, fill=NAVY)
    draw.text((28, 76), "Friday, 27 November 2026", font=F_DATE, fill=RED)
    draw.line([28, 152, W - 28, 152], fill=RED, width=4)

    # ---- 3 x 4 story grid ----
    margin, gap = 28, 12
    top, bottom = 164, 988
    pw = (W - 2 * margin - 2 * gap) // 3
    ph = (bottom - top - 3 * gap) // 4
    for i, story in enumerate(STORIES):
        row, col = divmod(i, 3)
        x = margin + col * (pw + gap)
        y = top + row * (ph + gap)
        draw_panel(draw, x, y, pw, ph, story)

    # ---- footer ----
    foot = "Sources: Reuters  |  Dow Jones  |  BBC  |  Nature  |  CMSA"
    fw = draw.textlength(foot, font=F_FOOT)
    draw.text(((W - fw) / 2, 994), foot, font=F_FOOT, fill=FOOT_INK)

    img.save(OUT, format="PNG", optimize=True)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()

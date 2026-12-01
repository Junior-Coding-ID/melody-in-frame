#!/usr/bin/env python3
"""Render Melody in Frame v3 (B2) — entry.png, 819x1024, deterministic.

B2 spec ("B2 - Engraving & Legibility Overhaul" + 3 surgical patches):
canvas 819x1024 portrait, flat #081631 background, two staff systems of 4 notes,
Melody No. 717 as the hero number, 8 notes E5 E4 C5 G4 | D4 E4 A4 C5 = 6 beats.

Rendering: 4x supersampled PIL drawing, LANCZOS downscale to 819x1024.
Deterministic: same fonts (fonts.lock.json), same code, same Pillow -> same bytes.
Fonts are loaded from ./fonts only; nothing is fetched from the network.
"""
import hashlib
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
SS = 4  # supersample factor
W, H = 819, 1024

BG = (8, 22, 49)        # #081631
GOLD = (247, 215, 116)  # #F7D774
MUTED = (212, 180, 90)  # #D4B45A
TEXT = (214, 220, 232)  # #D6DCE8
STAFF = (142, 120, 67)  # #8E7843

FONT_BOLD = os.path.join(HERE, "fonts", "Inter-Bold.ttf")
FONT_XBOLD = os.path.join(HERE, "fonts", "Inter-ExtraBold.ttf")
FONT_MED = os.path.join(HERE, "fonts", "Inter-Medium.ttf")
FONT_MUSIC = os.path.join(HERE, "fonts", "NotoMusic-Regular.ttf")

# --- staff geometry (spec section: STAFF) -------------------------------------
STAFF_X0, STAFF_X1 = 48, 771
SYS1_LINES = [348, 374, 400, 426, 452]   # F5 D5 B4 G4 E4
SYS2_LINES = [684, 710, 736, 762, 788]   # F5 D5 B4 G4 E4
STAFF_THICK = 5

# --- notes: (x, y, kind, stem_x, stem_y0, stem_y1) ---------------------------
# kind: Q = quarter, E = eighth. Stem x/y are the spec's explicit values.
NOTES = [
    (160, 361, "Q", 146.25, 361, 452),    # #1 E5, stem down
    (342, 452, "E", 355.75, 361, 452),    # #2 E4, stem up
    (524, 387, "Q", 510.25, 387, 478),    # #3 C5, stem down
    (706, 426, "E", 719.75, 335, 426),    # #4 G4, stem up (patch #2: tip 335)
    (160, 801, "Q", 173.75, 710, 801),    # #5 D4, stem up, NO ledger
    (342, 788, "E", 355.75, 664.223, 788),  # #6 E4, stem up (patch #3 tip)
    (524, 749, "E", 537.75, 645.777, 749),  # #7 A4, stem up (patch #3 tip)
    (706, 723, "Q", 692.25, 723, 814),    # #8 C5, stem down
]
NOTEHEAD_W, NOTEHEAD_H = 33, 23   # px, rotated -20 deg (SVG convention)
STEM_W = 4.5

# --- flags: cubic beziers, (x0,y0, x1,y1, x2,y2, x3,y3), stroke 4.5 px --------
FLAG_2 = (355.75, 361, 368.95, 365.8, 379.75, 374.2, 366.55, 385)
FLAG_4 = (719.75, 335, 732.95, 339.8, 743.75, 348.2, 730.55, 359)  # patch #2

# --- beam #6-#7 (patch #3): P1 P2 P3 P4, 8.000 px perpendicular thickness -----
BEAM = [(353.500, 664.223), (540.000, 645.777),
        (540.000, 653.816), (353.500, 672.262)]

# --- clef: Noto Music U+1D11E, 82 px size; spiral anchor in font units --------
# Spiral (visual centre of the G-clef curl) measured from the v2.003 outline:
# font units (356, 245) -> target (84, 426) and (84, 762). Glyph upm = 1000,
# so scale = 82/1000 px per unit; bbox height 1732 units = 142.02 px.
CLEF_SPIRAL_U = (356.0, 245.0)
CLEF_SIZE = 82
CLEF_TARGETS = [(84, 426), (84, 762)]

# --- labels ------------------------------------------------------------------
PITCHES = ["E5", "E4", "C5", "G4", "D4", "E4", "A4", "C5"]
BEATS = ["1", "\u00bd", "1", "\u00bd", "1", "\u00bd", "\u00bd", "1"]  # 1 . 1/2 . 1 . 1/2 . 1 . 1/2 . 1/2 . 1
LABEL_SYS1_PITCH_Y, LABEL_SYS1_BEAT_Y = 536, 582
LABEL_SYS2_PITCH_Y, LABEL_SYS2_BEAT_Y = 876, 922
MICRO_LEGEND = "8 NOTES \u00b7 6 BEATS \u00b7 QUARTER = 1 \u00b7 EIGHTH = \u00bd"


def s4(v):
    """Scale a 1x coordinate to the 4x working canvas."""
    return v * SS


def font(path, size_px):
    return ImageFont.truetype(path, int(round(size_px * SS)))


def cubic(p0, p1, p2, p3, n=48):
    pts = []
    for i in range(n + 1):
        t = i / n
        mt = 1 - t
        x = mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t ** 3 * p3[0]
        y = mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t ** 3 * p3[1]
        pts.append((s4(x), s4(y)))
    return pts


def flatten_glyph(font_path, char, n=32):
    """Return the glyph outline as a list of flattened contours (font units)."""
    tt = TTFont(font_path)
    cmap = tt.getBestCmap()
    glyph = tt["glyf"][cmap[ord(char)]]

    class Pen(BasePen):
        def __init__(self):
            self.contours = []
            self.cur = []

        def _moveTo(self, p):
            self.cur = [("M", p)]

        def _lineTo(self, p):
            self.cur.append(("L", p))

        def _curveToOne(self, p1, p2, p3):
            self.cur.append(("C", p1, p2, p3))

        def _qCurveToOne(self, p1, p2):
            self.cur.append(("Q", p1, p2))

        def _closePath(self):
            self.contours.append(self.cur)
            self.cur = []

    pen = Pen()
    glyph.draw(pen, tt["glyf"])
    upm = tt["head"].unitsPerEm
    out = []
    for contour in pen.contours:
        pts = []
        for seg in contour:
            if seg[0] == "M":
                pts.append(seg[1])
            elif seg[0] == "L":
                pts.append(seg[1])
            elif seg[0] == "Q":
                _, p1, p2 = seg
                p0 = pts[-1]
                for i in range(1, n + 1):
                    t = i / n
                    x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
                    y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
                    pts.append((x, y))
            elif seg[0] == "C":
                _, p1, p2, p3 = seg
                p0 = pts[-1]
                for i in range(1, n + 1):
                    t = i / n
                    mt = 1 - t
                    x = mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t ** 3 * p3[0]
                    y = mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t ** 3 * p3[1]
                    pts.append((x, y))
        out.append(pts)
    return out, upm


def draw_clef(img, tx, ty):
    """Draw the G clef with its spiral centred on (tx, ty) at 1x coords."""
    contours, upm = flatten_glyph(FONT_MUSIC, "\U0001D11E")
    scale = (CLEF_SIZE / upm) * SS  # px per font unit at 4x
    su, sv = CLEF_SPIRAL_U
    mask = Image.new("L", (W * SS, H * SS), 0)
    md = ImageDraw.Draw(mask)
    for ci, contour in enumerate(contours):
        pts = [(s4(tx) + (u - su) * scale, s4(ty) - (v - sv) * scale) for (u, v) in contour]
        md.polygon(pts, fill=255 if ci == 0 else 0)
    gold = Image.new("RGB", (W * SS, H * SS), GOLD)
    img.paste(gold, (0, 0), mask)


def draw_notehead(img, cx, cy):
    """Filled 33x23 px ellipse, rotated -20 deg (SVG convention = PIL +20)."""
    w, h = int(NOTEHEAD_W * SS), int(NOTEHEAD_H * SS)
    layer = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse([4, 4, 4 + w - 1, 4 + h - 1], fill=GOLD + (255,))
    # SVG rotate(-20) == PIL rotate(+20): right end of the ellipse rises.
    layer = layer.rotate(20, expand=True, resample=Image.BICUBIC)
    img.paste(layer, (int(round(s4(cx) - layer.width / 2)),
                      int(round(s4(cy) - layer.height / 2))), layer)


def draw_flag(d, path):
    pts = cubic((path[0], path[1]), (path[2], path[3]),
                (path[4], path[5]), (path[6], path[7]))
    w = int(round(STEM_W * SS))
    d.line(pts, fill=GOLD, width=w, joint="curve")
    r = w // 2
    for (x, y) in (pts[0], pts[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD)


def render():
    img = Image.new("RGB", (W * SS, H * SS), BG)
    d = ImageDraw.Draw(img)

    # --- header (all rows centred on x = 409.5, placed by baseline) -----------
    cx = s4(409.5)
    d.text((cx, s4(46)), "SYMPHONY \u00b7 PRELUDE",
           font=font(FONT_BOLD, 22), fill=MUTED, anchor="ms")
    d.text((cx, s4(106)), "YOUR MELODY",
           font=font(FONT_BOLD, 64), fill=MUTED, anchor="ms")
    d.text((cx, s4(142)), "MELODY NO.",
           font=font(FONT_BOLD, 32), fill=MUTED, anchor="ms")
    d.text((cx, s4(268)), "717",
           font=font(FONT_XBOLD, 152), fill=GOLD, anchor="ms")

    # --- staff lines (5 px thick) --------------------------------------------
    for lines in (SYS1_LINES, SYS2_LINES):
        for y in lines:
            y0 = int(round(s4(y) - STAFF_THICK * SS / 2))
            d.rectangle([s4(STAFF_X0), y0, s4(STAFF_X1), y0 + STAFF_THICK * SS - 1],
                        fill=STAFF)

    # --- clefs (spiral locked on the G4 line of each system) ------------------
    for (tx, ty) in CLEF_TARGETS:
        draw_clef(img, tx, ty)

    # --- stems (drawn before noteheads so heads sit on top) ------------------
    stem_half = STEM_W * SS / 2
    for (x, y, kind, sx, y0, y1) in NOTES:
        x0 = int(round(s4(sx) - stem_half))
        d.rectangle([x0, int(round(s4(min(y0, y1)))),
                     x0 + int(round(STEM_W * SS)) - 1,
                     int(round(s4(max(y0, y1))))], fill=GOLD)

    # --- beam #6-#7 ------------------------------------------------------------
    d.polygon([(s4(x), s4(y)) for (x, y) in BEAM], fill=GOLD)

    # --- flags -----------------------------------------------------------------
    draw_flag(d, FLAG_2)
    draw_flag(d, FLAG_4)

    # --- noteheads --------------------------------------------------------------
    for (x, y, kind, sx, y0, y1) in NOTES:
        draw_notehead(img, x, y)

    # --- labels -----------------------------------------------------------------
    f_pitch = font(FONT_BOLD, 46)
    f_beat = font(FONT_BOLD, 40)
    for i, (x, y, kind, sx, y0, y1) in enumerate(NOTES):
        base_pitch = LABEL_SYS1_PITCH_Y if i < 4 else LABEL_SYS2_PITCH_Y
        base_beat = LABEL_SYS1_BEAT_Y if i < 4 else LABEL_SYS2_BEAT_Y
        d.text((s4(x), s4(base_pitch)), PITCHES[i], font=f_pitch, fill=GOLD, anchor="ms")
        d.text((s4(x), s4(base_beat)), BEATS[i], font=f_beat, fill=MUTED, anchor="ms")

    # --- micro-legend ------------------------------------------------------------
    d.text((cx, s4(978)), MICRO_LEGEND, font=font(FONT_MED, 20), fill=TEXT, anchor="ms")

    return img.resize((W, H), Image.LANCZOS)


def main():
    out_path = os.path.join(HERE, "entry.png")
    img = render()
    img.save(out_path, format="PNG")
    data = open(out_path, "rb").read()
    print("entry.png: %d bytes, sha256 %s" % (len(data), hashlib.sha256(data).hexdigest()))
    assert len(data) <= 1048576, "entry.png exceeds 1 MiB"
    assert img.size == (819, 1024), "wrong size %s" % (img.size,)


if __name__ == "__main__":
    main()

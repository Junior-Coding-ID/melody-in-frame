#!/usr/bin/env python3
"""Fresh pixel-geometry tests for Melody in Frame v3 (B2).

Run from the repo root: python3 test_entry.py
Checks the gates that can be measured from the rendered entry.png:
PNG validity/size, header centring, 717 clearance, clef position,
D4 without ledger, beam thickness, and renderer determinism.
Thresholds are the B2 spec's own numbers; every result prints its value.
"""
import hashlib
import json
import os
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PNG = os.path.join(HERE, "entry.png")
BG = (8, 22, 49)
GOLD = (247, 215, 116)
STAFF = (142, 120, 67)

passed = 0
failed = 0


def check(name, ok, detail=""):
    global passed, failed
    if ok:
        passed += 1
        print("PASS %s%s" % (name, (" — " + detail) if detail else ""))
    else:
        failed += 1
        print("FAIL %s%s" % (name, (" — " + detail) if detail else ""))


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def is_gold(px):
    r, g, b = px
    return r > 200 and g > 170 and b < 170


def is_staff(px):
    r, g, b = px
    return 120 < r < 170 and 100 < g < 145 and 50 < b < 90


data = open(PNG, "rb").read()
check("PNG signature", data[:8] == b"\x89PNG\r\n\x1a\n")
check("PNG size <= 1 MiB", len(data) <= 1048576, "%d bytes" % len(data))
img = Image.open(PNG).convert("RGB")
check("PNG dimensions 819x1024", img.size == (819, 1024), str(img.size))
check("corners are background #081631",
      all(img.getpixel(p) == BG for p in [(0, 0), (818, 0), (0, 1023), (818, 1023)]))

# --- header centring: ink bbox centre of each header band must be 409.5 +- 0.5
def band_centre(y0, y1, test):
    xs = []
    for y in range(y0, y1):
        for x in range(819):
            if test(img.getpixel((x, y))):
                xs.append(x)
    if not xs:
        return None
    return (min(xs) + max(xs)) / 2.0


for name, (y0, y1) in {
    "eyebrow SYMPHONY PRELUDE": (28, 52),
    "YOUR MELODY": (52, 112),
    "MELODY NO.": (112, 148),
    "717": (148, 276),
}.items():
    c = band_centre(y0, y1, lambda p: p != BG)
    check("header centred: %s" % name, c is not None and abs(c - 409.5) <= 0.5,
          "centre %.2f (dev %.2f)" % (c, abs(c - 409.5)) if c is not None else "no ink")

# --- 717 clearance: Gap 1 (y 276-335) must hold no gold ink in the 717 column
gap_gold = [(x, y) for y in range(276, 336) for x in range(293, 526)
            if is_gold(img.getpixel((x, y)))]
check("717 clearance: Gap 1 has no gold ink (stem/flag vs 717)",
      len(gap_gold) == 0, "%d gold pixels" % len(gap_gold))

# --- clef top: no gold ink above y=336 in the clef column (x 58-110)
clef_top = [(x, y) for y in range(296, 336) for x in range(58, 110)
            if is_gold(img.getpixel((x, y)))]
check("clef top stays below y=336 (inside Staff 1 zone)",
      len(clef_top) == 0, "%d gold pixels" % len(clef_top))

# --- D4 has no ledger: row y=814 (hypothetical C4 ledger) must hold no staff
# colour in the D4 column (x 100-220). The notehead itself is gold, not staff.
ledger = [(x, y) for y in (813, 814, 815) for x in range(100, 221)
          if is_staff(img.getpixel((x, y)))]
check("D4 without ledger (no staff-colour pixels at y=813-815, x=100-220)",
      len(ledger) == 0, "%d staff pixels" % len(ledger))

# --- beam #6-#7: gold run in column x=450 between y=640 and y=700
col = [y for y in range(640, 700) if is_gold(img.getpixel((450, y)))]
if col:
    run = max(col) - min(col) + 1
else:
    run = 0
check("beam #6-#7 is ~8 px thick (column x=450)",
      6 <= run <= 10, "gold run %d px (y %s-%s)" % (run, min(col) if col else "-", max(col) if col else "-"))

# --- staff lines present at all 10 spec rows (sample x=600, a column clear of
# noteheads/stems/flags: note columns are 160/342/524/706, beam ends at 540)
ok_staff = True
for y in [348, 374, 400, 426, 452, 684, 710, 736, 762, 788]:
    if not is_staff(img.getpixel((600, y))):
        ok_staff = False
        print("  no staff colour at (600, %d): %s" % (y, img.getpixel((600, y))))
check("all 10 staff lines present at x=600", ok_staff)

# --- fonts.lock.json hashes match the committed fonts
lock = json.load(open(os.path.join(HERE, "fonts.lock.json")))
lock_ok = True
for rel, want in lock["inter"]["files"].items():
    got = sha256(os.path.join(HERE, rel))
    if got != want:
        lock_ok = False
        print("  font mismatch %s: got %s want %s" % (rel, got, want))
for rel, want in lock["noto_music"]["files"].items():
    got = sha256(os.path.join(HERE, rel))
    if got != want:
        lock_ok = False
        print("  font mismatch %s: got %s want %s" % (rel, got, want))
check("fonts.lock.json hashes match committed fonts", lock_ok)

# --- determinism: render twice, identical bytes
h1 = sha256(PNG)
subprocess.run([sys.executable, "render.py"], cwd=HERE, check=True,
               capture_output=True)
h2 = sha256(PNG)
check("render.py deterministic (identical sha256 across runs)", h1 == h2,
      "%s vs %s" % (h1[:12], h2[:12]))

print("\n%d passed, %d failed" % (passed, failed))
sys.exit(1 if failed else 0)

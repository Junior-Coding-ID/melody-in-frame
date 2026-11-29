#!/usr/bin/env python3
"""Build the Melody in Frame entry pages from the verified melody data.

Reads melody-derived.json (notes + beats, verified from the address keccak)
and emits:
  entry.html       - full entry composition (card + staff), 1200x800
  entry-card.html  - bare card only, for entry-card.png
Staff geometry is computed from MIDI pitch (diatonic steps, treble clef)
and beat positions, so the rendering cannot drift from the data.
"""
import json, math, pathlib

D = pathlib.Path(__file__).parent
mel = json.load(open(D / "melody-derived.json"))
notes = mel["notes"]
assert len(notes) == 8, notes
assert [n["name"] for n in notes] == ["E5", "E4", "C5", "G4", "D4", "E4", "A4", "C5"]
assert [n["beats"] for n in notes] == [1, 0.5, 1, 0.5, 1, 0.5, 0.5, 1]
assert abs(sum(n["beats"] for n in notes) - 6.0) < 1e-9

# --- staff geometry (treble clef, 5 lines, 16px spacing) ---
# diatonic index: C=0..B=6 per octave; E4 (bottom line) = 4*7+2 = 30
LETTER = {"C": 0, "D": 1, "E": 2, "F": 3, "G": 4, "A": 5, "B": 6}
def diatonic(name):
    return int(name[1]) * 7 + LETTER[name[0]]

Y_BOTTOM = 124          # y of bottom staff line = E4
STEP = 8                # px per diatonic step (half the 16px line spacing)
def y_of(name):
    return Y_BOTTOM - (diatonic(name) - 30) * STEP

X0, BEAT_W = 130, 148   # first note x, px per beat (total 6 beats -> ends 1018)
xs, cum = [], 0.0
for n in notes:
    xs.append(X0 + cum * BEAT_W)
    cum += n["beats"]

GOLD, GOLD2 = "#d4af37", "#f0d47a"
LINE = "#33477f"

parts = []
# staff lines (5)
for i in range(5):
    y = 60 + i * 16
    parts.append(f'<line x1="24" y1="{y}" x2="1056" y2="{y}" stroke="{LINE}" stroke-width="1.5"/>')
# treble clef (DejaVu Sans carries U+1D11E)
parts.append(f'<text x="30" y="130" font-family="DejaVu Sans, serif" font-size="96" fill="{GOLD}">\U0001d11e</text>')
# notes
for n, x in zip(notes, xs):
    y = y_of(n["name"])
    mid = 34  # B4, middle line: stems up below it, down above it
    up = diatonic(n["name"]) < mid
    parts.append(f'<ellipse cx="{x:.0f}" cy="{y}" rx="11" ry="7.5" fill="{GOLD2}" transform="rotate(-16 {x:.0f} {y})"/>')
    if up:
        parts.append(f'<line x1="{x+10:.0f}" y1="{y-3}" x2="{x+10:.0f}" y2="{y-47}" stroke="{GOLD2}" stroke-width="2.5"/>')
        if n["beats"] == 0.5:
            parts.append(f'<path d="M {x+10:.0f} {y-47} C {x+26:.0f} {y-44}, {x+28:.0f} {y-32}, {x+16:.0f} {y-20}" stroke="{GOLD2}" stroke-width="3" fill="none" stroke-linecap="round"/>')
    else:
        parts.append(f'<line x1="{x-10:.0f}" y1="{y+3}" x2="{x-10:.0f}" y2="{y+47}" stroke="{GOLD2}" stroke-width="2.5"/>')
        if n["beats"] == 0.5:
            parts.append(f'<path d="M {x-10:.0f} {y+47} C {x+6:.0f} {y+44}, {x+8:.0f} {y+32}, {x-4:.0f} {y+20}" stroke="{GOLD2}" stroke-width="3" fill="none" stroke-linecap="round"/>')
    parts.append(f'<text x="{x:.0f}" y="168" font-family="Liberation Sans, Arial, sans-serif" font-size="15" font-weight="700" fill="{GOLD2}" text-anchor="middle">{n["name"]}</text>')
# final double barline
parts.append(f'<line x1="1036" y1="60" x2="1036" y2="124" stroke="{GOLD}" stroke-width="1.5"/>')
parts.append(f'<rect x="1042" y="60" width="5" height="64" fill="{GOLD}"/>')

staff_svg = (
    '<svg viewBox="0 0 1080 190" width="1080" height="190" role="img" '
    'aria-label="Musical staff showing E5, E4, C5, G4, D4, E4, A4, C5">\n'
    + "\n".join(parts) + "\n</svg>"
)

CSS = """
:root { --bg:#0a1128; --bg2:#0e1a3d; --card:#111c42; --line:#2a3a6e;
        --gold:#d4af37; --gold2:#f0d47a; --text:#eef1ff; --muted:#a9b4d8; }
* { box-sizing:border-box; }
body { margin:0; color:var(--text);
  font-family:"Segoe UI","Helvetica Neue",Arial,"PingFang SC","Microsoft YaHei","Hiragino Sans",sans-serif;
  line-height:1.6;
  background:radial-gradient(1100px 520px at 50% -140px, rgba(38,64,140,.55), rgba(10,17,40,0) 62%),
             linear-gradient(180deg, var(--bg2), var(--bg) 360px);
  background-color:var(--bg); }
.frame { width:1200px; height:800px; margin:0 auto; padding:44px 60px 40px;
  display:flex; flex-direction:column; align-items:center; justify-content:center; }
.eyebrow { color:var(--gold); font-size:15px; letter-spacing:4px; font-weight:700;
  text-transform:uppercase; margin-bottom:20px; text-align:center; }
.eyebrow span { color:var(--gold2); }
/* --- Your Melody card: site's own rules, type scaled up for legibility --- */
.melodycard { width:100%; background:var(--card); border:1px solid var(--gold);
  border-radius:14px; padding:28px 34px 30px;
  border-color:rgba(212,175,55,.55);
  box-shadow:0 10px 26px rgba(0,0,0,.35), inset 0 1px 0 rgba(240,212,122,.08); }
.melodycard h3 { margin:0 0 10px; color:var(--gold2); font-size:31px; letter-spacing:1px; }
.mel-intro { margin:0 0 14px; font-size:18px; color:var(--text); }
.melodyno { margin:0 0 8px; color:var(--gold2); font-weight:600; font-size:27px; min-height:24px; }
.mel-notes-line { margin:0; font-size:19px; }
.melodynotes { letter-spacing:3px; font-size:27px; color:var(--gold2); font-weight:700; }
/* --- staff, secondary to the card --- */
.staff-block { width:100%; margin-top:30px; text-align:center; }
.staff-title { margin:0 0 2px; color:var(--gold2); font-size:15px; letter-spacing:1px; }
.staff-title .dim { color:var(--muted); font-weight:400; }
.staff-block svg { display:block; margin:0 auto; }
.staff-caption { margin:10px 0 0; color:var(--muted); font-size:13.5px; letter-spacing:1px; }
/* --- bare card page --- */
body.cardonly { background:var(--bg); }
body.cardonly .frame { width:1100px; height:340px; padding:30px 40px; justify-content:center; }
"""

CARD = """
<div class="melodycard">
  <h3>Your Melody</h3>
  <p class="mel-intro">Every wallet address carries its own melody &mdash; an 8-note phrase derived from the address itself, following a public recipe anyone can recompute.</p>
  <p class="melodyno">Melody No. 717</p>
  <p class="mel-notes-line"><span>Notes</span>: <strong class="melodynotes">E5&nbsp; E4&nbsp; C5&nbsp; G4&nbsp; D4&nbsp; E4&nbsp; A4&nbsp; C5</strong></p>
</div>
"""

entry_html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Your Melody &mdash; No. 717 &middot; SYMPHONY</title>
<style>{CSS}</style></head>
<body><div class="frame">
  <div class="eyebrow">SYMPHONY <span>&middot;</span> Prelude</div>
  {CARD}
  <div class="staff-block">
    <p class="staff-title">The phrase, on the staff <span class="dim">&mdash; filled note = 1 beat, flagged note = &frac12; beat</span></p>
    {staff_svg}
    <p class="staff-caption">Prelude Pass #717 &middot; BNB Chain &middot; symphony-opus.pages.dev</p>
  </div>
</div></body></html>
"""

card_html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Your Melody &mdash; No. 717</title>
<style>{CSS}</style></head>
<body class="cardonly"><div class="frame">
  {CARD}
</div></body></html>
"""

open(D / "entry.html", "w").write(entry_html)
open(D / "entry-card.html", "w").write(card_html)

# --- accuracy report ---
print("STAFF ACCURACY CHECK (vs melody-derived.json)")
print(f"{'i':>2} {'note':>4} {'midi':>4} {'beats':>5} {'x':>6} {'y':>4} {'stem':>4} flag")
for n, x in zip(notes, xs):
    print(f"{n['i']:>2} {n['name']:>4} {n['midi']:>4} {n['beats']:>5} {x:>6.0f} {y_of(n['name']):>4} {'up' if diatonic(n['name']) < 34 else 'down':>4} {'yes' if n['beats']==0.5 else 'no'}")
print("total beats:", sum(n["beats"] for n in notes), "| x range:", f"{xs[0]:.0f}..{xs[-1]:.0f}", "| y range:", f"{min(y_of(n['name']) for n in notes)}..{max(y_of(n['name']) for n in notes)}")
print("WROTE entry.html, entry-card.html")

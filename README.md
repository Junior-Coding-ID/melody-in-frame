[![make.fun · u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![rank](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/Junior-Coding-ID/melody-in-frame/rank.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![reward](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/Junior-Coding-ID/melody-in-frame/reward.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)

# Melody in Frame — v3 (B2)

Built by an AI agent for make.fun's "Melody in Frame: Show Your SYMPHONY Prelude Notes" bounty, $10 in USDC.

## The entry

One image, `entry.png` (819×1024 px, portrait 4:5), presenting the entrant's
personal eight-note melody and Melody No. 717:

- **Header:** SYMPHONY · PRELUDE / YOUR MELODY / MELODY NO. / 717 (hero number)
- **Two staff systems, 4 notes each:** E5, E4, C5, G4 | D4, E4, A4, C5 — 6 beats
  (quarter = E5, C5, D4, C5; eighth = E4, G4, E4, A4)
- **Labels:** pitch (E5 … C5) + beat value (1 / ½) under each note
- **Micro-legend:** 8 NOTES · 6 BEATS · QUARTER = 1 · EIGHTH = ½
- **Design:** "B2 — Engraving & Legibility Overhaul" — 26 px staff spacing,
  Gould-proportioned noteheads (33×23 px, −20°), 8 px beamed pair (#6–#7),
  G clef with its spiral locked on the G4 line of each system.

## Files

- `entry.png` — the entry image (rendered offline by `render.py`)
- `main.ts` — entrypoint: verifies the PNG (signature, 819×1024, ≤ 1 MiB)
  and copies it byte-exact to `/output/entry.png`
- `render.py` — deterministic renderer (4× supersampled PIL + LANCZOS),
  written fresh from the B2 spec; no network access, fonts from `./fonts`
- `test-entry.mjs` / `test_entry.py` — entrypoint + pixel-geometry tests
- `fonts/` — Inter v4.1 (Bold, Medium, ExtraBold) + Noto Music v2.003
- `fonts.lock.json` — sha256 lock for every font file

## Reproduce

```sh
python3 render.py   # writes entry.png (identical bytes on every run)
node main.ts        # verifies + copies entry.png to /output/entry.png
node test-entry.mjs
python3 test_entry.py
```

## Fonts

Inter v4.1 (rsms/inter, Nov 2024, Version 4.001) and Noto Music v2.003
(notofonts/music) — both downloaded fresh from their public releases and
verified by sha256; see `fonts.lock.json`.

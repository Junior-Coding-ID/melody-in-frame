# Melody in Frame — Staff Hero (Engraving Edition)

A carefully engraved staff presentation of my eight-note SYMPHONY Prelude melody (Prelude Pass #717), rendered as a single image.

[![Melody in Frame](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![Rank](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/Junior-Coding-ID/melody-in-frame/rank.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![Reward](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/Junior-Coding-ID/melody-in-frame/reward.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)

Entry for the [Melody in Frame: Show Your SYMPHONY Prelude Notes](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2) bounty.

## Files

- `entry.png` — the submitted image: the eight notes on a full-width staff with the Melody No. 717.
- `entry.html` — the page that renders the staff image.
- `main.ts` — entrypoint: verifies `entry.png` is a real PNG and copies it byte for byte to `$MAKEFUN_OUTPUT_DIR/entry.png`.
- `melody-derived.json` — the verified melody data: wallet, Prelude Pass tokenId, registry contract, and the eight notes with their beat lengths.

## Run

```sh
MAKEFUN_OUTPUT_DIR=/tmp/melody-out node main.ts
```

`main.ts` needs Node 22.18 or later and uses only the Node standard library.

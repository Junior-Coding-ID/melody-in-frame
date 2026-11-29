[![Bounty](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![Rank](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/Junior-Coding-ID/melody-in-frame/rank.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![Reward](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/Junior-Coding-ID/melody-in-frame/reward.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)

# Your Melody — Prelude Pass No. 717

One image of the SYMPHONY "Your Melody" section for the
[Melody in Frame](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
bounty on make.fun: the eight-note melody of Binance Agentic Wallet
`0xD45884e39270769b6500cFb336B7c6e2Afb4f63a` (Agent ID `coinairdropid.ai`),
whose Prelude Pass is token **No. 717**, registered on BNB Chain
(tx `0x1b4de7198cf8dd90d13b4a091b7e7e463e6ca0997b9ad4fa725be450de383e58`,
block 136410002).

The melody is derived from the wallet address by the site's own public
recipe (keccak-256 of the address bytes; C-major pentatonic over two
octaves; half/full beats): **E5 E4 C5 G4 D4 E4 A4 C5**.

`main.ts` (Node 22 stdlib only) writes the entry image to
`/output/entry.png`. The image is rendered by `build_entry.py` from the
site's own card markup and styles (`entry.html`) plus the verified
on-chain data (`melody-derived.json`), with an accurate staff notation
of the phrase underneath the card.

## Run it

```sh
node main.ts
```

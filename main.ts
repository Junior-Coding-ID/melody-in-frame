// main.ts — Melody in Frame entry program (Node 22 stdlib only).
//
// Writes the entry image to /output/entry.png: a faithful render of the
// SYMPHONY "Your Melody" card for Prelude Pass No. 717 (wallet
// 0xD45884e39270769b6500cFb336B7c6e2Afb4f63a, registered on-chain at
// BSC block 136410002), plus an accurate staff notation of its eight
// notes. The image itself is pre-rendered by build_entry.py from the
// site's own card markup and styles plus the verified on-chain data
// (see melody-derived.json); this program only copies that asset into
// the grader's output directory, deterministically, with no network.
//
// Run: node main.ts  (Node >= 22.18 runs TypeScript natively)
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const scriptDir = dirname(fileURLToPath(import.meta.url));
const source = join(scriptDir, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");

if (!existsSync(source)) {
  throw new Error(`entry image missing: ${source}`);
}
// Read once, validate the PNG magic, then write the same bytes out:
// a single read keeps the validated bytes identical to the written ones.
const data = readFileSync(source);
const pngMagic = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (!data.subarray(0, 8).equals(pngMagic)) {
  throw new Error("source entry.png is not a PNG");
}
mkdirSync(outDir, { recursive: true });
writeFileSync(target, data);
console.log(`wrote ${target} (${data.length} bytes)`);

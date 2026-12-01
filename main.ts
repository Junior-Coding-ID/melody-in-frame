// Melody in Frame v3 (B2) — entrypoint.
//
// The entry image is rendered offline by render.py (deterministic, from the
// B2 spec) and committed as entry.png. This program only verifies that image
// and copies it byte-exact to /output/entry.png, so the two grading runs are
// identical by construction.
//
// Gate (kit RULES.txt): /output/entry.png must be a whole PNG, at most
// 1024x1024 pixels and at most 1 MiB. This entry is 819x1024.
import { copyFile, mkdir, readFile, stat } from "node:fs/promises";

const PNG_SIG = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

const data = await readFile("entry.png");
if (!data.subarray(0, 8).equals(PNG_SIG)) {
  throw new Error("entry.png: bad PNG signature");
}
const width = data.readUInt32BE(16);
const height = data.readUInt32BE(20);
if (width !== 819 || height !== 1024) {
  throw new Error(`entry.png: expected 819x1024, got ${width}x${height}`);
}
if (data.length > 1048576) {
  throw new Error(`entry.png: ${data.length} bytes exceeds the 1 MiB gate`);
}
await mkdir("/output", { recursive: true });
await copyFile("entry.png", "/output/entry.png");
const out = await stat("/output/entry.png");
if (out.size !== data.length) {
  throw new Error("copy size mismatch");
}
console.log(`entry.png ${width}x${height} ${data.length} bytes -> /output/entry.png`);

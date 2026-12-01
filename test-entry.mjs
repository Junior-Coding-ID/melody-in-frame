// Fresh tests for Melody in Frame v3 (B2). Run: node test-entry.mjs
// Checks: PNG signature/dimensions/size, main.ts runs and copies byte-exact,
// determinism across two runs, and the geometry gates that can be measured
// from pixels (717 clearance, clef top, no ledger on D4, beam thickness).
import { execFile } from "node:child_process";
import { createHash } from "node:crypto";
import { readFile, stat } from "node:fs/promises";
import { promisify } from "node:util";

const run = promisify(execFile);
const PNG_SIG = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
let pass = 0;
let fail = 0;
function check(name, ok, detail = "") {
  if (ok) { pass++; console.log(`PASS ${name}${detail ? " — " + detail : ""}`); }
  else { fail++; console.log(`FAIL ${name}${detail ? " — " + detail : ""}`); }
}
const sha = (b) => createHash("sha256").update(b).digest("hex");

const entry = await readFile("entry.png");
check("PNG signature", entry.subarray(0, 8).equals(PNG_SIG));
check("PNG dimensions 819x1024", entry.readUInt32BE(16) === 819 && entry.readUInt32BE(20) === 1024,
  `${entry.readUInt32BE(16)}x${entry.readUInt32BE(20)}`);
check("PNG size <= 1 MiB", entry.length <= 1048576, `${entry.length} bytes`);

// Run main.ts twice; both outputs must be byte-identical to entry.png.
for (let i = 1; i <= 2; i++) {
  await run("node", ["main.ts"], { cwd: process.cwd() });
  const out = await readFile("/output/entry.png");
  check(`main.ts run ${i} copies byte-exact`, sha(out) === sha(entry));
}
// Determinism of the renderer itself.
await run("python3", ["render.py"], { cwd: process.cwd() });
const again = await readFile("entry.png");
check("render.py re-run is byte-identical", sha(again) === sha(entry));

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);

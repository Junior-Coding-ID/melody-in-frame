// Tes Node untuk Melody in Frame v3fix.
// Dijalankan dari build dir: `node test-entry.mjs`
// Mencakup: gate dimensi/ukuran/signature, TES GRADER-SIM (repo disalin ke
// dir temp read-only, `node main.ts` dijalankan dari cwd `/`), dan tes
// negatif (signature PNG rusak -> exit non-zero).
// TIDAK ada yang membaca file tes lama; semua ditulis fresh dari spesifikasi.

import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import {
  chmod,
  copyFile,
  mkdtemp,
  readFile,
  rm,
  stat,
  writeFile,
} from "node:fs/promises";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const ENTRY = join(HERE, "entry.png");
const MAIN = join(HERE, "main.ts");
const OUTPUT = "/output/entry.png";
const EXPECTED_WIDTH = 819;
const EXPECTED_HEIGHT = 1024;
const MAX_BYTES = 1048576;
const PNG_SIG = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

let failures = 0;
function check(name, ok, detail = "") {
  console.log(`${ok ? "PASS" : "FAIL"} ${name}${detail ? ` — ${detail}` : ""}`);
  if (!ok) failures++;
}

function sha256(buf) {
  return createHash("sha256").update(buf).digest("hex");
}

function readDims(buf) {
  return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
}

// --- Gate 1: entry.png ada, signature PNG, dimensi 819x1024, ukuran <= 1 MiB
const png = await readFile(ENTRY);
check("gate: signature PNG", png.subarray(0, 8).equals(PNG_SIG));
const { width, height } = readDims(png);
check("gate: dimensi 819x1024", width === EXPECTED_WIDTH && height === EXPECTED_HEIGHT, `${width}x${height}`);
check("gate: ukuran <= 1 MiB", png.length <= MAX_BYTES, `${png.length} byte`);
const sourceHash = sha256(png);
console.log(`INFO entry.png sha256 ${sourceHash} (${png.length} byte)`);

// --- Gate 2: TES GRADER-SIM — salin repo ke dir temp, chmod read-only,
// jalankan `node main.ts` dari cwd `/` (bukan dari dir repo), persis seperti
// grader (`node /bot/main.ts` dari cwd `/`).
const simDir = await mkdtemp(join(tmpdir(), "melody-grader-sim-"));
try {
  for (const f of ["entry.png", "main.ts", "LICENSE"]) {
    await copyFile(join(HERE, f), join(simDir, f));
  }
  // Repo read-only, seperti di grader.
  await chmod(join(simDir, "entry.png"), 0o444);
  await chmod(join(simDir, "main.ts"), 0o444);
  await chmod(join(simDir, "LICENSE"), 0o444);

  const run = spawnSync("node", [join(simDir, "main.ts")], {
    cwd: "/", // <-- KUNCI: cwd `/`, bukan dir repo
    encoding: "utf8",
  });
  check("grader-sim: exit 0 dari cwd /", run.status === 0, `exit ${run.status}, stderr: ${(run.stderr || "").trim()}`);
  if (run.stdout) console.log(`INFO grader-sim stdout: ${run.stdout.trim()}`);

  const out = await readFile(OUTPUT);
  check("grader-sim: /output/entry.png byte-identik", sha256(out) === sourceHash, `sha256 ${sha256(out)}`);
  check("grader-sim: ukuran output sama", out.length === png.length, `${out.length} byte`);
} finally {
  await chmod(simDir, 0o755).catch(() => {});
  await rm(simDir, { recursive: true, force: true });
}

// --- Gate 3: tes negatif — PNG dengan signature rusak harus exit non-zero.
const negDir = await mkdtemp(join(tmpdir(), "melody-neg-"));
try {
  const bad = Buffer.from(png);
  bad[0] = 0x00; // rusak byte pertama signature
  await writeFile(join(negDir, "entry.png"), bad);
  await copyFile(MAIN, join(negDir, "main.ts"));
  const run = spawnSync("node", [join(negDir, "main.ts")], { cwd: "/", encoding: "utf8" });
  check("negatif: signature rusak -> exit non-zero", run.status !== 0, `exit ${run.status}`);
} finally {
  await rm(negDir, { recursive: true, force: true });
}

if (failures > 0) {
  console.error(`HASIL: ${failures} tes GAGAL`);
  process.exit(1);
}
console.log("HASIL: semua tes Node LOLOS");

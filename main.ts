// Melody in Frame — v3fix entry program.
// Bounty: https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2
// Tugas program ini: salin entry.png (819x1024, <= 1 MiB) ke /output/entry.png
// byte-exact, setelah memverifikasi signature PNG, dimensi, dan ukuran.
//
// PERBAIKAN v3fix (bug runtime v3): v3 membaca "entry.png" dengan path relatif
// terhadap cwd. Grader menjalankan `node /bot/main.ts` dari cwd `/` dengan repo
// read-only, jadi readFile("entry.png") kena ENOENT -> exit 1. Program ini
// TIDAK PERNAH memakai path relatif terhadap cwd dan TIDAK hardcode /bot:
// lokasi entry.png selalu diselesaikan terhadap lokasi file program sendiri
// lewat `new URL("./entry.png", import.meta.url)`.

import { copyFile, mkdir, readFile, stat } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { join } from "node:path";

// Spesifikasi gambar yang disahkan (B2, byte-exact, jangan diubah):
const EXPECTED_WIDTH = 819;
const EXPECTED_HEIGHT = 1024;
const MAX_BYTES = 1048576; // 1 MiB, batas kit
const PNG_SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

// Path absolut entry.png, diturunkan dari lokasi main.ts sendiri —
// bekerja dari cwd manapun (/, /bot, /tmp, ...), tanpa hardcode /bot.
const ENTRY_PATH = fileURLToPath(new URL("./entry.png", import.meta.url));
const OUTPUT_DIR = "/output";
const OUTPUT_PATH = join(OUTPUT_DIR, "entry.png");

// Verifikasi isi PNG: signature 8 byte, lebar/tinggi dari chunk IHDR
// (UInt32BE di offset 16 dan 20), dan ukuran <= 1 MiB.
// Semua pelanggaran -> throw, supaya proses exit non-zero.
function verifyPng(bytes: Buffer): { width: number; height: number } {
  if (bytes.length > MAX_BYTES) {
    throw new Error(
      `entry.png terlalu besar: ${bytes.length} byte (maks ${MAX_BYTES})`,
    );
  }
  if (bytes.length < 24 || !bytes.subarray(0, 8).equals(PNG_SIGNATURE)) {
    throw new Error("entry.png bukan PNG yang valid (signature salah)");
  }
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  if (width !== EXPECTED_WIDTH || height !== EXPECTED_HEIGHT) {
    throw new Error(
      `dimensi salah: ${width}x${height} (harus ${EXPECTED_WIDTH}x${EXPECTED_HEIGHT})`,
    );
  }
  return { width, height };
}

async function main(): Promise<void> {
  const bytes = await readFile(ENTRY_PATH);
  const { width, height } = verifyPng(bytes);

  await mkdir(OUTPUT_DIR, { recursive: true });
  await copyFile(ENTRY_PATH, OUTPUT_PATH);

  // Verifikasi hasil salinan: ukuran harus sama persis (byte-exact).
  const outStat = await stat(OUTPUT_PATH);
  if (outStat.size !== bytes.length) {
    throw new Error(
      `salinan tidak lengkap: /output/entry.png ${outStat.size} byte, sumber ${bytes.length} byte`,
    );
  }

  console.log(
    `OK entry.png ${width}x${height} ${bytes.length} byte -> /output/entry.png (byte-exact)`,
  );
}

await main();

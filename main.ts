import * as fs from "node:fs";
import * as path from "node:path";
import { fileURLToPath } from "node:url";

// Melody in Frame — entrypoint: copy the verified entry.png into the
// make.fun output directory, byte for byte, after checking it is a real PNG.
const PNG_SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

function main(): void {
  const here = path.dirname(fileURLToPath(import.meta.url));
  const sourcePath = path.join(here, "entry.png");
  const outputDirRaw = process.env.MAKEFUN_OUTPUT_DIR;
  const outputDir =
    outputDirRaw !== undefined && outputDirRaw !== "" ? outputDirRaw : "/output";
  const outputPath = path.join(outputDir, "entry.png");

  if (!fs.existsSync(sourcePath)) {
    throw new Error(`entry.png not found next to main.ts (looked at ${sourcePath})`);
  }

  const bytes = fs.readFileSync(sourcePath);

  if (bytes.length < PNG_SIGNATURE.length) {
    throw new Error(
      `entry.png is too small to be a PNG (${bytes.length} bytes, need at least ${PNG_SIGNATURE.length})`,
    );
  }

  if (!bytes.subarray(0, PNG_SIGNATURE.length).equals(PNG_SIGNATURE)) {
    throw new Error(
      "entry.png is not a PNG file: its first 8 bytes do not match the PNG signature",
    );
  }

  fs.mkdirSync(outputDir, { recursive: true });
  fs.writeFileSync(outputPath, bytes);

  // Verify the copy before reporting success: a silent short write must
  // never pass as a valid entry.
  const written = fs.readFileSync(outputPath);
  if (!written.equals(bytes)) {
    throw new Error(
      `verification failed: ${outputPath} (${written.length} bytes) does not match entry.png (${bytes.length} bytes)`,
    );
  }

  console.log(`Wrote ${bytes.length} bytes to ${outputPath}`);
}

main();

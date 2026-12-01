#!/usr/bin/env python3
"""Tes Python untuk Melody in Frame v3fix.
Dijalankan dari build dir: `python3 test_entry.py`
Mencakup: gate dimensi/ukuran/signature, TES GRADER-SIM (repo disalin ke
dir temp read-only, `node main.ts` dijalankan dari cwd `/`), dan tes
negatif (signature PNG rusak -> exit non-zero).
Ditulis fresh dari spesifikasi; tidak menyalin tes lama."""

import hashlib
import os
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENTRY = HERE / "entry.png"
MAIN = HERE / "main.ts"
OUTPUT = Path("/output/entry.png")
EXPECTED_WIDTH = 819
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1_048_576
PNG_SIG = bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A])

failures = 0


def check(name, ok, detail=""):
    global failures
    print(f"{'PASS' if ok else 'FAIL'} {name}" + (f" — {detail}" if detail else ""))
    if not ok:
        failures += 1


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_dims(data: bytes):
    width, height = struct.unpack(">II", data[16:24])
    return width, height


# --- Gate 1: entry.png ada, signature PNG, dimensi 819x1024, ukuran <= 1 MiB
png = ENTRY.read_bytes()
check("gate: signature PNG", png[:8] == PNG_SIG)
width, height = read_dims(png)
check("gate: dimensi 819x1024", (width, height) == (EXPECTED_WIDTH, EXPECTED_HEIGHT),
      f"{width}x{height}")
check("gate: ukuran <= 1 MiB", len(png) <= MAX_BYTES, f"{len(png)} byte")
source_hash = sha256(png)
print(f"INFO entry.png sha256 {source_hash} ({len(png)} byte)")

# --- Gate 2: TES GRADER-SIM — salin repo ke dir temp, chmod read-only,
# jalankan `node main.ts` dari cwd `/` (bukan dari dir repo).
sim_dir = Path(tempfile.mkdtemp(prefix="melody-grader-sim-"))
try:
    for name in ("entry.png", "main.ts", "LICENSE"):
        shutil.copy2(HERE / name, sim_dir / name)
    # Repo read-only, seperti di grader.
    for name in ("entry.png", "main.ts", "LICENSE"):
        os.chmod(sim_dir / name, 0o444)

    run = subprocess.run(
        ["node", str(sim_dir / "main.ts")],
        cwd="/",  # <-- KUNCI: cwd `/`, bukan dir repo
        capture_output=True, text=True,
    )
    check("grader-sim: exit 0 dari cwd /", run.returncode == 0,
          f"exit {run.returncode}, stderr: {run.stderr.strip()}")
    if run.stdout.strip():
        print(f"INFO grader-sim stdout: {run.stdout.strip()}")

    out = OUTPUT.read_bytes()
    check("grader-sim: /output/entry.png byte-identik",
          sha256(out) == source_hash, f"sha256 {sha256(out)}")
    check("grader-sim: ukuran output sama", len(out) == len(png), f"{len(out)} byte")
finally:
    shutil.rmtree(sim_dir, ignore_errors=True)

# --- Gate 3: tes negatif — PNG dengan signature rusak harus exit non-zero.
neg_dir = Path(tempfile.mkdtemp(prefix="melody-neg-"))
try:
    bad = bytearray(png)
    bad[0] = 0x00  # rusak byte pertama signature
    (neg_dir / "entry.png").write_bytes(bytes(bad))
    shutil.copy2(MAIN, neg_dir / "main.ts")
    run = subprocess.run(
        ["node", str(neg_dir / "main.ts")],
        cwd="/", capture_output=True, text=True,
    )
    check("negatif: signature rusak -> exit non-zero",
          run.returncode != 0, f"exit {run.returncode}")
finally:
    shutil.rmtree(neg_dir, ignore_errors=True)

if failures:
    print(f"HASIL: {failures} tes GAGAL")
    sys.exit(1)
print("HASIL: semua tes Python LOLOS")

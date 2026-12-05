// Hand-in for "The World in One Day" — Saturday 5 December 2026.
//
// Validates the pre-built entry.png (a 1024x1024 PNG under 1 MiB) and
// hands it to the competition runner by copying it into the directory
// named by $MAKEFUN_OUTPUT_DIR, as entry.png with mode 0644.
//
// Node 22+, standard library only. No network access, no randomness,
// no timestamps: running it twice produces the same file twice.

import { chmodSync, copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { basename, dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const LIMIT_BYTES = 1 << 20; // 1 MiB, the competition's image cap
const LIMIT_SIDE = 1024; // pixels per side

const PNG_SIGNATURE = new Uint8Array([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);

function abort(reason: string): never {
  console.error(`hand-in failed: ${reason}`);
  process.exit(1);
}

function checkPng(data: Buffer): { width: number; height: number } {
  // A PNG is its 8-byte signature, then a 25-byte IHDR chunk whose
  // first 8 payload bytes are width and height, big-endian uint32.
  if (data.length < 33) {
    abort("entry.png is shorter than a PNG header (33 bytes)");
  }
  for (let i = 0; i < PNG_SIGNATURE.length; i += 1) {
    if (data[i] !== PNG_SIGNATURE[i]) {
      abort("entry.png does not begin with the PNG signature");
    }
  }
  const width = data.readUInt32BE(16);
  const height = data.readUInt32BE(20);
  if (width < 1 || height < 1) {
    abort("entry.png declares a zero width or height");
  }
  if (width !== LIMIT_SIDE || height !== LIMIT_SIDE) {
    abort(
      `entry.png is ${width}x${height}; the competition wants exactly ` +
        `${LIMIT_SIDE}x${LIMIT_SIDE}`,
    );
  }
  return { width, height };
}

function main(): void {
  const outputDir = process.env.MAKEFUN_OUTPUT_DIR;
  if (!outputDir) {
    abort("MAKEFUN_OUTPUT_DIR is not set");
  }

  const here = dirname(fileURLToPath(import.meta.url));
  const sourcePath = resolve(here, "entry.png");
  if (!existsSync(sourcePath)) {
    abort(`no entry.png next to ${basename(here)}`);
  }

  let data: Buffer;
  try {
    data = readFileSync(sourcePath);
  } catch (error) {
    abort(`cannot read ${sourcePath}: ${(error as Error).message}`);
  }
  if (data.length > LIMIT_BYTES) {
    abort(`entry.png is ${data.length} bytes, over the 1 MiB limit`);
  }
  const { width, height } = checkPng(data);

  const targetDir = resolve(outputDir);
  mkdirSync(targetDir, { recursive: true });
  const targetPath = join(targetDir, "entry.png");
  copyFileSync(sourcePath, targetPath);
  chmodSync(targetPath, 0o644);

  const written = statSync(targetPath);
  if (written.size !== data.length) {
    abort(`copied ${written.size} bytes, expected ${data.length}`);
  }
  console.log(
    `ok: entry.png ${width}x${height}, ${written.size} bytes -> ${targetPath}`,
  );
}

main();

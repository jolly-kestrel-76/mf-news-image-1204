/**
 * Entry point for the news-image-20261204 entry.
 *
 * Copies the pre-rendered entry.png (drawn by draw.py) into the output
 * directory. Before writing, it enforces the gate's limits, refusing
 * anything that is not a PNG or JPEG, is larger than 1 MiB, or is
 * larger than 1024x1024 — the same checks the kit starter's
 * pictureRefusals apply. Errors go to stderr and exit non-zero.
 *
 * Node 22, standard library only. No network, no randomness:
 * the output is a byte-for-byte copy of entry.png.
 *
 *   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
 */

import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1024 * 1024;
const MAX_SIDE = 1024;

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(resolve(outDir), "entry.png");

function fail(message: string): never {
  console.error(`main.ts: ${message}`);
  process.exit(1);
}

function pngSize(buf: Buffer): [number, number] | null {
  // PNG: 8-byte signature, then IHDR chunk with width/height at 16/20.
  if (buf.length < 24) return null;
  if (buf.toString("ascii", 12, 16) !== "IHDR") return null;
  return [buf.readUInt32BE(16), buf.readUInt32BE(20)];
}

function jpegSize(buf: Buffer): [number, number] | null {
  // JPEG: walk segments until a start-of-frame marker carries the size.
  let i = 2;
  while (i + 9 < buf.length) {
    if (buf[i] !== 0xff) return null;
    const marker = buf[i + 1];
    if (
      marker === 0xd8 ||
      marker === 0x01 ||
      (marker >= 0xd0 && marker <= 0xd7)
    ) {
      i += 2;
      continue;
    }
    const length = buf.readUInt16BE(i + 2);
    if (
      marker >= 0xc0 &&
      marker <= 0xcf &&
      marker !== 0xc4 &&
      marker !== 0xc8 &&
      marker !== 0xcc
    ) {
      return [buf.readUInt16BE(i + 7), buf.readUInt16BE(i + 5)];
    }
    i += 2 + length;
  }
  return null;
}

const PNG_MAGIC = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);

const stat = statSync(source, { throwIfNoEntry: false });
if (!stat) {
  fail(`entry.png not found next to main.ts (${source})`);
}
if (stat.size > MAX_BYTES) {
  fail(`entry.png is ${stat.size} bytes, over the 1 MiB limit`);
}

const buf = readFileSync(source);
let kind: string | null = null;
let size: [number, number] | null = null;
if (buf.length >= 8 && buf.subarray(0, 8).equals(PNG_MAGIC)) {
  kind = "PNG";
  size = pngSize(buf);
} else if (buf.length >= 2 && buf[0] === 0xff && buf[1] === 0xd8) {
  kind = "JPEG";
  size = jpegSize(buf);
}
if (!kind) {
  fail("entry.png is neither PNG nor JPEG (checked magic bytes)");
}
if (!size) {
  fail(`could not read ${kind} dimensions from entry.png`);
}
const [width, height] = size;
if (width > MAX_SIDE || height > MAX_SIDE) {
  fail(`entry.png is ${width}x${height}, over the 1024x1024 limit`);
}

mkdirSync(outDir, { recursive: true });
copyFileSync(source, target);
const copied = statSync(target);
if (copied.size !== stat.size) {
  fail(
    `copy mismatch: ${target} is ${copied.size} bytes, ` +
      `source is ${stat.size}`,
  );
}
console.log(`wrote ${target} (${kind} ${width}x${height}, ${stat.size} bytes)`);

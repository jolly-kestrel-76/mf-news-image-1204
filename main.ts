// Entry point for the news-image-20261204 submission.
//
// The picture itself is drawn ahead of time by draw.py and committed as
// entry.png next to this file.  At run time this program checks the image
// against the competition's caps -- a PNG or JPEG of at most 1024 x 1024
// pixels and at most 1 MiB -- and then copies it, byte for byte, to
// entry.png inside $MAKEFUN_OUTPUT_DIR (default /output).

import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1_048_576; // 1 MiB
const MAX_SIDE = 1024;

const here = dirname(fileURLToPath(import.meta.url));
const sourcePath = join(here, "entry.png");

function fail(message: string): never {
  console.error(`main.ts: ${message}`);
  process.exit(1);
}

// --- format sniffing -------------------------------------------------------

function sniffFormat(buf: Buffer): "png" | "jpeg" | null {
  const pngMagic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (pngMagic.every((byte, i) => buf[i] === byte)) return "png";
  if (buf[0] === 0xff && buf[1] === 0xd8 && buf[2] === 0xff) return "jpeg";
  return null;
}

// --- dimension readers -----------------------------------------------------

function pngSize(buf: Buffer): { width: number; height: number } {
  // The IHDR chunk starts at byte 8; its width and height fields are
  // big-endian uint32s at offsets 16 and 20.
  return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
}

// Start-of-frame markers: the whole Cx family except C4 (DHT),
// C8 (reserved "JPG") and CC (DAC), which have a different payload.
const SOF_MARKERS = new Set([
  0xc0, 0xc1, 0xc2, 0xc3, 0xc5, 0xc6, 0xc7,
  0xc9, 0xca, 0xcb, 0xcd, 0xce, 0xcf,
]);

function jpegSize(buf: Buffer): { width: number; height: number } {
  // Walk the marker segments until a start-of-frame segment turns up;
  // it carries the frame height and width right after its length field.
  let pos = 2; // skip the SOI marker (FF D8)
  while (pos + 9 < buf.length) {
    if (buf[pos] !== 0xff) fail("corrupt JPEG: expected a marker segment");
    while (buf[pos + 1] === 0xff) pos += 1; // tolerate padding bytes
    const marker = buf[pos + 1];
    if (SOF_MARKERS.has(marker)) {
      return { height: buf.readUInt16BE(pos + 5), width: buf.readUInt16BE(pos + 7) };
    }
    const segmentLength = buf.readUInt16BE(pos + 2);
    if (segmentLength < 2) fail("corrupt JPEG: bad segment length");
    pos += 2 + segmentLength;
  }
  fail("corrupt JPEG: no start-of-frame segment found");
}

// --- the run itself --------------------------------------------------------

function main(): void {
  let raw: Buffer;
  try {
    raw = readFileSync(sourcePath);
  } catch {
    fail(`cannot read ${sourcePath}`);
  }

  const byteSize = statSync(sourcePath).size;
  if (byteSize !== raw.length) fail("file changed while it was being read");
  if (byteSize > MAX_BYTES) {
    fail(`entry is ${byteSize} bytes, over the ${MAX_BYTES}-byte cap`);
  }

  const format = sniffFormat(raw);
  if (format === null) fail("entry is neither a PNG nor a JPEG");
  const { width, height } = format === "png" ? pngSize(raw) : jpegSize(raw);
  if (width > MAX_SIDE || height > MAX_SIDE) {
    fail(`entry is ${width}x${height}, over the ${MAX_SIDE}x${MAX_SIDE} cap`);
  }

  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  mkdirSync(outDir, { recursive: true });
  const targetPath = join(outDir, "entry.png");
  copyFileSync(sourcePath, targetPath);

  // Read the copy back and compare, so a truncated write can never pass.
  const written = readFileSync(targetPath);
  if (!written.equals(raw)) fail("the copied file differs from the original");

  console.log(
    `entry.png: ${format} ${width}x${height}, ${byteSize} bytes -> ${targetPath}`,
  );
}

main();

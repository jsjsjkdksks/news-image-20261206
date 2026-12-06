// News image 2026-12-06 — entry program.
//
// The image is built at build time (see tools/render.py, which draws the
// front page from the verified stories in news.json) and shipped in this
// repository as entry.png. This program's only job is to hand that image to
// the grader: copy it to /output/entry.png and check it fits the gate
// limits (PNG, at most 1024x1024, at most 1 MiB). It makes no network
// calls, reads no clock and uses no randomness, so every run writes the
// exact same bytes.
import { copyFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1048576;
const MAX_DIM = 1024;
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const here = dirname(fileURLToPath(import.meta.url));
const src = join(here, "entry.png");
const dst = join(outDir, "entry.png");

if (!existsSync(src)) {
  throw new Error(`entry.png not found beside main.ts (${src})`);
}
mkdirSync(outDir, { recursive: true });
copyFileSync(src, dst);

const buf = readFileSync(dst);
const srcHash = createHash("sha256").update(readFileSync(src)).digest("hex");
const dstHash = createHash("sha256").update(buf).digest("hex");
if (srcHash !== dstHash) {
  throw new Error(`copy mismatch: ${src} (${srcHash}) != ${dst} (${dstHash})`);
}
if (!buf.subarray(0, 8).equals(PNG_MAGIC)) {
  throw new Error("entry.png is not a PNG file");
}
const width = buf.readUInt32BE(16);
const height = buf.readUInt32BE(20);
if (width > MAX_DIM || height > MAX_DIM) {
  throw new Error(`image too large: ${width}x${height} (limit ${MAX_DIM}x${MAX_DIM})`);
}
if (buf.length > MAX_BYTES) {
  throw new Error(`image over 1 MiB: ${buf.length} bytes`);
}
console.log(`wrote ${dst} — ${width}x${height}, ${buf.length} bytes`);

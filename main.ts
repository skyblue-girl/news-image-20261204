// Ember-free news-image entry (Node 22, standard library only): the image
// is entry.png beside this file, drawn at build time by render.py, and this
// program copies it to /output/entry.png. The copy is byte for byte, so two
// runs write identical bytes. The gate takes a whole PNG or JPEG of at most
// 1 MiB and 1024 by 1024 pixels; this program checks those limits on stderr
// before it copies, so a local run shows a problem before you submit.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, statSync } from 'node:fs';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

// CRC-32 table (IEEE), built once at load, ahead of the code below that uses it.
const crcTable: number[] = (() => {
  const table: number[] = [];
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    table.push(c >>> 0);
  }
  return table;
})();

const SRC = new URL('./entry.png', import.meta.url);
const DEST = join(process.env.MAKEFUN_OUTPUT_DIR ?? '/output', 'entry.png');

const problems = checkPicture(readFileSync(SRC));
if (problems.length > 0) {
  for (const line of problems) console.error(`main.ts: ${line}`);
  process.exit(1);
}
copyFileSync(SRC, DEST);
console.log(`main.ts: wrote ${DEST} (${statSync(SRC).size} bytes)`);

// ---- picture limits: PNG or JPEG, at most 1 MiB and 1024x1024 ----

function checkPicture(bytes: Buffer): string[] {
  const found: string[] = [];
  if (bytes.length > 1048576) {
    found.push(`entry.png is ${bytes.length} bytes (max 1048576)`);
  }
  const size = pngSize(bytes) ?? jpegSize(bytes);
  if (size === null) {
    found.push('entry.png is neither a PNG nor a JPEG');
  } else if (size.width > 1024 || size.height > 1024) {
    found.push(`entry.png is ${size.width}x${size.height} pixels (max 1024x1024)`);
  }
  if (pngSize(bytes) !== null) {
    const whole = pngWhole(bytes);
    if (whole !== null) found.push(whole);
  }
  return found;
}

/**
 * The gate also wants a whole image: every PNG chunk with a good checksum,
 * through to IEND. Returns the first problem, or null when the file is whole.
 */
function pngWhole(b: Buffer): string | null {
  let at = 8;
  let sawIend = false;
  while (at + 12 <= b.length) {
    const len = b.readUInt32BE(at);
    const type = b.toString('ascii', at + 4, at + 8);
    if (at + 12 + len > b.length) return `entry.png is cut off inside its ${type} chunk`;
    let crc = 0xffffffff;
    for (let i = at + 4; i < at + 8 + len; i++) {
      crc = crcTable[(crc ^ b[i]!) & 0xff]! ^ (crc >>> 8);
    }
    if ((crc ^ 0xffffffff) >>> 0 !== b.readUInt32BE(at + 8 + len)) {
      return `entry.png has a bad checksum in its ${type} chunk`;
    }
    at += 12 + len;
    if (type === 'IEND') {
      sawIend = true;
      break;
    }
  }
  if (!sawIend) return 'entry.png has no IEND chunk';
  if (at !== b.length) return 'entry.png has bytes after its IEND chunk';
  return null;
}

/** Width and height from a PNG's IHDR chunk, or null when not a PNG. */
function pngSize(b: Buffer): { width: number; height: number } | null {
  const sig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (b.length < 24 || !sig.every((v, i) => b[i] === v)) return null;
  if (b.toString('ascii', 12, 16) !== 'IHDR') return null;
  return { width: b.readUInt32BE(16), height: b.readUInt32BE(20) };
}

/** Width and height from a JPEG's first frame header, or null when not a JPEG. */
function jpegSize(b: Buffer): { width: number; height: number } | null {
  if (b.length < 3 || b[0] !== 0xff || b[1] !== 0xd8 || b[2] !== 0xff) return null;
  let at = 2;
  while (at + 9 <= b.length && b[at] === 0xff) {
    const marker = b[at + 1]!;
    if (marker === 0xff) at += 1;
    else if (marker === 0x01 || (marker >= 0xd0 && marker <= 0xd8)) at += 2;
    else if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) {
      return { width: b.readUInt16BE(at + 7), height: b.readUInt16BE(at + 5) };
    } else if (marker === 0xd9 || marker === 0xda) return null;
    else at += 2 + b.readUInt16BE(at + 2);
  }
  return null;
}

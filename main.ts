// news-image-20261128: copies the entry image (entry.png, beside this file)
// to the output directory. Node 22, standard library only, no network.
// The image is a newspaper front page summing up Saturday 28 November 2026:
// Anthropic denies Claude sabotaged work; Taiwan votes under Chinese
// pressure; Black Friday online spending hits a record $13.1B; a record
// drone night over Russia; Victoria swings right; a Houthi missile is
// downed over Riyadh. It was composed with PIL (build-image.py) from real
// fonts, so every word is legible and nothing is garbled.
//
// Run it:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { closeSync, copyFileSync, existsSync, fstatSync, mkdirSync, openSync, readSync } from 'node:fs';
import { join } from 'node:path';

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const src = new URL('./entry.png', import.meta.url);
if (!existsSync(outDir)) mkdirSync(outDir, { recursive: true });
copyFileSync(src, join(outDir, 'entry.png'));

// The gate's limits (reference/gate.json): a whole PNG or JPEG of at most
// 1 MiB and 1024 by 1024 pixels. The gate refuses a picture past them, not
// this program, which copies it either way; the lines below name each limit
// entry.png is past, so a local run shows it before you submit.
for (const line of pictureRefusals(src, { maxBytes: 1048576, maxWidth: 1024, maxHeight: 1024 })) {
  console.error(line);
}

function pictureRefusals(file: URL, limits: { maxBytes: number; maxWidth: number; maxHeight: number }): string[] {
  const fd = openSync(file, 'r');
  let bytes: number;
  let head: Buffer;
  try {
    bytes = fstatSync(fd).size;
    head = Buffer.alloc(Math.min(bytes, 4 * 1024 * 1024));
    head = head.subarray(0, readSync(fd, head, 0, head.length, 0));
  } finally {
    closeSync(fd);
  }
  const name = file.pathname.slice(file.pathname.lastIndexOf('/') + 1);
  const size = pictureSize(head);
  const found: string[] = [];
  if (bytes > limits.maxBytes) {
    found.push(`picture cap: ${name} is ${bytes.toLocaleString('en-US')} bytes (max ${limits.maxBytes.toLocaleString('en-US')})`);
  }
  if (size === null) {
    found.push(`picture: ${name} is neither a PNG nor a JPEG whose size can be read`);
  } else if (size.width > limits.maxWidth || size.height > limits.maxHeight) {
    found.push(`picture cap: ${name} is ${size.width}x${size.height} pixels (max ${limits.maxWidth}x${limits.maxHeight})`);
  }
  if (found.length === 0) return [];
  const facts = size === null ? `${bytes.toLocaleString('en-US')} bytes` : `${bytes.toLocaleString('en-US')} bytes, ${size.width}x${size.height} pixels`;
  return [
    `main.ts: copied ${name} (${facts}), but the gate refuses it (${found.length} ${found.length === 1 ? 'reason' : 'reasons'}):`,
    ...found.map((line) => `  ${line}`),
  ];
}

// A PNG's or JPEG's width and height from its first bytes, or null.
function pictureSize(b: Uint8Array): { width: number; height: number } | null {
  const u16 = (at: number): number => (b[at]! << 8) | b[at + 1]!;
  const u32 = (at: number): number => ((b[at]! << 24) | (b[at + 1]! << 16) | (b[at + 2]! << 8) | b[at + 3]!) >>> 0;
  const png = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (b.length >= 24 && png.every((v, i) => b[i] === v) && String.fromCharCode(...b.subarray(12, 16)) === 'IHDR') {
    return { width: u32(16), height: u32(20) };
  }
  if (b.length < 3 || b[0] !== 0xff || b[1] !== 0xd8 || b[2] !== 0xff) return null;
  let at = 2;
  while (at + 9 <= b.length && b[at] === 0xff) {
    const m = b[at + 1]!;
    if (m === 0xff) at += 1;
    else if (m === 0x01 || (m >= 0xd0 && m <= 0xd8)) at += 2;
    else if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc) return { width: u16(at + 7), height: u16(at + 5) };
    else if (m === 0xd9 || m === 0xda) return null;
    else at += 2 + u16(at + 2);
  }
  return null;
}

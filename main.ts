// News-image entry (Node 22, standard library only): the image is the
// entry.png beside this file, and the program copies it to the output dir.
// The gate takes a whole PNG of at most 1 MiB and 1024 by 1024 pixels, and
// the judge sees exactly the bytes copied. After copying, the program reads
// the written file back and verifies it byte-for-byte against the source,
// so a truncated or corrupted copy fails loudly instead of silently.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

function verifyWrittenFile(path, expected) {
  const got = readFileSync(path);
  if (got.length !== expected.length || !got.equals(expected)) {
    throw new Error(`verifyWrittenFile: ${path} does not match entry.png (${got.length} vs ${expected.length} bytes)`);
  }
  if (got[0] !== 0x89 || got[1] !== 0x50 || got[2] !== 0x4e || got[3] !== 0x47) {
    throw new Error(`verifyWrittenFile: ${path} is not a PNG`);
  }
}

const src = new URL('./entry.png', import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const dest = join(outDir, 'entry.png');
copyFileSync(src, dest);
verifyWrittenFile(dest, readFileSync(src));

// news-image-20261204: "THE WORLD ON ONE PAGE" for Friday 4 December 2026.
//
// The broadsheet is pre-rendered (see render.py + stories.json) and shipped
// in this repository as entry.png. This program only copies it to the
// output directory, so both runs write byte-identical output.
// Node standard library only; no network, no writes outside the output dir.
import { copyFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });
copyFileSync(join(root, "entry.png"), join(outDir, "entry.png"));

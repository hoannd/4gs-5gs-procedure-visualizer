/**
 * Fail when the JavaScript of the Viewer is too large (SAD-PSIM-001, E.1.4).
 * Studio and Live will have their own chunks, which do not count here.
 */
import { readFile, readdir } from "node:fs/promises";
import { join } from "node:path";
import process from "node:process";
import { gzipSync } from "node:zlib";

const LIMIT_BYTES = 250_000;
const ASSETS = join(import.meta.dirname, "../dist/assets");

const names = (await readdir(ASSETS)).filter((name) => name.endsWith(".js"));
let total = 0;
for (const name of names) {
  total += gzipSync(await readFile(join(ASSETS, name))).length;
}
console.log(
  `JavaScript of the Viewer: ${String(total)} bytes after gzip, limit ${String(LIMIT_BYTES)}`,
);
if (names.length === 0 || total > LIMIT_BYTES) {
  process.exitCode = 1;
}

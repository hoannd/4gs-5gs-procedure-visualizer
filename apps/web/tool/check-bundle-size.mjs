/**
 * Fail when the JavaScript of the Viewer is too large (SAD-PSIM-001, E.1.4).
 * Studio has its own chunk, which does not count here, and Live will have one.
 */
import { readFile, readdir } from "node:fs/promises";
import { join } from "node:path";
import process from "node:process";
import { gzipSync } from "node:zlib";

const LIMIT_BYTES = 250_000;
const ASSETS = join(import.meta.dirname, "../dist/assets");

const files = (await readdir(ASSETS)).filter((name) => name.endsWith(".js"));
const names = files.filter((name) => !name.startsWith("StudioRoutes-"));
let total = 0;
for (const name of names) {
  total += gzipSync(await readFile(join(ASSETS, name))).length;
}
console.log(
  `JavaScript of the Viewer: ${String(total)} bytes after gzip, limit ${String(LIMIT_BYTES)}`,
);
if (names.length === files.length) {
  // Without its own chunk, Studio would count, and nobody would see why.
  console.error("Studio has no chunk StudioRoutes-*.js");
  process.exitCode = 1;
}
if (names.length === 0 || total > LIMIT_BYTES) {
  process.exitCode = 1;
}

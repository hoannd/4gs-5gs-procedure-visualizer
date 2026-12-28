/**
 * Write the TypeScript types of `src/schema/` from the JSON Schema files.
 * With `--check`, write nothing and fail when a file is not up to date.
 */
import { readFile, writeFile } from "node:fs/promises";
import { join } from "node:path";
import process from "node:process";

import { compile } from "json-schema-to-typescript";
import { format } from "prettier";

const SCHEMAS = join(import.meta.dirname, "../../../schemas");
const TYPES = join(import.meta.dirname, "../src/schema");

// The files that the Viewer reads (SAD-PSIM-001, table B7-2).
const NAMES = [
  "built-content-1",
  "evidence-pack-1",
  "message-detail-1",
  "spec-entry-1",
];

/** @param {string} name */
async function generateTypes(name) {
  const text = await readFile(join(SCHEMAS, `${name}.json`), "utf8");
  /** @type {unknown} */
  const document = JSON.parse(text);
  const schema = /** @type {import("json-schema-to-typescript").JSONSchema} */ (
    document
  );
  const types = await compile(schema, name, {
    bannerComment: `// Made from schemas/${name}.json by \`npm run schema\`. Do not edit.`,
    unreachableDefinitions: true,
    format: false,
  });
  return format(types, { parser: "typescript" });
}

const isCheck = process.argv.includes("--check");
for (const name of NAMES) {
  const path = join(TYPES, `${name}.gen.ts`);
  const types = await generateTypes(name);
  if (!isCheck) {
    await writeFile(path, types);
  } else if (types !== (await readFile(path, "utf8").catch(() => ""))) {
    console.error(`${path} is not up to date, run \`npm run schema\``);
    process.exitCode = 1;
  }
}

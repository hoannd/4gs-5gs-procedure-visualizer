/**
 * Write the TypeScript types of `src/schema/` from the JSON Schema files and
 * from the OpenAPI document.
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

const OPENAPI = join(import.meta.dirname, "../../api/openapi.json");
const API_REFERENCE = "#/components/schemas/";

// The bodies that Studio sends and reads (table B7-3). The types that they
// use come with them.
const API_NAMES = [
  "Approval",
  "BindingSetPage",
  "BindingSetView",
  "ClockSource",
  "ContextPage",
  "DetectionPage",
  "InstancePage",
  "JobView",
  "ManifestPage",
  "ManifestView",
  "NewManifest",
  "NewManualInstance",
  "NewPublication",
  "NewTopology",
  "NewTrace",
  "PackLine",
  "PackPage",
  "PersonView",
  "ProbeView",
  "Problem",
  "ProcedureInstance",
  "ReviewCheck",
  "TimelinePage",
  "TopologyView",
  "TracePage",
  "TraceView",
  "Upload",
  "UploadRequest",
];

/** @typedef {import("json-schema-to-typescript").JSONSchema} JSONSchema */

/** @param {string} name */
async function generateTypes(name) {
  const text = await readFile(join(SCHEMAS, `${name}.json`), "utf8");
  /** @type {unknown} */
  const document = JSON.parse(text);
  const schema = /** @type {JSONSchema} */ (document);
  return compileTypes(schema, name, `schemas/${name}.json`);
}

/** Make one JSON Schema of the bodies, as OpenAPI keeps them elsewhere. */
async function generateApiTypes() {
  /** @type {unknown} */
  const document = JSON.parse(await readFile(OPENAPI, "utf8"));
  const { components } =
    /** @type {{components: {schemas: Record<string, JSONSchema>}}} */ (
      document
    );
  /** @type {Record<string, JSONSchema>} */
  const definitions = {};
  /** @param {string} name */
  const addDefinition = (name) => {
    const schema = components.schemas[name];
    if (schema === undefined) {
      throw new Error(`the API has no schema ${name}`);
    }
    if (name in definitions) {
      return;
    }
    const text = JSON.stringify(schema);
    // FastAPI gives each field a title, and each title would be a type.
    /** @type {unknown} */
    const definition = JSON.parse(
      text.replaceAll(API_REFERENCE, "#/definitions/"),
      (key, /** @type {unknown} */ value) =>
        key === "title" && typeof value === "string" ? undefined : value,
    );
    definitions[name] = /** @type {JSONSchema} */ (definition);
    const names = text.matchAll(/#\/components\/schemas\/(\w+)/g);
    for (const [, used = ""] of names) {
      addDefinition(used);
    }
  };
  API_NAMES.forEach(addDefinition);
  const schema = {
    title: "ApiBodies",
    type: /** @type {const} */ ("object"),
    additionalProperties: false,
    definitions,
  };
  return compileTypes(schema, "ApiBodies", "apps/api/openapi.json");
}

/**
 * @param {JSONSchema} schema
 * @param {string} name
 * @param {string} source
 */
async function compileTypes(schema, name, source) {
  const types = await compile(schema, name, {
    additionalProperties: false,
    bannerComment: `// Made from ${source} by \`npm run schema\`. Do not edit.`,
    unreachableDefinitions: true,
    format: false,
  });
  return format(types, { parser: "typescript" });
}

const FILES = [
  ...NAMES.map((name) => ({ name, generate: () => generateTypes(name) })),
  { name: "api", generate: generateApiTypes },
];
const isCheck = process.argv.includes("--check");
for (const { name, generate } of FILES) {
  const path = join(TYPES, `${name}.gen.ts`);
  const types = await generate();
  if (!isCheck) {
    await writeFile(path, types);
  } else if (types !== (await readFile(path, "utf8").catch(() => ""))) {
    console.error(`${path} is not up to date, run \`npm run schema\``);
    process.exitCode = 1;
  }
}

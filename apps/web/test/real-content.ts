import { existsSync } from "node:fs";
import { readFile } from "node:fs/promises";
import { join } from "node:path";

import type {
  BuiltVariant,
  ScenarioIndex,
} from "../src/schema/built-content-1.gen";
import { readContentRev } from "./static-root";

/** The scenarios of `content/`, which `make web-content` builds. */
const ROOT = join(import.meta.dirname, "../../../.data/web-content");

async function readRealFile(path: string): Promise<unknown> {
  if (!existsSync(join(ROOT, "content_rev"))) {
    throw new Error(`no build in ${ROOT}, run \`make web-content\``);
  }
  const rev = (await readFile(join(ROOT, "content_rev"), "utf8")).trim();
  return JSON.parse(
    await readFile(join(ROOT, "publish/scenario", rev, path), "utf8"),
  ) as unknown;
}

export async function readRealVariant(variant: string): Promise<BuiltVariant> {
  return (await readRealFile(`${variant}.json`)) as BuiltVariant;
}

export async function readRealIndex(): Promise<ScenarioIndex> {
  return (await readRealFile("index.json")) as ScenarioIndex;
}

/** Changes for `serveStaticRoot`: the real index, and some real variants. */
export async function serveRealVariants(
  ...variants: string[]
): Promise<Record<string, object>> {
  const rev = await readContentRev();
  const index = await readRealIndex();
  const files = await Promise.all(
    variants.map(async (variant) => [
      `scenario/${rev}/${variant}.json`,
      await readRealVariant(variant),
    ]),
  );
  return {
    ...(Object.fromEntries(files) as Record<string, object>),
    [`scenario/${rev}/index.json`]: { ...index, content_rev: rev },
  };
}

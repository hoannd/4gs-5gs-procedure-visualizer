import { readFileSync } from "node:fs";
import { join } from "node:path";

/** A screen of the built content, with the parts that the tests need. */
export interface Screen {
  key: string;
  steps: { id: string; kind: string }[];
}

export interface Variant {
  /** Such as `4g/3a`. */
  name: string;
  screens: Screen[];
  hasPack: boolean;
}

/** Read the variants of the site under test, in the order of its index. */
export function readVariants(site: string): Variant[] {
  const readJSON = (...path: string[]) =>
    JSON.parse(readFileSync(join(site, "static", ...path), "utf8"));
  const current: { content_rev: string } = readJSON("current.json");
  const scenarios = ["scenario", current.content_rev];
  const index: { variants: { variant: string }[] } = readJSON(
    ...scenarios,
    "index.json",
  );
  const evidence: { variants: Record<string, { default: string | null }> } =
    readJSON("evidence", "index.json");
  return index.variants.map(({ variant: name }) => ({
    name,
    screens: readJSON(...scenarios, `${name}.json`).screens as Screen[],
    hasPack: (evidence.variants[name]?.default ?? null) !== null,
  }));
}

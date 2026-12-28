import { QueryClient } from "@tanstack/react-query";
import { describe, expect, it } from "vitest";

import { readPublication } from "../src/data/publication";
import { StaticDataSource } from "../src/data/static-data-source";
import {
  choosePack,
  resolveScenarioLink,
  type ScenarioLink,
} from "../src/scenario/resolve-link";
import { makeBindings, makeEvidenceIndex, makePack } from "./evidence";
import { readBuiltFile, readContentRev, serveStaticRoot } from "./static-root";

const OLD = "ep-000000000001-1";
const NEW = "ep-000000000001-2";
const RAW = "ep-000000000001-3";
const PACKS = {
  default: NEW,
  packs: [
    makePack(OLD, { status: "superseded" }),
    makePack(NEW, { status: "published" }),
    makePack(RAW, { privacy_profile: "raw" }),
  ],
};

async function resolve(link: Partial<ScenarioLink>) {
  const source = new StaticDataSource(
    new URL("http://localhost/static/"),
    new QueryClient(),
  );
  const publication = await readPublication(source, "0.1.0");
  return resolveScenarioLink(
    { variant: "4g/3a", screen: "main", pack: null, rev: null, ...link },
    publication,
  );
}

describe("choosePack", () => {
  it.each([
    [null, NEW, null],
    [NEW, NEW, null],
    [OLD, OLD, "pack-superseded"],
    [RAW, NEW, "pack-raw"],
    ["ep-gone", NEW, "pack-gone"],
  ])("given the pack %s, then %s opens with %s", (wanted, id, notice) => {
    const result = choosePack(PACKS, wanted);

    expect(result.pack?.pack_id).toBe(id);
    expect(result.notice).toBe(notice);
  });

  it("given a raw default pack, then a pack without raw data opens", () => {
    expect(choosePack({ ...PACKS, default: RAW }, null).pack?.pack_id).toBe(
      NEW,
    );
  });

  it("given only raw packs, then the published default opens", () => {
    const raw = { privacy_profile: "raw" } as const;
    const packs = {
      default: NEW,
      packs: [makePack(OLD, raw), makePack(NEW, raw)],
    };

    expect(choosePack(packs, null).pack?.pack_id).toBe(NEW);
    expect(choosePack(packs, NEW)).toMatchObject({
      pack: { pack_id: NEW },
      notice: null,
    });
    expect(choosePack(packs, OLD)).toMatchObject({
      pack: { pack_id: NEW },
      notice: "pack-raw",
    });
  });

  it("given no evidence, then there is no pack", () => {
    expect(choosePack(undefined, null)).toEqual({ pack: null, notice: null });
  });
});

describe("resolveScenarioLink", () => {
  it("given an old version that is still there, then it opens that one", async () => {
    const rev = await readContentRev();
    const index = await readBuiltFile(`scenario/${rev}/index.json`);
    const variant = await readBuiltFile(`scenario/${rev}/4g/3a.json`);
    serveStaticRoot({
      "scenario/old1/index.json": { ...(index as object), content_rev: "old1" },
      "scenario/old1/4g/3a.json": {
        ...(variant as object),
        content_rev: "old1",
      },
    });

    const view = await resolve({ rev: "old1" });

    expect(view?.variant.content_rev).toBe("old1");
    expect(view?.notices).toEqual([]);
  });

  it.each(["gone1", "..", "a/b", ""])(
    "given the version '%s' that is not there, then the current one opens",
    async (rev) => {
      const { listPaths } = serveStaticRoot();

      const view = await resolve({ rev });

      expect(view?.variant.content_rev).toBe(await readContentRev());
      expect(view?.notices).toEqual(["rev-gone"]);
      expect(listPaths().every((path) => path.startsWith("/static/"))).toBe(
        true,
      );
    },
  );

  it("given a lost connection, then the version does not count as gone", async () => {
    serveStaticRoot({ "scenario/old1/index.json": "offline" });

    await expect(resolve({ rev: "old1" })).rejects.toMatchObject({
      problem: "unreachable",
    });
  });

  it("given a pack, then the bindings have the ids of the screen", async () => {
    serveStaticRoot({
      "evidence/index.json": makeEvidenceIndex(NEW, PACKS.packs),
      [`evidence/${NEW}/bindings.json`]: makeBindings(NEW),
    });

    const view = await resolve({});

    expect([...(view?.bindings.keys() ?? [])]).toEqual(["s2", "s6"]);
  });
});

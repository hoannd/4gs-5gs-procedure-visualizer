import { QueryClient } from "@tanstack/react-query";
import { describe, expect, it } from "vitest";

import { readAppConfig } from "../src/data/app-config";
import { isOlderVersion } from "../src/data/app-version";
import { StaticDataSource } from "../src/data/static-data-source";
import { readContentRev, serveStaticRoot } from "./static-root";

function createSource() {
  return new StaticDataSource(
    new URL("http://localhost/static/"),
    new QueryClient(),
  );
}

describe("StaticDataSource", () => {
  it("given a fixed file, when read twice, then it is fetched once", async () => {
    const { listPaths } = serveStaticRoot();
    const source = createSource();
    const rev = await readContentRev();

    const [entry] = await Promise.all([
      source.readSpecEntry(rev, "s1ap.UEContextReleaseRequest"),
      source.readSpecEntry(rev, "s1ap.UEContextReleaseRequest"),
    ]);
    await source.readSpecEntry(rev, "s1ap.UEContextReleaseRequest");

    expect(entry.name).toBe("UE CONTEXT RELEASE REQUEST");
    expect(listPaths()).toHaveLength(1);
  });

  it("given a pointer file, when read twice, then it is fetched twice", async () => {
    const { listPaths } = serveStaticRoot();
    const source = createSource();

    await source.readCurrent();
    await source.readCurrent();

    expect(listPaths()).toHaveLength(2);
  });

  it.each([
    [{ schema_version: 2 }, "newer"],
    [{ schema_version: "1" }, "broken"],
    [{}, "broken"],
    [404, "broken"],
    [503, "unreachable"],
    ["offline" as const, "unreachable"],
  ])("given the answer %j, then the problem is %s", async (answer, problem) => {
    serveStaticRoot({ "current.json": answer });

    await expect(createSource().readCurrent()).rejects.toMatchObject({
      problem,
      path: "current.json",
    });
  });
});

describe("readAppConfig", () => {
  it("given a root on another host, then that host is used", async () => {
    serveStaticRoot({ "config.json": { static_root: "https://files.test/a" } });

    expect((await readAppConfig()).staticRoot.href).toBe(
      "https://files.test/a/",
    );
  });

  it.each([
    [undefined, true],
    ["full", true],
    ["reference", false],
  ])("given spec details %s, then IEs: %s", async (value, hasSpecIEs) => {
    serveStaticRoot({
      "config.json": { static_root: "/static/", spec_details: value },
    });

    expect((await readAppConfig()).hasSpecIEs).toBe(hasSpecIEs);
  });

  it("given an unknown value, then the file is broken", async () => {
    serveStaticRoot({
      "config.json": { static_root: "/static/", spec_details: "some" },
    });

    await expect(readAppConfig()).rejects.toMatchObject({ problem: "broken" });
  });

  it("given no static root, then the file is broken", async () => {
    serveStaticRoot({ "config.json": {} });

    await expect(readAppConfig()).rejects.toMatchObject({ problem: "broken" });
  });
});

describe("isOlderVersion", () => {
  it.each([
    ["0.1.0", "0.1.0", false],
    ["0.1.0", "0.1.1", true],
    ["0.10.0", "0.9.9", false],
    ["1.0.0", "0.9.9", false],
  ])("given %s and the minimum %s, then %s", (version, minimum, expected) => {
    expect(isOlderVersion(version, minimum)).toBe(expected);
  });
});

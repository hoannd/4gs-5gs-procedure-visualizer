import { existsSync } from "node:fs";
import { readFile } from "node:fs/promises";
import { join } from "node:path";

import { vi } from "vitest";

import type { CurrentPublication } from "../src/schema/built-content-1.gen";

/**
 * The static root that `make web-data` builds from the example 4g/3a. The
 * tests read the real files, so a change of the pipeline is visible here.
 */
const ROOT = join(import.meta.dirname, "../../../.data/example/site/static");

export async function readBuiltFile(path: string): Promise<unknown> {
  if (!existsSync(ROOT)) {
    throw new Error(`no directory ${ROOT}, run \`make web-data\``);
  }
  return JSON.parse(await readFile(join(ROOT, path), "utf8")) as unknown;
}

export async function readContentRev(): Promise<string> {
  const current = await readBuiltFile("current.json");
  return (current as CurrentPublication).content_rev;
}

/** The answer to one path: a file, a status, or no connection. */
type Answer = object | number | "offline";

/**
 * Answer `fetch` from the built files. `changes` replaces some of them, by
 * their path below the static root. An absent file gives the root page, as
 * on a web server that sends every path to the application.
 */
export function serveStaticRoot(changes: Record<string, Answer> = {}) {
  const answer = async (url: URL): Promise<Response> => {
    if (url.pathname === "/config.json") {
      return Response.json(changes["config.json"] ?? { static_root: "static" });
    }
    const path = url.pathname.replace(/^\/static\//, "");
    const change = changes[path];
    if (change === "offline") {
      throw new TypeError("Failed to fetch");
    }
    if (typeof change === "number") {
      return new Response("", { status: change });
    }
    if (change !== undefined) {
      return Response.json(change);
    }
    try {
      return Response.json(await readBuiltFile(path));
    } catch (error) {
      if (error instanceof Error && "code" in error) {
        return new Response("<!doctype html>");
      }
      throw error;
    }
  };
  const fetchFile = vi.fn((url: URL) => answer(url));
  vi.stubGlobal("fetch", fetchFile);
  return {
    listPaths: () => fetchFile.mock.calls.map(([url]) => url.pathname),
  };
}

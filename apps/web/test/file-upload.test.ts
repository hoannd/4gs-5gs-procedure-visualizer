import { createHash, randomBytes } from "node:crypto";

import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { ApiClient, ApiError } from "../src/data/api-client";
import { FileUpload, PART_BYTES } from "../src/data/file-upload";
import { UploadServer } from "./studio-answers";

const DATA = randomBytes(PART_BYTES * 2 + 100);
const api = new ApiClient(new URL("http://localhost/api/v1/"), {
  getAccessToken: () => Promise.resolve("t1"),
});

function serve() {
  const server = new UploadServer();
  let hash = "";
  vi.stubGlobal("fetch", async (url: URL, init: RequestInit) => {
    const request = new Request(url, init);
    if (request.method === "POST") {
      const body = (await request.clone().json()) as { sha256: string };
      hash = body.sha256;
    }
    return server.answer(request);
  });
  return { server, getHash: () => hash };
}

/** jsdom has files, but it cannot read a part of one. */
function createUpload(data = DATA) {
  const file = new File([], "lab.pcapng");
  Object.defineProperties(file, {
    size: { value: data.length },
    slice: {
      value: (start: number, end: number) => ({
        arrayBuffer: () =>
          Promise.resolve(new Uint8Array(data.subarray(start, end)).buffer),
      }),
    },
  });
  return new FileUpload(file);
}

beforeEach(() => {
  vi.useFakeTimers();
});
afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

describe("FileUpload", () => {
  it("given a file of three parts, when it goes out, then the API gets its data and its hash", async () => {
    const { server, getHash } = serve();
    const upload = createUpload();
    const phases = new Set<string>();
    upload.subscribe(() => phases.add(upload.getProgress().phase));

    const id = await upload.run(api, new AbortController().signal);

    expect(id).toMatch(/^up-/);
    expect(server.data.equals(DATA)).toBe(true);
    expect(getHash()).toBe(createHash("sha256").update(DATA).digest("hex"));
    expect([...phases]).toEqual(["hashing", "sending", "complete"]);
    expect(upload.getProgress().done).toBe(DATA.length);
  });

  it.each([
    ["before", `PATCH ${String(PART_BYTES)}`],
    ["after", `PATCH ${String(PART_BYTES * 2)}`],
    ["busy", `PATCH ${String(PART_BYTES)}`],
  ] as const)(
    "given a break %s the data of a part, when the network is back, then only the rest goes out",
    async (fault, next) => {
      const { server } = serve();
      const upload = createUpload();
      server.faults = ["none", fault];
      const running = upload.run(api, new AbortController().signal);
      await vi.waitFor(() => {
        expect(upload.getProgress().phase).toBe("broken");
      });

      window.dispatchEvent(new Event("online"));
      await running;

      expect(server.data.equals(DATA)).toBe(true);
      expect(server.log.filter((line) => line === "POST")).toHaveLength(1);
      expect(server.log[server.log.indexOf("GET") + 1]).toBe(next);
    },
  );

  it("given a break, when nobody does anything, then the upload goes on after a pause", async () => {
    const { server } = serve();
    server.faults = ["before", "before"];
    const upload = createUpload();

    const running = upload.run(api, new AbortController().signal);
    await vi.waitFor(() => {
      expect(upload.getProgress().phase).toBe("broken");
    });
    await vi.advanceTimersByTimeAsync(5_000);
    await running;

    expect(server.data.equals(DATA)).toBe(true);
  });

  it("given a refusal, when a part goes out, then the upload stops and tells why", async () => {
    vi.stubGlobal("fetch", () =>
      Promise.resolve(
        Response.json({ code: "x", detail: "too large" }, { status: 422 }),
      ),
    );
    const upload = createUpload();

    const running = upload.run(api, new AbortController().signal);

    await expect(running).rejects.toThrow(ApiError);
    await expect(running).rejects.toThrow("too large");
    expect(upload.getProgress().phase).toBe("failed");
  });

  it("given a pause, when the person leaves, then no request goes out any more", async () => {
    const { server } = serve();
    server.faults = ["before"];
    const controller = new AbortController();
    const upload = createUpload();
    const running = upload.run(api, controller.signal);
    const result = expect(running).rejects.toThrow();
    await vi.waitFor(() => {
      expect(upload.getProgress().phase).toBe("broken");
    });
    const count = server.log.length;

    controller.abort();
    await result;
    await vi.advanceTimersByTimeAsync(60_000);

    expect(server.log).toHaveLength(count);
  });
});

import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { ApiClient, ApiError } from "../src/data/api-client";
import { createTrace, decidePack } from "../src/data/studio-api";
import type { NewTrace } from "../src/schema/api.gen";
import { makeJob } from "./studio-answers";

const api = new ApiClient(new URL("http://localhost/api/v1/"), {
  getAccessToken: () => Promise.resolve("t1"),
});
const NEW_TRACE: NewTrace = {
  trace_class: "lab",
  files: [{ upload_id: `up-${"1".repeat(32)}`, capture_point: "mme" }],
};
const JOB = makeJob(7, "ingest");

/** Give the answers in their order, and `null` for a lost connection. */
function serve(...answers: (Response | null)[]) {
  const sent: Request[] = [];
  vi.stubGlobal("fetch", (url: URL, init: RequestInit) => {
    sent.push(new Request(url, init));
    const answer = answers.shift();
    return answer
      ? Promise.resolve(answer)
      : Promise.reject(new TypeError("no network"));
  });
  return sent;
}

function refuse(status: number) {
  return Response.json({ code: "x", detail: "no" }, { status });
}

function listKeys(sent: Request[]) {
  return sent.map((request) => request.headers.get("Idempotency-Key"));
}

beforeEach(() => {
  vi.useFakeTimers();
});
afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

describe("Request for a job", () => {
  it.each([null, 429, 503])(
    "given the problem %s, when a trace is made, then the same request goes out with the same key",
    async (status) => {
      const fault = status === null ? null : refuse(status);
      const sent = serve(fault, Response.json(JOB));

      const job = createTrace(api, NEW_TRACE);
      await vi.runAllTimersAsync();
      expect(await job).toEqual(JOB);

      const [first, again] = listKeys(sent);
      expect(first).toMatch(/^[0-9a-f-]{36}$/);
      expect(again).toBe(first);
      expect(sent).toHaveLength(2);
      const bodies = await Promise.all(sent.map((request) => request.text()));
      expect(bodies[1]).toBe(bodies[0]);
    },
  );

  it.each([409, 422, 507])(
    "given the answer %i, when a trace is made, then no second request",
    async (status) => {
      const sent = serve(refuse(status));

      await expect(createTrace(api, NEW_TRACE)).rejects.toMatchObject({
        status,
      });

      expect(sent).toHaveLength(1);
    },
  );

  it("given no network, when a trace is made, then it stops after four requests", async () => {
    const sent = serve();

    const refused = expect(createTrace(api, NEW_TRACE)).rejects.toThrow(
      ApiError,
    );
    await vi.runAllTimersAsync();
    await refused;

    expect(sent).toHaveLength(4);
    expect(new Set(listKeys(sent)).size).toBe(1);
  });

  it("given two decisions, when they go out, then each has its own key", async () => {
    const sent = serve(Response.json(JOB), Response.json(JOB));

    await decidePack(api, "p1", "publish");
    await decidePack(api, "p1", "publish");

    expect(new Set(listKeys(sent)).size).toBe(2);
  });
});

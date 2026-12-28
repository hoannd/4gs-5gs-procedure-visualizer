import { createHash } from "node:crypto";
import { readFile } from "node:fs/promises";
import { basename } from "node:path";

import { type APIRequestContext, expect, test } from "@playwright/test";

const API = "/api/v1";
const PART_SIZE = 20_000;
const LAB = new URL("../golden/lab/", import.meta.url);
// S1 drops the user plane, here the G-PDU of the lab. The component test of
// the stages has the same numbers.
const FILES = [
  { path: "4g/3a/lab-4g-3a.pcapng", capture_point: "mme", frames: 394 },
  { path: "5g/3a/lab-5g-3a.pcapng", capture_point: "amf", frames: 859 },
];

interface Job {
  job_id: number;
  stage: string;
  state: string;
  result: string | null;
  next_job_id: number | null;
  error: { code: string; detail: string } | null;
}

/** Send one file in parts, as the web application will do. */
async function uploadFile(
  request: APIRequestContext,
  file: URL,
): Promise<string> {
  const data = await readFile(file);
  const created = await request.post(`${API}/uploads`, {
    data: {
      name: basename(file.pathname),
      size: data.length,
      sha256: createHash("sha256").update(data).digest("hex"),
    },
  });
  expect(created.status(), await created.text()).toBe(201);
  const upload = (await created.json()) as { upload_id: string };

  for (let offset = 0; offset < data.length; offset += PART_SIZE) {
    const part = await request.patch(`${API}/uploads/${upload.upload_id}`, {
      headers: {
        "Content-Type": "application/octet-stream",
        "Upload-Offset": String(offset),
      },
      data: data.subarray(offset, offset + PART_SIZE),
    });
    expect(part.status(), await part.text()).toBe(200);
  }
  return upload.upload_id;
}

/** Wait until a job is over, and return it when it was successful. */
async function waitForJob(
  request: APIRequestContext,
  jobId: number,
): Promise<Job> {
  let job: Job | undefined;
  await expect(async () => {
    const response = await request.get(`${API}/jobs/${String(jobId)}`);
    expect(response.status()).toBe(200);
    job = (await response.json()) as Job;
    expect(["succeeded", "failed", "cancelled"]).toContain(job.state);
  }).toPass({ timeout: 60_000 });
  expect(job).toMatchObject({ state: "succeeded", error: null });
  return job as Job;
}

test("given the proxy when a person opens a variant then its diagram shows", async ({
  page,
}) => {
  const faults: string[] = [];
  page.on("pageerror", (error) => faults.push(error.message));
  page.on("console", (message) => {
    if (message.type() === "error") faults.push(message.text());
  });

  await page.goto("/h/4g");
  await page.getByRole("link", { name: "4g/3a" }).click();

  await expect(page.locator("svg").first()).toBeVisible();
  await expect(page).toHaveURL(/\/s\/4g\/3a\//);
  // The server must know the path of a screen, not only the browser.
  await page.reload();
  await expect(page.locator("svg").first()).toBeVisible();
  // For example, a rule of the Content-Security-Policy that is too strict.
  expect(faults).toEqual([]);
});

test("given lab files when a job of S1 is sent then the worker ends S1 and S2", async ({
  request,
}) => {
  const files = [];
  for (const { path, capture_point } of FILES) {
    const upload_id = await uploadFile(request, new URL(path, LAB));
    files.push({ upload_id, capture_point });
  }

  const created = await request.post(`${API}/traces`, {
    data: { trace_class: "lab", files },
  });

  expect(created.status(), await created.text()).toBe(202);
  const queued = (await created.json()) as Job;
  expect(queued.stage).toBe("ingest");
  const ingest = await waitForJob(request, queued.job_id);
  expect(ingest.next_job_id).not.toBeNull();
  const probe = await waitForJob(request, ingest.next_job_id ?? 0);
  expect(probe.stage).toBe("probe");

  const trace = await request.get(`${API}/traces/${ingest.result ?? ""}`);
  expect(await trace.json()).toMatchObject({
    trace_id: ingest.result,
    trace_class: "lab",
    frame_count: FILES.reduce((sum, file) => sum + file.frames, 0),
  });
});

test("given a real trace when it is sent then the API refuses it", async ({
  request,
}) => {
  const response = await request.post(`${API}/traces`, {
    data: { trace_class: "real", files: [] },
  });

  expect(response.status()).toBe(422);
  expect(response.headers()["content-type"]).toBe("application/problem+json");
});

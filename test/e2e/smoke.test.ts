import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { readFile } from "node:fs/promises";
import { basename } from "node:path";
import { setTimeout as sleep } from "node:timers/promises";

import { type APIRequestContext, expect, test } from "@playwright/test";

import {
  fillLoginPage,
  isLoginRequired,
  openPage,
  PASSWORD_FILE,
  readPassword,
} from "./login";

const API = "/api/v1";
const PART_SIZE = 20_000;
const LAB = new URL("../golden/lab/", import.meta.url);
// S1 drops the user plane, here the G-PDU of the lab. The component test of
// the stages has the same numbers.
const FILES = [
  { path: "4g/3a/lab-4g-3a.pcapng", capture_point: "mme", frames: 394 },
  { path: "5g/3a/lab-5g-3a.pcapng", capture_point: "amf", frames: 859 },
];

const TOKENS = "/auth/realms/psim/protocol/openid-connect/token";
const CUSTODIAN = "test-trace_custodian";
// PSIM accepts a token some seconds longer, because no two clocks are equal.
const LEEWAY_SECONDS = 10;

// The Topology Map of the 4G lab, as in its file `topology.yaml`.
const NODES = [
  { name: "eNB", type: "enb", addresses: ["10.40.0.20"] },
  { name: "MME", type: "mme", addresses: ["10.40.0.12"] },
  { name: "HSS", type: "hss", addresses: ["10.40.0.8"] },
  { name: "SGW-C", type: "sgw", group: "S-GW", addresses: ["10.40.0.3"] },
  { name: "SGW-U", type: "sgw", group: "S-GW", addresses: ["10.40.0.6"] },
  { name: "PGW-C", type: "pgw", group: "P-GW", addresses: ["10.40.0.4"] },
  { name: "PGW-U", type: "pgw", group: "P-GW", addresses: ["10.40.0.7"] },
  { name: "PCRF", type: "pcrf", addresses: ["10.40.0.9"] },
];
// How to run a command in the container of the worker. The paths in it start
// at the root of the repository.
const WORKER = process.env.PSIM_E2E_WORKER?.split(" ") ?? [];
const ROOT = new URL("../../", import.meta.url);
// Run S1 to S6 with `psim` in an empty directory, so nothing comes from the
// jobs of the API. The directory is in the memory of the container.
const RUN_STAGES = `
set -e
dir="$(mktemp -d)"
export PSIM_DATA_DIR="$dir/data"
cd "$PSIM_CONTENT_DIR/.."
head -c "$1" > "$dir/lab.pcapng"
trace="$(psim ingest --trace-class lab mme="$dir/lab.pcapng" 2> /dev/null)"
printf '{"schema_version": 1, "trace": "%s", "nodes": %s}' "$trace" "$2" \\
  > "$dir/topology.yaml"
psim probe "$trace" > /dev/null 2>&1
manifest="$(psim decipher --topology "$dir/topology.yaml" --created-by e2e \\
  2> /dev/null)"
psim index "$manifest" > /dev/null 2>&1
correlation="$(psim correlate "$manifest" 2> /dev/null)"
echo "$trace"
echo "$manifest"
echo "$correlation"
psim detect "$correlation" 2>&1
`;

interface Instance {
  instance: {
    instance_id: string;
    variant_key: string;
    outcome: string;
    confidence: { score: number };
    message_keys: unknown[];
  };
  rank: number;
}

interface InstancePage {
  detection: { detection_rev: string };
  proposed: string | null;
  items: Instance[];
}

interface Job {
  job_id: number;
  stage: string;
  state: string;
  result: string | null;
  next_job_id: number | null;
  error: { code: string; detail: string } | null;
}

interface AuditEvent {
  seq: number;
  actor: string;
  action: string;
  object_id: string;
  origin_address: string;
}

/** Log in as a test user, and return the header with the token. */
async function logIn(
  request: APIRequestContext,
  username: string,
  client = "psim-e2e",
): Promise<{ Authorization: string }> {
  const response = await request.post(TOKENS, {
    form: {
      grant_type: "password",
      client_id: client,
      scope: "openid",
      username,
      password: await readPassword(),
    },
  });
  // The answer has a token, so it does not go into the message of a failure.
  expect(response.status()).toBe(200);
  const { access_token } = (await response.json()) as { access_token: string };
  return { Authorization: `Bearer ${access_token}` };
}

/** Return the ID of a user, as the token and the audit log have it. */
function getSubject(headers: { Authorization: string }): string {
  const claims = headers.Authorization.split(".")[1] ?? "";
  const text = Buffer.from(claims, "base64url").toString();
  return (JSON.parse(text) as { sub: string }).sub;
}

/** Send one file in parts, as the web application will do. */
async function uploadFile(
  request: APIRequestContext,
  headers: { Authorization: string },
  file: URL,
): Promise<string> {
  const data = await readFile(file);
  const created = await request.post(`${API}/uploads`, {
    headers,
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
        ...headers,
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
  headers: { Authorization: string },
  jobId: number,
): Promise<Job> {
  let job: Job | undefined;
  await expect(async () => {
    const response = await request.get(`${API}/jobs/${String(jobId)}`, {
      headers,
    });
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

  await openPage(page, "/h/4g");
  await page.getByRole("link", { name: "4g/3a" }).click();

  await expect(page.locator("svg").first()).toBeVisible();
  await expect(page).toHaveURL(/\/s\/4g\/3a\//);
  // The server must know the path of a screen, not only the browser. After a
  // login, the reload also shows that nobody has to log in twice.
  await page.reload();
  await expect(page.locator("svg").first()).toBeVisible();
  // For example, a rule of the Content-Security-Policy that is too strict.
  expect(faults).toEqual([]);
});

// `make e2e` runs these tests a second time, with the other mode.
test.describe("published files @viewer-login", () => {
  const PATHS = ["/static/current.json", "/static/evidence/index.json"];

  test("given no login when a file is asked then the mode decides", async ({
    request,
  }) => {
    const expected = (await isLoginRequired(request)) ? 401 : 200;

    for (const path of [...PATHS, "/STATIC/current.json"]) {
      const response = await request.get(path);
      expect(response.status(), path).toBe(expected);
    }
    const forged = await request.get("/static/current.json", {
      headers: { Cookie: "psim_viewer=wrong" },
    });
    expect(forged.status()).toBe(expected);
  });

  test("given the open mode when a page opens then it asks for no login", async ({
    page,
  }) => {
    test.skip(await isLoginRequired(page.request), "a login is required");

    await page.goto("/h/4g");

    await expect(page.getByRole("link", { name: "4g/3a" })).toBeVisible();
  });

  test("given a login when it starts and ends then the files open and close", async ({
    page,
  }) => {
    test.skip(!PASSWORD_FILE, "PSIM_E2E_PASSWORD_FILE names no file");
    const isRequired = await isLoginRequired(page.request);
    await page.goto("/s/4g/3a/main?step=s2");
    if (!isRequired) {
      await page.getByRole("button", { name: "Đăng nhập" }).click();
    }

    await fillLoginPage(page, "test-viewer");

    await expect(page.getByText("test-viewer")).toBeVisible();
    // The person comes back to the same step, and the code is gone.
    await expect(page).toHaveURL(/\/s\/4g\/3a\/main\?step=s2$/);
    await expect(page.locator("svg").first()).toBeVisible();
    for (const path of PATHS) {
      const response = await page.request.get(path);
      expect(response.status()).toBe(200);
      expect(response.headers()["cache-control"]).toBe(
        isRequired ? "private, no-cache" : "no-cache",
      );
    }
    const cookies = await page
      .context()
      .cookies(new URL("/static/", page.url()).href);
    const cookie = cookies.find(({ name }) => name === "psim_viewer");
    if (isRequired) {
      expect(cookie).toMatchObject({
        path: "/static/",
        httpOnly: true,
        sameSite: "Strict",
        secure: page.url().startsWith("https:"),
      });
    } else {
      expect(cookie).toBeUndefined();
    }

    await page.getByRole("button", { name: "Đăng xuất" }).click();

    if (isRequired) {
      // The session at Keycloak is over too, so it asks for the password.
      await expect(page.locator("#password")).toBeVisible();
    } else {
      await expect(page.getByRole("link", { name: "4g/3a" })).toBeVisible();
      await expect(page.getByText("test-viewer")).toHaveCount(0);
    }
    const after = await page.request.get("/static/current.json");
    expect(after.status()).toBe(isRequired ? 401 : 200);
  });
});

test("given no token when the API is called then 401", async ({ request }) => {
  const response = await request.get(`${API}/audit`);

  expect(response.status()).toBe(401);
  expect(response.headers()["www-authenticate"]).toBe("Bearer");
  expect(await response.json()).toMatchObject({ code: "auth.required" });
});

test.describe("with a login", () => {
  test.skip(!PASSWORD_FILE, "PSIM_E2E_PASSWORD_FILE names no file");

  test("given lab files when a job of S1 is sent then the worker ends S1 and S2", async ({
    request,
  }) => {
    const headers = await logIn(request, CUSTODIAN);
    const files = [];
    for (const { path, capture_point } of FILES) {
      const upload_id = await uploadFile(request, headers, new URL(path, LAB));
      files.push({ upload_id, capture_point });
    }

    const created = await request.post(`${API}/traces`, {
      headers,
      data: { trace_class: "lab", files },
    });

    expect(created.status(), await created.text()).toBe(202);
    const queued = (await created.json()) as Job;
    expect(queued.stage).toBe("ingest");
    const ingest = await waitForJob(request, headers, queued.job_id);
    expect(ingest.next_job_id).not.toBeNull();
    const probe = await waitForJob(request, headers, ingest.next_job_id ?? 0);
    expect(probe.stage).toBe("probe");

    const trace = await request.get(`${API}/traces/${ingest.result ?? ""}`, {
      headers,
    });
    expect(await trace.json()).toMatchObject({
      trace_id: ingest.result,
      trace_class: "lab",
      frame_count: FILES.reduce((sum, file) => sum + file.frames, 0),
      people: [
        {
          subject: getSubject(headers),
          name: CUSTODIAN,
          role: "trace_custodian",
        },
      ],
    });
  });

  test("given a lab trace when a manifest is made then its instances are those of psim", async ({
    request,
  }) => {
    const headers = await logIn(request, CUSTODIAN);
    const get = async <T>(path: string): Promise<T> => {
      const response = await request.get(`${API}/${path}`, { headers });
      expect(response.status(), await response.text()).toBe(200);
      return (await response.json()) as T;
    };
    const file = new URL("4g/3a/lab-4g-3a.pcapng", LAB);
    const upload_id = await uploadFile(request, headers, file);
    const sent = await request.post(`${API}/traces`, {
      headers,
      data: {
        trace_class: "lab",
        files: [{ upload_id, capture_point: "mme" }],
      },
    });
    const { job_id } = (await sent.json()) as Job;
    const ingest = await waitForJob(request, headers, job_id);
    await waitForJob(request, headers, ingest.next_job_id ?? 0);
    const trace = ingest.result ?? "";

    // What a person sees before the choice of the nodes.
    const probe = await get<{
      topology_draft: { nodes: { address: string }[] };
    }>(`traces/${trace}/probe`);
    const found = probe.topology_draft.nodes.map(({ address }) => address);
    expect(found).toContain("10.40.0.12");
    const created = await request.post(`${API}/traces/${trace}/manifests`, {
      headers,
      data: { nodes: NODES },
    });

    expect(created.status(), await created.text()).toBe(202);
    const results: Record<string, string | null> = {};
    let next: number | null = ((await created.json()) as Job).job_id;
    while (next !== null) {
      const job: Job = await waitForJob(request, headers, next);
      results[job.stage] = job.result;
      next = job.next_job_id;
    }
    expect(Object.keys(results)).toEqual([
      "probe",
      "decipher",
      "index",
      "correlate",
      "detect",
    ]);
    const manifest = `manifests/${results.decipher ?? ""}`;
    const page = await get<InstancePage>(`${manifest}/instances`);
    expect(page.detection.detection_rev).toBe(results.detect);
    expect(page.items.map(({ instance }) => instance.variant_key)).toContain(
      "4g/3a",
    );
    expect(await get(`traces/${trace}`)).toMatchObject({ status: "decoded" });
    expect(await get(`${manifest}/report`)).toMatchObject({
      manifest_id: results.decipher,
    });
    interface ContextPage {
      items: { ue_id: string; identifiers: { value: string }[] }[];
    }
    const { items } = await get<ContextPage>(`${manifest}/ues`);
    const [ue] = items;
    const value = encodeURIComponent(ue?.identifiers[0]?.value ?? "");
    const same = await get<ContextPage>(`${manifest}/ues?identifier=${value}`);
    expect(same.items).toContainEqual(ue);
    const timeline = await get<{ items: unknown[] }>(
      `ues/${ue?.ue_id ?? ""}/timeline`,
    );
    expect(timeline.items.length).toBeGreaterThan(0);

    const [program, ...args] = WORKER;
    test.skip(!program, "PSIM_E2E_WORKER names no container");
    const data = await readFile(file);
    const script = ["sh", "-c", RUN_STAGES, "sh", String(data.length)];
    const output = execFileSync(
      program ?? "",
      [...args, ...script, JSON.stringify(NODES)],
      { cwd: ROOT, input: data, encoding: "utf8" },
    ).split("\n");
    expect(output.slice(0, 3)).toEqual([
      trace,
      results.decipher,
      results.correlate,
    ]);
    expect(output).toContain(results.detect);
    const listed = output
      .filter((line) => line.startsWith("pi-"))
      // Python writes 1.0 for the number 1.
      .map((line) => line.replace(/(confidence \d+)\.0,/, "$1,"));
    expect(listed).toEqual(
      page.items.map(({ instance: item, rank }) =>
        [
          `${item.instance_id}: ${item.variant_key} number ${String(rank)}`,
          item.outcome,
          `confidence ${String(item.confidence.score)}`,
          `${String(item.message_keys.length)} messages`,
        ].join(", "),
      ),
    );
    const proposed = output.find((line) => line.startsWith("proposed: "));
    expect(proposed?.split(/[ ,]+/)[1] ?? null).toBe(page.proposed);
  });

  test("given a real trace when it is sent then the API refuses it", async ({
    request,
  }) => {
    const headers = await logIn(request, CUSTODIAN);
    const file = { upload_id: `up-${"0".repeat(32)}`, capture_point: "core" };

    const response = await request.post(`${API}/traces`, {
      headers,
      data: { trace_class: "real", files: [file] },
    });

    expect(response.status()).toBe(422);
    const type = response.headers()["content-type"];
    expect(type).toBe("application/problem+json");
    expect(await response.text()).toContain("real traces");
  });

  test("given a token that is too old when the API is called then 401", async ({
    request,
  }) => {
    const headers = await logIn(request, "test-admin", "psim-e2e-short");
    // The token is good at first, so only the time makes it wrong.
    const early = await request.get(`${API}/audit`, { headers });
    expect(early.status()).toBe(200);
    await sleep((LEEWAY_SECONDS + 2) * 1000);

    const late = await request.get(`${API}/audit`, { headers });

    expect(late.status()).toBe(401);
    expect(await late.json()).toMatchObject({ code: "auth.required" });
  });

  test("given a token for another program when the API is called then 401", async ({
    request,
  }) => {
    const headers = await logIn(request, "test-admin", "psim-e2e-other");

    const response = await request.get(`${API}/audit`, { headers });

    expect(response.status()).toBe(401);
    expect(await response.json()).toMatchObject({ code: "auth.required" });
  });

  test("given a role without the right when a trace is sent then 403 and one audit event", async ({
    request,
  }) => {
    const headers = await logIn(request, "test-viewer");
    const admin = await logIn(request, "test-admin");
    const readEvents = async (): Promise<AuditEvent[]> => {
      const response = await request.get(`${API}/audit`, {
        headers: admin,
        params: { actor: getSubject(headers), result: "denied" },
      });
      expect(response.status(), await response.text()).toBe(200);
      return (await response.json()) as AuditEvent[];
    };
    const [last] = await readEvents();
    const upload_id = `up-${"0".repeat(32)}`;

    const response = await request.post(`${API}/traces`, {
      // The proxy must not believe an address that a client writes.
      headers: { ...headers, "X-Forwarded-For": "192.0.2.99" },
      data: {
        trace_class: "lab",
        files: [{ upload_id, capture_point: "core" }],
      },
    });

    expect(response.status()).toBe(403);
    expect(await response.json()).toMatchObject({ code: "auth.forbidden" });
    const events = await readEvents();
    const fresh = events.filter((event) => event.seq > (last?.seq ?? 0));
    expect(fresh).toHaveLength(1);
    expect(fresh[0]).toMatchObject({
      action: "upload_trace",
      object_id: upload_id,
    });
    expect(fresh[0]?.origin_address).toMatch(/^[0-9a-f.:]+$/);
    expect(fresh[0]?.origin_address).not.toBe("192.0.2.99");
  });
});

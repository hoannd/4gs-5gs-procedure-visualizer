import { randomInt } from "node:crypto";
import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";

import {
  type APIRequestContext,
  expect,
  type Locator,
  type Page,
  test,
} from "@playwright/test";

import { openStudio, readPassword } from "./login";

const LAB_TRACE = new URL(
  "../golden/lab/4g/3a/lab-4g-3a.pcapng",
  import.meta.url,
);
const CUSTODIAN = "test-trace_custodian";
const REVIEWER = "test-reviewer";
const API = "/api/v1";
// The web application sends parts of this size.
const PART_BYTES = 4 * 1024 ** 2;
// S2 to S6 on a small trace.
const PIPELINE_MS = 180_000;

/**
 * Make the lab trace large enough for four parts. Wireshark leaves the new
 * blocks out, so the packets stay the same.
 */
async function buildLargeTrace(): Promise<Buffer> {
  // The draft of pcapng keeps the types with the first bit for local use.
  const localBlock = 0x80000abc;
  const size = 2 * 1024 ** 2;
  const block = Buffer.alloc(size);
  block.writeUInt32LE(localBlock, 0);
  block.writeUInt32LE(size, 4);
  block.writeUInt32LE(size, size - 4);
  return Buffer.concat([
    await readFile(LAB_TRACE),
    ...Array<Buffer>(7).fill(block),
  ]);
}

interface SentPart {
  offset: number;
  /** Null when the part did not reach the API. */
  status: number | null;
}

/** Note each part of the upload, and cut the network at the second one. */
async function cutNetworkAtSecondPart(page: Page): Promise<SentPart[]> {
  const sent: SentPart[] = [];
  let isCut = false;
  page.on("response", (response) => {
    const offset = response.request().headers()["upload-offset"];
    if (offset !== undefined) {
      sent.push({ offset: Number(offset), status: response.status() });
    }
  });
  page.on("requestfailed", (request) => {
    const offset = request.headers()["upload-offset"];
    if (offset !== undefined) {
      sent.push({ offset: Number(offset), status: null });
    }
  });
  await page.route("**/api/v1/uploads/*", async (route) => {
    const offset = route.request().headers()["upload-offset"];
    if (!isCut && offset === String(PART_BYTES)) {
      isCut = true;
      await page.context().setOffline(true);
    }
    await route.continue();
  });
  return sent;
}

function findManifests(page: Page): Locator {
  return page
    .getByRole("table", { name: "Các Decode Manifest" })
    .locator("tbody tr");
}

/** Wait until the last stage on the page is complete. */
async function waitForJobs(page: Page): Promise<void> {
  const jobs = page.getByRole("region", { name: "Tiến độ xử lý" });
  // The last stage is over, or one before it failed.
  const end = jobs
    .locator('li:last-child[data-state="succeeded"]')
    .or(jobs.getByRole("alert"));
  await expect(end).toBeVisible({ timeout: PIPELINE_MS });
  await expect(jobs.getByRole("alert")).toBeHidden();
}

/** Press the button, and wait until S2 to S6 are complete. */
async function decode(page: Page): Promise<void> {
  const answer = page.waitForResponse(
    (response) =>
      response.request().method() === "POST" &&
      response.url().endsWith("/manifests"),
  );
  await page.getByRole("button", { name: "Giải mã", exact: true }).click();
  const response = await answer;
  expect(response.status()).toBe(202);
  const { job_id: jobId } = (await response.json()) as { job_id: number };
  await expect(page).toHaveURL(new RegExp(`job=${String(jobId)}$`));
  await waitForJobs(page);
}

interface AuditEvent {
  seq: number;
  actor: string;
  actor_role: string;
  action: string;
  object_kind: string;
  object_id: string;
  result: string;
  details: Record<string, unknown>;
}

/** Read the newest events of the audit log as the administrator. */
async function readAudit(request: APIRequestContext): Promise<AuditEvent[]> {
  const login = await request.post(
    "/auth/realms/psim/protocol/openid-connect/token",
    {
      form: {
        grant_type: "password",
        client_id: "psim-e2e",
        scope: "openid",
        username: "test-admin",
        password: await readPassword(),
      },
    },
  );
  // The answer has a token, so it does not go into the message of a failure.
  expect(login.status()).toBe(200);
  const { access_token: token } = (await login.json()) as {
    access_token: string;
  };
  const response = await request.get(`${API}/audit`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  expect(response.status()).toBe(200);
  return (await response.json()) as AuditEvent[];
}

test("a break in the upload loses nothing, and a new name of a node gives a new manifest", async ({
  page,
}) => {
  await openStudio(page, "/studio/traces", CUSTODIAN);
  await expect(page.getByRole("link", { name: "Studio" })).toBeVisible();
  const data = await buildLargeTrace();
  const sent = await cutNetworkAtSecondPart(page);
  let uploads = 0;
  page.on("request", (request) => {
    if (request.method() === "POST" && request.url().endsWith("/uploads")) {
      uploads += 1;
    }
  });

  await page.getByLabel(/Chọn file/).setInputFiles({
    name: "studio-lab-4g-3a.pcapng",
    mimeType: "application/octet-stream",
    buffer: data,
  });
  await page.getByRole("textbox", { name: /Tên điểm bắt/ }).fill("mme");
  await page.getByRole("radio", { name: "Trace của lab" }).check();
  await page.getByRole("button", { name: "Tải lên" }).click();

  // The network is gone, and the first part stays where it is.
  await expect(page.getByText(/Mất kết nối/)).toBeVisible();
  const progress = page.getByRole("progressbar");
  await expect(progress).toHaveJSProperty("value", PART_BYTES);
  await page.waitForTimeout(3_000);
  await expect(progress).toHaveJSProperty("value", PART_BYTES);

  await page.context().setOffline(false);

  const report = page.getByRole("link", { name: "Mở báo cáo của trace" });
  const alert = page.getByRole("alert");
  await expect(report.or(alert)).toBeVisible({ timeout: PIPELINE_MS });
  await expect(alert).toBeHidden();
  expect(uploads).toBe(1);
  // Each part came to the API one time, also the one before the break.
  expect(sent.filter(({ status }) => status !== null)).toEqual(
    [0, 1, 2, 3].map((part) => ({ offset: part * PART_BYTES, status: 200 })),
  );
  expect(sent).toContainEqual({ offset: PART_BYTES, status: null });

  await report.click();
  await expect(
    page.getByRole("heading", { name: "Báo cáo Probe" }),
  ).toBeVisible();
  await expect(page.getByText("Dự báo")).toBeVisible();

  // The server can have this trace from a run before, so each name is new.
  const name = page.getByRole("textbox", { name: "Tên của node 10.40.0.12" });
  const run = Date.now().toString(36);
  await name.fill(`MME-${run}`);
  await decode(page);
  const newest = findManifests(page).first();
  await expect(newest).toContainText("4g/3a");
  const count = await findManifests(page).count();
  const oldId = await newest.locator("code").getAttribute("title");

  await name.fill(`MME-${run}-new`);
  await decode(page);

  await expect(findManifests(page)).toHaveCount(count + 1);
  await expect(newest.locator("code")).not.toHaveAttribute(
    "title",
    oldId ?? "",
  );
  await expect(newest).toContainText("4g/3a");
});

test("a lab trace goes from the upload to the Viewer with Studio alone, and the audit log tells it", async ({
  browser,
  page: custodian,
  request,
}) => {
  await openStudio(custodian, "/studio/traces", CUSTODIAN);
  const [last] = await readAudit(request);

  // Another clock makes another trace, so each run starts without a pack.
  const clock = (randomInt(1, 1_000_000) / 1000).toFixed(3);
  await custodian
    .getByLabel(/Chọn file/)
    .setInputFiles(fileURLToPath(LAB_TRACE));
  await custodian.getByRole("textbox", { name: /Tên điểm bắt/ }).fill("mme");
  await custodian.getByRole("spinbutton", { name: /Đồng hồ/ }).fill(clock);
  await custodian.getByRole("radio", { name: "Trace của lab" }).check();
  await custodian.getByRole("button", { name: "Tải lên" }).click();
  await custodian
    .getByRole("link", { name: "Mở báo cáo của trace" })
    .click({ timeout: PIPELINE_MS });
  await decode(custodian);

  // The trace has one case, so the page of its best instance opens.
  await custodian
    .getByRole("link", { name: "Chọn UE và instance", exact: true })
    .click();
  await expect(
    custodian.getByRole("heading", { level: 1, name: /4g\/3a/ }),
  ).toBeVisible();
  const timeline = custodian.getByRole("table", { name: "Timeline của UE" });
  await expect(
    timeline.getByRole("row", { name: /✓.*UE Context Release Command/ }),
  ).toBeVisible();
  // The lists are one step away, with the UE of the instance.
  await custodian.getByRole("link", { name: "Các UE và instance" }).click();
  await expect(
    custodian.getByRole("table", { name: "UE", exact: true }),
  ).toContainText("UE 1");
  await custodian
    .getByRole("table", { name: "Procedure Instance" })
    .getByRole("link", { name: "4g/3a" })
    .click();
  await custodian.getByRole("button", { name: "Gán", exact: true }).click();
  await waitForJobs(custodian);
  await custodian.getByRole("link", { name: "Xem các binding" }).click();

  // Before the review, the message has the real addresses.
  const step = /UE Context Release Command,.*Có gói/;
  await custodian.getByRole("link", { name: step }).click();
  const popup = custodian.getByRole("dialog");
  await expect(popup).toContainText("eNB");
  await popup.getByRole("button", { name: "Đóng" }).click();
  await custodian.getByRole("button", { name: "Gửi duyệt" }).click();
  await expect(custodian.getByText(/đang chờ Reviewer/)).toBeVisible();
  const setPath = new URL(custodian.url()).pathname;
  const setId = decodeURIComponent(setPath.split("/")[3] ?? "");
  const instanceId = setId.split("@")[0] ?? "";

  const context = await browser.newContext();
  try {
    const reviewer = await context.newPage();
    await openStudio(reviewer, "/studio", REVIEWER);
    // A reviewer starts with the bindings that wait.
    const line = reviewer.getByRole("row").filter({ hasText: setId });
    await line.getByRole("link", { name: "4g/3a" }).click();
    const approve = reviewer.getByRole("button", { name: "Phê duyệt" });
    await expect(approve).toBeDisabled();
    const checklist = reviewer.getByRole("region", { name: "Danh sách kiểm" });
    const checks = checklist.getByRole("checkbox");
    await expect(checks).toHaveCount(8);
    for (const check of await checks.all()) {
      await check.check();
    }
    await approve.click();
    await waitForJobs(reviewer);
    const pack = reviewer.getByRole("link", { name: /^ep-/ });
    const packId = (await pack.textContent()) ?? "";
    await pack.click();

    // The preview has false values, and no viewer sees the pack yet.
    await expect(
      reviewer.getByRole("heading", { name: "Xem thử" }),
    ).toBeVisible();
    await reviewer.getByRole("link", { name: step }).click();
    await expect(reviewer.getByRole("dialog")).toBeVisible();
    await expect(reviewer.getByRole("dialog")).not.toContainText("10.40.0.");
    await reviewer.keyboard.press("Escape");
    expect(await readEvidenceIndex(reviewer)).not.toContain(packId);

    await reviewer.getByRole("textbox", { name: "Nhãn" }).fill("Studio e2e");
    await reviewer.getByRole("button", { name: "Xuất bản" }).click();
    await waitForJobs(reviewer);
    try {
      await reviewer.getByRole("link", { name: "Mở trong Viewer" }).click();
      await expect(reviewer.getByText("Bằng chứng: Studio e2e")).toBeVisible();
      await reviewer.goBack();
    } finally {
      // The other tests expect the packs that were there before.
      await reviewer.getByText("Gỡ pack", { exact: true }).first().click();
      await reviewer
        .getByRole("textbox", { name: "Lý do gỡ" })
        .fill("end of the test");
      await reviewer.getByRole("button", { name: "Gỡ pack" }).click();
      await waitForJobs(reviewer);
    }
    await expect(reviewer.getByText(/Pack này đã gỡ/)).toBeVisible();

    // The groups of table E5-6 for these steps, each with one event.
    const events = (await readAudit(request))
      .filter(({ seq }) => seq > (last?.seq ?? 0))
      // On a new PSIM the first approval also gives the account its role.
      .filter(({ action }) => action !== "claim_reviewer_role")
      .toReversed();
    expect(
      events.map((event) => [
        event.actor_role,
        event.action,
        event.object_kind,
        event.result,
      ]),
    ).toEqual([
      ["trace_custodian", "upload_trace", "trace", "ok"],
      ["trace_custodian", "save_topology", "trace", "ok"],
      ["trace_custodian", "run_pipeline", "trace", "ok"],
      ["trace_custodian", "run_pipeline", "instance", "ok"],
      ["trace_custodian", "submit_review", "binding_set", "ok"],
      ["reviewer", "approve_pack", "binding_set", "ok"],
      ["reviewer", "publish_pack", "pack", "ok"],
      ["reviewer", "withdraw_pack", "pack", "ok"],
    ]);
    expect(events.slice(3).map((event) => event.object_id)).toEqual([
      instanceId,
      setId,
      setId,
      packId,
      packId,
    ]);
  } finally {
    await context.close();
  }
});

/** Read the packs that the viewers see, with the login of the page. */
async function readEvidenceIndex(page: Page): Promise<string> {
  const response = await page.request.get("/static/evidence/index.json");
  expect(response.status()).toBe(200);
  return response.text();
}

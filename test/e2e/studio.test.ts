import { readFile } from "node:fs/promises";

import { expect, type Locator, type Page, test } from "@playwright/test";

import { openStudio } from "./login";

const LAB_TRACE = new URL(
  "../golden/lab/4g/3a/lab-4g-3a.pcapng",
  import.meta.url,
);
const CUSTODIAN = "test-trace_custodian";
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
  const jobs = page.getByRole("region", { name: "Tiến độ xử lý" });
  // The last stage is over, or one before it failed.
  const end = jobs
    .locator('li:last-child[data-state="succeeded"]')
    .or(jobs.getByRole("alert"));
  await expect(end).toBeVisible({ timeout: PIPELINE_MS });
  await expect(jobs.getByRole("alert")).toBeHidden();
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

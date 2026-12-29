import { expect, type Page, test } from "@playwright/test";

/** The steps of the two lab traces that have a packet, by their protocol. */
const VARIANTS = [
  {
    path: "/s/4g/3a/main",
    protocols: ["s1ap", "gtpv2", "gtpv2", "s1ap", "s1ap"],
  },
  {
    path: "/s/5g/3a/main",
    protocols: ["ngap", "sbi", "pfcp", "pfcp", "sbi", "ngap", "ngap"],
  },
];
const FIRST_STEP = "/s/4g/3a/main?step=s2";

function getPopup(page: Page) {
  return page.getByRole("dialog");
}

for (const { path, protocols } of VARIANTS) {
  test(`given ${path} when a message is clicked then three tabs open`, async ({
    page,
  }) => {
    const errors: string[] = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto(path);
    const steps = page.locator('.diagram-step[data-state="BOUND"] a');
    await expect(steps).toHaveCount(protocols.length);
    const popup = getPopup(page);

    for (const [index, protocol] of protocols.entries()) {
      await test.step(`packet ${String(index + 1)}, ${protocol}`, async () => {
        const step = steps.nth(index);
        const number = (await step.getAttribute("aria-label"))?.split(",")[0];
        const spec = page.waitForResponse(
          (response) =>
            response.url().includes("/static/spec/") &&
            response.url().includes(`/${protocol}.`),
        );
        await step.click();
        expect((await spec).ok()).toBe(true);
        await expect(popup.getByRole("heading").first()).toHaveText(
          new RegExp(`^${number ?? ""} `),
        );

        await popup.getByRole("tab", { name: "Decoded" }).click();
        await expect(popup.getByRole("treeitem").nth(2)).toBeVisible();
        await popup.getByRole("tab", { name: "Hex" }).click();
        await expect(popup.locator("[data-pdu]").first()).toBeVisible();
        await popup.getByRole("tab", { name: "Spec" }).click();
        await expect(popup.getByRole("rowheader").first()).toBeVisible();
        await expect(popup.getByRole("alert")).toHaveCount(0);
      });
    }
    expect(errors).toEqual([]);
  });
}

test("given a node when it is chosen then the bytes show it, and back", async ({
  page,
}) => {
  await page.goto(FIRST_STEP);
  const popup = getPopup(page);
  await popup.getByRole("searchbox").fill("user-inactivity");
  await popup.getByRole("treeitem", { name: /user-inactivity/ }).click();
  await popup.getByRole("tab", { name: "Hex" }).click();

  const selected = popup.locator(".hex-digits [data-selected]");
  await expect(selected).toHaveCount(1);
  const cause = await selected.getAttribute("data-offset");
  await expect(popup.locator(".hex-path")).toContainText("user-inactivity");

  await popup.locator('.hex-digits [data-offset="0"]').click();
  await expect(popup.locator(".hex-path")).not.toContainText("user-inactivity");
  await popup.locator(`.hex-digits [data-offset="${cause ?? ""}"]`).click();
  await expect(popup.locator(".hex-path")).toContainText("Cause");
  await popup.getByRole("tab", { name: "Decoded" }).click();
  await expect(
    popup.getByRole("treeitem", { selected: true }),
  ).toBeInViewport();
});

test("given a link to a node when it opens then the node is chosen", async ({
  page,
}) => {
  await page.goto(`${FIRST_STEP}&tab=hex&ie=0.0`);

  await expect(
    getPopup(page).locator(".hex-digits [data-selected]").first(),
  ).toBeVisible();
});

test("given the keyboard when the popup closes then the step has focus", async ({
  page,
}) => {
  await page.goto("/s/5g/3a/main");
  const step = page.locator('[data-step="s4"] a');
  await step.focus();
  await page.keyboard.press("Enter");
  await expect(getPopup(page).getByRole("heading").first()).toBeFocused();

  await page.keyboard.press("Escape");

  await expect(getPopup(page)).toHaveCount(0);
  await expect(step).toBeFocused();
  await expect(page).toHaveURL(/\/main$/);
});

test("given a step without a packet then only the tab Spec opens", async ({
  page,
}) => {
  await page.goto("/s/5g/3a/main");
  await page.locator('.diagram-step[data-state="NO_PACKET"] a').click();

  const popup = getPopup(page);
  await expect(popup.getByRole("rowheader").first()).toBeVisible();
  await expect(popup.getByRole("tab", { name: "Decoded" })).toBeDisabled();
  await expect(popup.getByRole("tab", { name: "Hex" })).toBeDisabled();
});

test("given a narrow window then the popup keeps the focus inside", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 800 });
  await page.goto(FIRST_STEP);
  const popup = getPopup(page);
  await expect(popup.getByRole("treeitem").first()).toBeVisible();
  expect(await popup.evaluate((element) => element.matches(":modal"))).toBe(
    true,
  );
  expect((await popup.boundingBox())?.width).toBe(390);

  await popup.getByRole("button", { name: "Đóng" }).click();
  await expect(popup).toHaveCount(0);
  await expect(page.locator('[data-step="s2"] a')).toBeFocused();
});

test("given the divider when it is dragged then the popup is wider", async ({
  page,
}) => {
  await page.goto(FIRST_STEP);
  const popup = getPopup(page);
  await expect(popup).toBeVisible();
  const before = (await popup.boundingBox())?.width ?? 0;
  const line = await page.getByRole("separator").boundingBox();

  await page.mouse.move((line?.x ?? 0) + 5, 300);
  await page.mouse.down();
  await page.mouse.move((line?.x ?? 0) - 95, 300);
  await page.mouse.up();

  await expect
    .poll(async () => (await popup.boundingBox())?.width ?? 0)
    .toBeGreaterThan(before + 80);
});

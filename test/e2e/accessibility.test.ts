import { AxeBuilder } from "@axe-core/playwright";
import { expect, type Page, test } from "@playwright/test";

import { readVariants } from "./built-site";

const VARIANTS = readVariants(process.env.PSIM_VIEWER_SITE ?? "");
const THEMES = ["light", "dark"] as const;
/** WCAG 2.1 level AA (table E1-5), and the advice of axe beyond it. */
const RULES = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "best-practice"];

/** Look for faults on the page as it is now, in both themes. */
async function checkPage(page: Page, place: string): Promise<void> {
  for (const colorScheme of THEMES) {
    await page.emulateMedia({ colorScheme, reducedMotion: "reduce" });
    const { violations } = await new AxeBuilder({ page })
      .withTags(RULES)
      .analyze();
    const faults = violations.map(
      ({ id, impact, nodes }) =>
        `${impact ?? "unknown"} ${id}: ${nodes.map(({ target }) => target.join(" ")).join(", ")}`,
    );
    expect.soft(faults, `${place}, ${colorScheme}`).toEqual([]);
  }
}

for (const generation of ["4g", "5g"]) {
  test(`given Home of ${generation} then axe finds no fault`, async ({
    page,
  }) => {
    await page.goto(`/h/${generation}`);
    await expect(page.locator(".map-ue")).toBeVisible();
    await checkPage(page, "no case");
    for (const address of ["case=11", "case=3&story=6"]) {
      await page.goto(`/h/${generation}?${address}`);
      await expect(page.getByRole("region", { name: /^Case/ })).toBeVisible();
      await checkPage(page, address);
    }
  });
}

for (const { name, screens, hasPack } of VARIANTS) {
  test(`given ${name} then axe finds no fault in the diagram, the list and the popup`, async ({
    page,
  }) => {
    test.setTimeout(90_000);
    for (const { key } of screens) {
      await page.goto(`/s/${name}/${key}`);
      await expect(page.locator(".diagram-step").first()).toBeVisible();
      await checkPage(page, `${key}, diagram`);
      await page.getByRole("button", { name: "Danh sách" }).click();
      await expect(page.locator(".steps > li").first()).toBeVisible();
      await checkPage(page, `${key}, list`);
    }

    await page.goto(`/s/${name}/${screens[0]?.key ?? ""}`);
    const popup = page.getByRole("dialog");
    const step = page.locator(
      hasPack
        ? '.diagram-step[data-state="BOUND"] a'
        : '.diagram-step[data-kind="message"] a',
    );
    await step.first().click();
    await expect(popup).toBeVisible();
    await checkPage(page, "popup");
    for (const tab of hasPack ? ["Decoded", "Hex", "Spec"] : []) {
      await popup.getByRole("tab", { name: tab }).click();
      await expect(popup.getByRole("tabpanel")).toBeVisible();
      await checkPage(page, `popup, ${tab}`);
    }
  });
}

test("given the comparison, a narrow window and a wrong address then axe finds no fault", async ({
  page,
}) => {
  await page.goto("/s/4g/3a/main");
  await page.getByRole("link", { name: /^So sánh với/ }).click();
  await expect(page.locator(".diagram-step").first()).toBeVisible();
  await checkPage(page, "comparison");

  await page.goto("/s/4g/99z/main");
  await expect(page.getByRole("link", { name: "Về trang đầu" })).toBeVisible();
  await checkPage(page, "wrong address");

  await page.setViewportSize({ width: 390, height: 800 });
  await page.goto("/s/4g/3a/main?step=s2");
  await expect(page.getByRole("dialog")).toBeVisible();
  await checkPage(page, "narrow window with a popup");
});

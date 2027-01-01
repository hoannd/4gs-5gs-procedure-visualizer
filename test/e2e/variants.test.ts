import { expect, test } from "@playwright/test";

import { readVariants } from "./built-site";

const VARIANTS = readVariants(process.env.PSIM_VIEWER_SITE ?? "");
/** Case 7 is not in a trace, and nobody has one of 4g/11a (COVERAGE.md). */
const WITHOUT_PACK = ["4g/11a", "4g/7a", "5g/7a"];

test("given the site then it has the variants of R1, and a pack for each that has a trace", () => {
  expect(VARIANTS.length).toBeGreaterThanOrEqual(23);
  const names = VARIANTS.filter(({ hasPack }) => !hasPack).map(
    ({ name }) => name,
  );
  expect(names.sort()).toEqual(WITHOUT_PACK);
});

for (const { name, screens, hasPack } of VARIANTS) {
  test(`given ${name} when each step opens then its popup shows, in the diagram and in the list`, async ({
    page,
  }) => {
    test.setTimeout(90_000);
    const faults: string[] = [];
    page.on("pageerror", (error) => faults.push(error.message));
    page.on("console", (message) => {
      if (message.type() === "error") faults.push(message.text());
    });
    const popup = page.getByRole("dialog");

    for (const { key, steps } of screens) {
      await page.goto(`/s/${name}/${key}`);
      const drawn = page.locator(".diagram-step");
      await expect(drawn).toHaveCount(steps.length);
      for (const { id, kind } of steps) {
        if (kind !== "message") continue;
        await test.step(`${key}/${id}`, async () => {
          const step = page.locator(`.diagram-step[data-step="${id}"]`);
          const link = step.locator("a");
          const state = await step.getAttribute("data-state");
          expect(state !== null).toBe(hasPack);
          const number = (await link.getAttribute("aria-label"))?.split(",")[0];
          await link.click();
          await expect(popup.getByRole("heading").first()).toHaveText(
            new RegExp(`^${number ?? ""} `),
          );
          if (state?.startsWith("BOUND")) {
            await popup.getByRole("tab", { name: "Decoded" }).click();
            await expect(popup.getByRole("treeitem").first()).toBeVisible();
            await popup.getByRole("tab", { name: "Hex" }).click();
            await expect(popup.locator("[data-pdu]").first()).toBeVisible();
          }
          // Some radio messages have no Spec Entry, and the popup says so.
          const spec = popup.getByRole("tab", { name: "Spec" });
          if (await spec.isEnabled()) {
            await spec.click();
            await expect(popup.getByText(/TS \d+\.\d+ v\d/)).toBeVisible();
          } else {
            expect(["NO_PACKET", null]).toContain(state);
            await expect(
              popup.getByText(/chưa có entry trong catalog/),
            ).toBeVisible();
          }
          await expect(popup.getByRole("alert")).toHaveCount(0);
        });
      }
      await page.goto(`/s/${name}/${key}`);
      await page.getByRole("button", { name: "Danh sách" }).click();
      await expect(page.locator(".steps > li")).toHaveCount(steps.length);
    }
    expect(faults).toEqual([]);
  });
}

import { expect, test } from "@playwright/test";

import { openPage } from "./login";

/** QR-01 (SAD-PSIM-001, G.3.5): from the click to the first line of the tree. */
const RUNS = 20;
const VARIANTS = ["/s/4g/3a/main", "/s/5g/3a/main"];

function getPercentile(sorted: number[], share: number): number {
  return sorted[Math.ceil(sorted.length * share) - 1] ?? NaN;
}

for (const path of VARIANTS) {
  test(`time to open the popup on ${path}`, async ({ browser }) => {
    // The first popup of a visit also loads its part of the application.
    const first: number[] = [];
    const later: number[] = [];
    for (let run = 0; run < RUNS; run += 1) {
      // A new context has an empty cache, as for a person who comes first.
      const context = await browser.newContext({ ignoreHTTPSErrors: true });
      const page = await context.newPage();
      await openPage(page, path);
      const steps = page.locator('.diagram-step[data-state="BOUND"] a');
      await expect(steps.first()).toBeVisible();
      const count = await steps.count();
      for (let index = 0; index < count; index += 1) {
        await page.waitForLoadState("networkidle");
        // The browser takes both times, so the test program adds nothing.
        (index === 0 ? first : later).push(
          await steps.nth(index).evaluate(
            (step) =>
              new Promise<number>((resolve) => {
                const start = performance.now();
                const watch = () => {
                  if (document.querySelector('[role="treeitem"]') === null) {
                    requestAnimationFrame(watch);
                  } else {
                    resolve(performance.now() - start);
                  }
                };
                step.dispatchEvent(
                  new MouseEvent("click", { bubbles: true, cancelable: true }),
                );
                requestAnimationFrame(watch);
              }),
          ),
        );
        await page.keyboard.press("Escape");
        await expect(page.getByRole("dialog")).toHaveCount(0);
      }
      await context.close();
    }
    for (const [popup, times] of Object.entries({
      all: [...first, ...later],
      first,
      later,
    })) {
      expect(times.length).toBeGreaterThan(0);
      times.sort((a, b) => a - b);
      console.log(
        JSON.stringify({
          path,
          popup,
          count: times.length,
          p50_ms: Math.round(getPercentile(times, 0.5)),
          p95_ms: Math.round(getPercentile(times, 0.95)),
          max_ms: Math.round(times.at(-1) ?? NaN),
        }),
      );
    }
  });
}

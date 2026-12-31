import { expect, test } from "@playwright/test";

const VARIANTS = [
  { path: "/s/4g/3a/main", generation: "4G EPS", variant: /4g\/3a/ },
  { path: "/s/5g/3a/main", generation: "5GS", variant: /5g\/3a/ },
];

test("given the container then it has no way out", async ({ request }) => {
  // An address, because a name can fail for another reason.
  await expect(request.get("http://1.1.1.1/")).rejects.toThrow(
    /ENETUNREACH|EHOSTUNREACH/,
  );
});

for (const { path, generation, variant } of VARIANTS) {
  test(`given ${path} when a message is clicked then three tabs open`, async ({
    page,
    baseURL,
  }, { project }) => {
    const faults: string[] = [];
    page.on("pageerror", (error) => faults.push(error.message));
    page.on("requestfailed", (request) => faults.push(request.url()));
    page.on("request", (request) => {
      if (!request.url().startsWith(baseURL ?? "")) {
        faults.push(`request to ${request.url()}`);
      }
    });
    await page.goto("/");
    await page.getByRole("link", { name: generation }).click();
    await page
      .getByRole("link", { name: /^Case 3\b/ })
      .first()
      .click();
    await page.getByRole("link", { name: variant }).click();
    await expect(page).toHaveURL(new RegExp(`/#${path}$`));
    await page.locator('.diagram-step[data-state="BOUND"] a').first().click();

    const popup = page.getByRole("dialog");
    await popup.getByRole("tab", { name: "Decoded" }).click();
    await expect(popup.getByRole("treeitem").nth(2)).toBeVisible();
    await popup.getByRole("tab", { name: "Hex" }).click();
    await expect(popup.locator("[data-pdu]").first()).toBeVisible();
    await popup.getByRole("tab", { name: "Spec" }).click();
    await expect(popup.getByText(/TS \d+\.\d+ v.*Clause/)).toBeVisible();
    const rows = popup.getByRole("rowheader");
    const link = popup.getByRole("link", { name: /3GPP/ });
    if (project.name === "full") {
      await expect(rows.first()).toBeVisible();
      await expect(link).toHaveCount(0);
    } else {
      await expect(rows).toHaveCount(0);
      await expect(link).toHaveAttribute(
        "href",
        /^https:\/\/www\.3gpp\.org\/ftp\/Specs\/archive\/\d+_series\//,
      );
    }
    await expect(popup.getByRole("alert")).toHaveCount(0);

    // The address after the number sign keeps the step.
    await page.reload();
    await expect(popup.getByRole("tab", { name: "Spec" })).toBeVisible();
    expect(faults).toEqual([]);
  });
}

test("given the skip link when it is used then the page stays", async ({
  page,
}) => {
  await page.goto("/#/h/4g?case=3");
  await expect(page.getByRole("link", { name: /4g\/3a/ })).toBeVisible();

  await page.locator(".skip-link").press("Enter");

  await expect(page.locator("#main")).toBeFocused();
  await expect(page).toHaveURL(/#\/h\/4g\?case=3$/);
});

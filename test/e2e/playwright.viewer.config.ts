import { defineConfig, devices } from "@playwright/test";

// `make e2e-viewer` gives the directory with the application and its files.
const site = process.env.PSIM_VIEWER_SITE;
if (site === undefined) {
  throw new Error("PSIM_VIEWER_SITE is not set, run `make e2e-viewer`");
}
// A machine that has a Chromium already, such as the cloud session.
const executablePath = process.env.PSIM_E2E_BROWSER;
const url = "http://localhost:4173";

export default defineConfig({
  testDir: ".",
  testMatch: ["viewer.test.ts", "variants.test.ts", "accessibility.test.ts"],
  // No test changes the site, so those of one file can run together.
  fullyParallel: true,
  timeout: 30_000,
  forbidOnly: Boolean(process.env.CI),
  // A test that passes only the second time hides a fault.
  retries: 0,
  reporter: "list",
  use: { baseURL: url },
  // The target browsers of ADR-PSIM-096. Playwright brings one version of
  // each.
  projects: [
    {
      name: "chromium",
      use: {
        ...devices["Desktop Chrome"],
        ...(executablePath && { launchOptions: { executablePath } }),
      },
    },
    {
      name: "firefox",
      use: {
        ...devices["Desktop Firefox"],
        // A page may read the clipboard, for the test of the copy buttons.
        launchOptions: {
          firefoxUserPrefs: { "dom.events.testing.asyncClipboard": true },
        },
      },
    },
  ],
  webServer: {
    command: 'npm --prefix ../../apps/web run preview -- --outDir "$SITE"',
    env: { SITE: site },
    url,
  },
});

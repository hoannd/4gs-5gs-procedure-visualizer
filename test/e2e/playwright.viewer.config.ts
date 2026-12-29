import { defineConfig } from "@playwright/test";

// `make e2e-viewer` gives the directory with the application and its files.
const site = process.env.PSIM_VIEWER_SITE;
if (site === undefined) {
  throw new Error("PSIM_VIEWER_SITE is not set, run `make e2e-viewer`");
}
// A machine that has a browser already, such as the cloud session.
const executablePath = process.env.PSIM_E2E_BROWSER;
const url = "http://localhost:4173";

export default defineConfig({
  testDir: ".",
  testMatch: "viewer.test.ts",
  timeout: 30_000,
  forbidOnly: Boolean(process.env.CI),
  // A test that passes only the second time hides a fault.
  retries: 0,
  reporter: "list",
  use: {
    baseURL: url,
    ...(executablePath && { launchOptions: { executablePath } }),
  },
  webServer: {
    command: 'npm --prefix ../../apps/web run preview -- --outDir "$SITE"',
    env: { SITE: site },
    url,
  },
});

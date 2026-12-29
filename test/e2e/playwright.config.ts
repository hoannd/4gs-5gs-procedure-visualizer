import { defineConfig } from "@playwright/test";

// `make e2e` tests PSIM on this machine. PSIM_E2E_URL is for another one.
const baseURL = process.env.PSIM_E2E_URL ?? "http://localhost:8080";
// A machine that has a browser already, such as the cloud session.
const executablePath = process.env.PSIM_E2E_BROWSER;

export default defineConfig({
  testDir: ".",
  testMatch: "smoke.test.ts",
  timeout: 90_000,
  forbidOnly: Boolean(process.env.CI),
  // A test that passes only the second time hides a fault.
  retries: 0,
  reporter: "list",
  use: {
    baseURL,
    // Staging can have a certificate that its own server signed.
    ignoreHTTPSErrors: true,
    ...(executablePath && { launchOptions: { executablePath } }),
  },
});

import { defineConfig } from "@playwright/test";

// `make portable` runs this in a container without a network. The program of
// the copy, `start.py`, listens in the same container network.
export default defineConfig({
  testDir: ".",
  testMatch: "portable.test.ts",
  outputDir: "/tmp/test-results",
  timeout: 30_000,
  forbidOnly: true,
  // A test that passes only the second time hides a fault.
  retries: 0,
  reporter: "list",
  // `full` has the IEs of the spec, and `reference` does not.
  projects: [
    { name: "full", use: { baseURL: "http://127.0.0.1:8001" } },
    { name: "reference", use: { baseURL: "http://127.0.0.1:8002" } },
  ],
});

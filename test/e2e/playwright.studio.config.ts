import smoke from "./playwright.config";

// `make e2e-studio` runs a trace through the pipeline, so it takes longer
// than the smoke test.
export default {
  ...smoke,
  testMatch: "studio.test.ts",
  timeout: 300_000,
};

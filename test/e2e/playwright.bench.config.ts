import smoke from "./playwright.config";

// `make measure-popup` measures and refuses no value: the limit of QR-01 is
// for the network of the organization, not for this machine.
export default {
  ...smoke,
  testMatch: "popup_time.bench.ts",
  timeout: 300_000,
  workers: 1,
};

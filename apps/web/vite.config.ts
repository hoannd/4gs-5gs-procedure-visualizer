import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

import packageFile from "./package.json" with { type: "json" };

// PSIM_WEB_ROUTER=hash puts the route after a number sign, for a web server
// that cannot send every path to index.html (SAD-PSIM-001, E.1.2).
const isHashRouter = process.env.PSIM_WEB_ROUTER === "hash";

export default defineConfig({
  plugins: [react()],
  base: isHashRouter ? "./" : "/",
  define: {
    __APP_VERSION__: JSON.stringify(packageFile.version),
    __HASH_ROUTER__: JSON.stringify(isHashRouter),
  },
  build: {
    target: "es2024",
    // A copy of the files leaves the server, so the licences of the libraries
    // go along.
    license: isHashRouter && { fileName: "licenses.md" },
  },
  // `make web-dev` serves the built content on the port of the preview.
  server: { proxy: { "/static": "http://localhost:4173" } },
  // Without this line the preview takes the proxy of the server, which
  // points to the preview itself.
  preview: { port: 4173, strictPort: true, proxy: {} },
  test: {
    environment: "jsdom",
    include: ["test/**/*.test.{ts,tsx}"],
    setupFiles: ["test/setup.ts"],
    restoreMocks: true,
  },
});

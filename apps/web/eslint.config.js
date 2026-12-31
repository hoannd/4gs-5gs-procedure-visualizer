import js from "@eslint/js";
import reactHooks from "eslint-plugin-react-hooks";
import { defineConfig, globalIgnores } from "eslint/config";
import tseslint from "typescript-eslint";

const NO_HTML = [
  {
    selector: "JSXAttribute[name.name='dangerouslySetInnerHTML']",
    message: "TS-10: text of a trace is never HTML.",
  },
  {
    selector: "MemberExpression[property.name=/^(innerHTML|outerHTML)$/]",
    message: "TS-10: text of a trace is never HTML.",
  },
  {
    selector: "CallExpression[callee.property.name='insertAdjacentHTML']",
    message: "TS-10: text of a trace is never HTML.",
  },
];

// Figure E1-1 of SAD-PSIM-001: each module and the modules that it may use.
// `app` may use all of them.
/** @type {Record<string, string[]>} */
const USES = {
  home: ["data", "schema", "ui"],
  scenario: ["data", "popup", "render", "schema", "ui"],
  popup: ["data", "schema", "ui"],
  studio: ["data", "scenario", "schema", "ui"],
  data: ["schema"],
  render: ["schema"],
  ui: ["schema"],
  schema: [],
};
const MODULES = ["app", ...Object.keys(USES)];

/** @type {import("eslint").Linter.Config[]} */
const moduleRules = Object.entries(USES).map(([name, allowed]) => ({
  files: [`src/${name}/**/*.{ts,tsx}`],
  rules: {
    "no-restricted-imports": [
      "error",
      {
        patterns: MODULES.filter(
          (other) => other !== name && !allowed.includes(other),
        ).map((other) => ({
          group: [`../${other}/*`, `../../${other}/*`],
          message: `Figure E1-1: ${name} does not use ${other}.`,
        })),
      },
    ],
  },
}));

export default defineConfig(
  globalIgnores(["dist/", "dist-portable/"]),
  js.configs.recommended,
  tseslint.configs.strictTypeChecked,
  tseslint.configs.stylisticTypeChecked,
  {
    languageOptions: {
      parserOptions: {
        projectService: true,
        tsconfigRootDir: import.meta.dirname,
      },
    },
    rules: {
      "no-console": "error",
      "no-eval": "error",
      "no-implied-eval": "off",
      "@typescript-eslint/no-implied-eval": "error",
      "no-restricted-syntax": ["error", ...NO_HTML],
      "@typescript-eslint/switch-exhaustiveness-check": [
        "error",
        { requireDefaultForNonUnion: true },
      ],
      "@typescript-eslint/naming-convention": [
        "error",
        { selector: "typeLike", format: ["PascalCase"] },
        { selector: "function", format: ["camelCase", "PascalCase"] },
        {
          selector: "variable",
          format: ["camelCase", "PascalCase", "UPPER_CASE"],
          leadingUnderscore: "allow",
        },
      ],
    },
  },
  {
    files: ["src/**/*.{ts,tsx}"],
    extends: [reactHooks.configs.flat["recommended-latest"]],
    rules: {
      // The build does not use the React Compiler, so TanStack Virtual is safe.
      "react-hooks/incompatible-library": "off",
      "no-restricted-globals": [
        "error",
        ...["fetch", "XMLHttpRequest", "EventSource", "WebSocket"].map(
          (name) => ({
            name,
            message: "Only the module data uses the network.",
          }),
        ),
      ],
    },
  },
  {
    files: ["src/data/**/*.ts"],
    rules: { "no-restricted-globals": "off" },
  },
  {
    // The layout is the same on each machine, so it does not ask the page.
    files: ["src/render/**/*.ts"],
    rules: {
      "no-restricted-globals": ["error", "document", "window", "navigator"],
    },
  },
  ...moduleRules,
  {
    // Constants that Vite fills in at build time.
    files: ["src/build-constants.d.ts"],
    rules: { "@typescript-eslint/naming-convention": "off" },
  },
  {
    files: ["src/schema/*.gen.ts"],
    rules: {
      "@typescript-eslint/naming-convention": "off",
      "@typescript-eslint/consistent-indexed-object-style": "off",
      "@typescript-eslint/no-duplicate-type-constituents": "off",
    },
  },
  {
    files: ["tool/**/*.mjs"],
    rules: { "no-console": "off", "no-undef": "off" },
  },
);

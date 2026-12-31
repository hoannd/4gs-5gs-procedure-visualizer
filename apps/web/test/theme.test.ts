import { readFileSync } from "node:fs";
import { join } from "node:path";

import { describe, expect, it } from "vitest";

const CSS = readFileSync(
  join(import.meta.dirname, "../src/ui/theme.css"),
  "utf8",
);

/** The tokens of a rule. `light-dark()` has one color for each theme. */
function readTokens(selector: string, theme: 0 | 1): Map<string, string> {
  const start = CSS.indexOf(`\n${selector} {`);
  const rule = CSS.slice(start, CSS.indexOf("}", start));
  return new Map(
    [...rule.matchAll(/--([\w-]+): (.+);/g)].map(
      ([, name = "", value = ""]) => [
        name,
        [...value.matchAll(/#[0-9a-f]{6}/g)].map(String).at(theme) ?? value,
      ],
    ),
  );
}

function getLuminance(color: string): number {
  const [red = 0, green = 0, blue = 0] = [1, 3, 5].map((index) => {
    const value = parseInt(color.slice(index, index + 2), 16) / 255;
    return value <= 0.04045 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * red + 0.7152 * green + 0.0722 * blue;
}

/** The ratio of WCAG 2.1, from 1 to 21. */
function getContrast(first: string, second: string): number {
  const [low = 0, high = 0] = [first, second]
    .map(getLuminance)
    .sort((a, b) => a - b);
  return (high + 0.05) / (low + 0.05);
}

const GROUNDS = ["background", "surface", "selected", "notice", "phase"];
/** Level AA: 4.5 for text, and 3 for a line or a symbol with a meaning. */
const LIMITS = [
  { limit: 4.5, names: ["text", "text-muted", "accent", "journey"] },
  {
    limit: 3,
    names: [
      "notice-border",
      "packet",
      "packet-unreadable",
      "no-packet",
      "neutral",
      "state-off",
      "state-connected",
      "state-idle",
      "state-inactive",
    ],
  },
];

describe("Contrast of the colors (SAD-PSIM-001, E.1.5)", () => {
  it.each([
    ["the light theme", ":root", 0],
    ["the dark theme", ":root", 1],
    ["the copy for paper", ".print-colors", 0],
  ] as const)("given %s, then it has level AA", (_name, selector, theme) => {
    const tokens = readTokens(selector, theme);
    const weak = LIMITS.flatMap(({ limit, names }) =>
      names.flatMap((name) =>
        GROUNDS.map((ground) => ({
          name,
          ground,
          ratio: getContrast(tokens.get(name) ?? "", tokens.get(ground) ?? ""),
        })).filter(({ ratio }) => !(ratio >= limit)),
      ),
    );

    expect(weak).toEqual([]);
  });

  it("then the copy for paper replaces each color", () => {
    expect([...readTokens(".print-colors", 0).keys()]).toEqual([
      ...readTokens(":root", 0).keys(),
    ]);
  });
});

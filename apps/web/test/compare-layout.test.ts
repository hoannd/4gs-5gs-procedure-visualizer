import { describe, expect, it } from "vitest";

import { layoutComparison, type StepPair } from "../src/render/compare";
import type { DiagramInput, DiagramLayout } from "../src/render/diagram";
import { listPairs, mergeScreens } from "../src/scenario/compare-view";
import { HANDOVER_BANDS, makeDiagramInput } from "./diagram-input";
import { readRealVariant } from "./real-content";

async function compare(id: string, changes: Partial<DiagramInput> = {}) {
  const left = mergeScreens(await readRealVariant(`4g/${id}`));
  const right = mergeScreens(await readRealVariant(`5g/${id}`));
  const pairs = listPairs(left, right);
  const layout = layoutComparison(
    makeDiagramInput(left, { bands: HANDOVER_BANDS, ...changes }),
    makeDiagramInput(right, { bands: HANDOVER_BANDS, ...changes }),
    pairs,
  );
  return { left, right, pairs, layout };
}

function getArea(layout: DiagramLayout, id: string) {
  const area = layout.steps.find((item) => item.step.id === id)?.area;
  if (!area) {
    throw new Error(`no step ${id}`);
  }
  return area;
}

function listShort(lines: StepPair[]) {
  return lines.map(({ left, right }) =>
    [left, right].map((id) => id.split("/").at(-1)).join(" "),
  );
}

describe("Common rows", () => {
  it("given 4a, then each step with a counterpart is in the row of it", async () => {
    const { left, right, pairs, layout } = await compare("4a");

    expect(pairs).toHaveLength(11);
    // Nothing is lost: each step that names a counterpart is in a pair.
    for (const screen of [left, right]) {
      const named = screen.steps.filter((step) => step.counterpart);
      expect(named).toHaveLength(pairs.length);
    }
    for (const pair of pairs) {
      expect(getArea(layout.left, pair.left).y).toBe(
        getArea(layout.right, pair.right).y,
      );
    }
    expect(layout.lines.every((line) => !line.isCrossing)).toBe(true);
  });

  it("given 4a, then the other side is empty in each row or has a step without a counterpart", async () => {
    const { pairs, layout } = await compare("4a");
    const sides = [
      [layout.left, layout.right, "left", "right"],
      [layout.right, layout.left, "right", "left"],
    ] as const;

    for (const [own, other, ownKey, otherKey] of sides) {
      const paired = new Set(pairs.map((pair) => pair[ownKey]));
      const alone = own.steps.filter(({ step }) => !paired.has(step.id));
      expect(alone.length).toBeGreaterThan(0);
      for (const { step, area } of alone) {
        const partners = pairs.filter((pair) => {
          const row = getArea(other, pair[otherKey]);
          return row.y < area.y + area.height && area.y < row.y + row.height;
        });
        expect(partners, `${step.id} is beside a pair`).toEqual([]);
      }
    }
  });

  it("given 3a, whose pairs cross, then one pair has a sloping line", async () => {
    const { pairs, layout } = await compare("3a");

    const crossing = layout.lines.filter((line) => line.isCrossing);
    expect(layout.lines).toHaveLength(pairs.length);
    expect(listShort(crossing)).toEqual(["s5 s6"]);
    expect(crossing[0]?.leftY).not.toBe(crossing[0]?.rightY);
    for (const line of layout.lines.filter((item) => !item.isCrossing)) {
      expect(line.leftY).toBe(line.rightY);
    }
  });

  it.each(["1a", "2a", "3a", "4a", "5a", "9a"])(
    "given %s, then no step overlaps, and the last bands start together",
    async (id) => {
      const { layout } = await compare(id);

      for (const { steps } of [layout.left, layout.right]) {
        for (const [index, { area }] of steps.entries()) {
          const next = steps[index + 1]?.area.y ?? Infinity;
          expect(area.y + area.height).toBeLessThanOrEqual(next);
        }
      }
      const [left, right] = [layout.left, layout.right].map(
        ({ bands }) => bands.at(-1)?.box.y,
      );
      expect(left).toBe(right);
    },
  );

  it("given a folded phase on one side, then the other pairs keep their rows", async () => {
    const { left } = await compare("4a");
    const [phase] = left.phases;
    if (!phase) {
      throw new Error("4g/4a has no phase");
    }

    const { layout, pairs } = await compare("4a", {
      collapsedPhases: new Set([phase.key]),
    });

    expect(layout.lines.length).toBeGreaterThan(0);
    expect(layout.lines.length).toBeLessThan(pairs.length);
    for (const line of layout.lines) {
      expect(line.leftY).toBe(line.rightY);
    }
  });
});

describe("A variant as one screen", () => {
  it("given 1a with several screens, then ids are unique and pairs exist", async () => {
    const { left, right, pairs } = await compare("1a");

    const ids = [...left.steps, ...right.steps].map((step) => step.id);
    expect(new Set(ids).size).toBe(ids.length);
    // Only 5g/1a names the pairs: 4g/1a belongs to 5g/1b too.
    expect(left.steps.some((step) => step.counterpart)).toBe(false);
    expect(pairs).toHaveLength(17);
    expect(left.phases[0]?.title.vi).toMatch(/: /);
  });

  it("given 1a, then nodes with one role have one order", async () => {
    const { left, right } = await compare("1a");

    expect(left.lifelines.map((item) => item.key)).toEqual([
      "ue",
      "enb",
      "mme",
      "sgw",
      "pgw",
      "hss",
      "pcrf",
    ]);
    expect(right.lifelines.map((item) => item.key)).toEqual([
      "ue",
      "gnb",
      "amf",
      "ausf",
      "udm",
      "pcf",
    ]);
  });
});

import { describe, expect, it } from "vitest";

import type { DiagramLayout } from "../src/render/diagram";
import { layoutDiagram } from "../src/render/layout-diagram";
import { cutLayout, splitIntoBlocks } from "../src/render/page-rows";
import { getLineHeight, TEXT_STYLES } from "../src/render/text";
import { HANDOVER_BANDS, makeDiagramInput } from "./diagram-input";
import { HANDOVER_SCREEN } from "./handover-screen";
import { STEP_KINDS_SCREEN } from "./step-kinds-screen";

const LAYOUTS: [string, DiagramLayout][] = [
  [
    "a handover with phases",
    layoutDiagram(makeDiagramInput(HANDOVER_SCREEN, { bands: HANDOVER_BANDS })),
  ],
  [
    "a handover with a hidden lifeline",
    layoutDiagram(
      makeDiagramInput(HANDOVER_SCREEN, { hiddenLifelines: new Set(["mme"]) }),
    ),
  ],
  [
    "a screen without phases",
    layoutDiagram(makeDiagramInput(STEP_KINDS_SCREEN)),
  ],
];

describe.each(LAYOUTS)("Rows for paper of %s", (_name, layout) => {
  const blocks = splitIntoBlocks(layout);
  const rows = blocks.flatMap((block) => block.rows);

  it("then the rows cover the whole body once", () => {
    let end = 0;
    for (const row of rows) {
      expect(row.top).toBe(end);
      expect(row.height).toBeGreaterThan(0);
      end += row.height;
    }
    expect(end).toBe(layout.bodyHeight);
  });

  it("then each step and each text is whole in one row", () => {
    const parts = rows.map((row) => ({ row, part: cutLayout(layout, row) }));
    expect(parts.flatMap(({ part }) => part.steps)).toEqual(layout.steps);
    expect(parts.flatMap(({ part }) => part.hidden)).toEqual(layout.hidden);
    const listTexts = (item: DiagramLayout) =>
      [...item.phases, ...item.bands, ...item.hidden, ...item.steps].flatMap(
        ({ texts }) => texts,
      );
    expect(parts.flatMap(({ part }) => listTexts(part))).toHaveLength(
      listTexts(layout).length,
    );
    for (const { row, part } of parts) {
      for (const text of listTexts(part)) {
        const top = text.y - TEXT_STYLES[text.role].size;
        expect(top).toBeGreaterThanOrEqual(row.top);
        expect(top + getLineHeight(text.role)).toBeLessThanOrEqual(
          row.top + row.height,
        );
      }
    }
  });

  it("then a phase is one block", () => {
    for (const { box, stepIds } of layout.phases) {
      const block = blocks.find(({ rows: [first] }) => first?.top === box.y);
      const steps = block?.rows.flatMap((row) => cutLayout(layout, row).steps);
      expect(steps?.map(({ step }) => step.id)).toEqual(
        layout.steps
          .map(({ step }) => step.id)
          .filter((id) => stepIds.includes(id)),
      );
    }
  });
});

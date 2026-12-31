import type { Box, DiagramLayout } from "./diagram";

/** A part of the body that stays whole on paper. */
export interface PageRow {
  top: number;
  height: number;
}

/** Rows that stay on one page if they fit: a phase, or one row outside. */
export interface PageBlock {
  key: string;
  rows: PageRow[];
}

/**
 * Cut the body for the pages of a printer (SAD-PSIM-001, E.3.8). A row ends
 * where the next step starts, so no cut goes through a step. The title of a
 * phase stays with its first step.
 */
export function splitIntoBlocks(layout: DiagramLayout): PageBlock[] {
  const { phases, steps, bands, bodyHeight } = layout;
  const titled = new Set(
    phases.map(
      (phase) =>
        steps.find((item) => phase.stepIds.includes(item.step.id))?.step,
    ),
  );
  const cuts = [
    0,
    ...phases.map((phase) => phase.box.y),
    ...steps
      .filter((item) => !titled.has(item.step))
      .map((item) => item.area.y),
    ...bands.filter((band) => band.key === "leave").map((band) => band.box.y),
  ].sort((a, b) => a - b);

  const blocks: PageBlock[] = [];
  let lastPhase: string | undefined;
  for (const [index, top] of cuts.entries()) {
    const row = { top, height: (cuts[index + 1] ?? bodyHeight) - top };
    const phase = phases.find(({ box }) => isInside(top, box))?.key;
    const last = blocks.at(-1);
    if (last && phase !== undefined && phase === lastPhase) {
      last.rows.push(row);
    } else {
      blocks.push({ key: String(top), rows: [row] });
    }
    lastPhase = phase;
  }
  return blocks;
}

/** The elements of the body that a row shows. They keep their places. */
export function cutLayout(layout: DiagramLayout, row: PageRow): DiagramLayout {
  const bottom = row.top + row.height;
  const touches = ({ box }: { box: Box }) =>
    box.y < bottom && box.y + box.height > row.top;
  const starts = (y: number) => y >= row.top && y < bottom;
  return {
    ...layout,
    // The background goes through all rows, and the title is only in one.
    phases: layout.phases
      .filter(touches)
      .map((phase) =>
        starts(phase.box.y) ? phase : { ...phase, texts: [], summary: null },
      ),
    bands: layout.bands.filter(touches),
    steps: layout.steps.filter(({ area }) => starts(area.y)),
    hidden: layout.hidden.filter(({ texts }) => starts(texts[0]?.y ?? NaN)),
  };
}

function isInside(y: number, box: Box): boolean {
  return y >= box.y && y < box.y + box.height;
}

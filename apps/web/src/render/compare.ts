import type { DiagramInput, DiagramLayout, StepLayout } from "./diagram";
import { layoutDiagram } from "./layout-diagram";

/** Two steps that do the same thing in two diagrams, by their ids. */
export interface StepPair {
  left: string;
  right: string;
}

/** The line between the two steps of a pair. The body has the origin. */
export interface PairLine extends StepPair {
  leftY: number;
  rightY: number;
  /** The steps do not share a row, because another pair is in the way. */
  isCrossing: boolean;
}

export interface ComparisonLayout {
  left: DiagramLayout;
  right: DiagramLayout;
  lines: PairLine[];
}

/** The line leaves a step near its top, where the number and the name are. */
const LINE_OFFSET = 14;

/**
 * Lay out two diagrams with common rows (SAD-PSIM-001, figure E3-3).
 *
 * The largest set of pairs that do not cross gets common rows. Between two
 * common rows, each side keeps its own order, and the shorter one is empty at
 * the end. A pair counts only when both diagrams show its step.
 */
export function layoutComparison(
  left: DiagramInput,
  right: DiagramInput,
  pairs: readonly StepPair[],
): ComparisonLayout {
  const first = { left: layoutDiagram(left), right: layoutDiagram(right) };
  const rows = findRows(first.left, first.right, pairs);
  const common = new Set(chooseCommonRows(rows));

  const leftGaps = new Map<string, number>();
  const rightGaps = new Map<string, number>();
  // Each gap moves everything below it, so one pass from the top is enough.
  let leftShift = 0;
  let rightShift = 0;
  /** Make the higher side as low as the other one. Return the two gaps. */
  const level = (leftY: number, rightY: number) => {
    const missing = rightY + rightShift - (leftY + leftShift);
    const gaps = {
      left: Math.max(missing, 0),
      right: Math.max(-missing, 0),
    };
    leftShift += gaps.left;
    rightShift += gaps.right;
    return gaps;
  };
  for (const row of rows) {
    if (common.has(row)) {
      const gaps = level(row.leftStep.area.y, row.rightStep.area.y);
      leftGaps.set(row.left, gaps.left);
      rightGaps.set(row.right, gaps.right);
    }
  }
  const leave = level(getLastBandTop(first.left), getLastBandTop(first.right));

  const layouts = {
    left: layoutDiagram({
      ...left,
      gaps: { steps: leftGaps, leave: leave.left },
    }),
    right: layoutDiagram({
      ...right,
      gaps: { steps: rightGaps, leave: leave.right },
    }),
  };
  return {
    ...layouts,
    lines: findRows(layouts.left, layouts.right, pairs).map(
      (row, index): PairLine => ({
        left: row.left,
        right: row.right,
        leftY: row.leftStep.area.y + LINE_OFFSET,
        rightY: row.rightStep.area.y + LINE_OFFSET,
        // The gaps do not change the steps, so the rows keep their order.
        isCrossing: !rows[index] || !common.has(rows[index]),
      }),
    ),
  };
}

interface Row extends StepPair {
  leftStep: StepLayout;
  rightStep: StepLayout;
  rightIndex: number;
}

/** The pairs that both diagrams show, from the top of the left one. */
function findRows(
  left: DiagramLayout,
  right: DiagramLayout,
  pairs: readonly StepPair[],
): Row[] {
  return left.steps.flatMap((leftStep) =>
    pairs
      .filter((pair) => pair.left === leftStep.step.id)
      .flatMap((pair) => {
        const rightIndex = right.steps.findIndex(
          (item) => item.step.id === pair.right,
        );
        const rightStep = right.steps[rightIndex];
        return rightStep ? [{ ...pair, leftStep, rightStep, rightIndex }] : [];
      }),
  );
}

/**
 * The longest list of rows that goes down on both sides. Of two lists with
 * the same length, the one that comes first on the left side wins.
 */
function chooseCommonRows(rows: readonly Row[]): Row[] {
  const best: Row[][] = [];
  for (const row of rows) {
    let before: Row[] = [];
    for (const list of best) {
      const last = list.at(-1);
      if (
        last &&
        last.left !== row.left &&
        last.rightIndex < row.rightIndex &&
        list.length > before.length
      ) {
        before = list;
      }
    }
    best.push([...before, row]);
  }
  return best.reduce(
    (longest, list) => (list.length > longest.length ? list : longest),
    [],
  );
}

function getLastBandTop({ bands, bodyHeight }: DiagramLayout): number {
  return bands.find((band) => band.key === "leave")?.box.y ?? bodyHeight;
}

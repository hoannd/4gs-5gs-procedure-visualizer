import type { Phase } from "../schema/built-content-1.gen";
import type {
  BandLayout,
  DiagramInput,
  DiagramLayout,
  HiddenSteps,
  PhaseLayout,
  StepLayout,
} from "./diagram";
import type { Grid } from "./grid";
import { layoutBand } from "./layout-band";
import { planStep } from "./plan-step";
import { listPhaseSteps, type Step } from "./step";
import { getLineHeight, placeLines, wrapText } from "./text";

const EDGE = 12;
const HIDDEN_PADDING = 4;
const PHASE_GAP = 10;
const PHASE_PADDING = 6;
/** The sign before the title of a phase, with the space after it. */
const MARKER_WIDTH = 16;
/** A symbol and a number of two digits. */
export const SUMMARY_SLOT = 34;
/** With a packet, with one that is not readable, and without a packet. */
const SUMMARY_WIDTH = 3 * SUMMARY_SLOT;
const SUMMARY_GAP = 12;
const SUMMARY_HEIGHT = 18;

/** One row for each step, with the frames of the phases (table E3-1). */
export function layoutBody(
  input: DiagramInput,
  grid: Grid,
): Pick<DiagramLayout, "phases" | "bands" | "steps" | "hidden" | "bodyHeight"> {
  const { screen, bands, texts, measureText, gaps } = input;
  const phases: PhaseLayout[] = [];
  const bandRows: BandLayout[] = [];
  const steps: StepLayout[] = [];
  const hidden: HiddenSteps[] = [];
  const phaseStarts = new Map(screen.phases.map((item) => [item.from, item]));
  const phaseEnds = new Set(screen.phases.map((item) => item.to));
  let y = PHASE_GAP;
  /** The steps without a row, by the column of the group that has them. */
  let hiddenSteps = new Map<number | null, Step[]>();

  /** Hidden steps that follow each other share one mark at each place. */
  const placeHiddenSteps = () => {
    for (const [owner, items] of hiddenSteps) {
      const [first] = items;
      if (!first) {
        continue;
      }
      y += HIDDEN_PADDING;
      const lines = wrapText(
        texts.describeHiddenSteps(items.length),
        "detail",
        owner === null ? grid.width - 2 * EDGE : grid.getBoxWidth(owner),
        measureText,
        true,
      ).flatMap((line) => {
        const x =
          owner === null
            ? EDGE
            : grid.getX(owner) - measureText(line, "detail") / 2;
        const placed = placeLines([line], "detail", x, y, measureText);
        y += getLineHeight("detail");
        return placed;
      });
      hidden.push({ stepId: first.id, texts: lines });
      y += HIDDEN_PADDING;
    }
    hiddenSteps = new Map();
  };

  const placeBand = (key: BandLayout["key"]) => {
    if (bands) {
      const band = layoutBand(key, bands[key], input, grid, y);
      bandRows.push(band);
      y += band.box.height;
    }
  };

  /** The title, and what a collapsed phase tells about its steps. */
  const placePhase = (phase: Phase): PhaseLayout => {
    const isCollapsed = input.collapsedPhases.has(phase.key);
    const top = y;
    const textX = EDGE + MARKER_WIDTH;
    const phaseSteps = listPhaseSteps(screen, phase);
    y += PHASE_PADDING;
    const title = placeLines(
      wrapText(
        texts.pickText(phase.title),
        "phase",
        grid.width - textX - EDGE,
        measureText,
        true,
      ),
      "phase",
      textX,
      y,
      measureText,
    );
    const marker = {
      x: EDGE + MARKER_WIDTH / 2 - 3,
      y: y + getLineHeight("phase") / 2,
    };
    y += title.length * getLineHeight("phase");
    let summary: PhaseLayout["summary"] = null;
    if (isCollapsed) {
      const count = placeLines(
        [texts.describePhaseSteps(phaseSteps.length)],
        "detail",
        textX,
        y,
        measureText,
      );
      title.push(...count);
      const countEnd = textX + (count[0]?.width ?? 0) + SUMMARY_GAP;
      const isWide = countEnd + SUMMARY_WIDTH <= grid.width - EDGE;
      if (!isWide) {
        y += getLineHeight("detail");
      }
      summary = {
        x: isWide ? countEnd : EDGE,
        y,
        width: SUMMARY_WIDTH,
        height: SUMMARY_HEIGHT,
      };
      y += SUMMARY_HEIGHT;
    }
    return {
      key: phase.key,
      isCollapsed,
      box: { x: 0, y: top, width: grid.width, height: 0 },
      titleArea: { x: 0, y: top, width: grid.width, height: y - top },
      marker,
      texts: title,
      stepIds: phaseSteps.map((step) => step.id),
      summary,
    };
  };

  placeBand("enter");
  let current: PhaseLayout | null = null;
  for (const step of screen.steps) {
    const phase = phaseStarts.get(step.id);
    const gap = gaps?.steps.get(step.id) ?? 0;
    if (phase) {
      placeHiddenSteps();
      y += PHASE_GAP + gap;
      current = placePhase(phase);
      phases.push(current);
    }

    if (!current?.isCollapsed) {
      const owner = grid.findOwner(step);
      const placeStep = owner === null ? planStep(step, input, grid) : null;
      if (placeStep) {
        placeHiddenSteps();
        // The title of a phase stays next to its first step.
        y += phase ? 0 : gap;
        const row = placeStep(y);
        steps.push(row.layout);
        y = row.bottom;
      } else {
        hiddenSteps.set(owner, [...(hiddenSteps.get(owner) ?? []), step]);
      }
    }

    if (current && phaseEnds.has(step.id)) {
      placeHiddenSteps();
      y += PHASE_PADDING;
      current.box.height = y - current.box.y;
      current = null;
    }
  }
  placeHiddenSteps();
  if (bands) {
    y += PHASE_GAP + (gaps?.leave ?? 0);
  }
  placeBand("leave");
  return { phases, bands: bandRows, steps, hidden, bodyHeight: y + PHASE_GAP };
}

import type {
  DiagramInput,
  DiagramLayout,
  HiddenSteps,
  PhaseLayout,
  StepLayout,
} from "./diagram";
import type { Grid } from "./grid";
import { planStep } from "./plan-step";
import type { Step } from "./step";
import { getLineHeight, placeLines, wrapText } from "./text";

const EDGE = 12;
const HIDDEN_PADDING = 4;
const PHASE_GAP = 10;
const PHASE_PADDING = 6;

/** One row for each step, with the frames of the phases (table E3-1). */
export function layoutBody(
  input: DiagramInput,
  grid: Grid,
): Pick<DiagramLayout, "phases" | "steps" | "hidden" | "bodyHeight"> {
  const { screen, texts, measureText } = input;
  const phases: PhaseLayout[] = [];
  const steps: StepLayout[] = [];
  const hidden: HiddenSteps[] = [];
  const phaseStarts = new Map(screen.phases.map((item) => [item.from, item]));
  const phaseEnds = new Set(screen.phases.map((item) => item.to));
  let y = PHASE_GAP;
  let hiddenSteps: Step[] = [];

  /** Hidden steps that follow each other share one mark. */
  const placeHiddenSteps = () => {
    const [first] = hiddenSteps;
    if (!first) {
      return;
    }
    const lines = placeLines(
      [texts.describeHiddenSteps(hiddenSteps.length)],
      "detail",
      EDGE,
      y + HIDDEN_PADDING,
      measureText,
    );
    hidden.push({ stepId: first.id, texts: lines });
    y += getLineHeight("detail") + 2 * HIDDEN_PADDING;
    hiddenSteps = [];
  };

  for (const step of screen.steps) {
    const phase = phaseStarts.get(step.id);
    if (phase) {
      placeHiddenSteps();
      y += PHASE_GAP;
      const lines = wrapText(
        texts.pickText(phase.title),
        "phase",
        grid.width - 2 * EDGE,
        measureText,
        true,
      );
      const top = y + PHASE_PADDING;
      phases.push({
        key: phase.key,
        box: { x: 0, y, width: grid.width, height: 0 },
        texts: placeLines(lines, "phase", EDGE, top, measureText),
      });
      y = top + lines.length * getLineHeight("phase");
    }

    const placeStep = planStep(step, input, grid);
    if (placeStep) {
      placeHiddenSteps();
      const row = placeStep(y);
      steps.push(row.layout);
      y = row.bottom;
    } else {
      hiddenSteps.push(step);
    }

    const current = phases.at(-1);
    if (current && phaseEnds.has(step.id)) {
      placeHiddenSteps();
      y += PHASE_PADDING;
      current.box.height = y - current.box.y;
    }
  }
  placeHiddenSteps();
  return { phases, steps, hidden, bodyHeight: y + PHASE_GAP };
}

import type {
  BuiltScreen,
  TimerStep,
  TunnelStep,
} from "../schema/built-content-1.gen";
import type { Step } from "./step";
import type { MeasureText, TextLine } from "./text";

/** Words that do not come from the screen itself, in the chosen language. */
export interface DiagramTexts {
  pickText: (text: Step["label"]) => string;
  optional: string;
  describeHiddenNode: (label: string) => string;
  describeHiddenSteps: (count: number) => string;
  timerEvents: Record<TimerStep["event"], string>;
  tunnelEvents: Record<TunnelStep["event"], string>;
}

export interface DiagramInput {
  screen: BuiltScreen;
  hiddenLifelines: ReadonlySet<string>;
  /** The node of the trace for each lifeline, from `bindings.json`. */
  roles: Readonly<Record<string, string>>;
  texts: DiagramTexts;
  measureText: MeasureText;
}

export interface Box {
  x: number;
  y: number;
  width: number;
  height: number;
}

export type StepShape =
  | {
      kind: "arrow";
      fromX: number;
      toX: number;
      y: number;
      /** Columns of intermediate nodes between the two ends. */
      stops: number[];
    }
  | { kind: "box"; box: Box }
  | { kind: "pill"; box: Box }
  | { kind: "note"; box: Box }
  | { kind: "timer"; x: number; y: number; event: TimerStep["event"] }
  | {
      kind: "tunnel";
      left: number;
      right: number;
      y: number;
      event: TunnelStep["event"];
      /** The end where the data waits. */
      blockedX: number | null;
    };

export interface StepLayout {
  step: Step;
  /** Everything that belongs to the step, for the pointer and the focus. */
  area: Box;
  shape: StepShape;
  texts: TextLine[];
  /** The center of the symbol of the state, and of the mark below it. */
  symbol: { x: number; y: number } | null;
  mark: { x: number; y: number } | null;
}

export interface HiddenSteps {
  /** The first of the steps that this mark stands for. */
  stepId: string;
  texts: TextLine[];
}

export interface LifelineLayout {
  key: string;
  x: number;
  box: Box;
  texts: TextLine[];
}

export interface GroupLayout {
  /** The first lifeline of the frame. */
  key: string;
  x: number;
  width: number;
  texts: TextLine[];
}

export interface PhaseLayout {
  key: string;
  box: Box;
  texts: TextLine[];
}

/**
 * The drawing in two parts. The header stays visible while the body scrolls,
 * so each part has its own origin.
 */
export interface DiagramLayout {
  width: number;
  headerHeight: number;
  bodyHeight: number;
  groups: GroupLayout[];
  lifelines: LifelineLayout[];
  phases: PhaseLayout[];
  steps: StepLayout[];
  hidden: HiddenSteps[];
}

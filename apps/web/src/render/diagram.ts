import type {
  BuiltScreen,
  DisplayedState,
  TimerStep,
  TunnelState,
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
  describePhaseSteps: (count: number) => string;
  timerEvents: Record<TimerStep["event"], string>;
  tunnelEvents: Record<TunnelStep["event"], string>;
}

/** A tunnel in a band. */
export interface BandTunnel {
  name: string;
  /** The name and the state in words. */
  label: string;
  state: TunnelState;
  /** The two lifelines, if a step of the variant names them. */
  between: readonly [string, string] | null;
}

/** The state of the UE and of the tunnels at one end of a screen (E.3.5). */
export interface Band {
  title: string;
  /** How `states.yaml` shows the state of the UE. */
  displayed: DisplayedState | null;
  /** The exact 3GPP values. */
  values: string;
  tunnels: BandTunnel[];
}

export interface DiagramInput {
  screen: BuiltScreen;
  hiddenLifelines: ReadonlySet<string>;
  /** Groups that are one column. A group of one lifeline stays as it is. */
  collapsedGroups: ReadonlySet<string>;
  collapsedPhases: ReadonlySet<string>;
  /** The bands at the top and at the bottom. */
  bands: { enter: Band; leave: Band } | null;
  /** The node of the trace for each lifeline, from `bindings.json`. */
  roles: Readonly<Record<string, string>>;
  texts: DiagramTexts;
  measureText: MeasureText;
  /** Empty space above some steps, by their id, and above the last band. */
  gaps?: { steps: ReadonlyMap<string, number>; leave: number };
}

export interface Box {
  x: number;
  y: number;
  width: number;
  height: number;
}

export interface Point {
  x: number;
  y: number;
}

export interface TunnelShape {
  kind: "tunnel";
  left: number;
  right: number;
  y: number;
  event: TunnelStep["event"];
  /** The end where the data waits. */
  blockedX: number | null;
}

export type StepShape =
  | {
      kind: "arrow";
      fromX: number;
      toX: number;
      y: number;
      /** Columns of intermediate nodes between the two ends. */
      stops: number[];
      /** The column that the message goes through without an end there. */
      passedX: number | null;
    }
  | { kind: "box"; box: Box }
  | { kind: "pill"; box: Box }
  | { kind: "note"; box: Box }
  | { kind: "timer"; x: number; y: number; event: TimerStep["event"] }
  | TunnelShape;

export interface StepLayout {
  step: Step;
  /** Everything that belongs to the step, for the pointer and the focus. */
  area: Box;
  shape: StepShape;
  texts: TextLine[];
  /** The center of the symbol of the state, and of the mark below it. */
  symbol: Point | null;
  mark: Point | null;
}

export interface HiddenSteps {
  /** The first of the steps that this mark stands for. */
  stepId: string;
  texts: TextLine[];
}

/** One column: a lifeline, or a collapsed group of lifelines. */
export interface LifelineLayout {
  key: string;
  /** The lifelines that the column stands for. */
  members: string[];
  x: number;
  box: Box;
  texts: TextLine[];
}

export interface GroupLayout {
  /** The first lifeline of the frame. */
  key: string;
  group: string;
  isCollapsed: boolean;
  /** The place of the sign that folds the group, if that is possible. */
  marker: Point | null;
  x: number;
  width: number;
  texts: TextLine[];
}

export interface PhaseLayout {
  key: string;
  isCollapsed: boolean;
  box: Box;
  /** The title and its sign. A click there folds the phase. */
  titleArea: Box;
  marker: Point;
  texts: TextLine[];
  stepIds: string[];
  /** Where a collapsed phase counts its steps by their state. */
  summary: Box | null;
}

export interface BandLayout {
  key: "enter" | "leave";
  box: Box;
  texts: TextLine[];
  displayed: DisplayedState | null;
  /** The center of the symbol of the UE. */
  symbol: Point | null;
  tunnels: TunnelShape[];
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
  bands: BandLayout[];
  steps: StepLayout[];
  hidden: HiddenSteps[];
}

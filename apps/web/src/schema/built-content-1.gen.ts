// Made from schemas/built-content-1.json by `npm run schema`. Do not edit.

export type HttpsPsimExampleSchemasBuiltContent1Json = unknown;
/**
 * Which message of a trace is the evidence of a step (table D1-4).
 */
export type StepMatch = StepMatch1 & StepMatch2;
export type StepMatch1 =
  | {
      msg_type: string;
    }
  | {
      /**
       * @minItems 2
       */
      any: [StepMatch, StepMatch, ...StepMatch[]];
    };
/**
 * When the variant is written. P1 is the main path of the story.
 */
export type Scope = "P1" | "P2" | "P3";
/**
 * State of a tunnel before and after a variant.
 */
export type TunnelState = "none" | "established" | "released" | "buffering";
/**
 * Shape of the UE symbol, so that color is not the only sign.
 */
export type StateShape =
  "dashed_outline" | "solid_wave" | "solid" | "half_wave";
/**
 * Place where a person opens a case.
 *
 * The UE is at the end of `path` after the case.
 */
export type Hotspot = Hotspot1 & Hotspot2;
export type Hotspot1 =
  | {
      at: string;
    }
  | {
      /**
       * @minItems 2
       */
      path: [string, string, ...string[]];
    };

/**
 * Box on one lifeline: what a node does or decides.
 */
export interface ActionStep {
  id: string;
  label: {
    vi: string;
    [k: string]: string;
  };
  text?: {
    vi: string;
    [k: string]: string;
  };
  spec_ref?: SpecReference;
  counterpart?: string;
  same_as?: string;
  kind: "action";
  at: string;
}
/**
 * Place in a stage 2 spec that describes a step (table D1-7).
 */
export interface SpecReference {
  doc: string;
  clause: string;
  step?: number | string;
  title?: string;
  release?: string;
}
/**
 * Lifeline with everything that the renderer needs to draw it.
 */
export interface BuiltLifeline {
  key: string;
  label: string;
  type: string;
  group: string;
  group_label: {
    vi: string;
    [k: string]: string;
  };
  collapsed: boolean;
}
/**
 * Screen whose references to `lifelines.yaml` are resolved.
 */
export interface BuiltScreen {
  key: string;
  title: {
    vi: string;
    [k: string]: string;
  };
  lifelines: BuiltLifeline[];
  phases: Phase[];
  steps: (
    MessageStep | ActionStep | TimerStep | StateStep | NoteStep | TunnelStep
  )[];
}
/**
 * Group of steps that follow each other.
 */
export interface Phase {
  key: string;
  title: {
    vi: string;
    [k: string]: string;
  };
  from: string;
  to: string;
}
/**
 * Arrow between two lifelines. Only this kind has evidence.
 */
export interface MessageStep {
  id: string;
  label: {
    vi: string;
    [k: string]: string;
  };
  text?: {
    vi: string;
    [k: string]: string;
  };
  spec_ref: SpecReference;
  counterpart?: string;
  same_as?: string;
  kind: "message";
  from: string;
  to: string;
  interface: string;
  through?: string;
  match?: StepMatch;
  spec?: string;
  key_ies?: KeyIE[];
  optional?: boolean;
  observable?: boolean;
}
export interface StepMatch2 {
  msg_type?: string;
  where?: {
    [k: string]: string;
  };
  /**
   * @minItems 2
   */
  any?: [StepMatch, StepMatch, ...StepMatch[]];
  multi?: boolean;
  via?: string[];
}
/**
 * IE that has a meaning at this step.
 */
export interface KeyIE {
  ie: string;
  expect?: string;
  why?: {
    vi: string;
    [k: string]: string;
  };
}
/**
 * Event of a timer on one lifeline.
 */
export interface TimerStep {
  id: string;
  label: {
    vi: string;
    [k: string]: string;
  };
  text?: {
    vi: string;
    [k: string]: string;
  };
  spec_ref?: SpecReference;
  counterpart?: string;
  same_as?: string;
  kind: "timer";
  at: string;
  timer: string;
  event: "start" | "stop" | "expire";
  carries_over?: boolean;
}
/**
 * Change of the state of the UE, shown on one lifeline.
 */
export interface StateStep {
  id: string;
  label: {
    vi: string;
    [k: string]: string;
  };
  text?: {
    vi: string;
    [k: string]: string;
  };
  spec_ref?: SpecReference;
  counterpart?: string;
  same_as?: string;
  kind: "state";
  at: string;
  set: UEState;
}
/**
 * Values of the state of a UE (table D1-6). One value or more.
 */
export interface UEState {
  emm?: "EMM-DEREGISTERED" | "EMM-REGISTERED";
  ecm?: "ECM-IDLE" | "ECM-CONNECTED";
  rm?: "RM-DEREGISTERED" | "RM-REGISTERED";
  cm?: "CM-IDLE" | "CM-CONNECTED";
  rrc?:
    | "RRC-IDLE"
    | "RRC-CONNECTED"
    | "RRC_IDLE"
    | "RRC_INACTIVE"
    | "RRC_CONNECTED";
}
/**
 * Note over one or more lifelines.
 */
export interface NoteStep {
  id: string;
  label: {
    vi: string;
    [k: string]: string;
  };
  text: {
    vi: string;
    [k: string]: string;
  };
  spec_ref?: SpecReference;
  counterpart?: string;
  same_as?: string;
  kind: "note";
  over: string[];
}
/**
 * Change of a tunnel between two lifelines.
 */
export interface TunnelStep {
  id: string;
  label: {
    vi: string;
    [k: string]: string;
  };
  text?: {
    vi: string;
    [k: string]: string;
  };
  spec_ref?: SpecReference;
  counterpart?: string;
  same_as?: string;
  kind: "tunnel";
  /**
   * @minItems 2
   * @maxItems 2
   */
  between: [string, string];
  name: string;
  event: "established" | "modified" | "released" | "buffering";
}
/**
 * The file `scenario/<content_rev>/<generation>/<id>.json`.
 */
export interface BuiltVariant {
  variant: string;
  title: {
    vi: string;
    [k: string]: string;
  };
  summary: {
    vi: string;
    [k: string]: string;
  };
  scope: Scope;
  /**
   * @minItems 1
   */
  spec_refs: [SpecReference, ...SpecReference[]];
  sources?: ContentSource[];
  signature?: string;
  counterpart?: string;
  before: UEState;
  after: UEState;
  tunnels?: TunnelStates;
  schema_version: 1;
  content_rev: string;
  screens: BuiltScreen[];
}
/**
 * Document other than a spec. Only its name is given (CR-04).
 */
export interface ContentSource {
  kind: string;
  ref: string;
}
/**
 * State of each tunnel before and after the variant.
 */
export interface TunnelStates {
  before?: {
    [k: string]: TunnelState;
  };
  after?: {
    [k: string]: TunnelState;
  };
}
/**
 * The file `current.json`. It is the last file of each publication.
 */
export interface CurrentPublication {
  schema_version: 1;
  content_rev: string;
  evidence_version: number;
  min_app_version: string;
}
/**
 * How the UE looks in one state.
 *
 * This interface was referenced via the `patternProperty` "^[a-z][a-z0-9_-]*$".
 */
export interface DisplayedState {
  label: {
    vi: string;
    [k: string]: string;
  };
  color: string;
  shape: StateShape;
  when: {
    [k: string]: UEState;
  };
}
/**
 * Size of the map in cells.
 */
export interface Grid {
  cols: number;
  rows: number;
}
export interface Hotspot2 {
  case: number;
  label: {
    vi: string;
    [k: string]: string;
  };
  at?: string;
  /**
   * @minItems 2
   */
  path?: [string, string, ...string[]];
  /**
   * @minItems 1
   */
  tai_list?: [string, ...string[]];
}
/**
 * Line of the index of the catalog.
 */
export interface IndexedSpecEntry {
  spec_key: string;
  name: string;
  path: string;
  reviewed: boolean;
}
/**
 * What the page of a case shows about a variant (table D2-5).
 */
export interface IndexedVariant {
  variant: string;
  path: string;
  title: {
    vi: string;
    [k: string]: string;
  };
  summary: {
    vi: string;
    [k: string]: string;
  };
  scope: Scope;
  counterpart?: string;
  before: UEState;
  after: UEState;
  states_between?: UEState[];
  screens: string[];
}
/**
 * One stage of the story. A case may occur more than once.
 */
export interface JourneyStage {
  case: number;
  variants?: {
    /**
     * @minItems 1
     */
    [k: string]: [string, ...string[]];
  };
  note?: {
    vi: string;
    [k: string]: string;
  };
}
/**
 * Rectangle on the map: left, top, right and bottom.
 */
export interface MapArea {
  key: string;
  label: {
    vi: string;
    [k: string]: string;
  };
  /**
   * @minItems 4
   * @maxItems 4
   */
  cells: [number, number, number, number];
  parent?: string;
  shared?: boolean;
}
/**
 * Horizontal line that joins many nodes, each by a vertical line.
 */
export interface MapBus {
  interface: string;
  row: number;
  /**
   * @minItems 2
   * @maxItems 2
   */
  cols: [number, number];
  /**
   * @minItems 2
   */
  nodes: [string, string, ...string[]];
}
/**
 * Line between two nodes.
 */
export interface MapLink {
  from: string;
  to: string;
  interface: string;
  /**
   * @minItems 1
   */
  via?: [[number, number], ...[number, number][]];
  /**
   * @minItems 1
   */
  only_for?: [string, ...string[]];
  hidden?: boolean;
}
/**
 * Node on the map, in the middle of its cell.
 */
export interface MapNode {
  key: string;
  lifeline: string;
  label: {
    vi: string;
    [k: string]: string;
  };
  /**
   * @minItems 2
   * @maxItems 2
   */
  at: [number, number];
  area?: string;
  hidden?: boolean;
}
/**
 * Place on a path that is not a node.
 */
export interface MapPoint {
  key: string;
  /**
   * @minItems 2
   * @maxItems 2
   */
  at: [number, number];
}
/**
 * The UE of the story.
 */
export interface MapUE {
  start: UEStart;
  /**
   * @minItems 1
   */
  tai_list: [string, ...string[]];
}
/**
 * Where the story starts.
 */
export interface UEStart {
  at: string;
  state: UEState;
}
/**
 * Variant that has no file yet. The page of its case names it.
 */
export interface PlannedVariant {
  variant: string;
  title: {
    vi: string;
    [k: string]: string;
  };
}
/**
 * The file `scenario/<content_rev>/index.json` (table B7-2).
 *
 * A part of the story is `null` until its file exists.
 */
export interface ScenarioIndex {
  schema_version: 1;
  content_rev: string;
  story: StoryFile | null;
  topologies: TopologyFile[];
  states: StatesFile | null;
  variants: IndexedVariant[];
}
/**
 * The file `story.yaml`.
 */
export interface StoryFile {
  /**
   * @minItems 1
   */
  cases: [StoryCase, ...StoryCase[]];
  /**
   * @minItems 1
   */
  journey: [JourneyStage, ...JourneyStage[]];
  exceptions?: StoryException[];
  branches?: StoryBranch[];
  planned?: PlannedVariant[];
}
/**
 * One case of the story.
 */
export interface StoryCase {
  no: number;
  title: {
    "4g": {
      vi: string;
      [k: string]: string;
    };
    "5g": {
      vi: string;
      [k: string]: string;
    };
    [k: string]: {
      vi: string;
      [k: string]: string;
    };
  };
  story: {
    vi: string;
    [k: string]: string;
  };
}
/**
 * Variant that leaves the graph of states, with the reason.
 */
export interface StoryException {
  variant: string;
  reason: {
    vi: string;
    [k: string]: string;
  };
}
/**
 * Variants that leave the main way of the story (D.2.5).
 */
export interface StoryBranch {
  state: string;
  title: {
    vi: string;
    [k: string]: string;
  };
  text: {
    vi: string;
    [k: string]: string;
  };
  /**
   * @minItems 1
   */
  variants: [string, ...string[]];
}
/**
 * The file `topology-4g.yaml` or `topology-5g.yaml`.
 *
 * This is the map of the story, not the Topology Map of a trace.
 */
export interface TopologyFile {
  generation: "4g" | "5g";
  grid: Grid;
  areas: MapArea[];
  /**
   * @minItems 1
   */
  nodes: [MapNode, ...MapNode[]];
  points?: MapPoint[];
  links: MapLink[];
  buses?: MapBus[];
  ue: MapUE;
  hotspots: Hotspot[];
}
/**
 * The file `states.yaml`.
 */
export interface StatesFile {
  states: {
    [k: string]: DisplayedState;
  };
}
/**
 * The file `spec/<content_rev>/index.json`.
 */
export interface SpecIndex {
  schema_version: 1;
  content_rev: string;
  entries: IndexedSpecEntry[];
}

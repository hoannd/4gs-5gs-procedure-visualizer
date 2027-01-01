import type { BuiltLifeline } from "../schema/built-content-1.gen";
import { computeSpaces, sumSpaces, type WidthNeed } from "./columns";
import type { DiagramInput } from "./diagram";
import { LABEL_PADDING, makeLabel, NUMBER_GAP, SYMBOL_WIDTH } from "./label";
import {
  describeUEState,
  getStepNumber,
  listStepLifelines,
  type Step,
} from "./step";

/** The usual width of a label. It grows until the label has two lines. */
const LABEL_WIDTH = 200;
const LABEL_WIDTH_STEP = 20;
const MAX_LABEL_LINES = 2;
const BOX_MARGIN = 6;
export const BOX_PADDING = 8;
/** From the lifeline to the text of a timer, past its clock. */
export const TIMER_TEXT_X = 17;
/** The space between a short arrow and the next lifeline. */
const STUB_GAP = 20;

/** An arrow or a tunnel: the spaces that it goes over, and its two ends. */
export interface Span {
  first: number;
  last: number;
  fromIndex: number | null;
  toIndex: number | null;
  /** The label of the end that is hidden. */
  hiddenLabel: string | null;
}

/** A lifeline, or a collapsed group of lifelines. */
export interface Column {
  key: string;
  members: BuiltLifeline[];
  isCollapsed: boolean;
}

/** The columns, with their places. */
export class Grid {
  readonly columns: Column[];
  readonly width: number;
  private readonly all: BuiltLifeline[];
  private readonly spaces: number[];

  constructor(input: DiagramInput) {
    this.all = input.screen.lifelines;
    this.columns = makeColumns(
      this.all.filter((item) => !input.hiddenLifelines.has(item.key)),
      input.collapsedGroups,
    );
    const needs: WidthNeed[] = [];
    for (const step of input.screen.steps) {
      const need = this.getWidthNeed(step, input);
      if (need) {
        needs.push(need);
      }
      needs.push(...this.listStateNeeds(step, input));
    }
    this.spaces = computeSpaces(this.columns.length, needs);
    this.width = sumSpaces(this.spaces, 0, this.columns.length);
  }

  getX(index: number): number {
    return sumSpaces(this.spaces, 0, index);
  }

  /** `null` when the lifeline is hidden. */
  findIndex(key: string): number | null {
    const index = this.columns.findIndex((column) =>
      column.members.some((item) => item.key === key),
    );
    return index < 0 ? null : index;
  }

  /** The visible columns of some lifelines, from left to right. */
  listIndexes(keys: readonly string[]): number[] {
    const indexes = keys
      .map((key) => this.findIndex(key))
      .filter((index) => index !== null);
    return [...new Set(indexes)].toSorted((left, right) => left - right);
  }

  /**
   * The collapsed group that has all visible lifelines of a step. The group
   * then counts the step and does not show it (table E3-2).
   */
  findOwner(step: Step): number | null {
    const keys = listStepLifelines(step);
    const [index, ...others] = this.listIndexes(keys);
    if (
      index === undefined ||
      others.length > 0 ||
      !this.columns[index]?.isCollapsed
    ) {
      return null;
    }
    // An arrow to a hidden lifeline leaves the group, so it stays visible.
    const hasHiddenEnd =
      (step.kind === "message" || step.kind === "tunnel") &&
      keys.some((key) => this.findIndex(key) === null);
    return hasHiddenEnd ? null : index;
  }

  /** Half the way to the next columns, or the whole margin. */
  getReach(index: number): { left: number; right: number } {
    const left = this.spaces[index] ?? 0;
    const right = this.spaces[index + 1] ?? 0;
    return {
      left: index === 0 ? left : left / 2,
      right: index === this.columns.length - 1 ? right : right / 2,
    };
  }

  /** The widest box whose middle is on the column. */
  getBoxWidth(index: number): number {
    const { left, right } = this.getReach(index);
    return 2 * (Math.min(left, right) - BOX_MARGIN);
  }

  /** `null` when both ends are hidden, or in one collapsed group. */
  findSpan(from: string, to: string): Span | null {
    const fromIndex = this.findIndex(from);
    const toIndex = this.findIndex(to);
    if (
      fromIndex !== null &&
      fromIndex === toIndex &&
      this.columns[fromIndex]?.isCollapsed
    ) {
      return null;
    }
    if (fromIndex !== null && toIndex !== null) {
      return {
        first: Math.min(fromIndex, toIndex) + 1,
        last: Math.max(fromIndex, toIndex),
        fromIndex,
        toIndex,
        hiddenLabel: null,
      };
    }
    const index = fromIndex ?? toIndex;
    if (index === null) {
      return null;
    }
    const [shownKey, hiddenKey] = fromIndex === null ? [to, from] : [from, to];
    const getOrder = (key: string) =>
      this.all.findIndex((item) => item.key === key);
    const space = getOrder(hiddenKey) < getOrder(shownKey) ? index : index + 1;
    return {
      first: space,
      last: space,
      fromIndex,
      toIndex,
      hiddenLabel:
        this.all.find((item) => item.key === hiddenKey)?.label ?? hiddenKey,
    };
  }

  /** The left and the right end of a span. A hidden end stops before it. */
  getSpanEnds(span: Span): { left: number; right: number } {
    const start = span.first === 0 ? 0 : this.getX(span.first - 1);
    const end =
      span.last === this.columns.length ? this.width : this.getX(span.last);
    if (span.hiddenLabel === null) {
      return { left: start, right: end };
    }
    const isLeftShown = (span.fromIndex ?? span.toIndex) === span.first - 1;
    return isLeftShown
      ? { left: start, right: end - STUB_GAP }
      : { left: start + STUB_GAP, right: end };
  }

  /**
   * The name of a state can break after a hyphen, but not inside a word. Its
   * box needs that room on both sides of the lifeline.
   */
  private listStateNeeds(step: Step, { measureText }: DiagramInput) {
    const index = step.kind === "state" ? this.findIndex(step.at) : null;
    if (
      step.kind !== "state" ||
      index === null ||
      this.findOwner(step) !== null
    ) {
      return [];
    }
    const parts = describeUEState(step.set).split(/\s+|(?<=-)/);
    const boxWidth =
      2 * BOX_PADDING +
      SYMBOL_WIDTH +
      measureText(getStepNumber(step), "number") +
      NUMBER_GAP +
      Math.max(...parts.map((part) => measureText(part, "box")));
    const reach = boxWidth / 2 + BOX_MARGIN;
    return [index, index + 1].map((space): WidthNeed => {
      const isMargin = space === 0 || space === this.columns.length;
      return {
        first: space,
        last: space,
        width: Math.ceil(isMargin ? reach : 2 * reach),
      };
    });
  }

  /**
   * Besides the names of states, only arrows, tunnels with a hidden end, and
   * the names of timers make a space wider.
   */
  private getWidthNeed(step: Step, input: DiagramInput): WidthNeed | null {
    if (step.kind === "timer") {
      const index = this.findIndex(step.at);
      if (index === null || this.findOwner(step) !== null) {
        return null;
      }
      const { measureText } = input;
      const words = step.timer.split(/\s+/);
      return {
        first: index + 1,
        last: index + 1,
        width:
          TIMER_TEXT_X +
          measureText(getStepNumber(step), "number") +
          NUMBER_GAP +
          Math.max(...words.map((word) => measureText(word, "box"))) +
          BOX_MARGIN,
      };
    }
    if (step.kind !== "message" && step.kind !== "tunnel") {
      return null;
    }
    const [from, to] =
      step.kind === "message" ? [step.from, step.to] : step.between;
    const span = this.findSpan(from, to);
    if (!span || (step.kind === "tunnel" && span.hiddenLabel === null)) {
      return null;
    }
    let maxWidth = LABEL_WIDTH;
    let label = makeLabel(step, span.hiddenLabel, maxWidth, input);
    while (label.lines.length > MAX_LABEL_LINES) {
      maxWidth += LABEL_WIDTH_STEP;
      label = makeLabel(step, span.hiddenLabel, maxWidth, input);
    }
    return {
      first: span.first,
      last: span.last,
      width:
        label.width +
        2 * LABEL_PADDING +
        (span.hiddenLabel === null ? 0 : STUB_GAP),
    };
  }
}

/** Lifelines of one group stand next to each other (E.3.2). */
function makeColumns(
  lifelines: readonly BuiltLifeline[],
  collapsedGroups: ReadonlySet<string>,
): Column[] {
  const columns: Column[] = [];
  for (const item of lifelines) {
    const current = columns.at(-1);
    if (
      current?.members[0]?.group === item.group &&
      collapsedGroups.has(item.group)
    ) {
      current.members.push(item);
      current.key = `group-${item.group}`;
      current.isCollapsed = true;
    } else {
      columns.push({ key: item.key, members: [item], isCollapsed: false });
    }
  }
  return columns;
}

import type { BuiltLifeline } from "../schema/built-content-1.gen";
import { computeSpaces, sumSpaces, type WidthNeed } from "./columns";
import type { DiagramInput } from "./diagram";
import { LABEL_PADDING, makeLabel } from "./label";
import type { Step } from "./step";

/** The usual width of a label. It grows until the label has two lines. */
const LABEL_WIDTH = 200;
const LABEL_WIDTH_STEP = 20;
const MAX_LABEL_LINES = 2;
const BOX_MARGIN = 6;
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

/** The columns, with their places. */
export class Grid {
  readonly lifelines: BuiltLifeline[];
  readonly width: number;
  private readonly all: BuiltLifeline[];
  private readonly spaces: number[];

  constructor(input: DiagramInput) {
    this.all = input.screen.lifelines;
    this.lifelines = this.all.filter(
      (item) => !input.hiddenLifelines.has(item.key),
    );
    const needs: WidthNeed[] = [];
    for (const step of input.screen.steps) {
      const need = this.getWidthNeed(step, input);
      if (need) {
        needs.push(need);
      }
    }
    this.spaces = computeSpaces(this.lifelines.length, needs);
    this.width = sumSpaces(this.spaces, 0, this.lifelines.length);
  }

  getX(index: number): number {
    return sumSpaces(this.spaces, 0, index);
  }

  /** `null` when the lifeline is hidden. */
  findIndex(key: string): number | null {
    const index = this.lifelines.findIndex((item) => item.key === key);
    return index < 0 ? null : index;
  }

  /** Half the way to the next columns, or the whole margin. */
  getReach(index: number): { left: number; right: number } {
    const left = this.spaces[index] ?? 0;
    const right = this.spaces[index + 1] ?? 0;
    return {
      left: index === 0 ? left : left / 2,
      right: index === this.lifelines.length - 1 ? right : right / 2,
    };
  }

  /** The widest box whose middle is on the column. */
  getBoxWidth(index: number): number {
    const { left, right } = this.getReach(index);
    return 2 * (Math.min(left, right) - BOX_MARGIN);
  }

  /** `null` when both ends are hidden (table E3-2). */
  findSpan(from: string, to: string): Span | null {
    const fromIndex = this.findIndex(from);
    const toIndex = this.findIndex(to);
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
      span.last === this.lifelines.length ? this.width : this.getX(span.last);
    if (span.hiddenLabel === null) {
      return { left: start, right: end };
    }
    const isLeftShown = (span.fromIndex ?? span.toIndex) === span.first - 1;
    return isLeftShown
      ? { left: start, right: end - STUB_GAP }
      : { left: start + STUB_GAP, right: end };
  }

  /** Only arrows, and tunnels with a hidden end, make a space wider. */
  private getWidthNeed(step: Step, input: DiagramInput): WidthNeed | null {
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

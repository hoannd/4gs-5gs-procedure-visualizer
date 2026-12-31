import type {
  ActionStep,
  MessageStep,
  NoteStep,
  StateStep,
  TimerStep,
  TunnelStep,
} from "../schema/built-content-1.gen";
import type { Box, DiagramInput, StepLayout, StepShape } from "./diagram";
import { type Grid, TIMER_TEXT_X } from "./grid";
import {
  composeLabel,
  getLinesHeight,
  LABEL_PADDING,
  makeLabel,
  placeLabel,
  SYMBOL_WIDTH,
} from "./label";
import { getStepNumber, type Step } from "./step";
import { getLineHeight, placeLines, type TextLine } from "./text";

const ROW_PADDING = 8;
const BOX_PADDING = 8;
const AREA_PADDING = 4;
const LINE_GAP = 6;
export const TUNNEL_HEIGHT = 12;
const TIMER_RADIUS = 9;

/** Places the row of a step below `top`. */
type PlaceStep = (top: number) => { layout: StepLayout; bottom: number };

/** Choose how a step looks. `null` when none of its lifelines is visible. */
export function planStep(
  step: Step,
  input: DiagramInput,
  grid: Grid,
): PlaceStep | null {
  switch (step.kind) {
    case "message":
    case "tunnel":
      return planSpan(step, input, grid);
    case "action":
    case "state":
      return planBox(step, [step.at], input, grid);
    case "note":
      return planBox(step, step.over, input, grid);
    case "timer":
      return planTimer(step, input, grid);
  }
}

/** The label is above the line, and the detail is below it. */
function planSpan(
  step: MessageStep | TunnelStep,
  input: DiagramInput,
  grid: Grid,
): PlaceStep | null {
  const { measureText } = input;
  const [from, to] =
    step.kind === "message" ? [step.from, step.to] : step.between;
  const span = grid.findSpan(from, to);
  if (!span) {
    return null;
  }
  const ends = grid.getSpanEnds(span);
  const maxWidth = ends.right - ends.left - 2 * LABEL_PADDING;
  const label = makeLabel(step, span.hiddenLabel, maxWidth, input);
  const textX = (ends.left + ends.right - label.width) / 2;
  const isFromLeft =
    span.toIndex === null
      ? span.fromIndex === span.first - 1
      : span.toIndex !== span.first - 1;
  const [fromX, toX] = isFromLeft
    ? [ends.left, ends.right]
    : [ends.right, ends.left];
  const thickness = step.kind === "tunnel" ? TUNNEL_HEIGHT : 0;
  /** The places of the lifelines that are between the two ends. */
  const listPlaces = (keys: readonly string[]) =>
    grid
      .listIndexes(keys)
      .map((index) => grid.getX(index))
      .filter((x) => x > ends.left && x < ends.right);

  return (top) => {
    const textTop = top + ROW_PADDING;
    const lineY =
      textTop + getLinesHeight(label) + LINE_GAP + Math.ceil(thickness / 2);
    const detailTop = lineY + Math.ceil(thickness / 2) + LINE_GAP - 2;
    const bottom = detailTop + getLineHeight("detail") + ROW_PADDING;
    const shape: StepShape =
      step.kind === "message"
        ? {
            kind: "arrow",
            fromX,
            toX,
            y: lineY,
            stops: listPlaces(step.match?.via ?? []),
            passedX:
              listPlaces(step.through === undefined ? [] : [step.through])[0] ??
              null,
          }
        : {
            kind: "tunnel",
            left: ends.left,
            right: ends.right,
            y: lineY,
            event: step.event,
            blockedX: step.event === "buffering" ? toX : null,
          };
    const symbolX = textX + SYMBOL_WIDTH / 2 - 2;
    const isMessage = step.kind === "message";
    return {
      layout: {
        step,
        area: makeArea(ends.left, ends.right, top, bottom),
        shape,
        texts: [
          ...placeLabel(label, textX, textTop, measureText),
          ...placeLines(
            [label.detail],
            "detail",
            textX + label.indent,
            detailTop,
            measureText,
          ),
        ],
        symbol: isMessage
          ? { x: symbolX, y: textTop + getLineHeight("message") / 2 }
          : null,
        mark: isMessage
          ? { x: symbolX, y: detailTop + getLineHeight("detail") / 2 }
          : null,
      },
      bottom,
    };
  };
}

/** A box takes the width that the columns already have. */
function planBox(
  step: ActionStep | StateStep | NoteStep,
  lifelines: readonly string[],
  { texts, measureText }: DiagramInput,
  grid: Grid,
): PlaceStep | null {
  const indexes = grid.listIndexes(lifelines);
  const [first] = indexes;
  const last = indexes.at(-1);
  if (first === undefined || last === undefined) {
    return null;
  }
  const left = grid.getX(first) - grid.getBoxWidth(first) / 2;
  const right = grid.getX(last) + grid.getBoxWidth(last) / 2;
  const label = composeLabel(
    {
      number: step.kind === "note" ? null : getStepNumber(step),
      text:
        step.kind === "state"
          ? Object.values(step.set).join(", ")
          : texts.pickText(step.kind === "note" ? step.text : step.label),
      role: "box",
      hasSymbol: step.kind === "state",
      maxWidth: right - left - 2 * BOX_PADDING,
      canCutWords: true,
    },
    measureText,
  );
  // A note covers its lifelines. The other boxes are as wide as their text.
  const width = first === last ? label.width + 2 * BOX_PADDING : right - left;
  const x = (left + right - width) / 2;
  const textX = (left + right - label.width) / 2;

  return (top) => {
    const box: Box = {
      x,
      y: top + ROW_PADDING,
      width,
      height: getLinesHeight(label) + 2 * BOX_PADDING,
    };
    const textTop = box.y + BOX_PADDING;
    const bottom = box.y + box.height + ROW_PADDING;
    return {
      layout: {
        step,
        area: makeArea(x, x + width, top, bottom),
        shape: { kind: BOX_KINDS[step.kind], box },
        texts: placeLabel(label, textX, textTop, measureText),
        symbol: label.hasSymbol
          ? {
              x: textX + SYMBOL_WIDTH / 2 - 2,
              y: textTop + getLineHeight("box") / 2,
            }
          : null,
        mark: null,
      },
      bottom,
    };
  };
}

const BOX_KINDS = { action: "box", state: "pill", note: "note" } as const;

/** A clock on the lifeline, with the name of the timer on its right. */
function planTimer(
  step: TimerStep,
  { texts, measureText }: DiagramInput,
  grid: Grid,
): PlaceStep | null {
  const index = grid.findIndex(step.at);
  if (index === null) {
    return null;
  }
  const x = grid.getX(index);
  const textX = x + TIMER_TEXT_X;
  const label = composeLabel(
    {
      number: getStepNumber(step),
      text: step.timer,
      role: "box",
      detail: texts.timerEvents[step.event],
      hasSymbol: false,
      maxWidth: x + grid.getReach(index).right - textX,
      // The grid has room for the longest word.
      canCutWords: false,
    },
    measureText,
  );

  return (top) => {
    const textTop = top + ROW_PADDING;
    const detailTop = textTop + getLinesHeight(label);
    const bottom = detailTop + getLineHeight("detail") + ROW_PADDING;
    const lines: TextLine[] = [
      ...placeLabel(label, textX, textTop, measureText),
      ...placeLines(
        [label.detail],
        "detail",
        textX + label.indent,
        detailTop,
        measureText,
      ),
    ];
    return {
      layout: {
        step,
        area: makeArea(x - TIMER_RADIUS, textX + label.width, top, bottom),
        shape: { kind: "timer", x, y: (top + bottom) / 2, event: step.event },
        texts: lines,
        symbol: null,
        mark: null,
      },
      bottom,
    };
  };
}

function makeArea(
  left: number,
  right: number,
  top: number,
  bottom: number,
): Box {
  return {
    x: left - AREA_PADDING,
    y: top + 1,
    width: right - left + 2 * AREA_PADDING,
    height: bottom - top - 2,
  };
}

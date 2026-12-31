import type { MessageStep, TunnelStep } from "../schema/built-content-1.gen";
import type { DiagramInput } from "./diagram";
import { getStepNumber } from "./step";
import {
  getLineHeight,
  type MeasureText,
  placeLines,
  type TextLine,
  type TextRole,
  wrapText,
} from "./text";

/** The space between a label and the two ends of its arrow. */
export const LABEL_PADDING = 12;
export const SYMBOL_WIDTH = 20;
export const NUMBER_GAP = 6;

/** The text of a step: its number, its lines, and a small line below. */
export interface Label {
  number: string | null;
  lines: string[];
  role: TextRole;
  detail: string;
  /** Where the lines start, after the symbol and the number. */
  indent: number;
  hasSymbol: boolean;
  width: number;
}

interface LabelParts {
  number: string | null;
  text: string;
  role: TextRole;
  detail?: string;
  hasSymbol: boolean;
  maxWidth: number;
  canCutWords: boolean;
}

export function composeLabel(
  parts: LabelParts,
  measureText: MeasureText,
): Label {
  const { number, role, detail = "", hasSymbol } = parts;
  const indent =
    (hasSymbol ? SYMBOL_WIDTH : 0) +
    (number === null ? 0 : measureText(number, "number") + NUMBER_GAP);
  const lines = wrapText(
    parts.text,
    role,
    parts.maxWidth - indent,
    measureText,
    parts.canCutWords,
  );
  const widths = lines.map((line) => measureText(line, role));
  if (detail) {
    widths.push(measureText(detail, "detail"));
  }
  return {
    number,
    lines,
    role,
    detail,
    indent,
    hasSymbol,
    width: indent + Math.max(0, ...widths),
  };
}

export function makeLabel(
  step: MessageStep | TunnelStep,
  hiddenLabel: string | null,
  maxWidth: number,
  { texts, measureText }: DiagramInput,
): Label {
  const details =
    step.kind === "message"
      ? [step.interface, ...(step.optional ? [texts.optional] : [])]
      : [texts.tunnelEvents[step.event]];
  if (hiddenLabel !== null) {
    details.push(texts.describeHiddenNode(hiddenLabel));
  }
  return composeLabel(
    {
      number: getStepNumber(step),
      text: texts.pickText(step.label),
      role: step.kind === "message" ? "message" : "box",
      detail: details.join(" · "),
      hasSymbol: step.kind === "message",
      maxWidth,
      canCutWords: false,
    },
    measureText,
  );
}

export function getLinesHeight(label: Label): number {
  return label.lines.length * getLineHeight(label.role);
}

/** Place the number and the lines, without the detail. */
export function placeLabel(
  label: Label,
  x: number,
  top: number,
  measureText: MeasureText,
): TextLine[] {
  const texts = placeLines(
    label.lines,
    label.role,
    x + label.indent,
    top,
    measureText,
  );
  if (label.number !== null) {
    const left = x + (label.hasSymbol ? SYMBOL_WIDTH : 0);
    texts.unshift(
      ...placeLines([label.number], "number", left, top, measureText),
    );
  }
  return texts;
}

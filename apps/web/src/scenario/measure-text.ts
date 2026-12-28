import {
  estimateTextWidth,
  type MeasureText,
  TEXT_STYLES,
} from "../render/text";

/** The style sheet of the page uses the same family. */
const FONT_FAMILY = "system-ui, sans-serif";

/** Measure with the font of the page, so that labels fit their arrows. */
export function createTextMeasure(): MeasureText {
  const context = document.createElement("canvas").getContext("2d");
  if (!context) {
    return estimateTextWidth;
  }
  return (text, role) => {
    const { size, weight } = TEXT_STYLES[role];
    context.font = `${String(weight)} ${String(size)}px ${FONT_FAMILY}`;
    return Math.ceil(context.measureText(text).width);
  };
}

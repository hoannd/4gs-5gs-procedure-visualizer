/** Sizes are in pixels. The drawing uses the same values as the layout. */
export const TEXT_STYLES = {
  group: { size: 12, weight: 400 },
  lifeline: { size: 14, weight: 700 },
  node: { size: 12, weight: 400 },
  phase: { size: 13, weight: 600 },
  number: { size: 13, weight: 700 },
  message: { size: 13, weight: 600 },
  box: { size: 13, weight: 400 },
  detail: { size: 12, weight: 400 },
} as const satisfies Record<string, { size: number; weight: number }>;

export type TextRole = keyof typeof TEXT_STYLES;

/** The layout does not know the font. Its caller tells the width (E.3.1). */
export type MeasureText = (text: string, role: TextRole) => number;

/** One line of text. `y` is the baseline and `x` is the left end. */
export interface TextLine {
  text: string;
  role: TextRole;
  x: number;
  y: number;
  width: number;
}

export function getLineHeight(role: TextRole): number {
  return Math.round(TEXT_STYLES[role].size * 1.4);
}

/**
 * Break text into lines at spaces. A word that is longer than a line stays
 * whole, or is cut into pieces if `canCutWords` is set. A cut comes after a
 * sign such as the one in `CM-CONNECTED`, if there is one.
 */
export function wrapText(
  text: string,
  role: TextRole,
  maxWidth: number,
  measureText: MeasureText,
  canCutWords: boolean,
): string[] {
  const fits = (line: string) => measureText(line, role) <= maxWidth;
  const lines: string[] = [];
  let line = "";
  for (const word of text.split(/\s+/).filter(Boolean)) {
    const longer = line ? `${line} ${word}` : word;
    if (fits(longer)) {
      line = longer;
      continue;
    }
    if (line) {
      lines.push(line);
    }
    line = word;
    while (canCutWords && !fits(line) && line.length > 1) {
      let end = line.length - 1;
      while (end > 1 && !fits(line.slice(0, end))) {
        end -= 1;
      }
      end = findSignEnd(line, end) ?? end;
      lines.push(line.slice(0, end));
      line = line.slice(end);
    }
  }
  if (line) {
    lines.push(line);
  }
  return lines;
}

/** The place after the last sign that joins two parts of a name. */
function findSignEnd(word: string, limit: number): number | null {
  const [start] = /^.+[-_/]/.exec(word.slice(0, limit)) ?? [];
  return start?.length ?? null;
}

/** Put lines below each other, from the top of the first line. */
export function placeLines(
  lines: string[],
  role: TextRole,
  x: number,
  top: number,
  measureText: MeasureText,
): TextLine[] {
  const lineHeight = getLineHeight(role);
  return lines.map((text, index) => ({
    text,
    role,
    x,
    y: top + index * lineHeight + TEXT_STYLES[role].size,
    width: measureText(text, role),
  }));
}

const NARROW = new Set("ijl.,:;'|!()[] ftrI-");
const WIDE = new Set("mwMW@%→↔");

/**
 * The width of text from a fixed table, a little wider than most fonts. The
 * tests use it, so that they give the same layout on each machine.
 */
export function estimateTextWidth(text: string, role: TextRole): number {
  let width = 0;
  for (const letter of text.normalize("NFD").replace(/\p{M}/gu, "")) {
    if (NARROW.has(letter)) {
      width += 0.36;
    } else if (WIDE.has(letter)) {
      width += 0.9;
    } else {
      width += /\p{Lu}/u.test(letter) ? 0.7 : 0.59;
    }
  }
  const { size, weight } = TEXT_STYLES[role];
  return Math.ceil(width * size * (weight >= 600 ? 1.06 : 1));
}

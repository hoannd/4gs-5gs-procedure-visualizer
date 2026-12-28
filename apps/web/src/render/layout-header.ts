import type { BuiltLifeline } from "../schema/built-content-1.gen";
import type {
  DiagramInput,
  DiagramLayout,
  GroupLayout,
  LifelineLayout,
} from "./diagram";
import type { Grid } from "./grid";
import {
  getLineHeight,
  placeLines,
  type TextLine,
  type TextRole,
  wrapText,
} from "./text";

const FRAME_MARGIN = 5;
const PADDING = 6;

/** The names of the lifelines and of their groups (E.3.2). */
export function layoutHeader(
  { roles, texts, measureText }: DiagramInput,
  grid: Grid,
): Pick<DiagramLayout, "groups" | "lifelines" | "headerHeight"> {
  /** Lines around the middle `x`, and the place where they end. */
  const placeCentered = (
    text: string,
    role: TextRole,
    x: number,
    top: number,
    maxWidth: number,
  ): { lines: TextLine[]; bottom: number } => {
    const lines = wrapText(text, role, maxWidth, measureText, true);
    return {
      lines: lines.flatMap((line, index) =>
        placeLines(
          [line],
          role,
          x - measureText(line, role) / 2,
          top + index * getLineHeight(role),
          measureText,
        ),
      ),
      bottom: top + lines.length * getLineHeight(role),
    };
  };

  const groups: GroupLayout[] = [];
  let groupBottom = PADDING;
  for (const { first, last, label, key } of listGroups(grid)) {
    const x = grid.getX(first) - grid.getReach(first).left + FRAME_MARGIN;
    const right = grid.getX(last) + grid.getReach(last).right - FRAME_MARGIN;
    const width = right - x;
    const { lines, bottom } = placeCentered(
      texts.pickText(label),
      "group",
      x + width / 2,
      PADDING,
      width - 2 * PADDING,
    );
    groups.push({ key, x, width, texts: lines });
    groupBottom = Math.max(groupBottom, bottom);
  }

  const top = groupBottom + PADDING;
  const lifelines: LifelineLayout[] = grid.lifelines.map((item, index) => {
    const x = grid.getX(index);
    const maxWidth = grid.getBoxWidth(index) - 2 * PADDING;
    const name = placeCentered(
      item.label,
      "lifeline",
      x,
      top + PADDING,
      maxWidth,
    );
    const node = roles[item.key];
    const nodeName = node
      ? placeCentered(node, "node", x, name.bottom, maxWidth)
      : { lines: [], bottom: name.bottom };
    const lines = [...name.lines, ...nodeName.lines];
    const width =
      Math.max(48, ...lines.map((line) => line.width)) + 2 * PADDING;
    return {
      key: item.key,
      x,
      box: {
        x: x - width / 2,
        y: top,
        width,
        height: nodeName.bottom + PADDING - top,
      },
      texts: lines,
    };
  });
  // All boxes end at the same height, so the lines start together.
  const height = Math.max(0, ...lifelines.map((item) => item.box.height));
  for (const item of lifelines) {
    item.box.height = height;
  }
  return { groups, lifelines, headerHeight: top + height + 1 };
}

interface Group {
  group: string;
  /** The first lifeline. */
  key: string;
  label: BuiltLifeline["group_label"];
  first: number;
  last: number;
}

/** Lifelines of one group that stand next to each other. */
function listGroups({ lifelines }: Grid): Group[] {
  const groups: Group[] = [];
  for (const [index, item] of lifelines.entries()) {
    const current = groups.at(-1);
    if (current?.group === item.group) {
      current.last = index;
    } else {
      groups.push({
        group: item.group,
        key: item.key,
        label: item.group_label,
        first: index,
        last: index,
      });
    }
  }
  return groups;
}

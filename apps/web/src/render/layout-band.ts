import type {
  Band,
  BandLayout,
  BandTunnel,
  DiagramInput,
  TunnelShape,
} from "./diagram";
import type { Grid } from "./grid";
import { LABEL_PADDING, SYMBOL_WIDTH } from "./label";
import { TUNNEL_HEIGHT } from "./plan-step";
import {
  getLineHeight,
  placeLines,
  type TextLine,
  type TextRole,
  wrapText,
} from "./text";

const EDGE = 12;
const PADDING = 6;
const LINE_GAP = 4;

/** The state of the UE and of the tunnels, in one row (E.3.5). */
export function layoutBand(
  key: BandLayout["key"],
  band: Band,
  { texts, measureText }: DiagramInput,
  grid: Grid,
  top: number,
): BandLayout {
  const lines: TextLine[] = [];
  const tunnels: TunnelShape[] = [];
  let y = top + PADDING;
  const addText = (text: string, role: TextRole, x: number, width: number) => {
    const wrapped = wrapText(text, role, width, measureText, true);
    lines.push(...placeLines(wrapped, role, x, y, measureText));
    y += wrapped.length * getLineHeight(role);
  };

  addText(band.title, "phase", EDGE, grid.width - 2 * EDGE);
  y += LINE_GAP;
  const { displayed } = band;
  const symbol = displayed && {
    x: EDGE + SYMBOL_WIDTH / 2 - 2,
    y: y + getLineHeight("message") / 2,
  };
  const stateX = displayed ? EDGE + SYMBOL_WIDTH : EDGE;
  const stateWidth = grid.width - stateX - EDGE;
  if (displayed) {
    addText(texts.pickText(displayed.label), "message", stateX, stateWidth);
  }
  addText(band.values, "detail", stateX, stateWidth);

  for (const tunnel of band.tunnels) {
    y += LINE_GAP;
    const ends = findEnds(tunnel, grid);
    if (!ends) {
      addText(tunnel.label, "detail", EDGE, grid.width - 2 * EDGE);
      continue;
    }
    const { left, right } = ends.shape;
    addText(
      tunnel.label,
      "detail",
      left + LABEL_PADDING,
      right - left - 2 * LABEL_PADDING,
    );
    y += LINE_GAP + TUNNEL_HEIGHT / 2;
    tunnels.push({ ...ends.shape, y });
    y += TUNNEL_HEIGHT / 2 + LINE_GAP;
  }
  return {
    key,
    box: { x: 0, y: top, width: grid.width, height: y + PADDING - top },
    texts: lines,
    displayed,
    symbol,
    tunnels,
  };
}

/** `null` when there is no line to draw between two visible columns. */
function findEnds(
  { state, between }: BandTunnel,
  grid: Grid,
): { shape: Omit<TunnelShape, "y"> } | null {
  if (state === "none" || !between) {
    return null;
  }
  const [from, to] = between.map((key) => grid.findIndex(key));
  if (from == null || to == null || from === to) {
    return null;
  }
  const [fromX, toX] = [grid.getX(from), grid.getX(to)];
  return {
    shape: {
      kind: "tunnel",
      left: Math.min(fromX, toX),
      right: Math.max(fromX, toX),
      event: state,
      blockedX: state === "buffering" ? toX : null,
    },
  };
}

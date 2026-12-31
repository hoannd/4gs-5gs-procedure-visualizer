import type { MessageDetail } from "../schema/message-detail-1.gen";
import { decodeBytes, formatByte } from "./hex-bytes";
import { type ByteRange, getByteRange, type TreeItem } from "./ie-tree";

const INDENT = "  ";

/** A node and all nodes in it, one on each line. */
export function writeBranch(item: TreeItem, depth = 0): string {
  return [
    INDENT.repeat(depth) + item.node.label,
    ...item.children.map((child) => writeBranch(child, depth + 1)),
  ].join("\n");
}

/** Bytes as `0a 1b`. A long range ends with an ellipsis after `limit`. */
export function writeBytes(
  detail: MessageDetail,
  range: ByteRange,
  limit = Infinity,
): string {
  const source = detail.sources.find((item) => item.id === range.source);
  const bytes = decodeBytes(source?.bytes ?? "").subarray(
    range.offset,
    range.offset + range.length,
  );
  const text = Array.from(bytes.subarray(0, limit), formatByte).join(" ");
  return bytes.length > limit ? `${text} …` : text;
}

/** The bytes of a node, or an empty text when it has none. */
export function writeNodeBytes(
  detail: MessageDetail,
  item: TreeItem,
  limit?: number,
): string {
  const range = getByteRange(item.node);
  return range === null ? "" : writeBytes(detail, range, limit);
}

/** The bytes that a person chose with a drag of the mouse in the tab Hex. */
export function readDraggedBytes(): ByteRange | null {
  const selection = document.getSelection();
  if (!selection || selection.isCollapsed || selection.rangeCount === 0) {
    return null;
  }
  const first = findCell(selection.anchorNode);
  const last = findCell(selection.focusNode);
  const view = first?.closest<HTMLElement>(".hex-view");
  if (!first || !last || !view || last.closest(".hex-view") !== view) {
    return null;
  }
  const offsets = [first, last].map((cell) => Number(cell.dataset.offset));
  const offset = Math.min(...offsets);
  return {
    source: Number(view.dataset.source),
    offset,
    length: Math.max(...offsets) - offset + 1,
  };
}

function findCell(node: Node | null): HTMLElement | null {
  const element = node instanceof Element ? node : node?.parentElement;
  return element?.closest<HTMLElement>("[data-offset]") ?? null;
}

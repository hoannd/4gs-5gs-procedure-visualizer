import type { DetailNode, MessageDetail } from "../schema/message-detail-1.gen";

/** A node with its place in the tree. */
export interface TreeItem {
  /** The way from the root, such as `0.3.1`. The link has it as `ie`. */
  path: string;
  node: DetailNode;
  parent: TreeItem | null;
  children: TreeItem[];
  /** 1 for a root. */
  level: number;
  /** The place among the nodes with the same parent, from 1. */
  position: number;
  siblingCount: number;
}

export interface IETree {
  roots: TreeItem[];
  /** Every item, a parent before its children. */
  items: ReadonlyMap<string, TreeItem>;
}

export interface TreeRow {
  item: TreeItem;
  isExpanded: boolean;
  isMatch: boolean;
}

/** The path of the group that has the layers below the message. */
export const LOWER_LAYERS_PATH = "c";
const LEAST_OPEN_LEVELS = 2;
const MOST_FIRST_ROWS = 40;

/** Build the tree of the tab Decoded (E.4.2): lower layers, then the PDU. */
export function buildTree(
  detail: MessageDetail,
  lowerLayersLabel: string,
): IETree {
  const items = new Map<string, TreeItem>();
  const makeItems = (
    nodes: DetailNode[],
    parent: TreeItem | null,
    makePath: (index: number) => string,
    before: number,
  ): TreeItem[] =>
    nodes.map((node, index) => {
      const item: TreeItem = {
        path: makePath(index),
        node,
        parent,
        children: [],
        level: (parent?.level ?? 0) + 1,
        position: before + index + 1,
        siblingCount: before + nodes.length,
      };
      items.set(item.path, item);
      item.children = makeItems(
        node.children ?? [],
        item,
        (child) => `${item.path}.${String(child)}`,
        0,
      );
      return item;
    });

  const roots: TreeItem[] = [];
  const carrier = detail.carrier ?? [];
  if (carrier.length > 0) {
    const group: DetailNode = { label: lowerLayersLabel, children: carrier };
    roots.push(...makeItems([group], null, () => LOWER_LAYERS_PATH, 0));
  }
  roots.push(...makeItems(detail.tree, null, String, roots.length));
  for (const root of roots) {
    root.siblingCount = roots.length;
  }
  return { roots, items };
}

/** The items from the root to this one. */
export function listPath(item: TreeItem): TreeItem[] {
  return item.parent ? [...listPath(item.parent), item] : [item];
}

/** Open the parents of some items, so that each of them has a row. */
export function openParents(
  expanded: ReadonlySet<string>,
  items: Iterable<TreeItem>,
): ReadonlySet<string> {
  const result = new Set(expanded);
  for (const item of items) {
    for (const parent of listPath(item).slice(0, -1)) {
      result.add(parent.path);
    }
  }
  return result;
}

/**
 * What is open at first: two levels, then more levels while the tree is
 * short, and the way to some items. In a message in ASN.1 the first levels
 * have no value, so two levels alone show nothing.
 */
export function listFirstExpanded(
  tree: IETree,
  shown: Iterable<TreeItem>,
): ReadonlySet<string> {
  const expanded = new Set<string>();
  let level = tree.roots.filter((item) => item.path !== LOWER_LAYERS_PATH);
  let rowCount = tree.roots.length;
  for (let depth = 1; level.length > 0; depth += 1) {
    const children = level.flatMap((item) => item.children);
    rowCount += children.length;
    if (depth > LEAST_OPEN_LEVELS && rowCount > MOST_FIRST_ROWS) {
      break;
    }
    for (const item of level) {
      expanded.add(item.path);
    }
    level = children;
  }
  return openParents(expanded, shown);
}

/** The rows of the open branches, from top to bottom. */
export function listRows(
  tree: IETree,
  expanded: ReadonlySet<string>,
): TreeRow[] {
  const rows: TreeRow[] = [];
  const addRows = (items: TreeItem[]) => {
    for (const item of items) {
      const isExpanded = item.children.length > 0 && expanded.has(item.path);
      rows.push({ item, isExpanded, isMatch: false });
      if (isExpanded) {
        addRows(item.children);
      }
    }
  };
  addRows(tree.roots);
  return rows;
}

/**
 * The rows that contain `text` in the label or the field name, with their
 * parents. The search also finds nodes in closed branches.
 */
export function findRows(tree: IETree, text: string): TreeRow[] {
  const wanted = text.toLowerCase();
  const matches = new Set<string>();
  const shown = new Set<string>();
  for (const item of tree.items.values()) {
    const { label, field } = item.node;
    if (
      label.toLowerCase().includes(wanted) ||
      field?.toLowerCase().includes(wanted)
    ) {
      matches.add(item.path);
      for (const step of listPath(item)) {
        shown.add(step.path);
      }
    }
  }
  return [...tree.items.values()]
    .filter((item) => shown.has(item.path))
    .map((item) => ({
      item,
      isExpanded: item.children.some((child) => shown.has(child.path)),
      isMatch: matches.has(item.path),
    }));
}

/** Bytes of one data source. */
export interface ByteRange {
  source: number;
  offset: number;
  length: number;
}

/** The bytes of a node, or `null` when it is not in the message. */
export function getByteRange(node: DetailNode): ByteRange | null {
  const { source = 0, offset, length = 0 } = node;
  return offset === undefined || length === 0
    ? null
    : { source, offset, length };
}

export function containsByte(
  range: ByteRange,
  source: number,
  offset: number,
): boolean {
  return (
    range.source === source &&
    offset >= range.offset &&
    offset < range.offset + range.length
  );
}

/**
 * The deepest node whose bytes contain this one (figure E4-2): the one with
 * the fewest bytes, and of two equal ones the lower one. A node that the
 * dissector computed is not an answer, because it is not in the bytes.
 */
export function findItemAtByte(
  tree: IETree,
  source: number,
  offset: number,
): TreeItem | null {
  let best: TreeItem | null = null;
  let bestLength = Infinity;
  for (const item of tree.items.values()) {
    const { kind } = item.node;
    const range = getByteRange(item.node);
    if (
      range === null ||
      kind === "generated" ||
      kind === "expert" ||
      !containsByte(range, source, offset)
    ) {
      continue;
    }
    if (
      range.length < bestLength ||
      (range.length === bestLength && item.level > (best?.level ?? 0))
    ) {
      best = item;
      bestLength = range.length;
    }
  }
  return best;
}

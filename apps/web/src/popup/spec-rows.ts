import type { SpecIE } from "../schema/spec-entry-1.gen";
import {
  type IETree,
  listPath,
  LOWER_LAYERS_PATH,
  type TreeItem,
} from "./ie-tree";

/** A half octet always stands in one octet with another one. */
const HALF_OCTET = "1/2";

/** One IE of the entry, with what the message has for it (table D5-7). */
export interface SpecRow {
  ie: SpecIE;
  /** The way from the root of the entry, such as `0.3`. */
  path: string;
  level: number;
  /** The nodes of the IE. A list in the message gives several. */
  items: TreeItem[];
  /** How often this mandatory IE is not in the group that must have it. */
  missingCount: number;
  /** The octet is in the message, but the dissector does not show this half. */
  isUnshown: boolean;
  children: SpecRow[];
}

/** The entry beside one message. */
export interface MatchedEntry {
  rows: SpecRow[];
  /** Nodes that look like an IE, but the entry does not have them. */
  others: TreeItem[];
}

/**
 * Put the nodes of a message beside the IEs of its entry (D.5.7). S8 found
 * the IE of each node, so no name is compared here.
 *
 * Returns `null` when no node has an IE. The message is then empty, or nobody
 * could read it, and an absent IE tells nothing.
 */
export function matchEntry(ies: SpecIE[], tree: IETree): MatchedEntry | null {
  const roots = listOwnRoots(tree);
  const parts = findParts(roots);
  return parts.length === 0
    ? null
    : { rows: buildRows(ies, [parts], "", 0), others: findOthers(roots) };
}

/** The rows of an entry without a message. */
export function listEmptyRows(ies: SpecIE[]): SpecRow[] {
  return buildRows(ies, [], "", 0);
}

/** The item, or the nearest one around it, that is an IE of the entry. */
export function findIEAround(item: TreeItem | null): TreeItem | null {
  return item === null
    ? null
    : (listPath(item).findLast((step) => Boolean(step.node.spec_ie)) ?? null);
}

/** Whether the dissector did not understand the IE, or a part of it. */
export function isUnreadable(item: TreeItem): boolean {
  return (
    item.node.quality === "unknown" ||
    item.node.quality === "malformed" ||
    item.children.some((child) => !child.node.spec_ie && isUnreadable(child))
  );
}

export function getAttribute(ie: SpecIE, name: string): string {
  const value = ie.attrs?.[name];
  return typeof value === "string" ? value : "";
}

function listOwnRoots(tree: IETree): TreeItem[] {
  return tree.roots.filter((item) => item.path !== LOWER_LAYERS_PATH);
}

/** The IEs of one level: the first ones on each way down. */
function findParts(items: TreeItem[]): TreeItem[] {
  return items.flatMap((item) =>
    item.node.spec_ie ? [item] : findParts(item.children),
  );
}

/**
 * Build one level.
 *
 * @param places - The IEs in each group of the message that this level
 *   describes. A list has one group for each of its members.
 */
function buildRows(
  ies: SpecIE[],
  places: TreeItem[][],
  parentPath: string,
  level: number,
): SpecRow[] {
  const found = places.map((parts) => assignParts(ies, parts));
  const build = (items: SpecIE[], before: string, depth: number): SpecRow[] =>
    items.map((ie, index) => {
      const path = `${before}${String(index)}`;
      const row = {
        ie,
        path,
        level: depth,
        items: [],
        missingCount: 0,
        isUnshown: false,
      };
      const children = ie.children ?? [];
      if (isForm(ie)) {
        // The members of a form stand in the message without the form itself.
        return { ...row, children: build(children, `${path}.`, depth + 1) };
      }
      const own = found.flatMap(({ parts }) => parts.get(ie) ?? []);
      const lacking = found.filter(
        ({ parts, expected }) =>
          ie.presence === "M" && expected.has(ie) && !parts.has(ie),
      );
      const unshown = lacking.filter(({ parts }) =>
        hasOtherHalf(items, index, parts),
      );
      return {
        ...row,
        items: own,
        missingCount: lacking.length - unshown.length,
        isUnshown: unshown.length > 0,
        children: buildRows(
          children,
          own.map((item) => findParts(item.children)),
          `${path}.`,
          depth + 1,
        ),
      };
    });
  return build(ies, parentPath, level);
}

interface Assignment {
  parts: ReadonlyMap<SpecIE, TreeItem[]>;
  /** The IEs that this group can have, without the other forms. */
  expected: ReadonlySet<SpecIE>;
}

function assignParts(ies: SpecIE[], items: TreeItem[]): Assignment {
  const ids = new Set(items.map((item) => item.node.spec_ie ?? ""));
  const expected = listExpected(ies, ids);
  const byId = new Map<string, SpecIE>();
  for (const ie of [...expected, ...listAllForms(ies)]) {
    if (!byId.has(ie.id)) {
      byId.set(ie.id, ie);
    }
  }
  const parts = new Map<SpecIE, TreeItem[]>();
  for (const item of items) {
    const ie = byId.get(item.node.spec_ie ?? "");
    if (ie) {
      parts.set(ie, [...(parts.get(ie) ?? []), item]);
    }
  }
  return { parts, expected: new Set(expected) };
}

/** Leave out the IEs of the header, and the forms that the body lacks. */
function listExpected(ies: SpecIE[], ids: ReadonlySet<string>): SpecIE[] {
  const expected = ies.filter((ie) => !isForm(ie) && !isOutsideBody(ie));
  let best: SpecIE[] = [];
  let bestCount = 0;
  for (const form of ies.filter(isForm)) {
    const members = listExpected(form.children ?? [], ids);
    const count = members.filter((ie) => ids.has(ie.id)).length;
    if (count > bestCount) {
      best = members;
      bestCount = count;
    }
  }
  return [...expected, ...best];
}

function listAllForms(ies: SpecIE[]): SpecIE[] {
  return ies.flatMap((ie) =>
    isForm(ie)
      ? listAllForms(ie.children ?? [])
      : isOutsideBody(ie)
        ? []
        : [ie],
  );
}

/** A form is one of several structures that an object can have. */
export function isForm(ie: SpecIE): boolean {
  return getAttribute(ie, "branch") !== "";
}

/** Whether the IE is a parameter of the address, or a header. */
export function isOutsideBody(ie: SpecIE): boolean {
  return getAttribute(ie, "in") !== "";
}

function hasOtherHalf(
  ies: SpecIE[],
  index: number,
  parts: Assignment["parts"],
): boolean {
  const isHalf = (ie: SpecIE | undefined): ie is SpecIE =>
    ie !== undefined && getAttribute(ie, "length") === HALF_OCTET;
  if (!isHalf(ies[index])) {
    return false;
  }
  // Two halves share an octet: the first with the second, and so on.
  let first = index;
  while (isHalf(ies[first - 1])) {
    first -= 1;
  }
  const other = ies[(index - first) % 2 === 0 ? index + 1 : index - 1];
  return isHalf(other) && parts.has(other);
}

/**
 * Find the IEs that the entry does not have. An IE looks like the IEs beside
 * it: the same field, which starts with the same part, such as its code. The
 * field names of the protocols stay out of this code.
 */
function findOthers(items: TreeItem[]): TreeItem[] {
  const own = items.filter(hasPart);
  const shapes = new Set(own.flatMap((item) => describeShape(item) ?? []));
  return items.flatMap((item) => {
    if (own.includes(item)) {
      return findOthers(item.children);
    }
    const shape = describeShape(item);
    return shape !== null && shapes.has(shape) ? [item] : [];
  });
}

function hasPart(item: TreeItem): boolean {
  return Boolean(item.node.spec_ie) || item.children.some(hasPart);
}

/** `null` when the item is not built like an IE. */
function describeShape(item: TreeItem): string | null {
  const [first] = item.children;
  const { kind, field } = item.node;
  // An IE starts with its code or its length. A group of IEs starts with one.
  return first === undefined ||
    first.node.spec_ie ||
    kind === "proto" ||
    kind === "generated" ||
    kind === "expert"
    ? null
    : `${field ?? ""} ${first.node.field ?? ""}`;
}

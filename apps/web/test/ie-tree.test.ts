import { describe, expect, it } from "vitest";

import {
  buildTree,
  findItemAtByte,
  findRows,
  listFirstExpanded,
  listPath,
  listRows,
} from "../src/popup/ie-tree";
import type { DetailNode } from "../src/schema/message-detail-1.gen";
import { makeDetail } from "./message-detail";

const TREE = buildTree(makeDetail("1532.0"), "Lower layers");

function makeChain(depth: number, leaves: number): DetailNode {
  return depth === 0
    ? {
        label: "list",
        children: Array.from({ length: leaves }, (_, index) => ({
          label: `leaf ${String(index)}`,
        })),
      }
    : {
        label: `level ${String(depth)}`,
        children: [makeChain(depth - 1, leaves)],
      };
}

function listFirstLabels(tree: DetailNode[]) {
  const built = buildTree(makeDetail("1.0", { carrier: [], tree }), "");
  return listRows(built, listFirstExpanded(built, [])).map(
    (row) => row.item.node.label,
  );
}

describe("buildTree", () => {
  it("given a message, then the lower layers come first, in one group", () => {
    expect(TREE.roots.map((item) => item.path)).toEqual(["c", "0", "1", "2"]);
    expect(TREE.roots.map((item) => item.position)).toEqual([1, 2, 3, 4]);
    expect(TREE.roots.every((item) => item.siblingCount === 4)).toBe(true);
    expect(TREE.items.get("c.1")?.node.label).toBe("SCTP");
    expect(TREE.items.get("0.0.1.0")?.level).toBe(4);
  });

  it("given an item, then its path has the names from the root", () => {
    const item = TREE.items.get("0.0.1");
    expect(item && listPath(item).map(({ node }) => node.label)).toEqual([
      "S1 Application Protocol",
      "initiatingMessage",
      "Cause",
    ]);
  });
});

describe("listFirstExpanded", () => {
  it("given a short tree, then all of it is open but the lower layers", () => {
    const rows = listRows(TREE, listFirstExpanded(TREE, []));

    expect(rows.map((row) => row.item.path)).toEqual([
      "c",
      "0",
      "0.0",
      "0.0.0",
      "0.0.1",
      "0.0.1.0",
      "0.0.2",
      "0.0.3",
      "1",
      "2",
    ]);
  });

  it("given a deep tree with a long list, then the list stays closed", () => {
    expect(listFirstLabels([makeChain(3, 100)])).toEqual([
      "level 3",
      "level 2",
      "level 1",
      "list",
    ]);
  });

  it("given a long list on level three, then two levels are open", () => {
    expect(listFirstLabels([makeChain(1, 100)])).toHaveLength(102);
  });

  it("given an item to show in a closed branch, then its way is open", () => {
    const sctp = TREE.items.get("c.1");
    const expanded = listFirstExpanded(TREE, sctp ? [sctp] : []);
    expect(expanded.has("c")).toBe(true);
  });
});

describe("findRows", () => {
  it.each(["USER-inactivity", "s1ap.radionetwork"])(
    "given the text %s, then the match and its parents are shown",
    (text) => {
      const rows = findRows(TREE, text);

      expect(rows.map((row) => row.item.path)).toEqual([
        "0",
        "0.0",
        "0.0.1",
        "0.0.1.0",
      ]);
      expect(rows.map((row) => row.isMatch)).toEqual([
        false,
        false,
        false,
        true,
      ]);
    },
  );
});

describe("findItemAtByte", () => {
  it.each([
    [0, 42, "0.0.1.0"],
    [0, 41, "0.0.1"],
    // No field has this byte: the lowest node with the whole message has it.
    [0, 32, "0.0"],
    [0, 20, "c.1"],
    [0, 2, "c.0"],
    [1, 2, "1"],
    [0, 99, undefined],
  ])("given source %i and byte %i, then it is %s", (source, offset, path) => {
    expect(findItemAtByte(TREE, source, offset)?.path).toBe(path);
  });
});

import { describe, expect, it } from "vitest";

import type { NodeSuggestion } from "../src/schema/api.gen";
import {
  buildNodes,
  buildRows,
  mergeRows,
  type NodeRow,
  splitRow,
} from "../src/studio/topology-rows";
import { makeDraft, makeMap } from "./studio-answers";

const OPEN: NodeSuggestion = {
  address: "10.0.0.9",
  state: "no_hint",
  hints: [],
};

function suggest(address: string, type: string): NodeSuggestion {
  return { address, type, state: "suggested", hints: [] };
}

function makeRow(changes: Partial<NodeRow>): NodeRow {
  const row = { id: "a", addresses: ["10.0.0.1"], name: "A", type: "mme" };
  return { ...row, group: "", ...changes };
}

describe("buildRows", () => {
  it("given no saved map, when a type comes twice, then the names have numbers and open addresses are first", () => {
    const draft = makeDraft([
      suggest("10.0.0.1", "mme"),
      suggest("10.0.0.2", "sgw"),
      suggest("10.0.0.3", "sgw"),
      OPEN,
    ]);

    const rows = buildRows(draft, null);

    expect(rows.map(({ name, type }) => [name, type])).toEqual([
      ["", ""],
      ["MME", "mme"],
      ["SGW-1", "sgw"],
      ["SGW-2", "sgw"],
    ]);
  });

  it("given a saved map, when an address is not in it, then its suggestion does not come back", () => {
    const draft = makeDraft([
      suggest("10.0.0.1", "mme"),
      suggest("10.0.0.2", "sgw"),
    ]);
    const saved = makeMap([
      { name: "Core", type: ["mme", "amf"], addresses: ["10.0.0.1"] },
    ]);

    const rows = buildRows(draft, saved);

    expect(
      rows.map(({ addresses, name, type }) => [addresses, name, type]),
    ).toEqual([
      [["10.0.0.2"], "", ""],
      [["10.0.0.1"], "Core", "mme, amf"],
    ]);
  });
});

describe("mergeRows and splitRow", () => {
  it("given two nodes, when one goes into the other, then the other keeps its name", () => {
    const rows = [
      makeRow({ id: "a", name: "A" }),
      makeRow({ id: "b", name: "B", addresses: ["10.0.0.2"], group: "G" }),
    ];

    const [merged, ...rest] = mergeRows(rows, "b", "a");

    expect(rest).toEqual([]);
    expect(merged).toMatchObject({
      name: "A",
      group: "G",
      addresses: ["10.0.0.1", "10.0.0.2"],
    });
  });

  it("given a merged node, when its own address leaves, then each line has its own ID", () => {
    const rows = [
      makeRow({ id: "10.0.0.1", addresses: ["10.0.0.1", "10.0.0.2"] }),
    ];

    const result = splitRow(rows, "10.0.0.1", "10.0.0.1");

    expect(result.map(({ addresses, name }) => [addresses, name])).toEqual([
      [["10.0.0.2"], "A"],
      [["10.0.0.1"], ""],
    ]);
    expect(new Set(result.map(({ id }) => id)).size).toBe(2);
  });
});

describe("buildNodes", () => {
  it("given rows, when they are correct, then the API gets each node with a type", () => {
    const { nodes, problems, leftOut } = buildNodes([
      makeRow({ id: "a", type: " " }),
      makeRow({ id: "b", name: " B ", type: "sgw,pgw", group: " G " }),
    ]);

    expect(nodes).toEqual([
      { name: "B", type: ["sgw", "pgw"], group: "G", addresses: ["10.0.0.1"] },
    ]);
    expect(problems.size).toBe(0);
    expect(leftOut).toBe(1);
  });

  it.each([
    [{ name: " " }, "nameMissing"],
    [{ name: "A" }, "nameTwice"],
    [{ name: "B", type: "MME" }, "typeWrong"],
    [{ name: "B", type: "mme, mme" }, "typeWrong"],
  ])("given the row %j, when it is checked, then %s", (changes, problem) => {
    const { problems } = buildNodes([
      makeRow({ id: "a" }),
      makeRow({ id: "b", ...changes }),
    ]);

    expect([...problems]).toEqual([["b", problem]]);
  });
});

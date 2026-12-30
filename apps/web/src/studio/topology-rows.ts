import type {
  NewNode,
  NodeSuggestion,
  TopologyDraft,
  TopologyMap,
} from "../schema/api.gen";

/** One line of the editor: a node, as the person types it. */
export interface NodeRow {
  id: string;
  addresses: string[];
  name: string;
  /** One type, or several with a comma between them. */
  type: string;
  group: string;
}

export type RowProblem = "nameMissing" | "nameTwice" | "typeWrong";

export interface BuiltNodes {
  nodes: NewNode[];
  problems: Map<string, RowProblem>;
  /** Addresses without a type. */
  leftOut: number;
}

const TYPE = /^[a-z][a-z0-9_]*$/;

export function joinTypes(types: readonly string[]): string {
  return types.join(", ");
}

export function splitTypes(text: string): string[] {
  return text.split(/[\s,]+/).filter((type) => type !== "");
}

/**
 * Return the lines for a trace: the saved nodes, or the suggestions of S2.
 * The addresses without a type are first (SAD-PSIM-001, E.5.1).
 */
export function buildRows(
  draft: TopologyDraft,
  saved: TopologyMap | null,
): NodeRow[] {
  if (saved === null) {
    return sortRows(nameRows(draft.nodes));
  }
  const rows = saved.nodes.map((node, index) => ({
    id: `node-${String(index)}`,
    addresses: [...node.addresses],
    name: node.name,
    type: typeof node.type === "string" ? node.type : joinTypes(node.type),
    group: node.group ?? "",
  }));
  const known = new Set(rows.flatMap((row) => row.addresses));
  // A person left these out, so the suggestion does not come back by itself.
  const rest = draft.nodes
    .filter(({ address }) => !known.has(address))
    .map(({ address }) => createRow(address));
  return sortRows([...rows, ...rest]);
}

function createRow(address: string): NodeRow {
  return { id: address, addresses: [address], name: "", type: "", group: "" };
}

/** Name each node by its type, with a number when the type comes twice. */
function nameRows(suggestions: readonly NodeSuggestion[]): NodeRow[] {
  const totals = Map.groupBy(suggestions, ({ type }) => type);
  const counts = new Map<string, number>();
  return suggestions.map(({ address, type }) => {
    const row = createRow(address);
    if (type === undefined) {
      return row;
    }
    const count = (counts.get(type) ?? 0) + 1;
    counts.set(type, count);
    const name = type.toUpperCase().replaceAll("_", "-");
    const isOnly = totals.get(type)?.length === 1;
    return { ...row, type, name: isOnly ? name : `${name}-${String(count)}` };
  });
}

function sortRows(rows: NodeRow[]): NodeRow[] {
  return rows.toSorted(
    (one, other) => Number(one.type !== "") - Number(other.type !== ""),
  );
}

/** Give the addresses of one node to another node. */
export function mergeRows(
  rows: readonly NodeRow[],
  fromId: string,
  intoId: string,
): NodeRow[] {
  const from = rows.find((row) => row.id === fromId);
  if (from === undefined || fromId === intoId) {
    return [...rows];
  }
  return rows
    .filter((row) => row !== from)
    .map((row) =>
      row.id === intoId
        ? {
            ...row,
            addresses: [...row.addresses, ...from.addresses],
            // What the person typed must not go away without a trace.
            name: row.name || from.name,
            type: row.type || from.type,
            group: row.group || from.group,
          }
        : row,
    );
}

/** Make a new node of one address. It needs its own name. */
export function splitRow(
  rows: readonly NodeRow[],
  id: string,
  address: string,
): NodeRow[] {
  return rows.flatMap((row) => {
    if (row.id !== id || row.addresses.length < 2) {
      return [row];
    }
    const addresses = row.addresses.filter((item) => item !== address);
    const used = new Set(rows.map((item) => item.id));
    let newId = address;
    while (used.has(newId)) {
      newId += "'";
    }
    return [
      { ...row, addresses },
      { ...row, id: newId, addresses: [address], name: "" },
    ];
  });
}

/** Return the nodes for the API, and what the person must correct first. */
export function buildNodes(rows: readonly NodeRow[]): BuiltNodes {
  const nodes: NewNode[] = [];
  const problems = new Map<string, RowProblem>();
  const names = new Set<string>();
  let leftOut = 0;
  for (const row of rows) {
    const types = splitTypes(row.type);
    const [type] = types;
    if (type === undefined) {
      leftOut += row.addresses.length;
      continue;
    }
    const name = row.name.trim();
    const group = row.group.trim();
    if (
      new Set(types).size !== types.length ||
      !types.every((item) => TYPE.test(item))
    ) {
      problems.set(row.id, "typeWrong");
    } else if (name === "") {
      problems.set(row.id, "nameMissing");
    } else if (names.has(name)) {
      problems.set(row.id, "nameTwice");
    }
    names.add(name);
    nodes.push({
      name,
      type: types.length === 1 ? type : types,
      ...(group !== "" && { group }),
      addresses: row.addresses,
    });
  }
  return { nodes, problems, leftOut };
}

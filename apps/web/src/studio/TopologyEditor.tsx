import { useMemo } from "react";

import type { NodeSuggestion, TopologyDraft } from "../schema/api.gen";
import { useTranslation } from "../ui/messages";
import { fillIn, useStudioMessages } from "./studio-messages";
import {
  joinTypes,
  mergeRows,
  type NodeRow,
  type RowProblem,
  splitRow,
} from "./topology-rows";

const TYPE_LIST = "known-node-types";

interface TopologyEditorProps {
  draft: TopologyDraft;
  rows: readonly NodeRow[];
  problems: ReadonlyMap<string, RowProblem>;
  onChange: (rows: NodeRow[]) => void;
}

/** The table of addresses, with a name, a type and a group for each node. */
export function TopologyEditor({
  draft,
  rows,
  problems,
  onChange,
}: TopologyEditorProps) {
  const messages = useStudioMessages();
  const suggestions = useMemo(
    () => new Map(draft.nodes.map((node) => [node.address, node])),
    [draft],
  );
  return (
    <div className="table-box">
      <datalist id={TYPE_LIST}>
        {(draft.known_types ?? []).map((type) => (
          <option key={type} value={type} />
        ))}
      </datalist>
      <table className="topology" aria-label={messages.topologyTitle}>
        <thead>
          <tr>
            <th>{messages.addresses}</th>
            <th>{messages.nodeName}</th>
            <th>{messages.nodeType}</th>
            <th>{messages.nodeGroup}</th>
            <th>{messages.reason}</th>
            <th>{messages.merge}</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <NodeLine
              key={row.id}
              row={row}
              others={rows.filter((other) => other !== row)}
              suggestions={suggestions}
              problem={problems.get(row.id)}
              onChange={(changes) => {
                onChange(
                  rows.map((other) =>
                    other === row ? { ...row, ...changes } : other,
                  ),
                );
              }}
              onMerge={(intoId) => {
                onChange(mergeRows(rows, row.id, intoId));
              }}
              onSplit={(address) => {
                onChange(splitRow(rows, row.id, address));
              }}
            />
          ))}
        </tbody>
      </table>
    </div>
  );
}

interface NodeLineProps {
  row: NodeRow;
  others: readonly NodeRow[];
  suggestions: ReadonlyMap<string, NodeSuggestion>;
  problem: RowProblem | undefined;
  onChange: (changes: Partial<NodeRow>) => void;
  onMerge: (intoId: string) => void;
  onSplit: (address: string) => void;
}

function NodeLine({
  row,
  others,
  suggestions,
  problem,
  onChange,
  onMerge,
  onSplit,
}: NodeLineProps) {
  const messages = useStudioMessages();
  // The address names the line, because the name changes while one types.
  const [address = ""] = row.addresses;
  const problemId = `problem-${row.id}`;
  const note =
    row.type.trim() === ""
      ? messages.leftOut
      : problem === undefined
        ? null
        : messages[problem];
  const describe = {
    "aria-describedby": note === null ? undefined : problemId,
  };
  return (
    <tr data-open={row.type.trim() === "" || undefined}>
      <td>
        <ul className="addresses">
          {row.addresses.map((item) => (
            <li key={item}>
              <code>{item}</code>
              {row.addresses.length > 1 && (
                <button
                  type="button"
                  aria-label={fillIn(messages.split, item)}
                  onClick={() => {
                    onSplit(item);
                  }}
                >
                  ×
                </button>
              )}
            </li>
          ))}
        </ul>
      </td>
      <td>
        <input
          aria-label={fillIn(messages.nameOf, address)}
          aria-invalid={problem === "nameMissing" || problem === "nameTwice"}
          {...describe}
          value={row.name}
          onChange={(event) => {
            onChange({ name: event.target.value });
          }}
        />
        {note !== null && (
          <p id={problemId} className="row-note" data-problem={problem}>
            {note}
          </p>
        )}
      </td>
      <td>
        <input
          list={TYPE_LIST}
          spellCheck={false}
          autoCapitalize="none"
          aria-label={fillIn(messages.typeOf, address)}
          aria-invalid={problem === "typeWrong"}
          value={row.type}
          onChange={(event) => {
            onChange({ type: event.target.value });
          }}
        />
      </td>
      <td>
        <input
          aria-label={fillIn(messages.groupOf, address)}
          value={row.group}
          onChange={(event) => {
            onChange({ group: event.target.value });
          }}
        />
      </td>
      <td>
        {row.addresses.map((item) => (
          <Reason
            key={item}
            suggestion={suggestions.get(item)}
            type={row.type}
            onUse={(type) => {
              onChange({ type });
            }}
          />
        ))}
      </td>
      <td>
        <select
          aria-label={fillIn(messages.mergeInto, address)}
          value=""
          onChange={(event) => {
            onMerge(event.target.value);
          }}
        >
          <option value="" disabled>
            {messages.merge}
          </option>
          {others.map((other) => (
            <option key={other.id} value={other.id}>
              {other.name || other.addresses.join(", ")}
            </option>
          ))}
        </select>
      </td>
    </tr>
  );
}

interface ReasonProps {
  suggestion: NodeSuggestion | undefined;
  type: string;
  onUse: (type: string) => void;
}

/** What the trace shows about an address. The rules have the words. */
function Reason({ suggestion, type, onUse }: ReasonProps) {
  const messages = useStudioMessages();
  const { pickText } = useTranslation();
  if (!suggestion) {
    return <p>{messages.noSuggestion}</p>;
  }
  const { state, hints } = suggestion;
  const own = hints.filter((hint) => !hint.is_relayed);
  const several = joinTypes([...new Set(own.flatMap(({ types }) => types))]);
  const offer = suggestion.type ?? (state === "several_types" ? several : "");
  return (
    <div className="reason">
      <strong>{messages[`suggestion${state}`]}</strong>
      {hints.length > 0 && (
        <ul>
          {hints.map((hint, index) => (
            <li key={index}>
              {pickText(hint.reason)}
              {hint.is_relayed && ` (${messages.relayed})`}
              {suggestion.type === undefined && (
                <>
                  : <code>{joinTypes(hint.types)}</code>
                </>
              )}
            </li>
          ))}
        </ul>
      )}
      {offer !== "" && offer !== type && (
        <button
          type="button"
          onClick={() => {
            onUse(offer);
          }}
        >
          {fillIn(messages.useTypes, offer)}
        </button>
      )}
    </div>
  );
}

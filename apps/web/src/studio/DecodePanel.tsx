import { useMutation } from "@tanstack/react-query";
import { type ReactNode, useMemo, useState } from "react";

import type { ApiClient } from "../data/api-client";
import { createManifest, saveTopology } from "../data/studio-api";
import type {
  DecodeInputs,
  JobView,
  SavedTopology,
  TopologyDraft,
  TraceView,
} from "../schema/api.gen";
import { ApiProblem } from "./ApiProblem";
import { findName, useFormats } from "./format";
import { fillIn, useStudioMessages } from "./studio-messages";
import { buildNodes, buildRows } from "./topology-rows";
import { TopologyEditor } from "./TopologyEditor";

interface DecodePanelProps {
  api: ApiClient;
  trace: TraceView;
  draft: TopologyDraft;
  saved: SavedTopology | null;
  /** What the newest manifest used. A new one starts with the same. */
  last: DecodeInputs | null;
  onDecode: (job: JobView) => void;
  /** The report stands above. A port in it can get a Decode As rule. */
  renderReport: (onDeclare: (rule: string) => void) => ReactNode;
}

/** All that a person decides before the decoding (SAD-PSIM-001, E.5.1). */
export function DecodePanel({
  api,
  trace,
  draft,
  saved: firstSaved,
  last,
  onDecode,
  renderReport,
}: DecodePanelProps) {
  const messages = useStudioMessages();
  const formats = useFormats();
  const traceId = trace.trace_id;
  const [rows, setRows] = useState(() =>
    buildRows(draft, firstSaved?.topology ?? null),
  );
  const [saved, setSaved] = useState(firstSaved);
  const [rules, setRules] = useState(() =>
    (last?.profile.decode_as ?? []).join("\n"),
  );
  const { nodes, problems, leftOut } = useMemo(() => buildNodes(rows), [rows]);
  // The map in the answer has the same fields, but not in the same order.
  const isSaved = saved !== null && isSameMap(saved.topology.nodes, nodes);

  const save = useMutation({
    mutationFn: () => saveTopology(api, traceId, { nodes }),
    onSuccess: (view) => {
      setSaved(view.saved);
    },
  });
  const decodeAs = rules
    .split("\n")
    .map((rule) => rule.trim())
    .filter((rule) => rule !== "");
  const keyIds = last?.keys.map((key) => key.key_id) ?? [];
  const decode = useMutation({
    mutationFn: async () => {
      if (!isSaved) {
        await save.mutateAsync();
      }
      return createManifest(api, traceId, {
        nodes,
        key_ids: keyIds,
        decode_as: decodeAs,
      });
    },
    onSuccess: onDecode,
  });

  const isBusy = save.isPending || decode.isPending;
  const obstacle =
    problems.size > 0
      ? messages.fixRows
      : nodes.length === 0
        ? messages.noNodes
        : null;
  const error = decode.error ?? save.error;
  return (
    <>
      {renderReport((rule) => {
        setRules((text) => [text.trimEnd(), rule].filter(Boolean).join("\n"));
      })}
      <section aria-labelledby="topology-title">
        <h2 id="topology-title">{messages.topologyTitle}</h2>
        <p className="muted">{messages.topologyHint}</p>
        <TopologyEditor
          draft={draft}
          rows={rows}
          problems={problems}
          onChange={setRows}
        />
        <div className="actions">
          <button
            type="button"
            disabled={isBusy || isSaved || obstacle !== null}
            onClick={() => {
              decode.reset();
              save.mutate();
            }}
          >
            {messages.save}
          </button>
          <span role="status">
            {isSaved
              ? fillIn(
                  messages.saved,
                  findName(trace, saved.saved_by),
                  formats.time(saved.saved_at),
                )
              : messages.notSaved}
          </span>
        </div>
      </section>
      <section aria-labelledby="decode-title">
        <h2 id="decode-title">{messages.decodeTitle}</h2>
        <p className="muted">{messages.decodeHint}</p>
        <label className="rules">
          {messages.decodeAs}
          <textarea
            rows={3}
            spellCheck={false}
            placeholder={messages.decodeAsHint}
            value={rules}
            onChange={(event) => {
              setRules(event.target.value);
            }}
          />
        </label>
        <h3>{messages.choices}</h3>
        <ul>
          <li>{fillIn(messages.choiceNodes, nodes.length, leftOut)}</li>
          <li>{fillIn(messages.choiceRules, decodeAs.length)}</li>
          <li>
            {fillIn(
              messages.choiceKeys,
              keyIds.length > 0 ? keyIds.join(", ") : messages.noKeys,
            )}
          </li>
        </ul>
        {obstacle !== null && <p className="notice">{obstacle}</p>}
        {error && <ApiProblem error={error} />}
        <button
          type="button"
          className="main-action"
          disabled={isBusy || obstacle !== null}
          onClick={() => {
            save.reset();
            decode.mutate();
          }}
        >
          {messages.decode}
        </button>
      </section>
    </>
  );
}

interface AnyNode {
  name: string;
  type: string | readonly string[];
  group?: string | null;
  addresses: readonly string[];
}

/** Compare two maps. The order of the lines on the page has no meaning. */
function isSameMap(one: readonly AnyNode[], other: readonly AnyNode[]) {
  const write = (nodes: readonly AnyNode[]) =>
    JSON.stringify(
      nodes
        .map(({ name, type, group, addresses }) =>
          JSON.stringify([name, type, group ?? null, addresses]),
        )
        .toSorted(),
    );
  return write(one) === write(other);
}

import { useInfiniteQuery } from "@tanstack/react-query";
import { useDeferredValue, useState } from "react";
import { Link } from "react-router";

import type { ApiClient } from "../data/api-client";
import { listUEs } from "../data/studio-api";
import type { UEContext, UEIdentifier } from "../schema/api.gen";
import { useFormats } from "./format";
import { MoreButton, Waiting } from "./ListParts";
import { useReviewMessages } from "./review-messages";
import { buildUELink, getNumber } from "./studio-links";
import { fillIn, useStudioMessages } from "./studio-messages";

interface UETableProps {
  api: ApiClient;
  manifestId: string;
  /** The UEs belong to the same run as the instances on the page. */
  correlation: string;
}

/** The UEs of the trace, with two ways to find one (C.6.6). */
export function UETable({ api, manifestId, correlation }: UETableProps) {
  const messages = useReviewMessages();
  const { messageCount, timeRange } = useStudioMessages();
  const formats = useFormats();
  const [text, setText] = useState("");
  const [name, setName] = useState("");
  // The names of the interfaces come from the trace, so they grow with it.
  const [names, setNames] = useState<readonly string[]>([]);
  const identifier = useDeferredValue(text.trim());
  const filter = { correlation, identifier, interface: name };
  const ues = useInfiniteQuery({
    queryKey: ["ues", manifestId, filter],
    queryFn: ({ pageParam }) => listUEs(api, manifestId, filter, pageParam),
    initialPageParam: null as string | null,
    getNextPageParam: (page) => page.next_cursor,
    placeholderData: (previous) => previous,
  });
  const contexts = ues.data?.pages.flatMap((page) => page.items) ?? [];
  const quality = ues.data?.pages[0]?.correlation.quality;
  const found = new Set([
    ...names,
    ...contexts.flatMap((item) => Object.keys(item.interfaces)),
  ]);
  if (found.size > names.length) {
    setNames([...found].toSorted());
  }
  return (
    <section aria-labelledby="ues-title">
      <h2 id="ues-title">{messages.uesTitle}</h2>
      {quality !== undefined && quality.correlation_conflicts > 0 && (
        <p className="notice">
          {fillIn(
            messages.conflicts,
            formats.number(quality.correlation_conflicts),
          )}
        </p>
      )}
      {quality !== undefined && quality.orphan_messages > 0 && (
        <p className="muted">
          {fillIn(messages.orphans, formats.number(quality.orphan_messages))}
        </p>
      )}
      <div className="filters">
        <label>
          {messages.findIdentifier}
          <input
            type="search"
            value={text}
            onChange={(event) => {
              setText(event.target.value);
            }}
          />
        </label>
        <label>
          {messages.interface}
          <select
            value={name}
            onChange={(event) => {
              setName(event.target.value);
            }}
          >
            <option value="">{messages.anyInterface}</option>
            {names.map((item) => (
              <option key={item}>{item}</option>
            ))}
          </select>
        </label>
      </div>
      {!ues.data ? (
        <Waiting error={ues.error} refetch={ues.refetch} />
      ) : contexts.length === 0 ? (
        <p>{messages.noUEs}</p>
      ) : (
        <div className="table-box">
          <table aria-labelledby="ues-title">
            <thead>
              <tr>
                <th>UE</th>
                <th>{messages.identifiers}</th>
                <th className="number">{messageCount}</th>
                <th>{timeRange}</th>
                <th>{messages.interface}</th>
              </tr>
            </thead>
            <tbody>
              {contexts.map((item) => (
                <UERow
                  key={item.ue_id}
                  manifestId={manifestId}
                  context={item}
                />
              ))}
            </tbody>
          </table>
        </div>
      )}
      <MoreButton {...ues} />
    </section>
  );
}

interface UERowProps {
  manifestId: string;
  context: UEContext;
}

function UERow({ manifestId, context }: UERowProps) {
  const messages = useReviewMessages();
  const formats = useFormats();
  const counts = Object.entries(context.interfaces);
  const total = counts.reduce((sum, [, count]) => sum + count, 0);
  const conflicts = context.conflicts ?? [];
  return (
    <tr>
      <td>
        <Link to={buildUELink(manifestId, context.ue_id)}>
          {`UE ${getNumber(context.ue_id)}`}
        </Link>
        {conflicts.length > 0 && (
          <div data-warning title={conflicts.join("\n")}>
            {messages.conflictMark}
          </div>
        )}
      </td>
      <td>
        <Identifiers items={context.identifiers} />
      </td>
      <td className="number">{formats.number(total)}</td>
      <td>
        {formats.traceTime(context.first_ts)}
        <div className="muted">
          {formats.duration(context.last_ts - context.first_ts)}
        </div>
      </td>
      <td>
        <ul className="tags">
          {counts.map(([key, count]) => (
            <li key={key} className="tag">{`${key} ${String(count)}`}</li>
          ))}
        </ul>
      </td>
    </tr>
  );
}

const FIRST_COUNT = 3;

/** An identifier without a scope names the UE in the whole network. */
export function Identifiers({ items }: { items: readonly UEIdentifier[] }) {
  const messages = useReviewMessages();
  const texts = new Set(
    [
      ...items.filter((item) => item.scope == null),
      ...items.filter((item) => item.scope != null),
    ].map(
      ({ kind, value, scope }) =>
        `${kind} ${value}${scope ? ` (${scope})` : ""}`,
    ),
  );
  const [first, rest] = [
    [...texts].slice(0, FIRST_COUNT),
    [...texts].slice(FIRST_COUNT),
  ];
  return (
    <>
      <ul className="plain">
        {first.map((text) => (
          <li key={text}>{text}</li>
        ))}
      </ul>
      {rest.length > 0 && (
        <details>
          <summary>{fillIn(messages.moreIdentifiers, rest.length)}</summary>
          <ul className="plain">
            {rest.map((text) => (
              <li key={text}>{text}</li>
            ))}
          </ul>
        </details>
      )}
    </>
  );
}

import { useInfiniteQuery } from "@tanstack/react-query";

import { Link } from "react-router";

import type { ApiClient } from "../data/api-client";
import { listManifests } from "../data/studio-api";
import type { ManifestLine, TraceView } from "../schema/api.gen";
import { useTranslation } from "../ui/messages";
import { ApiProblem } from "./ApiProblem";
import { findName, shortenId, useFormats } from "./format";
import { buildManifestLink } from "./studio-links";
import { type StudioMessages, useStudioMessages } from "./studio-messages";

interface ManifestTableProps {
  api: ApiClient;
  trace: TraceView;
}

/** The manifests of a trace, the newest first, and what each one gave. */
export function ManifestTable({ api, trace }: ManifestTableProps) {
  const messages = useStudioMessages();
  const { messages: common } = useTranslation();
  const formats = useFormats();
  const traceId = trace.trace_id;
  const { data, error, refetch, hasNextPage, fetchNextPage, isFetching } =
    useInfiniteQuery({
      queryKey: ["manifests", traceId],
      queryFn: ({ pageParam }) => listManifests(api, traceId, pageParam),
      initialPageParam: null as string | null,
      getNextPageParam: (page) => page.next_cursor,
    });
  const manifests = data?.pages.flatMap((page) => page.items);
  const show = (count: number | null) =>
    count === null ? messages.notYet : formats.number(count);
  return (
    <section aria-labelledby="manifests-title">
      <h2 id="manifests-title">{messages.manifestsTitle}</h2>
      {manifests === undefined &&
        (error ? (
          <ApiProblem error={error} onRetry={() => void refetch()} />
        ) : (
          <p role="status">{common.loading}</p>
        ))}
      {manifests?.length === 0 && <p>{messages.noManifests}</p>}
      {manifests !== undefined && manifests.length > 0 && (
        <div className="table-box">
          <table aria-labelledby="manifests-title">
            <thead>
              <tr>
                <th>{messages.manifest}</th>
                <th>{messages.createdAt}</th>
                <th>{messages.createdBy}</th>
                <th>Wireshark</th>
                <th className="number">{messages.deciphered}</th>
                <th className="number">{messages.stillCiphered}</th>
                <th>{messages.instances}</th>
              </tr>
            </thead>
            <tbody>
              {manifests.map((line) => (
                <tr key={line.manifest_id}>
                  <td>
                    <ManifestName line={line} />
                  </td>
                  <td>{formats.time(line.created_at)}</td>
                  <td>{findName(trace, line.created_by)}</td>
                  <td>{line.wireshark}</td>
                  <td className="number">{show(line.deciphered)}</td>
                  <td className="number">{show(line.ciphered)}</td>
                  <td>{describeInstances(line, messages)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {hasNextPage && (
        <button
          type="button"
          disabled={isFetching}
          onClick={() => void fetchNextPage()}
        >
          {messages.more}
        </button>
      )}
    </section>
  );
}

/** The instances and the UEs of a manifest are on a page of their own. */
function ManifestName({ line }: { line: ManifestLine }) {
  const name = (
    <code title={line.manifest_id}>{shortenId(line.manifest_id)}</code>
  );
  return line.detection_rev === null ? (
    name
  ) : (
    <Link to={buildManifestLink(line.manifest_id)}>{name}</Link>
  );
}

function describeInstances(
  { detection_rev: detection, variants }: ManifestLine,
  messages: StudioMessages,
): string {
  if (detection === null) {
    return messages.notYet;
  }
  const parts = Object.entries(variants).map(
    ([variant, count]) => `${variant} × ${String(count)}`,
  );
  return parts.length > 0 ? parts.join(", ") : messages.none;
}

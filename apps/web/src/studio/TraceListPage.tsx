import { useInfiniteQuery, useQueryClient } from "@tanstack/react-query";
import { Link, useSearchParams } from "react-router";

import type { ApiClient } from "../data/api-client";
import { listTraces } from "../data/studio-api";
import type { JobView, Stage } from "../schema/api.gen";
import { useTranslation } from "../ui/messages";
import { ApiProblem } from "./ApiProblem";
import { useFormats } from "./format";
import { JobProgress } from "./JobProgress";
import { useStudioMessages } from "./studio-messages";
import { UploadForm } from "./UploadForm";

const STAGES: readonly Stage[] = ["ingest", "probe"];

export function buildTraceLink(traceId: string): string {
  return `/studio/traces/${encodeURIComponent(traceId)}`;
}

/** Read the number of the job in the address, if there is one. */
export function readJobId(parameters: URLSearchParams): number | null {
  const text = parameters.get("job") ?? "";
  return /^\d{1,15}$/.test(text) ? Number(text) : null;
}

/** The first screen of Studio: send a trace, and find those that are there. */
export function TraceListPage({ api }: { api: ApiClient }) {
  const messages = useStudioMessages();
  const client = useQueryClient();
  const [parameters, setParameters] = useSearchParams();
  // The address keeps the job, so a reload still shows its progress.
  const jobId = readJobId(parameters);
  return (
    <div className="studio">
      <title>{`${messages.tracesTitle} · PSIM Studio`}</title>
      <h1>{messages.tracesTitle}</h1>
      {jobId !== null && (
        <JobProgress
          key={jobId}
          api={api}
          jobId={jobId}
          stages={STAGES}
          onOver={() => void client.invalidateQueries({ queryKey: ["traces"] })}
        >
          {(chain) => <TraceLink chain={chain} />}
        </JobProgress>
      )}
      <UploadForm
        api={api}
        onSent={(job) => {
          setParameters({ job: String(job.job_id) });
        }}
      />
      <TraceTable api={api} />
    </div>
  );
}

function TraceLink({ chain }: { chain: readonly JobView[] }) {
  const messages = useStudioMessages();
  // The result of S1 is the ID of the trace.
  const traceId = chain.find((job) => job.stage === "ingest")?.result;
  return (
    traceId && <Link to={buildTraceLink(traceId)}>{messages.openTrace}</Link>
  );
}

function TraceTable({ api }: { api: ApiClient }) {
  const messages = useStudioMessages();
  const { messages: common } = useTranslation();
  const formats = useFormats();
  const { data, error, refetch, hasNextPage, fetchNextPage, isFetching } =
    useInfiniteQuery({
      queryKey: ["traces"],
      queryFn: ({ pageParam }) => listTraces(api, pageParam),
      initialPageParam: null as string | null,
      getNextPageParam: (page) => page.next_cursor,
    });
  if (!data) {
    return error ? (
      <ApiProblem error={error} onRetry={() => void refetch()} />
    ) : (
      <p role="status">{common.loading}</p>
    );
  }
  const traces = data.pages.flatMap((page) => page.items);
  if (traces.length === 0) {
    return <p>{messages.noTraces}</p>;
  }
  return (
    <>
      <div className="table-box">
        <table>
          <thead>
            <tr>
              <th>{messages.capturePoint}</th>
              <th>{messages.firstPacket}</th>
              <th className="number">{messages.packets}</th>
              <th>{messages.traceClass}</th>
              <th>{messages.status}</th>
              <th>{messages.sentBy}</th>
            </tr>
          </thead>
          <tbody>
            {traces.map((trace) => (
              <tr key={trace.trace_id}>
                <td>
                  <Link to={buildTraceLink(trace.trace_id)}>
                    {trace.capture_points.join(", ")}
                  </Link>
                </td>
                <td>{formats.traceTime(trace.first_ts)}</td>
                <td className="number">{formats.number(trace.frame_count)}</td>
                <td>{messages[`class${trace.trace_class}`]}</td>
                <td>{messages[`status${trace.status}`]}</td>
                <td>{trace.people[0]?.name ?? trace.people[0]?.subject}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {hasNextPage && (
        <button
          type="button"
          disabled={isFetching}
          onClick={() => void fetchNextPage()}
        >
          {messages.more}
        </button>
      )}
    </>
  );
}

import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Link, useSearchParams } from "react-router";

import type { ApiClient } from "../data/api-client";
import {
  listManifests,
  readManifest,
  readProbe,
  readTopology,
  readTrace,
} from "../data/studio-api";
import type { JobView, Stage, TraceView } from "../schema/api.gen";
import { useTranslation } from "../ui/messages";
import { ApiProblem } from "./ApiProblem";
import { DecodePanel } from "./DecodePanel";
import { shortenId, useFormats } from "./format";
import { JobProgress } from "./JobProgress";
import { ManifestTable } from "./ManifestTable";
import { ProbeSection } from "./ProbeSection";
import { useReviewMessages } from "./review-messages";
import { buildManifestLink } from "./studio-links";
import { useStudioMessages } from "./studio-messages";
import { readJobId } from "./TraceListPage";

const STAGES: readonly Stage[] = [
  "probe",
  "decipher",
  "index",
  "correlate",
  "detect",
];

interface TracePageProps {
  api: ApiClient;
  traceId: string;
}

/** Read what the editor starts with: the draft, the map and the last rules. */
async function readChoices(api: ApiClient, traceId: string) {
  const [probe, topology, page] = await Promise.all([
    readProbe(api, traceId),
    readTopology(api, traceId),
    listManifests(api, traceId, null),
  ]);
  const newest = page.items[0];
  const last = newest && (await readManifest(api, newest.manifest_id)).manifest;
  return { probe, saved: topology.saved, last: last?.inputs ?? null };
}

/** The page of one trace: the Probe report, the topology and the manifests. */
export function TracePage({ api, traceId }: TracePageProps) {
  const messages = useStudioMessages();
  const { messages: common } = useTranslation();
  const client = useQueryClient();
  const [parameters, setParameters] = useSearchParams();
  const jobId = readJobId(parameters);
  const trace = useQuery({
    queryKey: ["trace", traceId],
    queryFn: () => readTrace(api, traceId),
  });
  const choices = useQuery({
    queryKey: ["choices", traceId],
    queryFn: () => readChoices(api, traceId),
    // The editor starts once. What another person saves must not move the
    // lines under the hands of this one.
    staleTime: Infinity,
    gcTime: 0,
  });

  const error = trace.error ?? choices.error;
  if (!trace.data || !choices.data) {
    return error ? (
      <ApiProblem
        error={error}
        onRetry={() => {
          void trace.refetch();
          void choices.refetch();
        }}
      />
    ) : (
      <p role="status">{common.loading}</p>
    );
  }
  const { probe, saved, last } = choices.data;
  return (
    <div className="studio">
      <TraceHeader trace={trace.data} />
      {probe === null ? (
        <p className="notice">{messages.noProbe}</p>
      ) : (
        <DecodePanel
          api={api}
          trace={trace.data}
          draft={probe.topology_draft}
          saved={saved}
          last={last}
          onDecode={(job) => {
            setParameters({ job: String(job.job_id) });
          }}
          renderReport={(onDeclare) => (
            <ProbeSection
              trace={trace.data}
              probe={probe}
              onDeclare={onDeclare}
            />
          )}
        />
      )}
      {jobId !== null && (
        <JobProgress
          key={jobId}
          api={api}
          jobId={jobId}
          stages={STAGES}
          onOver={() =>
            void client.invalidateQueries({ queryKey: ["manifests", traceId] })
          }
        >
          {(chain) => <ResultsLink chain={chain} />}
        </JobProgress>
      )}
      <ManifestTable api={api} trace={trace.data} />
    </div>
  );
}

function ResultsLink({ chain }: { chain: readonly JobView[] }) {
  const messages = useReviewMessages();
  // The result of S3 is the ID of the manifest.
  const manifestId = chain.find((job) => job.stage === "decipher")?.result;
  return (
    manifestId && (
      <Link to={`${buildManifestLink(manifestId)}?open=best`}>
        {messages.openResults}
      </Link>
    )
  );
}

function TraceHeader({ trace }: { trace: TraceView }) {
  const messages = useStudioMessages();
  const formats = useFormats();
  const name = trace.capture_points.join(", ");
  return (
    <header>
      <title>{`${name} · PSIM Studio`}</title>
      <Link to="/studio/traces">{messages.allTraces}</Link>
      <h1>{name}</h1>
      <p className="muted">
        {messages[`class${trace.trace_class}`]} ·{" "}
        {formats.traceTime(trace.first_ts)} ·{" "}
        <code title={trace.trace_id}>{shortenId(trace.trace_id)}</code>
      </p>
    </header>
  );
}

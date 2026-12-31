import { useInfiniteQuery, useMutation, useQuery } from "@tanstack/react-query";
import { Link, Navigate, useSearchParams } from "react-router";

import type { ApiClient } from "../data/api-client";
import {
  detectAgain,
  type InstanceFilter,
  listDetections,
  listInstances,
  listTracePacks,
} from "../data/studio-api";
import type { DetectionLine, Stage } from "../schema/api.gen";
import { OUTCOME_CLASSES } from "../ui/outcome";
import { ApiProblem } from "./ApiProblem";
import { shortenId, useFormats } from "./format";
import { InstanceTable } from "./InstanceTable";
import { JobProgress } from "./JobProgress";
import { MoreButton, Waiting } from "./ListParts";
import { TO_CHECK } from "./outcome";
import { useReviewMessages } from "./review-messages";
import {
  buildInstanceLink,
  buildManifestLink,
  buildTraceLink,
} from "./studio-links";
import { useStudioMessages } from "./studio-messages";
import { UETable } from "./UETable";
import { usePageJob } from "./use-job";

const STAGES: readonly Stage[] = ["detect"];

interface ManifestPageProps {
  api: ApiClient;
  manifestId: string;
  isCustodian: boolean;
}

/** What PSIM found in a decoded trace: runs, instances and UEs (E.5.3). */
export function ManifestPage(props: ManifestPageProps) {
  const { api, manifestId, isCustodian } = props;
  const messages = useReviewMessages();
  const [parameters, setParameters] = useSearchParams();
  const filter: InstanceFilter = {
    detection: parameters.get("run"),
    variant: parameters.get("variant") ?? "",
    outcome: parameters.get("outcome") ?? "",
    min_confidence: parameters.has("all") ? 0 : TO_CHECK,
  };
  const instances = useInfiniteQuery({
    queryKey: ["instances", manifestId, filter],
    queryFn: ({ pageParam }) =>
      listInstances(api, manifestId, filter, pageParam),
    initialPageParam: null as string | null,
    getNextPageParam: (page) => page.next_cursor,
    placeholderData: (previous) => previous,
  });
  const first = instances.data?.pages[0];
  const traceId = first?.trace_id;
  const { data: packs } = useQuery({
    queryKey: ["trace-packs", traceId],
    queryFn: () => listTracePacks(api, traceId ?? ""),
    enabled: traceId !== undefined,
  });
  const change = (name: string, value: string | null) => {
    setParameters(
      (current) => {
        const next = new URLSearchParams(current);
        if (value) {
          next.set(name, value);
        } else {
          next.delete(name);
        }
        return next;
      },
      { replace: true },
    );
  };

  if (!first) {
    return <Waiting error={instances.error} refetch={instances.refetch} />;
  }
  // A trace of one case has one best instance (table C7-7).
  if (parameters.get("open") === "best" && first.proposed !== null) {
    return (
      <Navigate to={buildInstanceLink(manifestId, first.proposed)} replace />
    );
  }
  return (
    <div className="studio">
      <title>{`${messages.instancesTitle} · PSIM Studio`}</title>
      {isCustodian && (
        <Link to={buildTraceLink(first.trace_id)}>{messages.backToTrace}</Link>
      )}
      <h1>
        {messages.instancesTitle}{" "}
        <small className="muted">
          <code title={manifestId}>{shortenId(manifestId)}</code>
        </small>
      </h1>
      <DetectionSection
        api={api}
        manifestId={manifestId}
        isCustodian={isCustodian}
        shown={first.detection.detection_rev}
      />
      <section aria-labelledby="instances-title">
        <h2 id="instances-title">{messages.instancesTitle}</h2>
        <div className="filters">
          <label>
            {messages.variant}
            <VariantSelect
              api={api}
              manifestId={manifestId}
              shown={first.detection.detection_rev}
              value={filter.variant}
              onChange={(value) => {
                change("variant", value);
              }}
            />
          </label>
          <label>
            {messages.outcome}
            <select
              value={filter.outcome}
              onChange={(event) => {
                change("outcome", event.target.value);
              }}
            >
              <option value="">{messages.anyOutcome}</option>
              {OUTCOME_CLASSES.map((item) => (
                <option key={item} value={item}>
                  {messages[`outcome${item}`]}
                </option>
              ))}
            </select>
          </label>
          <label>
            <input
              type="checkbox"
              checked={filter.min_confidence === 0}
              onChange={(event) => {
                change("all", event.target.checked ? "1" : null);
              }}
            />
            {messages.showCandidates}
          </label>
        </div>
        <InstanceTable
          manifestId={manifestId}
          instances={instances.data?.pages.flatMap((page) => page.items) ?? []}
          proposed={first.proposed}
          packs={packs ?? []}
        />
        <MoreButton {...instances} />
      </section>
      <UETable
        api={api}
        manifestId={manifestId}
        correlation={first.detection.inputs.correlation_rev}
      />
    </div>
  );
}

function useDetections(api: ApiClient, manifestId: string) {
  return useInfiniteQuery({
    queryKey: ["detections", manifestId],
    queryFn: ({ pageParam }) => listDetections(api, manifestId, pageParam),
    initialPageParam: null as string | null,
    getNextPageParam: (page) => page.next_cursor,
  });
}

interface VariantSelectProps {
  api: ApiClient;
  manifestId: string;
  /** The run whose variants are in the list. */
  shown: string;
  value: string;
  onChange: (value: string) => void;
}

function VariantSelect(props: VariantSelectProps) {
  const messages = useReviewMessages();
  const { data } = useDetections(props.api, props.manifestId);
  const run = data?.pages
    .flatMap((page) => page.items)
    .find((item) => item.detection_rev === props.shown);
  const variants = new Set(Object.keys(run?.variants ?? {}));
  if (props.value !== "") {
    variants.add(props.value);
  }
  return (
    <select
      value={props.value}
      onChange={(event) => {
        props.onChange(event.target.value);
      }}
    >
      <option value="">{messages.anyVariant}</option>
      {[...variants].map((item) => (
        <option key={item}>{item}</option>
      ))}
    </select>
  );
}

interface DetectionSectionProps extends ManifestPageProps {
  /** The run that the lists on the page come from. */
  shown: string;
}

/** The runs of S6, because an old pack points to an old one (AD-21). */
function DetectionSection(props: DetectionSectionProps) {
  const { api, manifestId, isCustodian, shown } = props;
  const messages = useReviewMessages();
  const runs = useDetections(api, manifestId);
  const job = usePageJob([
    ["detections", manifestId],
    ["instances", manifestId],
    ["ues", manifestId],
    ["manifests"],
  ]);
  const detect = useMutation({
    mutationFn: () => detectAgain(api, manifestId),
    onSuccess: job.start,
  });
  const lines = runs.data?.pages.flatMap((page) => page.items);
  const shownLine = lines?.find((line) => line.detection_rev === shown);
  return (
    <section aria-labelledby="runs-title">
      <h2 id="runs-title">{messages.runsTitle}</h2>
      <p className="muted">{messages.runsHint}</p>
      {shownLine && !shownLine.is_current && (
        <p className="notice">{messages.notCurrent}</p>
      )}
      {lines ? (
        <DetectionTable manifestId={manifestId} lines={lines} shown={shown} />
      ) : (
        <Waiting error={runs.error} refetch={runs.refetch} />
      )}
      <MoreButton {...runs} />
      {isCustodian && (
        <button
          type="button"
          disabled={detect.isPending || job.isRunning}
          onClick={() => {
            detect.mutate();
          }}
        >
          {messages.detectAgain}
        </button>
      )}
      {detect.error && <ApiProblem error={detect.error} />}
      {job.jobId !== null && (
        <JobProgress
          key={job.jobId}
          api={api}
          jobId={job.jobId}
          stages={STAGES}
          onOver={job.finish}
        />
      )}
    </section>
  );
}

interface DetectionTableProps {
  manifestId: string;
  lines: readonly DetectionLine[];
  shown: string;
}

function DetectionTable({ manifestId, lines, shown }: DetectionTableProps) {
  const messages = useReviewMessages();
  const { none, instances } = useStudioMessages();
  const formats = useFormats();
  return (
    <div className="table-box">
      <table aria-labelledby="runs-title">
        <thead>
          <tr>
            <th>{messages.run}</th>
            <th>{messages.detectedAt}</th>
            <th>{messages.signatures}</th>
            <th>{instances}</th>
            <th />
          </tr>
        </thead>
        <tbody>
          {lines.map((line) => (
            <tr key={line.detection_rev}>
              <td>
                <code>{line.detection_rev}</code>{" "}
                {line.is_current && (
                  <span className="tag">{messages.current}</span>
                )}
              </td>
              <td>
                {line.detected_at === null
                  ? messages.timeUnknown
                  : formats.time(line.detected_at)}
              </td>
              <td>
                <code>{line.signature_rev}</code>
              </td>
              <td>
                {Object.entries(line.variants)
                  .map(([variant, count]) => `${variant} × ${String(count)}`)
                  .join(", ") || none}
              </td>
              <td>
                {line.detection_rev === shown ? (
                  messages.shownRun
                ) : (
                  <Link
                    to={
                      line.is_current
                        ? buildManifestLink(manifestId)
                        : `${buildManifestLink(manifestId)}?run=${line.detection_rev}`
                    }
                  >
                    {messages.showRun}
                  </Link>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

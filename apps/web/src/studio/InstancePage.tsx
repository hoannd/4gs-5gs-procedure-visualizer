import { useInfiniteQuery, useMutation, useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { Link, useNavigate } from "react-router";

import type { ApiClient } from "../data/api-client";
import type { StaticDataSource } from "../data/static-data-source";
import {
  bindInstance,
  createInstance,
  listInstances,
  listTimeline,
  listTracePacks,
  readInstance,
} from "../data/studio-api";
import type { ProcedureInstance, Stage } from "../schema/api.gen";
import { describeOutcome } from "../ui/outcome";
import { ApiProblem } from "./ApiProblem";
import { useFormats } from "./format";
import { Confidence, describeCoverage, PackLinks } from "./InstanceTable";
import { JobProgress } from "./JobProgress";
import { MoreButton, Waiting } from "./ListParts";
import { widenRange } from "./outcome";
import { useReviewMessages } from "./review-messages";
import { useActiveVariants } from "./ScenarioFrame";
import {
  buildBindingSetLink,
  buildInstanceLink,
  buildManifestLink,
  buildUELink,
  getNumber,
} from "./studio-links";
import { TimelineTable } from "./TimelineTable";
import { usePageJob } from "./use-job";

const STAGES: readonly Stage[] = ["bind", "detail"];
// The messages around the instance help a person to see where it starts.
const CONTEXT_NS = 2_000_000_000;

interface InstancePageProps {
  api: ApiClient;
  files: StaticDataSource;
  manifestId: string;
  instanceId: string;
  isCustodian: boolean;
}

/** One instance: its messages between the others of the UE, and S7. */
export function InstancePage(props: InstancePageProps) {
  const { api, instanceId } = props;
  const { data, error, refetch } = useQuery({
    queryKey: ["instance", instanceId],
    queryFn: () => readInstance(api, instanceId),
    // An instance never changes.
    staleTime: Infinity,
  });
  return data ? (
    <LoadedInstance {...props} instance={data} />
  ) : (
    <Waiting error={error} refetch={refetch} />
  );
}

interface LoadedInstanceProps extends InstancePageProps {
  instance: ProcedureInstance;
}

function LoadedInstance(props: LoadedInstanceProps) {
  const { api, manifestId, instance, isCustodian } = props;
  const messages = useReviewMessages();
  const formats = useFormats();
  const range = widenRange(instance.t_start, instance.t_end, CONTEXT_NS);
  const timeline = useInfiniteQuery({
    queryKey: ["timeline", instance.ue_id, range],
    queryFn: ({ pageParam }) =>
      listTimeline(api, instance.ue_id, { interface: "", ...range }, pageParam),
    initialPageParam: null as string | null,
    getNextPageParam: (page) => page.next_cursor,
  });
  const items = timeline.data?.pages.flatMap((page) => page.items);
  const isManual = instance.origin === "manual";
  return (
    <div className="studio">
      <title>{`${instance.variant_key} · PSIM Studio`}</title>
      <Link to={buildManifestLink(manifestId)}>{messages.backToManifest}</Link>
      <h1>
        {instance.variant_key}{" "}
        <small className="muted">
          {describeOutcome(instance.outcome, messages)}
        </small>
      </h1>
      <dl className="facts">
        <dt>UE</dt>
        <dd>
          <Link to={buildUELink(manifestId, instance.ue_id)}>
            {`UE ${getNumber(instance.ue_id)}`}
          </Link>
        </dd>
        <dt>{messages.start}</dt>
        <dd>
          {formats.traceTime(instance.t_start)},{" "}
          {formats.duration(instance.t_end - instance.t_start)}
        </dd>
        <dt>{messages.confidence}</dt>
        <dd>
          <Confidence instance={instance} />
        </dd>
        {!isManual && (
          <>
            <dt>{messages.coverage}</dt>
            <dd>{describeCoverage(instance, messages)}</dd>
          </>
        )}
      </dl>
      <InstancePacks {...props} />
      {isCustodian && <BindPanel key={instance.instance_id} {...props} />}
      <section aria-labelledby="timeline-title">
        <h2 id="timeline-title">{messages.timelineTitle}</h2>
        {!isManual && <p className="muted">{messages.matchedHint}</p>}
        {items ? (
          <TimelineTable
            titleId="timeline-title"
            items={items}
            matched={
              new Set(instance.message_keys.map((item) => item.message_key))
            }
          />
        ) : (
          <Waiting error={timeline.error} refetch={timeline.refetch} />
        )}
        <MoreButton {...timeline} />
      </section>
    </div>
  );
}

/** Whether somebody used this instance already. */
function InstancePacks({ api, manifestId, instance }: LoadedInstanceProps) {
  const messages = useReviewMessages();
  const { data: packs } = useQuery({
    queryKey: ["instance-packs", instance.instance_id],
    queryFn: async () => {
      const page = await listInstances(
        api,
        manifestId,
        {
          detection: instance.detection_rev,
          variant: instance.variant_key,
          outcome: "",
          min_confidence: 0,
        },
        null,
      );
      return listTracePacks(api, page.trace_id);
    },
  });
  const own = (packs ?? []).filter(
    ({ pack }) => pack.instance_id === instance.instance_id,
  );
  return (
    own.length > 0 && (
      <section>
        <h2>{messages.packsOfInstance}</h2>
        <PackLinks packs={own} />
      </section>
    )
  );
}

/** Choose the variant, and start S7 and S8. */
function BindPanel(props: LoadedInstanceProps) {
  const { api, files, manifestId, instance } = props;
  const messages = useReviewMessages();
  const navigate = useNavigate();
  const [variantKey, setVariantKey] = useState(instance.variant_key);
  const job = usePageJob([["binding-set"]]);
  const { data: active } = useActiveVariants(files);
  const isMissing =
    active !== undefined && !active.some((item) => item.variant === variantKey);
  const isOther = variantKey !== instance.variant_key;
  const bind = useMutation({
    mutationFn: async () => {
      let target = instance;
      if (isOther) {
        // S7 always uses the variant of the instance.
        const { start, end } = widenRange(instance.t_start, instance.t_end);
        target = await createInstance(api, {
          ue_id: instance.ue_id,
          variant_key: variantKey,
          t_start: start,
          t_end: end,
          outcome: instance.outcome,
        });
      }
      return {
        target,
        started: await bindInstance(api, target.instance_id),
      };
    },
    onSuccess: async ({ target, started }) => {
      if (isOther) {
        await navigate(
          `${buildInstanceLink(manifestId, target.instance_id)}?job=${String(started.job_id)}`,
        );
      } else {
        job.start(started);
      }
    },
  });
  const variants = [
    instance.variant_key,
    ...(instance.alternatives ?? []).map((item) => item.variant_key),
  ];
  return (
    <section className="panel" aria-labelledby="bind-title">
      <h2 id="bind-title">{messages.bindTitle}</h2>
      <p className="muted">{messages.bindHint}</p>
      <div className="filters">
        <label>
          {messages.variantToBind}
          <select
            value={variantKey}
            onChange={(event) => {
              setVariantKey(event.target.value);
            }}
          >
            {variants.map((item) => (
              <option key={item}>{item}</option>
            ))}
          </select>
        </label>
        <button
          type="button"
          className="main-action"
          disabled={isMissing || bind.isPending || job.isRunning}
          onClick={() => {
            bind.mutate();
          }}
        >
          {messages.bind}
        </button>
      </div>
      {isMissing && <p className="notice">{messages.notInContent}</p>}
      {isOther && !isMissing && <p>{messages.otherVariantHint}</p>}
      {bind.error && <ApiProblem error={bind.error} />}
      {job.jobId !== null && (
        <JobProgress
          key={job.jobId}
          api={api}
          jobId={job.jobId}
          stages={STAGES}
          onOver={job.finish}
        >
          {(chain) => {
            const bindingSetId = chain.find(
              (item) => item.stage === "bind",
            )?.result;
            return (
              bindingSetId && (
                <Link to={buildBindingSetLink(bindingSetId)}>
                  {messages.openBindings}
                </Link>
              )
            );
          }}
        </JobProgress>
      )}
    </section>
  );
}

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router";

import type { ApiClient } from "../data/api-client";
import {
  describeBindingSet,
  makeBindingSetSource,
} from "../data/review-data-source";
import {
  listTracePacks,
  readBindingSet,
  submitBindingSet,
} from "../data/studio-api";
import type {
  BindingSetView,
  PackLine,
  PersonView,
  Stage,
} from "../schema/api.gen";
import type { BuiltVariant } from "../schema/built-content-1.gen";
import { describeOutcome } from "../ui/outcome";
import { ApiProblem } from "./ApiProblem";
import { ApprovalForm } from "./ApprovalForm";
import { useFormats } from "./format";
import { JobProgress } from "./JobProgress";
import { Waiting } from "./ListParts";
import { ReturnForm } from "./ReturnForm";
import { useReviewMessages } from "./review-messages";
import { ScenarioFrame, type StudioContent, useVariant } from "./ScenarioFrame";
import {
  buildBindingSetLink,
  buildInstanceLink,
  buildPackLink,
} from "./studio-links";
import { usePageJob } from "./use-job";
import { WorkList } from "./WorkList";

const STAGES: readonly Stage[] = ["publish"];

interface BindingSetPageProps {
  api: ApiClient;
  content: StudioContent;
  person: PersonView;
  bindingSetId: string;
  screenKey: string | undefined;
}

/** The bindings of one instance on the diagram, and their review (E.5.6). */
export function BindingSetPage(props: BindingSetPageProps) {
  const { api, content, bindingSetId } = props;
  const messages = useReviewMessages();
  const set = useQuery({
    queryKey: ["binding-set", bindingSetId],
    queryFn: () => readBindingSet(api, bindingSetId),
  });
  const traceId = set.data?.trace_id;
  const packs = useQuery({
    queryKey: ["trace-packs", traceId],
    queryFn: () => listTracePacks(api, traceId ?? ""),
    enabled: traceId !== undefined,
  });
  const variant = useVariant(
    content.files,
    set.data?.content_rev,
    set.data?.instance.variant_key,
  );
  if (set.data && packs.data && variant.data !== undefined) {
    return variant.data === null ? (
      <p className="notice">{messages.noVariant}</p>
    ) : (
      <LoadedBindingSet
        {...props}
        set={set.data}
        // The last one, because a set can come back after a withdrawal.
        pack={findActivePack(packs.data, set.data)}
        variant={variant.data}
      />
    );
  }
  return (
    <Waiting
      error={set.error ?? packs.error ?? variant.error}
      refetch={() =>
        Promise.all([set.refetch(), packs.refetch(), variant.refetch()])
      }
    />
  );
}

function findActivePack(
  packs: readonly PackLine[],
  set: BindingSetView,
): PackLine | null {
  return (
    packs.find(
      ({ pack }) =>
        pack.instance_id === set.instance.instance_id &&
        pack.content_rev === set.content_rev &&
        pack.status !== "withdrawn",
    ) ?? null
  );
}

interface LoadedBindingSetProps extends BindingSetPageProps {
  set: BindingSetView;
  /** The pack that was made of these bindings and is still there. */
  pack: PackLine | null;
  variant: BuiltVariant;
}

function LoadedBindingSet(props: LoadedBindingSetProps) {
  const { api, content, person, bindingSetId, screenKey, set, pack } = props;
  const { variant } = props;
  const messages = useReviewMessages();
  const [searchParams] = useSearchParams();
  const job = usePageJob([
    ["binding-set", bindingSetId],
    ["trace-packs"],
    ["instance-packs"],
    ["packs"],
    ["reviews"],
  ]);
  const source = useMemo(
    () => makeBindingSetSource(api, content.files, set),
    [api, content.files, set],
  );
  const description = useMemo(() => describeBindingSet(set), [set]);

  // A step counts as seen only after its message was on the page.
  const [opened, setOpened] = useState<ReadonlySet<string>>(new Set());
  const step = searchParams.get("step");
  const openStep = `${variant.variant}/${screenKey ?? ""}/${step ?? ""}`;
  if (openStep in set.steps_to_confirm && !opened.has(openStep)) {
    setOpened(new Set([...opened, openStep]));
  }

  const path = buildBindingSetLink(bindingSetId);
  const state = set.review?.state ?? null;
  const isReviewer = person.roles.includes("reviewer");
  const canDecide = isReviewer && !job.isRunning;
  const canReturn = state === "submitted" || pack?.pack.status === "approved";
  return (
    <div className="studio">
      <title>{`${messages.bindingsTitle} ${variant.variant} · PSIM Studio`}</title>
      <Link to={buildInstanceLink(set.manifest_id, set.instance.instance_id)}>
        {messages.backToInstance}
      </Link>
      <ReviewFacts set={set} />
      {pack && (
        <p>
          {messages.packMade}{" "}
          <Link to={buildPackLink(pack.pack.pack_id)}>{pack.pack.pack_id}</Link>
          {`, ${messages[`pack${pack.pack.status}`]}`}
        </p>
      )}
      {job.jobId !== null && (
        <JobProgress
          key={job.jobId}
          api={api}
          jobId={job.jobId}
          stages={STAGES}
          onOver={job.finish}
        />
      )}
      <div className="review-layout">
        <div className="review-side">
          {state === "submitted" && canDecide ? (
            <ApprovalForm
              // A new submission starts with an empty checklist.
              key={set.review?.submitted_at}
              api={api}
              person={person}
              set={set}
              variant={variant}
              path={path}
              opened={opened}
              onDecided={job.start}
            />
          ) : (
            <WorkList set={set} variant={variant} path={path} />
          )}
          {canDecide && canReturn && (
            <ReturnForm
              api={api}
              bindingSetId={bindingSetId}
              hasPack={pack !== null}
              onDecided={job.start}
            />
          )}
          {state === "submitted" && !isReviewer && (
            <p className="panel">{messages.waitsForReviewer}</p>
          )}
          {state !== "submitted" &&
            pack === null &&
            person.roles.includes("trace_custodian") && (
              <SubmitPanel api={api} bindingSetId={bindingSetId} />
            )}
        </div>
        <div className="review-diagram">
          <ScenarioFrame
            content={content}
            source={source}
            pack={description}
            variant={variant}
            screenKey={screenKey}
            path={path}
          />
        </div>
      </div>
    </div>
  );
}

function ReviewFacts({ set }: { set: BindingSetView }) {
  const messages = useReviewMessages();
  const formats = useFormats();
  const { review, instance } = set;
  return (
    <>
      <h1>
        {messages.bindingsTitle} {instance.variant_key}{" "}
        <small className="muted">
          {describeOutcome(instance.outcome, messages)}
        </small>
      </h1>
      <dl className="facts">
        <dt>{messages.reviewState}</dt>
        <dd>{messages[`review${review?.state ?? "none"}`]}</dd>
        {review && (
          <>
            <dt>{messages.preparedBy}</dt>
            <dd>{review.prepared_by.name ?? review.prepared_by.subject}</dd>
            <dt>{messages.submittedAt}</dt>
            <dd>{formats.time(review.submitted_at)}</dd>
          </>
        )}
        <dt>{messages.contentRev}</dt>
        <dd>
          <code>{set.content_rev}</code>
        </dd>
      </dl>
      {review?.state === "returned" && (
        <div className="notice">
          <strong>{messages.returnedBecause}</strong>
          <p>{review.comment}</p>
        </div>
      )}
    </>
  );
}

function SubmitPanel(props: { api: ApiClient; bindingSetId: string }) {
  const { api, bindingSetId } = props;
  const messages = useReviewMessages();
  const client = useQueryClient();
  const submit = useMutation({
    mutationFn: () => submitBindingSet(api, bindingSetId),
    onSuccess: (set) => {
      client.setQueryData(["binding-set", bindingSetId], set);
      void client.invalidateQueries({ queryKey: ["reviews"] });
    },
  });
  return (
    <section className="panel">
      <p className="muted">{messages.submitHint}</p>
      {submit.error && <ApiProblem error={submit.error} />}
      <button
        type="button"
        className="main-action"
        disabled={submit.isPending}
        onClick={() => {
          submit.mutate();
        }}
      >
        {messages.submit}
      </button>
    </section>
  );
}

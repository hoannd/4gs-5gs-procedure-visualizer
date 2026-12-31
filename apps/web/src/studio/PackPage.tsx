import { useMutation, useQuery } from "@tanstack/react-query";
import { useMemo, useState } from "react";
import { Link } from "react-router";

import type { ApiClient } from "../data/api-client";
import { makePackSource } from "../data/review-data-source";
import { decidePack, readPack } from "../data/studio-api";
import type { JobView, PackLine, PersonView, Stage } from "../schema/api.gen";
import type { BuiltVariant } from "../schema/built-content-1.gen";
import type { IndexedPack } from "../schema/evidence-pack-1.gen";
import { describeOutcome } from "../ui/outcome";
import { ApiProblem } from "./ApiProblem";
import { useFormats } from "./format";
import { JobProgress } from "./JobProgress";
import { Waiting } from "./ListParts";
import { useReviewMessages } from "./review-messages";
import { ScenarioFrame, type StudioContent, useVariant } from "./ScenarioFrame";
import { buildBindingSetLink, buildPackLink } from "./studio-links";
import { usePageJob } from "./use-job";

const STAGES: readonly Stage[] = ["publish"];

interface PackPageProps {
  api: ApiClient;
  content: StudioContent;
  person: PersonView;
  packId: string;
  screenKey: string | undefined;
}

/** One pack: a preview, and the decisions about its publication (E.5.6). */
export function PackPage(props: PackPageProps) {
  const { api, content, person, packId } = props;
  const messages = useReviewMessages();
  const { data, error, refetch } = useQuery({
    queryKey: ["pack", packId],
    queryFn: () => readPack(api, packId),
  });
  const job = usePageJob([
    ["pack", packId],
    ["packs"],
    ["trace-packs"],
    ["instance-packs"],
    ["binding-set"],
    // The Viewer in this browser tab shows the change at once.
    ["publication"],
  ]);
  const variant = useVariant(
    content.files,
    data?.pack.content_rev,
    data?.variant_key,
  );
  if (!data) {
    return <Waiting error={error} refetch={refetch} />;
  }
  const { pack } = data;
  return (
    <div className="studio">
      <title>{`${pack.pack_id} · PSIM Studio`}</title>
      <Link to="/studio/packs">{messages.packsTitle}</Link>
      <PackFacts line={data} />
      {job.jobId !== null && (
        <JobProgress
          key={job.jobId}
          api={api}
          jobId={job.jobId}
          stages={STAGES}
          onOver={job.finish}
        />
      )}
      {person.roles.includes("reviewer") && !job.isRunning && (
        <Decisions
          // After a decision, the forms start again.
          key={`${pack.status} ${String(data.is_default)}`}
          api={api}
          line={data}
          variant={variant.data}
          onDecided={job.start}
        />
      )}
      {pack.status === "withdrawn" ? (
        <p className="notice">{messages.withdrawnHint}</p>
      ) : variant.data ? (
        <Preview {...props} line={data} variant={variant.data} />
      ) : variant.data === null ? (
        <p className="notice">{messages.noVariant}</p>
      ) : (
        <Waiting error={variant.error} refetch={variant.refetch} />
      )}
    </div>
  );
}

function PackFacts({ line }: { line: PackLine }) {
  const messages = useReviewMessages();
  const formats = useFormats();
  const { pack } = line;
  return (
    <>
      <h1>{pack.pack_id}</h1>
      <dl className="facts">
        <dt>{messages.variant}</dt>
        <dd>
          {line.variant_key ?? messages.unknownVariant}
          {line.outcome && `, ${describeOutcome(line.outcome, messages)}`}
        </dd>
        <dt>{messages.packStatus}</dt>
        <dd>
          {messages[`pack${pack.status}`]}{" "}
          {line.is_default && <span className="tag">{messages.isDefault}</span>}
        </dd>
        <dt>{messages.label}</dt>
        <dd>{line.label ?? messages.noLabel}</dd>
        <dt>{messages.preparedBy}</dt>
        <dd>{pack.prepared_by}</dd>
        <dt>{messages.approvedBy}</dt>
        <dd>
          {pack.approved_by}, {formats.time(pack.approved_at)}
        </dd>
      </dl>
      {line.variant_key !== null && (
        <p>
          <Link
            to={buildBindingSetLink(`${pack.instance_id}@${pack.content_rev}`)}
          >
            {messages.openBindingSet}
          </Link>
        </p>
      )}
    </>
  );
}

interface PreviewProps extends PackPageProps {
  line: PackLine;
  variant: BuiltVariant;
}

function Preview(props: PreviewProps) {
  const { api, content, screenKey, line, variant } = props;
  const messages = useReviewMessages();
  const { pack, outcome, label } = line;
  const source = useMemo(
    () => makePackSource(api, content.files),
    [api, content.files],
  );
  const description = useMemo<IndexedPack>(
    () => ({
      pack_id: pack.pack_id,
      outcome: outcome ?? "",
      privacy_profile: pack.privacy_profile,
      content_rev: pack.content_rev,
      counts: {},
      ...(label !== null && { label }),
    }),
    [pack, outcome, label],
  );
  return (
    <section className="preview" aria-labelledby="preview-title">
      <h2 id="preview-title">{messages.previewTitle}</h2>
      <p className={pack.privacy_profile === "raw" ? "notice" : "muted"}>
        {pack.privacy_profile === "raw"
          ? messages.rawPreviewHint
          : messages.previewHint}
      </p>
      <ScenarioFrame
        content={content}
        source={source}
        pack={description}
        variant={variant}
        screenKey={screenKey}
        path={buildPackLink(pack.pack_id)}
      />
    </section>
  );
}

interface DecisionsProps {
  api: ApiClient;
  line: PackLine;
  variant: BuiltVariant | null | undefined;
  onDecided: (job: JobView) => void;
}

function Decisions({ api, line, variant, onDecided }: DecisionsProps) {
  const messages = useReviewMessages();
  const { pack } = line;
  const makeDefault = useMutation({
    mutationFn: () => decidePack(api, pack.pack_id, "default"),
    onSuccess: onDecided,
  });
  const isPublic = pack.status === "published" || pack.status === "superseded";
  const firstKey = variant?.screens[0]?.key;
  return (
    <>
      {pack.status === "approved" &&
        (pack.privacy_profile === "raw" ? (
          <p className="notice">{messages.rawHint}</p>
        ) : (
          <PublishForm api={api} packId={pack.pack_id} onDecided={onDecided} />
        ))}
      {isPublic && line.variant_key !== null && (
        <div className="actions">
          {firstKey !== undefined && (
            <Link
              to={`/s/${line.variant_key}/${firstKey}?pack=${pack.pack_id}`}
            >
              {messages.openInViewer}
            </Link>
          )}
          {!line.is_default && pack.status === "published" && (
            <button
              type="button"
              disabled={makeDefault.isPending}
              onClick={() => {
                makeDefault.mutate();
              }}
            >
              {messages.setDefault}
            </button>
          )}
        </div>
      )}
      {makeDefault.error && <ApiProblem error={makeDefault.error} />}
      {isPublic && (
        <WithdrawForm api={api} packId={pack.pack_id} onDecided={onDecided} />
      )}
    </>
  );
}

interface DecisionFormProps {
  api: ApiClient;
  packId: string;
  onDecided: (job: JobView) => void;
}

function PublishForm({ api, packId, onDecided }: DecisionFormProps) {
  const messages = useReviewMessages();
  const [label, setLabel] = useState("");
  const [isDefault, setIsDefault] = useState(false);
  const publish = useMutation({
    mutationFn: () =>
      decidePack(api, packId, "publish", {
        label: label.trim() || null,
        make_default: isDefault,
      }),
    onSuccess: onDecided,
  });
  return (
    <section className="panel" aria-labelledby="publish-title">
      <h2 id="publish-title">{messages.publishTitle}</h2>
      <div className="filters">
        <label>
          {messages.label}
          <input
            value={label}
            placeholder={messages.labelHint}
            maxLength={100}
            onChange={(event) => {
              setLabel(event.target.value);
            }}
          />
        </label>
        <label>
          <input
            type="checkbox"
            checked={isDefault}
            onChange={(event) => {
              setIsDefault(event.target.checked);
            }}
          />
          {messages.makeDefault}
        </label>
        <button
          type="button"
          className="main-action"
          disabled={publish.isPending}
          onClick={() => {
            publish.mutate();
          }}
        >
          {messages.publish}
        </button>
      </div>
      {publish.error && <ApiProblem error={publish.error} />}
    </section>
  );
}

function WithdrawForm({ api, packId, onDecided }: DecisionFormProps) {
  const messages = useReviewMessages();
  const [reason, setReason] = useState("");
  const withdraw = useMutation({
    mutationFn: () =>
      decidePack(api, packId, "withdraw", { reason: reason.trim() }),
    onSuccess: onDecided,
  });
  return (
    <details className="panel">
      <summary>{messages.withdrawTitle}</summary>
      <p>{messages.withdrawHint}</p>
      <div className="filters">
        <label>
          {messages.withdrawReason}
          <input
            value={reason}
            maxLength={500}
            onChange={(event) => {
              setReason(event.target.value);
            }}
          />
        </label>
        <button
          type="button"
          disabled={reason.trim() === "" || withdraw.isPending}
          onClick={() => {
            withdraw.mutate();
          }}
        >
          {messages.withdraw}
        </button>
      </div>
      {withdraw.error && <ApiProblem error={withdraw.error} />}
    </details>
  );
}

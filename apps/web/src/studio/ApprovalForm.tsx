import { useMutation } from "@tanstack/react-query";
import { type ReactNode, useState } from "react";

import type { ApiClient } from "../data/api-client";
import { approveBindingSet } from "../data/studio-api";
import type {
  BindingSetView,
  JobView,
  PersonView,
  PrivacyProfile,
  ReviewCheck,
} from "../schema/api.gen";
import type { BuiltVariant } from "../schema/built-content-1.gen";
import { useTranslation } from "../ui/messages";
import { describeOutcome } from "../ui/outcome";
import { ApiProblem } from "./ApiProblem";
import { Confidence } from "./InstanceTable";
import { useReviewMessages } from "./review-messages";
import { nameStep } from "./step-names";
import { fillIn } from "./studio-messages";
import { RoleList, StepsToConfirm } from "./WorkList";

// The order of table C8-5.
const CHECKS = [
  "variant",
  "weak_bindings",
  "roles",
  "missing_packets",
  "nas_algorithms",
  "annotations",
  "privacy_profile",
  "outcome",
] as const satisfies readonly ReviewCheck[];
const PROFILES = [
  "pseudonymized",
  "raw",
] as const satisfies readonly PrivacyProfile[];

interface ApprovalFormProps {
  api: ApiClient;
  person: PersonView;
  set: BindingSetView;
  variant: BuiltVariant;
  /** The address of the binding set. */
  path: string;
  /** The steps whose message was on the page. */
  opened: ReadonlySet<string>;
  onDecided: (job: JobView) => void;
}

/** The checklist of the reviewer. The button waits for the last mark. */
export function ApprovalForm(props: ApprovalFormProps) {
  const { api, person, set, opened, onDecided } = props;
  const messages = useReviewMessages();
  const [checks, setChecks] = useState<ReadonlySet<ReviewCheck>>(new Set());
  const [seen, setSeen] = useState<ReadonlySet<string>>(new Set());
  const [profile, setProfile] = useState<PrivacyProfile>("pseudonymized");
  const [reason, setReason] = useState("");
  const approve = useMutation({
    mutationFn: () =>
      approveBindingSet(api, set.binding_set_id, {
        checks: CHECKS.filter((item) => checks.has(item)),
        confirmed_steps: [...seen],
        privacy_profile: profile,
        ...(profile === "raw" && { raw_reason: reason.trim() }),
      }),
    onSuccess: onDecided,
  });
  const steps = Object.keys(set.steps_to_confirm);
  const missing =
    CHECKS.length -
    checks.size +
    steps.filter((item) => !seen.has(item)).length;
  const isReady =
    missing === 0 && (profile === "pseudonymized" || reason.trim() !== "");
  const isOwn = set.review?.prepared_by.subject === person.subject;

  const details: Record<(typeof CHECKS)[number], ReactNode> = {
    variant: (
      <p>
        {set.instance.variant_key} · <Confidence instance={set.instance} />
      </p>
    ),
    weak_bindings: (
      <StepsToConfirm
        {...props}
        renderMark={(stepId, name) => (
          <label title={opened.has(stepId) ? undefined : messages.openFirst}>
            <input
              type="checkbox"
              aria-label={fillIn(messages.seenOf, name)}
              disabled={!opened.has(stepId)}
              checked={seen.has(stepId)}
              onChange={() => {
                setSeen(toggle(seen, stepId));
              }}
            />
            {messages.seen}
          </label>
        )}
      />
    ),
    roles: <RoleList set={set} />,
    missing_packets: <MissingPackets {...props} />,
    nas_algorithms: <Algorithms set={set} />,
    annotations: <p>{messages.noAnnotations}</p>,
    privacy_profile: (
      <>
        {PROFILES.map((item) => (
          <label key={item}>
            <input
              type="radio"
              name="privacy-profile"
              checked={profile === item}
              onChange={() => {
                setProfile(item);
              }}
            />
            {messages[`profile${item}`]}
          </label>
        ))}
        {profile === "raw" && (
          <>
            <p className="notice">{messages.rawHint}</p>
            <label>
              {messages.rawReason}
              <input
                value={reason}
                maxLength={500}
                onChange={(event) => {
                  setReason(event.target.value);
                }}
              />
            </label>
          </>
        )}
      </>
    ),
    outcome: <p>{describeOutcome(set.instance.outcome, messages)}</p>,
  };
  return (
    <section className="panel checklist" aria-labelledby="checks-title">
      <h2 id="checks-title">{messages.checksTitle}</h2>
      <ol>
        {CHECKS.map((item) => (
          <li key={item}>
            <label className="check">
              <input
                type="checkbox"
                checked={checks.has(item)}
                onChange={() => {
                  setChecks(toggle(checks, item));
                }}
              />
              {messages[`check${item}`]}
            </label>
            {details[item]}
          </li>
        ))}
      </ol>
      {isOwn && <p className="notice">{messages.selfApproval}</p>}
      {approve.error && <ApiProblem error={approve.error} />}
      <button
        type="button"
        className="main-action"
        disabled={!isReady || approve.isPending}
        onClick={() => {
          approve.mutate();
        }}
      >
        {messages.approve}
      </button>
      {missing > 0 && (
        <p className="muted">{fillIn(messages.approveMissing, missing)}</p>
      )}
    </section>
  );
}

function toggle<Item>(items: ReadonlySet<Item>, item: Item): Set<Item> {
  const next = new Set(items);
  if (!next.delete(item)) {
    next.add(item);
  }
  return next;
}

function MissingPackets({ set, variant }: ApprovalFormProps) {
  const messages = useReviewMessages();
  const { pickText } = useTranslation();
  const steps = Object.entries(set.missing_packets);
  return steps.length === 0 ? (
    <p>{messages.noMissing}</p>
  ) : (
    <ul className="plain">
      {steps.map(([stepId, reason]) => (
        <li key={stepId}>
          {nameStep(stepId, variant, pickText).text}
          <div className="muted">
            <code>{reason}</code>
          </div>
        </li>
      ))}
    </ul>
  );
}

function Algorithms({ set }: { set: BindingSetView }) {
  const messages = useReviewMessages();
  return set.nas_contexts.length === 0 ? (
    <p>{messages.noAlgorithms}</p>
  ) : (
    <ul className="plain">
      {set.nas_contexts.map((item) => (
        <li key={item.context}>
          {fillIn(
            messages.algorithmLine,
            [item.ciphering, item.integrity].filter(Boolean).join(", "),
            item.deciphered,
            item.ciphered,
          )}
        </li>
      ))}
    </ul>
  );
}

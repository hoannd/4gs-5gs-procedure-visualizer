import { Link } from "react-router";

import type {
  InstanceConfidence,
  PackLine,
  ProcedureInstance,
  RankedInstanceView,
} from "../schema/api.gen";
import { describeOutcome } from "../ui/outcome";
import { useFormats } from "./format";
import { getLevel } from "./outcome";
import { type ReviewMessages, useReviewMessages } from "./review-messages";
import {
  buildInstanceLink,
  buildPackLink,
  buildUELink,
  getNumber,
} from "./studio-links";
import { fillIn, useStudioMessages } from "./studio-messages";

interface InstanceTableProps {
  manifestId: string;
  instances: readonly RankedInstanceView[];
  /** The instance to open at once, if PSIM is sure. */
  proposed: string | null;
  packs: readonly PackLine[];
}

/** The columns of table E5-4, each for one question of the custodian. */
export function InstanceTable(props: InstanceTableProps) {
  const { manifestId, instances, proposed, packs } = props;
  const messages = useReviewMessages();
  const { notYet } = useStudioMessages();
  const formats = useFormats();
  if (instances.length === 0) {
    return <p>{messages.noInstances}</p>;
  }
  return (
    <div className="table-box">
      <table aria-labelledby="instances-title">
        <thead>
          <tr>
            <th>{messages.variant}</th>
            <th>{messages.outcome}</th>
            <th>{messages.confidence}</th>
            <th>{messages.coverage}</th>
            <th className="number">{messages.expectedSteps}</th>
            <th className="number">{messages.unreadable}</th>
            <th>UE</th>
            <th>{messages.start}</th>
            <th className="number">{messages.length}</th>
            <th>{messages.used}</th>
          </tr>
        </thead>
        <tbody>
          {instances.map(({ instance, expected_steps: steps }) => (
            <tr key={instance.instance_id}>
              <td>
                <Link to={buildInstanceLink(manifestId, instance.instance_id)}>
                  {instance.variant_key}
                </Link>{" "}
                {instance.instance_id === proposed && (
                  <span className="tag">{messages.proposed}</span>
                )}
                <CloseVariants instance={instance} />
              </td>
              <td>{describeOutcome(instance.outcome, messages)}</td>
              <td>
                <Confidence instance={instance} />
              </td>
              <td>{describeCoverage(instance, messages)}</td>
              <td className="number">{steps ?? notYet}</td>
              <td className="number">
                {formats.number(instance.ciphered_count)}
              </td>
              <td>
                <Link to={buildUELink(manifestId, instance.ue_id)}>
                  {`UE ${getNumber(instance.ue_id)}`}
                </Link>
              </td>
              <td>{formats.traceTime(instance.t_start)}</td>
              <td className="number">
                {formats.duration(instance.t_end - instance.t_start)}
              </td>
              <td>
                <PackLinks
                  packs={packs.filter(
                    ({ pack }) => pack.instance_id === instance.instance_id,
                  )}
                />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function CloseVariants({ instance }: { instance: ProcedureInstance }) {
  const messages = useReviewMessages();
  const formats = useFormats();
  const close = (instance.alternatives ?? []).filter((item) => item.score > 0);
  return (
    close.length > 0 && (
      <div className="muted">
        {fillIn(
          messages.otherVariants,
          close
            .map((item) => `${item.variant_key} ${formats.score(item.score)}`)
            .join(", "),
        )}
      </div>
    )
  );
}

const PARTS = [
  "completeness",
  "ending",
  "classification",
  "linking",
] as const satisfies (keyof InstanceConfidence)[];

/** The score, and the parts that cost points. */
export function Confidence({ instance }: { instance: ProcedureInstance }) {
  const messages = useReviewMessages();
  const formats = useFormats();
  const { confidence, origin } = instance;
  // The score tells how sure S6 is. Here a person decided.
  if (origin === "manual") {
    return messages.madeByHand;
  }
  const lost = PARTS.filter((part) => confidence[part] < 1);
  return (
    <>
      <span data-level={getLevel(confidence.score)}>
        {messages[`level${getLevel(confidence.score)}`]}{" "}
        {formats.score(confidence.score)}
      </span>
      {lost.length > 0 && (
        <div className="muted">
          {lost
            .map(
              (part) =>
                `${messages[`part${part}`]} ${formats.score(confidence[part])}`,
            )
            .join(", ")}
        </div>
      )}
    </>
  );
}

export function describeCoverage(
  { coverage }: ProcedureInstance,
  messages: ReviewMessages,
): string {
  const { present, absent } = coverage;
  return [
    present.join(", "),
    absent.length > 0
      ? fillIn(messages.absent, absent.join(", "))
      : messages.fullCoverage,
  ]
    .filter(Boolean)
    .join(" · ");
}

export function PackLinks({ packs }: { packs: readonly PackLine[] }) {
  const messages = useReviewMessages();
  const { none } = useStudioMessages();
  if (packs.length === 0) {
    return none;
  }
  return (
    <ul className="plain">
      {packs.map(({ pack }) => (
        <li key={pack.pack_id}>
          <Link to={buildPackLink(pack.pack_id)}>{pack.pack_id}</Link>{" "}
          <span className="muted">{messages[`pack${pack.status}`]}</span>
        </li>
      ))}
    </ul>
  );
}

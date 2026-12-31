import type { ReactNode } from "react";
import { Link } from "react-router";

import type { BindingMethod, BindingSetView } from "../schema/api.gen";
import type { BuiltVariant } from "../schema/built-content-1.gen";
import { useTranslation } from "../ui/messages";
import { useReviewMessages } from "./review-messages";
import { nameStep } from "./step-names";

const WEAK_METHODS = [
  "typed_first",
  "typed_weak",
  "positional",
  "window",
  "manual",
] as const satisfies readonly BindingMethod[];

interface StepListProps {
  set: BindingSetView;
  variant: BuiltVariant;
  /** The address of the binding set. */
  path: string;
  /** Something before each step, such as a box to mark it. */
  renderMark?: (stepId: string, name: string) => ReactNode;
}

/** The steps with weak grounds, each with a link to its message. */
export function StepsToConfirm(props: StepListProps) {
  const { set, variant, path, renderMark } = props;
  const messages = useReviewMessages();
  const { pickText } = useTranslation();
  const steps = Object.entries(set.steps_to_confirm);
  if (steps.length === 0) {
    return <p>{messages.noWork}</p>;
  }
  return (
    <ul className="plain">
      {steps.map(([stepId, reason]) => {
        const name = nameStep(stepId, variant, pickText);
        const method = WEAK_METHODS.find((item) => item === reason);
        return (
          <li key={stepId}>
            <Link to={`${path}/${name.screenKey}?step=${name.id}`}>
              {name.text}
            </Link>
            <div className="muted">
              {method ? messages[`weak${method}`] : reason}
            </div>
            {renderMark?.(stepId, name.text)}
          </li>
        );
      })}
    </ul>
  );
}

export function RoleList({ set }: { set: BindingSetView }) {
  const messages = useReviewMessages();
  const roles = Object.entries(set.roles);
  return roles.length === 0 ? (
    <p>{messages.noRoles}</p>
  ) : (
    <ul className="plain">
      {roles.map(([role, node]) => (
        <li key={role}>{`${role}: ${node}`}</li>
      ))}
    </ul>
  );
}

/** What a person can look at before the bindings go to the reviewer. */
export function WorkList(props: StepListProps) {
  const messages = useReviewMessages();
  return (
    <section className="panel">
      <h2>{messages.workTitle}</h2>
      <StepsToConfirm {...props} />
      <h3>{messages.rolesTitle}</h3>
      <RoleList set={props.set} />
    </section>
  );
}

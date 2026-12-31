import { useEffect, useRef } from "react";
import { Link, useSearchParams } from "react-router";

import { makeStepSearch } from "../popup/popup-link";
import { getStepNumber, isSelectable, type Step } from "../render/step";
import type { BuiltScreen } from "../schema/built-content-1.gen";
import type { PackBinding } from "../schema/evidence-pack-1.gen";
import { useTranslation } from "../ui/messages";
import { describePlace, describeState } from "./step-text";

interface StepListProps {
  screen: BuiltScreen;
  bindings: ReadonlyMap<string, PackBinding>;
  selectedStep: Step | null;
  dimmedSteps: ReadonlySet<string>;
  foundSteps: ReadonlySet<string>;
}

/** The screen as an ordered list, the second form of table E1-5. */
export function StepList(props: StepListProps) {
  const { screen, bindings, selectedStep, dimmedSteps, foundSteps } = props;
  const { pickText } = useTranslation();
  const phaseStarts = new Map(screen.phases.map((item) => [item.from, item]));
  return (
    <ol className="steps" tabIndex={-1}>
      {screen.steps.map((step) => {
        const phase = phaseStarts.get(step.id);
        return (
          <li
            key={step.id}
            data-dimmed={dimmedSteps.has(step.id) || undefined}
            data-found={foundSteps.has(step.id) || undefined}
          >
            {phase && <h3>{pickText(phase.title)}</h3>}
            <StepRow
              step={step}
              screen={screen}
              binding={bindings.get(step.id)}
              isSelected={step === selectedStep}
            />
          </li>
        );
      })}
    </ol>
  );
}

interface StepRowProps {
  step: Step;
  screen: BuiltScreen;
  binding: PackBinding | undefined;
  isSelected: boolean;
}

function StepRow({ step, screen, binding, isSelected }: StepRowProps) {
  const { messages, pickText } = useTranslation();
  const [searchParams] = useSearchParams();
  const link = useRef<HTMLAnchorElement>(null);

  useEffect(() => {
    if (isSelected) {
      link.current?.scrollIntoView({ block: "nearest" });
    }
  }, [isSelected]);

  const content = (
    <>
      <span className="step-number">{getStepNumber(step)}</span>
      <span className="step-place">{describePlace(step, screen)}</span>
      <span className="step-label">
        {pickText(step.label)}
        {step.kind === "message" && step.optional && (
          <small> ({messages.optional})</small>
        )}
      </span>
      {step.kind === "message" && (
        <span className="step-interface">{step.interface}</span>
      )}
      <span className="step-binding">
        {describeState(step, binding, messages)}
      </span>
    </>
  );
  if (!isSelectable(step)) {
    return <div className="step">{content}</div>;
  }
  return (
    <Link
      ref={link}
      className="step"
      data-step={step.id}
      data-kind={step.kind}
      to={makeStepSearch(searchParams, step.id)}
      aria-current={isSelected ? "step" : undefined}
    >
      {content}
    </Link>
  );
}

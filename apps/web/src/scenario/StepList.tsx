import { useEffect, useRef } from "react";
import { Link, useSearchParams } from "react-router";

import type { BuiltScreen } from "../schema/built-content-1.gen";
import type { PackBinding } from "../schema/evidence-pack-1.gen";
import { useTranslation } from "../ui/messages";
import { StepExplanation } from "./StepExplanation";
import {
  describePlace,
  getStepNumber,
  isSelectable,
  type Step,
} from "./step-text";

interface StepListProps {
  screen: BuiltScreen;
  bindings: ReadonlyMap<string, PackBinding>;
  selectedStep: Step | null;
}

/** The screen as an ordered list, the second form of table E1-5. */
export function StepList({ screen, bindings, selectedStep }: StepListProps) {
  const { pickText } = useTranslation();
  const phaseStarts = new Map(screen.phases.map((item) => [item.from, item]));
  return (
    <ol className="steps">
      {screen.steps.map((step) => {
        const phase = phaseStarts.get(step.id);
        return (
          <li key={step.id}>
            {phase && <h3>{pickText(phase.title)}</h3>}
            <StepRow
              step={step}
              screen={screen}
              binding={bindings.get(step.id)}
              isSelected={step === selectedStep}
            />
            {step === selectedStep && <StepExplanation step={step} />}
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
      {binding && (
        <span className="step-binding" data-state={binding.state}>
          {messages[`state${binding.state}`]}
        </span>
      )}
    </>
  );
  if (!isSelectable(step)) {
    return <div className="step">{content}</div>;
  }
  const search = new URLSearchParams(searchParams);
  search.set("step", step.id);
  return (
    <Link
      ref={link}
      className="step"
      data-kind={step.kind}
      to={{ search: search.toString() }}
      aria-current={isSelected ? "step" : undefined}
    >
      {content}
    </Link>
  );
}

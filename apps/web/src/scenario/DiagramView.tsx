import "./sequence-diagram.css";

import { useEffect, useMemo, useRef } from "react";
import { Link, useSearchParams } from "react-router";

import type { DiagramTexts } from "../render/diagram";
import { layoutDiagram } from "../render/layout-diagram";
import type { Step } from "../render/step";
import { useTranslation } from "../ui/messages";
import type { Generation } from "../ui/preferences";
import { createTextMeasure } from "./measure-text";
import type { ScenarioView } from "./resolve-link";
import { DiagramBody, DiagramHeader } from "./SequenceDiagram";
import { listDisplayedStates } from "./step-states";
import { describeStep } from "./step-text";
import { StepExplanation } from "./StepExplanation";

interface DiagramViewProps {
  view: ScenarioView;
  generation: Generation;
  hiddenLifelines: ReadonlySet<string>;
  selectedStep: Step | null;
}

/** The screen as a sequence diagram, with the words about the chosen step. */
export function DiagramView(props: DiagramViewProps) {
  const { view, generation, hiddenLifelines, selectedStep } = props;
  const { variant, screen, pack, scenarios } = view;
  const translation = useTranslation();
  const { messages, pickText } = translation;
  const [searchParams] = useSearchParams();
  const frame = useRef<HTMLDivElement>(null);
  const selectedId = selectedStep?.id ?? null;

  const layout = useMemo(() => {
    const texts: DiagramTexts = {
      pickText,
      optional: messages.optional,
      describeHiddenNode: (label) => messages.hiddenNode.replace("{}", label),
      describeHiddenSteps: (count) =>
        messages.hiddenSteps.replace("{}", String(count)),
      timerEvents: {
        start: messages.timerStart,
        stop: messages.timerStop,
        expire: messages.timerExpire,
      },
      tunnelEvents: {
        established: messages.tunnelEstablished,
        modified: messages.tunnelModified,
        released: messages.tunnelReleased,
        buffering: messages.tunnelBuffering,
      },
    };
    return layoutDiagram({
      screen,
      hiddenLifelines,
      roles: view.roles,
      texts,
      measureText: createTextMeasure(),
    });
  }, [screen, hiddenLifelines, view.roles, messages, pickText]);

  useEffect(() => {
    if (selectedId !== null) {
      frame.current
        ?.querySelector(`[data-step="${CSS.escape(selectedId)}"]`)
        ?.scrollIntoView({ block: "nearest", inline: "nearest" });
    }
  }, [selectedId]);

  const makeSearch = (stepId: string | null) => {
    const search = new URLSearchParams(searchParams);
    if (stepId === null) {
      search.delete("step");
    } else {
      search.set("step", stepId);
    }
    return { search: search.toString() };
  };
  const describe = (step: Step) =>
    describeStep(step, screen, view.bindings.get(step.id), translation);

  return (
    <div className="diagram-layout">
      <div
        ref={frame}
        className="diagram"
        role="group"
        aria-label={pickText(screen.title)}
      >
        <DiagramHeader layout={layout} />
        <DiagramBody
          layout={layout}
          bindings={pack && view.bindings}
          displayedStates={listDisplayedStates(
            variant,
            screen.key,
            scenarios.states,
            generation,
          )}
          selectedStepId={selectedId}
          describeStep={describe}
          renderLink={(step, content) => (
            <Link
              to={makeSearch(step.id)}
              aria-label={describe(step)}
              aria-current={step.id === selectedId ? "step" : undefined}
            >
              {content}
            </Link>
          )}
        />
      </div>
      {selectedStep && (
        <aside className="step-panel">
          <h3>{describe(selectedStep)}</h3>
          <StepExplanation step={selectedStep} />
          <Link to={makeSearch(null)}>{messages.closeStep}</Link>
        </aside>
      )}
    </div>
  );
}

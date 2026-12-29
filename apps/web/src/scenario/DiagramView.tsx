import "./sequence-diagram.css";

import { useEffect, useMemo, useRef } from "react";
import { Link, useSearchParams } from "react-router";

import { makeStepSearch } from "../popup/popup-link";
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
import { useDrag } from "./use-drag";
import { useZoom, type Zoom } from "./use-zoom";

interface DiagramViewProps {
  view: ScenarioView;
  generation: Generation;
  hiddenLifelines: ReadonlySet<string>;
  selectedStep: Step | null;
  zoom: Zoom;
  onZoomChange: (zoom: Zoom) => void;
}

/** Space that stays between a chosen step and the names of the lifelines. */
const STEP_MARGIN = 8;

/** The screen as a sequence diagram. */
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

  const { width, headerHeight, bodyHeight } = layout;
  const { scale, boxWidth, handleKey } = useZoom(
    frame,
    { width, height: headerHeight + bodyHeight },
    props.zoom,
    props.onZoomChange,
  );
  const drag = useDrag();

  // The box is narrower when the popup opens, so the step can go out of view.
  useEffect(() => {
    if (selectedId !== null) {
      frame.current
        ?.querySelector(`[data-step="${CSS.escape(selectedId)}"]`)
        ?.scrollIntoView({ block: "nearest", inline: "nearest" });
    }
  }, [selectedId, boxWidth]);

  const describe = (step: Step) =>
    describeStep(step, screen, view.bindings.get(step.id), translation);

  return (
    <div
      ref={frame}
      className="diagram"
      role="group"
      tabIndex={0}
      aria-label={pickText(screen.title)}
      data-zoom={props.zoom}
      style={{
        scrollPaddingTop: headerHeight * scale + STEP_MARGIN,
      }}
      onKeyDown={handleKey}
      {...drag}
    >
      <DiagramHeader layout={layout} scale={scale} />
      <DiagramBody
        layout={layout}
        scale={scale}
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
            to={makeStepSearch(searchParams, step.id)}
            aria-label={describe(step)}
            aria-current={step.id === selectedId ? "step" : undefined}
          >
            {content}
          </Link>
        )}
      />
    </div>
  );
}

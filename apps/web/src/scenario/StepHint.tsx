import { type PointerEvent, type RefObject, useState } from "react";

import type { DiagramLayout } from "../render/diagram";
import { getStepNumber, type Step } from "../render/step";
import type { BuiltScreen } from "../schema/built-content-1.gen";
import type { PackBinding } from "../schema/evidence-pack-1.gen";
import { useTranslation } from "../ui/messages";
import { describePlace, describeState } from "./step-text";
import { findStepId } from "./use-preload";

/** The style sheet has the same width. */
const HINT_WIDTH = 320;
/** Enough for the usual hint. */
const HINT_HEIGHT = 110;

interface Hint {
  step: Extract<Step, { kind: "message" }>;
  left: number;
  top: number;
  isAbove: boolean;
}

/** Follow the arrow below the mouse (E.3.6). */
export function useStepHint(
  frame: RefObject<HTMLElement | null>,
  { steps, headerHeight }: Pick<DiagramLayout, "steps" | "headerHeight">,
  scale: number,
) {
  const [hint, setHint] = useState<Hint | null>(null);
  const hide = () => {
    setHint(null);
  };
  const point = (event: PointerEvent) => {
    const box = frame.current;
    const id = event.pointerType === "touch" ? null : findStepId(event.target);
    if (id === (hint?.step.id ?? null)) {
      return;
    }
    const item = steps.find(({ step }) => step.id === id);
    // While the mouse drags the drawing, a frame would only be in the way.
    if (!box || item?.step.kind !== "message" || event.buttons !== 0) {
      hide();
      return;
    }
    const { step, area } = item;
    const top = (headerHeight + area.y) * scale;
    const bottom = top + area.height * scale;
    const isAbove = bottom + HINT_HEIGHT > box.scrollTop + box.clientHeight;
    const lastLeft = box.scrollLeft + box.clientWidth - HINT_WIDTH;
    setHint({
      step,
      left: Math.max(box.scrollLeft, Math.min(area.x * scale, lastLeft)),
      top: isAbove ? top : bottom,
      isAbove,
    });
  };
  return { hint, point, hide };
}

interface StepHintProps {
  hint: Hint;
  screen: BuiltScreen;
  binding: PackBinding | undefined;
}

/** The link of the step has the same words for a screen reader. */
export function StepHint({ hint, screen, binding }: StepHintProps) {
  const { messages, pickText } = useTranslation();
  const { step, left, top, isAbove } = hint;
  const state = describeState(step, binding, messages);
  return (
    <div
      className="step-hint"
      aria-hidden="true"
      data-above={isAbove || undefined}
      style={{ left, top }}
    >
      <strong>{`${getStepNumber(step)} ${pickText(step.label)}`}</strong>
      <span>{`${describePlace(step, screen)} · ${step.interface}`}</span>
      {state && <span>{state}</span>}
    </div>
  );
}

import { type KeyboardEvent, type RefObject, useEffect, useRef } from "react";
import { flushSync } from "react-dom";
import { useLocation, useNavigate, useSearchParams } from "react-router";

import { makeStepSearch } from "../popup/popup-link";
import type { Step } from "../render/step";
import { findPhase } from "./phase-folding";
import type { ScenarioView } from "./resolve-link";
import { hasModifier, readStepFocus, type StepFocus } from "./step-focus";

interface StepKeysInput {
  view: ScenarioView;
  selectedStep: Step | null;
  /** The element around the diagram or the list. */
  stepView: RefObject<HTMLElement | null>;
  /** Change between the diagram and the list. */
  onFormToggle: () => void;
  /** Fold or open a phase. */
  onPhaseToggle: (phaseKey: string) => void;
  onSearchOpen: () => void;
}

/** Go through the steps and the screens with the keyboard (table E3-5). */
export function useStepKeys(input: StepKeysInput) {
  const { view, selectedStep, stepView, onFormToggle } = input;
  const { variant, screen } = view;
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const location = useLocation();
  // The step that a key asked for, until the page shows it. A person who
  // presses the key fast, or holds it, does not lose a step.
  const wantedStepId = useRef<string | null>(null);

  const go = (
    search: { search: string },
    focus: StepFocus,
    screenKey?: string,
  ) => {
    void navigate(
      screenKey === undefined
        ? search
        : { pathname: `/s/${variant.variant}/${screenKey}`, ...search },
      { preventScrollReset: true, state: focus },
    );
  };
  const close = () => {
    if (selectedStep) {
      go(makeStepSearch(searchParams, null), {
        focusedStepId: selectedStep.id,
      });
    }
  };

  // The focus follows the step that a key chose, and it goes back to the step
  // when its popup closes (table E1-5).
  useEffect(() => {
    wantedStepId.current = null;
    const focus = readStepFocus(location);
    if (focus && !focus.staysInSearch) {
      focusStep(stepView.current, focus.focusedStepId);
    }
  }, [location, stepView]);

  const goToStep = (key: StepKey, shownId: string | undefined) => {
    const currentId = wantedStepId.current ?? shownId;
    // A step between hidden lifelines, or in a collapsed phase, is not in the
    // diagram.
    const next = findStep(
      screen.steps,
      key,
      currentId,
      (step) => findLink(stepView.current, step.id) !== null,
    );
    const chosenId = wantedStepId.current ?? selectedStep?.id;
    if (next && next.id !== chosenId) {
      wantedStepId.current = next.id;
      go(makeStepSearch(searchParams, next.id), { focusedStepId: next.id });
    }
  };
  const goToScreen = (distance: 1 | -1): boolean => {
    const index = variant.screens.findIndex((item) => item.key === screen.key);
    const next = variant.screens[index + distance];
    if (next) {
      go(makeStepSearch(searchParams, null), { focusedStepId: null }, next.key);
    }
    return next !== undefined;
  };

  /** Fold or open a phase, and keep the focus at the same place. */
  const togglePhase = (key: string | undefined, stepId: string | undefined) => {
    const diagram = stepView.current?.querySelector(".diagram");
    if (key === undefined || !diagram) {
      return false;
    }
    flushSync(() => {
      input.onPhaseToggle(key);
    });
    const link =
      findPhase(screen, stepId)?.key === key && stepId !== undefined
        ? findLink(diagram, stepId)
        : null;
    (
      link ??
      diagram.querySelector<SVGElement>(`[data-phase="${CSS.escape(key)}"]`)
    )?.focus();
    return true;
  };

  /** Returns whether the key had an effect. */
  const applyKey = (event: KeyboardEvent, target: Element): boolean => {
    const { key } = event;
    if (!stepView.current?.contains(target)) {
      // From the title of the popup, a person reads one message after the
      // other. The rest of the popup uses the arrows for itself.
      if (target.matches(".popup-header h3") && isArrowKey(key)) {
        goToStep(key, selectedStep?.id);
        return true;
      }
      return false;
    }
    const focusedId = target.closest<HTMLElement | SVGElement>("[data-step]")
      ?.dataset.step;
    const phaseKey = target.closest<SVGElement>("[data-phase]")?.dataset.phase;
    const phase = screen.phases.find((item) => item.key === phaseKey);
    if (isStepKey(key)) {
      // From the title of a phase, the steps of the phase come next.
      const start = screen.steps.findIndex((step) => step.id === phase?.from);
      const nearId =
        key === "ArrowDown" ? screen.steps[start - 1]?.id : phase?.from;
      goToStep(key, phase ? nearId : (focusedId ?? selectedStep?.id));
      return true;
    }
    switch (key) {
      case "ArrowRight":
        return goToScreen(1);
      case "ArrowLeft":
        return goToScreen(-1);
      case "l":
      case "L":
        flushSync(onFormToggle);
        focusStep(stepView.current, focusedId ?? selectedStep?.id ?? null);
        return true;
      case "p":
      case "P": {
        const stepId = focusedId ?? selectedStep?.id;
        return togglePhase(phaseKey ?? findPhase(screen, stepId)?.key, stepId);
      }
      case "/":
        input.onSearchOpen();
        return true;
      case "Enter": {
        // The popup is open already, so the link would do nothing.
        const title =
          focusedId !== undefined && focusedId === selectedStep?.id
            ? stepView.current.parentElement?.querySelector<HTMLElement>(
                ".popup-header h3",
              )
            : null;
        title?.focus();
        return Boolean(title);
      }
      default:
        return false;
    }
  };
  const handleKey = (event: KeyboardEvent) => {
    if (
      !event.defaultPrevented &&
      !hasModifier(event) &&
      event.target instanceof Element &&
      applyKey(event, event.target)
    ) {
      event.preventDefault();
    }
  };
  return { handleKey, close };
}

type ArrowKey = "ArrowDown" | "ArrowUp";
type StepKey = ArrowKey | "Home" | "End";

function isArrowKey(key: string): key is ArrowKey {
  return key === "ArrowDown" || key === "ArrowUp";
}

function isStepKey(key: string): key is StepKey {
  return isArrowKey(key) || key === "Home" || key === "End";
}

/** Without a current step, the arrows start at the two ends. */
function findStep(
  steps: Step[],
  key: StepKey,
  currentId: string | undefined,
  isUsable: (step: Step) => boolean,
): Step | undefined {
  const index = steps.findIndex((step) => step.id === currentId);
  switch (key) {
    case "ArrowDown":
      return steps.slice(index + 1).find(isUsable);
    case "ArrowUp":
      return steps
        .slice(0, index === -1 ? undefined : index)
        .findLast(isUsable);
    case "Home":
      return steps.find(isUsable);
    case "End":
      return steps.findLast(isUsable);
  }
}

/** In the diagram the link is inside the step. In the list it is the step. */
function findLink(stepView: Element | null, stepId: string) {
  const step = `[data-step="${CSS.escape(stepId)}"]`;
  return (
    stepView?.querySelector<HTMLElement | SVGElement>(`${step} a, a${step}`) ??
    null
  );
}

export function focusStep(stepView: Element | null, stepId: string | null) {
  const link = stepId === null ? null : findLink(stepView, stepId);
  if (link) {
    link.focus();
  } else {
    stepView
      ?.querySelector<HTMLElement>(".diagram, .steps")
      ?.focus({ preventScroll: true });
  }
}

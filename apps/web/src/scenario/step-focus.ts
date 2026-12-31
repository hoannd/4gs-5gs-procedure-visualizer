import type { KeyboardEvent } from "react";
import type { Location } from "react-router";

/**
 * The state of a navigation that puts the focus on the steps. It goes with
 * the entry of the history, because it is not a part of the link.
 */
export interface StepFocus {
  /** `null` is the diagram or the list as a whole. */
  focusedStepId: string | null;
  /** The search chose the step, and the person goes on there. */
  staysInSearch?: boolean;
}

export function readStepFocus(location: Location): StepFocus | null {
  const state: unknown = location.state;
  if (
    typeof state === "object" &&
    state !== null &&
    "focusedStepId" in state &&
    (typeof state.focusedStepId === "string" || state.focusedStepId === null)
  ) {
    return {
      focusedStepId: state.focusedStepId,
      staysInSearch: "staysInSearch" in state && state.staysInSearch === true,
    };
  }
  return null;
}

/** Keys with a modifier belong to the browser. Shift only makes the `+`. */
export function hasModifier(event: KeyboardEvent): boolean {
  return event.ctrlKey || event.altKey || event.metaKey;
}

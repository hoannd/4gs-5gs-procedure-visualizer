import type {
  BuiltScreen,
  Phase,
  UEState,
} from "../schema/built-content-1.gen";

export type Step = BuiltScreen["steps"][number];

/**
 * The number that people say: `s2` is 2 and `s22a` is 22a (E.3.3). In a
 * comparison the id is the full key, such as `4g/3a/main/s2`.
 */
export function getStepNumber(step: Step): string {
  return step.id.slice(step.id.lastIndexOf("/") + 2);
}

/** The keys of the lifelines that a step touches. */
export function listStepLifelines(step: Step): readonly string[] {
  switch (step.kind) {
    case "message":
      return [step.from, step.to];
    case "tunnel":
      return step.between;
    case "note":
      return step.over;
    case "action":
    case "timer":
    case "state":
      return [step.at];
  }
}

/** The steps of a phase, from its first to its last one. */
export function listPhaseSteps(screen: BuiltScreen, phase: Phase): Step[] {
  const first = screen.steps.findIndex((step) => step.id === phase.from);
  const last = screen.steps.findIndex((step) => step.id === phase.to);
  return first < 0 ? [] : screen.steps.slice(first, last + 1);
}

/** A note has no link of its own; every other step has one (E.3.3). */
export function isSelectable(step: Step): boolean {
  return step.kind !== "note";
}

/** The values of a state of the UE, such as `EMM-REGISTERED, ECM-IDLE`. */
export function describeUEState(state: UEState): string {
  return Object.values(state).join(", ");
}

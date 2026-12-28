import type { BuiltScreen } from "../schema/built-content-1.gen";

export type Step = BuiltScreen["steps"][number];

/** The number that people say: `s2` is 2 and `s22a` is 22a (E.3.3). */
export function getStepNumber(step: Step): string {
  return step.id.slice(1);
}

/** A note has no link of its own; every other step has one (E.3.3). */
export function isSelectable(step: Step): boolean {
  return step.kind !== "note";
}

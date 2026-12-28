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

/** Where the step happens, with the labels of the lifelines. */
export function describePlace(step: Step, screen: BuiltScreen): string {
  const getLabel = (key: string) =>
    screen.lifelines.find((item) => item.key === key)?.label ?? key;
  switch (step.kind) {
    case "message":
      return `${getLabel(step.from)} → ${getLabel(step.to)}`;
    case "tunnel":
      return step.between.map(getLabel).join(" ↔ ");
    case "note":
      return step.over.map(getLabel).join(", ");
    case "action":
    case "timer":
    case "state":
      return getLabel(step.at);
  }
}

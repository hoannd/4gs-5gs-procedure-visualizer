import type {
  DisplayedState,
  StatesFile,
  UEState,
} from "../schema/built-content-1.gen";
import type { Generation } from "./preferences";

function matchesState(state: UEState, rule: UEState | undefined): boolean {
  return (
    rule !== undefined &&
    Object.entries(rule).every(
      ([name, value]) => state[name as keyof UEState] === value,
    )
  );
}

/** Find how `states.yaml` shows a state of the UE (table D2-4). */
export function findDisplayedState(
  state: UEState,
  states: StatesFile | null,
  generation: Generation,
): DisplayedState | undefined {
  return Object.values(states?.states ?? {}).find((item) =>
    matchesState(state, item.when[generation]),
  );
}

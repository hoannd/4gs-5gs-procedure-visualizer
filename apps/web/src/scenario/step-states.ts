import type {
  BuiltVariant,
  DisplayedState,
  StatesFile,
  UEState,
} from "../schema/built-content-1.gen";
import type { Generation } from "../ui/preferences";
import { findDisplayedState } from "../ui/ue-state";

/**
 * How the UE looks after each step that changes its state, on one screen.
 *
 * A step names only the values that change. The others come from the state
 * before the variant and from the earlier steps, also of earlier screens.
 */
export function listDisplayedStates(
  variant: BuiltVariant,
  screenKey: string,
  states: StatesFile | null,
  generation: Generation,
): ReadonlyMap<string, DisplayedState> {
  const result = new Map<string, DisplayedState>();
  let current: UEState = variant.before;
  for (const screen of variant.screens) {
    for (const step of screen.steps) {
      if (step.kind !== "state") {
        continue;
      }
      current = { ...current, ...step.set };
      const displayed = findDisplayedState(current, states, generation);
      if (displayed && screen.key === screenKey) {
        result.set(step.id, displayed);
      }
    }
  }
  return result;
}

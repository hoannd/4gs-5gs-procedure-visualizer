import type { StatesFile, UEState } from "../schema/built-content-1.gen";
import { useTranslation } from "./messages";
import type { Generation } from "./preferences";

interface UEStateBadgeProps {
  state: UEState;
  states: StatesFile | null;
  generation: Generation;
}

function matchesState(state: UEState, rule: UEState | undefined): boolean {
  return (
    rule !== undefined &&
    Object.entries(rule).every(
      ([name, value]) => state[name as keyof UEState] === value,
    )
  );
}

/** The state of the UE: symbol, name, and the exact 3GPP values. */
export function UEStateBadge({ state, states, generation }: UEStateBadgeProps) {
  const { pickText } = useTranslation();
  const displayed = Object.values(states?.states ?? {}).find((item) =>
    matchesState(state, item.when[generation]),
  );
  return (
    <span className="ue-state">
      {displayed && (
        <>
          <span
            className="ue-state-symbol"
            data-color={displayed.color}
            data-shape={displayed.shape}
            aria-hidden="true"
          />
          <strong>{pickText(displayed.label)}</strong>
        </>
      )}
      <span className="ue-state-values">{Object.values(state).join(", ")}</span>
    </span>
  );
}

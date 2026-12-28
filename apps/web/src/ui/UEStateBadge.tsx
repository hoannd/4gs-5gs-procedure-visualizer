import type { StatesFile, UEState } from "../schema/built-content-1.gen";
import { useTranslation } from "./messages";
import type { Generation } from "./preferences";
import { findDisplayedState } from "./ue-state";

interface UEStateBadgeProps {
  state: UEState;
  states: StatesFile | null;
  generation: Generation;
}

/** The state of the UE: symbol, name, and the exact 3GPP values. */
export function UEStateBadge({ state, states, generation }: UEStateBadgeProps) {
  const { pickText } = useTranslation();
  const displayed = findDisplayedState(state, states, generation);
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

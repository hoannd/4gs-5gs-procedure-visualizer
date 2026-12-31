import { useTranslation } from "../ui/messages";
import { BindingSymbol } from "./DiagramSymbols";
import type { ScenarioView } from "./resolve-link";
import { BINDING_STATES, countStates } from "./step-states";

/** How much evidence this screen has (C.8.3). It also explains the symbols. */
export function EvidenceSummary({ view }: { view: ScenarioView }) {
  const { messages } = useTranslation();
  const { pack, variant } = view;
  if (!pack) {
    // Only a variant that never reaches the core may have no signature.
    return (
      <p className="evidence">
        {variant.signature === undefined
          ? messages.noTraceEver
          : messages.noEvidence}
      </p>
    );
  }
  const counts = countStates(view.bindings, [...view.bindings.keys()]);
  return (
    <div className="evidence">
      <p>{`${messages.evidence}: ${pack.label ?? pack.pack_id}`}</p>
      <ul>
        {BINDING_STATES.filter((state) => counts[state] > 0).map((state) => (
          <li key={state} data-state={state}>
            <svg width={18} height={18} aria-hidden="true">
              <BindingSymbol
                x={9}
                y={9}
                state={state}
                messageCount={2}
                isObservable
              />
            </svg>
            <span>
              {`${messages[`state${state}`]}: ${String(counts[state])}`}
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}

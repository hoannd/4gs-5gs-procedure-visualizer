import type { BindingState } from "../schema/evidence-pack-1.gen";
import { useTranslation } from "../ui/messages";
import { BindingSymbol } from "./DiagramSymbols";
import type { ScenarioView } from "./resolve-link";

const STATES = [
  "BOUND",
  "BOUND_MULTI",
  "CIPHERED",
  "NO_PACKET",
] as const satisfies BindingState[];

/** How much evidence this screen has (C.8.3). It also explains the symbols. */
export function EvidenceSummary({ view }: { view: ScenarioView }) {
  const { messages } = useTranslation();
  const { pack } = view;
  if (!pack) {
    return <p className="evidence">{messages.noEvidence}</p>;
  }
  const bindings = [...view.bindings.values()];
  return (
    <div className="evidence">
      <p>{`${messages.evidence}: ${pack.label ?? pack.pack_id}`}</p>
      <ul>
        {STATES.map((state) => ({
          state,
          count: bindings.filter((item) => item.state === state).length,
        }))
          .filter(({ count }) => count > 0)
          .map(({ state, count }) => (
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
              <span>{`${messages[`state${state}`]}: ${String(count)}`}</span>
            </li>
          ))}
      </ul>
    </div>
  );
}

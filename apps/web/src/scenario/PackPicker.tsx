import { useNavigate, useSearchParams } from "react-router";

import { choosePack, listPackChoices } from "../data/pack-choice";
import { usePublication } from "../data/publication";
import { makePackSearch } from "../popup/popup-link";
import type { IndexedPack } from "../schema/evidence-pack-1.gen";
import { type Messages, useTranslation } from "../ui/messages";
import { describeOutcome } from "../ui/outcome";
import type { ScenarioView } from "./resolve-link";

/** Another pack for the same diagram, when the variant has several (E.3.4). */
export function PackPicker({ view }: { view: ScenarioView }) {
  const { messages } = useTranslation();
  const { evidence } = usePublication();
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const variantPacks = evidence.variants[view.variant.variant];
  // The address already names the new pack while its bindings load.
  const openPackId =
    choosePack(variantPacks, searchParams.get("pack")).pack?.pack_id ?? null;
  const { packs, defaultPackId } = listPackChoices(variantPacks, openPackId);
  if (packs.length < 2 || openPackId === null) {
    return null;
  }
  return (
    <div>
      <label>
        {messages.choosePack}
        <select
          value={openPackId}
          onChange={(event) => {
            const { value } = event.target;
            void navigate(
              // The short link follows the default pack (table B7-5).
              makePackSearch(
                searchParams,
                value === defaultPackId ? null : value,
              ),
              { preventScrollReset: true },
            );
          }}
        >
          {packs.map((pack) => (
            <option key={pack.pack_id} value={pack.pack_id}>
              {describePack(pack, packs, defaultPackId, messages)}
            </option>
          ))}
        </select>
      </label>
      <span role="status" className="muted">
        {view.pack?.pack_id !== openPackId && messages.loading}
      </span>
    </div>
  );
}

function describePack(
  pack: IndexedPack,
  packs: IndexedPack[],
  defaultPackId: string | null,
  messages: Messages,
): string {
  const { pack_id: id, label } = pack;
  const isUnclear =
    label !== undefined &&
    packs.some((item) => item.pack_id !== id && item.label === label);
  const marks = [
    ...(isUnclear ? [id] : []),
    ...(id === defaultPackId ? [messages.defaultPack] : []),
    ...(pack.status === "superseded" ? [messages.supersededPack] : []),
  ];
  return [
    `${label ?? id} – ${describeOutcome(pack.outcome, messages)}`,
    ...(marks.length > 0 ? [`(${marks.join(", ")})`] : []),
  ].join(" ");
}

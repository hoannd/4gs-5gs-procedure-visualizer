import type { StepAddress } from "../popup/popup-link";
import type { EvidenceIndex } from "../schema/evidence-pack-1.gen";
import { makeStepKey } from "./compare-view";
import type { ScenarioView } from "./resolve-link";

/** Where the Viewer shows a step of a page, also of the comparison. */
export function makeStepAddress(
  view: ScenarioView,
  stepId: string,
  evidence: EvidenceIndex,
): StepAddress {
  const { variant, screen, scenarios, pack } = view;
  // The comparison puts all screens in one, and a step has its full key there.
  const key = stepId.includes("/")
    ? stepId
    : makeStepKey(variant, screen, stepId);
  const place = key.lastIndexOf("/");
  // Studio shows bindings and packs that the Viewer cannot open.
  const isPublished = evidence.variants[variant.variant]?.packs.some(
    (item) => item.pack_id === pack?.pack_id,
  );
  return {
    pathname: `/s/${key.slice(0, place)}`,
    step: key.slice(place + 1),
    pack: isPublished ? (pack?.pack_id ?? null) : null,
    contentRev: scenarios.content_rev,
  };
}

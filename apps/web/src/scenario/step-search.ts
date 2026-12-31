import { getStepNumber, isSelectable, listStepLifelines } from "../render/step";
import type { BuiltScreen } from "../schema/built-content-1.gen";
import type { PackBinding } from "../schema/evidence-pack-1.gen";
import type { Translation } from "../ui/messages";

/** What a person looks for on a screen (E.3.6). An empty text is no wish. */
export interface StepFilters {
  query: string;
  interfaceName: string;
  lifeline: string;
  hasPacket: boolean;
}

export const NO_FILTERS: StepFilters = {
  query: "",
  interfaceName: "",
  lifeline: "",
  hasPacket: false,
};

/** Without accents and capitals, so that "giai phong" finds "Giải phóng". */
function simplify(text: string): string {
  return text
    .normalize("NFD")
    .replace(/\p{M}/gu, "")
    .toLowerCase()
    .replaceAll("đ", "d");
}

/** The steps whose label, key IE or number fits, in the order of the screen. */
export function listFoundSteps(
  { steps }: BuiltScreen,
  query: string,
  pickText: Translation["pickText"],
): string[] {
  const wanted = simplify(query.trim());
  if (!wanted) {
    return [];
  }
  return steps
    .filter(
      (step) =>
        isSelectable(step) &&
        (getStepNumber(step) === wanted ||
          simplify(pickText(step.label)).includes(wanted) ||
          (step.kind === "message" &&
            step.key_ies?.some((item) => simplify(item.ie).includes(wanted)))),
    )
    .map((step) => step.id);
}

/** The next found step after the chosen one. After the last comes the first. */
export function findNextFound(
  { steps }: BuiltScreen,
  found: readonly string[],
  chosenId: string | null,
  isBackward: boolean,
): string | undefined {
  const getOrder = (id: string | null) =>
    steps.findIndex((step) => step.id === id);
  const chosen = getOrder(chosenId);
  return isBackward
    ? (found.findLast((id) => getOrder(id) < chosen) ?? found.at(-1))
    : (found.find((id) => getOrder(id) > chosen) ?? found[0]);
}

export function listInterfaces({ steps }: BuiltScreen): string[] {
  return [
    ...new Set(
      steps.flatMap((step) => (step.kind === "message" ? step.interface : [])),
    ),
  ];
}

/**
 * The filters that this screen can use. A filter stays when the person goes
 * to another screen, which can lack the interface or the lifeline.
 */
export function keepUsableFilters(
  filters: StepFilters,
  screen: BuiltScreen,
  hasPack: boolean,
): StepFilters {
  const { interfaceName, lifeline } = filters;
  return {
    ...filters,
    interfaceName: listInterfaces(screen).includes(interfaceName)
      ? interfaceName
      : "",
    lifeline: screen.lifelines.some((item) => item.key === lifeline)
      ? lifeline
      : "",
    hasPacket: hasPack && filters.hasPacket,
  };
}

/** The steps that at least one filter does not want. */
export function listDimmedSteps(
  { steps }: BuiltScreen,
  { interfaceName, lifeline, hasPacket }: StepFilters,
  bindings: ReadonlyMap<string, PackBinding>,
): ReadonlySet<string> {
  return new Set(
    steps
      .filter((step) => {
        const isOnInterface =
          !interfaceName ||
          (step.kind === "message" && step.interface === interfaceName);
        const isAtLifeline =
          !lifeline || listStepLifelines(step).includes(lifeline);
        const state = bindings.get(step.id)?.state;
        const fitsPacket =
          !hasPacket || (state !== undefined && state !== "NO_PACKET");
        return !(isOnInterface && isAtLifeline && fitsPacket);
      })
      .map((step) => step.id),
  );
}

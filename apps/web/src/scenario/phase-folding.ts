import { listPhaseSteps } from "../render/step";
import type { BuiltScreen, Phase } from "../schema/built-content-1.gen";

/**
 * The collapsed phases of a variant, by `<screen>/<phase>`. The value is the
 * step that was chosen when the person collapsed the phase. Another step in
 * the phase, from a link or from the search, opens it again (E.3.5).
 */
export type CollapsedPhases = Readonly<Record<string, string | null>>;

function getPhaseId(screen: BuiltScreen, phaseKey: string): string {
  return `${screen.key}/${phaseKey}`;
}

export function findPhase(
  screen: BuiltScreen,
  stepId: string | null | undefined,
): Phase | undefined {
  return screen.phases.find((phase) =>
    listPhaseSteps(screen, phase).some((step) => step.id === stepId),
  );
}

export function listCollapsedPhases(
  screen: BuiltScreen,
  collapsed: CollapsedPhases,
  chosenId: string | null,
): ReadonlySet<string> {
  const chosenPhase = findPhase(screen, chosenId);
  return new Set(
    screen.phases
      .filter((phase) => {
        const keptId = collapsed[getPhaseId(screen, phase.key)];
        return (
          keptId !== undefined && (phase !== chosenPhase || keptId === chosenId)
        );
      })
      .map((phase) => phase.key),
  );
}

export function foldPhases(
  screen: BuiltScreen,
  collapsed: CollapsedPhases,
  chosenId: string | null,
  phaseKeys: readonly string[],
  isCollapsed: boolean,
): CollapsedPhases {
  const ids = new Set(phaseKeys.map((key) => getPhaseId(screen, key)));
  const others = Object.entries(collapsed).filter(([id]) => !ids.has(id));
  return Object.fromEntries([
    ...others,
    ...(isCollapsed ? [...ids].map((id) => [id, chosenId] as const) : []),
  ]);
}

/**
 * Forget what the choice of a step made old: a phase that opened for a step
 * stays open, and a step that is chosen a second time opens its phase.
 * Returns the same object when nothing changes.
 */
export function settlePhases(
  screen: BuiltScreen,
  collapsed: CollapsedPhases,
  chosenId: string | null,
): CollapsedPhases {
  const shown = listCollapsedPhases(screen, collapsed, chosenId);
  const opened = screen.phases
    .filter((phase) => !shown.has(phase.key))
    .map((phase) => getPhaseId(screen, phase.key));
  const chosenPhase = findPhase(screen, chosenId);
  const chosenPhaseId = chosenPhase && getPhaseId(screen, chosenPhase.key);
  const entries = Object.entries(collapsed);
  const settled = entries
    .filter(([id]) => !opened.includes(id))
    .map(([id, keptId]) => [id, id === chosenPhaseId ? keptId : null] as const);
  const isSame =
    settled.length === entries.length &&
    settled.every(([id, keptId]) => collapsed[id] === keptId);
  return isSame ? collapsed : Object.fromEntries(settled);
}

import { choosePack } from "../data/pack-choice";
import type { Publication } from "../data/publication";
import type { StepPair } from "../render/compare";
import type {
  BuiltLifeline,
  BuiltScreen,
  BuiltVariant,
  IndexedVariant,
  Phase,
  ScenarioIndex,
} from "../schema/built-content-1.gen";
import type { ContentText } from "../ui/messages";
import type { Generation } from "../ui/preferences";
import { findVariant, type ScenarioView } from "./resolve-link";

/** The two sides. 4G is always at the left (E.3.7). */
export interface Comparison {
  left: ScenarioView;
  right: ScenarioView;
  pairs: StepPair[];
}

export function getGeneration(variant: string): Generation {
  return variant.startsWith("5g/") ? "5g" : "4g";
}

/** The name that people read. */
export function describeGeneration(variant: string): string {
  return getGeneration(variant) === "5g" ? "5GS" : "4G";
}

export function makeComparePath(variant: string): string {
  return `/c/${variant}`;
}

/** The full key of a step, as `counterpart` and `bindings.json` write it. */
export function makeStepKey(
  variant: BuiltVariant,
  screen: BuiltScreen,
  stepId: string,
): string {
  return `${variant.variant}/${screen.key}/${stepId}`;
}

/** `null` when one of the two variants does not exist. */
export function findSides(
  scenarios: ScenarioIndex,
  variant: string,
): { left: IndexedVariant; right: IndexedVariant } | null {
  const own = findVariant(scenarios, variant);
  const other =
    own?.counterpart === undefined
      ? undefined
      : findVariant(scenarios, own.counterpart);
  if (!own || !other) {
    return null;
  }
  return getGeneration(own.variant) === "4g"
    ? { left: own, right: other }
    : { left: other, right: own };
}

export async function readComparison(
  { left, right }: { left: IndexedVariant; right: IndexedVariant },
  publication: Publication,
): Promise<Comparison> {
  const [leftView, rightView] = await Promise.all([
    readWholeVariant(left, publication),
    readWholeVariant(right, publication),
  ]);
  return {
    left: leftView,
    right: rightView,
    pairs: listPairs(leftView.screen, rightView.screen),
  };
}

/** A variant as one screen, with the bindings of its default pack. */
async function readWholeVariant(
  entry: IndexedVariant,
  { source, scenarios, evidence }: Publication,
): Promise<ScenarioView> {
  const { pack } = choosePack(evidence.variants[entry.variant], null);
  const [built, document] = await Promise.all([
    source.readVariant(scenarios.content_rev, entry.path),
    pack && source.readBindings(pack.pack_id),
  ]);
  const screen = mergeScreens(built);
  const bindings = new Map(document?.bindings.map((item) => [item.step, item]));
  return {
    scenarios,
    variant: { ...built, screens: [screen] },
    screen,
    pack,
    bindings,
    screenBindings: new Map([[screen.key, bindings]]),
    roles: document?.roles ?? {},
    notices: [],
  };
}

/**
 * All screens of a variant below each other. The two generations do not have
 * the same screens: `4g/1a` has three and `5g/1a` has two. A step gets its
 * full key as id, because an id is unique only in its screen.
 */
export function mergeScreens(variant: BuiltVariant): BuiltScreen {
  const hasSeveral = variant.screens.length > 1;
  return {
    key: variant.variant,
    title: variant.title,
    lifelines: mergeLifelines(variant.screens.map((item) => item.lifelines)),
    phases: variant.screens.flatMap((screen) =>
      listPhases(screen, hasSeveral).map((phase) => ({
        ...phase,
        key: `${variant.variant}/${screen.key}/${phase.key}`,
        from: makeStepKey(variant, screen, phase.from),
        to: makeStepKey(variant, screen, phase.to),
      })),
    ),
    steps: variant.screens.flatMap((screen) =>
      screen.steps.map((step) => ({
        ...step,
        id: makeStepKey(variant, screen, step.id),
      })),
    ),
  };
}

/** With several screens, a title also tells the name of its screen. */
function listPhases(screen: BuiltScreen, hasSeveral: boolean): Phase[] {
  if (!hasSeveral) {
    return screen.phases;
  }
  return screen.phases.map((phase) => ({
    ...phase,
    title: joinTexts(screen.title, phase.title),
  }));
}

function joinTexts(first: ContentText, second: ContentText): ContentText {
  const joined: ContentText = { vi: "" };
  for (const [language, text] of Object.entries(second)) {
    joined[language] = `${first[language] ?? first.vi}: ${text}`;
  }
  return joined;
}

/** Each lifeline once. A new one stands after its neighbor of its screen. */
function mergeLifelines(lists: BuiltLifeline[][]): BuiltLifeline[] {
  const merged: BuiltLifeline[] = [];
  for (const list of lists) {
    let place = 0;
    for (const item of list) {
      const index = merged.findIndex(({ key }) => key === item.key);
      if (index >= 0) {
        place = index + 1;
      } else {
        merged.splice(place, 0, item);
        place += 1;
      }
    }
  }
  return merged;
}

/**
 * The steps that name each other. One side is enough: a step has only one
 * `counterpart`, but `4g/1a` has the steps of both `5g/1a` and `5g/1b`.
 */
export function listPairs(left: BuiltScreen, right: BuiltScreen): StepPair[] {
  const pairs = new Map<string, StepPair>();
  const add = (leftId: string, rightId: string) => {
    pairs.set(`${leftId} ${rightId}`, { left: leftId, right: rightId });
  };
  const leftIds = new Set(left.steps.map((step) => step.id));
  const rightIds = new Set(right.steps.map((step) => step.id));
  for (const { id, counterpart } of left.steps) {
    if (counterpart !== undefined && rightIds.has(counterpart)) {
      add(id, counterpart);
    }
  }
  for (const { id, counterpart } of right.steps) {
    if (counterpart !== undefined && leftIds.has(counterpart)) {
      add(counterpart, id);
    }
  }
  return [...pairs.values()];
}

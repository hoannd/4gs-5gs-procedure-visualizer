import type { Publication } from "../data/publication";
import { StaticFileError } from "../data/static-file-error";
import type { ViewerDataSource } from "../data/viewer-data-source";
import type {
  BuiltScreen,
  BuiltVariant,
  IndexedVariant,
  ScenarioIndex,
} from "../schema/built-content-1.gen";
import type {
  IndexedPack,
  PackBinding,
  VariantPacks,
} from "../schema/evidence-pack-1.gen";

/** The parts of a deep link that decide which files to read (B.7.5). */
export interface ScenarioLink {
  /** Such as `4g/3a`. */
  variant: string;
  screen: string;
  pack: string | null;
  rev: string | null;
}

/** Something in the link does not exist any more (table B7-6). */
export type LinkNotice =
  "rev-gone" | "pack-gone" | "pack-superseded" | "pack-raw" | "step-gone";

export interface ScenarioView {
  scenarios: ScenarioIndex;
  variant: BuiltVariant;
  screen: BuiltScreen;
  pack: IndexedPack | null;
  /** The bindings of this screen, by the id of the step, such as `s2`. */
  bindings: ReadonlyMap<string, PackBinding>;
  /** The bindings of each screen, by the key of the screen. */
  screenBindings: ReadonlyMap<string, ReadonlyMap<string, PackBinding>>;
  /** The node of the trace for each lifeline, such as `enb`: `eNB-A`. */
  roles: Readonly<Record<string, string>>;
  notices: LinkNotice[];
}

/**
 * Open the nearest thing that a link still names, and tell what differs.
 *
 * Returns `null` when the variant or the screen does not exist.
 */
export async function resolveScenarioLink(
  link: ScenarioLink,
  publication: Publication,
): Promise<ScenarioView | null> {
  const { source } = publication;
  const notices: LinkNotice[] = [];

  let scenarios = publication.scenarios;
  let entry = findVariant(scenarios, link.variant);
  if (link.rev !== null && link.rev !== scenarios.content_rev) {
    const linked = await readLinkedIndex(link.rev, publication);
    const linkedEntry = linked && findVariant(linked, link.variant);
    if (linked && linkedEntry) {
      scenarios = linked;
      entry = linkedEntry;
    } else {
      notices.push("rev-gone");
    }
  }
  if (!entry) {
    return null;
  }

  const { pack, notice } = choosePack(
    publication.evidence.variants[link.variant],
    link.pack,
  );
  if (notice) {
    notices.push(notice);
  }
  return readScenarioView(source, scenarios, entry, link.screen, pack, notices);
}

/**
 * Read a screen of a variant with the bindings of one pack.
 *
 * Returns `null` when the variant does not have the screen.
 */
export async function readScenarioView(
  source: ViewerDataSource,
  scenarios: ScenarioIndex,
  entry: IndexedVariant,
  screenKey: string,
  pack: IndexedPack | null,
  notices: LinkNotice[] = [],
): Promise<ScenarioView | null> {
  const variant = await source.readVariant(scenarios.content_rev, entry.path);
  const screen = variant.screens.find((item) => item.key === screenKey);
  if (!screen) {
    return null;
  }
  const screenBindings = new Map(
    variant.screens.map((item) => [item.key, new Map<string, PackBinding>()]),
  );
  let roles: ScenarioView["roles"] = {};
  if (pack) {
    const document = await source.readBindings(pack.pack_id);
    roles = document.roles;
    for (const item of document.bindings) {
      // Such as `4g/3a/main/s2`.
      const [generation, id, key = "", stepId = ""] = item.step.split("/");
      if (`${generation ?? ""}/${id ?? ""}` === variant.variant) {
        screenBindings.get(key)?.set(stepId, item);
      }
    }
  }
  return {
    scenarios,
    variant,
    screen,
    pack,
    bindings: screenBindings.get(screen.key) ?? new Map(),
    screenBindings,
    roles,
    notices,
  };
}

/** The same view with another screen of the variant. */
export function showScreen(
  view: ScenarioView,
  screen: BuiltScreen,
): ScenarioView {
  const bindings = view.screenBindings.get(screen.key) ?? new Map();
  return { ...view, screen, bindings };
}

export function findVariant(
  scenarios: ScenarioIndex,
  key: string,
): IndexedVariant | undefined {
  return scenarios.variants.find((item) => item.variant === key);
}

async function readLinkedIndex(
  rev: string,
  { source }: Publication,
): Promise<ScenarioIndex | null> {
  try {
    return await source.readScenarioIndex(rev);
  } catch (error) {
    if (error instanceof StaticFileError && error.problem === "broken") {
      return null;
    }
    throw error;
  }
}

/**
 * Choose the pack of the link, or the best one of the variant.
 *
 * A raw pack has real values and never opens from the static root
 * (ADR-PSIM-061).
 */
export function choosePack(
  variantPacks: VariantPacks | undefined,
  wanted: string | null,
): { pack: IndexedPack | null; notice: LinkNotice | null } {
  const packs = variantPacks?.packs ?? [];
  const readable = listReadablePacks(variantPacks);
  const fallback =
    readable.find((item) => item.pack_id === variantPacks?.default) ??
    readable.find((item) => item.status !== "superseded") ??
    null;
  if (wanted === null) {
    return { pack: fallback, notice: null };
  }
  const pack = packs.find((item) => item.pack_id === wanted);
  if (!pack) {
    return { pack: fallback, notice: "pack-gone" };
  }
  if (!readable.includes(pack)) {
    return { pack: fallback, notice: "pack-raw" };
  }
  return {
    pack,
    notice: pack.status === "superseded" ? "pack-superseded" : null,
  };
}

function listReadablePacks(variantPacks: VariantPacks | undefined) {
  return (variantPacks?.packs ?? []).filter(
    (item) => item.privacy_profile === "pseudonymized",
  );
}

/**
 * The packs that a person can choose, with the first one of the variant at the
 * top. A superseded pack is there only while it is open.
 */
export function listPackChoices(
  variantPacks: VariantPacks | undefined,
  openPackId: string | null,
): { packs: IndexedPack[]; defaultPackId: string | null } {
  const defaultPackId = choosePack(variantPacks, null).pack?.pack_id ?? null;
  const packs = listReadablePacks(variantPacks).filter(
    (item) =>
      item.status !== "superseded" ||
      item.pack_id === openPackId ||
      item.pack_id === defaultPackId,
  );
  const isDefault = (item: IndexedPack) => item.pack_id === defaultPackId;
  return {
    packs: [
      ...packs.filter(isDefault),
      ...packs.filter((item) => !isDefault(item)),
    ],
    defaultPackId,
  };
}

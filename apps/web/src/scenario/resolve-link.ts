import type { Publication } from "../data/publication";
import { StaticFileError } from "../data/static-file-error";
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

  const variant = await source.readVariant(scenarios.content_rev, entry.path);
  const screen = variant.screens.find((item) => item.key === link.screen);
  if (!screen) {
    return null;
  }

  const { pack, notice } = choosePack(
    publication.evidence.variants[link.variant],
    link.pack,
  );
  if (notice) {
    notices.push(notice);
  }
  const bindings = new Map<string, PackBinding>();
  let roles: ScenarioView["roles"] = {};
  if (pack) {
    const document = await source.readBindings(pack.pack_id);
    roles = document.roles;
    const prefix = `${link.variant}/${screen.key}/`;
    for (const item of document.bindings) {
      if (item.step.startsWith(prefix)) {
        bindings.set(item.step.slice(prefix.length), item);
      }
    }
  }
  return { scenarios, variant, screen, pack, bindings, roles, notices };
}

function findVariant(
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
 * Until the privacy filter exists, the static root can have a raw pack of a
 * lab trace (ADR-PSIM-014). The publication then makes it the default pack.
 * It opens only when the variant has no pack without raw data.
 */
export function choosePack(
  variantPacks: VariantPacks | undefined,
  wanted: string | null,
): { pack: IndexedPack | null; notice: LinkNotice | null } {
  const packs = variantPacks?.packs ?? [];
  const filtered = packs.filter(
    (item) => item.privacy_profile === "pseudonymized",
  );
  const readable =
    filtered.length > 0
      ? filtered
      : packs.filter((item) => item.pack_id === variantPacks?.default);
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
  if (pack.privacy_profile === "raw" && !readable.includes(pack)) {
    return { pack: fallback, notice: "pack-raw" };
  }
  return {
    pack,
    notice: pack.status === "superseded" ? "pack-superseded" : null,
  };
}

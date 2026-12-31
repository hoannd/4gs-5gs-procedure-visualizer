import type { IndexedPack, VariantPacks } from "../schema/evidence-pack-1.gen";

/** The pack in the link is not the one that opens (table B7-6). */
export type PackNotice = "pack-gone" | "pack-superseded" | "pack-raw";

/**
 * Choose the pack of the link, or the best one of the variant.
 *
 * A raw pack has real values and never opens from the static root
 * (ADR-PSIM-061).
 */
export function choosePack(
  variantPacks: VariantPacks | undefined,
  wanted: string | null,
): { pack: IndexedPack | null; notice: PackNotice | null } {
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

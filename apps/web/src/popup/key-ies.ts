import type { KeyIE } from "../schema/built-content-1.gen";
import type { SpecEntry, SpecIE } from "../schema/spec-entry-1.gen";

/** The key IEs of the step by the `id` that the entry gives to the IE. */
export function mapKeyIEs(
  keyIEs: KeyIE[],
  entry: SpecEntry | undefined,
): ReadonlyMap<string, KeyIE> {
  const result = new Map<string, KeyIE>();
  const addIEs = (ies: SpecIE[]) => {
    for (const ie of ies) {
      const keyIE = keyIEs.find((item) => item.ie === ie.name);
      if (keyIE) {
        result.set(ie.id, keyIE);
      }
      addIEs(ie.children ?? []);
    }
  };
  addIEs(entry?.ies ?? []);
  return result;
}

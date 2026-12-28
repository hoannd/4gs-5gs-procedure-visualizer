import type {
  BindingsDocument,
  EvidenceIndex,
  IndexedPack,
} from "../src/schema/evidence-pack-1.gen";

const NO_COUNTS = { BOUND: 1, BOUND_MULTI: 0, CIPHERED: 1, NO_PACKET: 0 };

export function makePack(
  packId: string,
  changes: Partial<IndexedPack> = {},
): IndexedPack {
  return {
    pack_id: packId,
    outcome: "success::normal",
    privacy_profile: "pseudonymized",
    content_rev: "c0ffee1",
    counts: NO_COUNTS,
    ...changes,
  };
}

export function makeEvidenceIndex(
  defaultPack: string | null,
  packs: IndexedPack[],
): EvidenceIndex {
  return {
    schema_version: 1,
    version: 2,
    variants: { "4g/3a": { default: defaultPack, packs } },
  };
}

export function makeBindings(packId: string): BindingsDocument {
  return {
    schema_version: 1,
    pack_id: packId,
    roles: { enb: "eNB-A", mme: "MME-1" },
    bindings: [
      {
        step: "4g/3a/main/s2",
        state: "BOUND",
        message_keys: ["1532.0"],
        method: "typed",
        confidence: 1,
      },
      {
        step: "4g/3a/main/s6",
        state: "CIPHERED",
        message_keys: ["1540.0"],
        method: "positional",
        confidence: 0.5,
        reason: "no key",
      },
    ],
  };
}
